# Frosted Blue for WebStorm

[简体中文](README.zh-CN.md) · [GitHub](https://github.com/MiloFeng/FrostedBlue-WebStrom) · [Offline preview](docs/preview.html) · [Palette mapping](docs/palette-mapping.md)

One resource-only plugin supplies **Frosted Blue Dark** and **Frosted Blue Light**. Each theme has a matching editor scheme and a 16-color terminal palette. Dark follows MiloFeng’s VS Code theme v1.0.0. Light uses a new ice-blue paper palette.

## Frosted Blue Dark

![Frosted Blue Dark in WebStorm with a Vue component, project tree and terminal](docs/screenshots/frosted-blue-dark.png)

## Frosted Blue Light

![Frosted Blue Light in WebStorm with the same Vue component, project tree and terminal](docs/screenshots/frosted-blue-light.png)

Both screenshots were captured in WebStorm 2026.3.1 using a sample Vue and TypeScript project.

## Install and follow the system appearance

1. Once published, open **Settings → Plugins → Marketplace**, search for **Frosted Blue** by **MiloFeng** and click **Install**. For a local build, use **Plugins → gear → Install Plugin from Disk…** and select `dist/frosted-blue-webstorm-1.0.0.zip` without extracting it. Restart if prompted. [Plugin installation](https://www.jetbrains.com/help/webstorm/managing-plugins.html)
2. On macOS choose **System Settings → Appearance → Auto**. In WebStorm, open **Settings → Appearance & Behavior → Appearance**, enable **Sync with OS** and open its preferred theme settings. [Appearance settings](https://www.jetbrains.com/help/webstorm/user-interface-themes.html)
3. Choose **Frosted Blue Light** under **For Light OS** and **Frosted Blue Dark** under **For Dark OS**. Where an editor scheme selector is shown, choose the matching name for each mode. Apply the changes.
4. Switch macOS between Light and Dark to check the window, editor and terminal, then restore Auto. Disable sync to keep a fixed theme.

Use New UI with a WebStorm build that includes Islands. Both themes inherit Islands geometry and set New UI colors for tabs, tool windows, search and completion. **Different tool window background** increases panel separation. The plugin declares build 241 as its minimum and has no upper bound. Resource and parser checks used WebStorm 2026.3.1 (263.8311.213). Older builds without the Islands parents still need testing.

## Palette

| Role | Dark | Light |
| --- | --- | --- |
| Window | `#080B13` | `#E6ECF5` |
| Sidebar / terminal | `#151C28` | `#EEF3F9` |
| Editor | `#10161F` | `#F7F9FC` |
| Popup | `#1E2736` | `#FFFFFF` |
| Text | `#DCE5F2` | `#24364E` |
| Primary button | `#2D6BCF` | `#2D6BCF` |
| Keyword / type | `#9A8BF2` / `#5FC3C0` | `#7349AB` / `#086B70` |
| Function / property | `#79B0E8` / `#D3B273` | `#215FA9` / `#865909` |
| String / constant | `#8FC978` / `#E09A64` | `#316E35` / `#9F4B14` |
| Decorator / Vue interpolation | `#DC8ECF` | `#983A82` |
| Italic comment | `#8590AE` | `#60728B` |

Language plugins control token classification. Vue directives may share the HTML attribute style, with embedded expressions using JS/TS. Layered surfaces, subtle edges and native corners approximate the original glass panels without injecting CSS. The offline preview illustrates source colors. Fonts, icons and layout depend on the IDE.

## Build and verify

Run from the repository root with Python 3.9+ and its standard library. Commands below target macOS with zsh.

```sh
python3 scripts/build.py
python3 scripts/verify.py
# Optional check against an installed WebStorm distribution
python3 scripts/verify.py --webstorm "$HOME/Applications/WebStorm.app/Contents"
```

Edit `src/main/resources` and rebuild to refresh both the preview and the distribution. Verification checks Marketplace metadata, the 40×40 SVG icon, license file, registrations, original colors, language attributes, ANSI mappings, WCAG contrast, preview freshness, archive layout, CRCs and resource bytes. The ZIP contains only `frosted-blue/lib/frosted-blue-1.0.0.jar`.

## License

Copyright © 2026 MiloFeng. Licensed under the [MIT License](LICENSE).
