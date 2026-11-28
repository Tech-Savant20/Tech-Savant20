"""Frame Platane/snk's generated SVGs without changing their contribution data."""

from copy import deepcopy
from pathlib import Path
import re
import xml.etree.ElementTree as ET

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
ROOT = Path(__file__).resolve().parents[2]

THEMES = {
    "light": {
        "file": "github-snake.svg",
        "background": "#fcfaff",
        "bar": "#f0e9f9",
        "border": "#ded1f3",
        "text": "#4c3670",
        "muted": "#77658c",
        "snake": "#6d28d9",
        "grid_border": "#d2c2e5",
        "dots": ["#eee7f6", "#d8c4f3", "#b58be3", "#915ace", "#6933af"],
    },
    "dark": {
        "file": "github-snake-dark.svg",
        "background": "#100e1b",
        "bar": "#1a1429",
        "border": "#36274c",
        "text": "#e3d6fb",
        "muted": "#a797bc",
        "snake": "#67e8f9",
        "grid_border": "#372847",
        "dots": ["#211b33", "#4c3076", "#7850b9", "#a273ec", "#cfadff"],
    },
}


def element(parent, tag, attributes=None, text=None):
    node = ET.SubElement(parent, f"{{{NS}}}{tag}", attributes or {})
    node.text = text
    return node


def style_snake(theme):
    path = ROOT / "assets" / theme["file"]
    original = ET.parse(path).getroot()
    grid = original.find(f".//{{{NS}}}svg[@id='contribution-grid']")
    grid = deepcopy(grid if grid is not None else original)
    style = grid.find(f"{{{NS}}}style")
    if style is None or not style.text or not grid.findall(f"{{{NS}}}rect"):
        raise ValueError(f"{path}: expected a generated snake animation")

    variables = {
        "cb": theme["grid_border"],
        "cs": theme["snake"],
        "ce": theme["dots"][0],
        **{f"c{i}": color for i, color in enumerate(theme["dots"])},
    }
    palette = ":root{" + ";".join(f"--{key}:{value}" for key, value in variables.items()) + "}"
    style.text, replacements = re.subn(r":root\{[^}]*\}", lambda _: palette, style.text, count=1)
    if replacements != 1:
        raise ValueError(f"{path}: missing animation palette")
    # Replace our own additions when re-run on an already framed animation.
    style.text = style.text.split("/* profile-theme */")[0]
    style.text += (
        "/* profile-theme */"
        f".s.s0{{filter:drop-shadow(0 0 3px {theme['snake']})}}"
        "@media(prefers-reduced-motion:reduce){.c,.s,.u{animation:none!important}}"
    )

    frame = ET.Element(f"{{{NS}}}svg", {
        "width": "1120", "height": "340", "viewBox": "0 0 1120 340",
        "role": "img", "aria-labelledby": "snake-title snake-description",
    })
    element(frame, "title", {"id": "snake-title"}, "Abhyuday's contribution snake")
    element(frame, "desc", {"id": "snake-description"},
            "A snake follows real GitHub contribution squares in a violet terminal. "
            "Brighter squares represent more contributions. Generated daily with Platane/snk.")
    element(frame, "rect", {
        "x": "1", "y": "1", "width": "1118", "height": "338", "rx": "18",
        "fill": theme["background"], "stroke": theme["border"],
    })
    element(frame, "path", {
        "d": "M19 1H1101Q1119 1 1119 19V48H1V19Q1 1 19 1Z",
        "fill": theme["bar"],
    })
    element(frame, "path", {"d": "M1 48H1119", "stroke": theme["border"]})
    for x, color in [(27, "#f08080"), (44, "#e7bb66"), (61, "#83c79b")]:
        element(frame, "circle", {"cx": str(x), "cy": "25", "r": "4.5", "fill": color})
    label_style = {"font-family": "Consolas,monospace", "font-size": "15", "fill": theme["text"]}
    element(frame, "text", {**label_style, "x": "88", "y": "30"}, "~/github/contributions")
    element(frame, "text", {
        **label_style, "x": "1092", "y": "29", "text-anchor": "end",
        "font-size": "12", "letter-spacing": "1.5", "fill": theme["muted"],
    }, "CONTRIBUTION SNAKE")

    grid.attrib.update({"id": "contribution-grid", "x": "26", "y": "61", "width": "1068", "height": "233"})
    frame.append(grid)
    element(frame, "text", {
        **label_style, "x": "28", "y": "316", "font-size": "12",
        "letter-spacing": "1.2", "fill": theme["muted"],
    }, "REAL COMMITS / DAILY UPDATE")
    element(frame, "text", {
        **label_style, "x": "900", "y": "316", "font-size": "12", "fill": theme["muted"],
    }, "Less")
    for i, color in enumerate(theme["dots"]):
        element(frame, "rect", {
            "x": str(944 + i * 19), "y": "304", "width": "13", "height": "13",
            "rx": "3", "fill": color, "stroke": theme["grid_border"],
        })
    element(frame, "text", {
        **label_style, "x": "1051", "y": "316", "font-size": "12", "fill": theme["muted"],
    }, "More")
    ET.ElementTree(frame).write(path, encoding="unicode")


if __name__ == "__main__":
    for name, theme in THEMES.items():
        style_snake(theme)
        print(f"Styled {name} contribution snake")
