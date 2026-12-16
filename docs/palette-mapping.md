# 雾蓝色板映射

[原始 Dark JSON](vscode-dark.json) 从 MiloFeng 的 `milofeng.frosted-blue-1.0.0.vsix` 原样提取，包含 333 项 UI 颜色、31 条 TextMate 规则和 25 条语义规则。VSIX 的 SHA-256 为 `bf15b1fcaba7d5b6dc07b57a23e4805b797d428e98ece651145b122c50915297`。原包只提供深色版。浅色版从冰蓝纸面背景出发，按相同的语义分组重选前景色。

## 界面与注册

核对基准为 WebStorm 2026.3.1，构建号 WS-263.8311.213。UI 的依据是 `lib/intellij.platform.resources.jar` 中的 `themes/islands/ManyIslands{Dark,Light}.theme.json`、`themes/expUI/` 和 `themes/metadata/`。注册依据是 `intellij.webstorm.jar` 内的 `META-INF/plugin.xml` 和平台主题注册项。

- 继承 `Islands Dark` 或 `Islands Light`，使用内置的圆角、边距与控件尺寸。另行设置 `Island.borderColor` 与工具窗口同色，主工具栏、侧边工具条和状态栏边缘透明。侧边栏用 `ToolWindow.Stripe.*`。保留原版深色外壳及指定的浅色分层，两者的面板分隔比 JetBrains 建议的 1.20∶1 更轻。[Islands 设计指南](https://plugins.jetbrains.com/docs/intellij/supporting-islands-theme.html)
- `themeProvider.path` 指向带后缀的 JSON。`bundledColorScheme.path` 省略 XML 后缀，注册 ID、XML 的 `name` 和主题的 `editorScheme` 三者按名称一致。[配色注册说明](https://plugins.jetbrains.com/docs/intellij/creating-theme-project.html)
- VS Code 的两个 appearance 配置仅作视觉参考。WebStorm 使用不透明弹层、低对比边框和原生 Islands 分区，无窗口模糊、额外 CSS、脚本或外观定时器。

| VS Code | WebStorm | Dark | Light |
| --- | --- | --- | --- |
| titleBar.activeBackground | MainWindow.background、MainToolbar.background | #080B13 | #E6ECF5 |
| sideBar.background | ToolWindow.background、Tree.background | #151C28 | #EEF3F9 |
| editor.background | TEXT / BACKGROUND、EditorTabs.background | #10161F | #F7F9FC |
| editorWidget.background | Popup.background、LOOKUP_COLOR | #1E2736 | #FFFFFF |
| editor.selectionBackground | SELECTION_BACKGROUND | #27405F | #C8DDF9 |
| editor.lineHighlightBackground | CARET_ROW_COLOR | #1A2230 | #EAF1FA |
| button.background | Button.default.startBackground / endBackground | #2D6BCF | #2D6BCF |
| focusBorder | *.focusColor、EditorTabs.underlinedBorderColor | #79B0E8 | #2D6BCF |
| gitDecoration / editorGutter | FILESTATUS_*、*_LINES_COLOR、DIFF_* | 原色及混合色 | 深色文字、浅色差异块 |

原版八位颜色在编辑器底色上按通道合成，取最接近的整数。比如 `#3D6A9E80` 叠加在 `#10161F` 上得到 `#27405F`。XML 中的 RGB 始终保留六位，省略井号。Dark 的标签栏与编辑器同底色，选中标签沿用原版的 `#2A3648`。

## 语法与终端

| 原版语义 | 编辑器属性示例 | Dark | Light |
| --- | --- | --- | --- |
| keyword | DEFAULT_KEYWORD、JS.KEYWORD、TS.KEYWORD | #9A8BF2 | #7349AB |
| type | TS.INTERFACE、TS.TYPE.ALIAS、CSS.CLASS_NAME | #5FC3C0 | #086B70 |
| function | TS.LOCAL_FUNCTION、BASH.FUNCTION_CALL | #79B0E8 | #215FA9 |
| property | HTML_ATTRIBUTE_NAME、JSON.PROPERTY_KEY、YAML_SCALAR_KEY | #D3B273 | #865909 |
| string | JS.STRING、SASS_STRING、LESS_STRING | #8FC978 | #316E35 |
| number | TS.NUMBER、TS.ENUM_MEMBER、CSS.NUMBER | #E09A64 | #9F4B14 |
| decorator | TS.DECORATOR、VUE.SCRIPT_DELIMITERS | #DC8ECF | #983A82 |
| component:vue | HTML_CUSTOM_TAG_NAME、XML_CUSTOM_TAG_NAME | #6FC9E0 | #14657E |
| comment | DEFAULT_LINE_COMMENT、TS.BLOCK_COMMENT，斜体 | #8590AE | #60728B |

WebStorm 的 VueFileHighlighter 将插值分隔符映射到 `VUE.SCRIPT_DELIMITERS`。当前插件未发现独立的指令名或事件简写配色键，指令名由模板插件分类，内嵌语句沿用 JS/TS。深色标点原值 `#6B7D94` 在编辑器底色上为 4.31∶1，改用同色板的 `#7C8FA6` 提高可读性。

`terminal.ansi*` 同时映射到 `CONSOLE_*_OUTPUT` 和 `BLOCK_TERMINAL_*`，共 16 对。标准白、亮黑和亮白在 Console 中分别为 GRAY、DARKGRAY、WHITE。Dark 的 16 项逐一与原始 JSON 比较。Light 为浅色背景重新配色。

## 对比度与验收边界

按 [WCAG 相对亮度与对比度公式](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) 计算，以未舍入值判定。编辑器正文、语法前景、注释、主要 UI 文本和按钮白字阈值为 4.5∶1，行号为 3.5∶1。强制 ANSI、图标、非文本分隔线、用户自定义样式和所有临时叠加状态不在这项文本保证内。

| 测量项 | Dark | Light |
| --- | ---: | ---: |
| 正文 | 14.29∶1 | 11.63∶1 |
| 七组核心语法最低值 | 6.35∶1 | 5.70∶1 |
| 斜体注释 | 5.70∶1 | 4.66∶1 |
| 主按钮白字 | 5.10∶1 | 5.10∶1 |

已通过 JBR 在无界面环境解析 JAR 中的主题、父主题资源与 XML 的颜色和属性节点。另在 WebStorm 2026.3.1 中分别启用深浅主题和同名编辑器配色，使用演示项目核对项目树、Vue 代码与终端，见[深色截图](screenshots/frosted-blue-dark.png)和[浅色截图](screenshots/frosted-blue-light.png)。系统外观自动切换、Vue 补全、Git 差异和旧版 IDE 的主题继承效果仍需单独验证。
