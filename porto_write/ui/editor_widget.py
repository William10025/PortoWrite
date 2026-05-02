import logging
import re
from PySide6.QtWidgets import QTextEdit
from PySide6.QtGui import (
    QTextCursor, QTextBlockFormat, QTextCharFormat, 
    QFont, QAction, QKeySequence, QSyntaxHighlighter,
    QTextFrameFormat, QColor, QPen, QBrush
)
from PySide6.QtCore import Signal, Qt
from porto_write.constants import STYLE_NAME_PROPERTY
from porto_write.document import PortoDocument, TextBlock, Chapter
from porto_write.styles import StyleDefinition

logger = logging.getLogger(__name__)

class SpellCheckHighlighter(QSyntaxHighlighter):
    """Highlighter that underlines misspelled words in red."""
    
    def __init__(self, parent, spell_checker):
        super().__init__(parent)
        self.spell_checker = spell_checker
        self.error_format = QTextCharFormat()
        self.error_format.setUnderlineColor(Qt.GlobalColor.red)
        self.error_format.setUnderlineStyle(QTextCharFormat.UnderlineStyle.SpellCheckUnderline)
        self.word_re = re.compile(r"\b\w+\b")

    def highlightBlock(self, text):
        if not self.spell_checker:
            return
        for match in self.word_re.finditer(text):
            word = match.group()
            if not self.spell_checker.check(word):
                self.setFormat(match.start(), match.end() - match.start(), self.error_format)

