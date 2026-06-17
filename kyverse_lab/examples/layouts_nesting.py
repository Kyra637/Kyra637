"""
Kyverse Lab — Layouts & Nesting demo
Run with:  python examples/layouts_nesting.py
"""
import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QFrame,
)
from PySide6.QtCore import Qt

QSS = "QWidget { background: #0d0b1a; font-family: 'Inter', 'Segoe UI', Arial; }"


def _box(text: str, bg: str, fg: str = "white") -> QFrame:
    f = QFrame()
    f.setStyleSheet(f"background: {bg}; border-radius: 8px;")
    f.setMinimumHeight(60)
    lbl = QLabel(text)
    lbl.setAlignment(Qt.AlignCenter)
    lbl.setStyleSheet(f"color: {fg}; font-size: 12px; font-weight: 600; background: transparent;")
    QVBoxLayout(f).addWidget(lbl)
    return f


class LayoutDemo(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Layouts & Nesting — Demo")
        self.resize(520, 420)

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(14)

        title = QLabel("Nested Layouts")
        title.setStyleSheet("color: #a78bfa; font-size: 18px; font-weight: 700;")
        root.addWidget(title)

        desc = QLabel(
            "One QVBoxLayout is the root.\n"
            "Each row inside is a QHBoxLayout added with addLayout().\n"
            "Use addStretch() to push items to one side."
        )
        desc.setStyleSheet("color: #9d91cc; font-size: 12px; line-height: 150%;")
        root.addWidget(desc)

        # Row 1: two equal boxes
        row1 = QHBoxLayout()
        row1.setSpacing(10)
        row1.addWidget(_box("Left A\n(addWidget)", "#3b2f7a"))
        row1.addWidget(_box("Right A\n(addWidget)", "#7c5ff7"))
        root.addLayout(row1)

        # Row 2: three boxes
        row2 = QHBoxLayout()
        row2.setSpacing(10)
        row2.addWidget(_box("Left B", "#065f46", "#34d399"))
        row2.addWidget(_box("Center B", "#78350f", "#fbbf24"))
        row2.addWidget(_box("Right B", "#7f1d1d", "#f87171"))
        root.addLayout(row2)

        # Row 3: stretch demo
        row3 = QHBoxLayout()
        row3.setSpacing(10)
        row3.addWidget(_box("Pinned left", "#1e1b4b", "#c4b5fd"))
        row3.addStretch()   # ← gap
        row3.addWidget(_box("Pinned right", "#1e1b4b", "#c4b5fd"))
        root.addLayout(row3)

        root.addStretch()

        note = QLabel("Tip: Resize this window — layouts reflow automatically.")
        note.setStyleSheet("color: #504878; font-size: 11px; font-style: italic;")
        root.addWidget(note)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(QSS)
    w = LayoutDemo()
    w.show()
    sys.exit(app.exec())
