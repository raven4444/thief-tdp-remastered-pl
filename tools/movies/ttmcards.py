"""TTM: klatki plansz z polskiego filmu w środkach wpisów <film>_de.srt (do odczytu).

Użycie: python tools/movies/ttmcards.py <gra> <film> <do_s>
Wynik: work/movies/ttm/<film>/cards.png + cards.txt (nr, start, koniec z de).
"""
import os, re, subprocess, sys
from PIL import Image, ImageDraw

game, name, until = sys.argv[1], sys.argv[2], float(sys.argv[3])
out = f'work/movies/ttm/{name}'
os.makedirs(out, exist_ok=True)
srt = open(f'{game}/movies/thief-ttm/{name}_de.srt', encoding='utf-8-sig').read()
ts = [(int(a) * 3600 + int(b) * 60 + int(c) + int(d) / 1000, int(e) * 3600 + int(f) * 60 + int(g) + int(h) / 1000)
      for a, b, c, d, e, f, g, h in re.findall(r'(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)', srt)]
ts = [t for t in ts if t[0] < until]
tiles = []
with open(f'{out}/cards.txt', 'w', encoding='utf-8') as fo:
    for k, (s, e) in enumerate(ts, 1):
        fo.write(f'{k:02d}\t{s:.2f}\t{e:.2f}\n')
        for j, t in enumerate((s + (e - s) * 0.3, s + (e - s) * 0.8)):
            p = f'{out}/card{k:02d}_{j}.png'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', f'work/ttm-filmy/{name}.webm',
                            '-frames:v', '1', '-vf', 'scale=640:360', p], check=True)
            im = Image.open(p)
            ImageDraw.Draw(im).text((4, 2), f'{k:02d} {s:.1f}-{e:.1f}s @{t:.1f}', fill=(255, 255, 0))
            tiles.append(im)
            os.remove(p)
cols = 2
sheet = Image.new('RGB', (640 * cols, 360 * ((len(tiles) + 1) // cols)))
for i, im in enumerate(tiles):
    sheet.paste(im, ((i % cols) * 640, (i // cols) * 360))
sheet.save(f'{out}/cards.png')
print(name, 'plansze:', len(ts))
