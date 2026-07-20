"""Reusable professional dashboard UI components."""
from __future__ import annotations

import tkinter as tk

from gui.theme import get_theme

CYAN = "#22D3EE"
ORANGE = "#FF9700"
GREEN = "#34D399"
PURPLE = "#A78BFA"
BLUE = "#60A5FA"
PINK = "#FB7185"


def _t() -> dict:
    return get_theme()


def create_section_header(parent, number: str, title: str, subtitle: str = "") -> tk.Frame:
    theme = _t()
    frame = tk.Frame(parent, bg=theme["panel"])
    badge = tk.Label(frame, text=number, bg="#083B52", fg=CYAN,
                     font=("Segoe UI", 9, "bold"), padx=10, pady=6)
    badge.pack(side="left")
    text = tk.Frame(frame, bg=theme["panel"])
    text.pack(side="left", padx=(10, 0))
    tk.Label(text, text=title, bg=theme["panel"], fg=theme["fg"],
             font=("Segoe UI", 14, "bold")).pack(anchor="w")
    if subtitle:
        tk.Label(text, text=subtitle, bg=theme["panel"], fg=theme["muted"],
                 font=("Segoe UI", 8)).pack(anchor="w")
    return frame


def create_stat_card(parent, title: str, value: str, color: str, subtitle: str = "") -> dict:
    theme = _t()
    shell = tk.Frame(parent, bg=theme["panel"], highlightbackground=theme["border"], highlightthickness=1)
    accent = tk.Frame(shell, bg=color, height=4)
    accent.pack(fill="x")
    card = tk.Frame(shell, bg=theme["card"], padx=16, pady=14)
    card.pack(fill="both", expand=True)
    title_label = tk.Label(card, text=title.upper(), bg=theme["card"], fg=theme["muted"],
                           font=("Segoe UI", 8, "bold"))
    title_label.pack(anchor="w")
    value_label = tk.Label(card, text=value, bg=theme["card"], fg=color,
                           font=("Segoe UI", 18, "bold"), wraplength=220, justify="left")
    value_label.pack(anchor="w", pady=(6, 0))
    sub_label = tk.Label(card, text=subtitle, bg=theme["card"], fg=theme["muted"],
                         font=("Segoe UI", 8), wraplength=220, justify="left")
    sub_label.pack(anchor="w", pady=(4, 0))
    return {
        "frame": shell, "card": card, "title": title_label,
        "value": value_label, "subtitle": sub_label, "accent": accent,
    }


def create_action_button(parent, text: str, command, bg: str, fg: str, icon: str = "") -> tk.Button:
    label = f"{icon}  {text}" if icon else text
    return tk.Button(
        parent, text=label, command=command, bg=bg, fg=fg,
        activebackground=bg, activeforeground=fg, relief="flat",
        cursor="hand2", font=("Segoe UI", 10, "bold"), pady=11, padx=8,
    )


def create_input_group(parent, label: str, widget: tk.Widget, row: int) -> None:
    theme = _t()
    tk.Label(parent, text=label, bg=theme["panel"], fg=theme["fg"],
             font=("Segoe UI", 9, "bold")).grid(row=row, column=0, sticky="w", pady=(10, 4))
    widget.grid(row=row + 1, column=0, sticky="ew", ipady=5)


def build_dashboard_accent(parent: tk.Widget) -> tk.Canvas:
    """Subtle route-network accent for the results panel background."""
    theme = _t()
    canvas = tk.Canvas(parent, bg=theme["panel"], highlightthickness=0, bd=0)
    canvas.place(relx=0, rely=0, relwidth=1, relheight=1)

    nodes = [
        (0.12, 0.78, CYAN), (0.28, 0.62, ORANGE), (0.45, 0.50, GREEN),
        (0.62, 0.58, BLUE), (0.82, 0.72, PINK), (0.90, 0.40, PURPLE),
    ]
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5)]

    def redraw(_event=None):
        theme_now = _t()
        canvas.configure(bg=theme_now["panel"])
        canvas.delete("accent")
        width = max(canvas.winfo_width(), 400)
        height = max(canvas.winfo_height(), 300)
        canvas.create_line(
            width * 0.08, height * 0.88, width * 0.92, height * 0.35,
            fill=theme_now["accent_line"], width=14, smooth=True, tags="accent",
        )
        canvas.create_line(
            width * 0.08, height * 0.88, width * 0.92, height * 0.35,
            fill=theme_now["accent_dash"], width=2, dash=(10, 12), tags="accent",
        )
        positions = [(x * width, y * height) for x, y, _ in nodes]
        for i, j in edges:
            x1, y1 = positions[i]
            x2, y2 = positions[j]
            canvas.create_line(x1, y1, x2, y2, fill=theme_now["edge"], width=2, tags="accent")
        for (x, y, color), (px, py) in zip(nodes, positions):
            canvas.create_oval(px - 10, py - 10, px + 10, py + 10,
                               fill=theme_now["node_fill"], outline=color, width=2, tags="accent")

    canvas.bind("<Configure>", redraw)
    parent.after(60, redraw)
    # Canvas.lower() lowers canvas *items* and needs a tag — use Tk stacking instead.
    parent.after_idle(lambda: canvas.tk.call("lower", canvas._w))
    canvas.redraw_accent = redraw
    return canvas


