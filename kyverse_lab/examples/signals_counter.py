"""
Kyverse Lab — Signals & Slots demo
Run with:  python examples/signals_counter.py
"""
import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel,
)
from PySide6.QtCore import Signal, Qt

QSS = """
QWidget {
    background: #0d0b1a;
    color: #e8e0ff;
    font-family: 'Inter', 'Segoe UI', Arial;
}
"""


class Counter(QWidget):
    # Custom signal — emits the new count whenever it changes
    count_changed = Signal(int)

    def __init__(self):
        super().__init__()
        self.count = 0
        self.setWindowTitle("Signals & Slots — Counter")
        self.resize(340, 220)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(18)
        layout.setAlignment(Qt.AlignCenter)

        self.display = QLabel("0")
        self.display.setAlignment(Qt.AlignCenter)
        self.display.setStyleSheet(
            "font-size: 52px; font-weight: 700; color: #a78bfa;"
        )
        layout.addWidget(self.display)

        subtitle = QLabel("count_changed signal fires on every click")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #504878; font-size: 11px;")
        layout.addWidget(subtitle)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        minus_btn = QPushButton("−  Subtract")
        minus_btn.setFixedHeight(38)
        minus_btn.setStyleSheet(self._btn_style("#3b2f7a", "#c4b5fd"))
        minus_btn.clicked.connect(self.decrement)
        btn_row.addWidget(minus_btn)

        plus_btn = QPushButton("+  Add")
        plus_btn.setFixedHeight(38)
        plus_btn.setStyleSheet(self._btn_style("#7c5ff7", "white"))
        plus_btn.clicked.connect(self.increment)
        btn_row.addWidget(plus_btn)

        layout.addLayout(btn_row)

        # Connect our own signal to the update slot
        self.count_changed.connect(self.on_count_changed)

    def _btn_style(self, bg: str, color: str) -> str:
        return f"""
            QPushButton {{
                background: {bg};
                color: {color};
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
            }}
            QPushButton:hover {{ opacity: 0.85; }}
        """

    def increment(self):
        self.count += 1
        self.count_changed.emit(self.count)   # ← emit signal

    def decrement(self):
        self.count -= 1
        self.count_changed.emit(self.count)   # ← emit signal

    def on_count_changed(self, value: int):   # ← slot
        self.display.setText(str(value))
        color = "#34d399" if value > 0 else "#f87171" if value < 0 else "#a78bfa"
        self.display.setStyleSheet(f"font-size: 52px; font-weight: 700; color: {color};")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(QSS)
    w = Counter()
    w.show()
    sys.exit(app.exec())
