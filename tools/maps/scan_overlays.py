"""Szuka napisów występujących tylko na nakładkach pomieszczeń (nie na stronie).

Użycie: python scan_overlays.py <katalog_dds>

Dla każdej nakładki PnnnRxxx porównuje ciemne piksele z odpowiadającym
miejscem strony. Wypisuje nakładki z dużą liczbą „nowych” ciemnych pikseli
(> 1000 to zwykle napis, np. „WHERE AM I?”, „Sub-Basement?”). Takie napisy
konfiguruje się w handmap.py z kluczem ov='PnnnRxxx'.
"""
import glob
import os
import struct
import sys

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from handmap import darkness  # noqa: E402


def main(d):
    for ra in sorted(glob.glob(os.path.join(d, 'P*RA.BIN'))):
        num = os.path.basename(ra)[1:4]
        pg = [f for f in os.listdir(d) if f.upper() == f'PAGE{num}.DDS'][0]
        dp = darkness(np.array(Image.open(os.path.join(d, pg)).convert('RGB'))) > 60
        pad = np.pad(dp, 10)
        r = open(ra, 'rb').read()
        for i in range(len(r) // 8):
            x1, y1, _, _ = [v * 4 for v in struct.unpack_from('<4H', r, i * 8)]
            name = f'P{num}R{i:03d}'
            o = np.array(Image.open(os.path.join(d, name + '.dds')).convert('RGB'))
            h, w = o.shape[:2]
            extra = (darkness(o) > 60) & ~pad[y1 + 10:y1 + 10 + h, x1 + 10:x1 + 10 + w]
            n = int(cv2.erode(extra.astype(np.uint8), np.ones((3, 3), np.uint8)).sum())
            if n > 300:
                print(name, n, '<- prawdopodobnie napis' if n > 1000 else '')


if __name__ == '__main__':
    main(sys.argv[1])
