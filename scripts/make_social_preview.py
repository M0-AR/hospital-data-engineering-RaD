#!/usr/bin/env python3
"""Render the 1200x630 social preview card."""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "assets" / "social-preview.png"
W, H = 1200, 630

TEAL = (45, 212, 191)
BLUE = (56, 189, 248)
CORAL = (251, 113, 133)
TEXT = (232, 244, 246)
MUTED = (157, 182, 191)
DARK = (7, 17, 26)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def rounded(draw: ImageDraw.ImageDraw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def main() -> None:
    random.seed(7)
    image = Image.new("RGB", (W, H), DARK)
    draw = ImageDraw.Draw(image)

    for y in range(H):
        ratio = y / H
        color = (
            int(7 + ratio * 6),
            int(17 + ratio * 16),
            int(26 + ratio * 18),
        )
        draw.line([(0, y), (W, y)], fill=color)

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    for radius, alpha in [(430, 34), (320, 30), (220, 26), (140, 22)]:
        glow_draw.ellipse((760 - radius, 300 - radius, 760 + radius, 300 + radius), fill=(*TEAL, alpha))
    for radius, alpha in [(300, 28), (200, 24), (110, 20)]:
        glow_draw.ellipse((1030 - radius, 120 - radius, 1030 + radius, 120 + radius), fill=(*CORAL, alpha))
    image = Image.alpha_composite(image.convert("RGBA"), glow).convert("RGB")
    draw = ImageDraw.Draw(image)

    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grid_draw = ImageDraw.Draw(grid)
    for x in range(0, W, 40):
        grid_draw.line([(x, 0), (x, H)], fill=(255, 255, 255, 10), width=1)
    for y in range(0, H, 40):
        grid_draw.line([(0, y), (W, y)], fill=(255, 255, 255, 10), width=1)
    image = Image.alpha_composite(image.convert("RGBA"), grid).convert("RGB")
    draw = ImageDraw.Draw(image)

    draw.ellipse((64, 46, 100, 82), fill=(15, 47, 57), outline=(*TEAL, 255), width=2)
    draw.arc((70, 54, 94, 76), 200, 340, fill=TEAL, width=3)
    draw.text((112, 50), "RenalInsight", font=font(27, True), fill=TEXT)

    draw.text((64, 146), "OPEN-SOURCE CLINICAL DATA ENGINEERING", font=font(15, True), fill=TEAL)
    draw.line((64, 172, 98, 172), fill=TEAL, width=2)

    draw.text((62, 206), "Renal-cancer data,", font=font(54, True), fill=TEXT)
    draw.text((62, 272), "made understandable.", font=font(54, True), fill=TEAL)

    body = font(21)
    draw.text((64, 360), "Search notes, build cohorts and understand", font=body, fill=MUTED)
    draw.text((64, 391), "renal-cancer data — without sending a single", font=body, fill=MUTED)
    draw.text((64, 422), "record to the cloud.", font=body, fill=MUTED)

    chip_y = 500
    for label, color, x in [("MIT licensed", TEAL, 64), ("Python 3.10+", BLUE, 222), ("Synthetic demo", CORAL, 410)]:
        width = draw.textlength(label, font=font(16, True)) + 34
        rounded(draw, (x, chip_y, x + width, chip_y + 38), 19, fill=(10, 30, 40), outline=color, width=1)
        draw.text((x + 17, chip_y + 9), label, font=font(16, True), fill=color)

    draw.text((64, 582), "github.com/M0-AR/hospital-data-engineering-RaD", font=font(15), fill=(122, 151, 161))

    points = []
    for _ in range(520):
        theta = random.random() * math.tau
        phi = math.acos(2 * random.random() - 1)
        r = 0.94 + random.random() * 0.12
        points.append(
            (
                r * math.sin(phi) * math.cos(theta) * 1.34,
                r * math.cos(phi) * 0.94,
                r * math.sin(phi) * math.sin(theta) * 0.68,
            )
        )
    cx, cy, scale = 1000, 315, 150
    angle = 0.6
    projected = []
    shaped = []
    for x, y, z in points:
        dent = math.exp(-(((x + 0.75) * 3.4) ** 2)) * 0.28
        shaped.append((x * 1.34 - dent, y * 0.94, z * 0.68))
    for x, y, z in shaped:
        rx = x * math.cos(angle) - z * math.sin(angle)
        rz = x * math.sin(angle) + z * math.cos(angle)
        perspective = 1 / (1.9 - rz * 0.5)
        projected.append((cx + rx * scale * perspective, cy + y * scale * perspective, perspective))
    for x, y, perspective in sorted(projected, key=lambda item: item[2]):
        alpha = max(20, min(120, int(perspective * 70)))
        size = 1 if perspective < 0.85 else 2
        draw.ellipse((x - size, y - size, x + size, y + size), fill=(*TEAL, alpha))

    for ring_scale, alpha in [(1.0, 50), (0.94, 40), (0.86, 30)]:
        box = (
            cx - scale * 1.32 * ring_scale,
            cy - scale * 0.92 * ring_scale,
            cx + scale * 1.32 * ring_scale,
            cy + scale * 0.92 * ring_scale,
        )
        draw.ellipse(box, outline=(*TEAL, alpha), width=1)
        draw.arc(box, 200, 340, fill=(*TEAL, min(255, alpha + 70)), width=2)

    for offset_x, offset_y, radius, alpha in [(44, 38, 24, 90), (44, 38, 14, 160)]:
        draw.ellipse(
            (cx + offset_x - radius, cy + offset_y - radius, cx + offset_x + radius, cy + offset_y + radius),
            fill=(*CORAL, 30) if radius > 20 else None,
            outline=(*CORAL, alpha) if radius > 20 else None,
            width=2,
        )
    draw.ellipse((cx + 34, cy + 28, cx + 54, cy + 48), fill=CORAL)
    draw.ellipse((cx + 38, cy + 32, cx + 48, cy + 42), fill=(255, 190, 200))

    label_font = font(14, True)
    rounded(draw, (842, 168, 970, 202), 17, fill=(7, 17, 26), outline=CORAL)
    draw.text((856, 177), "TUMOUR · 28 MM", font=label_font, fill=CORAL)
    rounded(draw, (1012, 438, 1148, 472), 17, fill=(7, 17, 26), outline=TEAL)
    draw.text((1026, 447), "LOCAL ONLY", font=label_font, fill=TEAL)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUT, optimize=True)
    print(f"Wrote {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
