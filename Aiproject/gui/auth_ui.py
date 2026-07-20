"""Professional login background with transport imagery."""
from __future__ import annotations

import tkinter as tk
from pathlib import Path

# Theme colours aligned with the main dashboard.
BG = "#04101f"
PANEL = "#0c1b2f"
CYAN = "#22d3ee"
ORANGE = "#ff9700"
GREEN = "#34d399"
MUTED = "#7f93ad"
WHITE = "#f8fafc"

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
LOGIN_BG_PATH = ASSETS_DIR / "login_bg.png"

try:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageTk

    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# Stylised intercity network for the vector fallback backdrop.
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


def _draw_vector_background(canvas: tk.Canvas, width: int, height: int) -> None:
    """Fallback canvas backdrop when the transport image is unavailable."""
    for i, color in enumerate(["#06182b", "#081f35", "#0a2540", "#071a2d"]):
        y0 = int(height * i / 4)
        y1 = int(height * (i + 1) / 4)
        canvas.create_rectangle(0, y0, width, y1, fill=color, outline="", tags="bg")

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

    for city, x, y, color in NETWORK:
        px, py = x * width, y * height
        canvas.create_oval(px - 16, py - 16, px + 16, py + 16, fill=PANEL, outline=color, width=3, tags="bg")
        canvas.create_oval(px - 6, py - 6, px + 6, py + 6, fill=color, outline="", tags="bg")
        canvas.create_text(px, py + 28, text=city, fill=WHITE, font=("Segoe UI", 9, "bold"), tags="bg")


def _compose_login_image(width: int, height: int):
    """Load and style the transport background image for the login screen."""
    base = Image.open(LOGIN_BG_PATH).convert("RGB")
    base = base.resize((width, height), Image.Resampling.LANCZOS)
    base = ImageEnhance.Brightness(base).enhance(0.72)
    base = ImageEnhance.Contrast(base).enhance(1.08)
    base = base.filter(ImageFilter.GaussianBlur(radius=0.6))

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for x in range(width):
        alpha = int(210 * (1 - x / max(width, 1) * 0.85))
        draw.line([(x, 0), (x, height)], fill=(4, 16, 31, min(alpha, 220)))
    draw.rectangle((0, 0, int(width * 0.58), height), fill=(4, 16, 31, 120))
    draw.rectangle((int(width * 0.54), 0, width, height), fill=(4, 16, 31, 90))

    composed = Image.alpha_composite(base.convert("RGBA"), overlay)
    return composed


def _draw_image_overlays(canvas: tk.Canvas, width: int, height: int) -> None:
    """Transport badges and headline drawn on top of the photo background."""
    canvas.create_text(
        width * 0.07, height * 0.10,
        text="AI ROUTE OPTIMIZATION",
        anchor="nw", fill=WHITE, font=("Segoe UI", 30, "bold"), tags="overlay",
    )
    canvas.create_text(
        width * 0.07, height * 0.18,
        text="Buses • Cars • Premium Coaches • Smart Pakistani Routes",
        anchor="nw", fill=MUTED, font=("Segoe UI", 13), tags="overlay",
    )

    badges = [
        (0.07, "LOCAL BUS", CYAN),
        (0.20, "DAEWOO AC", ORANGE),
        (0.33, "PREMIUM CAR", GREEN),
    ]
    for x_ratio, label, color in badges:
        x0, y0 = width * x_ratio, height * 0.26
        canvas.create_rectangle(x0, y0, x0 + 130, y0 + 34, fill=PANEL, outline=color, width=2, tags="overlay")
        canvas.create_text(x0 + 65, y0 + 17, text=label, fill=color, font=("Segoe UI", 8, "bold"), tags="overlay")

    canvas.create_text(
        width * 0.07, height * 0.36,
        text="Plan intercity journeys with real transport fares\nand AI-powered shortest-route search.",
        anchor="nw", fill=WHITE, font=("Segoe UI", 12), tags="overlay",
    )


def build_auth_background(parent: tk.Widget) -> tk.Canvas:
    """Full-screen transport-themed login background with bus/car imagery."""
    canvas = tk.Canvas(parent, bg=BG, highlightthickness=0, bd=0)
    canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
    canvas._image_ref = None  # Prevent garbage collection of PhotoImage.

    def redraw(event=None):
        width = max(canvas.winfo_width(), 800)
        height = max(canvas.winfo_height(), 600)
        canvas.delete("all")

        if HAS_PIL and LOGIN_BG_PATH.exists():
            composed = _compose_login_image(width, height)
            photo = ImageTk.PhotoImage(composed)
            canvas._image_ref = photo
            canvas.create_image(0, 0, anchor="nw", image=photo, tags="bg")
            _draw_image_overlays(canvas, width, height)
        else:
            _draw_vector_background(canvas, width, height)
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

        card_x = width * 0.58
        canvas.create_rectangle(
            card_x - 24, height * 0.10, width - 16, height * 0.90,
            fill="#06111f", outline="#29415f", width=1, stipple="gray25", tags="overlay",
        )

    canvas.bind("<Configure>", redraw)
    parent.after(80, redraw)
    return canvas
