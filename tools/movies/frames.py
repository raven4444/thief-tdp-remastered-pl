"""Klatki z filmów Antologii w środku każdego wpisu _de.srt -> arkusze do odczytu."""
import os, re, subprocess, sys
from PIL import Image, ImageDraw
A = 'E:/projekty/thief-remaster-spolszczenie/movies'
G = 'C:/Program Files (x86)/Steam/steamapps/common/Thief The Dark Project Remastered/movies'
def ts(s):
    h, m, r = s.split(':'); sec, ms = r.split(',')
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000
def entries(p):
    t = open(p, encoding='utf-8-sig').read().replace('\r', '')
    out = []
    for b in re.split(r'\n\s*\n', t.strip()):
        l = b.split('\n')
        if len(l) >= 2 and '-->' in l[1]:
            a, z = l[1].split(' --> ')
            out.append((ts(a), ts(z), ' '.join(l[2:])))
    return out
def avi(name):
    for f in os.listdir(A):
        if f.lower() == name.lower() + '.avi':
            return os.path.join(A, f)
name = sys.argv[1]; out = f'work/movies/{name}'; os.makedirs(out, exist_ok=True)
E = entries(f'{G}/{name}_de.srt')
tiles = []
for i, (a, z, de) in enumerate(E, 1):
    t = (a + z) / 2; f = f'{out}/{i:02d}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', avi(name), '-frames:v', '1', f], check=True)
    im = Image.open(f).convert('RGB')
    c = Image.new('RGB', (im.width, im.height + 16), (0, 0, 0)); c.paste(im, (0, 16))
    ImageDraw.Draw(c).text((4, 2), f'{i:02d}  {t:.2f}s', fill=(255, 255, 0)); tiles.append(c)
for k in range(0, len(tiles), 4):
    g = tiles[k:k + 4]; W = g[0].width; H = g[0].height
    s = Image.new('RGB', (W * 2, H * 2), (30, 30, 30))
    for j, c in enumerate(g): s.paste(c, ((j % 2) * W, (j // 2) * H))
    s.save(f'{out}/sheet{k // 4 + 1:02d}.png')
print(name, len(E), 'wpisów')
