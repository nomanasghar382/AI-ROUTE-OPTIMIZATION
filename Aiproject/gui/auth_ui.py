"""Professional login background with route optimization visuals."""
from __future__ import annotations

import tkinter as tk

# Theme colours aligned with the main dashboard.
BG = "#04101f"
PANEL = "#0c1b2f"
CYAN = "#22d3ee"
ORANGE = "#ff9700"
GREEN = "#34d399"
MUTED = "#7f93ad"
WHITE = "#f8fafc"

# Stylised intercity network for the login backdrop.
NETWORK = [
    ("Islamabad", 0.18, 0.30, GREEN),
    ("Peshawar", 0.10, 0.22, GREEN),
    ("Lahore", 0.52, 0.42, ORANGE),
    ("Multan", 0.48, 0.58, ORANGE),
    ("Karachi", 0.78, 0.78, CYAN),
    ("Hyderabad", 0.70, 0.68, CYAN),
    ("Quetta", 0.22, 0.72, MUTED),
]

ROUTE_EDGES = [
    ("Islamabad", "Peshawar"),
    ("Islamabad", "Lahore"),
    ("Lahore", "Multan"),
    ("Multan", "Hyderabad"),
    ("Hyderabad", "Karachi"),
    ("Lahore", "Karachi"),
    ("Multan", "Quetta"),
]


def _city_pos(name: str) -> tuple[float, float]:
    for city, x, y, _color in NETWORK:
        if city == name:
            return x, y
    return 0.5, 0.5


def build_auth_background(parent: tk.Widget) -> tk.Canvas:
    """Draw a full-screen transport / route optimization themed background."""
    canvas = tk.Canvas(parent, bg=BG, highlightthickness=0, bd=0)
    canvas.place(relx=0, rely=0, relwidth=1, relheight=1)

    def redraw(event=None):
        canvas.delete("bg")
        width = max(canvas.winfo_width(), 800)
        height = max(canvas.winfo_height(), 600)

        # Soft gradient bands.
        for i, color in enumerate(["#06182b", "#081f35", "#0a2540", "#071a2d"]):
            y0 = int(height * i / 4)
            y1 = int(height * (i + 1) / 4)
            canvas.create_rectangle(0, y0, width, y1, fill=color, outline="", tags="bg")

        # Decorative motorway curves.
        canvas.create_line(
            width * 0.05, height * 0.82, width * 0.35, height * 0.55,
            width * 0.62, height * 0.48, width * 0.95, height * 0.72,
            fill="#173552", width=18, smooth=True, tags="bg",
        )
        canvas.create_line(
            width * 0.05, height * 0.82, width * 0.35, height * 0.55,
            width * 0.62, height * 0.48, width * 0.95, height * 0.72,
            fill=ORANGE, width=4, smooth=True, tags="bg",
        )

        # Route edges.
        for start, end in ROUTE_EDGES:
            x1, y1 = _city_pos(start)
            x2, y2 = _city_pos(end)
            canvas.create_line(
                x1 * width, y1 * height, x2 * width, y2 * height,
                fill="#2d4f73", width=3, tags="bg",
            )
            canvas.create_line(
                x1 * width, y1 * height, x2 * width, y2 * height,
                fill=CYAN, width=1, dash=(6, 8), tags="bg",
            )

        # City nodes.
        for city, x, y, color in NETWORK:
            px, py = x * width, y * height
            canvas.create_oval(px - 16, py - 16, px + 16, py + 16, fill=PANEL, outline=color, width=3, tags="bg")
            canvas.create_oval(px - 6, py - 6, px + 6, py + 6, fill=color, outline="", tags="bg")
            canvas.create_text(px, py + 28, text=city, fill=WHITE, font=("Segoe UI", 9, "bold"), tags="bg")

        # Transport icons (simple vector shapes).
        canvas.create_rectangle(width * 0.08, height * 0.10, width * 0.20, height * 0.18,
                                fill=PANEL, outline=CYAN, width=2, tags="bg")
        canvas.create_text(width * 0.14, height * 0.14, text="LOCAL", fill=CYAN,
                           font=("Segoe UI", 8, "bold"), tags="bg")

        canvas.create_rectangle(width * 0.24, height * 0.10, width * 0.38, height * 0.18,
                                fill=PANEL, outline=ORANGE, width=2, tags="bg")
        canvas.create_text(width * 0.31, height * 0.14, text="DAEWOO", fill=ORANGE,
                           font=("Segoe UI", 8, "bold"), tags="bg")

        canvas.create_rectangle(width * 0.42, height * 0.10, width * 0.60, height * 0.18,
                                fill=PANEL, outline=GREEN, width=2, tags="bg")
        canvas.create_text(width * 0.51, height * 0.14, text="PREMIUM COACH", fill=GREEN,
                           font=("Segoe UI", 8, "bold"), tags="bg")

        # Headline on the left.
        canvas.create_text(
            width * 0.08, height * 0.30,
            text="AI ROUTE OPTIMIZATION",
            anchor="nw", fill=WHITE, font=("Segoe UI", 30, "bold"), tags="bg",
        )
        canvas.create_text(
            width * 0.08, height * 0.38,
            text="Smart transport planning for Pakistani intercity travel",
            anchor="nw", fill=MUTED, font=("Segoe UI", 13), tags="bg",
        )
        canvas.create_text(
            width * 0.08, height * 0.44,
            text="Local  •  Daewoo  •  Premium  •  Budget-aware routes",
            anchor="nw", fill=CYAN, font=("Segoe UI", 11, "bold"), tags="bg",
        )

        # Dim overlay behind the login card area.
        card_x = width * 0.58
        canvas.create_rectangle(card_x - 30, height * 0.12, width - 20, height * 0.88,
                                fill="#06111f", outline="#29415f", width=1, stipple="gray25", tags="bg")

    canvas.bind("<Configure>", redraw)
    parent.after(80, redraw)
    return canvas
