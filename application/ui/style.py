from application.ui.theme import ThemeManager


def _css(template: str) -> str:
    t = ThemeManager()
    return template.format(
        card_bg=t.card_bg(),
        card_border=t.card_border(),
        text_primary=t.text_primary(),
        text_muted=t.text_muted(),
        accent=t.accent(),
        success=t.success(),
        danger=t.danger(),
        warning=t.warning(),
        surface=t.surface(),
        sidebar_bg=t.sidebar_bg(),
    )


def card_css() -> str:
    return _css("""
    QFrame#card, QWidget#card {{
        background-color: {card_bg};
        border: 1px solid {card_border};
        border-radius: 12px;
    }}
    """)


def stat_card_css() -> str:
    return _css("""
    QFrame#stat-card {{
        background-color: {surface};
        border: 1px solid {card_border};
        border-radius: 8px;
        padding: 16px;
    }}
    """)


def primary_btn_css() -> str:
    return _css("""
    QPushButton {{
        background-color: {accent};
        color: #ffffff;
        border: none;
        border-radius: 6px;
        padding: 8px 20px;
        font-size: 13px;
        font-weight: 500;
    }}
    QPushButton:hover {{
        background-color: {accent};
    }}
    QPushButton:disabled {{
        background-color: {card_border};
        color: {text_muted};
    }}
    QPushButton:pressed {{
        background-color: {accent};
    }}
    """)


def destructive_btn_css() -> str:
    return _css("""
    QPushButton {{
        background-color: {danger};
        color: #ffffff;
        border: none;
        border-radius: 6px;
        padding: 8px 20px;
        font-size: 13px;
        font-weight: 500;
    }}
    QPushButton:hover {{
        background-color: {danger};
    }}
    QPushButton:disabled {{
        background-color: {card_border};
        color: {text_muted};
    }}
    """)


def outline_btn_css() -> str:
    return _css("""
    QPushButton {{
        background-color: transparent;
        color: {text_primary};
        border: 1px solid {card_border};
        border-radius: 6px;
        padding: 8px 20px;
        font-size: 13px;
        font-weight: 500;
    }}
    QPushButton:hover {{
        background-color: {surface};
    }}
    """)


def sidebar_css() -> str:
    return _css("""
    QFrame#sidebar {{
        background-color: {sidebar_bg};
        border-right: 1px solid {card_border};
        min-width: 220px;
        max-width: 220px;
    }}
    QLabel#sidebar-title {{
        font-size: 15px;
        font-weight: 700;
        color: {text_primary};
        padding: 20px 20px 8px;
    }}
    QLabel#sidebar-subtitle {{
        font-size: 10px;
        font-weight: 600;
        color: {text_muted};
        text-transform: uppercase;
        letter-spacing: 1.5px;
        padding: 16px 20px 4px;
    }}
    QListWidget#nav-list {{
        background: transparent;
        border: none;
        outline: none;
        padding: 4px 8px;
    }}
    QListWidget#nav-list::item {{
        border: none;
        border-radius: 8px;
        padding: 10px 16px;
        margin: 2px 0;
        color: {text_muted};
        font-size: 13px;
        font-weight: 500;
    }}
    QListWidget#nav-list::item:selected {{
        background-color: {accent};
        color: #ffffff;
    }}
    QListWidget#nav-list::item:hover:!selected {{
        background-color: {surface};
        color: {text_primary};
    }}
    """)


def topbar_css() -> str:
    return _css("""
    QFrame#topbar {{
        background-color: {card_bg};
        border-bottom: 1px solid {card_border};
        min-height: 56px;
        max-height: 56px;
    }}
    QLabel#topbar-title {{
        font-size: 18px;
        font-weight: 600;
        color: {text_primary};
    }}
    """)


def status_dot_css(color: str) -> str:
    return f"""
    QLabel {{
        background-color: {color};
        border-radius: 5px;
        min-width: 10px;
        max-width: 10px;
        min-height: 10px;
        max-height: 10px;
    }}
    """


def config_card_css() -> str:
    return _css("""
    QFrame#config-card {{
        background-color: {card_bg};
        border: 1px solid {card_border};
        border-radius: 10px;
        padding: 20px;
    }}
    QLabel#config-title {{
        font-size: 14px;
        font-weight: 600;
        color: {text_primary};
        padding-bottom: 4px;
    }}
    QLabel#config-desc {{
        font-size: 11px;
        color: {text_muted};
        padding-bottom: 12px;
    }}
    QLabel#field-label {{
        font-size: 12px;
        font-weight: 500;
        color: {text_primary};
    }}
    QLabel#field-unit {{
        font-size: 11px;
        color: {text_muted};
    }}
    """)


def toggle_switch_css() -> str:
    return _css("""
    QPushButton#toggle-switch {{
        background-color: {card_border};
        border: none;
        border-radius: 10px;
        min-width: 36px;
        max-width: 36px;
        min-height: 20px;
        max-height: 20px;
    }}
    QPushButton#toggle-switch:checked {{
        background-color: {accent};
    }}
    """)
