from PySide6.QtWidgets import QListWidget, QListWidgetItem
from PySide6.QtCore import Signal, Qt

class ChapterSidebar(QListWidget):
    """Sidebar widget to display and navigate project chapters."""
    
    chapter_selected = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.setStyleSheet("""
            QListWidget {
                border: none;
                background-color: transparent;
                outline: none;
            }
            QListWidget::item {
                padding: 10px 15px;
                border-bottom: 1px solid #eee;
                color: #2c3e50;
            }
            QListWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
            QListWidget::item:hover:!selected {
                background-color: #f5f5f5;
            }
        """)
        self.itemClicked.connect(self._on_item_clicked)

    def refresh(self, chapter_titles: list[str]):
        """Repopulate the list with the given chapter titles."""
        self.blockSignals(True)
        self.clear()
        for title in chapter_titles:
            item = QListWidgetItem(title)
            self.addItem(item)
        self.blockSignals(False)

    def select_chapter(self, index: int):
        """Highlight the chapter at the given index without emitting signals."""
        if 0 <= index < self.count():
            self.blockSignals(True)
            self.setCurrentRow(index)
            self.blockSignals(False)

    def _on_item_clicked(self, item):
        index = self.row(item)
        self.chapter_selected.emit(index)
