"""Validate theme sources, color contrast, preview and packaged resources."""
import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from preview import render

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src/main/resources"
PREVIEW = ROOT / "docs/preview.html"
VERSION = ET.parse(SRC / "META-INF/plugin.xml").findtext("version")
if not re.fullmatch(r"\d+\.\d+\.\d+", VERSION or ""):
    raise ValueError("Expected a three-part plugin version")
JAR = f"frosted-blue/lib/frosted-blue-{VERSION}.jar"
ARCHIVE = ROOT / f"dist/frosted-blue-webstorm-{VERSION}.zip"
MODES = ("dark", "light")
ICON = "META-INF/pluginIcon.svg"
RESOURCES = {p: SRC / p for p in [
    "META-INF/plugin.xml", ICON,
    *(f"themes/frosted-blue-{m}.{ext}" for m in MODES for ext in ("theme.json", "xml"))
]}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for name, value in pairs:
        require(name and name not in result, f"Missing or duplicate key {name!r}")
        result[name] = value
    return result


def flatten(ui, prefix=""):
    for name, value in ui.items():
        if isinstance(value, dict):
            yield from flatten(value, prefix + name + ".")
        else:
            yield prefix + name, value


def platform_keys(contents):
    keys = set()
    with ZipFile(contents / "lib/intellij.platform.resources.jar") as jar:
        for path in jar.namelist():
            if path.endswith(".theme.json"):
                keys.update(k for k, _ in flatten(json.loads(jar.read(path))["ui"]))
            elif path.endswith(".themeMetadata.json"):
                keys.update(item["key"] for item in json.loads(jar.read(path))["ui"])
    require(keys, "No platform UI keys found")
    return keys


class ListingText(HTMLParser):
    """Count text in the listing, excluding HTML tags, comments and formatting whitespace."""
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def plain_text(self, html):
        self.feed(html)
        self.close()
        return " ".join("".join(self.parts).split())


def check_icon(data):
    icon = ET.fromstring(data)
    require(icon.tag == "{http://www.w3.org/2000/svg}svg", "SVG icon")
    for key, value in (("width", "40"), ("height", "40"), ("viewBox", "0 0 40 40")):
        require(icon.get(key) == value, f"{ICON} must have {key}={value!r}")


def check_plugin():
    plugin = ET.parse(SRC / "META-INF/plugin.xml").getroot()
    require(plugin.tag == "idea-plugin", "Bad plugin root")
    for tag in ("id", "name", "vendor", "version", "description", "change-notes"):
        require(len(plugin.findall(tag)) == 1 and plugin.findtext(tag).strip(), tag)
    vendor = plugin.find("vendor")
    for attr in ("email", "url"):
        require(vendor.get(attr, "").strip(), f"Missing vendor {attr}")
    description = ListingText().plain_text(plugin.findtext("description"))
    require(len(description) >= 40, "Description needs at least 40 characters without HTML")
    require(ListingText().plain_text(plugin.findtext("change-notes")), "Empty change notes")
    license_path = ROOT / "LICENSE"
    require(license_path.is_file() and license_path.read_bytes().strip(), "Missing or empty LICENSE")
    require(plugin.find("idea-version").attrib == {"since-build": "241"}, "Build range")
    require(plugin.findtext("depends") == "com.intellij.modules.platform", "Platform module")
    ext = plugin.find("extensions")
    require(ext.get("defaultExtensionNs") == "com.intellij" and len(ext) == 4, "Extensions")
    providers = unique((x.get("id"), x.get("path")) for x in ext.findall("themeProvider"))
    schemes = unique((x.get("id"), x.get("path")) for x in ext.findall("bundledColorScheme"))
    for mode in MODES:
        base = "/themes/frosted-blue-" + mode
        require(providers[plugin.findtext("id") + "." + mode] == base + ".theme.json", base)
        require(schemes["Frosted Blue " + mode.title()] == base, base)
    check_icon(RESOURCES[ICON].read_bytes())


