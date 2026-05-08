#!/usr/bin/env python3
"""Validate icon-pack dimensions and common platform constraints."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

try:
    from PIL import Image
except ImportError as exc:  # pragma: no cover
    raise SystemExit("Pillow is required. Install it with: python -m pip install pillow") from exc


ANDROID_DENSITIES = {
    "mdpi": (108, 48),
    "hdpi": (162, 72),
    "xhdpi": (216, 96),
    "xxhdpi": (324, 144),
    "xxxhdpi": (432, 192),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", required=True, type=Path, help="Icon pack directory.")
    return parser.parse_args()


def png_info(path: Path) -> tuple[tuple[int, int], str, bool]:
    with Image.open(path) as image:
        has_alpha = "A" in image.getbands()
        return image.size, image.mode, has_alpha


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)

    def require_file(self, path: Path) -> bool:
        if not path.exists():
            self.error(f"Missing file: {path}")
            return False
        return True

    def check_png(self, path: Path, size: int, *, no_alpha_channel: bool = False, max_bytes: int | None = None) -> None:
        if not self.require_file(path):
            return
        actual_size, mode, has_alpha = png_info(path)
        if actual_size != (size, size):
            self.error(f"{path}: expected {size}x{size}, got {actual_size[0]}x{actual_size[1]}")
        if no_alpha_channel and has_alpha:
            self.error(f"{path}: Apple output must not contain an alpha channel, got mode {mode}")
        if max_bytes is not None and path.stat().st_size > max_bytes:
            self.error(f"{path}: expected <= {max_bytes} bytes, got {path.stat().st_size}")

    def emit(self) -> int:
        for warning in self.warnings:
            print(f"WARN: {warning}")
        for error in self.errors:
            print(f"ERROR: {error}")
        if self.errors:
            print(f"FAIL: {len(self.errors)} error(s), {len(self.warnings)} warning(s)")
            return 1
        print(f"PASS: icon pack validated with {len(self.warnings)} warning(s)")
        return 0


def check_appiconset(report: Report, appiconset: Path, no_alpha: bool) -> None:
    contents = appiconset / "Contents.json"
    if not report.require_file(contents):
        return
    data = json.loads(contents.read_text(encoding="utf-8"))
    for item in data.get("images", []):
        filename = item.get("filename")
        size_label = item.get("size", "")
        scale = item.get("scale", "1x")
        if not filename:
            continue
        base = float(size_label.split("x", 1)[0])
        multiplier = int(scale.rstrip("x"))
        expected = int(round(base * multiplier))
        report.check_png(appiconset / filename, expected, no_alpha_channel=no_alpha)


def expected_platforms(pack: Path) -> set[str]:
    manifest = pack / "manifest.json"
    if manifest.exists():
        data = json.loads(manifest.read_text(encoding="utf-8"))
        resolved = data.get("resolved_platforms")
        if isinstance(resolved, list):
            return {str(item) for item in resolved}
        platforms = data.get("platforms")
        if platforms == "all":
            return {"ios", "macos", "android"}
        if platforms == "apple":
            return {"ios", "macos"}
        if platforms in {"ios", "macos", "android"}:
            return {platforms}

    inferred: set[str] = set()
    if (pack / "apple" / "ios" / "AppIcon.appiconset").exists():
        inferred.add("ios")
    if (pack / "apple" / "macos" / "AppIcon.appiconset").exists():
        inferred.add("macos")
    if (pack / "android").exists():
        inferred.add("android")
    return inferred


def check_apple(report: Report, pack: Path, expected: set[str]) -> None:
    apple = pack / "apple"
    expects_apple = bool({"ios", "macos"} & expected)
    if not apple.exists():
        if expects_apple:
            report.error(f"Missing directory: {apple}")
        return
    if expects_apple:
        report.check_png(apple / "master" / "AppIcon-1024.png", 1024, no_alpha_channel=True)

    ios = apple / "ios" / "AppIcon.appiconset"
    macos = apple / "macos" / "AppIcon.appiconset"
    if "ios" in expected or ios.exists():
        check_appiconset(report, ios, no_alpha=True)
    if "macos" in expected or macos.exists():
        check_appiconset(report, macos, no_alpha=True)


def check_android(report: Report, pack: Path, expected: set[str]) -> None:
    android = pack / "android"
    if not android.exists():
        if "android" in expected:
            report.error(f"Missing directory: {android}")
        return
    report.check_png(android / "play_store" / "icon.png", 512, max_bytes=1024 * 1024)
    res = android / "res"
    for density, (layer_size, legacy_size) in ANDROID_DENSITIES.items():
        mipmap = res / f"mipmap-{density}"
        report.check_png(mipmap / "ic_launcher_foreground.png", layer_size)
        report.check_png(mipmap / "ic_launcher_background.png", layer_size)
        report.check_png(mipmap / "ic_launcher_monochrome.png", layer_size)
        report.check_png(mipmap / "ic_launcher.png", legacy_size)
        report.check_png(mipmap / "ic_launcher_round.png", legacy_size)
    report.require_file(res / "mipmap-anydpi-v26" / "ic_launcher.xml")
    report.require_file(res / "mipmap-anydpi-v26" / "ic_launcher_round.xml")


def main() -> None:
    args = parse_args()
    report = Report()
    if not args.pack.exists():
        raise SystemExit(f"Pack directory does not exist: {args.pack}")
    expected = expected_platforms(args.pack)
    if not expected:
        report.warn("No known platform outputs found to validate")
    check_apple(report, args.pack, expected)
    check_android(report, args.pack, expected)
    raise SystemExit(report.emit())


if __name__ == "__main__":
    main()
