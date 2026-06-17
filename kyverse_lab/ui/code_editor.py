"""
CodeEditor: QPlainTextEdit with line numbers + Python syntax highlighting.
"""
import re
from PySide6.QtWidgets import QPlainTextEdit, QWidget, QTextEdit
from PySide6.QtCore import Qt, QRect, QSize
from PySide6.QtGui import (
    QColor, QPainter, QFont, QTextCharFormat,
    QSyntaxHighlighter, QTextFormat,
)
from .theme import COLORS


# ── Syntax highlighter ────────────────────────────────────────────────────────

class PythonHighlighter(QSyntaxHighlighter):
    def __init__(self, document):
        super().__init__(document)

        def _f(color: str, bold=False, italic=False) -> QTextCharFormat:
            fmt = QTextCharFormat()
            fmt.setForeground(QColor(color))
            if bold:
                fmt.setFontWeight(QFont.Weight.Bold)
            if italic:
                fmt.setFontItalic(True)
            return fmt

        self._rules: list[tuple[re.Pattern, QTextCharFormat]] = []

        # Keywords
        kw_fmt = _f("#c792ea", bold=True)
        for kw in (
            "False None True and as assert async await break class continue def del "
            "elif else except finally for from global if import in is lambda nonlocal "
            "not or pass raise return try while with yield"
        ).split():
            self._rules.append((re.compile(rf"\b{kw}\b"), kw_fmt))

        # Built-ins
        bi_fmt = _f("#89b4fa")
        for bi in (
            "abs all any bin bool bytes callable chr dict dir divmod enumerate eval "
            "filter float format frozenset getattr globals hasattr hash help hex id "
            "input int isinstance issubclass iter len list locals map max min next "
            "object oct open ord pow print property range repr reversed round set "
            "setattr slice sorted staticmethod str sum super tuple type vars zip"
        ).split():
            self._rules.append((re.compile(rf"\b{bi}\b"), bi_fmt))

        # self / cls
        self._rules.append((re.compile(r"\b(self|cls)\b"), _f("#f78c6c")))

        # Decorators
        self._rules.append((re.compile(r"@[\w.]+"), _f("#ff9cac")))

        # Function name after 'def'
        self._rules.append((re.compile(r"(?<=\bdef\s)\w+"), _f("#82d9ff")))

        # Class name after 'class'
        self._rules.append((re.compile(r"(?<=\bclass\s)\w+"), _f("#ffd580", bold=True)))

        # Numbers (hex, float, int)
        self._rules.append((
            re.compile(r"\b0[xX][0-9a-fA-F]+\b|\b\d+\.?\d*(?:[eE][+-]?\d+)?\b"),
            _f("#f78c6c"),
        ))

        # Saved separately so they run last (strings beat keywords inside quotes)
        self._str_fmt = _f("#a8c97f")
        self._str_re = re.compile(
            r'"(?:[^"\\]|\\.)*"'    # double-quoted
            r"|'(?:[^'\\]|\\.)*'"   # single-quoted
        )
        self._comment_fmt = _f("#4a5568", italic=True)
        self._comment_re = re.compile(r"#[^\n]*")

        # Triple-string state patterns
        self._tri_open = {
            1: re.compile(r'"""'),
            2: re.compile(r"'''"),
        }
        self._tri_close = {
            1: re.compile(r'"""'),
            2: re.compile(r"'''"),
        }

    def highlightBlock(self, text: str):
        # Standard rules
        for pattern, fmt in self._rules:
            for m in pattern.finditer(text):
                self.setFormat(m.start(), m.end() - m.start(), fmt)

        # Single-line strings (override keywords inside quotes)
        for m in self._str_re.finditer(text):
            self.setFormat(m.start(), m.end() - m.start(), self._str_fmt)

        # Multi-line triple-quoted strings
        self._handle_triple(text)

        # Comments override everything on that portion
        for m in self._comment_re.finditer(text):
            self.setFormat(m.start(), m.end() - m.start(), self._comment_fmt)

    def _handle_triple(self, text: str):
        state = max(self.previousBlockState(), 0)
        i = 0
        n = len(text)

        while i < n:
            if state in (1, 2):
                # Already inside a triple string — hunt for closing delimiter
                end_m = self._tri_close[state].search(text, i)
                if end_m:
                    self.setFormat(0, end_m.end(), self._str_fmt)
                    i = end_m.end()
                    state = 0
                else:
                    self.setFormat(0, n, self._str_fmt)
                    i = n
            else:
                # Outside — find whichever triple delimiter comes first
                m1 = self._tri_open[1].search(text, i)
                m2 = self._tri_open[2].search(text, i)
                if m1 is None and m2 is None:
                    break
                if m1 is not None and (m2 is None or m1.start() <= m2.start()):
                    state, start, i = 1, m1.start(), m1.end()
                else:
                    state, start, i = 2, m2.start(), m2.end()
                # Immediate close on same line?
                end_m = self._tri_close[state].search(text, i)
                if end_m:
                    self.setFormat(start, end_m.end() - start, self._str_fmt)
                    i = end_m.end()
                    state = 0
                else:
                    self.setFormat(start, n - start, self._str_fmt)
                    i = n

        self.setCurrentBlockState(state)


