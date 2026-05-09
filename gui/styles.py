"""
GUI Styles - Color palette and stylesheet extracted from design mockups
Dark navy theme with cyan (#00d4ed) and red (#b11b3f) accents
Target: 480x320 (3.5" touchscreen)
"""

# ── Color Palette ──────────────────────────────────────────────────────────────
BG_OUTER      = "#202124"   # outermost window background
BG_DARK       = "#010717"   # main dark navy background
BG_SIDEBAR    = "#0d182a"   # left sidebar
BG_CARD       = "#1a2028"   # cards / panels
BG_CARD_DARK  = "#0e141a"   # darker card variant
BG_ROW_ALT   = "#1f262f"   # alternating table row

ACCENT_CYAN   = "#00d4ed"   # primary action / highlight
ACCENT_RED    = "#b11b3f"   # danger / access denied
ACCENT_GREEN  = "#00c88d"   # access granted

TEXT_WHITE    = "#ffffff"
TEXT_LIGHT    = "#92a4b7"   # secondary text / labels
TEXT_DIM      = "#4a5568"   # disabled / placeholder

BORDER_CARD   = "#1a2028"
BORDER_INPUT  = "#252c36"

# ── Stylesheet ─────────────────────────────────────────────────────────────────
STYLESHEET = f"""
/* ── Base ── */
QWidget {{
    background-color: {BG_DARK};
    color: {TEXT_WHITE};
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 11px;
}}

/* ── Main window ── */
QMainWindow {{
    background-color: {BG_OUTER};
}}

/* ── Sidebar ── */
#sidebar {{
    background-color: {BG_SIDEBAR};
    border-right: 1px solid {BG_CARD};
    min-width: 70px;
    max-width: 70px;
}}

#sidebar QPushButton {{
    background-color: transparent;
    color: {TEXT_LIGHT};
    border: none;
    border-radius: 6px;
    padding: 8px 4px;
    font-size: 9px;
    text-align: center;
}}

#sidebar QPushButton:hover {{
    background-color: {BG_CARD};
    color: {TEXT_WHITE};
}}

#sidebar QPushButton[active="true"] {{
    background-color: {BG_CARD_DARK};
    color: {ACCENT_CYAN};
    border-left: 3px solid {ACCENT_CYAN};
}}

/* ── Header bar ── */
#header {{
    background-color: {BG_DARK};
    border-bottom: 1px solid {BG_CARD};
    min-height: 36px;
    max-height: 36px;
}}

#header_title {{
    color: {TEXT_WHITE};
    font-size: 13px;
    font-weight: bold;
}}

#header_time {{
    color: {TEXT_LIGHT};
    font-size: 10px;
}}

/* ── Cards ── */
#card {{
    background-color: {BG_CARD};
    border-radius: 8px;
    border: 1px solid {BG_CARD_DARK};
}}

#card_dark {{
    background-color: {BG_CARD_DARK};
    border-radius: 8px;
}}

/* ── Primary button (cyan) ── */
QPushButton#btn_primary {{
    background-color: {ACCENT_CYAN};
    color: #000000;
    border: none;
    border-radius: 6px;
    font-size: 12px;
    font-weight: bold;
    padding: 8px 16px;
    min-height: 36px;
}}

QPushButton#btn_primary:hover {{
    background-color: #00bcd4;
}}

QPushButton#btn_primary:pressed {{
    background-color: #0097a7;
}}

/* ── Danger button (red) ── */
QPushButton#btn_danger {{
    background-color: {ACCENT_RED};
    color: {TEXT_WHITE};
    border: none;
    border-radius: 6px;
    font-size: 11px;
    font-weight: bold;
    padding: 6px 12px;
    min-height: 32px;
}}

QPushButton#btn_danger:hover {{
    background-color: #c62828;
}}

/* ── Ghost button ── */
QPushButton#btn_ghost {{
    background-color: transparent;
    color: {ACCENT_CYAN};
    border: 1px solid {ACCENT_CYAN};
    border-radius: 6px;
    font-size: 11px;
    padding: 6px 12px;
    min-height: 32px;
}}

QPushButton#btn_ghost:hover {{
    background-color: rgba(0, 212, 237, 0.1);
}}

/* ── Input fields ── */
QLineEdit {{
    background-color: {BORDER_INPUT};
    color: {TEXT_WHITE};
    border: 1px solid {BG_CARD};
    border-radius: 5px;
    padding: 6px 10px;
    font-size: 11px;
    min-height: 28px;
}}

QLineEdit:focus {{
    border: 1px solid {ACCENT_CYAN};
}}

QLineEdit::placeholder {{
    color: {TEXT_DIM};
}}

/* ── Table ── */
QTableWidget {{
    background-color: {BG_CARD_DARK};
    border: none;
    gridline-color: {BG_CARD};
    font-size: 10px;
    selection-background-color: {BG_CARD};
}}

QTableWidget::item {{
    padding: 4px 6px;
    border-bottom: 1px solid {BG_CARD};
    color: {TEXT_LIGHT};
}}

QTableWidget::item:selected {{
    background-color: {BG_CARD};
    color: {TEXT_WHITE};
}}

QHeaderView::section {{
    background-color: {BG_CARD};
    color: {TEXT_LIGHT};
    font-size: 10px;
    font-weight: bold;
    padding: 5px 6px;
    border: none;
    border-bottom: 1px solid {BG_CARD_DARK};
}}

/* ── Scroll bar ── */
QScrollBar:vertical {{
    background: {BG_CARD_DARK};
    width: 6px;
    border-radius: 3px;
}}

QScrollBar::handle:vertical {{
    background: {BG_CARD};
    border-radius: 3px;
    min-height: 20px;
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

/* ── Labels ── */
QLabel#label_title {{
    color: {TEXT_WHITE};
    font-size: 14px;
    font-weight: bold;
}}

QLabel#label_sub {{
    color: {TEXT_LIGHT};
    font-size: 10px;
}}

QLabel#label_cyan {{
    color: {ACCENT_CYAN};
    font-size: 11px;
    font-weight: bold;
}}

QLabel#label_red {{
    color: {ACCENT_RED};
    font-size: 11px;
    font-weight: bold;
}}

QLabel#label_green {{
    color: {ACCENT_GREEN};
    font-size: 11px;
    font-weight: bold;
}}

/* ── Status badge ── */
#badge_granted {{
    background-color: rgba(0, 200, 141, 0.15);
    color: {ACCENT_GREEN};
    border: 1px solid {ACCENT_GREEN};
    border-radius: 4px;
    padding: 2px 8px;
    font-size: 9px;
    font-weight: bold;
}}

#badge_denied {{
    background-color: rgba(177, 27, 63, 0.15);
    color: {ACCENT_RED};
    border: 1px solid {ACCENT_RED};
    border-radius: 4px;
    padding: 2px 8px;
    font-size: 9px;
    font-weight: bold;
}}

/* ── Combo box ── */
QComboBox {{
    background-color: {BORDER_INPUT};
    color: {TEXT_WHITE};
    border: 1px solid {BG_CARD};
    border-radius: 5px;
    padding: 4px 8px;
    font-size: 11px;
    min-height: 28px;
}}

QComboBox::drop-down {{
    border: none;
    width: 20px;
}}

QComboBox QAbstractItemView {{
    background-color: {BG_CARD};
    color: {TEXT_WHITE};
    selection-background-color: {BG_CARD_DARK};
    border: 1px solid {BG_CARD_DARK};
}}

/* ── Message box ── */
QMessageBox {{
    background-color: {BG_CARD};
}}

QMessageBox QLabel {{
    color: {TEXT_WHITE};
    font-size: 11px;
}}

QMessageBox QPushButton {{
    background-color: {ACCENT_CYAN};
    color: #000000;
    border: none;
    border-radius: 5px;
    padding: 5px 16px;
    min-width: 60px;
}}
"""
