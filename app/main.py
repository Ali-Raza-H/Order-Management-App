# Run with: python -m app.main
import sys

from PyQt5.QtWidgets import QApplication, QMessageBox

from app.config import STYLES_PATH
from app.data.init_db import ensure_db_initialized
from app.ui.window import AppWindow


def main():
    app = QApplication(sys.argv)

    try:
        ensure_db_initialized()
    except Exception as exc:
        QMessageBox.critical(
            None,
            "Database Error",
            f"Failed to initialize the database.\n\nDetails: {exc}",
        )
        return 1

    if STYLES_PATH.exists():
        app.setStyleSheet(STYLES_PATH.read_text())

    window = AppWindow()
    window.show()
    return app.exec_()


if __name__ == "__main__":
    raise SystemExit(main())
