import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from app import KyverseLabWindow
from ui.theme import app_stylesheet


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Kyverse Lab")
    app.setOrganizationName("Kyverse")
    app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps)
    app.setStyleSheet(app_stylesheet())

    window = KyverseLabWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
