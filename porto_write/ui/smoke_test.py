import logging

logger = logging.getLogger(__name__)

def run_ui_smoke_test() -> bool:
    """Run basic UI smoke tests. Skipped in non-GUI test mode."""
    try:
        from PySide6.QtWidgets import QApplication
        import sys

        app = QApplication.instance()
        if not app:
            app = QApplication(sys.argv)

        from porto_write.ui.main_window import MainWindow
        from porto_write.document import PortoDocument

        doc = PortoDocument(title="Smoke Test", author="Tester")
        window = MainWindow()
        window.load_document(doc)

        logger.debug("UI smoke test: MainWindow initialized and document loaded")
        return True

    except Exception as e:
        logger.error("UI smoke test failed: %s", e)
        return False
