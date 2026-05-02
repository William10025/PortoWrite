import logging
import os
from PySide6.QtWidgets import (
    QMainWindow, QLabel, QMenu, QMessageBox, QDockWidget,
    QDialog, QFileDialog, QSplitter
)
from PySide6.QtGui import QAction, QActionGroup, QKeySequence, QColor, QPalette, QFont
from porto_write.epub_io import export_epub, import_epub
from porto_write.md_io import export_md, import_md
from porto_write.docx_io import export_docx, import_docx
from PySide6.QtCore import QTimer, Qt
from porto_write.constants import APP_NAME, APP_VERSION, KINDLE_FONTS, STYLE_NAME_PROPERTY
from porto_write.logger import setup_logging
from porto_write.settings import AppSettings
from porto_write.project import NovelProject
from porto_write.spell import SpellChecker
from porto_write.ui.editor_widget import EditorWidget, SpellCheckHighlighter
from porto_write.ui.style_panel import StylePanel
from porto_write.ui.chapter_sidebar import ChapterSidebar
from porto_write.ui.toolbar import EditorToolbar
from porto_write.ui.dialogs import DisplayPreferencesDialog
from porto_write.ui.kindle_preview import KindlePreviewWidget, KINDLE_THEMES

logger = logging.getLogger(__name__)

