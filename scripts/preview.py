"""Render one Vue sample twice using the actual, resolved UI and editor colors."""

import re
from html import escape

SAMPLE = """<tag:<script> <property:setup> <property:lang>=<string:"ts">>
<comment:// First light over the bay>
<keyword:interface> <type:Forecast> {
  <property:city>: <type:string>
  <property:temp>: <type:number>
}

<keyword:const> <call:format> = (<param:day>: <type:Forecast>) =>
  <string:`><number:${><param:day>.<property:city><number:}> <number:${><param:day>.<property:temp><number:}><string:°C`>
<keyword:const> today = <call:format>({
  <property:city>: <string:'Shanghai'>, <property:temp>: <number:18>
})
<tag:</script>>

<tag:<template>>
  <component:<Weather> <property:v-if>=<string:"today">>
    <accent:{{> today <accent:}}>
  <component:</Weather>>
<tag:</template>>"""


def window(title, ui, colors, attrs):
    tokens = {
        "keyword": "TS.KEYWORD", "type": "TS.INTERFACE", "property": "TS.INSTANCE_MEMBER_VARIABLE",
        "call": "TS.LOCAL_FUNCTION", "string": "TS.STRING", "number": "TS.NUMBER",
        "param": "TS.PARAMETER", "tag": "HTML_TAG_NAME", "component": "HTML_CUSTOM_TAG_NAME",
        "accent": "VUE.SCRIPT_DELIMITERS", "comment": "TS.LINE_COMMENT",
        "green": "BLOCK_TERMINAL_GREEN", "blue": "BLOCK_TERMINAL_BLUE",
    }
    variables = {
        "shell": ui["MainWindow.background"], "panel": ui["ToolWindow.background"],
        "nav": ui["Tree.foreground"], "tab": ui["EditorTabs.underlinedTabBackground"],
        "active": ui["EditorTabs.underlinedTabForeground"], "status": ui["StatusBar.Widget.foreground"],
        "ink": "#" + attrs["TEXT"]["FOREGROUND"], "paper": "#" + attrs["TEXT"]["BACKGROUND"],
        "gutter": "#" + colors["LINE_NUMBERS_COLOR"], "row": "#" + colors["CARET_ROW_COLOR"],
        "term": "#" + colors["CONSOLE_BACKGROUND_KEY"], "focus": ui["EditorTabs.underlinedBorderColor"],
        "console": "#" + attrs["CONSOLE_NORMAL_OUTPUT"]["FOREGROUND"],
    }
    variables.update({tag: "#" + attrs[key]["FOREGROUND"] for tag, key in tokens.items()})
    style = ";".join(f"--{k}:{v}" for k, v in variables.items())

    def highlight(m):
        tag = m[1]
        return f'<span style="color:var(--{tag})">{m[2]}</span>'

    sample = re.sub(r"&lt;([a-z]+):(.*?)&gt;", highlight, escape(SAMPLE, quote=False))
    lines = "".join(f'<span class="line"><i>{n}</i>{line}</span>' for n, line in enumerate(sample.splitlines(), 1))
    swatches = "".join(
        f'<b title="{name}{level} #{rgb}" style="background:#{rgb}"></b>'
        for level in ("", "_BRIGHT") for name in "BLACK RED GREEN YELLOW BLUE MAGENTA CYAN WHITE".split()
        for rgb in [attrs["BLOCK_TERMINAL_" + name + level]["FOREGROUND"]])
    return f"""<section style="{style}">
<header><span class="lights"></span><h2>{escape(title)}</h2><span>⑂ &nbsp;main</span></header>
<div class="work">
<aside><strong>Project</strong><br>⌄ &nbsp; forecast<br>　⌄ &nbsp; src
<div class="file">App.vue</div>　　 main.ts<br>　　 style.css<br>　 package.json</aside>
<article><nav><span>App.vue　×</span>　 main.ts</nav><pre>{lines}</pre></article>
</div>
<div class="terminal"><strong>Terminal</strong><code><span>❯</span> pnpm dev<br><span>✓</span> Ready　 <u>localhost:5173</u></code>
<div class="ansi" aria-label="ANSI 16">{swatches}</div></div>
<footer>src　›　App.vue <span>Vue　 UTF-8　 LF</span></footer>
</section>"""


PAGE = """<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Frosted Blue · 雾蓝配色预览</title>
<style>
*{box-sizing:border-box}
body{margin:0 auto;max-width:1660px;padding:clamp(14px,3vw,48px);background:#d6e0ee;color:#24364e;
font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
h1{font-size:clamp(28px,3vw,42px);letter-spacing:-.045em;line-height:1.1;margin:0}
p{margin:8px 0 24px;color:#405775}
main{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
section{min-width:0;border-radius:17px;background:var(--shell);padding:0 7px;color:var(--ink);
box-shadow:0 12px 36px #172b4d18;font-size:13px}
header,footer,nav,.terminal{display:flex;align-items:center;padding:0 12px}
header,footer{justify-content:space-between;color:var(--status);height:46px}
h2{color:var(--ink);font-size:14px;font-weight:600}
.lights{width:10px;height:10px;border-radius:50%;background:#fa7267;box-shadow:17px 0 #f4bf4f,34px 0 #52c368;margin-right:34px}
.work{display:grid;grid-template-columns:clamp(128px,10vw,166px) minmax(0,1fr);gap:7px}
aside,article,.terminal{border-radius:12px}
aside{background:var(--panel);color:var(--nav);padding:8px;line-height:2.1}
aside strong,.terminal strong{margin:0 6px}
.file{background:var(--tab);color:var(--active);border-radius:6px;padding-left:36px}
article{background:var(--paper);overflow:hidden}
nav{height:42px;color:var(--status)}
nav span{color:var(--active);background:var(--tab);border-radius:7px;padding:4px 10px;border-bottom:2px solid var(--focus)}
pre,code{font:clamp(12px,1vw,15px)/1.58 "JetBrains Mono",Menlo,Consolas,monospace}
pre{margin:0 0 14px;overflow:auto}
pre .line{display:block;min-height:1.58em;padding-right:10px}
pre .line:nth-child(2){font-style:italic}
pre .line:nth-child(10){background:var(--row)}
i{font-style:normal;display:inline-block;width:3.4em;color:var(--gutter);padding-right:1.2em;text-align:right;user-select:none}
.terminal{margin-top:7px;background:var(--term);color:var(--console);padding:14px 8px;gap:14px;flex-wrap:wrap}
code{font-size:12px}
code span{color:var(--green)}u{color:var(--blue)}
.ansi{display:grid;grid-template-columns:repeat(8,1fr);gap:3px;margin-left:auto;padding-right:8px}
b{width:clamp(10px,1.1vw,17px);aspect-ratio:1;border-radius:3px}
footer{height:32px;font-size:12px}
@media(max-width:1120px){main{grid-template-columns:minmax(0,1fr)}body{max-width:820px}pre{font-size:14px}}
@media(max-width:580px){.work{display:block}aside{display:none}pre{font-size:12px}header{font-size:11px}
.ansi{margin:0 auto}.terminal{gap:6px}header,footer{padding:0 6px}}
</style>
<h1>Frosted Blue</h1>
<p>雾蓝 · WebStorm 双色预览　同一份 Vue 文件，使用插件实际色值模拟显示。</p>
<main>WINDOWS</main></html>
"""


def render(themes):
    return PAGE.replace("WINDOWS", "\n".join(window(*theme) for theme in themes)).encode()
