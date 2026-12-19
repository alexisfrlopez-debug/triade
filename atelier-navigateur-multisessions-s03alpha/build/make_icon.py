#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genere l'icone Triade (triade de cercles) : build/icon.ico multi-tailles.

Usage : python3 make_icon.py
Produit icon.ico (16 a 256 px) a cote du script, plus un apercu PNG 256 px.
"""

from PIL import Image, ImageDraw

CANVAS = 1024
BG_TOP = (19, 27, 40)      # #131b28
BG_BOTTOM = (13, 20, 32)   # #0d1420
BORDER = (42, 50, 62)      # #2a323e
CIRCLES = [
    ((512, 385), (79, 140, 255, 205)),  # bleu   #4f8cff
    ((417, 640), (255, 159, 67, 205)),  # orange #ff9f43
    ((607, 640), (55, 201, 120, 205)),  # vert   #37c978
]
RADIUS = 230


def build_image():
    img = Image.new('RGBA', (CANVAS, CANVAS), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # fond : carre arrondi en degrade vertical discret
    pad = 24
    corner = 200
    grad = Image.new('RGBA', (CANVAS, CANVAS))
    gdraw = ImageDraw.Draw(grad)
    for y in range(CANVAS):
        t = y / CANVAS
        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)
        gdraw.line([(0, y), (CANVAS, y)], fill=(r, g, b, 255))
    mask = Image.new('L', (CANVAS, CANVAS), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.rounded_rectangle([pad, pad, CANVAS - pad, CANVAS - pad], radius=corner, fill=255)
    img.paste(grad, (0, 0), mask)

    # liseré discret
    draw.rounded_rectangle(
        [pad, pad, CANVAS - pad, CANVAS - pad],
        radius=corner, outline=BORDER + (255,), width=10
    )

    # triade de cercles (memes couleurs que les sessions de l'application)
    overlay = Image.new('RGBA', (CANVAS, CANVAS), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    for (cx, cy), color in CIRCLES:
        odraw.ellipse([cx - RADIUS, cy - RADIUS, cx + RADIUS, cy + RADIUS], fill=color)
    img = Image.alpha_composite(img, overlay)

    # contour blanc tres discret au centre pour le relief
    d2 = ImageDraw.Draw(img)
    for (cx, cy), _ in CIRCLES:
        d2.ellipse(
            [cx - RADIUS, cy - RADIUS, cx + RADIUS, cy + RADIUS],
            outline=(255, 255, 255, 46), width=8
        )

    return img


def main():
    big = build_image()
    icon256 = big.resize((256, 256), Image.LANCZOS)
    icon256.save('icon.ico', sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    icon256.save('icon_preview.png')
    print('icon.ico + icon_preview.png generes (256 px, 7 tailles embarquees)')


if __name__ == '__main__':
    main()
