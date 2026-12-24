#!/usr/bin/env python3
"""Draws the pictures of the organisation page.

    tools/draw.py path/to/Project-Colony-Resources

The page shows Project Colony as a colony in space: Colony is the world in the
middle and every ring carries a family of programs. The outer ring is not
finished, like the programs on it. Every theme of colony-ui is a small world in
its own colours.

To add a program or mark one as released, edit RINGS and run this again. A
program with a logo of its own shows it: put it in tools/icons as a square PNG,
144 pixels wide. The others get a line drawing from ICONS until they have one.
The fonts and the palettes come from a checkout of Project-Colony-Resources. Needs
fontTools; text is drawn as outlines because an SVG shown by GitHub cannot load
a font.
"""

import base64
import html
import json
import math
import pathlib
import random
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "profile" / "assets"

# Logos with a background of their own fill the whole station. The number is the
# width of any other logo, in station radii.
FILLS = {"dorocord", "digger", "orcal", "spherecord", "spotter", "sam", "memorystick"}
WIDTH = {"raven": 1.36, "eidos": 1.72, "grape": 1.5, "xion": 1.45, "exospine": 1.62, "overdrive": 1.4, "firewall": 1.94}

NIGHT, HULL, IVORY, COPPER, DUST, ICE = "#0A0C12", "#171A22", "#F1E6D6", "#D08A5A", "#9A8F85", "#CDEBF5"

