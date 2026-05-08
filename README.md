# ImageGen App Icon Skills

Custom skill marketplace for generating app icons with ImageGen and exporting platform-ready icon packs.

## Installation

Add this repository as a marketplace:

```text
/plugin marketplace add /Users/zhangwei/Documents/code/my/imagegen-app-icon
```

Then install the design skill:

```text
/plugin install design-skills
```

## Available Skills

### design-skills

| Skill | Description |
| --- | --- |
| `imagegen-app-icon` | Generates ImageGen app icon concepts and exports Apple, macOS, Android adaptive, and Google Play icon packs with validation and preview scripts. |

## Creating Your Own Skills

Each skill should follow this layout:

1. A folder in `skills/` with the skill name.
2. A `SKILL.md` file with YAML frontmatter containing `name` and `description`.
3. An entry in `.claude-plugin/marketplace.json`.
