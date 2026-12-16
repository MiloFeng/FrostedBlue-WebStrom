# Frosted Blue 雾蓝 · WebStorm

[English](README.md) · [GitHub 仓库](https://github.com/MiloFeng/FrostedBlue-WebStrom) · [双色离线预览](docs/preview.html) · [色板映射](docs/palette-mapping.md)

一个 ZIP 包含 **Frosted Blue Dark** 和 **Frosted Blue Light**，各自配有同名编辑器方案和 16 色终端色板。Dark 源自 MiloFeng 的 VS Code 主题 v1.0.0，Light 是为浅色环境设计的冰蓝纸面版。插件仅包含声明式资源，日夜切换由 WebStorm 和操作系统负责。

## Frosted Blue Dark

![WebStorm 深色主题下的 Vue 组件、项目树和终端](docs/screenshots/frosted-blue-dark.png)

## Frosted Blue Light

![WebStorm 浅色主题下的同一份 Vue 组件、项目树和终端](docs/screenshots/frosted-blue-light.png)

两张截图均来自 WebStorm 2026.3.1，使用同一个 Vue 和 TypeScript 演示项目。

## 安装与日夜切换

1. 上架后，在 WebStorm 打开 **Settings → Plugins → Marketplace**，搜索 **Frosted Blue**，确认发布者为 **MiloFeng**，点击 **Install**。本地构建可通过 **Plugins → 齿轮 → Install Plugin from Disk…** 选择 `dist/frosted-blue-webstorm-1.0.0.zip`，无需解压。按 IDE 提示重启。[安装说明](https://www.jetbrains.com/help/webstorm/managing-plugins.html)
2. 在 macOS **系统设置 → 外观** 选「自动」。在 WebStorm 打开 **Settings → Appearance & Behavior → Appearance**，启用 **Sync with OS**，打开旁边的首选主题设置。[WebStorm 外观设置](https://www.jetbrains.com/help/webstorm/user-interface-themes.html)
3. 在 **For Light OS** 选择 **Frosted Blue Light**，在 **For Dark OS** 选择 **Frosted Blue Dark**。如果出现 **Editor color scheme**，分别选同名配色，点击 Apply。
4. 手动切换一次 macOS 浅色和深色，确认窗口、编辑器、终端同步变化，再恢复「自动」。只想固定一种主题时可关闭同步，直接选择主题。

推荐使用支持 Islands 的 WebStorm 并保持 New UI 开启。两套主题继承内置 Islands 的圆角和间距，也显式配置 New UI 的标签页、工具窗口、搜索及补全弹层。**Different tool window background** 可加深浅色面板或提亮深色面板。声明兼容起点为 241，未设版本上限。已核对 WebStorm 2026.3.1（263.8311.213）的资源和配色解析，缺少 Islands 父主题的旧版本仍需实机验证。

## 配色

| 用途 | Dark | Light |
| --- | --- | --- |
| 外壳 | `#080B13` | `#E6ECF5` |
| 侧栏 / 终端 | `#151C28` | `#EEF3F9` |
| 编辑器 | `#10161F` | `#F7F9FC` |
| 弹层 | `#1E2736` | `#FFFFFF` |
| 正文 | `#DCE5F2` | `#24364E` |
| 主按钮 | `#2D6BCF` | `#2D6BCF` |
| 关键字 / 类型 | `#9A8BF2` / `#5FC3C0` | `#7349AB` / `#086B70` |
| 函数 / 属性 | `#79B0E8` / `#D3B273` | `#215FA9` / `#865909` |
| 字符串 / 常量 | `#8FC978` / `#E09A64` | `#316E35` / `#9F4B14` |
| 装饰器 / Vue 插值 | `#DC8ECF` | `#983A82` |
| 斜体注释 | `#8590AE` | `#60728B` |

WebStorm 的语言插件决定语法分类。Vue 指令名可能沿用 HTML 属性色，内嵌表达式由 JS/TS 高亮。雾面效果采用分层底色、细边框和原生圆角，未注入 VS Code 的毛玻璃样式。离线预览按资源文件渲染，实际字体、图标和布局以 IDE 为准。

## 构建与校验

在仓库根目录使用 Python 3.9+ 标准库。以下命令适用于 macOS / zsh。

```sh
python3 scripts/build.py
python3 scripts/verify.py
# 可选，读取本机安装包核对 UI 键
python3 scripts/verify.py --webstorm "$HOME/Applications/WebStorm.app/Contents"
```

构建会同步生成预览页。校验会核对 Marketplace 上架信息、40×40 SVG 图标、许可证文件、插件注册、原版关键色、语言属性、ANSI 对应关系、WCAG 对比度、预览同步和两层归档的路径、CRC 与文件内容。ZIP 内只有 `frosted-blue/lib/frosted-blue-1.0.0.jar`，开发文件不会打包。修改 `src/main/resources` 后重新构建即可。

## 许可证

版权所有 © 2026 MiloFeng。本项目采用 [MIT 许可证](LICENSE)。
