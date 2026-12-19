#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genere l'icone Zeta (lettre Z + triade de cercles en herItage) : build/icon.ico multi-tailles.

Usage : python3 make_icon.py
Produit icon.ico (16 a 256 px) a cote du script, plus un apercu PNG 256 px.
La triade de cercles (Triade) demeure en petit au pied du Z : l'herItage nomme.
"""

from PIL import Image, ImageDraw, ImageFont

CANVAS = 1024
BG_TOP = (19, 27, 40)        # #131b28
BG_BOTTOM = (13, 20, 32)     # #0d1420
BORDER = (42, 50, 62)        # #2a323e
Z_COLOR = (79, 140, 255)     # #4f8cff (bleu session 1, accent de l'UI)
Z_SHADOW = (10, 16, 26)      # ombre du Z
CIRCLES = [
    ((128, 234), (79, 140, 255, 235)),   # bleu   #4f8cff
    ((94, 234), (255, 159, 67, 235)),   # orange #ff9f43
    ((162, 234), (55, 201, 120, 235)),   # vert   #37c978
]
RADIUS = 9


def build(size):
    """Rend l'icone a la taille demandee (dessin vectoriel redimensionne)."""
    scale = size / 256.0
    img = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Fond arrondi en degrade vertical
    for y in range(256):
        t = y / 255.0
        col = tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3)) + (255,)
        d.line([(0, y), (256, y)], fill=col)
    mask = Image.new('L', (256, 256), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 255, 255], radius=max(6, int(46 * scale)), fill=255)
    img.putalpha(mask)

    # Le Z (dessine en polygones pour rester net a toutes les tailles)
    z = Z_COLOR + (255,)
    sh = Z_SHADOW + (160,)
    # Le Z en un seul contour ferme : barre haute, diagonale, barre basse.
    d.polygon([(62, 40), (198, 40), (198, 66), (108, 180), (198, 180), (198, 210), (62, 210), (62, 184), (152, 70), (62, 70)], fill=z)
    # Ombre portee discrete sous la barre basse
    d.rectangle([64, 214, 196, 218], fill=sh)

    # Triade de cercles en petit (l'heritage Triade), bandeau bas
    for (cx, cy), col in CIRCLES:
        r = RADIUS
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)

    # Liseré interieur discret
    d.rounded_rectangle([3, 3, 252, 252], radius=max(6, int(44 * scale)), outline=BORDER + (255,), width=2)

    if size != 256:
        img = img.resize((size, size), Image.LANCZOS)
    return img


def main():
    sizes = [16, 24, 32, 48, 64, 128, 256]
    frames = [build(s) for s in sizes]
    frames[-1].save('icon.ico', format='ICO', sizes=[(s, s) for s in sizes], append_images=frames[:-1])
    frames[-1].save('icon_preview.png')
    print('icon.ico genere (' + ', '.join(str(s) for s in sizes) + ' px)')


if __name__ == '__main__':
    main()
