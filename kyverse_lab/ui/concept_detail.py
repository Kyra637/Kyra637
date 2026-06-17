import json
import subprocess
import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QTextEdit, QFrame, QDialog, QDialogButtonBox,
    QMessageBox, QSizePolicy,
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont

from .theme import COLORS, STATUS_COLORS, STATUS_DOT_COLORS, STATUS_LABELS, STATUS_TEXT_COLORS
from .code_editor import CodeEditor

_BASE = Path(__file__).parent.parent
_DATA = _BASE / "data"
_EXAMPLES = _BASE / "examples"


def _load_progress() -> dict:
    p = _DATA / "progress.json"
    return json.loads(p.read_text()) if p.exists() else {}


def _save_progress(data: dict):
    _DATA.mkdir(exist_ok=True)
    (_DATA / "progress.json").write_text(json.dumps(data, indent=2))


# ──────────────────────────────────────────────────────────────
# Small helpers
# ──────────────────────────────────────────────────────────────

def _card(parent=None) -> QFrame:
    f = QFrame(parent)
    f.setStyleSheet(f"""
        QFrame {{
            background: {COLORS['bg_card']};
            border: 1px solid {COLORS['border']};
            border-radius: 10px;
        }}
    """)
    return f


def _sec_label(text: str) -> QLabel:
    lbl = QLabel(text.upper())
    lbl.setStyleSheet(f"""
        color: {COLORS['text_muted']};
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1px;
    """)
    return lbl


class _StatusBtn(QPushButton):
    def __init__(self, key: str, parent=None):
        super().__init__(STATUS_LABELS[key], parent)
        self.key = key
        self.setFixedHeight(28)
        self._render(False)

    def _render(self, active: bool):
        dot_c = STATUS_DOT_COLORS.get(self.key, COLORS["dot_none"])
        text_c = STATUS_TEXT_COLORS.get(self.key, COLORS["text_muted"])
        bg_c = STATUS_COLORS.get(self.key, COLORS["status_none"])
        if active:
            self.setStyleSheet(f"""
                QPushButton {{
                    background: {bg_c};
                    color: {text_c};
                    border: 1px solid {dot_c};
                    border-radius: 6px;
                    padding: 0 12px;
                    font-size: 12px;
                    font-weight: 600;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    color: {COLORS['text_muted']};
                    border: 1px solid {COLORS['border']};
                    border-radius: 6px;
                    padding: 0 12px;
                    font-size: 12px;
                }}
                QPushButton:hover {{
                    color: {text_c};
                    border-color: {dot_c};
                    background: {bg_c};
                }}
            """)

    def set_active(self, v: bool):
        self._render(v)


# ──────────────────────────────────────────────────────────────
# Main detail panel
# ──────────────────────────────────────────────────────────────

