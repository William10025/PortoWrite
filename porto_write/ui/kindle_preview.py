import logging
from PySide6.QtWidgets import QTextBrowser
from porto_write.document import PortoDocument, Chapter, TextBlock
from porto_write.styles import StyleDefinition

logger = logging.getLogger(__name__)

KINDLE_THEMES = {
    "Paperwhite": {
        "bg": "#ffffff",
        "fg": "#000000",
        "font": "Georgia, serif"
    },
    "Sepia": {
        "bg": "#f4ecd8",
        "fg": "#5b4636",
        "font": "Georgia, serif"
    },
    "Night": {
        "bg": "#1a1a1a",
        "fg": "#cccccc",
        "font": "Georgia, serif"
    }
}

def document_to_kindle_html(doc: PortoDocument) -> str:
    """Convert PortoDocument into semantic Kindle-simulated HTML."""
    html = '<html><head><style>'
    
    # 1. Map StyleRegistry to CSS classes
    for style in doc.styles.all():
        css = f".{style.name} {{"
        css += f" font-family: '{style.font_family}', serif;"
        css += f" font-size: {style.font_size}pt;"
        if style.bold:
            css += " font-weight: bold;"
        if style.italic:
            css += " font-style: italic;"
        if style.underline:
            css += " text-decoration: underline;"
        
        # Alignment
        if style.alignment == "center":
            css += " text-align: center;"
        elif style.alignment == "right":
            css += " text-align: right;"
        elif style.alignment == "justify":
            css += " text-align: justify;"
        else:
            css += " text-align: left;"
            
        css += f" line-height: {style.line_height};"
        css += f" margin-top: {style.space_before}pt;"
        css += f" margin-bottom: {style.space_after}pt;"
        
        # Kindle specifics
        if style.page_break_before:
            css += " page-break-before: always;"
        if style.page_break_after:
            css += " page-break-after: always;"
            
        html += css + " }\n"

    # 2. Base layout and Kindle resets
    html += """
    body {
        margin: 50px 80px;
        line-height: 1.5;
    }
    h1 { font-size: 2em; text-align: center; }
    p { margin: 0; padding: 0; text-indent: 0; }
    </style></head><body>
    """

    # 3. Render content
    for chapter in doc.chapters:
        html += f'<div class="chapter">'
        if chapter.title:
            html += f'<h1 class="ChapterHeader">{chapter.title}</h1>'
        
        for block in chapter.blocks:
            # We use <div> instead of <p> for blocks to better handle nested styles/spacing if needed
            html += f'<div class="{block.style_name}">{block.text or "&nbsp;"}</div>'
        
        html += '</div>'

    html += '</body></html>'
    return html

class KindlePreviewWidget(QTextBrowser):
    """Simulated Kindle display using standard system fonts and CSS."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setAcceptRichText(True)
        self._current_theme = "Paperwhite"
        self._apply_theme_colors()

    def set_theme(self, theme_name: str):
        if theme_name in KINDLE_THEMES:
            self._current_theme = theme_name
            self._apply_theme_colors()

    def _apply_theme_colors(self):
        theme = KINDLE_THEMES[self._current_theme]
        # We apply background color to the widget directly
        self.setStyleSheet(f"background-color: {theme['bg']}; color: {theme['fg']}; border: none;")

    def update_preview(self, doc: PortoDocument):
        """Re-render the entire document based on current state."""
        try:
            html_content = document_to_kindle_html(doc)
            self.setHtml(html_content)
            logger.debug("Kindle preview updated.")
        except Exception as e:
            logger.error("Failed to update Kindle preview: %s", e)
            self.setPlainText(f"Error rendering preview: {e}")
