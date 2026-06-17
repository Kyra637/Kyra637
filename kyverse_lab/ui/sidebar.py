from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Signal, Qt
from .theme import COLORS

_NAV_ITEMS = [
    ("concepts",   "Concepts",  "◈"),
    ("examples",   "Examples",  "▷"),
    ("notes",      "Notes",     "✎"),
    ("progress",   "Progress",  "◎"),
    ("bookmarks",  "Bookmarks", "♡"),
]


class _NavBtn(QPushButton):
    def __init__(self, nav_id: str, icon: str, label: str, parent=None):
        super().__init__(parent)
        self.nav_id = nav_id
        self.setText(f" {icon}  {label}")
        self.setCheckable(True)
        self.setFixedHeight(38)
        self._set_active(False)

    def _set_active(self, active: bool):
        _ff = "font-family: 'Inter', 'Segoe UI', Arial, sans-serif;"
        if active:
            self.setStyleSheet(f"""
                QPushButton {{
                    background: {COLORS['accent_dim']};
                    color: {COLORS['accent_light']};
                    border: none;
                    border-radius: 8px;
                    font-size: 13px;
                    font-weight: 600;
                    text-align: left;
                    padding-left: 12px;
                    {_ff}
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    color: {COLORS['text_secondary']};
                    border: none;
                    border-radius: 8px;
                    font-size: 13px;
                    text-align: left;
                    padding-left: 12px;
                    {_ff}
                }}
                QPushButton:hover {{
                    background: {COLORS['bg_card']};
                    color: {COLORS['text_primary']};
                }}
            """)


class Sidebar(QWidget):
    nav_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(164)
        self.setStyleSheet(f"QWidget {{ background: {COLORS['bg_sidebar']}; font-family: 'Inter', 'Segoe UI', Arial, sans-serif; }}")
        self._buttons: dict[str, _NavBtn] = {}
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 14, 10, 16)
        layout.setSpacing(2)

        lbl = QLabel("NAVIGATE")
        lbl.setStyleSheet(f"""
            color: {COLORS['text_muted']};
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1.2px;
            padding: 6px 4px 6px 4px;
        """)
        layout.addWidget(lbl)

        for nav_id, label, icon in _NAV_ITEMS:
            btn = _NavBtn(nav_id, icon, label)
            btn.clicked.connect(lambda _, nid=nav_id: self._activate(nid))
            self._buttons[nav_id] = btn
            layout.addWidget(btn)

        layout.addStretch()

        mascot = QLabel("  ≽^•⩊•^≼")
        mascot.setStyleSheet(f"color: {COLORS['accent_light']}; font-size: 17px; padding-bottom: 4px;")
        layout.addWidget(mascot)

        tip = QLabel(
            "  You don't have to\n"
            "  know everything.\n"
            "  You just have to\n"
            "  keep going."
        )
        tip.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 10px; line-height: 160%;")
        layout.addWidget(tip)

        self._activate("concepts")

    def _activate(self, nav_id: str):
        for nid, btn in self._buttons.items():
            active = nid == nav_id
            btn.setChecked(active)
            btn._set_active(active)
        self.nav_changed.emit(nav_id)
