"""Premium Apple-inspired login background and palette."""
from __future__ import annotations

import math
import tkinter as tk
from pathlib import Path

# Apple-inspired dark palette
BG = "#000000"
PANEL = "#1c1c1e"
CARD = "#2c2c2e"
INPUT = "#3a3a3c"
BORDER = "#48484a"
ACCENT = "#0a84ff"
ACCENT_SOFT = "#64d2ff"
MUTED = "#98989d"
WHITE = "#f5f5f7"
SUBTLE = "#636366"

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
LOGIN_BG_PATH = ASSETS_DIR / "login_bg.png"

try:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageTk

    HAS_PIL = True
except ImportError:
    HAS_PIL = False


def ensure_login_background() -> None:
    """Generate a premium mesh-gradient transport backdrop."""
    if not HAS_PIL:
        return
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    w, h = 2560, 1440
    img = Image.new("RGB", (w, h), "#050507")
    draw = ImageDraw.Draw(img)

    # Base vertical gradient (Apple dark mode feel)
    for y in range(h):
        t = y / h
        draw.line(
            [(0, y), (w, y)],
            fill=(
                int(5 + 8 * t),
                int(6 + 10 * t),
                int(10 + 16 * t),
            ),
        )

    # Soft mesh blobs
    blobs = [
        (w * 0.15, h * 0.22, 520, (10, 132, 255, 55)),
        (w * 0.38, h * 0.55, 640, (88, 86, 214, 42)),
        (w * 0.72, h * 0.30, 480, (48, 176, 199, 38)),
        (w * 0.55, h * 0.78, 700, (10, 132, 255, 28)),
    ]
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    for cx, cy, radius, color in blobs:
        for r in range(radius, 0, -12):
            alpha = int(color[3] * (r / radius) ** 2)
            odraw.ellipse(
                (cx - r, cy - r, cx + r, cy + r),
                fill=(color[0], color[1], color[2], alpha),
            )
    img = Image.alpha_composite(img.convert("RGBA"), overlay)

    # Subtle route arcs (abstract, not cartoon vehicles)
    route = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rdraw = ImageDraw.Draw(route)
    points = []
    for i in range(9):
        angle = math.pi * 0.15 + i * 0.22
        px = w * 0.12 + math.cos(angle) * w * 0.28
        py = h * 0.35 + math.sin(angle) * h * 0.22
        points.append((px, py))
        rdraw.ellipse((px - 5, py - 5, px + 5, py + 5), fill=(245, 245, 247, 180))
    for i in range(len(points) - 1):
        rdraw.line([points[i], points[i + 1]], fill=(10, 132, 255, 120), width=3)
    img = Image.alpha_composite(img, route)

    # Fine grid texture
    grid = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(grid)
    step = 48
    for x in range(0, w, step):
        gdraw.line([(x, 0), (x, h)], fill=(255, 255, 255, 6))
    for y in range(0, h, step):
        gdraw.line([(0, y), (w, y)], fill=(255, 255, 255, 6))
    img = Image.alpha_composite(img, grid)

    # Right-side vignette for login card
    vignette = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vdraw = ImageDraw.Draw(vignette)
    for x in range(w):
        t = max(0.0, (x - w * 0.42) / (w * 0.58))
        alpha = int(210 * t**1.2)
        vdraw.line([(x, 0), (x, h)], fill=(0, 0, 0, alpha))
    img = Image.alpha_composite(img, vignette)

    img = img.filter(ImageFilter.GaussianBlur(radius=1.2))
    img = ImageEnhance.Contrast(img).enhance(1.06)
    img.convert("RGB").save(LOGIN_BG_PATH, optimize=True)


def _compose_login_image(width: int, height: int):
    ensure_login_background()
    base = Image.open(LOGIN_BG_PATH).convert("RGB")
    base = base.resize((width, height), Image.Resampling.LANCZOS)
    base = ImageEnhance.Brightness(base).enhance(0.94)
    return base.convert("RGBA")


def _draw_hero_text(canvas: tk.Canvas, width: int, height: int) -> None:
    x = min(width * 0.08, 100)
    canvas.create_text(
        x, height * 0.16,
        text="AI Route Optimization",
        anchor="nw", fill=WHITE, font=("Segoe UI", 40, "bold"), tags="hero",
    )
    canvas.create_text(
        x, height * 0.24,
        text="Intelligent intercity planning for Pakistan",
        anchor="nw", fill=MUTED, font=("Segoe UI", 15), tags="hero",
    )
    canvas.create_text(
        x, height * 0.30,
        text="Routes  •  Transport fares  •  Live dashboard",
        anchor="nw", fill=SUBTLE, font=("Segoe UI", 12), tags="hero",
    )

    y0 = height * 0.40
    for i, (value, label) in enumerate([("45+", "Cities"), ("7", "Algorithms"), ("3", "Transport tiers")]):
        bx = x + i * 150
        canvas.create_rectangle(
            bx, y0, bx + 130, y0 + 78,
            fill="#141416", outline=BORDER, width=1, tags="hero",
        )
        canvas.create_line(bx, y0, bx + 130, y0, fill=ACCENT, width=3, tags="hero")
        canvas.create_text(bx + 18, y0 + 28, text=value, anchor="w", fill=WHITE,
                           font=("Segoe UI", 24, "bold"), tags="hero")
        canvas.create_text(bx + 18, y0 + 54, text=label, anchor="w", fill=MUTED,
                           font=("Segoe UI", 10), tags="hero")


def build_auth_background(parent: tk.Widget) -> tk.Canvas:
    """Full-screen premium background for login."""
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
