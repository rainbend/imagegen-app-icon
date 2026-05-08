# ImageGen App Icon

[English](README.md) | 简体中文

用 ImageGen 设计高质量 App 图标，并一键导出可直接交付给 Apple、macOS、Android 和 Google Play 的图标资源包。

这个 skill 适合把“我需要一个应用图标”从灵感阶段推进到交付阶段：它会先帮助你明确图标概念、视觉隐喻、风格方向和平台约束，再用 ImageGen 生成主视觉，最后通过本地脚本稳定产出不同平台需要的尺寸、目录结构、预览图和校验结果。

## 示例：macOS Preview

<p align="center">
  <img src="docs/assets/example-macos-icon-preview.png" alt="使用 imagegen-app-icon 生成的 macOS 图标预览图" width="760">
</p>

给 skill 一句简单请求：

```text
Create a soft 3D macOS app icon for a layout utility. Use a mint-green grid panel, a frosted white top rail, no text, and export a macOS preview sheet.
```

剩下的交给 skill：它会把这句请求转换成合适的 ImageGen 指令，导出 icon assets，并生成用于检查 macOS mask 和小尺寸表现的 preview。查看 [master artwork](docs/assets/example-macos-icon-master.png)。

## 为什么需要这个 skill

生成一张漂亮图标并不难，难的是让它真的能上线。

`imagegen-app-icon` 把创意生成和工程交付拆成两段：ImageGen 负责高质量主图和风格迭代，本地脚本负责确定性的裁切、缩放、透明度处理、平台目录生成和尺寸校验。这样你可以专注于图标是否好看、是否符合品牌，而不用反复手工处理 `AppIcon.appiconset`、Android adaptive icon、Google Play 512px 图标和各种小尺寸预览。

## 它能做什么

- 为 iOS、iPadOS、macOS、Android 和 Google Play 设计 app icon 概念。
- 根据应用定位生成 2-3 个清晰的视觉方向，避免只有泛泛的“高级、简洁、现代”。
- 使用内置风格预设，例如 `soft-3d`、`flat-symbol`、`mac-polished`、`glass-depth`、`material-layered`。
- 生成 Apple/master 图标、Android adaptive foreground/background/monochrome 图层。
- 导出 Apple `AppIcon.appiconset`、macOS iconset、Android `res/mipmap-*`、Google Play listing icon。
- 生成预览图，检查 macOS、Apple squircle、Android circle/rounded mask 和小尺寸可读性。
- 校验图标包尺寸、Apple alpha 通道、Google Play 文件大小等常见上线风险。
- 可选地把生成的 `AppIcon.appiconset` 安装进已有 Xcode `Assets.xcassets`，并自动备份旧图标。

## 典型使用场景

- 新项目还没有图标，需要快速探索几个可用方向。
- 现有图标不够专业，希望重做一版更像正式产品的图标。
- macOS 工具、iOS app、Android app 需要同一套视觉体系但不同平台交付格式。
- 已经有 ImageGen 产出的主图，需要整理成工程可用的完整 icon pack。
- Android 需要 adaptive icon，不想手工处理 foreground、background 和 monochrome 图层。
- 上架前想检查图标是否在小尺寸、系统 mask 和平台规范下仍然可靠。

## 安装

将 skill 安装到 Codex 的 skills 目录：

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R skills/imagegen-app-icon "${CODEX_HOME:-$HOME/.codex}/skills/"
```

安装后，在 Codex 中描述你的图标需求即可触发 `imagegen-app-icon`：

```text
Create a macOS app icon for Luma, a display clarity tool. Use a polished desktop style and export an Xcode-ready AppIcon.appiconset.
```

也可以用中文直接说：

```text
帮我的 iOS + Android 应用生成一套 App 图标，风格要简洁、有高级感，并导出能放进 Xcode 和 Android Studio 的资源包。
```

## 工作流

1. 明确应用名称、用途、目标平台、品牌色、禁用元素和风格偏好。
2. 写出简短的 icon philosophy，包括核心概念、视觉隐喻、材质和小尺寸识别点。
3. 提供 2-3 个具体设计方向，选定后再生成图像。
4. 用 ImageGen 生成 1024px 或更高分辨率的 master artwork。
5. 如果目标包含 Android，按需生成 foreground、background、monochrome 图层。
6. 用脚本导出平台图标包。
7. 生成预览图并校验图标尺寸、透明度和平台约束。
8. 最终返回可用路径、使用的风格预设、校验结果和导入说明。

## 输出内容

一次完整导出会生成类似下面的目录：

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

其中：

- `apple/ios/AppIcon.appiconset/` 可用于 iOS / iPadOS Xcode 项目。
- `apple/macos/AppIcon.appiconset/` 可用于 macOS Xcode 项目。
- `android/res/` 可复制到 Android Studio 项目的资源目录。
- `android/play_store/icon.png` 是 Google Play listing icon。
- `preview/icon-preview.png` 用于快速检查不同 mask 和小尺寸下的视觉表现。
- `manifest.json` 记录 app name、目标平台、style preset 和输出路径。

## 脚本工具

脚本位于 `skills/imagegen-app-icon/scripts/`，需要 Python 和 Pillow。

导出全部平台：

```bash
python skills/imagegen-app-icon/scripts/export_icon_pack.py \
  --master /path/to/master.png \
  --out /path/to/icon-pack \
  --platforms all \
  --app-name "My App" \
  --clean
```

只导出 macOS 图标：

```bash
python skills/imagegen-app-icon/scripts/export_icon_pack.py \
  --master /path/to/master.png \
  --out /path/to/icon-pack \
  --platforms macos \
  --app-name "My Mac App" \
  --style-preset "mac-polished + glass-depth" \
  --clean
```

导出并安装到 Xcode asset catalog：

```bash
python skills/imagegen-app-icon/scripts/export_icon_pack.py \
  --master /path/to/master.png \
  --out /path/to/icon-pack \
  --platforms macos \
  --app-name "My Mac App" \
  --install-xcassets /path/to/MyApp/Assets.xcassets \
  --clean
```

校验图标包：

```bash
python skills/imagegen-app-icon/scripts/validate_icon_pack.py \
  --pack /path/to/icon-pack
```

生成预览图：

```bash
python skills/imagegen-app-icon/scripts/preview_icon_pack.py \
  --master /path/to/master.png \
  --out /path/to/icon-preview.png \
  --platform macos
```

## 仓库结构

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

`SKILL.md` 定义 Codex 何时使用这个 skill 以及完整执行流程；`references/` 存放平台规范、prompt 模板和风格预设；`scripts/` 负责确定性的导出、预览和校验。

## 一句话总结

`imagegen-app-icon` 是一个从“图标创意”走到“工程可用资源包”的 Codex skill：它让 ImageGen 负责美感，让脚本负责交付，让你更快拿到可以放进 Xcode、Android Studio 和商店后台的 App 图标。