class MainWindow(QMainWindow):
    """Main application shell for PortoWrite."""

    def __init__(self, settings: AppSettings, project: NovelProject):
        super().__init__()
        self.settings = settings
        self.project = project
        self.is_dirty = False
        
        # Unique name for layout persistence
        self.setObjectName("PortoWrite_MainWindow")
        
        self._update_title()
        try:
            self.resize(self.settings.window_width, self.settings.window_height)
        except Exception as e:
            logger.warning(f"Failed to restore window size: {e}")
            self.resize(1000, 800)

        # Setup Debounced Preview Update
        self.preview_timer = QTimer(self)
        self.preview_timer.setSingleShot(True)
        self.preview_timer.setInterval(1000) # 1 second delay
        self.preview_timer.timeout.connect(self._update_preview)

        self._setup_ui()
        
        # Initialize Services with strong references
        try:
            self.spell_checker = SpellChecker()
            self.editor.set_spell_checker(self.spell_checker)
            # Highlighter needs a strong reference to stay alive in PySide
            self.highlighter = SpellCheckHighlighter(self.editor.document(), self.spell_checker)
        except Exception as e:
            logger.error(f"Failed to initialize spelling services: {e}")
            self.spell_checker = None
            self.highlighter = None
        
        # Connect signals
        self.editor.textChanged.connect(self._on_text_changed)
        self.editor.zoom_changed.connect(self._on_zoom_changed)
        self.editor.stats_changed.connect(self._update_stats_display)
        self.editor.structure_changed.connect(self._on_structure_changed)
        self.style_panel.style_selected.connect(self.editor.apply_style)
        self.style_panel.style_added.connect(self._on_style_added)
        self.style_panel.style_updated.connect(self._on_style_updated)
        self.style_panel.style_deleted.connect(self._on_style_deleted)
        self.chapter_sidebar.chapter_selected.connect(self.editor.scroll_to_chapter)
        
        # Load document into editor
        self.editor.load_document(self.project.doc)
        
        # Apply display preferences
        self._apply_display_preferences()
        
        # Restore zoom level
        if self.settings.zoom_steps != 0:
            if self.settings.zoom_steps > 0:
                self.editor.zoomIn(self.settings.zoom_steps)
            else:
                self.editor.zoomOut(-self.settings.zoom_steps)
            # Synchronize internal steps in widget
            self.editor.set_zoom_steps(self.settings.zoom_steps)

        # Populate style panel and toolbar
        self.style_panel.refresh(self.project.doc.styles)
        self.toolbar.refresh_styles(self.project.doc.styles.names())
        
        # Toolbar actions
        self.toolbar.bold_action.triggered.connect(self.editor.toggle_bold)
        self.toolbar.italic_action.triggered.connect(self.editor.toggle_italic)
        self.toolbar.underline_action.triggered.connect(self.editor.toggle_underline)
        self.toolbar.undo_action.triggered.connect(self.editor.undo)
        self.toolbar.redo_action.triggered.connect(self.editor.redo)
        self.toolbar.style_combo.activated.connect(self._on_toolbar_style_selected)
        
        # Style Hotkeys from editor
        self.editor.style_hotkey_triggered.connect(self._on_style_hotkey)

        # Update toolbar button states based on cursor
        self.editor.cursorPositionChanged.connect(self._update_toolbar_states)
        
        # Setup Auto-Save Timer
        self.autosave_timer = QTimer(self)
        self.autosave_timer.timeout.connect(self._on_autosave)
        self._restart_autosave_timer()
        
        logger.debug("MainWindow initialized for project: %s", self.project.name)

    def _update_title(self):
        dirty_indicator = "*" if self.is_dirty else ""
        self.setWindowTitle(f"{self.project.doc.title}{dirty_indicator} — {APP_NAME} v{APP_VERSION}")

    def _on_reader_preview_toggled(self, checked: bool):
        """Show/Hide the simulated Kindle preview panel."""
        self.preview.setVisible(checked)
        if checked:
            self._update_preview()

    def _on_preview_theme_changed(self):
        """Switch the theme of the Kindle previewer."""
        action = self.sender()
        if action:
            self.preview.set_theme(action.data())

    def _update_preview(self):
        """Trigger re-rendering of the Kindle preview from current editor state."""
        if not self.preview.isVisible():
            return
        
        # Sync editor content to project document first
        self.editor.sync_to_document(self.project.doc)
        self.preview.update_preview(self.project.doc)

    def _on_text_changed(self):
        if not self.is_dirty:
            self.is_dirty = True
            self._update_title()
        
        # Trigger debounced preview update if visible
        if self.preview.isVisible():
            self.preview_timer.start()

    def _update_stats_display(self, words: int, chars: int):
        """Update the word and character count display in the status bar."""
        self.stats_label.setText(f"Words: {words} | Chars: {chars}")

    def _on_toolbar_style_selected(self, index: int):
        style_name = self.toolbar.style_combo.currentText()
        style = self.project.doc.styles.get(style_name)
        if style:
            self.editor.apply_style(style)
            # The editor will emit cursorPositionChanged, triggering _update_toolbar_states

    def _on_style_hotkey(self, style_name: str):
        style = self.project.doc.styles.get(style_name)
        if style:
            self.editor.apply_style(style)
            # The editor will emit cursorPositionChanged, triggering _update_toolbar_states

    def _update_toolbar_states(self):
        """Update Bold/Italic/Underline button checked state and style indicators based on current cursor format."""
        cursor = self.editor.textCursor()
        char_fmt = cursor.charFormat()
        block_fmt = cursor.blockFormat()
        
        # 1. Basic Formatting
        self.toolbar.bold_action.setChecked(char_fmt.fontWeight() == QFont.Weight.Bold)
        self.toolbar.italic_action.setChecked(char_fmt.fontItalic())
        self.toolbar.underline_action.setChecked(char_fmt.fontUnderline())
        
        # 2. Style Synchronization
        style_name = block_fmt.property(STYLE_NAME_PROPERTY)
        if style_name:
            # Update Toolbar Dropdown
            self.toolbar.style_combo.blockSignals(True)
            idx = self.toolbar.style_combo.findText(style_name)
            if idx >= 0:
                self.toolbar.style_combo.setCurrentIndex(idx)
            self.toolbar.style_combo.blockSignals(False)
            
            # Update Style Panel
            self.style_panel.blockSignals(True)
            self.style_panel.select_style(style_name)
            self.style_panel.blockSignals(False)

    def _apply_display_preferences(self):
        """Apply user font and color preferences to the editor."""
        palette = self.editor.palette()
        palette.setColor(QPalette.ColorRole.Text, QColor(self.settings.display_text_color))
        palette.setColor(QPalette.ColorRole.Base, QColor(self.settings.display_bg_color))
        self.editor.setPalette(palette)
        
        # Dynamic Margins
        if self.settings.dynamic_margins:
            self.editor.set_max_content_width(self.settings.max_content_width)
        else:
            self.editor.set_max_content_width(None)
            
        self.editor.set_visual_margins(self.settings.editor_margin_left, self.settings.editor_margin_right)
        
        self._check_kindle_font()

    def _check_kindle_font(self):
        """Show warning if the selected display font is not native to Kindle."""
        font_name = self.settings.editor_font
        if font_name not in KINDLE_FONTS:
            self.statusBar().showMessage(f"Warning: '{font_name}' is not natively supported on Kindle. Previews may vary.", 5000)
            self.statusBar().setStyleSheet("color: #d35400; font-weight: bold;")
        else:
            self.statusBar().showMessage("Ready", 3000)
            self.statusBar().setStyleSheet("")

    def _on_zoom_changed(self, factor: float):
        # In our implementation, factor is actually the zoom steps (int)
        self.settings.zoom_steps = int(factor)
        # We don't save to disk on every wheel notch to avoid I/O spam, 
        # but it will be saved on window close.
        logger.debug("Zoom level: %d steps", self.settings.zoom_steps)

    def _on_display_prefs(self):
        dlg = DisplayPreferencesDialog(
            self, 
            self.settings.editor_font,
            self.settings.display_text_color,
            self.settings.display_bg_color,
            self.settings.editor_margin_left,
            self.settings.editor_margin_right,
            self.settings.dynamic_margins,
            self.settings.max_content_width
        )
        if dlg.exec() == QDialog.Accepted:
            data = dlg.get_data()
            self.settings.editor_font = data["font"]
            self.settings.display_text_color = data["text_color"]
            self.settings.display_bg_color = data["bg_color"]
            self.settings.editor_margin_left = data["m_left"]
            self.settings.editor_margin_right = data["m_right"]
            self.settings.dynamic_margins = data["dynamic_margins"]
            self.settings.max_content_width = data["max_content_width"]
            self.settings.save()
            self._apply_display_preferences()

    def _setup_ui(self):
        # 1. Menus
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu("&File")
        
        new_action = QAction("&New Project...", self)
        new_action.setShortcut(QKeySequence.StandardKey.New)
        new_action.triggered.connect(self._on_new)
        file_menu.addAction(new_action)
        
        open_action = QAction("&Open Project...", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self._on_open)
        file_menu.addAction(open_action)

        open_folder_action = QAction("Open Project &Folder...", self)
        open_folder_action.triggered.connect(self._on_open_project_folder)
        file_menu.addAction(open_folder_action)
        
        self.recent_menu = file_menu.addMenu("Recent Projects")
        self._update_recent_projects_menu()
        
        file_menu.addSeparator()

        save_action = QAction("&Save", self)
        save_action.setShortcut(QKeySequence.StandardKey.Save)
        save_action.triggered.connect(self._on_save)
        file_menu.addAction(save_action)
        
        save_as_action = QAction("Save &As...", self)
        save_as_action.setShortcut(QKeySequence.StandardKey.SaveAs)
        save_as_action.triggered.connect(self._on_save_as)
        file_menu.addAction(save_as_action)

        metadata_action = QAction("&Project Metadata...", self)
        metadata_action.triggered.connect(self._on_metadata)
        file_menu.addAction(metadata_action)

        toc_action = QAction("&Table of Contents...", self)
        toc_action.triggered.connect(self._on_toc_editor)
        file_menu.addAction(toc_action)

        file_menu.addSeparator()

        import_action = QAction("&Import From...", self)
        import_action.triggered.connect(self._on_import)
        file_menu.addAction(import_action)

        export_action = QAction("&Export As...", self)
        export_action.triggered.connect(self._on_export)
        file_menu.addAction(export_action)

        file_menu.addSeparator()

        exit_action = QAction("&Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 3. Central Widget (Splitter)
        self.central_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        self.editor = EditorWidget(self)
        self.central_splitter.addWidget(self.editor)
        
        self.preview = KindlePreviewWidget(self)
        self.preview.setVisible(False) # Hidden by default
        self.central_splitter.addWidget(self.preview)
        
        # Set initial sizes (70% editor, 30% preview)
        self.central_splitter.setStretchFactor(0, 7)
        self.central_splitter.setStretchFactor(1, 3)
        
        self.setCentralWidget(self.central_splitter)

        self.view_menu = menubar.addMenu("&View")
        self._setup_view_menu(self.view_menu)

        help_menu = menubar.addMenu("&Help")
        # TODO: S7.3 (About)

        # 2. Status Bar
        self.statusBar().showMessage("Ready")
        self.stats_label = QLabel("Words: 0 | Chars: 0")
        self.statusBar().addPermanentWidget(self.stats_label)

        # 4. Style Panel (Dock)
        self.style_dock = QDockWidget("Styles", self)
        self.style_dock.setObjectName("style_dock")
        self.style_panel = StylePanel(self)
        self.style_dock.setWidget(self.style_panel)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.style_dock)
        
        # 4.1 Chapter Sidebar (Dock)
        self.chapter_dock = QDockWidget("Chapters", self)
        self.chapter_dock.setObjectName("chapter_dock")
        self.chapter_sidebar = ChapterSidebar(self)
        self.chapter_dock.setWidget(self.chapter_sidebar)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.chapter_dock)

        # Add toggles to View menu
        self.view_menu_styles_action = self.style_dock.toggleViewAction()
        self.view_menu_styles_action.setText("Style Panel")
        self.view_menu.addAction(self.view_menu_styles_action)
        
        self.view_menu_chapters_action = self.chapter_dock.toggleViewAction()
        self.view_menu_chapters_action.setText("Chapter Sidebar")
        self.view_menu.addAction(self.view_menu_chapters_action)

        # 5. Toolbar
        self.toolbar = EditorToolbar(self)
        self.addToolBar(self.toolbar)

    def _on_save(self):
        try:
            self.editor.sync_to_document(self.project.doc)
            self.project.save()
            self.is_dirty = False
            self._update_title()
            self.statusBar().showMessage("Project saved (backup created)", 3000)
        except Exception as e:
            logger.error("Failed to save project: %s", e)
            QMessageBox.critical(self, "Save Error", f"Could not save project: {e}")

    def _setup_view_menu(self, menu: QMenu):
        log_menu = menu.addMenu("Log Level")
        
        self.log_group = QActionGroup(self)
        self.log_group.setExclusive(True)

        for level in ["detailed", "light", "none"]:
            action = QAction(level.capitalize(), self, checkable=True)
            action.setData(level)
            if self.settings.log_level == level:
                action.setChecked(True)
            
            action.triggered.connect(self._on_log_level_changed)
            self.log_group.addAction(action)
            log_menu.addAction(action)
            
        menu.addSeparator()

        # Reader Preview Actions
        preview_action = QAction("Reader Preview", self, checkable=True)
        preview_action.setShortcut(QKeySequence("Ctrl+P"))
        preview_action.triggered.connect(self._on_reader_preview_toggled)
        menu.addAction(preview_action)
        
        theme_menu = menu.addMenu("Preview Theme")
        self.theme_group = QActionGroup(self)
        for theme_name in KINDLE_THEMES.keys():
            action = QAction(theme_name, self, checkable=True)
            action.setData(theme_name)
            if theme_name == "Paperwhite":
                action.setChecked(True)
            action.triggered.connect(self._on_preview_theme_changed)
            self.theme_group.addAction(action)
            theme_menu.addAction(action)

        menu.addSeparator()
        
        # Zoom Actions
        zoom_in_action = QAction("Zoom &In", self)
        zoom_in_action.setShortcut(QKeySequence.StandardKey.ZoomIn)
        zoom_in_action.triggered.connect(self.editor.zoomIn)
        menu.addAction(zoom_in_action)
        
        zoom_out_action = QAction("Zoom &Out", self)
        zoom_out_action.setShortcut(QKeySequence.StandardKey.ZoomOut)
        zoom_out_action.triggered.connect(self.editor.zoomOut)
        menu.addAction(zoom_out_action)
        
        reset_zoom_action = QAction("&Reset Zoom", self)
        reset_zoom_action.setShortcut(QKeySequence(Qt.Modifier.CTRL | Qt.Key.Key_0))
        reset_zoom_action.triggered.connect(lambda: self.editor.set_zoom_steps(0))
        menu.addAction(reset_zoom_action)

        menu.addSeparator()
        display_prefs_action = QAction("Display Preferences...", self)
        display_prefs_action.triggered.connect(self._on_display_prefs)
        menu.addAction(display_prefs_action)

    def _on_log_level_changed(self):
        action = self.sender()
        if action and action.isChecked():
            level = action.data()
            # Log at current level before switching
            logging.getLogger().info(f"Changing log level to: {level}")
            
            self.settings.log_level = level
            self.settings.save()
            setup_logging(level)
            
            # Log at new level after switching (if not none)
            logging.getLogger().warning(f"Log level is now {level}")
            
            self.statusBar().showMessage(f"Log level changed to {level}", 3000)

    def _on_autosave(self):
        """Auto-save the project if it's dirty."""
        if self.is_dirty:
            try:
                self.editor.sync_to_document(self.project.doc)
                self.project.save()
                self.is_dirty = False
                self._update_title()
                self.statusBar().showMessage("Auto-save complete", 3000)
                logger.info("Auto-saved project: %s", self.project.name)
            except Exception as e:
                logger.error("Auto-save failed: %s", e)

    def _restart_autosave_timer(self):
        """Restart the auto-save timer with the current interval."""
        self.autosave_timer.stop()
        if self.settings.autosave_interval_minutes > 0:
            ms = self.settings.autosave_interval_minutes * 60 * 1000
            self.autosave_timer.start(ms)
            logger.debug("Auto-save timer started: %d minutes", self.settings.autosave_interval_minutes)
        else:
            logger.debug("Auto-save is disabled (interval=0)")

    def closeEvent(self, event):
        if self.is_dirty:
            res = QMessageBox.warning(
                self, "Unsaved Changes",
                f"The project '{self.project.name}' has unsaved changes.\n\nDo you want to save them before exiting?",
                QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel
            )
            
            if res == QMessageBox.StandardButton.Save:
                self._on_save()
                if self.is_dirty: # Save failed
                    event.ignore()
                    return
            elif res == QMessageBox.StandardButton.Cancel:
                event.ignore()
                return

        # Save window geometry on close
        self.settings.window_width = self.width()
        self.settings.window_height = self.height()
        self.settings.save()
        logger.debug("Closing MainWindow, settings saved.")
        super().closeEvent(event)

    # --- File Menu Handlers ---

    def _on_new(self):
        from porto_write.ui.dialogs import ProjectPickerDialog
        picker = ProjectPickerDialog(self.settings, self)
        # picker._on_new_project() directly triggers NewProjectDialog
        picker._on_new_project()
        if picker.selected_project:
            self._load_project(picker.selected_project)

    def _on_open(self):
        from porto_write.ui.dialogs import ProjectPickerDialog
        picker = ProjectPickerDialog(self.settings, self)
        if picker.exec() == QDialog.Accepted and picker.selected_project:
            self._load_project(picker.selected_project)

    def _on_open_project_folder(self):
        path = QFileDialog.getExistingDirectory(self, "Select Project Folder", self.settings.projects_dir)
        if path:
            try:
                project = NovelProject.load(path)
                self._load_project(project)
            except Exception as e:
                logger.error("Failed to open project from %s: %s", path, e)
                QMessageBox.critical(self, "Error", f"Could not open project: {e}")

    def _on_save_as(self):
        """Clone current project to a new folder/title."""
        from porto_write.ui.dialogs import NewProjectDialog
        dlg = NewProjectDialog(self)
        dlg.setWindowTitle("Save Project As (Clone)")
        dlg.title_edit.setText(f"{self.project.doc.title} (Copy)")
        
        if dlg.exec() == QDialog.Accepted:
            data = dlg.get_data()
            try:
                # Create new project
                new_project = NovelProject.create(
                    projects_dir=self.settings.projects_dir,
                    title=data["title"],
                    author=data["author"],
                    max_backups=data["max_backups"]
                )
                # Overwrite doc with current content
                new_project.doc = self.project.doc
                new_project.save()
                
                self._load_project(new_project)
                self.statusBar().showMessage(f"Project cloned to: {new_project.name}", 3000)
            except Exception as e:
                logger.error("Save As failed: %s", e)
                QMessageBox.critical(self, "Error", f"Could not clone project: {e}")

    def _on_metadata(self):
        """Show dialog to edit project-wide metadata."""
        from porto_write.ui.dialogs import MetadataDialog
        cover_rel = self.project.doc.get_metadata("cover_image")
        
        dlg = MetadataDialog(
            self.project.doc,
            cover_rel,
            self
        )
        
        if dlg.exec() == QDialog.Accepted:
            data = dlg.get_data()
            self.project.doc.title = data["title"]
            self.project.doc.subtitle = data["subtitle"]
            self.project.doc.author = data["author"]
            self.project.doc.series_name = data["series_name"]
            self.project.doc.series_number = data["series_number"]
            self.project.doc.publisher = data["publisher"]
            self.project.doc.isbn = data["isbn"]
            self.project.doc.keywords = data["keywords"]
            self.project.doc.description = data["description"]
            
            if data["new_cover_path"]:
                try:
                    self.project.set_cover(data["new_cover_path"])
                except Exception as e:
                    logger.error("Failed to set cover image: %s", e)
                    QMessageBox.warning(self, "Cover Image Error", f"Could not set cover: {e}")
            else:
                self.project.save()
            
            self._update_title()
            self.statusBar().showMessage("Metadata updated", 3000)

    def _on_toc_editor(self):
        """Show dialog to edit the Table of Contents."""
        from porto_write.ui.dialogs import TocEditorDialog
        
        # Ensure TOC is populated if it's the first time
        if not self.project.doc.toc:
            self.project.doc.refresh_toc()
            
        dlg = TocEditorDialog(self.project.doc, self)
        if dlg.exec() == QDialog.Accepted:
            self.project.save()
            self.statusBar().showMessage("Table of Contents saved", 3000)

    def _refresh_ui(self):
        """Refresh all UI components to reflect current document state."""
        self.editor.load_document(self.project.doc)
        self.style_panel.refresh(self.project.doc.styles)
        self.toolbar.refresh_styles(self.project.doc.styles.names())
        self.chapter_sidebar.refresh([c.title for c in self.project.doc.chapters])
        self._update_title()

    def _on_import(self):
        """Import a document from EPUB, MD, or DOCX."""
        filters = "EPUB Document (*.epub);;Markdown Document (*.md);;Word Document (*.docx)"
        file_path, selected_filter = QFileDialog.getOpenFileName(
            self, "Import Document", self.settings.last_directory, filters
        )

        if file_path:
            self.settings.last_directory = os.path.dirname(file_path)
            self.settings.save()

            try:
                if ".epub" in selected_filter:
                    imported_doc = import_epub(file_path)
                elif ".md" in selected_filter:
                    imported_doc = import_md(file_path)
                elif ".docx" in selected_filter:
                    imported_doc = import_docx(file_path)
                else:
                    raise ValueError("Unsupported file format")

                self.project.doc = imported_doc
                self.project.save()
                self._refresh_ui()
                self.statusBar().showMessage(f"Imported from: {os.path.basename(file_path)}", 5000)
            except Exception as e:
                logger.error("Import failed: %s", e)
                QMessageBox.critical(self, "Import Error", f"Failed to import: {e}")

    def _on_export(self):
        """Export the current document to EPUB, MD, or DOCX."""
        filters = "EPUB Document (*.epub);;Markdown Document (*.md);;Word Document (*.docx)"
        file_path, selected_filter = QFileDialog.getSaveFileName(
            self, "Export Document", self.settings.last_directory, filters
        )
        
        if file_path:
            self.settings.last_directory = os.path.dirname(file_path)
            self.settings.save()
            
            try:
                if ".epub" in selected_filter:
                    from porto_write.ui.dialogs import ValidationResultDialog
                    result = export_epub(self.project.doc, file_path, project_dir=self.project.project_dir)
                    dlg = ValidationResultDialog(result, file_path, self)
                    dlg.exec()
                elif ".md" in selected_filter:
                    export_md(self.project.doc, file_path)
                elif ".docx" in selected_filter:
                    export_docx(self.project.doc, file_path)
                
                self.statusBar().showMessage(f"Exported to: {os.path.basename(file_path)}", 5000)
            except Exception as e:
                logger.error("Export failed: %s", e)
                QMessageBox.critical(self, "Export Error", f"Failed to export: {e}")

    def _load_project(self, project: NovelProject):
        """Switch to a different project and refresh the UI."""
        if self.is_dirty:
            # We should ideally prompt here, but the dialogs usually handle 
            # the 'Open' flow which replaces the current window's project.
            pass
            
        self.project = project
        self.editor.load_document(self.project.doc)
        self.style_panel.refresh(self.project.doc.styles)
        self.toolbar.refresh_styles(self.project.doc.styles.names())
        self.chapter_sidebar.refresh([c.title for c in self.project.doc.chapters])
        
        self.is_dirty = False
        self._update_title()
        
        # Update settings
        self.settings.add_recent_file(project.project_dir)
        self._update_recent_projects_menu()
        
        logger.info("Switched to project: %s", project.name)

    def _update_recent_projects_menu(self):
        """Dynamically rebuild the Recent Projects submenu."""
        self.recent_menu.clear()
        recent_paths = self.settings.recent_files
        
        if not recent_paths:
            action = self.recent_menu.addAction("No recent projects")
            action.setEnabled(False)
            return

        for path in recent_paths:
            name = os.path.basename(path)
            action = QAction(name, self)
            action.setData(path)
            action.triggered.connect(self._on_recent_project_triggered)
            self.recent_menu.addAction(action)

    def _on_recent_project_triggered(self):
        action = self.sender()
        if action:
            path = action.data()
            try:
                project = NovelProject.load(path)
                self._load_project(project)
            except Exception as e:
                logger.error("Failed to open recent project from %s: %s", path, e)
                QMessageBox.critical(self, "Error", f"Could not open recent project: {e}")
                # Optional: remove from settings if it doesn't exist
                if not os.path.exists(path):
                    # self.settings.recent_files.remove(path)
                    pass

    def _on_structure_changed(self):
        """Called when the document structure (chapters) might have changed."""
        # Refresh the sidebar list
        titles = []
        block = self.editor.document().begin()
        while block.isValid():
            style_name = block.blockFormat().property(STYLE_NAME_PROPERTY)
            if style_name == "ChapterHeader":
                titles.append(block.text())
            block = block.next()
        
        # Only refresh if titles changed to avoid UI flickering/selection loss
        # (This is a simple comparison, could be optimized)
        self.chapter_sidebar.refresh(titles)

    # --- Style Management Handlers ---

    def _on_style_added(self, data: dict):
        from porto_write.styles import StyleDefinition
        new_style = StyleDefinition(**data)
        self.project.doc.add_style(new_style)
        self.style_panel.refresh(self.project.doc.styles)
        self.toolbar.refresh_styles(self.project.doc.styles.names())
        self.is_dirty = True
        self._update_title()

    def _on_style_updated(self, old_name: str, data: dict):
        new_name = data["name"]
        style = self.project.doc.styles.get(old_name)
        if not style: return

        # Update properties
        for k, v in data.items():
            setattr(style, k, v)

        if old_name != new_name:
            self.project.doc.rename_style(old_name, new_name)
        
        # Refresh UI
        self.style_panel.refresh(self.project.doc.styles)
        self.toolbar.refresh_styles(self.project.doc.styles.names())
        self.editor.refresh_styling()
        self._update_preview()
        
        self.is_dirty = True
        self._update_title()

    def _on_style_deleted(self, name: str):
        # First, revert blocks in the document model
        for chapter in self.project.doc.chapters:
            for block in chapter.blocks:
                if block.style_name == name:
                    block.style_name = "Body"
        
        # Remove from registry
        self.project.doc.remove_style(name)
        
        # Refresh UI
        self.style_panel.refresh(self.project.doc.styles)
        self.toolbar.refresh_styles(self.project.doc.styles.names())
        self.editor.refresh_styling()
        self._update_preview()
        
        self.is_dirty = True
        self._update_title()
