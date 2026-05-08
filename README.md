# ImageGen App Icon

English | [简体中文](README.zh-CN.md)

Design polished app icons with ImageGen and export platform-ready icon packs for Apple, macOS, Android, and Google Play.

This skill helps move an app icon request from concept to delivery. It clarifies the icon concept, visual metaphor, style direction, and platform constraints, generates the master artwork with ImageGen, then uses local scripts to produce reliable platform sizes, directory structures, preview sheets, and validation reports.

## Example: macOS Preview

<p align="center">
  <img src="docs/assets/example-macos-icon-preview.png" alt="macOS app icon preview sheet generated with imagegen-app-icon" width="760">
</p>

Give the skill a simple request:

```text
Create a soft 3D macOS app icon for a layout utility. Use a mint-green grid panel, a frosted white top rail, no text, and export a macOS preview sheet.
```

The skill handles the rest: it turns that request into the right ImageGen instructions, exports the icon assets, and creates a preview for macOS masks plus small sizes. See the [master artwork](docs/assets/example-macos-icon-master.png).

## Why This Skill Exists

Generating a beautiful icon is only half the job. The real friction starts when that image needs to become a shippable asset.

`imagegen-app-icon` separates creative generation from engineering delivery. ImageGen handles the high-quality master artwork and visual iteration; local scripts handle deterministic cropping, resizing, alpha handling, platform folder generation, and size validation. You can focus on whether the icon looks right and fits the brand instead of repeatedly hand-building `AppIcon.appiconset`, Android adaptive icons, Google Play 512px artwork, and small-size previews.

## What It Can Do

- Design app icon concepts for iOS, iPadOS, macOS, Android, and Google Play.
- Generate 2-3 concrete visual directions based on the app's purpose, not vague style words.
- Use built-in style presets such as `soft-3d`, `flat-symbol`, `mac-polished`, `glass-depth`, and `material-layered`.
- Generate Apple/master artwork and Android adaptive foreground/background/monochrome layers.
- Export Apple `AppIcon.appiconset`, macOS iconset, Android `res/mipmap-*`, and Google Play listing icons.
- Generate preview sheets for macOS, Apple squircle, Android circle/rounded masks, and small-size readability.
- Validate icon dimensions, Apple alpha channels, Google Play file size, and other common submission risks.
- Optionally install the generated `AppIcon.appiconset` into an existing Xcode `Assets.xcassets` directory with an automatic backup.

## Typical Use Cases

- A new project needs a production-ready app icon.
- An existing icon needs to be redesigned into something more polished.
- A macOS utility, iOS app, and Android app need one visual system with different platform outputs.
- You already have ImageGen artwork and need to turn it into a complete engineering-ready icon pack.
- An Android app needs adaptive icon foreground, background, and monochrome layers.
- You want to check whether the icon still works under small sizes, platform masks, and store constraints before release.

## Installation

Install the skill into Codex's skills directory:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R skills/imagegen-app-icon "${CODEX_HOME:-$HOME/.codex}/skills/"
```

After installation, describe your icon request in Codex to trigger `imagegen-app-icon`:

```text
Create a macOS app icon for Luma, a display clarity tool. Use a polished desktop style and export an Xcode-ready AppIcon.appiconset.
```

You can also ask in Chinese:

```text
帮我的 iOS + Android 应用生成一套 App 图标，风格要简洁、有高级感，并导出能放进 Xcode 和 Android Studio 的资源包。
```

## Workflow

1. Confirm the app name, purpose, target platforms, brand colors, forbidden imagery, and style preferences.
2. Write a short icon philosophy covering the core concept, visual metaphor, material direction, and small-size recognition point.
3. Offer 2-3 concrete design directions, then generate only after a direction is selected.
4. Use ImageGen to create a 1024px or larger master artwork.
5. If Android is included, generate foreground, background, and monochrome layers as needed.
6. Export the platform icon pack with local scripts.
7. Generate a preview sheet and validate dimensions, alpha handling, and platform constraints.
8. Return the ready paths, selected style preset, validation result, and import guidance.

## Output

A complete export creates a directory like this:

```text
icon-pack/
├── apple/
│   ├── master/AppIcon-1024.png
│   ├── ios/AppIcon.appiconset/
│   └── macos/AppIcon.appiconset/
├── android/
│   ├── play_store/icon.png
│   └── res/
├── preview/
│   └── icon-preview.png
└── manifest.json
```

The important outputs are:

- `apple/ios/AppIcon.appiconset/` for iOS and iPadOS Xcode projects.
- `apple/macos/AppIcon.appiconset/` for macOS Xcode projects.
- `android/res/` for Android Studio projects.
- `android/play_store/icon.png` for the Google Play listing icon.
- `preview/icon-preview.png` for checking masks and small-size readability.
- `manifest.json` for the app name, target platforms, style preset, and generated paths.

## Scripts

Scripts live in `skills/imagegen-app-icon/scripts/` and require Python plus Pillow.

Export all platforms:

```bash
python skills/imagegen-app-icon/scripts/export_icon_pack.py \
  --master /path/to/master.png \
  --out /path/to/icon-pack \
  --platforms all \
  --app-name "My App" \
  --clean
```

Export macOS only:

```bash
python skills/imagegen-app-icon/scripts/export_icon_pack.py \
  --master /path/to/master.png \
  --out /path/to/icon-pack \
  --platforms macos \
  --app-name "My Mac App" \
  --style-preset "mac-polished + glass-depth" \
  --clean
```

Export and install into an Xcode asset catalog:

```bash
python skills/imagegen-app-icon/scripts/export_icon_pack.py \
  --master /path/to/master.png \
  --out /path/to/icon-pack \
  --platforms macos \
  --app-name "My Mac App" \
  --install-xcassets /path/to/MyApp/Assets.xcassets \
  --clean
```

Validate an icon pack:

```bash
python skills/imagegen-app-icon/scripts/validate_icon_pack.py \
  --pack /path/to/icon-pack
```

Generate a preview sheet:

```bash
python skills/imagegen-app-icon/scripts/preview_icon_pack.py \
  --master /path/to/master.png \
  --out /path/to/icon-preview.png \
  --platform macos
```

## Repository Structure

```text
skills/imagegen-app-icon/
├── SKILL.md
├── agents/openai.yaml
├── references/
│   ├── platform-specs.md
│   ├── prompt-recipes.md
│   └── style-presets.md
└── scripts/
    ├── export_icon_pack.py
    ├── preview_icon_pack.py
    └── validate_icon_pack.py
```

`SKILL.md` defines when Codex should use this skill and how the workflow runs. `references/` contains platform specs, prompt recipes, and style presets. `scripts/` handles deterministic export, preview, and validation.

## In One Sentence

`imagegen-app-icon` is a Codex skill for turning app icon ideas into engineering-ready assets: ImageGen handles the visual quality, scripts handle the delivery, and you get icon files ready for Xcode, Android Studio, and store consoles.
