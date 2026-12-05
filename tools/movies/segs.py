"""Wykrywa wypalone napisy (dolny pas) w filmie Antologii: przedziały czasu + klatki do odczytu."""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
A = 'E:/projekty/thief-remaster-spolszczenie/movies'
FPS = 10
Y0, Y1 = 330, 480            # dolny pas z napisami (640x480)
def avi(name):
    for f in os.listdir(A):
        if f.lower() == name.lower() + '.avi':
            return os.path.join(A, f)
name = sys.argv[1]; out = f'work/movies/{name}'; os.makedirs(out, exist_ok=True)
cmd = ['ffmpeg', '-v', 'error', '-i', avi(name), '-vf', f'fps={FPS},crop=640:{Y1-Y0}:0:{Y0}',
       '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
raw = subprocess.run(cmd, capture_output=True, check=True).stdout
H = Y1 - Y0; fr = np.frombuffer(raw, np.uint8).reshape(-1, H, 640, 3)
# napis: bardzo jasne piksele z ciemną obwódką (tekst biały na czarnym konturze)
import cv2
# litera = jasny piksel w odległości <= 2 px od ciemnego konturu (odporne na jasne tło)
k = np.ones((5, 5), np.uint8)
white = np.zeros(fr.shape[:3], bool)
for i in range(len(fr)):
    w = fr[i].min(axis=2) > 185
    d = cv2.dilate((fr[i].max(axis=2) < 70).astype(np.uint8), k) > 0
    white[i] = w & d
cnt = white.sum(axis=(1, 2))
segs = []; cur = None
for i in range(len(fr)):
    on = cnt[i] > 120
    if on and cur is None:
        cur = [i, i]
    elif on:
        # zmiana treści: duża różnica masek względem początku segmentu
        ref = white[cur[0] + (cur[1] - cur[0]) // 2]
        d = np.logical_xor(white[i], white[i - 1]).sum()
        if d > 0.5 * max(cnt[i], cnt[i - 1]):
            segs.append(cur); cur = [i, i]
        else:
            cur[1] = i
    elif cur is not None:
        segs.append(cur); cur = None
if cur: segs.append(cur)
segs = [s for s in segs if s[1] - s[0] >= 3]      # odrzuć mignięcia < 0,4 s
def t(i): return i / FPS
rows = []
with open(f'{out}/segs.txt', 'w', encoding='utf-8') as f:
    for k, (a, b) in enumerate(segs, 1):
        mid = (a + b) // 2
        f.write(f'{k:02d}\t{t(a):.2f}\t{t(b + 1):.2f}\n')
        im = Image.fromarray(fr[mid]).resize((640, H))
        c = Image.new('RGB', (640, H + 14)); c.paste(im, (0, 14))
        ImageDraw.Draw(c).text((4, 1), f'{k:02d}  {t(a):.1f}-{t(b + 1):.1f}s', fill=(255, 255, 0)); rows.append(c)
for k in range(0, len(rows), 8):
    g = rows[k:k + 8]; s = Image.new('RGB', (640, sum(r.height for r in g)))
    y = 0
    for r in g: s.paste(r, (0, y)); y += r.height
    s.save(f'{out}/subs{k // 8 + 1:02d}.png')
print(name, 'segmenty:', len(segs), 'klatek:', len(fr))
