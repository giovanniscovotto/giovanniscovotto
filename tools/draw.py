"""Draw the README pictures: the name keys (light and dark) and the link keys.

Usage: uv run --with fonttools --with brotli python tools/draw.py familjen-grotesk.woff2 assets

Text becomes outlines, because GitHub does not load fonts inside images.
Font: Familjen Grotesk (SIL OFL 1.1).
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

NAVY, PINK, CORAL, LILAC, LILAC_SIDE = "#10163a", "#f2b5c9", "#ff6b63", "#c9c6f2", "#7b78bd"


class Font:
    def __init__(self, path, weight):
        self.f = instantiateVariableFont(TTFont(path), {"wght": weight})
        self.glyphs, self.cmap, self.upm = self.f.getGlyphSet(), self.f.getBestCmap(), self.f["head"].unitsPerEm

    def width(self, s, size):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in s) * size / self.upm

    def text(self, s, x, y, size, fill):
        pen, k = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".removesuffix(".0")), size / self.upm
        for c in s:
            g = self.glyphs[self.cmap[ord(c)]]
            g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += g.width * k
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def svg(w, h, *parts):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}" height="{h:g}">{"".join(parts)}</svg>\n'


def rect(x, y, w, h, r, fill):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{fill}"/>'


def key(x, y, w, h, r, depth, cap, side):
    """A keycap: the side below, the cap above, a light edge on top."""
    return (rect(x, y + depth, w, h, r, side) + rect(x, y, w, h, r, "#fff") +
            f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{cap}" fill-opacity=".55"/>' + rect(x, y + 2, w, h - 2, r, cap))


def name(bold, dark):
    """Eight keys. Light mode types the first name, dark mode the surname, like a click on the site."""
    big, small = ("SCOVOTTO", "GIOVANNI") if dark else ("GIOVANNI", "SCOVOTTO")
    cap, side = (PINK, "#bd7c94") if dark else (LILAC, LILAC_SIDE)
    s, gap, out = 79, 7, []
    for i, (a, b) in enumerate(zip(big, small)):
        x = i * (s + gap)
        out += [key(x, 0, s, s, 17, 9, cap, side), bold.text(a, x + (s - bold.width(a, 46)) / 2, 56, 46, NAVY),
                bold.text(b, x + s - 10 - bold.width(b, 17), 71, 17, NAVY)]
    return svg(8 * s + 7 * gap, s + 9, *out)


def link(bold, label, hot):
    w = round(bold.width(label, 16) + 26)
    cap, side = (CORAL, "#b23a38") if hot else (LILAC, LILAC_SIDE)
    return svg(w, 44, key(0, 0, w, 39, 10, 5, cap, side), bold.text(label, 13, 25, 16, NAVY))


if __name__ == "__main__":
    font, dst = sys.argv[1], Path(sys.argv[2])
    bold = Font(font, 700)
    dst.mkdir(parents=True, exist_ok=True)
    files = {f"key-{t.lower()}": link(bold, t, t == "Website") for t in ("Website", "CV", "LinkedIn", "Email")}
    for mode in ("light", "dark"):
        files[f"name-{mode}"] = name(bold, mode == "dark")
    for stem, text in files.items():
        (dst / f"{stem}.svg").write_text(text, encoding="utf-8")
        print(stem, len(text))
