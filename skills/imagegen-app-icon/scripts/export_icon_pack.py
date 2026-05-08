#!/usr/bin/env python3
"""Export Apple and Android app icon packs from ImageGen source artwork."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Iterable

try:
    from PIL import Image, ImageColor, ImageOps
except ImportError as exc:  # pragma: no cover - exercised by users without Pillow
    raise SystemExit("Pillow is required. Install it with: python -m pip install pillow") from exc


RESAMPLE = Image.Resampling.LANCZOS

DENSITIES = {
    "mdpi": 1.0,
    "hdpi": 1.5,
    "xhdpi": 2.0,
    "xxhdpi": 3.0,
    "xxxhdpi": 4.0,
}

IOS_IMAGES = [
    ("iphone", "20x20", "2x", 40, "Icon-App-20x20@2x.png"),
    ("iphone", "20x20", "3x", 60, "Icon-App-20x20@3x.png"),
    ("iphone", "29x29", "2x", 58, "Icon-App-29x29@2x.png"),
    ("iphone", "29x29", "3x", 87, "Icon-App-29x29@3x.png"),
    ("iphone", "40x40", "2x", 80, "Icon-App-40x40@2x.png"),
    ("iphone", "40x40", "3x", 120, "Icon-App-40x40@3x.png"),
    ("iphone", "60x60", "2x", 120, "Icon-App-60x60@2x.png"),
    ("iphone", "60x60", "3x", 180, "Icon-App-60x60@3x.png"),
    ("ipad", "20x20", "1x", 20, "Icon-App-20x20@1x.png"),
    ("ipad", "20x20", "2x", 40, "Icon-App-20x20@2x-ipad.png"),
    ("ipad", "29x29", "1x", 29, "Icon-App-29x29@1x.png"),
    ("ipad", "29x29", "2x", 58, "Icon-App-29x29@2x-ipad.png"),
    ("ipad", "40x40", "1x", 40, "Icon-App-40x40@1x.png"),
    ("ipad", "40x40", "2x", 80, "Icon-App-40x40@2x-ipad.png"),
    ("ipad", "76x76", "1x", 76, "Icon-App-76x76@1x.png"),
    ("ipad", "76x76", "2x", 152, "Icon-App-76x76@2x.png"),
    ("ipad", "83.5x83.5", "2x", 167, "Icon-App-83.5x83.5@2x.png"),
    ("ios-marketing", "1024x1024", "1x", 1024, "Icon-App-1024x1024@1x.png"),
]

MAC_IMAGES = [
    ("mac", "16x16", "1x", 16, "icon_16x16.png"),
    ("mac", "16x16", "2x", 32, "icon_16x16@2x.png"),
    ("mac", "32x32", "1x", 32, "icon_32x32.png"),
    ("mac", "32x32", "2x", 64, "icon_32x32@2x.png"),
    ("mac", "128x128", "1x", 128, "icon_128x128.png"),
    ("mac", "128x128", "2x", 256, "icon_128x128@2x.png"),
    ("mac", "256x256", "1x", 256, "icon_256x256.png"),
    ("mac", "256x256", "2x", 512, "icon_256x256@2x.png"),
    ("mac", "512x512", "1x", 512, "icon_512x512.png"),
    ("mac", "512x512", "2x", 1024, "icon_512x512@2x.png"),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--master", required=True, type=Path, help="Square or crop-safe master artwork.")
    parser.add_argument("--out", required=True, type=Path, help="Output icon-pack directory.")
    parser.add_argument("--platforms", default="all", choices=("all", "apple", "ios", "macos", "android"))
    parser.add_argument("--app-name", default="AppIcon")
    parser.add_argument("--clean", action="store_true", help="Remove the output directory before exporting.")
    parser.add_argument("--foreground", type=Path, help="Optional Android adaptive foreground source.")
    parser.add_argument("--background", type=Path, help="Optional Android adaptive background source.")
    parser.add_argument("--monochrome", type=Path, help="Optional Android themed monochrome source.")
    parser.add_argument("--android-background-color", default="#1f2937")
    parser.add_argument("--make-icns", action="store_true", help="Run iconutil on macOS when available.")
    parser.add_argument("--install-xcassets", type=Path, help="Copy the generated AppIcon.appiconset into this Assets.xcassets directory.")
    parser.add_argument("--install-source", default="auto", choices=("auto", "macos", "ios"), help="Which generated Apple AppIcon.appiconset to install.")
    parser.add_argument("--no-backup-existing", action="store_true", help="Replace an existing AppIcon.appiconset without making a timestamped backup.")
    parser.add_argument("--style-preset", help="Style preset used for the generated master; written to manifest.json.")
    parser.add_argument("--prompt", help="Final ImageGen prompt; written to manifest.json.")
    parser.add_argument("--prompt-file", type=Path, help="File containing the final ImageGen prompt; written to manifest.json.")
    return parser.parse_args()


def load_image(path: Path) -> Image.Image:
    if not path.exists():
        raise SystemExit(f"Input file does not exist: {path}")
    return ImageOps.exif_transpose(Image.open(path)).convert("RGBA")


def fit_square(image: Image.Image, size: int) -> Image.Image:
    return ImageOps.fit(image, (size, size), method=RESAMPLE, centering=(0.5, 0.5))


def flatten(image: Image.Image, color: str = "#ffffff") -> Image.Image:
    rgba = image.convert("RGBA")
    background = Image.new("RGBA", rgba.size, ImageColor.getrgb(color) + (255,))
    background.alpha_composite(rgba)
    return background.convert("RGB")


def save_png(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "PNG", optimize=True)


def write_contents_json(path: Path, images: Iterable[dict]) -> None:
    data = {"images": list(images), "info": {"author": "xcode", "version": 1}}
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def export_apple_master(master: Image.Image, out: Path) -> None:
    apple_root = out / "apple"
    master_dir = apple_root / "master"
    save_png(fit_square(flatten(master), 1024), master_dir / "AppIcon-1024.png")


def export_ios(master: Image.Image, out: Path) -> None:
    apple_root = out / "apple"
    ios_dir = apple_root / "ios" / "AppIcon.appiconset"
    ios_contents = []
    for idiom, size_label, scale, px, filename in IOS_IMAGES:
        save_png(fit_square(flatten(master), px), ios_dir / filename)
        ios_contents.append({"size": size_label, "idiom": idiom, "filename": filename, "scale": scale})
    write_contents_json(ios_dir / "Contents.json", ios_contents)


def export_macos(master: Image.Image, out: Path) -> None:
    apple_root = out / "apple"
    mac_dir = apple_root / "macos" / "AppIcon.appiconset"
    mac_iconset = apple_root / "macos" / "AppIcon.iconset"
    mac_contents = []
    for idiom, size_label, scale, px, filename in MAC_IMAGES:
        image = fit_square(flatten(master), px)
        save_png(image, mac_dir / filename)
        save_png(image, mac_iconset / filename)
        mac_contents.append({"size": size_label, "idiom": idiom, "filename": filename, "scale": scale})
    write_contents_json(mac_dir / "Contents.json", mac_contents)


def alpha_bbox(image: Image.Image) -> tuple[int, int, int, int] | None:
    if "A" not in image.getbands():
        return None
    return image.getchannel("A").getbbox()


def foreground_layer(source: Image.Image, size: int) -> Image.Image:
    safe = int(round(size * 66 / 108))
    bbox = alpha_bbox(source)
    cropped = source.crop(bbox) if bbox else ImageOps.fit(source, (safe, safe), method=RESAMPLE)
    cropped.thumbnail((safe, safe), RESAMPLE)
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    x = (size - cropped.width) // 2
    y = (size - cropped.height) // 2
    layer.alpha_composite(cropped, (x, y))
    return layer


def background_layer(source: Image.Image | None, size: int, color: str) -> Image.Image:
    if source is None:
        return Image.new("RGBA", (size, size), ImageColor.getrgb(color) + (255,))
    return fit_square(flatten(source), size).convert("RGBA")


def monochrome_layer(source: Image.Image, size: int) -> Image.Image:
    layer = foreground_layer(source, size)
    alpha = layer.getchannel("A")
    mono = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    mono.putalpha(alpha)
    return mono


def write_adaptive_xml(path: Path, include_monochrome: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    monochrome = '\n    <monochrome android:drawable="@mipmap/ic_launcher_monochrome" />' if include_monochrome else ""
    path.write_text(
        f'''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@mipmap/ic_launcher_background" />
    <foreground android:drawable="@mipmap/ic_launcher_foreground" />{monochrome}
</adaptive-icon>
''',
        encoding="utf-8",
    )


def export_android(
    master: Image.Image,
    foreground: Image.Image | None,
    background: Image.Image | None,
    monochrome: Image.Image | None,
    out: Path,
    bg_color: str,
) -> None:
    android_root = out / "android"
    res_root = android_root / "res"
    fg_source = foreground or master
    mono_source = monochrome or fg_source

    play_store = fit_square(master, 512).convert("RGBA")
    save_png(play_store, android_root / "play_store" / "icon.png")

    for density, scale in DENSITIES.items():
        layer_px = int(round(108 * scale))
        legacy_px = int(round(48 * scale))
        mipmap = res_root / f"mipmap-{density}"
        save_png(foreground_layer(fg_source, layer_px), mipmap / "ic_launcher_foreground.png")
        save_png(background_layer(background, layer_px, bg_color), mipmap / "ic_launcher_background.png")
        save_png(monochrome_layer(mono_source, layer_px), mipmap / "ic_launcher_monochrome.png")
        save_png(fit_square(master, legacy_px).convert("RGBA"), mipmap / "ic_launcher.png")
        save_png(fit_square(master, legacy_px).convert("RGBA"), mipmap / "ic_launcher_round.png")

    anydpi = res_root / "mipmap-anydpi-v26"
    write_adaptive_xml(anydpi / "ic_launcher.xml", include_monochrome=True)
    write_adaptive_xml(anydpi / "ic_launcher_round.xml", include_monochrome=True)


def requested_platforms(platforms: str) -> set[str]:
    if platforms == "all":
        return {"ios", "macos", "android"}
    if platforms == "apple":
        return {"ios", "macos"}
    return {platforms}


def maybe_make_icns(out: Path) -> dict:
    result = {"requested": True, "created": False, "path": str(out / "apple" / "macos" / "AppIcon.icns")}
    iconutil = shutil.which("iconutil")
    iconset = out / "apple" / "macos" / "AppIcon.iconset"
    if not iconutil or not iconset.exists():
        result["warning"] = "iconutil is unavailable or AppIcon.iconset was not generated"
        print(f"WARN: .icns generation skipped: {result['warning']}")
        return result
    completed = subprocess.run(
        [iconutil, "-c", "icns", str(iconset), "-o", str(out / "apple" / "macos" / "AppIcon.icns")],
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        detail = " ".join((completed.stderr or completed.stdout).split())
        result["warning"] = detail or f"iconutil exited with status {completed.returncode}"
        print(f"WARN: .icns generation failed: {result['warning']}")
        print("WARN: AppIcon.appiconset remains the primary Xcode asset.")
        return result
    result["created"] = True
    return result


def resolve_install_source(out: Path, requested: str) -> str:
    if requested != "auto":
        return requested
    macos = out / "apple" / "macos" / "AppIcon.appiconset"
    ios = out / "apple" / "ios" / "AppIcon.appiconset"
    if macos.exists():
        return "macos"
    if ios.exists():
        return "ios"
    raise SystemExit("No generated Apple AppIcon.appiconset is available to install.")


def install_xcassets(out: Path, xcassets: Path, install_source: str, backup_existing: bool) -> dict:
    source_name = resolve_install_source(out, install_source)
    source = out / "apple" / source_name / "AppIcon.appiconset"
    if not source.exists():
        raise SystemExit(f"Generated AppIcon.appiconset does not exist: {source}")
    if not xcassets.exists() or xcassets.suffix != ".xcassets":
        raise SystemExit(f"Install target must be an existing .xcassets directory: {xcassets}")

    destination = xcassets / "AppIcon.appiconset"
    result = {
        "source_platform": source_name,
        "source": str(source),
        "destination": str(destination),
        "backup": None,
    }
    if destination.exists():
        if backup_existing:
            backup = destination.with_name(f"{destination.name}.backup-{datetime.now().strftime('%Y%m%d-%H%M%S')}")
            shutil.copytree(destination, backup)
            result["backup"] = str(backup)
        shutil.rmtree(destination)
    shutil.copytree(source, destination)
    print(f"Installed AppIcon.appiconset: {destination}")
    if result["backup"]:
        print(f"Backed up previous AppIcon.appiconset: {result['backup']}")
    return result


def read_prompt(args: argparse.Namespace) -> str | None:
    if args.prompt and args.prompt_file:
        raise SystemExit("Use either --prompt or --prompt-file, not both.")
    if args.prompt:
        return args.prompt
    if args.prompt_file:
        if not args.prompt_file.exists():
            raise SystemExit(f"Prompt file does not exist: {args.prompt_file}")
        return args.prompt_file.read_text(encoding="utf-8").strip()
    return None


def generated_outputs(out: Path) -> dict:
    paths = {
        "apple_master": out / "apple" / "master" / "AppIcon-1024.png",
        "ios_appiconset": out / "apple" / "ios" / "AppIcon.appiconset",
        "macos_appiconset": out / "apple" / "macos" / "AppIcon.appiconset",
        "macos_iconset": out / "apple" / "macos" / "AppIcon.iconset",
        "macos_icns": out / "apple" / "macos" / "AppIcon.icns",
        "android_play_store": out / "android" / "play_store" / "icon.png",
        "android_res": out / "android" / "res",
    }
    return {name: str(path) for name, path in paths.items() if path.exists()}


def write_manifest(
    args: argparse.Namespace,
    out: Path,
    master: Image.Image,
    platforms: set[str],
    icns_result: dict | None,
    install_result: dict | None,
) -> None:
    manifest = {
        "app_name": args.app_name,
        "master": str(args.master),
        "master_size": {"width": master.width, "height": master.height},
        "platforms": args.platforms,
        "resolved_platforms": sorted(platforms),
        "style_preset": args.style_preset,
        "prompt": read_prompt(args),
        "clean_export": args.clean,
        "foreground": str(args.foreground) if args.foreground else None,
        "background": str(args.background) if args.background else None,
        "monochrome": str(args.monochrome) if args.monochrome else None,
        "outputs": generated_outputs(out),
        "icns": icns_result,
        "install": install_result,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    args = parse_args()
    master = load_image(args.master)
    foreground = load_image(args.foreground) if args.foreground else None
    background = load_image(args.background) if args.background else None
    monochrome = load_image(args.monochrome) if args.monochrome else None
    platforms = requested_platforms(args.platforms)

    if args.clean and args.out.exists():
        shutil.rmtree(args.out)
    args.out.mkdir(parents=True, exist_ok=True)
    if {"ios", "macos"} & platforms:
        export_apple_master(master, args.out)
    if "ios" in platforms:
        export_ios(master, args.out)
    if "macos" in platforms:
        export_macos(master, args.out)
    if "android" in platforms:
        export_android(master, foreground, background, monochrome, args.out, args.android_background_color)
    icns_result = None
    if args.make_icns:
        icns_result = maybe_make_icns(args.out)
    install_result = None
    if args.install_xcassets:
        install_result = install_xcassets(
            args.out,
            args.install_xcassets,
            args.install_source,
            backup_existing=not args.no_backup_existing,
        )
    write_manifest(args, args.out, master, platforms, icns_result, install_result)
    print(f"Exported icon pack: {args.out}")


if __name__ == "__main__":
    main()
