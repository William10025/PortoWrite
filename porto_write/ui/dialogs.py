import os
import logging
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, 
    QListWidget, QListWidgetItem, QLabel, QLineEdit, QFormLayout, 
    QSpinBox, QMessageBox, QFileDialog, QComboBox, 
    QFontComboBox, QColorDialog, QCheckBox, QDoubleSpinBox, QDialogButtonBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QTextEdit
)
from PySide6.QtGui import QColor, QPalette, QFontDatabase, QFont
from PySide6.QtCore import Qt
from porto_write.constants import KINDLE_FONTS
from porto_write.project import ProjectManager, NovelProject
from porto_write.settings import AppSettings
from porto_write.styles import StyleDefinition
from porto_write.epub_validator import ValidationResult
from porto_write.toc import TocEntry

logger = logging.getLogger(__name__)

class TocEditorDialog(QDialog):
    """Dialog to view and edit the Table of Contents."""

    def __init__(self, doc, parent=None):
        super().__init__(parent)
        self.doc = doc
        self.setWindowTitle("Table of Contents Editor")
        self.setMinimumSize(600, 500)
        self._setup_ui()
        self._populate_table()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("<b>Generated Table of Contents</b>"))
        layout.addWidget(QLabel("Authors can rename entries for the published book. Changes here do not affect the main text."))
        
        # Table
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Level", "Original Text", "TOC Display Text"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        
        # Buttons
        btns = QHBoxLayout()
        
        refresh_btn = QPushButton("Regenerate from Headings")
        refresh_btn.setToolTip("Rescan document for chapters and heading styles. Warning: This will overwrite manual renames.")
        refresh_btn.clicked.connect(self._on_regenerate)
        btns.addWidget(refresh_btn)
        
        btns.addStretch()
        
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self._on_save)
        save_btn.setDefault(True)
        btns.addWidget(save_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btns.addWidget(cancel_btn)
        
        layout.addLayout(btns)

    def _populate_table(self):
        self.table.setRowCount(0)
        for i, entry in enumerate(self.doc.toc):
            self.table.insertRow(i)
            
            # Level (Read-only)
            level_item = QTableWidgetItem(str(entry.level))
            level_item.setFlags(level_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            level_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 0, level_item)
            
            # Original Text (Read-only)
            orig_item = QTableWidgetItem(entry.text)
            orig_item.setFlags(orig_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            orig_item.setForeground(QColor("#777"))
            self.table.setItem(i, 1, orig_item)
            
            # Display Text (Editable)
            display_item = QTableWidgetItem(entry.text)
            self.table.setItem(i, 2, display_item)

    def _on_regenerate(self):
        res = QMessageBox.question(
            self, "Regenerate TOC",
            "This will rescan your document for all headings. Any manual renames in this table will be lost.\n\nContinue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if res == QMessageBox.StandardButton.Yes:
            self.doc.refresh_toc()
            self._populate_table()

    def _on_save(self):
        # Update doc.toc from table
        for i in range(self.table.rowCount()):
            new_text = self.table.item(i, 2).text().strip()
            if i < len(self.doc.toc):
                self.doc.toc[i].text = new_text
        
        self.accept()

class ValidationResultDialog(QDialog):
    """Dialog to display EPUB validation results."""

    def __init__(self, result: ValidationResult, file_path: str, parent=None):
        super().__init__(parent)
        self.result = result
        self.file_path = file_path
        self.setWindowTitle("EPUB Validation Report")
        self.setMinimumSize(500, 400)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Status Header
        status_layout = QHBoxLayout()
        icon_label = QLabel()
        if self.result.is_valid:
            icon_label.setText("✅")
            status_text = "<b>Validation PASSED</b>"
            status_color = "#27ae60"
        else:
            icon_label.setText("❌")
            status_text = "<b>Validation FAILED</b>"
            status_color = "#c0392b"
            
        status_label = QLabel(status_text)
        status_label.setStyleSheet(f"color: {status_color}; font-size: 16px;")
        status_layout.addWidget(icon_label)
        status_layout.addWidget(status_label)
        status_layout.addStretch()
        layout.addLayout(status_layout)
        
        layout.addWidget(QLabel(f"File: {os.path.basename(self.file_path)}"))
        
        # Summary
        summary = f"Errors: {len(self.result.errors)} | Warnings: {len(self.result.warnings)}"
        layout.addWidget(QLabel(summary))
        
        # Results List
        self.list_widget = QListWidget()
        for err in self.result.errors:
            item = QListWidgetItem(f"ERROR: {err}")
            item.setForeground(QColor("#c0392b"))
            self.list_widget.addItem(item)
            
        for warn in self.result.warnings:
            item = QListWidgetItem(f"WARNING: {warn}")
            item.setForeground(QColor("#f39c12"))
            self.list_widget.addItem(item)
            
        if not self.result.errors and not self.result.warnings:
            self.list_widget.addItem("No issues found. Your EPUB is compliant.")
            
        layout.addWidget(self.list_widget)
        
        # Buttons
        btns = QHBoxLayout()
        
        save_btn = QPushButton("Save Report...")
        save_btn.clicked.connect(self._on_save_report)
        btns.addWidget(save_btn)
        
        btns.addStretch()
        
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept)
        ok_btn.setDefault(True)
        btns.addWidget(ok_btn)
        
        layout.addLayout(btns)

    def _on_save_report(self):
        report_path, _ = QFileDialog.getSaveFileName(
            self, "Save Validation Report", 
            os.path.splitext(self.file_path)[0] + "_validation.txt",
            "Text Files (*.txt)"
        )
        if report_path:
            try:
                with open(report_path, "w", encoding="utf-8") as f:
                    f.write(f"EPUB Validation Report for: {self.file_path}\n")
                    f.write(f"Result: {'PASS' if self.result.is_valid else 'FAIL'}\n")
                    f.write("-" * 40 + "\n\n")

                    f.write(f"ERRORS ({len(self.result.errors)}):\n")
                    for err in self.result.errors:
                        f.write(f"  - {err}\n")

                    f.write(f"\nWARNINGS ({len(self.result.warnings)}):\n")
                    for warn in self.result.warnings:
                        f.write(f"  - {warn}\n")

                QMessageBox.information(self, "Success", f"Report saved to: {os.path.basename(report_path)}")

            except Exception as e:
                logger.error("Failed to save report: %s", e)
                QMessageBox.critical(self, "Error", f"Failed to save report: {e}")

class DisplayPreferencesDialog(QDialog):
    """Dialog for customizing editor font and colors."""

    def __init__(self, parent, current_font, current_text_color, current_bg_color, 
                 current_m_left, current_m_right, dynamic_enabled, max_width):
        super().__init__(parent)
        self.setWindowTitle("Display Preferences")
        self.setMinimumWidth(400)
        
        self.font_name = current_font
        self.text_color = QColor(current_text_color)
        self.bg_color = QColor(current_bg_color)
        self.m_left = current_m_left
        self.m_right = current_m_right
        self.dynamic_enabled = dynamic_enabled
        self.max_width = max_width
        
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()
        
        # 1. Font
        self.font_combo = QComboBox()
        # Add Kindle fonts first
        self.font_combo.addItem("--- Kindle Native Fonts ---")
        self.font_combo.model().item(0).setEnabled(False)
        for f in KINDLE_FONTS:
            self.font_combo.addItem(f)
            
        self.font_combo.addItem("--- System Fonts ---")
        self.font_combo.model().item(len(KINDLE_FONTS) + 1).setEnabled(False)
        
        # Add all system fonts using the stable QFontDatabase
        font_db = QFontDatabase()
        all_fonts = font_db.families()
        for family in all_fonts:
            self.font_combo.addItem(family)
            
        idx = self.font_combo.findText(self.font_name)
        if idx >= 0:
            self.font_combo.setCurrentIndex(idx)
        form.addRow("Editor Font:", self.font_combo)
        
        # 2. Text Color
        self.text_color_btn = QPushButton()
        self._update_color_button(self.text_color_btn, self.text_color)
        self.text_color_btn.clicked.connect(self._pick_text_color)
        form.addRow("Text Color:", self.text_color_btn)
        
        # 3. Background Color
        self.bg_color_btn = QPushButton()
        self._update_color_button(self.bg_color_btn, self.bg_color)
        self.bg_color_btn.clicked.connect(self._pick_bg_color)
        form.addRow("Background Color:", self.bg_color_btn)
        
        # 4. Margins
        self.m_left_spin = QSpinBox()
        self.m_left_spin.setRange(0, 500)
        self.m_left_spin.setValue(self.m_left)
        form.addRow("Min Left Margin (px):", self.m_left_spin)
        
        self.m_right_spin = QSpinBox()
        self.m_right_spin.setRange(0, 500)
        self.m_right_spin.setValue(self.m_right)
        form.addRow("Min Right Margin (px):", self.m_right_spin)
        
        # 5. Dynamic Centering
        self.dynamic_cb = QCheckBox("Enable Dynamic Centering (Kindle style)")
        self.dynamic_cb.setChecked(self.dynamic_enabled)
        form.addRow(self.dynamic_cb)
        
        self.max_width_spin = QSpinBox()
        self.max_width_spin.setRange(200, 2000)
        self.max_width_spin.setValue(self.max_width)
        self.max_width_spin.setEnabled(self.dynamic_enabled)
        self.dynamic_cb.toggled.connect(self.max_width_spin.setEnabled)
        form.addRow("Max Content Width (px):", self.max_width_spin)
        
        layout.addLayout(form)
        
        # Buttons
        btns = QHBoxLayout()
        ok_btn = QPushButton("Save")
        ok_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btns.addStretch()
        btns.addWidget(ok_btn)
        btns.addWidget(cancel_btn)
        layout.addLayout(btns)

    def _update_color_button(self, btn, color):
        btn.setStyleSheet(f"background-color: {color.name()}; border: 1px solid #888;")
        btn.setText(color.name())

    def _pick_text_color(self):
        color = QColorDialog.getColor(self.text_color, self, "Select Text Color")
        if color.isValid():
            self.text_color = color
            self._update_color_button(self.text_color_btn, color)

    def _pick_bg_color(self):
        color = QColorDialog.getColor(self.bg_color, self, "Select Background Color")
        if color.isValid():
            self.bg_color = color
            self._update_color_button(self.bg_color_btn, color)

    def get_data(self):
        return {
            "font": self.font_combo.currentText(),
            "text_color": self.text_color.name(),
            "bg_color": self.bg_color.name(),
            "m_left": self.m_left_spin.value(),
            "m_right": self.m_right_spin.value(),
            "dynamic_margins": self.dynamic_cb.isChecked(),
            "max_content_width": self.max_width_spin.value()
        }

class ProjectPickerDialog(QDialog):
    """Dialog to pick an existing project or create a new one on startup."""

    def __init__(self, settings: AppSettings, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.manager = ProjectManager(self.settings.projects_dir)
        self.selected_project: NovelProject | None = None
        
        self.setWindowTitle("PortoWrite — Project Picker")
        self.setMinimumSize(400, 300)
        
        self._setup_ui()
        self._refresh_list()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("Select a project to open:"))
        
        self.project_list = QListWidget()
        self.project_list.itemDoubleClicked.connect(self._on_open_selected)
        layout.addWidget(self.project_list)
        
        btn_layout = QHBoxLayout()
        
        new_btn = QPushButton("New Project...")
        new_btn.clicked.connect(self._on_new_project)
        btn_layout.addWidget(new_btn)
        
        open_disk_btn = QPushButton("Open from Disk...")
        open_disk_btn.clicked.connect(self._on_open_from_disk)
        btn_layout.addWidget(open_disk_btn)
        
        layout.addLayout(btn_layout)
        
        # Action buttons
        actions = QHBoxLayout()
        self.open_btn = QPushButton("Open")
        self.open_btn.clicked.connect(self._on_open_selected)
        self.open_btn.setDefault(True)
        
        cancel_btn = QPushButton("Exit")
        cancel_btn.clicked.connect(self.reject)
        
        actions.addStretch()
        actions.addWidget(cancel_btn)
        actions.addWidget(self.open_btn)
        layout.addLayout(actions)

    def _refresh_list(self):
        self.project_list.clear()
        projects = self.manager.list_projects()
        for p in projects:
            self.project_list.addItem(p)
        
        if self.project_list.count() > 0:
            self.project_list.setCurrentRow(0)
            self.open_btn.setEnabled(True)
        else:
            self.open_btn.setEnabled(False)

    def _on_open_selected(self):
        item = self.project_list.currentItem()
        if not item:
            return
        
        name = item.text()
        try:
            self.selected_project = self.manager.open_project(name)
            self.accept()
        except Exception as e:
            logger.error("Failed to open project %s: %s", name, e)
            QMessageBox.critical(self, "Error", f"Could not open project: {e}")

    def _on_new_project(self):
        dlg = NewProjectDialog(self)
        if dlg.exec() == QDialog.Accepted:
            data = dlg.get_data()
            try:
                self.selected_project = self.manager.create_project(
                    title=data["title"],
                    author=data["author"],
                    max_backups=data["max_backups"]
                )
                self.accept()
            except Exception as e:
                logger.error("Failed to create project: %s", e)
                QMessageBox.critical(self, "Error", f"Could not create project: {e}")

    def _on_open_from_disk(self):
        path = QFileDialog.getExistingDirectory(self, "Select Project Folder", self.settings.projects_dir)
        if path:
            try:
                self.selected_project = self.manager.open_project_by_path(path)
                self.accept()
            except Exception as e:
                logger.error("Failed to open project from %s: %s", path, e)
                QMessageBox.critical(self, "Error", f"That folder does not appear to be a valid PortoWrite project.\n\n({e})")


class NewProjectDialog(QDialog):
    """Small dialog to prompt for new project details."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create New Project")
        
        layout = QFormLayout(self)
        
        self.title_edit = QLineEdit()
        layout.addRow("Novel Title:", self.title_edit)
        
        self.author_edit = QLineEdit()
        layout.addRow("Author:", self.author_edit)
        
        self.backups_spin = QSpinBox()
        self.backups_spin.setRange(1, 100)
        self.backups_spin.setValue(10)
        layout.addRow("Max Backups:", self.backups_spin)
        
        btns = QHBoxLayout()
        ok_btn = QPushButton("Create")
        ok_btn.clicked.connect(self.accept)
        ok_btn.setDefault(True)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        
        btns.addStretch()
        btns.addWidget(cancel_btn)
        btns.addWidget(ok_btn)
        layout.addRow(btns)

    def get_data(self):
        return {
            "title": self.title_edit.text().strip() or "Untitled",
            "author": self.author_edit.text().strip(),
            "max_backups": self.backups_spin.value()
        }


class MetadataDialog(QDialog):
    """Dialog to edit project-wide metadata including title, author, and cover."""

    def __init__(self, doc, cover_rel_path, parent=None):
        super().__init__(parent)
        self.doc = doc
        self.setWindowTitle("Project Metadata")
        self.setMinimumWidth(500)
        self.setMinimumHeight(600)
        self.new_cover_path = None
        
        layout = QVBoxLayout(self)
        form = QFormLayout()
        
        self.title_edit = QLineEdit(self.doc.title)
        form.addRow("Novel Title:", self.title_edit)

        self.subtitle_edit = QLineEdit(self.doc.subtitle)
        form.addRow("Subtitle:", self.subtitle_edit)
        
        self.author_edit = QLineEdit(self.doc.author)
        form.addRow("Author:", self.author_edit)

        series_layout = QHBoxLayout()
        self.series_name_edit = QLineEdit(self.doc.series_name)
        self.series_number_spin = QSpinBox()
        self.series_number_spin.setRange(0, 999)
        self.series_number_spin.setValue(self.doc.series_number)
        series_layout.addWidget(self.series_name_edit, 3)
        series_layout.addWidget(QLabel("#"), 0)
        series_layout.addWidget(self.series_number_spin, 1)
        form.addRow("Series:", series_layout)

        self.publisher_edit = QLineEdit(self.doc.publisher)
        form.addRow("Publisher:", self.publisher_edit)

        self.isbn_edit = QLineEdit(self.doc.isbn)
        form.addRow("ISBN:", self.isbn_edit)

        self.keywords_edit = QLineEdit(", ".join(self.doc.keywords))
        form.addRow("Keywords:", self.keywords_edit)
        
        self.description_edit = QTextEdit()
        self.description_edit.setPlainText(self.doc.description)
        self.description_edit.setMaximumHeight(100)
        form.addRow("Description:", self.description_edit)
        
        cover_layout = QHBoxLayout()
        self.cover_label = QLabel(cover_rel_path or "None")
        self.cover_label.setStyleSheet("color: #666; font-style: italic;")
        cover_layout.addWidget(self.cover_label)
        
        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self._on_browse)
        cover_layout.addWidget(browse_btn)
        
        form.addRow("Cover Image:", cover_layout)
        
        layout.addLayout(form)
        
        # Action buttons
        btns = QHBoxLayout()
        ok_btn = QPushButton("Save")
        ok_btn.clicked.connect(self.accept)
        ok_btn.setDefault(True)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        
        btns.addStretch()
        btns.addWidget(ok_btn)
        btns.addWidget(cancel_btn)
        layout.addLayout(btns)

    def _on_browse(self):
        filters = "Images (*.jpg *.jpeg *.png)"
        path, _ = QFileDialog.getOpenFileName(self, "Select Cover Image", "", filters)
        if path:
            self.new_cover_path = path
            self.cover_label.setText(os.path.basename(path) + " (Selected)")
            self.cover_label.setStyleSheet("color: #27ae60; font-weight: bold; font-style: normal;")

    def get_data(self):
        keywords = [k.strip() for k in self.keywords_edit.text().split(",") if k.strip()]
        return {
            "title": self.title_edit.text().strip(),
            "subtitle": self.subtitle_edit.text().strip(),
            "author": self.author_edit.text().strip(),
            "series_name": self.series_name_edit.text().strip(),
            "series_number": self.series_number_spin.value(),
            "publisher": self.publisher_edit.text().strip(),
            "isbn": self.isbn_edit.text().strip(),
            "keywords": keywords,
            "description": self.description_edit.toPlainText().strip(),
            "new_cover_path": self.new_cover_path
        }


class StyleEditorDialog(QDialog):
    """Dialog for editing a single style definition."""

    def __init__(self, style: StyleDefinition, is_builtin: bool, parent=None):
        super().__init__(parent)
        self.style = style
        self.is_builtin = is_builtin
        self.setWindowTitle(f"Edit Style: {style.name}")
        self.setMinimumWidth(450)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        # 1. Name
        self.name_edit = QLineEdit(self.style.name)
        self.name_edit.setEnabled(not self.is_builtin)
        form.addRow("Style Name:", self.name_edit)

        # 2. Font
        self.font_combo = QFontComboBox()
        self.font_combo.setCurrentFont(self.style.font_family)
        form.addRow("Font Family:", self.font_combo)

        self.size_spin = QSpinBox()
        self.size_spin.setRange(8, 72)
        self.size_spin.setValue(int(self.style.font_size))
        form.addRow("Font Size (pt):", self.size_spin)

        # 3. Attributes
        checks = QHBoxLayout()
        self.bold_cb = QCheckBox("Bold")
        self.bold_cb.setChecked(self.style.bold)
        self.italic_cb = QCheckBox("Italic")
        self.italic_cb.setChecked(self.style.italic)
        self.underline_cb = QCheckBox("Underline")
        self.underline_cb.setChecked(self.style.underline)
        checks.addWidget(self.bold_cb)
        checks.addWidget(self.italic_cb)
        checks.addWidget(self.underline_cb)
        form.addRow("Style:", checks)

        # 4. Alignment
        self.align_combo = QComboBox()
        self.align_combo.addItems(["Left", "Center", "Right", "Justify"])
        idx = self.align_combo.findText(self.style.alignment.capitalize())
        if idx >= 0:
            self.align_combo.setCurrentIndex(idx)
        form.addRow("Alignment:", self.align_combo)

        # 5. Line Height
        self.lh_spin = QDoubleSpinBox()
        self.lh_spin.setRange(1.0, 3.0)
        self.lh_spin.setSingleStep(0.1)
        self.lh_spin.setValue(self.style.line_height)
        form.addRow("Line Height:", self.lh_spin)

        # 6. Spacing
        self.before_spin = QSpinBox()
        self.before_spin.setRange(0, 100)
        self.before_spin.setValue(self.style.space_before)
        form.addRow("Space Before (pt):", self.before_spin)

        self.after_spin = QSpinBox()
        self.after_spin.setRange(0, 100)
        self.after_spin.setValue(self.style.space_after)
        form.addRow("Space After (pt):", self.after_spin)

        # 7. Page Breaks
        pb_layout = QHBoxLayout()
        self.pb_before_cb = QCheckBox("Before")
        self.pb_before_cb.setChecked(self.style.page_break_before)
        self.pb_after_cb = QCheckBox("After")
        self.pb_after_cb.setChecked(self.style.page_break_after)
        pb_layout.addWidget(self.pb_before_cb)
        pb_layout.addWidget(self.pb_after_cb)
        form.addRow("Page Break:", pb_layout)

        layout.addLayout(form)

        # Buttons
        btns = QHBoxLayout()
        ok_btn = QPushButton("Apply")
        ok_btn.clicked.connect(self.accept)
        ok_btn.setDefault(True)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btns.addStretch()
        btns.addWidget(ok_btn)
        btns.addWidget(cancel_btn)
        layout.addLayout(btns)

    def get_data(self) -> dict:
        return {
            "name": self.name_edit.text().strip(),
            "font_family": self.font_combo.currentFont().family(),
            "font_size": self.size_spin.value(),
            "bold": self.bold_cb.isChecked(),
            "italic": self.italic_cb.isChecked(),
            "underline": self.underline_cb.isChecked(),
            "alignment": self.align_combo.currentText().lower(),
            "line_height": self.lh_spin.value(),
            "space_before": self.before_spin.value(),
            "space_after": self.after_spin.value(),
            "page_break_before": self.pb_before_cb.isChecked(),
            "page_break_after": self.pb_after_cb.isChecked(),
        }