class EditorWidget(QTextEdit):
    """WYSIWYG editor for PortoWrite documents."""
    
    style_hotkey_triggered = Signal(str)
    zoom_changed = Signal(float)
    stats_changed = Signal(int, int) 
    structure_changed = Signal() 
    current_style_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptRichText(True)
        self._zoom_steps = 0
        self._zoom_factor = 1.0  # Base scale multiplier
        self._user_margin_left = 0
        self._user_margin_right = 0
        self._max_content_width = None
        self.spell_checker = None
        self._chapter_positions = [] 
        self._current_doc_ref = None # For styling refresh
        self._setup_shortcuts()
        self.textChanged.connect(self._update_stats)

    def set_spell_checker(self, spell_checker):
        self.spell_checker = spell_checker

    def contextMenuEvent(self, event):
        menu = self.createStandardContextMenu()
        cursor = self.cursorForPosition(event.pos())
        cursor.select(QTextCursor.SelectionType.WordUnderCursor)
        word = cursor.selectedText().strip()
        if word and self.spell_checker and not self.spell_checker.check(word):
            suggestions = self.spell_checker.suggest(word)
            if suggestions:
                first_action = menu.actions()[0]
                for sugg in reversed(suggestions[:5]):
                    action = QAction(sugg, menu)
                    action.triggered.connect(lambda checked=False, s=sugg, c=cursor: self._replace_word(c, s))
                    menu.insertAction(first_action, action)
                menu.insertSeparator(first_action)
            add_dict_action = QAction(f"Add '{word}' to Dictionary", menu)
            add_dict_action.triggered.connect(lambda checked=False, w=word: self._add_to_dictionary(w))
            menu.insertAction(menu.actions()[0], add_dict_action)
            menu.insertSeparator(menu.actions()[1])
        menu.exec(event.globalPos())

    def _replace_word(self, cursor, new_word):
        cursor.beginEditBlock()
        cursor.insertText(new_word)
        cursor.endEditBlock()

    def _add_to_dictionary(self, word):
        if self.spell_checker:
            self.spell_checker.add_to_user_dict(word)
            self.document().markContentsDirty(0, self.document().characterCount())
            # Nudge parent highlighter if available
            if hasattr(self.parent(), "highlighter") and self.parent().highlighter:
                self.parent().highlighter.rehighlight()

    def _update_stats(self):
        text = self.toPlainText()
        self.stats_changed.emit(len(text.split()), len(text))
        
        # Dynamic Chapter Tracking
        old_positions = list(self._chapter_positions)
        self._chapter_positions = []
        block = self.document().begin()
        while block.isValid():
            style_name = block.blockFormat().property(STYLE_NAME_PROPERTY)
            if style_name == "ChapterHeader":
                self._chapter_positions.append(block.blockNumber())
            block = block.next()
        if self._chapter_positions != old_positions:
            self.structure_changed.emit()

    @property
    def zoom_steps(self) -> int:
        return self._zoom_steps

    def set_zoom_steps(self, steps: int):
        """Update the internal zoom level and refresh the document."""
        self._zoom_steps = steps
        self._zoom_factor = 1.0 + (steps * 0.1)
        self._zoom_factor = max(0.1, self._zoom_factor) # Sanity check
        self.refresh_styling()

    def zoomIn(self, range=1):
        self._zoom_steps += range
        self.set_zoom_steps(self._zoom_steps)
        self.zoom_changed.emit(float(self._zoom_steps))

    def zoomOut(self, range=1):
        self._zoom_steps -= range
        self.set_zoom_steps(self._zoom_steps)
        self.zoom_changed.emit(float(self._zoom_steps))

    def refresh_styling(self):
        """Iterate through all blocks and re-apply styles using the current zoom factor."""
        if not self._current_doc_ref:
            return
        
        cursor = self.textCursor()
        curr_pos = cursor.position()
        cursor.beginEditBlock()
        
        block = self.document().begin()
        while block.isValid():
            style_name = block.blockFormat().property(STYLE_NAME_PROPERTY) or "Body"
            style = self._current_doc_ref.styles.get(style_name)
            if style:
                temp_cursor = QTextCursor(block)
                # Apply formats precisely
                temp_cursor.setBlockFormat(self._style_to_block_format(style))
                temp_cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
                temp_cursor.setCharFormat(self._style_to_char_format(style))
            block = block.next()
            
        cursor.endEditBlock()
        # Restore cursor position
        cursor.setPosition(curr_pos)
        self.setTextCursor(cursor)

    def set_max_content_width(self, width: int | None):
        self._max_content_width = width
        self._update_layout()

    def set_visual_margins(self, left: int, right: int):
        self._user_margin_left = left
        self._user_margin_right = right
        self._update_layout()

    def _update_layout(self):
        left = self._user_margin_left
        right = self._user_margin_right
        if self._max_content_width:
            available_width = self.viewport().width()
            if available_width > self._max_content_width:
                auto_margin = (available_width - self._max_content_width) // 2
                left = max(left, auto_margin)
                right = max(right, auto_margin)
        doc = self.document()
        fmt = doc.rootFrame().frameFormat()
        if fmt.leftMargin() != left or fmt.rightMargin() != right:
            fmt.setLeftMargin(left)
            fmt.setRightMargin(right)
            doc.rootFrame().setFrameFormat(fmt)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_layout()

    def wheelEvent(self, event):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            delta = event.angleDelta().y()
            if delta > 0:
                self.zoomIn(1)
            else:
                self.zoomOut(1)
            event.accept()
        else:
            super().wheelEvent(event)

    def _setup_shortcuts(self):
        self.bold_action = QAction("Bold", self)
        self.bold_action.setShortcut(QKeySequence.StandardKey.Bold)
        self.bold_action.triggered.connect(self.toggle_bold)
        self.addAction(self.bold_action)
        self.italic_action = QAction("Italic", self)
        self.italic_action.setShortcut(QKeySequence.StandardKey.Italic)
        self.italic_action.triggered.connect(self.toggle_italic)
        self.addAction(self.italic_action)
        self.underline_action = QAction("Underline", self)
        self.underline_action.setShortcut(QKeySequence.StandardKey.Underline)
        self.underline_action.triggered.connect(self.toggle_underline)
        self.addAction(self.underline_action)

        style_keys = [
            (Qt.Modifier.CTRL | Qt.Key.Key_1, "ChapterHeader"),
            (Qt.Modifier.CTRL | Qt.Key.Key_2, "SubHeader"),
            (Qt.Modifier.CTRL | Qt.Key.Key_3, "Body"),
            (Qt.Modifier.CTRL | Qt.Key.Key_4, "BlockQuote"),
        ]
        for key, style_name in style_keys:
            action = QAction(f"Apply {style_name}", self)
            action.setShortcut(QKeySequence(key))
            action.triggered.connect(lambda checked=False, s=style_name: self.style_hotkey_triggered.emit(s))
            self.addAction(action)

    def load_document(self, doc: PortoDocument):
        """Load a PortoDocument into the editor with styling."""
        self._current_doc_ref = doc
        self.clear()
        self._chapter_positions = []
        cursor = self.textCursor()
        
        if not doc.chapters:
            body_style = doc.styles.get("Body")
            if body_style:
                cursor.setBlockFormat(self._style_to_block_format(body_style))
                cursor.setCharFormat(self._style_to_char_format(body_style))
            return

        cursor.beginEditBlock()
        for i, chapter in enumerate(doc.chapters):
            self._chapter_positions.append(cursor.blockNumber())
            if chapter.title:
                header_style = doc.styles.get("ChapterHeader")
                if header_style:
                    self._insert_styled_block(cursor, chapter.title, header_style)
                else:
                    cursor.insertText(chapter.title)
                    cursor.insertBlock()
            for block in chapter.blocks:
                style = doc.styles.get(block.style_name)
                if style:
                    self._insert_styled_block(cursor, block.text, style)
                else:
                    cursor.insertText(block.text)
                    cursor.insertBlock()
            
            body_style = doc.styles.get("Body")
            if body_style:
                cursor.setBlockFormat(self._style_to_block_format(body_style))
                cursor.setCharFormat(self._style_to_char_format(body_style))
        cursor.endEditBlock()
        self._update_stats()
        logger.debug("Document loaded.")

    def scroll_to_chapter(self, index: int):
        """Scroll so the selected chapter is at the TOP of the screen."""
        if 0 <= index < len(self._chapter_positions):
            block_num = self._chapter_positions[index]
            block = self.document().findBlockByNumber(block_num)
            if block.isValid():
                cursor = self.textCursor()
                cursor.setPosition(block.position())
                self.setTextCursor(cursor)
                # Calculate Y position relative to document
                y_pos = self.cursorRect(cursor).top()
                # Adjust for current scrollbar offset to get absolute document coordinate
                absolute_y = y_pos + self.verticalScrollBar().value()
                self.verticalScrollBar().setValue(absolute_y)
                logger.debug("Scrolled chapter %d to top.", index)

    def _insert_styled_block(self, cursor: QTextCursor, text: str, style: StyleDefinition):
        block_format = self._style_to_block_format(style)
        char_format = self._style_to_char_format(style)
        cursor.setBlockFormat(block_format)
        cursor.setCharFormat(char_format)
        cursor.insertText(text)
        cursor.insertBlock()
        cursor.setBlockFormat(QTextBlockFormat())
        cursor.setCharFormat(QTextCharFormat())

    def _style_to_block_format(self, style: StyleDefinition) -> QTextBlockFormat:
        fmt = QTextBlockFormat()
        fmt.setProperty(STYLE_NAME_PROPERTY, style.name)
        if style.alignment == "center":
            fmt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        elif style.alignment == "right":
            fmt.setAlignment(Qt.AlignmentFlag.AlignRight)
        elif style.alignment == "justify":
            fmt.setAlignment(Qt.AlignmentFlag.AlignJustify)
        else:
            fmt.setAlignment(Qt.AlignmentFlag.AlignLeft)
        fmt.setLineHeight(float(style.line_height * 100), QTextBlockFormat.LineHeightTypes.ProportionalHeight.value)
        fmt.setTopMargin(style.space_before)
        fmt.setBottomMargin(style.space_after)
        if style.page_break_before or style.name == "ChapterHeader":
            fmt.setTopMargin(max(style.space_before, 40))
        return fmt

    def _style_to_char_format(self, style: StyleDefinition) -> QTextCharFormat:
        fmt = QTextCharFormat()
        fmt.setFontFamily(style.font_family)
        fmt.setFontPointSize(style.font_size * self._zoom_factor) # Applied zoom!
        if style.bold:
            fmt.setFontWeight(QFont.Weight.Bold)
        if style.italic:
            fmt.setFontItalic(True)
        if style.underline:
            fmt.setFontUnderline(True)
        return fmt

    def apply_style(self, style: StyleDefinition):
        """Surgical application to avoid leakage."""
        cursor = self.textCursor()
        start_pos = cursor.selectionStart()
        end_pos = cursor.selectionEnd()
        cursor.setPosition(start_pos)
        first_block = cursor.blockNumber()
        cursor.setPosition(end_pos)
        last_block = cursor.blockNumber() - 1 if (end_pos > start_pos and cursor.atBlockStart()) else cursor.blockNumber()
            
        cursor.beginEditBlock()
        block_format = self._style_to_block_format(style)
        char_format = self._style_to_char_format(style)
        for i in range(first_block, last_block + 1):
            block = self.document().findBlockByNumber(i)
            if block.isValid():
                temp_cursor = QTextCursor(block)
                temp_cursor.setBlockFormat(block_format)
                temp_cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
                temp_cursor.setCharFormat(char_format)
        cursor.endEditBlock()
        self.setTextCursor(self.textCursor())
        self._update_stats()

    def sync_to_document(self, doc: PortoDocument):
        doc.chapters = []
        current_chapter = None
        block = self.document().begin()
        while block.isValid():
            text = block.text()
            style_name = block.blockFormat().property(STYLE_NAME_PROPERTY) or "Body"
            if style_name == "ChapterHeader":
                current_chapter = doc.add_chapter(text)
            else:
                if current_chapter is None:
                    current_chapter = doc.add_chapter("Untitled")
                if text.strip() or len(current_chapter.blocks) == 0:
                    current_chapter.add_block(style_name, text)
            block = block.next()

    def toggle_bold(self):
        fmt = self.currentCharFormat()
        weight = QFont.Weight.Bold if fmt.fontWeight() != QFont.Weight.Bold else QFont.Weight.Normal
        fmt.setFontWeight(weight)
        self.mergeCurrentCharFormat(fmt)

    def toggle_italic(self):
        fmt = self.currentCharFormat()
        fmt.setFontItalic(not fmt.fontItalic())
        self.mergeCurrentCharFormat(fmt)

    def toggle_underline(self):
        fmt = self.currentCharFormat()
        fmt.setFontUnderline(not fmt.fontUnderline())
        self.mergeCurrentCharFormat(fmt)
