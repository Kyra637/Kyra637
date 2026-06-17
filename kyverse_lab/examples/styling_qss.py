"""
Kyverse Lab — Styling & QSS demo
Run with:  python examples/styling_qss.py
"""
import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout,
    QLabel, QPushButton, QLineEdit,
)
from PySide6.QtCore import Qt

# All styling lives here — like a CSS file for your app
QSS = """
QWidget {
    background-color: #0d0b1a;
    color: #e8e0ff;
    font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}

/* Target by object name with # */
QLabel#title {
    font-size: 20px;
    font-weight: 700;
    color: #a78bfa;
}
QLabel#subtitle {
    color: #9d91cc;
    font-size: 12px;
}

/* All QPushButtons */
QPushButton {
    background: #7c5ff7;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 20px;
    font-weight: 600;
}
QPushButton:hover {
    background: #9b7dff;
}
QPushButton:pressed {
    background: #3b2f7a;
}

/* Ghost variant using a property */
QPushButton[variant="ghost"] {
    background: transparent;
    color: #9d91cc;
    border: 1px solid #231e42;
}
QPushButton[variant="ghost"]:hover {
    border-color: #7c5ff7;
    color: #e8e0ff;
}

/* Input field */
QLineEdit {
    background: #1c1836;
    border: 1px solid #231e42;
    border-radius: 7px;
    padding: 7px 12px;
    color: #e8e0ff;
    selection-background-color: #3b2f7a;
}
QLineEdit:focus {
    border-color: #7c5ff7;
}
"""


class StyleDemo(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Styling & QSS — Demo")
        self.resize(380, 320)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(14)
        layout.setAlignment(Qt.AlignTop)

        title = QLabel("QSS Styling Demo")
        title.setObjectName("title")       # ← matches QLabel#title in QSS
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("Styles are defined in a QSS string — like CSS.")
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)

        field = QLineEdit()
        field.setPlaceholderText("Type here — focus changes border color…")
        layout.addWidget(field)

        filled_btn = QPushButton("Filled Button")
        layout.addWidget(filled_btn)

        ghost_btn = QPushButton("Ghost Button")
        ghost_btn.setProperty("variant", "ghost")   # ← enables [variant="ghost"] selector
        layout.addWidget(ghost_btn)

        layout.addStretch()

        tip = QLabel(
            "Open this file and edit the QSS string\n"
            "at the top to see changes instantly on re-run."
        )
        tip.setAlignment(Qt.AlignCenter)
        tip.setStyleSheet("color: #504878; font-size: 11px; font-style: italic;")
        layout.addWidget(tip)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(QSS)    # ← applied globally to the whole app
    w = StyleDemo()
    w.show()
    sys.exit(app.exec())
