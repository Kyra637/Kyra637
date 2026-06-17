import json
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea
)
from PySide6.QtCore import Signal, Qt
from .theme import COLORS, STATUS_DOT_COLORS


class _CategoryHeader(QLabel):
    def __init__(self, text: str, parent=None):
        super().__init__(text.upper(), parent)
        self.setFixedHeight(30)
        self.setStyleSheet(f"""
            color: {COLORS['text_muted']};
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1.3px;
            padding: 10px 10px 2px 10px;
        """)


class _ConceptItem(QWidget):
    clicked = Signal(str)

    def __init__(self, concept: dict, status: str, bookmarked: bool, parent=None):
        super().__init__(parent)
        self.concept_id = concept["id"]
        self._active = False
        self.setFixedHeight(34)
        self.setCursor(Qt.PointingHandCursor)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(8)

        self.dot = QLabel("●")
        self.dot.setFixedWidth(12)
        self.dot.setAlignment(Qt.AlignCenter)
        self._set_dot(status)
        layout.addWidget(self.dot)

        self.title = QLabel(concept["title"])
        self.title.setStyleSheet(f"color: {COLORS['text_primary']}; font-size: 13px;")
        layout.addWidget(self.title)
        layout.addStretch()

        if bookmarked:
            bm = QLabel("♥")
            bm.setStyleSheet(f"color: {COLORS['accent']}; font-size: 10px;")
            layout.addWidget(bm)

        self._set_bg(False)

    def _set_dot(self, status: str):
        color = STATUS_DOT_COLORS.get(status, COLORS["dot_none"])
        self.dot.setStyleSheet(f"color: {color}; font-size: 8px; background: transparent;")

    def _set_bg(self, active: bool):
        self._active = active
        if active:
            self.setStyleSheet(f"""
                _ConceptItem {{
                    background: {COLORS['accent_dim']};
                    border-radius: 7px;
                }}
            """)
            self.title.setStyleSheet(f"color: {COLORS['accent_light']}; font-weight: 600; font-size: 13px;")
        else:
            self.setStyleSheet(f"""
                _ConceptItem {{
                    background: transparent;
                    border-radius: 7px;
                }}
                _ConceptItem:hover {{
                    background: {COLORS['bg_card']};
                }}
            """)
            self.title.setStyleSheet(f"color: {COLORS['text_primary']}; font-size: 13px;")

    def set_active(self, active: bool):
        self._set_bg(active)

    def mousePressEvent(self, event):
        self.clicked.emit(self.concept_id)
        super().mousePressEvent(event)


class ConceptList(QWidget):
    concept_selected = Signal(str)

    def __init__(self, concepts: list, progress: dict, parent=None):
        super().__init__(parent)
        self.all_concepts = concepts
        self.progress = progress
        self._active_id: str | None = None
        self._filter = ""
        self._items: dict[str, _ConceptItem] = {}

        self.setFixedWidth(248)
        self.setStyleSheet(f"QWidget {{ background: {COLORS['bg_secondary']}; }}")
        self._setup_ui()
        self._rebuild()

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        header = QWidget()
        header.setFixedHeight(50)
        header.setStyleSheet(f"""
            QWidget {{
                background: {COLORS['bg_secondary']};
                border-bottom: 1px solid {COLORS['border']};
            }}
        """)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(14, 0, 14, 0)
        lbl = QLabel("All Concepts")
        lbl.setStyleSheet(f"color: {COLORS['text_primary']}; font-size: 14px; font-weight: 600;")
        hl.addWidget(lbl)
        hl.addStretch()
        self.count_label = QLabel("")
        self.count_label.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px;")
        hl.addWidget(self.count_label)
        root.addWidget(header)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.list_widget = QWidget()
        self.list_widget.setStyleSheet(f"background: {COLORS['bg_secondary']};")
        self.list_layout = QVBoxLayout(self.list_widget)
        self.list_layout.setContentsMargins(8, 8, 8, 16)
        self.list_layout.setSpacing(0)

        self.scroll.setWidget(self.list_widget)
        root.addWidget(self.scroll)

    def _rebuild(self):
        while self.list_layout.count():
            item = self.list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._items = {}

        groups: dict[str, list] = {}
        q = self._filter.lower()
        for c in self.all_concepts:
            if q and q not in c["title"].lower() and q not in c["category"].lower():
                continue
            groups.setdefault(c["category"], []).append(c)

        for cat, items in groups.items():
            self.list_layout.addWidget(_CategoryHeader(cat))
            for concept in items:
                prog = self.progress.get(concept["id"], {})
                status = prog.get("status", "not_started")
                bookmarked = prog.get("bookmarked", False)
                item = _ConceptItem(concept, status, bookmarked)
                item.clicked.connect(self._on_clicked)
                if concept["id"] == self._active_id:
                    item.set_active(True)
                self._items[concept["id"]] = item
                self.list_layout.addWidget(item)

        self.list_layout.addStretch()

        touched = sum(
            1 for c in self.all_concepts
            if self.progress.get(c["id"], {}).get("status", "not_started") != "not_started"
        )
        self.count_label.setText(f"{touched} / {len(self.all_concepts)}")

    def _on_clicked(self, concept_id: str):
        self.select_concept(concept_id)

    def select_concept(self, concept_id: str):
        if self._active_id and self._active_id in self._items:
            self._items[self._active_id].set_active(False)
        self._active_id = concept_id
        if concept_id in self._items:
            self._items[concept_id].set_active(True)
        self.concept_selected.emit(concept_id)

    def filter_concepts(self, text: str):
        self._filter = text
        self._rebuild()
        if self._active_id in self._items:
            self._items[self._active_id].set_active(True)

    def refresh(self, progress: dict):
        self.progress = progress
        active = self._active_id
        self._rebuild()
        if active:
            self._active_id = active
            if active in self._items:
                self._items[active].set_active(True)
