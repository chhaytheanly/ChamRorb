"""Compatibility package for the Fluent UI layer."""

from qfluentwidgets import FluentIcon, InfoBar, InfoBarPosition, MSFluentWindow, NavigationItemPosition, Theme, setTheme, setThemeColor

from .main_window import FluentMainWindow, FluentWindow, MainWindow

__all__ = [
    "FluentIcon",
    "InfoBar",
    "InfoBarPosition",
    "MSFluentWindow",
    "NavigationItemPosition",
    "Theme",
    "setTheme",
    "setThemeColor",
    "FluentMainWindow",
    "FluentWindow",
    "MainWindow",
]