def build_top_bar(
    parent,
    *,
    theme_label_text: str = "Dark Mode",
    theme_toggle_command=None,
) -> tuple[tk.Frame, dict[str, tk.Widget]]:
    """Top navigation bar with buttons created inside the bar (avoids pack/grid conflict on root)."""
    theme = _t()
    bar = tk.Frame(parent, bg=theme["topbar"], padx=20, pady=12,
                   highlightbackground=theme["border"], highlightthickness=1)
    bar.grid_columnconfigure(0, weight=1)
    bar.grid_columnconfigure(1, weight=0)

    left = tk.Frame(bar, bg=theme["topbar"])
    left.grid(row=0, column=0, sticky="w")
    tk.Label(left, text="AI ROUTE OPTIMIZER", bg=theme["topbar"], fg=CYAN,
             font=("Segoe UI", 10, "bold")).pack(anchor="w")
    tk.Label(left, text="Smart Dashboard", bg=theme["topbar"], fg=theme["fg"],
             font=("Segoe UI", 20, "bold")).pack(anchor="w", pady=(2, 0))

    chips = tk.Frame(bar, bg=theme["topbar"])
    chips.grid(row=1, column=0, sticky="w", pady=(10, 0))
    for text, color in [
        ("7 AI Algorithms", CYAN),
        ("Transport Budget", GREEN),
        ("Rest Area Stops", ORANGE),
        ("Route History", PURPLE),
    ]:
        chip = tk.Label(chips, text=text, bg=theme["card"], fg=color, padx=10, pady=5,
                        font=("Segoe UI", 8, "bold"))
        chip.pack(side="left", padx=(0, 8))

    right = tk.Frame(bar, bg=theme["topbar"])
    right.grid(row=0, column=1, rowspan=2, sticky="ne", padx=(20, 0))
    btn_row = tk.Frame(right, bg=theme["topbar"])
    btn_row.pack(anchor="e")

    user_status_label = tk.Label(
        right, text="", bg=theme["topbar"], fg=CYAN,
        font=("Segoe UI", 10, "bold"),
    )
    profile_button = tk.Button(
        btn_row, text="PROFILE", bg=theme["input"], fg=theme["fg"],
        relief="flat", cursor="hand2", font=("Segoe UI", 8, "bold"), padx=10, pady=6,
    )
    admin_button = tk.Button(
        btn_row, text="ADMIN", bg=PURPLE, fg="white", relief="flat",
        cursor="hand2", font=("Segoe UI", 8, "bold"), padx=10, pady=6,
    )
    logout_button = tk.Button(
        btn_row, text="LOGOUT", bg=PINK, fg="white", relief="flat",
        cursor="hand2", font=("Segoe UI", 9, "bold"), padx=14, pady=8,
    )
    theme_toggle_button = tk.Button(
        btn_row, text=theme_label_text, command=theme_toggle_command,
        bg=theme["card"], fg=theme["fg"], relief="flat", cursor="hand2",
        font=("Segoe UI", 8, "bold"), padx=10, pady=6,
    )

    theme_toggle_button.pack(side="right", padx=(6, 0))
    logout_button.pack(side="right", padx=(6, 0))
    admin_button.pack(side="right", padx=(6, 0))
    profile_button.pack(side="right", padx=(6, 0))
    user_status_label.pack(anchor="e", pady=(8, 0))

    widgets = {
        "user_label": user_status_label,
        "profile": profile_button,
        "admin": admin_button,
        "logout": logout_button,
        "theme": theme_toggle_button,
    }
    bar._theme_widgets = [bar, left, chips, right, btn_row]
    bar._nav_widgets = widgets
    return bar, widgets
