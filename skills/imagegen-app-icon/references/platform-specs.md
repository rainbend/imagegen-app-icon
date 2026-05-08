# Platform Specs

Last checked: 2026-05-08.

Use this file for export decisions and acceptance checks. If the user asks for the latest rules or a store submission is blocked, verify the official docs again before finalizing.

## Apple

Official references:
- Apple HIG App Icons: https://developer.apple.com/design/human-interface-guidelines/app-icons
- Xcode app icon asset catalog: https://developer.apple.com/documentation/xcode/configuring-your-app-icon

Practical rules:
- Use a square master image for iOS, iPadOS, and macOS. Apple documents the layout size as `1024x1024 px`.
- Do not bake rounded corners into the source artwork. The system applies platform masks.
- Prefer a simple, recognizable symbol with minimal detail. Avoid photos, app screenshots, nonessential words, and Apple hardware replicas.
- Export Apple App Store / marketing artwork as opaque RGB PNG. If a PNG has an alpha channel, remove it for Apple outputs.
- Xcode can generate many smaller icon appearances from high-resolution imagery, but older projects and explicit asset catalogs still benefit from a complete `AppIcon.appiconset`.
- For macOS, provide the normal icon pyramid: `16`, `32`, `128`, `256`, `512`, and `1024` px through `@1x` and `@2x` entries.

## Android Adaptive Launcher Icons

Official reference:
- Android adaptive icons: https://developer.android.com/develop/ui/views/launch/icon_design_adaptive

Practical rules:
- Adaptive icons use separate foreground and background layers.
- Size all adaptive layers to `108x108 dp`.
- Keep important foreground/logo content between `48x48 dp` and `66x66 dp`.
- Treat the outer `18 dp` on each side as mask/effects reserve.
- Provide a monochrome layer when themed icons matter.
- Use clean edges. Do not bake an outer mask or shadow into the layer outline.

Density mapping used by the export script:

| Density | Scale | Adaptive layer px | Legacy launcher px |
| --- | ---: | ---: | ---: |
| mdpi | 1.0 | 108 | 48 |
| hdpi | 1.5 | 162 | 72 |
| xhdpi | 2.0 | 216 | 96 |
| xxhdpi | 3.0 | 324 | 144 |
| xxxhdpi | 4.0 | 432 | 192 |

## Google Play Store Listing

Official reference:
- Google Play preview assets: https://support.google.com/googleplay/android-developer/answer/9866151

Requirements:
- `512x512 px`
- 32-bit PNG with alpha
- Maximum file size: `1024 KB`
- Do not include badges or text that suggests ranking, price, categories, or misleading claims.

## QA Checklist

- The icon is recognizable at `29x29`, `40x40`, and Android `48dp`.
- No required symbol/detail touches the platform crop region.
- Apple outputs are opaque and do not contain alpha channels.
- Android foreground has transparent padding or a clean object layer.
- Google Play icon is `512x512`, PNG, and below `1024 KB`.
- Preview masks show no awkward edge crops.
