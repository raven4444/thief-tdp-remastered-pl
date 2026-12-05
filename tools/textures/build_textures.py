"""Polskie tekstury z napisami (znaki, tabliczki, etykiety) dla moda.

Baza = plik z remastera (thiefee.kpf nadpisuje thief.kpf). Ze starego
spolszczenia brany jest wyłącznie obszar napisu:
  - piksele, których kolor różni się od oryginału o więcej niż THRESHOLD,
  - przeniesione na paletę oryginału (najbliższy kolor),
reszta obrazka zostaje bajt w bajt z remastera.

Użycie:
  python tools/textures/build_textures.py <folder gry> <stare spolszczenie> <wyjście> [--preview plik.png]
np.
  python tools/textures/build_textures.py "C:/Program Files (x86)/Steam/steamapps/common/Thief The Dark Project Remastered" \
      E:/projekty/thief-remaster-spolszczenie/spolszczenie modfiles
"""
import argparse
import io
import os
import sys
import zipfile

from PIL import Image, ImageDraw

# ścieżka w archiwum gry (wielkość liter jak w thief.kpf)
# Tylko tekstury BEZ wersji HD w mods/thiefee.kpf. Te z HD (DDS w fam/_ND/...,
# obj/txt16/ND-*, obj/txt/ss*.dds) robi hdsign.py — podmiana samego PCX/GIF
# w modzie wyłącza materiał HD (gra pokazuje wtedy starą, niską jakość).
TEXTURES = [
    "obj/txt/TESTSSS.GIF",
    "obj/txt/wanted1.gif",
]

# suma |dR|+|dG|+|dB|; poniżej = ta sama treść (różnica tylko z palety)
THRESHOLD = 60


def load_original(game, path):
    """Najpierw thiefee.kpf (nadpisania remastera), potem thief.kpf."""
    for kpf in ("thiefee.kpf", "thief.kpf"):
        with zipfile.ZipFile(os.path.join(game, kpf)) as z:
            names = {n.lower(): n for n in z.namelist()}
            if path.lower() in names:
                return z.read(names[path.lower()]), kpf
    raise FileNotFoundError(path)


def find_case_insensitive(root, rel):
    cur = root
    for part in rel.split("/"):
        hit = [e for e in os.listdir(cur) if e.lower() == part.lower()]
        if not hit:
            raise FileNotFoundError(os.path.join(root, rel))
        cur = os.path.join(cur, hit[0])
    return cur


def nearest_index(rgb, pal):
    r, g, b = rgb
    best, bi = None, 0
    for i in range(len(pal) // 3):
        d = abs(pal[3 * i] - r) + abs(pal[3 * i + 1] - g) + abs(pal[3 * i + 2] - b)
        if best is None or d < best:
            best, bi = d, i
            if d == 0:
                break
    return bi


def build(orig_bytes, pl_path):
    orig = Image.open(io.BytesIO(orig_bytes))
    fmt = orig.format
    orig.load()
    pl = Image.open(pl_path)
    if orig.mode != "P" or orig.size != pl.size:
        raise ValueError(f"{pl_path}: tryb/rozmiar {orig.mode}{orig.size} vs {pl.mode}{pl.size}")
    pal = orig.getpalette()[:768]
    same_pal = pl.mode == "P" and pl.getpalette()[:768] == pal
    o_rgb = orig.convert("RGB").load()
    p_rgb = pl.convert("RGB").load()
    out = orig.copy()
    px = out.load()
    cache = {}
    changed = 0
    w, h = orig.size
    for y in range(h):
        for x in range(w):
            a, b = o_rgb[x, y], p_rgb[x, y]
            # ta sama paleta: każdy zmieniony piksel to edycja napisu (bez progu,
            # żeby nie zostały ślady angielskich liter); inna paleta: tylko wyraźne różnice
            if a != b if same_pal else sum(abs(a[i] - b[i]) for i in range(3)) > THRESHOLD:
                if b not in cache:
                    cache[b] = nearest_index(b, pal)
                px[x, y] = cache[b]
                changed += 1
    return orig, pl, out, fmt, changed


def save(img, fmt, orig_info, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if fmt == "PCX":
        img.save(dst, format="PCX")
    else:
        kw = {"optimize": False}
        if "transparency" in orig_info:
            kw["transparency"] = orig_info["transparency"]
        img.save(dst, format="GIF", **kw)
    # kontrola: indeksy i paleta po zapisie takie same jak w pamięci
    chk = Image.open(dst)
    if chk.convert("RGB").tobytes() != img.convert("RGB").tobytes():
        raise RuntimeError(f"zapis zmienił obraz: {dst}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("game")
    ap.add_argument("old_pl")
    ap.add_argument("out")
    ap.add_argument("--preview")
    a = ap.parse_args()

    rows = []
    for path in TEXTURES:
        data, kpf = load_original(a.game, path)
        orig, pl, out, fmt, changed = build(data, find_case_insensitive(a.old_pl, path))
        save(out, fmt, orig.info, os.path.join(a.out, *path.split("/")))
        print(f"{path:32} {kpf:12} {orig.size[0]}x{orig.size[1]} zmienione px: {changed}")
        if a.preview:
            s = 2 if max(orig.size) <= 128 else 1
            ims = [i.convert("RGB").resize((i.width * s, i.height * s), Image.NEAREST) for i in (orig, pl, out)]
            r = Image.new("RGB", (sum(i.width for i in ims) + 20, ims[0].height + 16), (40, 40, 40))
            xx = 0
            for i in ims:
                r.paste(i, (xx, 16))
                xx += i.width + 10
            ImageDraw.Draw(r).text((2, 2), f"{path}  remaster | stare PL | wynik", fill=(255, 255, 0))
            rows.append(r)
    if a.preview and rows:
        W = max(r.width for r in rows)
        H = sum(r.height + 6 for r in rows)
        sheet = Image.new("RGB", (W, H), (20, 20, 20))
        y = 0
        for r in rows:
            sheet.paste(r, (0, y))
            y += r.height + 6
        sheet.save(a.preview)
        print("podgląd:", a.preview)


if __name__ == "__main__":
    sys.exit(main())
