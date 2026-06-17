import json
from pathlib import Path

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QLineEdit, QProgressBar, QFrame,
)
from PySide6.QtCore import Qt

from ui.theme import COLORS
from ui.sidebar import Sidebar
from ui.concept_list import ConceptList
from ui.concept_detail import ConceptDetail
from ui.widgets import VLine

_BASE = Path(__file__).parent
_DATA = _BASE / "data"


def _load(path: Path, default):
    return json.loads(path.read_text()) if path.exists() else default


class KyverseLabWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kyverse Lab  ✦  Learn in a cozy place")
        self.resize(1300, 840)
        self.setMinimumSize(960, 620)

        raw = _load(_DATA / "concepts.json", {"concepts": []})
        self._concepts = raw.get("concepts", [])
        self._progress = _load(_DATA / "progress.json", {})

        self._setup_ui()

        if self._concepts:
            self._concept_list.select_concept(self._concepts[0]["id"])

    # ── build ──────────────────────────────────────────────────────────────

    def _setup_ui(self):
        root = QWidget()
        self.setCentralWidget(root)

        vbox = QVBoxLayout(root)
        vbox.setContentsMargins(0, 0, 0, 0)
        vbox.setSpacing(0)

        vbox.addWidget(self._build_topbar())

        # ── divider under topbar ───────────────────────────────────────────
        div_h = QFrame()
        div_h.setFixedHeight(1)
        div_h.setStyleSheet(f"background: {COLORS['border']};")
        vbox.addWidget(div_h)

        # ── three-panel content area ───────────────────────────────────────
        content = QWidget()
        content.setStyleSheet(f"background: {COLORS['bg_primary']};")
        hbox = QHBoxLayout(content)
        hbox.setContentsMargins(0, 0, 0, 0)
        hbox.setSpacing(0)

        self._sidebar = Sidebar()
        self._sidebar.nav_changed.connect(self._on_nav)
        hbox.addWidget(self._sidebar)
        hbox.addWidget(VLine())

        self._concept_list = ConceptList(self._concepts, self._progress)
        self._concept_list.concept_selected.connect(self._on_concept_selected)
        hbox.addWidget(self._concept_list)
        hbox.addWidget(VLine())

        self._concept_detail = ConceptDetail(self._concepts, self._progress)
        self._concept_detail.progress_changed.connect(self._on_progress_changed)
        hbox.addWidget(self._concept_detail, stretch=1)

        vbox.addWidget(content, stretch=1)

    def _build_topbar(self) -> QWidget:
        bar = QWidget()
        bar.setFixedHeight(52)
        bar.setStyleSheet(f"QWidget {{ background: {COLORS['bg_sidebar']}; }}")

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(18, 0, 18, 0)
        layout.setSpacing(10)

        # logo
        logo = QLabel("Kyverse Lab")
        logo.setStyleSheet(f"""
            font-size: 16px;
            font-weight: 700;
            color: {COLORS['accent_light']};
            letter-spacing: 0.5px;
        """)
        layout.addWidget(logo)

        tagline = QLabel("✦ learn in a cozy place")
        tagline.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px;")
        layout.addWidget(tagline)

        layout.addStretch()

        # overall progress
        prog_lbl = QLabel("Overall Progress")
        prog_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px;")
        layout.addWidget(prog_lbl)

        self._prog_bar = QProgressBar()
        self._prog_bar.setFixedSize(180, 6)
        self._prog_bar.setTextVisible(False)
        self._prog_bar.setStyleSheet(f"""
            QProgressBar {{
                background: {COLORS['bg_card']};
                border-radius: 3px;
                border: none;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {COLORS['accent']}, stop:1 {COLORS['accent_light']});
                border-radius: 3px;
            }}
        """)
        self._refresh_progress_bar()
        layout.addWidget(self._prog_bar)

        self._prog_count = QLabel(self._progress_text())
        self._prog_count.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 11px; min-width: 48px;")
        layout.addWidget(self._prog_count)

        layout.addSpacing(12)

        # search
        self._search = QLineEdit()
        self._search.setPlaceholderText("Search concepts…")
        self._search.setFixedSize(200, 30)
        self._search.setStyleSheet(f"""
            QLineEdit {{
                background: {COLORS['bg_card']};
                border: 1px solid {COLORS['border']};
                border-radius: 7px;
                padding: 0 10px;
                color: {COLORS['text_primary']};
                font-size: 12px;
            }}
            QLineEdit:focus {{
                border-color: {COLORS['accent']};
            }}
            QLineEdit::placeholder {{
                color: {COLORS['text_muted']};
            }}
        """)
        self._search.textChanged.connect(self._on_search)
        layout.addWidget(self._search)

        return bar

    # ── helpers ────────────────────────────────────────────────────────────

    def _progress_text(self) -> str:
        touched = sum(
            1 for c in self._concepts
            if self._progress.get(c["id"], {}).get("status", "not_started") != "not_started"
        )
        return f"{touched} / {len(self._concepts)}"

    def _refresh_progress_bar(self):
        total = len(self._concepts)
        touched = sum(
            1 for c in self._concepts
            if self._progress.get(c["id"], {}).get("status", "not_started") != "not_started"
        )
        self._prog_bar.setRange(0, max(total, 1))
        self._prog_bar.setValue(touched)

    # ── slots ──────────────────────────────────────────────────────────────

    def _on_nav(self, nav_id: str):
        pass  # extend later for multi-page views

    def _on_concept_selected(self, concept_id: str):
        self._concept_detail.show_concept(concept_id)

    def _on_progress_changed(self, concept_id: str):
        self._progress = _load(_DATA / "progress.json", {})
        self._refresh_progress_bar()
        self._prog_count.setText(self._progress_text())
        self._concept_list.refresh(self._progress)

    def _on_search(self, text: str):
        self._concept_list.filter_concepts(text)
