---
name: imagegen-app-icon
description: Generate polished app icon concepts and platform-ready icon packs with ImageGen for iOS, iPadOS, macOS, Android adaptive launcher icons, and Google Play store listing icons. Use when asked to create an app icon, design icon style variants, produce foreground/background adaptive icon layers, export AppIcon.appiconset or .icns assets, or validate icon sizes and safe zones for Apple or Android apps.
---

# ImageGen App Icon

## Overview

Create app icons in two stages: use ImageGen for the high-quality visual master and optional Android layers, then use local scripts for deterministic export, preview, and validation. Keep creative decisions explicit so the user can iterate on style without re-solving platform packaging.

## Workflow

1. Collect only the missing essentials:
   - app name and purpose
   - target platforms: `macos`, `ios`, `apple`, `android`, or `all`
   - visual style preset, brand colors, and forbidden imagery
   - whether Android needs adaptive foreground/background/monochrome layers
2. Write a short icon philosophy before generating:
   - core idea
   - visual metaphor
   - color and material direction
   - silhouette/readability check
3. Offer 2-3 concept directions unless the user already chose one. Keep each direction as a concrete visual proposal, not a vague mood.
4. Use ImageGen to create the source artwork:
   - Apple/master: square `1024x1024` or larger, no baked rounded corners, no text unless brand-critical, no watermark.
   - Android foreground: isolated mark/object on transparency or a flat chroma-key background suitable for removal.
   - Android background: simple full-bleed color, gradient, or restrained texture.
   - Android monochrome: single clear mark, no gradients, no internal color dependency.
5. Save selected ImageGen outputs into the current project or requested output folder. Do not leave project-bound assets only in the default generated-image location.
6. Export the icon pack with `scripts/export_icon_pack.py`. For a macOS-only app, use `--platforms macos` so the output is not cluttered with iOS assets.
7. Validate the pack with `scripts/validate_icon_pack.py`.
8. Generate a preview sheet with `scripts/preview_icon_pack.py` and inspect small-size readability and common masks. Match `--platform` to the target when possible, such as `--platform macos`.
9. If the target Xcode project is known and the user wants direct installation, copy the generated `AppIcon.appiconset` into the project's `Assets.xcassets` using `--install-xcassets`; keep the timestamped backup unless the user explicitly wants replacement without backup.
10. Final response must include saved paths, selected style preset, final prompt(s), validation result, and any Xcode import/install path.

## ImageGen Rules

- Prefer the built-in ImageGen path for visual generation and edits.
- Generate a master image first; do not ask ImageGen to emit every platform size.
- Avoid text, badges, price/ranking claims, screenshots, UI chrome, real Apple hardware replicas, and tiny line details.
- Keep the main symbol inside a conservative safe zone. For Android adaptive icons, keep important foreground content within about 61% of the layer width.
- If transparency is needed and only the built-in ImageGen tool is available, create the foreground on a flat chroma-key background and remove it locally with the installed imagegen chroma-key helper before exporting.
- If the user has existing brand art, use it as an edit/reference input and preserve brand constraints aggressively.

## References

Load these only when needed:

- `references/style-presets.md`: preset visual styles and prompt fragments.
- `references/prompt-recipes.md`: copy-ready ImageGen prompt recipes for master, Android layers, and iteration.
- `references/platform-specs.md`: Apple, Android adaptive, and Google Play export rules with official source links.

If the user asks for the latest store requirements, verify official Apple/Android/Google Play documentation before finalizing because platform rules can change.

## Scripts

Run scripts from the skill directory or pass absolute paths.

Export:

```bash
python scripts/export_icon_pack.py \
  --master /path/to/master.png \
  --out /path/to/icon-pack \
  --platforms all \
  --app-name "My App"
```

macOS-only export:

```bash
python scripts/export_icon_pack.py \
  --master /path/to/master.png \
  --out /path/to/icon-pack \
  --platforms macos \
  --app-name "My Mac App" \
  --clean \
  --style-preset "mac-polished + glass-depth" \
  --prompt-file /path/to/final-prompt.txt
```

Install into an existing Xcode asset catalog:

```bash
python scripts/export_icon_pack.py \
  --master /path/to/master.png \
  --out /path/to/icon-pack \
  --platforms macos \
  --app-name "My Mac App" \
  --clean \
  --install-xcassets /path/to/MyApp/Assets.xcassets
```

Android adaptive layers:

```bash
python scripts/export_icon_pack.py \
  --master /path/to/master.png \
  --foreground /path/to/android-foreground.png \
  --background /path/to/android-background.png \
  --monochrome /path/to/android-monochrome.png \
  --out /path/to/icon-pack \
  --platforms android
```

Validate:

```bash
python scripts/validate_icon_pack.py --pack /path/to/icon-pack
```

Preview:

```bash
python scripts/preview_icon_pack.py \
  --master /path/to/master.png \
  --out /path/to/icon-preview.png \
  --platform macos
```

The scripts require Pillow. In Codex Desktop, prefer `load_workspace_dependencies` and run the bundled Python before installing anything into the project environment. If no bundled Python is available, install Pillow in the active Python environment before running exports.

`.icns` output is optional. Xcode app projects normally consume `AppIcon.appiconset`; if `--make-icns` fails but validation passes for `AppIcon.appiconset`, treat the `.icns` failure as a warning rather than a failed icon-pack export.

## Output Contract

Produce a folder like:

```text
icon-pack/
├── apple/
│   ├── master/AppIcon-1024.png
│   ├── ios/AppIcon.appiconset/
│   └── macos/AppIcon.appiconset/
├── android/
│   ├── play_store/icon.png
│   └── res/
└── preview/icon-preview.png
```

For each completed run, report which files are ready to drop into Xcode or Android Studio and any validation warnings that remain.