# ── Line number gutter ────────────────────────────────────────────────────────

class _LineNumberArea(QWidget):
    def __init__(self, editor: "CodeEditor"):
        super().__init__(editor)
        self._editor = editor

    def sizeHint(self) -> QSize:
        return QSize(self._editor._gutter_width(), 0)

    def paintEvent(self, event):
        self._editor._paint_gutter(event)


# ── Editor widget ─────────────────────────────────────────────────────────────

_EDITOR_QSS = f"""
    QPlainTextEdit {{
        background: {COLORS['code_bg']};
        color: #cdd6f4;
        border: none;
        border-radius: 0px;
        padding: 4px 6px;
        selection-background-color: {COLORS['accent_dim']};
        selection-color: #e8e0ff;
    }}
"""

_GUTTER_BG    = QColor("#0a0818")
_GUTTER_NUM   = QColor("#3d3660")
_GUTTER_NUM_ACTIVE = QColor("#a78bfa")
_CURRENT_LINE = QColor("#13102a")


class CodeEditor(QPlainTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._gutter = _LineNumberArea(self)
        self._highlighter = PythonHighlighter(self.document())

        # Font
        font = QFont()
        font.setFamilies(["JetBrains Mono", "Menlo", "Monaco", "Fira Code", "Consolas"])
        font.setPointSize(11)
        self.setFont(font)
        self.setTabStopDistance(
            self.fontMetrics().horizontalAdvance(" ") * 4
        )

        self.setStyleSheet(_EDITOR_QSS)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)

        # Signals
        self.blockCountChanged.connect(self._update_gutter_width)
        self.updateRequest.connect(self._update_gutter_scroll)
        self.cursorPositionChanged.connect(self._highlight_current_line)

        self._update_gutter_width(0)
        self._highlight_current_line()

    # ── gutter ────────────────────────────────────────────────

    def _gutter_width(self) -> int:
        digits = max(2, len(str(self.blockCount())))
        return 10 + self.fontMetrics().horizontalAdvance("9") * digits

    def _update_gutter_width(self, _=None):
        self.setViewportMargins(self._gutter_width(), 0, 0, 0)

    def _update_gutter_scroll(self, rect: QRect, dy: int):
        if dy:
            self._gutter.scroll(0, dy)
        else:
            self._gutter.update(0, rect.y(), self._gutter.width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self._update_gutter_width()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect()
        self._gutter.setGeometry(
            QRect(cr.left(), cr.top(), self._gutter_width(), cr.height())
        )

    def _paint_gutter(self, event):
        painter = QPainter(self._gutter)
        painter.fillRect(event.rect(), _GUTTER_BG)

        block = self.firstVisibleBlock()
        num = block.blockNumber()
        top = round(
            self.blockBoundingGeometry(block).translated(self.contentOffset()).top()
        )
        bottom = top + round(self.blockBoundingRect(block).height())
        current = self.textCursor().blockNumber()

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                painter.setPen(_GUTTER_NUM_ACTIVE if num == current else _GUTTER_NUM)
                painter.drawText(
                    0, top,
                    self._gutter.width() - 6,
                    self.fontMetrics().height(),
                    Qt.AlignmentFlag.AlignRight,
                    str(num + 1),
                )
            block = block.next()
            top = bottom
            bottom = top + round(self.blockBoundingRect(block).height())
            num += 1

    # ── current-line highlight ────────────────────────────────

    def _highlight_current_line(self):
        sel = QTextEdit.ExtraSelection()
        sel.format.setBackground(_CURRENT_LINE)
        sel.format.setProperty(QTextFormat.Property.FullWidthSelection, True)
        sel.cursor = self.textCursor()
        sel.cursor.clearSelection()
        self.setExtraSelections([sel])
