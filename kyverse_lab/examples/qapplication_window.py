"""
Kyverse Lab — QApplication & MainWindow demo
Run with:  python examples/qapplication_window.py
"""
import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QLabel, QPushButton,
)
from PySide6.QtCore import Qt

QSS = """
QMainWindow, QWidget { background: #0d0b1a; color: #e8e0ff;
    font-family: 'Inter', 'Segoe UI', Arial; }
QStatusBar { background: #0f0d22; color: #504878; font-size: 11px; }
"""


class DemoWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QApplication & MainWindow — Demo")
        self.resize(420, 300)

        # Every QMainWindow needs a central widget
        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(16)

        title = QLabel("Hello from QMainWindow!")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(
            "font-size: 20px; font-weight: 700; color: #a78bfa;"
        )
        layout.addWidget(title)

        body = QLabel(
            "There is exactly one QApplication keeping\n"
            "this event loop alive. When this window\n"
            "closes, app.exec() returns and Python exits."
        )
        body.setAlignment(Qt.AlignCenter)
        body.setStyleSheet("color: #9d91cc; font-size: 13px; line-height: 160%;")
        layout.addWidget(body)

        close_btn = QPushButton("Close Window")
        close_btn.setFixedWidth(160)
        close_btn.setFixedHeight(36)
        close_btn.setStyleSheet("""
            QPushButton {
                background: #7c5ff7; color: white;
                border: none; border-radius: 8px;
                font-size: 13px; font-weight: 600;
            }
            QPushButton:hover { background: #9b7dff; }
        """)
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn, alignment=Qt.AlignCenter)

        self.statusBar().showMessage(
            "QApplication event loop is running…  |  "
            "Close this window to exit."
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)   # ← must exist before any widget
    app.setStyleSheet(QSS)
    window = DemoWindow()
    window.show()
    sys.exit(app.exec())           # ← blocks here until all windows close