# Icons on a 24 by 24 grid: one silhouette, then its details. The silhouette is
# lightly filled, so each one reads as a single shape at a glance.
ICONS = {
    "colony": ("M12 7.4A4.6 4.6 0 1 1 12 16.6 4.6 4.6 0 1 1 12 7.4Z", "M7.6 13.8C3.8 15.8 1.6 18 2.3 19.2 3.4 21.1 10.6 18.6 15.6 14.6 20.4 10.8 22.8 6.6 21.7 4.8 21 3.6 18 4 14.4 5.9"),
    "eidos": ("M12 3 21.5 8.3 12 13.6 2.5 8.3Z", "M2.5 12.5 12 17.8 21.5 12.5M2.5 16.5 12 21.8 21.5 16.5"),
    "firewall": ("M12 2.8C14.6 4.9 17.2 5.5 20 5.7V12C20 16.8 16.8 19.8 12 21.6 7.2 19.8 4 16.8 4 12V5.7C6.8 5.5 9.4 4.9 12 2.8Z", "M12 9A1.8 1.8 0 0 1 13 12.3L13.5 15.6H10.5L11 12.3A1.8 1.8 0 0 1 12 9Z"),
    "raven": ("M2.6 19.4C4.8 17.7 5.8 15 5.8 11.4 5.8 6.8 8.9 4.2 12.5 4.2 15.1 4.2 16.8 5.6 17.4 7.5L22 10 17 11.2C16.4 15.9 13 19.4 7.8 19.4Z", "M13.1 8.1V8.2"),
    "spotter": ("M12 3A9 9 0 1 1 12 21 9 9 0 1 1 12 3Z", "M12 7.6A4.4 4.4 0 1 0 16.4 12M12 12 18.3 5.7"),
    "sam": ("M7.5 3.5H16.5V9.5A4.5 4.5 0 0 1 7.5 9.5Z", "M7.5 5.2H4C4 8.6 5.2 10.4 7.9 10.8M16.5 5.2H20C20 8.6 18.8 10.4 16.1 10.8M12 14V20.5M8 20.5H16"),
    "grape": ("M7.2 8.2A2.4 2.4 0 1 1 7.2 13 2.4 2.4 0 1 1 7.2 8.2ZM12 8.2A2.4 2.4 0 1 1 12 13 2.4 2.4 0 1 1 12 8.2ZM16.8 8.2A2.4 2.4 0 1 1 16.8 13 2.4 2.4 0 1 1 16.8 8.2ZM9.6 12.4A2.4 2.4 0 1 1 9.6 17.2 2.4 2.4 0 1 1 9.6 12.4ZM14.4 12.4A2.4 2.4 0 1 1 14.4 17.2 2.4 2.4 0 1 1 14.4 12.4ZM12 16.6A2.4 2.4 0 1 1 12 21.4 2.4 2.4 0 1 1 12 16.6ZM12 6C13.2 2.9 16.6 2 18.6 3.6 17.4 6.3 14.4 7.4 12 6Z", "M12 8.2C12 6 11.4 4 9.8 2.8"),
    "overdrive": ("M6.5 7.5H21V20H6.5Z", "M11.8 10.6V16.9L17 13.75ZM3 16.5V4H17.5"),
    "kayabot": ("M3.5 3.5H11.8L20.7 12.4A1.7 1.7 0 0 1 20.7 14.8L14.8 20.7A1.7 1.7 0 0 1 12.4 20.7L3.5 11.8Z", "M8 7.9V8M11.4 14.6 14.6 11.4"),
    "lilypad": ("M3.4 14.2C3.4 11.6 4.3 9.8 5.6 8.6A2.9 2.9 0 1 1 10.7 7.2C11.5 7.1 12.5 7.1 13.3 7.2A2.9 2.9 0 1 1 18.4 8.6C19.7 9.8 20.6 11.6 20.6 14.2 20.6 18 17 20.2 12 20.2 7 20.2 3.4 18 3.4 14.2Z", "M7.9 6.8V6.9M16.1 6.8V6.9M7 14C9 16.7 15 16.7 17 14"),
    "digger": ("M5.5 3.5H18.5A2 2 0 0 1 20.5 5.5V18.5A2 2 0 0 1 18.5 20.5H5.5A2 2 0 0 1 3.5 18.5V5.5A2 2 0 0 1 5.5 3.5Z", "M8.8 7.8V10.6M15.2 7.8V10.6M7.2 13.8C8.8 17.4 15.2 17.4 16.8 13.8"),
    "spherecord": ("M12 5.2A6.8 6.8 0 1 1 12 18.8 6.8 6.8 0 1 1 12 5.2Z", "M2.6 17.6 21.4 6.4"),
    "dorocord": ("M4 9.6H8.2A2.9 2.9 0 1 1 12.6 9.6H16.4V13.4A2.9 2.9 0 1 1 16.4 17.8V21H4Z", ""),
    "artemis": ("M5.5 4H18.5A2.5 2.5 0 0 1 21 6.5V13.5A2.5 2.5 0 0 1 18.5 16H12.8L7.8 20.4V16H5.5A2.5 2.5 0 0 1 3 13.5V6.5A2.5 2.5 0 0 1 5.5 4Z", "M8 10V10.1M12 10V10.1M16 10V10.1"),
    "shift": ("M3.5 4.5H20.5V19.5H3.5Z", "M3.5 16.4 8.8 10.8 12.6 14.8 15.2 12.4 20.5 17M15.6 8.4V8.5"),
    "collector": ("M4.5 4.5H19.5A1.7 1.7 0 0 1 21.2 6.2V17.8A1.7 1.7 0 0 1 19.5 19.5H4.5A1.7 1.7 0 0 1 2.8 17.8V6.2A1.7 1.7 0 0 1 4.5 4.5Z", "M6.4 8.6 9.6 11.6 6.4 14.6M12 15.4H17.4"),
    "oasis": ("M7.4 20H17.2A3.9 3.9 0 0 0 17.7 12.2 5.5 5.5 0 0 0 7.2 13 3.5 3.5 0 0 0 7.4 20Z", "M4.6 11.4A4 4 0 1 1 11.6 7.6M8 1.6V2.6M1.8 7.8H2.8M3.6 3.4 4.3 4.1M12.4 3.4 11.7 4.1"),
    "exospine": ("M3 5.5H21V18.5H3Z", "M3 6.5 12 13.6 21 6.5"),
    "avalon": ("M12 2.5 17.6 11.6 14.8 18H9.2L6.4 11.6Z", "M12 2.5V10.6M12 12.6V12.7M8.4 21.4H15.6"),
    "memorystick": ("M4.5 5H19.5A1.7 1.7 0 0 1 21.2 6.7V17.3A1.7 1.7 0 0 1 19.5 19H4.5A1.7 1.7 0 0 1 2.8 17.3V6.7A1.7 1.7 0 0 1 4.5 5Z", "M6 15.4V8.6L8.9 12.2 11.8 8.6V15.4M16.4 8.6V15.2M14 12.9 16.4 15.4 18.8 12.9"),
    "orcal": ("M1.8 14.2C3.4 10.4 6.6 8.4 10 8L12.6 2.8C14 4.6 14.6 6.4 14.7 8.5 17.4 9.5 19.1 11.2 20 13.2 20.7 12.5 21.7 12.1 22.7 12.2 22.4 14.1 21.4 15.5 20 16.2 20.6 17.6 20.5 19 19.8 20.3 18.2 19.7 17.3 18.5 17.2 16.9 12.4 18.8 5.4 18.7 1.8 14.2Z", "M6.6 11.8 8.8 11M4.6 15.4C7.4 16 9.8 15.2 11.4 13.4"),
    "xion": ("M2.8 6.6A1.7 1.7 0 0 1 4.5 4.9H9.4L11.8 7.6H19.5A1.7 1.7 0 0 1 21.2 9.3V17.7A1.7 1.7 0 0 1 19.5 19.4H4.5A1.7 1.7 0 0 1 2.8 17.7Z", "M2.8 11.4H21.2"),
    "gitspace": ("M6.5 2.8A2.5 2.5 0 1 1 6.5 7.8 2.5 2.5 0 1 1 6.5 2.8ZM6.5 16.2A2.5 2.5 0 1 1 6.5 21.2 2.5 2.5 0 1 1 6.5 16.2ZM17.5 5.4A2.5 2.5 0 1 1 17.5 10.4 2.5 2.5 0 1 1 17.5 5.4Z", "M6.5 7.8V16.2M17.5 10.4C17.5 14.2 10.6 12.6 7.4 16.2"),
    "roxanne": ("", "M8 6.5 2.6 12 8 17.5M16 6.5 21.4 12 16 17.5M13.8 4 10.2 20"),
    "levoire": ("M12 6.4C9.6 4.6 6.2 4.2 2.6 4.8V18.6C6.2 18 9.6 18.4 12 20.2 14.4 18.4 17.8 18 21.4 18.6V4.8C17.8 4.2 14.4 4.6 12 6.4Z", "M12 6.4V20.2"),
    "tachy": ("M4.5 5H19.5V21H4.5Z", "M8.5 3H15.5V7H8.5ZM8.4 11.5H15.6M8.4 15.8H12.8"),
    "tetrapod": ("", "M3 8.2H19M14.8 4 19 8.2 14.8 12.4M21 16H5M9.2 11.8 5 16 9.2 20.2"),
    "photogenic": ("M12 8A4 4 0 1 1 12 16 4 4 0 1 1 12 8Z", "M3.5 8V3.5H8M16 3.5H20.5V8M20.5 16V20.5H16M8 20.5H3.5V16"),
    "providence": ("M2.8 12.6C3 7.4 7 3.6 12 3.6 17 3.6 21 7.4 21.2 12.6 18.2 10.4 15 10.4 12 12.6 9 10.4 5.8 10.4 2.8 12.6Z", "M12 12.6V18.6C12 21.4 15.8 21.4 15.8 18.6M12 2.4V3.6"),
    "gigas": ("M3.5 3.5H20.5V20.5H3.5Z", "M12.6 3.5V20.5M12.6 11.4H20.5"),
}

