from PySide6.QtWidgets import QFrame, QWidget, QHBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt
from .theme import COLORS


class HLine(QFrame):
    """Thin horizontal divider."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(1)
        self.setStyleSheet(f"background: {COLORS['border']};")


class VLine(QFrame):
    """Thin vertical divider."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(1)
        self.setStyleSheet(f"background: {COLORS['border']};")


class CardFrame(QFrame):
    """Rounded card container."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background: {COLORS['bg_card']};
                border: 1px solid {COLORS['border']};
                border-radius: 10px;
            }}
        """)


class SectionTitle(QLabel):
    """Small uppercase muted section label."""
    def __init__(self, text: str, parent=None):
        super().__init__(text.upper(), parent)
        self.setStyleSheet(f"""
            color: {COLORS['text_muted']};
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1.2px;
        """)


class AccentButton(QPushButton):
    """Filled accent-colored button."""
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setFixedHeight(34)
        self.setStyleSheet(f"""
            QPushButton {{
                background: {COLORS['accent']};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 0 18px;
                font-size: 13px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: {COLORS['accent_bright']};
            }}
            QPushButton:pressed {{
                background: {COLORS['accent_dim']};
            }}
            QPushButton:disabled {{
                background: {COLORS['bg_card']};
                color: {COLORS['text_muted']};
            }}
        """)


class GhostButton(QPushButton):
    """Outlined ghost button."""
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setFixedHeight(30)
        self.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {COLORS['text_secondary']};
                border: 1px solid {COLORS['border']};
                border-radius: 7px;
                padding: 0 12px;
                font-size: 12px;
            }}
            QPushButton:hover {{
                background: {COLORS['bg_card']};
                color: {COLORS['text_primary']};
                border-color: {COLORS['accent']};
            }}
            QPushButton:pressed {{
                background: {COLORS['accent_dim']};
            }}
        """)


class StatusDot(QLabel):
    """Colored dot indicating concept status."""
    def __init__(self, status: str = "not_started", parent=None):
        super().__init__("●", parent)
        self.setFixedSize(14, 14)
        self.set_status(status)

    def set_status(self, status: str):
        from .theme import STATUS_DOT_COLORS
        color = STATUS_DOT_COLORS.get(status, COLORS["dot_none"])
        self.setStyleSheet(f"""
            color: {color};
            font-size: 9px;
            background: transparent;
        """)
