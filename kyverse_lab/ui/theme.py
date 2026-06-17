COLORS = {
    "bg_primary":    "#0d0b1a",
    "bg_secondary":  "#13102b",
    "bg_card":       "#1c1836",
    "bg_card_hover": "#231f3f",
    "bg_sidebar":    "#0f0d22",
    "accent":        "#7c5ff7",
    "accent_bright": "#9b7dff",
    "accent_light":  "#c4b5fd",
    "accent_dim":    "#3b2f7a",
    "text_primary":  "#e8e0ff",
    "text_secondary":"#9d91cc",
    "text_muted":    "#504878",
    "border":        "#231e42",
    "code_bg":       "#080614",
    "status_none":       "#2d2850",
    "status_learning":   "#92400e",
    "status_understood": "#065f46",
    "status_used":       "#4c1d95",
    "dot_none":       "#3d3660",
    "dot_learning":   "#f59e0b",
    "dot_understood": "#34d399",
    "dot_used":       "#a78bfa",
}

STATUS_COLORS = {
    "not_started":    COLORS["status_none"],
    "learning":       COLORS["status_learning"],
    "understood":     COLORS["status_understood"],
    "used_in_kyverse": COLORS["status_used"],
}

STATUS_DOT_COLORS = {
    "not_started":    COLORS["dot_none"],
    "learning":       COLORS["dot_learning"],
    "understood":     COLORS["dot_understood"],
    "used_in_kyverse": COLORS["dot_used"],
}

STATUS_LABELS = {
    "not_started":    "Not Started",
    "learning":       "Learning",
    "understood":     "Understood",
    "used_in_kyverse": "Used in Kyverse",
}

STATUS_TEXT_COLORS = {
    "not_started":    COLORS["text_muted"],
    "learning":       "#fbbf24",
    "understood":     "#34d399",
    "used_in_kyverse": COLORS["accent_light"],
}


def app_stylesheet() -> str:
    c = COLORS
    return f"""
    QMainWindow, QWidget {{
        background-color: {c['bg_primary']};
        color: {c['text_primary']};
        font-family: 'Menlo', 'Monaco', 'JetBrains Mono', 'Fira Code', Consolas, monospace;
        font-size: 13px;
        border: none;
        outline: none;
    }}

    QScrollArea {{
        background: transparent;
        border: none;
    }}
    QScrollArea > QWidget > QWidget {{
        background: transparent;
    }}

    QScrollBar:vertical {{
        background: transparent;
        width: 5px;
        margin: 0;
    }}
    QScrollBar::handle:vertical {{
        background: {c['accent_dim']};
        border-radius: 2px;
        min-height: 24px;
    }}
    QScrollBar::add-line:vertical,
    QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    QScrollBar::add-page:vertical,
    QScrollBar::sub-page:vertical {{
        background: none;
    }}

    QScrollBar:horizontal {{
        background: transparent;
        height: 5px;
    }}
    QScrollBar::handle:horizontal {{
        background: {c['accent_dim']};
        border-radius: 2px;
    }}
    QScrollBar::add-line:horizontal,
    QScrollBar::sub-line:horizontal {{
        width: 0;
    }}

    QToolTip {{
        background: {c['bg_card']};
        color: {c['text_primary']};
        border: 1px solid {c['border']};
        border-radius: 5px;
        padding: 4px 8px;
    }}

    QMessageBox {{
        background: {c['bg_secondary']};
    }}
    QMessageBox QLabel {{
        color: {c['text_primary']};
    }}
    QMessageBox QPushButton {{
        background: {c['accent']};
        color: white;
        border: none;
        border-radius: 6px;
        padding: 5px 16px;
        min-width: 70px;
    }}
    QMessageBox QPushButton:hover {{
        background: {c['accent_bright']};
    }}
    """