# Rings from the inside out: half width, half height, angle of the first program,
# whether the ring is released, and its programs, clockwise.
RINGS = [
    (186, 142, 58, True, [("Firewall", "firewall"), ("Collector", "collector"), ("Lilypad", "lilypad"), ("D1Gg2r", "digger")]),
    (334, 252, 44, True, [("orCAL", "orcal"), ("Xion", "xion"), ("Shift", "shift"), ("Oasis", "oasis"), ("MemoryStick", "memorystick"), ("GitSpace", "gitspace"), ("Roxanne", "roxanne"), ("Avalon", "avalon")]),
    (482, 364, 30, True, [("Raven", "raven"), ("Eidos", "eidos"), ("Spotter", "spotter"), ("SAM", "sam"), ("Grape", "grape"), ("Overdrive", "overdrive"), ("KayaBot", "kayabot"), ("Exospine", "exospine"), ("SphereCord", "spherecord"), ("DoroCord", "dorocord"), ("Artemis", "artemis")]),
    (606, 474, 0, False, [("Levoire", "levoire"), ("Photogenic", "photogenic"), ("Tetrapod", "tetrapod"), ("Tachy", "tachy"), ("Providence", "providence"), ("Gigas", "gigas")]),
]


class Type:
    def __init__(self, path):
        self.font = TTFont(path)
        self.glyphs, self.cmap = self.font.getGlyphSet(), self.font.getBestCmap()
        self.em = self.font["head"].unitsPerEm

    def width(self, text, size, track=0):
        return sum(self.glyphs[self.cmap[ord(c)]].width * size / self.em + track for c in text) - track

    def draw(self, text, x, y, size, fill, track=0, middle=False):
        if middle:
            x -= self.width(text, size, track) / 2
        pen, k = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".")), size / self.em
        for c in text:
            g = self.glyphs[self.cmap[ord(c)]]
            g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += g.width * k + track
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def icon(name, cx, cy, size, colour, weight=1.8):
    k, (shape, detail) = size / 24, ICONS[name]
    out = f'<g transform="translate({cx - size / 2:.1f} {cy - size / 2:.1f}) scale({k:.3f})" fill="none" stroke="{colour}" stroke-width="{weight}" stroke-linecap="round" stroke-linejoin="round">'
    if shape:
        out += f'<path fill="{colour}" fill-opacity=".16" d="{shape}"/>'
    if detail:
        out += f'<path d="{detail}"/>'
    return out + "</g>"


