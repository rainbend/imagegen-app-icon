# Prompt Recipes

Replace bracketed text. Keep prompts direct and production-oriented.

## Master App Icon

```text
Use case: logo-brand
Asset type: app icon master artwork
Primary request: Create a [platform targets] app icon for [app name], an app that [purpose].
Icon philosophy: [one-sentence core concept and metaphor].
Style preset: [preset name] - [relevant preset fragment].
Composition: square icon artwork, one centered focal symbol, readable at very small sizes, important details inside a conservative safe zone.
Color palette: [brand colors or palette].
Constraints: no text unless explicitly requested, no watermark, no app screenshot, no badges, no pricing/ranking claims, no baked rounded corners, no outer transparent corners.
Avoid: generic clip-art, thin hairlines, busy background, brand confusion with existing platform icons.
```

## Android Foreground Layer

Use this when an adaptive icon foreground is needed. If the ImageGen path cannot directly create transparency, request a flat chroma-key background and remove it locally.

```text
Use case: logo-brand
Asset type: Android adaptive icon foreground layer
Primary request: Create only the foreground symbol for [app name].
Subject: [single object/mark].
Style preset: [preset].
Composition: centered symbol, clean transparent-ready edges, fits inside the inner safe zone, generous padding, no background design.
Background for removal: perfectly flat solid #00ff00 chroma-key background, no shadows, no gradients, no texture, no reflections.
Constraints: do not use #00ff00 in the symbol, no text, no watermark, no outer mask, no drop shadow around the icon outline.
```

## Android Background Layer

```text
Use case: logo-brand
Asset type: Android adaptive icon background layer
Primary request: Create a simple full-bleed background layer for [app name].
Style preset: [preset].
Composition: abstract color field or simple material surface, no foreground symbol, no text, no watermark.
Color palette: [palette].
Constraints: must work behind the foreground symbol, low detail near center, no important information near edges.
```

## Android Monochrome Layer

```text
Use case: logo-brand
Asset type: Android themed icon monochrome layer
Primary request: Create a single-color silhouette mark for [app name].
Subject: [same metaphor as master].
Composition: centered, solid shape, recognizable at tiny size, no gradients, no color-dependent details.
Constraints: white mark on transparent or removable solid background, no text, no watermark, no background artwork.
```

## Iteration Prompt

```text
Revise only [specific issue].
Keep unchanged: [metaphor], [palette], [composition], [approved elements].
Improve: [readability/silhouette/safe-zone/material/etc].
Avoid: [specific failure from previous output].
```
