"""Reusable professional dashboard UI components."""
from __future__ import annotations

import tkinter as tk

BG = "#06111F"
PANEL = "#0F1F33"
CARD = "#15263C"
INPUT = "#071426"
BORDER = "#29415F"
FG = "#F8FAFC"
MUTED = "#94A3B8"
CYAN = "#22D3EE"
ORANGE = "#FF9700"
GREEN = "#34D399"
PURPLE = "#A78BFA"
BLUE = "#60A5FA"
PINK = "#FB7185"


def create_section_header(parent, number: str, title: str, subtitle: str = "") -> tk.Frame:
    frame = tk.Frame(parent, bg=PANEL)
    badge = tk.Label(frame, text=number, bg="#083B52", fg=CYAN,
                     font=("Segoe UI", 9, "bold"), padx=10, pady=6)
    badge.pack(side="left")
    text = tk.Frame(frame, bg=PANEL)
    text.pack(side="left", padx=(10, 0))
    tk.Label(text, text=title, bg=PANEL, fg=FG, font=("Segoe UI", 14, "bold")).pack(anchor="w")
    if subtitle:
        tk.Label(text, text=subtitle, bg=PANEL, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w")
    return frame


def create_stat_card(parent, title: str, value: str, color: str, subtitle: str = "") -> dict:
    shell = tk.Frame(parent, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
    accent = tk.Frame(shell, bg=color, height=4)
    accent.pack(fill="x")
    card = tk.Frame(shell, bg=CARD, padx=16, pady=14)
    card.pack(fill="both", expand=True)
    tk.Label(card, text=title.upper(), bg=CARD, fg=MUTED,
             font=("Segoe UI", 8, "bold")).pack(anchor="w")
    value_label = tk.Label(card, text=value, bg=CARD, fg=color,
                           font=("Segoe UI", 18, "bold"), wraplength=220, justify="left")
    value_label.pack(anchor="w", pady=(6, 0))
    sub_label = tk.Label(card, text=subtitle, bg=CARD, fg=MUTED,
                         font=("Segoe UI", 8), wraplength=220, justify="left")
    sub_label.pack(anchor="w", pady=(4, 0))
    return {"frame": shell, "value": value_label, "subtitle": sub_label}


def create_action_button(parent, text: str, command, bg: str, fg: str, icon: str = "") -> tk.Button:
    label = f"{icon}  {text}" if icon else text
    return tk.Button(
        parent, text=label, command=command, bg=bg, fg=fg,
        activebackground=bg, activeforeground=fg, relief="flat",
        cursor="hand2", font=("Segoe UI", 10, "bold"), pady=11, padx=8,
    )


def create_input_group(parent, label: str, widget: tk.Widget, row: int) -> None:
    tk.Label(parent, text=label, bg=PANEL, fg=FG,
             font=("Segoe UI", 9, "bold")).grid(row=row, column=0, sticky="w", pady=(10, 4))
    widget.grid(row=row + 1, column=0, sticky="ew", ipady=5)


def build_dashboard_accent(parent: tk.Widget) -> tk.Canvas:
    """Subtle route-network accent for the results panel background."""
    canvas = tk.Canvas(parent, bg=PANEL, highlightthickness=0, bd=0)
    canvas.place(relx=0, rely=0, relwidth=1, relheight=1)

    nodes = [
        (0.12, 0.78, CYAN), (0.28, 0.62, ORANGE), (0.45, 0.50, GREEN),
        (0.62, 0.58, BLUE), (0.82, 0.72, PINK), (0.90, 0.40, PURPLE),
    ]
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5)]

    def redraw(_event=None):
        canvas.delete("accent")
        width = max(canvas.winfo_width(), 400)
        height = max(canvas.winfo_height(), 300)
        canvas.create_line(
            width * 0.08, height * 0.88, width * 0.92, height * 0.35,
            fill="#12314f", width=14, smooth=True, tags="accent",
        )
        canvas.create_line(
            width * 0.08, height * 0.88, width * 0.92, height * 0.35,
            fill="#1d4d73", width=2, dash=(10, 12), tags="accent",
        )
        positions = [(x * width, y * height) for x, y, _ in nodes]
        for i, j in edges:
            x1, y1 = positions[i]
            x2, y2 = positions[j]
            canvas.create_line(x1, y1, x2, y2, fill="#214263", width=2, tags="accent")
        for (x, y, color), (px, py) in zip(nodes, positions):
            canvas.create_oval(px - 10, py - 10, px + 10, py + 10, fill=CARD, outline=color, width=2, tags="accent")

    canvas.bind("<Configure>", redraw)
    parent.after(60, redraw)
    canvas.lower()
    return canvas


def build_top_bar(parent, user_label: tk.Label, buttons: dict) -> tk.Frame:
    bar = tk.Frame(parent, bg="#08192b", padx=20, pady=14,
                   highlightbackground=BORDER, highlightthickness=1)
    left = tk.Frame(bar, bg="#08192b")
    left.pack(side="left", fill="y")
    tk.Label(left, text="AI ROUTE OPTIMIZER", bg="#08192b", fg=CYAN,
             font=("Segoe UI", 10, "bold")).pack(anchor="w")
    tk.Label(left, text="Smart Dashboard", bg="#08192b", fg=FG,
             font=("Segoe UI", 20, "bold")).pack(anchor="w", pady=(2, 0))

    chips = tk.Frame(bar, bg="#08192b")
    chips.pack(side="left", padx=(28, 0))
    for text, color in [
        ("7 AI Algorithms", CYAN),
        ("Transport Budget", GREEN),
        ("Rest Area Stops", ORANGE),
        ("Route History", PURPLE),
    ]:
        chip = tk.Label(chips, text=text, bg=CARD, fg=color, padx=10, pady=5,
                        font=("Segoe UI", 8, "bold"))
        chip.pack(side="left", padx=(0, 8), pady=14)

    right = tk.Frame(bar, bg="#08192b")
    right.pack(side="right")
    user_label.pack(in_=right, side="right", padx=(12, 0))
    for key in ("logout", "admin", "profile"):
        buttons[key].pack(side="right", padx=4)
    return bar
