#!/usr/bin/env python3
"""Create a visual preview sheet for app icon masks and small sizes."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError as exc:  # pragma: no cover
    raise SystemExit("Pillow is required. Install it with: python -m pip install pillow") from exc


RESAMPLE = Image.Resampling.LANCZOS


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--master", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--platform", default="all", choices=("all", "apple", "macos", "android"))
    parser.add_argument("--foreground", type=Path)
    parser.add_argument("--background", type=Path)
    return parser.parse_args()


def load(path: Path) -> Image.Image:
    return ImageOps.exif_transpose(Image.open(path)).convert("RGBA")


def fit(image: Image.Image, size: int) -> Image.Image:
    return ImageOps.fit(image, (size, size), method=RESAMPLE, centering=(0.5, 0.5))


def checker(size: tuple[int, int], block: int = 16) -> Image.Image:
    image = Image.new("RGB", size, "#f8fafc")
    draw = ImageDraw.Draw(image)
    for y in range(0, size[1], block):
        for x in range(0, size[0], block):
            if (x // block + y // block) % 2:
                draw.rectangle((x, y, x + block - 1, y + block - 1), fill="#e5e7eb")
    return image.convert("RGBA")


def superellipse_mask(size: int, exponent: float = 5.0) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    pixels = mask.load()
    half = (size - 1) / 2
    radius = size / 2
    for y in range(size):
        ny = abs((y - half) / radius)
        for x in range(size):
            nx = abs((x - half) / radius)
            if math.pow(nx, exponent) + math.pow(ny, exponent) <= 1:
                pixels[x, y] = 255
    return mask


def circle_mask(size: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    return mask


def rounded_mask(size: int, radius: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    return mask


def apply_mask(image: Image.Image, mask: Image.Image) -> Image.Image:
    out = Image.new("RGBA", image.size, (0, 0, 0, 0))
    out.alpha_composite(image.convert("RGBA"))
    out.putalpha(mask)
    return out


def paste_card(sheet: Image.Image, icon: Image.Image, xy: tuple[int, int], label: str, font: ImageFont.ImageFont) -> None:
    x, y = xy
    draw = ImageDraw.Draw(sheet)
    card = (x, y, x + 220, y + 260)
    draw.rounded_rectangle(card, radius=18, fill="#ffffff", outline="#d1d5db")
    base = checker((160, 160))
    base.alpha_composite(fit(icon, 160))
    sheet.alpha_composite(base, (x + 30, y + 24))
    draw.text((x + 30, y + 198), label, fill="#111827", font=font)


def compose_android(master: Image.Image, foreground: Image.Image | None, background: Image.Image | None) -> Image.Image:
    if foreground is None:
        return fit(master, 512)
    bg = fit(background, 512) if background is not None else Image.new("RGBA", (512, 512), (31, 41, 55, 255))
    fg = fit(foreground, 512)
    bg.alpha_composite(fg)
    return bg


def preview_samples(
    master: Image.Image,
    foreground: Image.Image | None,
    background: Image.Image | None,
    platform: str,
) -> list[tuple[Image.Image, str]]:
    apple = fit(master, 512)
    android = compose_android(master, foreground, background)
    if platform == "macos":
        return [
            (apply_mask(apple, superellipse_mask(512)), "macOS mask"),
            (fit(master, 512), "Raw 512"),
            (fit(master, 512), "Dock 512"),
            (fit(master, 256), "Finder 256"),
            (fit(master, 128), "Launchpad 128"),
            (fit(master, 64), "Spotlight 64"),
            (fit(master, 32), "Small 32"),
            (fit(master, 16), "Tiny 16"),
        ]
    if platform == "android":
        return [
            (apply_mask(android, circle_mask(512)), "Android circle"),
            (apply_mask(android, rounded_mask(512, 110)), "Android rounded"),
            (fit(android, 512), "Raw 512"),
            (fit(android, 432), "xxxhdpi 432"),
            (fit(android, 192), "Launcher 192"),
            (fit(android, 144), "xxhdpi 144"),
            (fit(android, 96), "xhdpi 96"),
            (fit(android, 48), "mdpi 48"),
        ]
    if platform == "apple":
        return [
            (apply_mask(apple, superellipse_mask(512)), "Apple squircle"),
            (fit(master, 512), "Raw 512"),
            (fit(master, 180), "iPhone 180"),
            (fit(master, 167), "iPad 167"),
            (fit(master, 128), "macOS 128"),
            (fit(master, 64), "macOS 64"),
            (fit(master, 58), "Settings 58"),
            (fit(master, 32), "Small 32"),
        ]
    return [
        (apply_mask(apple, superellipse_mask(512)), "Apple squircle"),
        (apply_mask(android, circle_mask(512)), "Android circle"),
        (apply_mask(android, rounded_mask(512, 110)), "Android rounded"),
        (fit(master, 512), "Raw square"),
        (fit(master, 180), "iPhone 180"),
        (fit(master, 58), "Settings 58"),
        (fit(android, 192), "Android 192"),
        (fit(android, 48), "Android 48"),
    ]


def main() -> None:
    args = parse_args()
    master = load(args.master)
    foreground = load(args.foreground) if args.foreground else None
    background = load(args.background) if args.background else None
    font = ImageFont.load_default()

    sheet = Image.new("RGBA", (1040, 720), "#f3f4f6")
    draw = ImageDraw.Draw(sheet)
    draw.text((32, 28), f"App Icon Preview - {args.platform}", fill="#111827", font=font)

    samples = preview_samples(master, foreground, background, args.platform)

    positions = [(32, 70), (284, 70), (536, 70), (788, 70), (32, 380), (284, 380), (536, 380), (788, 380)]
    for (icon, label), pos in zip(samples, positions):
        paste_card(sheet, icon, pos, label, font)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    sheet.convert("RGB").save(args.out, "PNG", optimize=True)
    print(f"Wrote preview: {args.out}")


if __name__ == "__main__":
    main()
