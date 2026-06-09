"""Render captured ANSI terminal output (``docs/screenshots/*.ansi``) to PNGs.

A small, dependency-light ANSI renderer using Pillow. Handles the SGR codes the
app emits (reset/bold/dim and the 8 standard foreground colours) plus carriage
returns, so spinner artefacts are overwritten exactly as a real terminal would.
"""

from __future__ import annotations

import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "screenshots"

# Dark terminal theme.
BG = (30, 30, 46)
TITLEBAR = (40, 40, 60)
DEFAULT_FG = (224, 224, 224)
MUTED_FG = (138, 138, 150)
PALETTE = {
    31: (255, 107, 107),  # red
    32: (90, 247, 142),  # green
    33: (243, 249, 157),  # yellow
    34: (87, 199, 255),  # blue
    35: (255, 106, 193),  # magenta
    36: (154, 237, 254),  # cyan
}

FONT_SIZE = 22
PAD = 28
TITLEBAR_H = 40
LINE_SPACING = 6

FONT_REGULAR = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", FONT_SIZE)
FONT_BOLD = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", FONT_SIZE)
# Consolas lacks some symbols; route those to Segoe UI Symbol so they render.
FONT_SYMBOL = ImageFont.truetype("C:/Windows/Fonts/seguisym.ttf", FONT_SIZE - 2)
SYMBOL_CHARS = set("✔✖⚠ℹ›⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏✓✗•©")

_SGR = re.compile(r"\x1b\[([0-9;]*)m")


class Style:
    __slots__ = ("bold", "dim", "color")

    def __init__(self):
        self.bold = False
        self.dim = False
        self.color = None

    def copy(self):
        s = Style()
        s.bold, s.dim, s.color = self.bold, self.dim, self.color
        return s

    def apply(self, codes):
        for code in codes:
            if code in (0, None):
                self.bold = self.dim = False
                self.color = None
            elif code == 1:
                self.bold = True
            elif code == 2:
                self.dim = True
            elif code in PALETTE:
                self.color = code

    def fg(self):
        if self.color is not None:
            return PALETTE[self.color]
        if self.dim:
            return MUTED_FG
        return DEFAULT_FG


def parse_to_lines(text):
    """Return a list of lines; each line is a list of (char, Style) cells."""
    lines = []
    cells = []
    col = 0
    style = Style()
    i = 0
    while i < len(text):
        m = _SGR.match(text, i)
        if m:
            codes = [int(c) if c else 0 for c in m.group(1).split(";")]
            style.apply(codes)
            i = m.end()
            continue
        ch = text[i]
        i += 1
        if ch == "\n":
            lines.append(cells)
            cells = []
            col = 0
        elif ch == "\r":
            col = 0
        else:
            while len(cells) <= col:
                cells.append((" ", style.copy()))
            cells[col] = (ch, style.copy())
            col += 1
    if cells:
        lines.append(cells)
    return lines


def render(ansi_path: Path, png_path: Path):
    lines = parse_to_lines(ansi_path.read_text(encoding="utf-8"))
    char_w = FONT_REGULAR.getlength("M")
    line_h = FONT_SIZE + LINE_SPACING

    max_cols = max((len(line) for line in lines), default=1)
    width = int(PAD * 2 + char_w * max_cols)
    height = int(TITLEBAR_H + PAD * 2 + line_h * len(lines))

    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)

    # Title bar with traffic-light dots.
    draw.rectangle([0, 0, width, TITLEBAR_H], fill=TITLEBAR)
    for idx, dot in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        cx = 22 + idx * 22
        draw.ellipse([cx, 14, cx + 12, 26], fill=dot)
    draw.text(
        (width / 2, TITLEBAR_H / 2),
        "ebs — Electricity Billing System",
        font=FONT_REGULAR,
        fill=MUTED_FG,
        anchor="mm",
    )

    y = TITLEBAR_H + PAD
    for line in lines:
        x = PAD
        for ch, style in line:
            if ch in SYMBOL_CHARS:
                draw.text((x, y + 1), ch, font=FONT_SYMBOL, fill=style.fg())
            else:
                font = FONT_BOLD if style.bold else FONT_REGULAR
                draw.text((x, y), ch, font=font, fill=style.fg())
            x += char_w
        y += line_h

    img.save(png_path)
    print(f"rendered {png_path.relative_to(ROOT)}  ({width}x{height})")


def main():
    for ansi in sorted(SHOTS.glob("*.ansi")):
        render(ansi, ansi.with_suffix(".png"))


if __name__ == "__main__":
    main()
