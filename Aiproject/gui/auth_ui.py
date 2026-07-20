"""Professional login hero background for the sign-in screen."""
from __future__ import annotations

import tkinter as tk
from pathlib import Path

BG = "#040d18"
CYAN = "#22d3ee"
ORANGE = "#ff9700"
GREEN = "#34d399"
MUTED = "#8ba3be"
WHITE = "#f8fafc"

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
LOGIN_BG_PATH = ASSETS_DIR / "login_bg.png"

try:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageTk

    HAS_PIL = True
except ImportError:
    HAS_PIL = False


def ensure_login_background() -> None:
    """Create a polished transport-themed background if missing."""
    if not HAS_PIL:
        return
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    if LOGIN_BG_PATH.exists() and LOGIN_BG_PATH.stat().st_size > 20000:
        return

    w, h = 1920, 1080
    img = Image.new("RGB", (w, h), "#071a2e")
    draw = ImageDraw.Draw(img)

    # Sky gradient
    for y in range(h):
        t = y / h
        draw.line(
            [(0, y), (w, y)],
            fill=(
                int(6 + 18 * t),
                int(22 + 42 * t),
                int(48 + 58 * t),
            ),
        )

    # Distant glow (city / horizon)
    for radius in range(420, 80, -28):
        alpha = int(18 * (420 - radius) / 340)
        draw.ellipse(
            (w * 0.18 - radius, h * 0.42 - radius // 2, w * 0.18 + radius, h * 0.42 + radius // 2),
            fill=(20, 80, 120, alpha),
        )

    # Hills
    hill = [(0, h * 0.55), (w * 0.2, h * 0.46), (w * 0.45, h * 0.52), (w * 0.7, h * 0.44), (w, h * 0.5), (w, h), (0, h)]
    draw.polygon(hill, fill="#0a2238")

    # Motorway surface
    road_top = int(h * 0.62)
    draw.polygon([(0, road_top), (w, road_top - 80), (w, h), (0, h)], fill="#111c2b")
    draw.polygon([(0, road_top + 40), (w, road_top - 20), (w, h), (0, h)], fill="#0d1522")

    # Lane markings (perspective)
    for i in range(14):
        t = i / 13
        x1 = int(w * (0.08 + t * 0.38))
        x2 = int(w * (0.92 - t * 0.12))
        y = int(road_top + 50 + t * (h - road_top - 80))
        draw.line([(x1, y), (x2, y)], fill="#fbbf24", width=max(2, int(5 - t * 2)))

    def draw_bus(x: int, y: int, scale: float, body: str, accent: str) -> None:
        bw, bh = int(260 * scale), int(90 * scale)
        draw.rounded_rectangle((x, y, x + bw, y + bh), radius=int(14 * scale), fill=body, outline=accent, width=3)
        draw.rectangle((x + int(18 * scale), y + int(14 * scale), x + bw - int(18 * scale), y + int(48 * scale)), fill="#0b1220")
        for wx in range(x + int(30 * scale), x + bw - int(30 * scale), int(42 * scale)):
            draw.ellipse((wx, y + bh - int(8 * scale), wx + int(26 * scale), y + bh + int(22 * scale)), fill="#1f2937")

    def draw_car(x: int, y: int, scale: float, body: str) -> None:
        cw, ch = int(150 * scale), int(58 * scale)
        draw.rounded_rectangle((x, y + int(18 * scale), x + cw, y + ch), radius=int(10 * scale), fill=body)
        draw.polygon(
            [
                (x + int(28 * scale), y + int(18 * scale)),
                (x + int(118 * scale), y + int(18 * scale)),
                (x + int(100 * scale), y + int(2 * scale)),
                (x + int(42 * scale), y + int(2 * scale)),
            ],
            fill="#0b1220",
        )
        for wx in (x + int(22 * scale), x + int(100 * scale)):
            draw.ellipse((wx, y + ch - int(6 * scale), wx + int(24 * scale), y + ch + int(18 * scale)), fill="#111827")

    draw_bus(120, int(h * 0.68), 1.0, "#0e4f68", CYAN)
    draw_car(520, int(h * 0.74), 1.0, "#1d4ed8")
    draw_bus(860, int(h * 0.70), 0.85, "#7c2d12", ORANGE)
    draw_car(1180, int(h * 0.76), 0.9, "#be123c")

    # Route network overlay (left side)
    nodes = [(140, 220), (300, 180), (480, 240), (360, 340), (200, 400), (520, 420)]
    edges = [(0, 1), (1, 2), (1, 3), (0, 4), (3, 4), (3, 5), (2, 5)]
    for i, j in edges:
        x1, y1 = nodes[i]
        x2, y2 = nodes[j]
        draw.line([(x1, y1), (x2, y2)], fill=(34, 211, 238, 80), width=2)
    for x, y in nodes:
        draw.ellipse((x - 8, y - 8, x + 8, y + 8), fill=CYAN, outline=WHITE, width=2)

    # Darken right side for login card readability
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    for x in range(w):
        t = max(0, (x - w * 0.45) / (w * 0.55))
        alpha = int(190 * t)
        odraw.line([(x, 0), (x, h)], fill=(4, 13, 24, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    img = img.filter(ImageFilter.GaussianBlur(radius=0.35))
    img.save(LOGIN_BG_PATH, optimize=True)


def _compose_login_image(width: int, height: int):
    ensure_login_background()
    base = Image.open(LOGIN_BG_PATH).convert("RGB")
    base = base.resize((width, height), Image.Resampling.LANCZOS)
    base = ImageEnhance.Brightness(base).enhance(0.88)
    return base.convert("RGBA")


def _draw_hero_text(canvas: tk.Canvas, width: int, height: int) -> None:
    """Branding on the left — kept minimal so the login card stays clean."""
    x = min(width * 0.06, 80)
    canvas.create_text(
        x, height * 0.14,
        text="AI ROUTE\nOPTIMIZATION",
        anchor="nw", fill=WHITE, font=("Segoe UI", 34, "bold"), tags="hero",
    )
    canvas.create_text(
        x, height * 0.30,
        text="Pakistan Intercity Travel  •  AI Route Search  •  Live Transport Fares",
        anchor="nw", fill=MUTED, font=("Segoe UI", 12), tags="hero",
    )

    stats = [
        ("45+", "Cities", CYAN),
        ("7", "AI Algorithms", ORANGE),
        ("3", "Transport Classes", GREEN),
    ]
    y0 = height * 0.40
    for i, (value, label, color) in enumerate(stats):
        bx = x + i * 130
        canvas.create_rectangle(bx, y0, bx + 110, y0 + 72, fill="#0c1b2f", outline=color, width=2, tags="hero")
        canvas.create_text(bx + 55, y0 + 26, text=value, fill=color, font=("Segoe UI", 22, "bold"), tags="hero")
        canvas.create_text(bx + 55, y0 + 52, text=label, fill=MUTED, font=("Segoe UI", 9, "bold"), tags="hero")


def build_auth_background(parent: tk.Widget) -> tk.Canvas:
    """Full-screen transport background for the login screen."""
    canvas = tk.Canvas(parent, bg=BG, highlightthickness=0, bd=0)
    canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
    canvas._image_ref = None

    def redraw(_event=None):
        width = max(canvas.winfo_width(), 900)
        height = max(canvas.winfo_height(), 600)
        canvas.delete("all")

        if HAS_PIL and LOGIN_BG_PATH.exists():
            composed = _compose_login_image(width, height)
            photo = ImageTk.PhotoImage(composed)
            canvas._image_ref = photo
            canvas.create_image(0, 0, anchor="nw", image=photo, tags="bg")
            _draw_hero_text(canvas, width, height)
        else:
            canvas.create_rectangle(0, 0, width, height, fill=BG, outline="", tags="bg")
            _draw_hero_text(canvas, width, height)

    canvas.bind("<Configure>", redraw)
    parent.after(80, redraw)
    return canvas