def svg(width, height, title, body, style=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img">'
        f"<title>{html.escape(title)}</title>{f'<style>{style}</style>' if style else ''}{body}</svg>\n"
    )


def spot(rx, ry, angle):
    a = math.radians(angle)
    return rx * math.cos(a), ry * math.sin(a)


def spread(rx, ry, start, count):
    """Angles that put `count` programs at equal distances along the ellipse."""
    steps = 1440
    at = [spot(rx, ry, start + 360 * i / steps) for i in range(steps + 1)]
    length = [0.0]
    for a, b in zip(at, at[1:]):
        length.append(length[-1] + math.dist(a, b))
    out, i = [], 0
    for k in range(count):
        while length[i] < length[-1] * k / count:
            i += 1
        out.append(start + 360 * i / steps)
    return out


def ring(cx, cy, rx, ry, done, rng, order):
    """A thin orbit with the decks, masts and gaps of a long building site."""
    box = f'cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none"'
    decks = " ".join(str(rng.choice((2, 3, 5, 8, 14, 22) if i % 2 == 0 else (3, 4, 6, 9, 16))) for i in range(26))
    masts = " ".join(str(rng.choice((1, 1.5, 2)) if i % 2 == 0 else rng.choice((7, 12, 19, 31))) for i in range(22))
    if not done:
        return (
            f'<ellipse {box} stroke="{COPPER}" stroke-width="1.2" stroke-dasharray="2 9" opacity=".55"/>'
            f'<ellipse {box} stroke="{COPPER}" stroke-width="5" stroke-dasharray="26 7 9 60 14 210 5 90 30 8 12 330" opacity=".32"/>'
        )
    return (
        f'<ellipse {box} stroke="{COPPER}" stroke-width="1" opacity=".5"/>'
        f'<ellipse {box} stroke="{COPPER}" stroke-width="6" stroke-dasharray="{decks}" opacity=".42"/>'
        f'<ellipse {box} stroke="{IVORY}" stroke-width="13" stroke-dasharray="{masts}" opacity=".20"/>'
        f'<ellipse class="glint" style="animation-duration:{26 + 9 * order}s" pathLength="1000" {box} stroke="{IVORY}" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="26 974"/>'
    )


def logo(name, x, y, r):
    """The program's own logo, or None when it has none yet."""
    file = HERE / "icons" / f"{name}.png"
    if not file.exists():
        return None
    data = base64.b64encode(file.read_bytes()).decode()
    side, clip = r * WIDTH.get(name, 2.0), ""
    if name in FILLS:
        clip = f' clip-path="url(#c-{name})"'
    return (
        (f'<clipPath id="c-{name}"><circle cx="{x:.1f}" cy="{y:.1f}" r="{r - 1}"/></clipPath>' if clip else "")
        + f'<image x="{x - side / 2:.1f}" y="{y - side / 2:.1f}" width="{side:.1f}" height="{side:.1f}"{clip} href="data:image/png;base64,{data}"/>'
    )