class ConceptDetail(QWidget):
    progress_changed = Signal(str)

    def __init__(self, concepts: list, progress: dict, parent=None):
        super().__init__(parent)
        self._concepts = {c["id"]: c for c in concepts}
        self._progress = progress
        self._current: str | None = None
        self._status_btns: dict[str, _StatusBtn] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._scroll.setStyleSheet(f"QScrollArea {{ background: {COLORS['bg_primary']}; border: none; }}")

        self._body = QWidget()
        self._body.setStyleSheet(f"background: {COLORS['bg_primary']};")
        self._body_layout = QVBoxLayout(self._body)
        self._body_layout.setContentsMargins(24, 20, 24, 24)
        self._body_layout.setSpacing(14)
        self._show_placeholder()

        self._scroll.setWidget(self._body)
        root.addWidget(self._scroll)

    # ── public ──────────────────────────────────────────────

    def show_concept(self, concept_id: str):
        self._current = concept_id
        self._rebuild()

    # ── build ────────────────────────────────────────────────

    def _clear(self):
        while self._body_layout.count():
            item = self._body_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._status_btns = {}

    def _show_placeholder(self):
        lbl = QLabel("← Select a concept to begin")
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 15px;")
        self._body_layout.addWidget(lbl)
        self._body_layout.addStretch()

    def _rebuild(self):
        self._clear()
        cid = self._current
        if not cid or cid not in self._concepts:
            self._show_placeholder()
            return

        concept = self._concepts[cid]
        self._progress = _load_progress()
        prog = self._progress.get(cid, {})
        status = prog.get("status", "not_started")
        bookmarked = prog.get("bookmarked", False)
        note = prog.get("note", "")

        # ── breadcrumb + bookmark ──────────────────────────────
        top_row = QHBoxLayout()
        bc = QLabel(f"{concept['category']}  ›  {concept['title']}")
        bc.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px;")
        top_row.addWidget(bc)
        top_row.addStretch()

        bm_btn = QPushButton("♥  Bookmarked" if bookmarked else "♡  Bookmark")
        bm_btn.setFixedHeight(28)
        bm_col = COLORS["accent"] if bookmarked else COLORS["text_muted"]
        bm_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {bm_col};
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 0 10px;
                font-size: 12px;
            }}
            QPushButton:hover {{ border-color: {COLORS['accent']}; color: {COLORS['accent']}; }}
        """)
        bm_btn.clicked.connect(self._toggle_bookmark)
        top_row.addWidget(bm_btn)
        self._body_layout.addLayout(top_row)

        # ── title ──────────────────────────────────────────────
        t_row = QHBoxLayout()
        t_row.setSpacing(10)
        icon_lbl = QLabel(concept.get("icon", "◈"))
        icon_lbl.setStyleSheet(
            f"font-size: 20px; color: {COLORS['accent']}; background: transparent;"
            "font-family: 'Menlo', 'Monaco', 'Consolas', monospace;"
        )
        t_row.addWidget(icon_lbl)
        title_lbl = QLabel(concept["title"])
        title_lbl.setStyleSheet(f"font-size: 22px; font-weight: 700; color: {COLORS['text_primary']};")
        t_row.addWidget(title_lbl)
        t_row.addStretch()
        self._body_layout.addLayout(t_row)

        # ── status buttons ─────────────────────────────────────
        s_row = QHBoxLayout()
        s_row.setSpacing(8)
        for sk in ("not_started", "learning", "understood", "used_in_kyverse"):
            btn = _StatusBtn(sk)
            btn.set_active(status == sk)
            btn.clicked.connect(lambda _, s=sk: self._set_status(s))
            self._status_btns[sk] = btn
            s_row.addWidget(btn)
        s_row.addStretch()
        self._body_layout.addLayout(s_row)

        # ── cards row: plain english + mental map + my note ────
        cards_row = QHBoxLayout()
        cards_row.setSpacing(12)
        cards_row.addWidget(self._make_text_card("Plain English", concept.get("explanation", "—"), mono=False), 2)
        cards_row.addWidget(self._make_text_card("Tiny Mental Map", concept.get("mental_map", "—"), mono=True), 1)
        cards_row.addWidget(self._make_note_card(note), 1)
        self._body_layout.addLayout(cards_row)

        # ── example code + run card ────────────────────────────
        ex_row = QHBoxLayout()
        ex_row.setSpacing(12)
        ex_file = concept.get("example_file")
        ex_row.addWidget(self._make_code_card(ex_file), 3)
        ex_row.addWidget(self._make_run_card(ex_file), 1)
        self._body_layout.addLayout(ex_row)

        # ── where kyverse uses this ────────────────────────────
        self._body_layout.addWidget(
            self._make_text_card("Where Kyverse Uses This", concept.get("kyverse_usage", "—"), mono=False)
        )

        self._body_layout.addStretch()

    # ── card builders ────────────────────────────────────────

    def _make_text_card(self, title: str, body: str, mono: bool) -> QFrame:
        card = _card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 12, 14, 14)
        layout.setSpacing(8)
        layout.addWidget(_sec_label(title))

        body_lbl = QLabel(body)
        body_lbl.setWordWrap(True)
        body_lbl.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        if mono:
            body_lbl.setStyleSheet(f"""
                color: {COLORS['accent_light']};
                font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace;
                font-size: 11px;
                background: {COLORS['code_bg']};
                border-radius: 6px;
                padding: 8px;
                line-height: 160%;
            """)
        else:
            body_lbl.setStyleSheet(f"""
                color: {COLORS['text_secondary']};
                font-size: 13px;
                line-height: 160%;
            """)
        layout.addWidget(body_lbl)
        return card

    def _make_note_card(self, note: str) -> QFrame:
        card = _card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 12, 14, 14)
        layout.setSpacing(8)

        row = QHBoxLayout()
        row.addWidget(_sec_label("My Note"))
        row.addStretch()
        edit_btn = QPushButton("Edit")
        edit_btn.setFixedHeight(20)
        edit_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {COLORS['accent']};
                border: none;
                font-size: 11px;
                padding: 0;
            }}
            QPushButton:hover {{ color: {COLORS['accent_light']}; }}
        """)
        edit_btn.clicked.connect(self._edit_note)
        row.addWidget(edit_btn)
        layout.addLayout(row)

        self._note_lbl = QLabel(note if note else "No note yet.\nClick Edit to add one.")
        self._note_lbl.setWordWrap(True)
        self._note_lbl.setAlignment(Qt.AlignTop)
        col = COLORS["text_secondary"] if note else COLORS["text_muted"]
        style = "normal" if note else "italic"
        self._note_lbl.setStyleSheet(f"color: {col}; font-size: 12px; font-style: {style};")
        layout.addWidget(self._note_lbl)
        layout.addStretch()
        return card

    def _make_code_card(self, ex_file: str | None) -> QFrame:
        card = _card()
        card.setMinimumHeight(240)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 12, 14, 14)
        layout.setSpacing(8)

        # ── header row: title + save button ───────────────────
        header_row = QHBoxLayout()
        header_row.addWidget(_sec_label("Example Code"))
        header_row.addStretch()

        save_btn = QPushButton("Save")
        save_btn.setFixedHeight(20)
        save_btn.setEnabled(bool(ex_file))
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {COLORS['accent'] if ex_file else COLORS['text_muted']};
                border: none;
                font-size: 11px;
                padding: 0;
            }}
            QPushButton:hover {{ color: {COLORS['accent_light']}; }}
            QPushButton:disabled {{ color: {COLORS['text_muted']}; }}
        """)
        header_row.addWidget(save_btn)
        layout.addLayout(header_row)

        # ── code editor ────────────────────────────────────────
        editor = CodeEditor()
        editor.setPlainText(self._load_code(ex_file))

        # Wrap in a rounded container so the card's border-radius clips it
        editor.setStyleSheet(editor.styleSheet() + """
            QPlainTextEdit { border-radius: 6px; }
        """)

        if save_btn.isEnabled():
            save_btn.clicked.connect(
                lambda: self._save_code(ex_file, editor.toPlainText())
            )

        layout.addWidget(editor)
        return card

    def _save_code(self, ex_file: str, text: str):
        path = _EXAMPLES / ex_file
        try:
            path.write_text(text)
            # Brief visual confirmation
            pass
        except Exception as e:
            QMessageBox.warning(self, "Save failed", str(e))

    def _make_run_card(self, ex_file: str | None) -> QFrame:
        card = _card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 12, 14, 14)
        layout.setSpacing(10)
        layout.addWidget(_sec_label("Run Example"))

        has_example = bool(ex_file) and (_EXAMPLES / ex_file).exists()

        if has_example:
            desc = QLabel(f"Launch\n{ex_file}\nas a live PySide6 demo.")
        else:
            desc = QLabel("No runnable example\nfor this concept yet.")
        desc.setWordWrap(True)
        desc.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px;")
        layout.addWidget(desc)
        layout.addStretch()

        run_btn = QPushButton("▷   Run Example")
        run_btn.setFixedHeight(36)
        run_btn.setEnabled(has_example)
        if has_example:
            run_btn.setStyleSheet(f"""
                QPushButton {{
                    background: {COLORS['accent']};
                    color: white;
                    border: none;
                    border-radius: 8px;
                    font-size: 13px;
                    font-weight: 600;
                }}
                QPushButton:hover {{ background: {COLORS['accent_bright']}; }}
                QPushButton:pressed {{ background: {COLORS['accent_dim']}; }}
            """)
            run_btn.clicked.connect(lambda: self._run(ex_file))
        else:
            run_btn.setStyleSheet(f"""
                QPushButton {{
                    background: {COLORS['bg_card_hover']};
                    color: {COLORS['text_muted']};
                    border: 1px solid {COLORS['border']};
                    border-radius: 8px;
                    font-size: 13px;
                }}
            """)
        layout.addWidget(run_btn)
        return card

    # ── actions ──────────────────────────────────────────────

    def _set_status(self, key: str):
        if not self._current:
            return
        self._progress = _load_progress()
        self._progress.setdefault(self._current, {})["status"] = key
        _save_progress(self._progress)
        for sk, btn in self._status_btns.items():
            btn.set_active(sk == key)
        self.progress_changed.emit(self._current)

    def _toggle_bookmark(self):
        if not self._current:
            return
        self._progress = _load_progress()
        d = self._progress.setdefault(self._current, {})
        d["bookmarked"] = not d.get("bookmarked", False)
        _save_progress(self._progress)
        self.progress_changed.emit(self._current)
        self._rebuild()

    def _edit_note(self):
        if not self._current:
            return
        self._progress = _load_progress()
        current_note = self._progress.get(self._current, {}).get("note", "")

        dlg = QDialog(self)
        dlg.setWindowTitle("Edit My Note")
        dlg.resize(420, 240)
        dlg.setStyleSheet(f"""
            QDialog {{
                background: {COLORS['bg_secondary']};
            }}
            QLabel {{
                color: {COLORS['text_secondary']};
                font-size: 12px;
                background: transparent;
            }}
            QTextEdit {{
                background: {COLORS['bg_card']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 8px;
                font-size: 13px;
                selection-background-color: {COLORS['accent_dim']};
            }}
            QTextEdit:focus {{
                border-color: {COLORS['accent']};
            }}
            QDialogButtonBox QPushButton {{
                background: {COLORS['accent']};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 6px 18px;
                font-size: 13px;
                min-width: 70px;
            }}
            QDialogButtonBox QPushButton:hover {{
                background: {COLORS['accent_bright']};
            }}
            QDialogButtonBox QPushButton[text="Cancel"] {{
                background: {COLORS['bg_card']};
                color: {COLORS['text_secondary']};
                border: 1px solid {COLORS['border']};
            }}
        """)

        dlg_layout = QVBoxLayout(dlg)
        dlg_layout.setContentsMargins(18, 18, 18, 18)
        dlg_layout.setSpacing(10)
        dlg_layout.addWidget(QLabel("My personal note for this concept:"))

        te = QTextEdit()
        te.setPlainText(current_note)
        te.setFont(QFont("Inter", 12))
        dlg_layout.addWidget(te)

        btns = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        btns.accepted.connect(dlg.accept)
        btns.rejected.connect(dlg.reject)
        dlg_layout.addWidget(btns)

        if dlg.exec() == QDialog.Accepted:
            self._progress.setdefault(self._current, {})["note"] = te.toPlainText().strip()
            _save_progress(self._progress)
            self.progress_changed.emit(self._current)
            self._rebuild()

    def _run(self, ex_file: str):
        path = _EXAMPLES / ex_file
        if not path.exists():
            QMessageBox.information(
                self, "Not Found",
                f"Example file not found:\n{path}\n\nCreate it in the examples/ folder."
            )
            return
        try:
            subprocess.Popen([sys.executable, str(path)])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Could not launch example:\n{e}")

    def _load_code(self, ex_file: str | None) -> str:
        if not ex_file:
            return "# No runnable example for this concept yet."
        path = _EXAMPLES / ex_file
        if path.exists():
            return path.read_text()
        return f"# Example '{ex_file}' not found in examples/\n# Create it there to see the code here."
