"""Pomoc przy konfiguracji etykiet: siatka współrzędnych + wykryte skupiska liter.

Użycie: python inspect_page.py <PAGEnnn.dds> <wyjście.png>

Rysuje na stronie (w połowie rozdzielczości) siatkę co 50 px strony HD
(magenta co 100, podpisy co 200) i niebieskie, ponumerowane ramki
wykrytych skupisk liter; ramki wypisuje też na konsolę (współrzędne HD).
Ramki są tylko podpowiedzią — łapią też strzałki i krzyżyki.
"""
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

LUMW = np.array([0.299, 0.587, 0.114], np.float32)


def clusters(rgb):
    lum = rgb.astype(np.float32) @ LUMW
    bg = cv2.medianBlur(np.clip(lum, 0, 255).astype(np.uint8), 61).astype(np.float32)
    m = ((bg - lum) > 45).astype(np.uint8)
    H, W = m.shape
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    keep = np.zeros_like(m)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if 6 <= h <= 110 and w <= 140 and a >= 25 and 20 < x and x + w < W - 20 and 20 < y and y + h < H - 20:
            keep[lab == i] = 1
    grp = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 25)))
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(grp)
    boxes = []
    for i in range(1, n2):
        x, y, w, h, _ = st2[i]
        sub = keep[y:y + h, x:x + w] & (lab2[y:y + h, x:x + w] == i)
        if sub.sum() < 300:
            continue
        ys, xs = np.nonzero(sub)
        boxes.append((int(x + xs.min()), int(y + ys.min()), int(x + xs.max() + 1), int(y + ys.max() + 1)))
    return sorted(boxes, key=lambda b: (b[1] // 100, b[0]))


def main(src, out):
    im = Image.open(src).convert('RGB')
    W, H = im.size
    boxes = clusters(np.array(im))
    small = im.resize((W // 2, H // 2))
    d = ImageDraw.Draw(small)
    f = ImageFont.load_default()
    for x in range(0, W, 50):
        d.line([(x // 2, 0), (x // 2, H // 2)], fill=(255, 0, 255) if x % 100 == 0 else (0, 140, 255))
        if x % 200 == 0:
            d.text((x // 2 + 2, 2), str(x), font=f, fill=(255, 0, 255))
    for y in range(0, H, 50):
        d.line([(0, y // 2), (W // 2, y // 2)], fill=(255, 0, 255) if y % 100 == 0 else (0, 140, 255))
        if y % 200 == 0:
            d.text((2, y // 2 + 2), str(y), font=f, fill=(255, 0, 255))
    for k, b in enumerate(boxes):
        d.rectangle([v // 2 for v in b], outline=(0, 60, 255), width=2)
        d.text((b[0] // 2, b[1] // 2 - 12), str(k), font=f, fill=(0, 60, 255))
        print(k, b)
    small.save(out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