def station(name, x, y, r, done=True):
    if not done:
        return (
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{NIGHT}" stroke="{COPPER}" stroke-width="1.6" stroke-dasharray="6 5"/>'
            + icon(name, x, y, r * 1.1, COPPER, 1.6)
        )
    return (
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 5}" fill="{NIGHT}"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{HULL}"/>'
        + (logo(name, x, y, r) or icon(name, x, y, r * 1.16, IVORY))
        + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="none" stroke="{COPPER}" stroke-width="2.4"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 5}" fill="none" stroke="{IVORY}" stroke-width="2" stroke-dasharray="9 5 3 11 16 6" opacity=".55"/>'
    )


def world(x, y, r, dark, light, glow=True):
    """A globe lit from the upper right."""
    dx, dy = r * 0.52, r * 0.30
    out = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 2.6:.1f}" fill="url(#glow)"/>' if glow else ""
    end = (x - r * 0.50, y - r * 0.866), (x + r * 0.50, y + r * 0.866)
    return out + (
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{dark}"/>'
        f'<path fill="{light}" d="M{end[0][0]:.1f} {end[0][1]:.1f}A{r} {r} 0 0 1 {end[1][0]:.1f} {end[1][1]:.1f}A{r * 1.25:.1f} {r * 1.25:.1f} 0 0 0 {end[0][0]:.1f} {end[0][1]:.1f}Z"/>'
    )


def colony(bold, medium):
    width, height, cx, cy = 1320, 1180, 660, 630
    rng = random.Random(11)
    out = [
        f'<defs><radialGradient id="glow"><stop stop-color="{ICE}" stop-opacity=".22"/><stop offset=".45" stop-color="#7FB6D6" stop-opacity=".07"/><stop offset="1" stop-color="{ICE}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="sky" cx=".5" cy=".55" r=".75"><stop stop-color="#1A1719"/><stop offset=".55" stop-color="#0E1017"/><stop offset="1" stop-color="{NIGHT}"/></radialGradient>'
        f'<clipPath id="frame"><rect width="{width}" height="{height}" rx="26"/></clipPath></defs>'
        f'<g clip-path="url(#frame)"><rect width="{width}" height="{height}" fill="url(#sky)"/>'
    ]
    for _ in range(230):
        x, y, r = rng.uniform(0, width), rng.uniform(0, height), rng.choice((0.8, 1, 1.2, 1.9))
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{IVORY}" opacity="{rng.uniform(.15, .7):.2f}"/>')
    turn = f'<g transform="rotate(-9 {cx} {cy})">'
    out.append(turn + "".join(ring(cx, cy, rx, ry, done, rng, i) for i, (rx, ry, _, done, _) in enumerate(RINGS)) + "</g>")
    out.append(world(cx, cy, 58, "#1B2026", ICE))
    out.append(bold.draw("Colony", cx, cy + 92, 24, IVORY, middle=True))
    tilt, names = math.radians(-9), []
    for rx, ry, start, done, programs in RINGS:
        for (label, name), angle in zip(programs, spread(rx, ry, start, len(programs))):
            px, py = spot(rx, ry, angle)
            x, y = cx + px * math.cos(tilt) - py * math.sin(tilt), cy + px * math.sin(tilt) + py * math.cos(tilt)
            out.append(station(name, x, y, 32 if done else 29, done))
            type_, colour, size = (bold, IVORY, 18.5) if done else (medium, COPPER, 17.5)
            w = type_.width(label, size)
            out.append(f'<rect x="{x - w / 2 - 6:.1f}" y="{y + 43:.1f}" width="{w + 12:.1f}" height="24" rx="6" fill="{NIGHT}" opacity=".72"/>')
            out.append(type_.draw(label, x, y + 61, size, colour, middle=True))
            if done:
                names.append(label)
    out.append(bold.draw("PROJECT COLONY", 56, 92, 50, IVORY, track=3))
    out.append(medium.draw("small desktop programs,", 58, 130, 21, DUST))
    out.append(medium.draw("one launcher that looks after them", 58, 158, 21, DUST))
    y = height - 52
    out.append(f'<circle cx="72" cy="{y}" r="11" fill="{HULL}" stroke="{COPPER}" stroke-width="2.4"/>' + medium.draw("released", 94, y + 7, 19, DUST))
    out.append(f'<circle cx="222" cy="{y}" r="11" fill="none" stroke="{COPPER}" stroke-width="1.6" stroke-dasharray="4 3.6"/>' + medium.draw("being built", 244, y + 7, 19, DUST))
    out.append("</g>")
    style = ".glint{animation:g linear infinite}@keyframes g{to{stroke-dashoffset:-1000}}@media(prefers-reduced-motion:reduce){.glint{animation:none}}"
    return svg(width, height, f"Project Colony as a colony in space, with Colony in the middle. Released programs on the rings: {', '.join(names)}.", "".join(out), style)


def themes(source, bold, medium):
    """One world for each palette: its background, lit by its accent. The Stellar
    Blade family, the colony's own, has the first row."""
    families = sorted(source["families"], key=lambda f: f["order"])
    first = next(f for f in families if f["key"] == "stellar_blade")
    others = [v for f in families if f is not first for v in f["variants"]]
    row, r, big = 18, 19, 40
    step, width, top = 52, 60 + 17 * 52, 176
    rows = math.ceil(len(others) / row)
    height = top + rows * 47 + 8
    rng = random.Random(4)
    out = [f'<rect width="{width}" height="{height}" rx="18" fill="{NIGHT}"/>']
    for _ in range(170):
        out.append(f'<circle cx="{rng.uniform(4, width - 4):.0f}" cy="{rng.uniform(4, height - 4):.0f}" r="{rng.choice((.6, .8, 1.1))}" fill="{IVORY}" opacity="{rng.uniform(.15, .6):.2f}"/>')

    def globe(v, x, y, size, line):
        accent = v["swatch"]["accent"]
        return (
            f'<g><title>{html.escape(v["label"]["en"])}</title>' + world(x, y, size, v["palette"]["bg_primary"], accent, glow=False)
            + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{size}" fill="none" stroke="{accent}" stroke-width="{line}"/></g>'
        )

    out.append(bold.draw("Stellar Blade", 40, 76, 27, IVORY))
    out.append(medium.draw("the home family", 41, 102, 16.5, DUST))
    for i, v in enumerate(first["variants"]):
        x = 372 + i * 127
        out.append(globe(v, x, 60, big, 2.4) + bold.draw(v["label"]["en"], x, 127, 18, v["swatch"]["accent"], middle=True))
    out.append(f'<path d="M40 148H{width - 40}" stroke="{COPPER}" stroke-width="1.2" stroke-dasharray="2 8" opacity=".6"/>')
    for i, v in enumerate(others):
        out.append(globe(v, 30 + (i % row) * step, top + 12 + (i // row) * 47, r, 1.4))
    names = ", ".join(v["label"]["en"] for v in first["variants"])
    return svg(width, height, f"The {len(others) + len(first['variants'])} Colony themes, each a small world in its own colours. First the Stellar Blade family: {names}.", "".join(out))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    shared = pathlib.Path(sys.argv[1])
    fonts = shared / "crates/colony-ui/assets/fonts/JetBrainsMonoNerdFont"
    bold, medium = Type(fonts / "JetBrainsMonoNerdFont-Bold.ttf"), Type(fonts / "JetBrainsMonoNerdFont-Medium.ttf")
    (OUT / "programs").mkdir(parents=True, exist_ok=True)
    (OUT / "colony.svg").write_text(colony(bold, medium))
    (OUT / "themes.svg").write_text(themes(json.loads((shared / "generated/themes.json").read_text()), bold, medium))
    for name, done in [("colony", True)] + [(n, d) for *_, d, programs in RINGS for _, n in programs]:
        (OUT / "programs" / f"{name}.svg").write_text(svg(80, 80, name, station(name, 40, 40, 33, done)))


if __name__ == "__main__":
    main()
