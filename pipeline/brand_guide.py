"""Builds the brand guide page (index.html) from the active brand's brand/guide/template.html: inlines the logo SVGs and draws the
easing curves from brand/brand.json. Edit template.html, never index.html, then run:

    .venv/Scripts/python -m pipeline.brand_guide

Republish to the same URL with the Artifact tool: file_path brand/guide/index.html, root = project folder,
and `files` mapping assets/<name> → brand/guide/assets/<name> for any asset that changed.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "brand" / "guide"
LOGO = ROOT / "brand" / "logo"
ACCENT = json.loads((ROOT / "brand" / "brand.json").read_text(encoding="utf-8"))["color"]["blueBright"]


def clean(svg: str, label: str, viewbox: str | None = None) -> str:
    svg = re.sub(r'\s(id|data-name)="[^"]*"', "", svg)  # inlined several times: no duplicate ids
    svg = re.sub(r'<svg ([^>]*?)width="[^"]*" height="[^"]*"', r"<svg \1", svg)
    if viewbox:
        svg = re.sub(r'viewBox="[^"]*"', f'viewBox="{viewbox}"', svg, count=1)
    return svg.replace("<svg ", f'<svg role="img" aria-label="{label}" ', 1)


def curves(easing: dict) -> str:
    names = {"out": ("Out", "Entrances, reveals"), "inOut": ("In-out", "Line draws, moves"),
             "in": ("In", "Exits"), "settle": ("Settle", "Numbers landing")}
    cards = []
    for key, (x1, y1, x2, y2) in easing.items():
        def p(x: float, y: float) -> str:
            return f"{10 + x * 100:.1f} {110 - y * 100:.1f}"
        svg = (f'<svg viewBox="0 -14 120 138" aria-hidden="true">'
               f'<rect x="10" y="10" width="100" height="100" fill="none" stroke="rgba(169,180,204,0.16)" stroke-width="1"/>'
               f'<line x1="10" y1="110" x2="110" y2="10" stroke="rgba(169,180,204,0.28)" stroke-width="1" stroke-dasharray="3 3"/>'
               f'<path d="M 10 110 C {p(x1, y1)} {p(x2, y2)} 110 10" fill="none" stroke="{ACCENT}" stroke-width="3" stroke-linecap="round"/>'
               f"</svg>")
        title, use = names.get(key, (key, ""))
        cards.append(f'<div class="curve">{svg}<span class="label">{title}</span>'
                     f'<span class="sub">cubic-bezier({", ".join(str(v) for v in (x1, y1, x2, y2))})</span>'
                     f'<span class="sub">{use}</span></div>')
    return "".join(cards)


def build() -> Path:
    brand = json.loads((ROOT / "brand" / "brand.json").read_text(encoding="utf-8"))
    t = (GUIDE / "template.html").read_text(encoding="utf-8")
    icon_box = None  # each icon SVG keeps its own viewBox

    def svg(name: str, fallback: str) -> str:
        # A light-ground brand may ship no white version: fall back to its colour file.
        f = LOGO / name
        return (f if f.exists() else LOGO / fallback).read_text(encoding="utf-8")

    t = (t.replace("{{LOGO_WHITE}}", clean(svg("logo-white.svg", "logo-color.svg"), brand["name"]))
          .replace("{{LOGO_BLUE}}", clean((LOGO / "logo-color.svg").read_text(encoding="utf-8"), brand["name"]))
          .replace("{{ICON_WHITE}}", clean(svg("icon-white.svg", "icon-color.svg"), f"{brand['name']} icon", icon_box))
          .replace("{{ICON_BLUE}}", clean((LOGO / "icon-color.svg").read_text(encoding="utf-8"), f"{brand['name']} icon", icon_box))
          .replace("{{CURVES}}", curves(brand["motion"]["easing"])))
    if "{{" in t:
        raise SystemExit("template still has unfilled {{placeholders}}")
    out = GUIDE / "index.html"
    out.write_text(t, encoding="utf-8")
    return out


if __name__ == "__main__":
    print("built", build())
