"""TTM: wykrywa wypalone polskie napisy (dolny pas) przez porównanie z oryginalnym filmem.

Użycie: python tools/movies/ttmsegs.py <gra> <film> [od_s]
  <gra>   folder gry (oryginał: <gra>/movies/thief-ttm/<film>.webm)
  <film>  np. b21; polska wersja: work/ttm-filmy/<film>.webm
  od_s    pomiń początek (plansze pełnoekranowe, czasy bierzemy z <film>_de.srt)
Wynik: work/movies/ttm/<film>/segs.txt (nr, start, koniec) + subsNN.png do odczytu.
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

FPS = 10
W, Y0, Y1 = 960, 420, 540          # pas napisów po skalowaniu 1920x1080 -> 960x540


def frames(path):
    cmd = ['ffmpeg', '-v', 'error', '-i', path, '-vf',
           f'fps={FPS},scale={W}:540,crop={W}:{Y1 - Y0}:0:{Y0}',
           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, Y1 - Y0, W, 3)


game, name = sys.argv[1], sys.argv[2]
skip = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
out = f'work/movies/ttm/{name}'
os.makedirs(out, exist_ok=True)
pl = frames(f'work/ttm-filmy/{name}.webm')
en = frames(f'{game}/movies/thief-ttm/{name}.webm')
n = min(len(pl), len(en))
pl, en = pl[:n], en[:n]
# napis: jasne piksele, których nie ma w oryginale
diff = (np.abs(pl.astype(np.int16) - en.astype(np.int16)).max(axis=3) > 60) & (pl.min(axis=3) > 150)
cnt = diff.sum(axis=(1, 2))
segs, cur = [], None
for i in range(n):
    on = cnt[i] > 150 and i / FPS >= skip
    if on and cur is None:
        cur = [i, i]
    elif on:
        d = np.logical_xor(diff[i], diff[i - 1]).sum()
        if d > 0.5 * max(cnt[i], cnt[i - 1]):      # zmiana treści napisu
            segs.append(cur)
            cur = [i, i]
        else:
            cur[1] = i
    elif cur is not None:
        segs.append(cur)
        cur = None
if cur:
    segs.append(cur)
segs = [s for s in segs if s[1] - s[0] >= 3]
rows = []
with open(f'{out}/segs.txt', 'w', encoding='utf-8') as f:
    for k, (a, b) in enumerate(segs, 1):
        f.write(f'{k:02d}\t{a / FPS:.2f}\t{(b + 1) / FPS:.2f}\n')
        im = Image.fromarray(pl[(a + b) // 2])
        c = Image.new('RGB', (W, im.height + 14))
        c.paste(im, (0, 14))
        ImageDraw.Draw(c).text((4, 1), f'{k:02d}  {a / FPS:.1f}-{(b + 1) / FPS:.1f}s', fill=(255, 255, 0))
        rows.append(c)
for k in range(0, len(rows), 8):
    g = rows[k:k + 8]
    s = Image.new('RGB', (W, sum(r.height for r in g)))
    y = 0
    for r in g:
        s.paste(r, (0, y))
        y += r.height
    s.save(f'{out}/subs{k // 8 + 1:02d}.png')
print(name, 'segmenty:', len(segs), 'klatek:', n)