def xml_colors(element):
    result = {}
    for option in element:
        key, value = option.get("name"), option.get("value", "")
        require(option.tag == "option" and key and key not in result, f"Invalid option {key}")
        if key in ("EFFECT_TYPE", "FONT_TYPE"):
            require(value in {"0", "1", "2", "3"}, f"Invalid style {key}")
        else:
            require(re.fullmatch("[a-fA-F0-9]{6}", value), f"{key} invalid RGB {value}")
        result[key] = value
    return result


def check_scheme(path, title, parent):
    root = ET.parse(path).getroot()
    require(root.tag == "scheme" and root.get("name") == title and
            root.get("parent_scheme") == parent and root.get("version") == "142", title)
    require([x.tag for x in root] == ["colors", "attributes"], f"{title} sections")
    colors = xml_colors(root.find("colors"))
    attrs = unique((x.get("name"), xml_colors(x.find("value"))) for x in root.find("attributes"))
    required = """
    EDITOR_GUTTER_BACKGROUND CARET_COLOR CARET_ROW_COLOR LINE_NUMBERS_COLOR
    SELECTION_BACKGROUND SELECTION_FOREGROUND CONSOLE_BACKGROUND_KEY LOOKUP_COLOR
    ADDED_LINES_COLOR MODIFIED_LINES_COLOR DELETED_LINES_COLOR FILESTATUS_ADDED
    FILESTATUS_MODIFIED FILESTATUS_DELETED FILESTATUS_UNKNOWN FILESTATUS_IDEA_FILESTATUS_IGNORED
    """
    require(set(required.split()) <= colors.keys(), "Missing editor or VCS colors")
    syntax = """
    TEXT DEFAULT_KEYWORD DEFAULT_CLASS_NAME DEFAULT_FUNCTION_CALL DEFAULT_INSTANCE_FIELD
    DEFAULT_STRING DEFAULT_NUMBER DEFAULT_METADATA DEFAULT_LINE_COMMENT DEFAULT_BLOCK_COMMENT
    HTML_CUSTOM_TAG_NAME HTML_ATTRIBUTE_NAME HTML_ATTRIBUTE_VALUE HTML_TAG_NAME
    XML_TAG_NAME XML_ATTRIBUTE_NAME XML_ATTRIBUTE_VALUE VUE.SCRIPT_DELIMITERS
    CSS.CLASS_NAME CSS.PROPERTY_NAME CSS.PROPERTY_VALUE CSS.NUMBER SASS_VARIABLE SASS_MIXIN
    SASS_PROPERTY_NAME LESS_VARIABLE LESS_PROPERTY_NAME JSON.PROPERTY_KEY JSON.STRING
    JSON.NUMBER YAML_SCALAR_KEY YAML_SCALAR_VALUE YAML_COMMENT MARKDOWN_HEADER MARKDOWN_BOLD
    MARKDOWN_CODE_SPAN MARKDOWN_LINK_TEXT BASH.KEYWORD BASH.STRING BASH.VAR_USE
    BASH.EXTERNAL_COMMAND CONSOLE_NORMAL_OUTPUT CONSOLE_ERROR_OUTPUT
    """
    required = set(syntax.split())
    for prefix in ("JS.", "TS."):
        required.update(prefix + key for key in (
            "KEYWORD STRING NUMBER PARAMETER CLASS DECORATOR LOCAL_VARIABLE GLOBAL_FUNCTION "
            "INSTANCE_MEMBER_FUNCTION INSTANCE_MEMBER_VARIABLE LINE_COMMENT BLOCK_COMMENT"
        ).split())
    for key in required:
        require(attrs.get(key, {}).get("FOREGROUND"), f"{title} missing {key}")
    for key in ("DEFAULT_LINE_COMMENT", "JS.LINE_COMMENT", "TS.LINE_COMMENT"):
        require(attrs[key].get("FONT_TYPE") == "2", f"{key} italic")
    for key in ("ERRORS_ATTRIBUTES", "WARNING_ATTRIBUTES"):
        require(attrs[key].get("EFFECT_COLOR") and attrs[key].get("EFFECT_TYPE") == "2", key)
    for key in ("DIFF_INSERTED", "DIFF_DELETED", "DIFF_MODIFIED", "DIFF_CONFLICT",
                "MATCHED_BRACE_ATTRIBUTES", "SEARCH_RESULT_ATTRIBUTES"):
        require(attrs[key].get("BACKGROUND"), key)
    ansi = "BLACK RED GREEN YELLOW BLUE MAGENTA CYAN WHITE".split()
    for i, name in enumerate(ansi * 2):
        block = name + ("_BRIGHT" if i >= 8 else "")
        console = {7: "GRAY", 8: "DARKGRAY", 15: "WHITE"}.get(i, block)
        require(attrs["CONSOLE_" + console + "_OUTPUT"]["FOREGROUND"] ==
                attrs["BLOCK_TERMINAL_" + block]["FOREGROUND"], f"ANSI {i}")
    return colors, attrs


