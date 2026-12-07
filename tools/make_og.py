#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the 1200×630 social sharing card."""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "img" / "og-cover.png"

W, H = 1200, 630
PAPER_TOP = (247, 241, 228)
PAPER_BOTTOM = (222, 207, 181)
INK = (35, 33, 28)
INK_SOFT = (78, 73, 62)
CINNABAR = (156, 59, 46)
JADE = (78, 94, 79)
GOLD = (176, 139, 83)

FONT_KAI = "C:/Windows/Fonts/simkai.ttf"
FONT_SONG = "C:/Windows/Fonts/simsun.ttc"
FONT_HEI = "C:/Windows/Fonts/msyh.ttc"


def gradient(size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    image = Image.new("RGB", size, top)
    draw = ImageDraw.Draw(image)
    for y in range(size[1]):
        t = y / max(size[1] - 1, 1)
        color = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.line([(0, y), (size[0], y)], fill=color)
    return image


def add_paper_grain(image: Image.Image) -> None:
    random.seed(7)
    grain = Image.new("L", image.size, 0)
    draw = ImageDraw.Draw(grain)
    for _ in range(38000):
        x = random.randrange(W)
        y = random.randrange(H)
        value = random.randint(0, 40)
        draw.point((x, y), fill=value)
    grain = grain.filter(ImageFilter.GaussianBlur(0.35))
    image.paste(Image.new("RGB", image.size, (84, 74, 58)), (0, 0), grain.point(lambda v: int(v * 0.14)))


def mountain_layer(points, color, alpha, blur=0):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.polygon(points, fill=color + (alpha,))
    if blur:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    return layer


def draw_branch(draw: ImageDraw.ImageDraw) -> None:
    """A few spare pine branches in the upper-left."""
    stroke = (42, 49, 41, 190)
    draw.line([(0, 144), (78, 120), (142, 128), (206, 102), (268, 108)], fill=stroke, width=5)
    draw.line([(136, 126), (166, 88), (196, 70)], fill=stroke, width=4)
    draw.line([(214, 105), (242, 72), (270, 58)], fill=stroke, width=3)
    draw.line([(78, 120), (72, 82), (80, 58)], fill=stroke, width=3)
    for bx, by, direction in [(72, 86, -1), (96, 74, -1), (160, 90, 1), (190, 72, 1), (246, 72, 1), (270, 58, 1)]:
        for k in range(5):
            angle = math.radians(-58 + k * 22)
            length = 25 + k % 2 * 7
            draw.line(
                [(bx, by), (bx + math.cos(angle) * length, by + math.sin(angle) * length * direction)],
                fill=(52, 64, 52, 160),
                width=2,
            )


def letter_spaced(draw, xy, text, font, fill, spacing=0):
    x, y = xy
    for char in text:
        draw.text((x, y), char, font=font, fill=fill)
        x += draw.textlength(char, font=font) + spacing


def main() -> None:
    image = gradient((W, H), PAPER_TOP, PAPER_BOTTOM).convert("RGBA")

    # warm glow behind the moon
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for radius, alpha in [(230, 12), (180, 18), (130, 24)]:
        gd.ellipse((900 - radius, 196 - radius, 900 + radius, 196 + radius), fill=(211, 172, 111, alpha))
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    image.alpha_composite(glow)

    # moon
    moon = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon)
    md.ellipse((796, 92, 1004, 300), fill=(232, 209, 168, 235))
    md.ellipse((796, 92, 1004, 300), outline=(180, 148, 102, 90), width=2)
    image.alpha_composite(moon)

    # distant mountains
    far = [
        (0, 402), (110, 362), (196, 380), (292, 330), (382, 356), (470, 318),
        (558, 348), (654, 314), (748, 346), (840, 318), (938, 352), (1040, 326),
        (1132, 350), (1200, 336), (1200, 630), (0, 630),
    ]
    image.alpha_composite(mountain_layer(far, (111, 124, 105), 62, 3.2))

    mid = [
        (0, 460), (96, 426), (184, 444), (278, 402), (358, 424), (452, 386),
        (548, 416), (640, 380), (738, 410), (830, 382), (926, 414), (1018, 386),
        (1110, 412), (1200, 400), (1200, 630), (0, 630),
    ]
    image.alpha_composite(mountain_layer(mid, (65, 80, 67), 94, 2.4))

    near = [
        (0, 534), (130, 496), (238, 514), (346, 476), (442, 500), (556, 466),
        (664, 494), (772, 462), (880, 490), (996, 464), (1108, 492), (1200, 478),
        (1200, 630), (0, 630),
    ]
    image.alpha_composite(mountain_layer(near, (39, 50, 40), 142, 1.2))

    # mist
    mist = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(mist)
    md.ellipse((170, 430, 850, 500), fill=(246, 238, 222, 120))
    md.ellipse((600, 484, 1190, 548), fill=(246, 238, 222, 92))
    mist = mist.filter(ImageFilter.GaussianBlur(18))
    image.alpha_composite(mist)

    # pine branch
    branch = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_branch(ImageDraw.Draw(branch))
    image.alpha_composite(branch)

    # text
    draw = ImageDraw.Draw(image)
    title_font = ImageFont.truetype(FONT_KAI, 154)
    x = 92
    for char in "松间月":
        draw.text((x, 226), char, font=title_font, fill=INK)
        x += 162

    sub_font = ImageFont.truetype(FONT_KAI, 42)
    letter_spaced(draw, (100, 418), "纸上清欢", sub_font, INK_SOFT, 10)

    en_font = ImageFont.truetype(FONT_HEI, 16)
    letter_spaced(draw, (102, 500), "PINE  &  MOON", en_font, (238, 229, 210), 4)

    body_font = ImageFont.truetype(FONT_SONG, 22)
    letter_spaced(draw, (102, 538), "于松风与月色之间，记一点人间清欢", body_font, (242, 233, 214), 1)

    # seal
    seal = Image.new("RGBA", (78, 78), (0, 0, 0, 0))
    sd = ImageDraw.Draw(seal)
    sd.rectangle((2, 2, 76, 76), fill=(156, 59, 46, 232))
    sd.rectangle((9, 9, 69, 69), outline=(247, 241, 228, 220), width=2)
    seal_font = ImageFont.truetype(FONT_KAI, 43)
    sd.text((39, 39), "松", font=seal_font, fill=(248, 241, 228, 245), anchor="mm")
    image.alpha_composite(seal, (1012, 486))

    # thin frame
    draw.rectangle((28, 28, W - 29, H - 29), outline=(65, 58, 46, 70), width=2)

    add_paper_grain(image)
    image.convert("RGB").save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
