"""Application theme palettes and theme switching helpers."""
from __future__ import annotations

DARK = {
    "name": "dark",
    "bg": "#06111F",
    "panel": "#0F1F33",
    "card": "#15263C",
    "input": "#071426",
    "graph": "#050F1E",
    "border": "#29415F",
    "fg": "#F8FAFC",
    "muted": "#94A3B8",
    "topbar": "#08192b",
    "route_box": "#09263A",
    "route_border": "#0E526A",
    "badge_bg": "#0d3348",
    "accent_line": "#12314f",
    "accent_dash": "#1d4d73",
    "node_fill": "#15263C",
    "edge": "#214263",
}

LIGHT = {
    "name": "light",
    "bg": "#EEF4FB",
    "panel": "#FFFFFF",
    "card": "#F8FBFF",
    "input": "#FFFFFF",
    "graph": "#F1F6FC",
    "border": "#C7D8EA",
    "fg": "#0F172A",
    "muted": "#5B6B82",
    "topbar": "#FFFFFF",
    "route_box": "#F8FBFF",
    "route_border": "#B7D3F2",
    "badge_bg": "#E0F2FE",
    "accent_line": "#D7E7F8",
    "accent_dash": "#7CB8EA",
    "node_fill": "#FFFFFF",
    "edge": "#9DB9D8",
}

_current = DARK


def get_theme() -> dict:
    return _current


def is_dark() -> bool:
    return _current["name"] == "dark"


def toggle_theme() -> dict:
    global _current
    _current = LIGHT if _current is DARK else DARK
    return _current


def theme_label() -> str:
    return "Light Mode" if is_dark() else "Dark Mode"