def luminance(rgb):
    channels = [b / 255 for b in bytes.fromhex(rgb.lstrip("#"))]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
    return sum(x * y for x, y in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(fg, bg, key, minimum=4.5):
    require(len(fg.lstrip("#")) == len(bg.lstrip("#")) == 6, f"{key} requires opaque RGB")
    low, high = sorted((luminance(fg), luminance(bg)))
    ratio = (high + 0.05) / (low + 0.05)
    require(ratio >= minimum, f"{key} {ratio:.3f}:1 below {minimum}:1")
    return ratio


def check_contrast(ui, colors, attrs):
    bg = attrs["TEXT"]["BACKGROUND"]
    require(ui["EditorTabs.background"] == "#" + bg, "Tab/editor backgrounds differ")
    require(ui["ToolWindow.background"] == ui["Island.borderColor"], "Island edge")
    ratios = {}
    for name, key in zip(("text", "keyword", "type", "call", "property", "string",
                          "constant", "decorator", "comment"), (
            "TEXT", "DEFAULT_KEYWORD", "DEFAULT_CLASS_NAME", "DEFAULT_FUNCTION_CALL",
            "DEFAULT_INSTANCE_FIELD", "DEFAULT_STRING", "DEFAULT_NUMBER",
            "DEFAULT_METADATA", "DEFAULT_LINE_COMMENT")):
        ratios[name] = contrast(attrs[key]["FOREGROUND"], bg, key)
    for key, style in attrs.items():
        if "FOREGROUND" in style and not key.startswith(("CONSOLE_", "BLOCK_TERMINAL_")):
            contrast(style["FOREGROUND"], style.get("BACKGROUND", bg), key)
    for name, fg, surface in (
        ("button", "Button.default.foreground", "Button.default.startBackground"),
        ("buttonEnd", "Button.default.foreground", "Button.default.endBackground"),
        ("tree", "Tree.foreground", "Tree.background"),
        ("popup", "CompletionPopup.foreground", "Popup.background"),
        ("tabs", "EditorTabs.underlinedTabForeground", "EditorTabs.underlinedTabBackground"),
        ("status", "StatusBar.Widget.foreground", "StatusBar.background"),
        ("list", "List.selectionForeground", "List.selectionBackground"),
    ):
        ratios[name] = contrast(ui[fg], ui[surface], name)
    ratios["selection"] = contrast(colors["SELECTION_FOREGROUND"], colors["SELECTION_BACKGROUND"], "selection")
    ratios["console"] = contrast(attrs["CONSOLE_NORMAL_OUTPUT"]["FOREGROUND"], colors["CONSOLE_BACKGROUND_KEY"], "console")
    print("  " + "  ".join(f"{k} {v:.2f}:1" for k, v in ratios.items() if k != "buttonEnd"))
    contrast(colors["LINE_NUMBERS_COLOR"], bg, "line numbers", 3.5)


def check_original(ui, colors, attrs):
    source = json.loads((ROOT / "docs/vscode-dark.json").read_bytes())
    original = source["colors"]
    for target, key in {
        "MainWindow.background": "titleBar.activeBackground",
        "ToolWindow.background": "sideBar.background",
        "Popup.background": "editorWidget.background",
        "Button.default.startBackground": "button.background",
    }.items():
        require(ui[target] == original[key], f"Dark UI changed at {key}")
    require("#" + colors["CONSOLE_BACKGROUND_KEY"] == original["terminal.background"], "Terminal")
    for field in ("BACKGROUND", "FOREGROUND"):
        require("#" + attrs["TEXT"][field] == original["editor." + field.lower()], field)
    semantic = source["semanticTokenColors"]
    for name, key in {
        "keyword": "DEFAULT_KEYWORD", "type": "DEFAULT_CLASS_NAME",
        "function": "DEFAULT_FUNCTION_CALL", "property": "DEFAULT_INSTANCE_FIELD",
        "string": "DEFAULT_STRING", "number": "DEFAULT_NUMBER", "decorator": "DEFAULT_METADATA",
        "component:vue": "HTML_CUSTOM_TAG_NAME", "comment": "DEFAULT_LINE_COMMENT",
    }.items():
        expected = semantic[name]
        if isinstance(expected, dict):
            expected = expected["foreground"]
        require("#" + attrs[key]["FOREGROUND"] == expected, f"Dark token changed at {name}")
    for name in "Black Red Green Yellow Blue Magenta Cyan White".split():
        for prefix, suffix in (("", ""), ("Bright", "_BRIGHT")):
            key = "BLOCK_TERMINAL_" + name.upper() + suffix
            require("#" + attrs[key]["FOREGROUND"] == original["terminal.ansi" + prefix + name], key)


def check_sources(allowed=None):
    check_plugin()
    themes = []
    for mode in MODES:
        title = "Frosted Blue " + mode.title()
        base = SRC / "themes" / ("frosted-blue-" + mode)
        data = json.loads(base.with_suffix(".theme.json").read_bytes(), object_pairs_hook=unique)
        require(data["name"] == data["editorScheme"] == title and data["dark"] is (mode == "dark")
                and data["parentTheme"] == "Islands " + mode.title(), title)
        palette = data["colors"]
        for k, v in palette.items():
            require(re.fullmatch(r"#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?", v), f"{k} invalid {v}")
        refs = unique(flatten(data["ui"]))
        require(set(refs.values()) == palette.keys(), f"{title} missing or unused color names")
        if allowed is not None:
            require(refs.keys() <= allowed, f"Unknown UI keys {refs.keys() - allowed}")
        ui = {k: palette[v] for k, v in refs.items()}
        colors, attrs = check_scheme(base.with_suffix(".xml"), title,
                                     "Darcula" if mode == "dark" else "Default")
        print(f"{title} | {len(ui)} UI / {len(colors)} editor colors / {len(attrs)} attributes")
        check_contrast(ui, colors, attrs)
        if mode == "dark":
            check_original(ui, colors, attrs)
        themes.append((title, ui, colors, attrs))
    for first, second in zip(themes[0][1:], themes[1][1:]):
        require(first.keys() == second.keys(), "Dark and Light coverage differs")
    return themes


def verify_archive(data):
    with ZipFile(BytesIO(data)) as archive:
        require(archive.namelist() == [JAR] and archive.testzip() is None, "ZIP layout or CRC")
        with ZipFile(BytesIO(archive.read(JAR))) as jar:
            require(sorted(jar.namelist()) == sorted(RESOURCES) and jar.testzip() is None,
                    "JAR layout or CRC")
            check_icon(jar.read(ICON))
            for name, path in RESOURCES.items():
                require(jar.read(name) == path.read_bytes(), f"Stale resource {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--webstorm", type=Path, help="Optional WebStorm Contents directory")
    args = parser.parse_args()
    allowed = platform_keys(args.webstorm) if args.webstorm else None
    themes = check_sources(allowed)
    if allowed:
        print("UI keys matched the installed platform themes and metadata")
    require(PREVIEW.read_bytes() == render(themes), "Stale preview, run build.py")
    bundle = ARCHIVE.read_bytes()
    verify_archive(bundle)
    print(f"PASS | listing metadata, LICENSE, icon, preview, ZIP, JAR, {len(RESOURCES)} exact resources\nSHA-256 {hashlib.sha256(bundle).hexdigest()}")
