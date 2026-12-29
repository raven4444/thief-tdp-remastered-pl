"""Spolszczanie tekstur HD z napisami (mods/thiefee.kpf, DDS BC7).

Dla każdej tekstury z SIGNS:
  1. zamazuje angielski napis w podanych prostokątach (inpaint + faktura z „dawcy”),
  2. rysuje polski tekst (grawerunek: ciemne litery + jasna krawędź z prawej/dołu).

Wejście: PNG zdekodowane z DDS (texconv -ft png) w <src>.
Wyjście: PNG o tej samej nazwie w <dst> (potem encode -> DDS BC7).

Użycie:
  python tools/textures/hdsign.py <src> <dst> [nazwa ...] [--debug] [--install <folder gry> <texconv.exe>]
--install koduje wynik do BC7 w modfiles/<ścieżka jak w thiefee> i kopiuje .mtl/.inc.
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WINFONTS = "C:/Windows/Fonts/"
SS = 4  # supersampling przy renderze tekstu
MIN_SX = 0.88  # najmocniejsze dopuszczalne zwężenie liter

# znaki składane z litery bazowej + diakrytyku (gdy font ich nie ma)
COMPOSE = {
    "Ą": ("A", "˛", "ogonek"), "Ę": ("E", "˛", "ogonek"),
    "Ń": ("N", "´", "acute"), "Ś": ("S", "´", "acute"), "Ź": ("Z", "´", "acute"),
    "Ć": ("C", "´", "acute"), "Ó": ("O", "´", "acute"), "Ż": ("Z", "˙", "dot"),
}

ENGRAVED = {
    "font": "PERTIBD.TTF",
    "fill": (16, 13, 13),
    "fill_alpha": 1.0,
    "bold": 0.6,             # pogrubienie maski (px)
    "hl": (175, 140, 130),   # jasna krawędź (światło z lewej-góry odbite w rowku)
    "hl_alpha": 0.8,
    "hl_off": (1.5, 1.5),
    "dark_thr": 45,          # lum < thr = piksel angielskiej litery
    "grow": 3,               # poszerzenie maski zamazywania (krawędzie/odblask)
}

# box = (x0, y0, x1, y1) obszaru angielskiego tekstu w pikselach tekstury HD.
# Polski tekst centrowany w box; lines = wiersze; size = wysokość wersalika w px.
SIGNS = {
    "MSIGN01": {
        "style": ENGRAVED,
        "donor": ("MSIGN04", (30, 200, 320, 330)),
        "labels": [
            {"box": (50, 50, 302, 98), "lines": ["FABRYKA"], "size": 34},
            {"box": (360, 55, 480, 118), "fit": (356, 55, 486, 118), "lines": ["POZIOM", "1"], "size": 22},
            {"box": (50, 222, 302, 268), "lines": ["FABRYKA"], "size": 34},
            {"box": (360, 212, 480, 284), "fit": (356, 212, 486, 284), "lines": ["POZIOM", "2"], "size": 22},
            {"box": (36, 372, 212, 418), "fit": (30, 372, 220, 418), "lines": ["KOPALNIA"], "size": 30},
            {"box": (268, 372, 474, 418), "fit": (262, 372, 480, 418), "lines": ["WIĘZIENIE"], "size": 30},
        ],
    },
}

def cell_block(y_cell, y_block, x0=44):
    """Panel CELL/BLOCK -> BLOK (jeden wiersz; cyfra obok zostaje z oryginału)."""
    return [{"box": (x0 - 4, y_cell - 4, 232, y_block + 40), "align": "left", "lines": ["BLOK"], "size": 42,
             "fit": (x0, y_cell - 4, 236, y_block + 40)}]


SIGNS["MSIGN02"] = {"style": ENGRAVED, "donor": ("MSIGN04", (30, 200, 320, 330)),
                    "labels": cell_block(36, 84) + cell_block(173, 220) + cell_block(306, 355)}
SIGNS["MSIGN03"] = {"style": ENGRAVED, "donor": ("MSIGN04", (30, 200, 320, 330)),
                    "labels": cell_block(35, 83)}

SIGNS["MSIGN04"] = {
    "style": ENGRAVED,
    "donor": ("MSIGN04", (30, 200, 320, 330)),
    "labels": [
        {"box": (36, 52, 314, 100), "lines": ["KOSZARY"], "size": 34},
        {"box": (360, 55, 480, 118), "fit": (356, 55, 486, 118), "lines": ["POZIOM", "1"], "size": 22},
        {"box": (360, 212, 480, 284), "fit": (356, 212, 486, 284), "lines": ["POZIOM", "2"], "size": 22},
        {"box": (36, 372, 212, 418), "fit": (30, 372, 220, 418), "lines": ["KOPALNIA"], "size": 30},
        {"box": (268, 372, 474, 418), "fit": (262, 372, 480, 418), "lines": ["WIĘZIENIE"], "size": 30},
    ],
}

# ścieżka DDS w mods/thiefee.kpf (bez .dds) + pliki materiału kopiowane do moda
# (bez kopii .mtl/.inc w naszym modzie gra nie bierze naszego DDS)
# Rodzina fam/mine ma podfolder języka: silnik szuka fam/mine/<język>/ (g_language "pl"),
# potem ENGLISH. Nasze pliki idą do pl/ -> polskie znaki tylko przy języku polskim.
# extra: (plik w thiefee.kpf, ścieżka w modzie, podmiana tekstu w pliku)
def _mine(n):
    sub = ("/ENGLISH/", "/pl/")
    return {"dds": f"fam/_ND/mine/pl/{n}",
            "extra": [(f"fam/mine/ENGLISH/{n}.mtl", f"fam/mine/pl/{n}.mtl", sub),
                      (f"fam/_ND/mine/ENGLISH/{n}.inc", f"fam/_ND/mine/pl/{n}.inc", sub)]}


INSTALL = {n: _mine(n) for n in ("MSIGN01", "MSIGN02", "MSIGN03", "MSIGN04")}
for _n in ("ssAUL", "ssCAT", "ssMAR", "ssper", "ssRUB"):
    INSTALL[_n] = {"dds": f"obj/txt/{_n}", "extra": [f"obj/txt/{_n}.mtl"]}
    INSTALL[_n + "_s"] = {"dds": f"obj/txt/{_n}_s", "extra": []}
for _n in ("ND-drain", "ND-elecbox", "ND-jarflour", "ND-jarsalt", "ND-jarsugar", "ND-PLAYBILL",
           "ND-swcharc", "ND-swchup"):
    INSTALL[_n] = {"dds": f"obj/txt16/{_n}", "extra": []}  # obiekty: bez .mtl
INSTALL["opsign"] = {"dds": "fam/_ND/Opera/opsign",
                     "extra": ["fam/Opera/opsign.mtl", "fam/_ND/Opera/opsign.inc"]}
INSTALL["keepmap"] = {"dds": "books/keepmap/pl/Book",
                      "extra": [("books/keepmap/english/Book.mtl", "books/keepmap/pl/Book.mtl", None)]}


def install(names, pl_dir, game, texconv, mod="modfiles"):
    import subprocess
    import tempfile
    import zipfile
    z = zipfile.ZipFile(os.path.join(game, "mods", "thiefee.kpf"))
    for n in names:
        cfg = INSTALL[n]
        out_dir = os.path.join(mod, *cfg["dds"].split("/")[:-1])
        os.makedirs(out_dir, exist_ok=True)
        stem = cfg["dds"].split("/")[-1]
        with tempfile.TemporaryDirectory() as td:
            src = os.path.join(td, stem + ".png")
            Image.open(os.path.join(pl_dir, n + ".png")).save(src)
            subprocess.run([texconv, "-nologo", "-y", "-f", "BC7_UNORM", "-m", "0", "-o", out_dir, src],
                           check=True, stdout=subprocess.DEVNULL)
        for f in cfg["extra"]:
            src_f, dst_f, sub = (f, f, None) if isinstance(f, str) else f
            data = z.read(src_f)
            if sub:
                data = data.replace(sub[0].encode(), sub[1].encode())
            dst = os.path.join(mod, *dst_f.split("/"))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "wb") as fh:
                fh.write(data)
        print("zainstalowano", n, "->", cfg["dds"] + ".dds")

GOLD = {
    "kind": "gold",
    "erase": "gold",
    "font": "HARNGTON.TTF",
    "grow": 13,
    "close": 25,
    "hp_sigma": 10,
    "bold": 1.5,
    "gold_lo": (120, 90, 20),
    "gold_hi": (245, 222, 80),
    "shadow": (6, 8, 4.0, 0.75),  # dx, dy, rozmycie, siła cienia
}


def gold(rgb, m, style):
    """Złote, wypukłe litery z cieniem (napis na Operze)."""
    m = embolden(m, style.get("bold", 0))
    dx, dy, blur, k = style["shadow"]
    sh = cv2.GaussianBlur(shift(m, dx, dy), (0, 0), blur)[..., None] * k
    out = rgb * (1 - sh)
    # wysokość -> oświetlenie z lewej-góry
    h = cv2.GaussianBlur(m, (0, 0), 2.2)
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)
    light = np.clip(0.55 - 1.6 * (gx + gy), 0, 1)
    rng = np.random.default_rng(7)
    noise = cv2.GaussianBlur(rng.normal(0, 1, m.shape).astype(np.float32), (0, 0), 1.0) * 0.12
    t = np.clip(light + noise, 0, 1)[..., None]
    lo, hi = np.array(style["gold_lo"], np.float32), np.array(style["gold_hi"], np.float32)
    col = lo * (1 - t) + hi * t
    a = m[..., None]
    return np.clip(out * (1 - a) + col * a, 0, 255)


SIGNS["opsign"] = {
    "style": GOLD,
    "donor": ("opsign", (915, 30, 1012, 230)),
    "labels": [{"box": (96, 36, 910, 230), "fit": (70, 40, 954, 225), "lines": ["kasa biletowa"],
                "size": 108, "cap_char": "k"}],
}

def paint(rgb, m, style):
    """Farba na blasze (tabliczki ulic): kolor + ziarno + lekko ciemniejszy brzeg."""
    m = embolden(m, style.get("bold", 0))
    edge = np.clip(embolden(m, 1.2) - m, 0, 1)[..., None] * style.get("edge", 0.35)
    out = rgb * (1 - edge)
    rng = np.random.default_rng(11)
    n = cv2.GaussianBlur(rng.normal(0, 1, m.shape).astype(np.float32), (0, 0), 0.7)
    n = n / (n.std() + 1e-6)
    col = np.array(style["color"], np.float32) + n[..., None] * np.array(style["grain"], np.float32)
    a = m[..., None]
    return np.clip(out * (1 - a) + col * a, 0, 255)


PAINT = {"kind": "paint", "erase": "paint", "font": "SCHLBKB.TTF", "grow": 3, "close": 5,
         "color": (160, 126, 115), "grain": (17, 15, 15), "edge": 0.35, "bold": 0.9}
PAINT_S = {"kind": "paint", "erase": "bright", "bright_thr": 150, "font": "SCHLBKB.TTF", "grow": 3,
           "close": 5, "color": (190, 179, 168), "grain": (8, 9, 10), "edge": 0.2, "bold": 0.9}

STREETS = {"ssAUL": "UL. STARODALA", "ssCAT": "UL. KATEDRALNA", "ssMAR": "UL. TARGOWA",
           "ssper": "UL. DE PERRINA", "ssRUB": "UL. RUBINA"}
for _n, _t in STREETS.items():
    _lab = [{"box": (40, 30, 475, 99), "fit": (44, 30, 470, 99), "lines": [_t], "size": 49}]
    SIGNS[_n] = {"style": PAINT, "donor": ("ssRUB", (380, 34, 472, 96)), "labels": _lab}
    SIGNS[_n + "_s"] = {"style": PAINT_S, "donor": ("ssRUB_s", (380, 34, 472, 96)), "labels": _lab}

ENGRAVED_METAL = dict(ENGRAVED, font="timesbd.ttf", fill=(22, 17, 16), hl=(150, 135, 130), hl_alpha=0.35,
                      dark_thr=48, bold=0.3)

SIGNS["ND-elecbox"] = {
    "style": ENGRAVED_METAL,
    "donor": ("ND-elecbox", (362, 150, 420, 198)),
    "labels": [
        {"box": (286, 102, 410, 146), "fit": (268, 102, 434, 146), "lines": ["WYSOKIE"], "size": 33, "min_sx": 0.7},
        {"box": (262, 202, 434, 247), "fit": (262, 202, 436, 247), "lines": ["NAPIĘCIE"], "size": 35, "min_sx": 0.7},
    ],
}
def outline(rgb, m, style):
    """Litery odlewane w płycie (kratka KANAŁ): ciemny kontur, wnętrze w kolorze płyty."""
    w = style.get("ring", 1.5)
    outer = embolden(m, w)
    inner = 1 - embolden(1 - m, w * 0.6)
    ring = np.clip(outer - inner, 0, 1)
    dx, dy = style.get("hl_off", (1.5, 1.5))
    hl = np.clip(inner - shift(inner, dx, dy), 0, 1) * style.get("hl_alpha", 0.3)
    out = rgb * (1 - hl[..., None]) + np.array(style["hl"], np.float32) * hl[..., None]
    out = out * (1 - inner[..., None] * style.get("face_dark", 0.0))
    a = ring[..., None] * style.get("ring_alpha", 0.9)
    return np.clip(out * (1 - a) + np.array(style["fill"], np.float32) * a, 0, 255)


SIGNS["ND-drain"] = {
    "style": {"kind": "outline", "font": "arialbd.ttf", "dark_thr": 45, "grow": 2, "close": 9,
              "fill": (20, 18, 12), "hl": (150, 140, 110), "hl_alpha": 0.35, "ring": 2.0,
              "face_dark": 0.22},
    "donor": ("ND-drain", (172, 218, 186, 266)),
    "labels": [{"box": (186, 223, 337, 263), "fit": (190, 223, 333, 263), "lines": ["KANAŁ"], "size": 34}],
}

SWITCH = dict(ENGRAVED_METAL, font="verdanab.ttf", dark_thr=40, grow=2, hl_alpha=0.15, bold=0.8,
              fill=(12, 10, 11))
# pole „fit” dla obróconego tekstu: (x0, y0, x1, y1) – szerokość linii porównywana z wysokością pola
SIGNS["ND-swchup"] = {
    "style": SWITCH,
    "donor": ("ND-swchup", (160, 340, 240, 420)),
    "labels": [
        {"box": (100, 333, 148, 410), "fit": (0, 0, 80, 1), "lines": ["wł."], "size": 30, "cap_char": "x", "angle": 90, "min_sx": 0.8},
        {"box": (260, 322, 312, 420), "fit": (0, 0, 100, 1), "lines": ["wył."], "size": 30, "cap_char": "x", "angle": 90, "min_sx": 0.8},
    ],
}
SIGNS["ND-swcharc"] = {
    "style": SWITCH,
    "donor": ("ND-swcharc", (100, 360, 160, 440)),
    "labels": [
        {"box": (54, 303, 88, 361), "fit": (0, 0, 60, 1), "lines": ["wł."], "size": 22, "cap_char": "x", "angle": 90, "min_sx": 0.8},
        {"box": (180, 373, 220, 445), "fit": (0, 0, 72, 1), "lines": ["wył."], "size": 22, "cap_char": "x", "angle": 90, "min_sx": 0.8},
    ],
}

JAR = dict(ENGRAVED_METAL, font="times.ttf", dark_thr=32, grow=2, fill=(15, 15, 18), hl=(120, 120, 135),
           hl_alpha=0.3, hl_off=(1.0, 1.0), bold=0.5)
for _n, _t in (("ND-jarflour", "MĄKA"), ("ND-jarsalt", "SÓL"), ("ND-jarsugar", "CUKIER")):
    SIGNS[_n] = {"style": JAR, "donor": (_n, (66, 190, 102, 268)),
                 "labels": [{"box": (72, 280, 96, 358), "fit": (0, 0, 84, 1), "lines": [_t], "size": 14.5,
                             "angle": -90}]}

SIGNS["ND-PLAYBILL"] = {
    "style": {"kind": "paint", "erase": "dark", "dark_thr": 118, "font": "GARA.TTF", "grow": 2, "close": 3,
              "hp_sigma": 4, "color": (74, 64, 40), "grain": (6, 6, 5), "edge": 0.0, "bold": 0.7},
    "donor": ("ND-PLAYBILL", (40, 380, 76, 436)),
    "labels": [{"box": (78, 376, 262, 436), "fit": (102, 376, 250, 436), "lines": ["ZŁODZIEJ", "I JEGO ŻONA"],
                "size": 15, "lead": 1.85}],
}

# Mapa talizmanów z misji 15 (books/keepmap, 1280x960): grawerowane mosiężne tabliczki.
# Nazwy: tytuł jak w tekście księgi („położenie Talizmanów”), High/Down Towne = Górne/Dolne Miasto (para, jak w starym pakiecie).
KEEPMAP = dict(ENGRAVED, erase="box", grow=1, hp_sigma=3, bold=0.4,
               fill=(14, 11, 8), hl=(150, 120, 70), hl_alpha=0.7, hl_off=(1.0, 1.2))
SIGNS["keepmap"] = {
    "style": KEEPMAP,
    "donor": ("keepmap", (424, 507, 449, 545)),
    "labels": [
        {"box": (442, 106, 846, 136), "fit": (446, 106, 842, 136), "lines": ["POŁOŻENIE TALIZMANÓW"], "size": 20},
        {"box": (287, 314, 376, 361), "fit": (286, 314, 377, 361), "lines": ["GÓRNE", "MIASTO"], "size": 14,
         "lead": 1.75},
        {"box": (722, 258, 832, 303), "fit": (714, 258, 838, 303), "lines": ["STARA", "DZIELNICA"], "size": 14,
         "lead": 1.75},
        {"box": (449, 512, 552, 559), "lines": ["NOWY", "TARG"], "size": 14, "lead": 1.75},
        {"box": (834, 572, 921, 618), "fit": (823, 572, 933, 618), "lines": ["DOLNE", "MIASTO"], "size": 14,
         "lead": 1.75},
    ],
}


def lum(a):
    return a[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)


class Font:
    def __init__(self, name, px, ref="H"):
        self.path = WINFONTS + name
        # dopasuj rozmiar tak, by wersalik „H” miał px pikseli (w supersamplingu)
        size = px * SS
        for _ in range(4):
            f = ImageFont.truetype(self.path, size)
            b = f.getbbox(ref)
            size = max(4, round(size * px * SS / (b[3] - b[1])))
        self.f = ImageFont.truetype(self.path, size)
        from fontTools.ttLib import TTFont
        self.cmap = TTFont(self.path).getBestCmap()

    def has(self, ch):
        return ord(ch) in self.cmap

    def adv(self, ch):
        if not self.has(ch) and ch in COMPOSE:
            ch = COMPOSE[ch][0]
        return self.f.getlength(ch)

    def width(self, text):
        return sum(self.adv(c) for c in text)

    def ink_bbox(self, ch):
        """Bbox samego tuszu względem (x, linia bazowa). getbbox w niektórych fontach
        (np. PERTIBD „´”) sięga do linii bazowej, przez co znak trafiał poza obraz."""
        n = int(self.f.size * 3)
        im = Image.new("L", (n, n), 0)
        ImageDraw.Draw(im).text((n // 3, n * 2 // 3), ch, font=self.f, fill=255, anchor="ls")
        b = im.getbbox() or self.f.getbbox(ch, anchor="ls")
        return (b[0] - n // 3, b[1] - n * 2 // 3, b[2] - n // 3, b[3] - n * 2 // 3) if im.getbbox() else b

    def draw(self, d, x, base_y, text):
        """base_y = linia bazowa; rysuje biel (255) na masce L."""
        cap = self.f.getbbox("H")
        for ch in text:
            if self.has(ch) or ch not in COMPOSE:
                d.text((x, base_y), ch, font=self.f, fill=255, anchor="ls")
            else:
                base, mark, kind = COMPOSE[ch]
                d.text((x, base_y), base, font=self.f, fill=255, anchor="ls")
                bb = self.f.getbbox(base, anchor="ls")
                mb = self.ink_bbox(mark)
                mw, mh = mb[2] - mb[0], mb[3] - mb[1]
                if kind == "ogonek":
                    # przy prawej nóżce, pod linią bazową
                    mx = x + bb[2] - mw * 0.95 - mb[0]
                    my = base_y - mb[1] - mh * 0.15
                else:
                    cx = x + (bb[0] + bb[2]) / 2
                    if kind == "acute":
                        cx += mw * 0.12
                    mx = cx - mw / 2 - mb[0]
                    gap = (cap[3] - cap[1]) * 0.08
                    my = base_y + bb[1] - gap - mh - mb[1]
                d.text((mx, my), mark, font=self.f, fill=255, anchor="ls")
            x += self.adv(ch)


def text_mask(shape, label, style):
    """Maska (float 0..1) polskiego tekstu w rozdzielczości tekstury."""
    h, w = shape
    ref = label.get("cap_char", "H")
    font = Font(label.get("font", style["font"]), label["size"], ref)
    big = Image.new("L", (w * SS, h * SS), 0)
    # pole na tekst: "fit" (może być szersze niż obszar zamazywania), domyślnie box
    x0, y0, x1, y1 = label.get("fit", label["box"])
    lines = label["lines"]
    maxw = (x1 - x0) * SS
    # za szeroko: najpierw zwężenie liter (do MIN_SX), dopiero potem mniejszy font
    k = maxw / max(font.width(t) for t in lines)
    sx, size = 1.0, label["size"]
    min_sx = label.get("min_sx", MIN_SX)
    if k < 1:
        sx = max(k, min_sx)
        if k < min_sx:
            size = label["size"] * k / min_sx
            font = Font(label.get("font", style["font"]), size, ref)
            print(f"  {lines}: font {label['size']} -> {size:.1f}px, zwężenie {sx:.2f}")
        else:
            print(f"  {lines}: zwężenie {sx:.2f}")
    if label.get("angle"):
        # jeden wiersz, obrócony (np. 90 = czytany od dołu do góry), środek w środku pola
        t = lines[0]
        cap = size * SS
        pad = int(cap)
        line = Image.new("L", (int(font.width(t)) + 2 * pad, int(cap * 3)), 0)
        font.draw(ImageDraw.Draw(line), pad, cap * 2, t)
        if sx != 1.0:
            line = line.resize((max(1, round(line.width * sx)), line.height), Image.LANCZOS)
        bb = line.getbbox()
        line = line.crop(bb).rotate(label["angle"], expand=True, resample=Image.BICUBIC)
        bx0, by0, bx1, by1 = label["box"] if "center" not in label else (*label["center"], *label["center"])
        cx, cy = (bx0 + bx1) / 2 * SS, (by0 + by1) / 2 * SS
        big.paste(line, (round(cx - line.width / 2), round(cy - line.height / 2)), line)
        return np.asarray(big.resize((w, h), Image.LANCZOS), np.float32) / 255.0
    cap = size * SS
    lead = label["size"] * SS * label.get("lead", 1.45)
    total = cap + lead * (len(lines) - 1)
    top = ((y0 + y1) / 2) * SS - total / 2
    for i, t in enumerate(lines):
        tw = font.width(t)
        pad = int(cap)
        line = Image.new("L", (int(tw) + 2 * pad, int(cap * 3)), 0)
        font.draw(ImageDraw.Draw(line), pad, cap * 2, t)
        if sx != 1.0:
            line = line.resize((max(1, round(line.width * sx)), line.height), Image.LANCZOS)
        base = top + cap + i * lead
        if label.get("align") == "left":
            px = x0 * SS - pad * sx
        else:
            px = ((x0 + x1) / 2) * SS - line.width / 2
        big.paste(line, (round(px), round(base - cap * 2)), line)
    small = big.resize((w, h), Image.LANCZOS)
    return np.asarray(small, np.float32) / 255.0


def erase(rgb, boxes, style, donor_rgb):
    h, w = rgb.shape[:2]
    L = lum(rgb)
    hole = np.zeros((h, w), np.uint8)
    for (x0, y0, x1, y1) in boxes:
        if style.get("erase") == "paint":
            c = rgb[y0:y1, x0:x1, :3].astype(np.int32)
            sub = ((c[..., 0] > c[..., 1] + 15) & (c[..., 0] > 80)).astype(np.uint8)
        elif style.get("erase") == "bright":
            sub = (L[y0:y1, x0:x1] > style["bright_thr"]).astype(np.uint8)
        elif style.get("erase") == "box":
            # cały prostokąt (grawer ma jasne krawędzie, których próg jasności nie łapie)
            sub = np.ones((y1 - y0, x1 - x0), np.uint8)
        elif style.get("erase") == "gold":
            c = rgb[y0:y1, x0:x1, :3].astype(np.int32)
            sub = ((c[..., 1] > 90) & (c[..., 1] > 0.62 * c[..., 0])).astype(np.uint8)
        else:
            sub = (L[y0:y1, x0:x1] < style["dark_thr"]).astype(np.uint8)
        hole[y0:y1, x0:x1] |= sub
    if style.get("close"):
        # domknięcie dziur w literach (np. ciemne kropki w środku ozdobnych „o”)
        c = style["close"]
        hole = cv2.morphologyEx(hole, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (c, c)))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * style["grow"] + 1,) * 2)
    hole = cv2.dilate(hole, k)
    bgr = cv2.cvtColor(rgb[..., :3], cv2.COLOR_RGB2BGR)
    filled = cv2.inpaint(bgr, hole * 255, 9, cv2.INPAINT_TELEA)
    filled = cv2.cvtColor(filled, cv2.COLOR_BGR2RGB).astype(np.float32)
    # faktura: górne częstotliwości z dawcy, kafelkowane
    dn = donor_rgb.astype(np.float32)
    sig = style.get("hp_sigma", 5)
    hp = dn - cv2.GaussianBlur(dn, (0, 0), sig)
    dh, dw = hp.shape[:2]
    tile = np.tile(hp, (h // dh + 1, w // dw + 1, 1))[:h, :w]
    lo = cv2.GaussianBlur(filled, (0, 0), sig)
    soft = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1.5)[..., None]
    soft = np.clip(soft * 1.5, 0, 1)
    out = rgb[..., :3].astype(np.float32) * (1 - soft) + (lo + tile) * soft
    return np.clip(out, 0, 255), hole


def shift(m, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(m, M, (m.shape[1], m.shape[0]), flags=cv2.INTER_LINEAR)


def embolden(m, b):
    """Pogrubienie: max z maski przesuniętej w 8 kierunkach o b px."""
    if not b:
        return m
    mm = m.copy()
    for dx, dy in ((b, 0), (-b, 0), (0, b), (0, -b), (b * .7, b * .7), (-b * .7, -b * .7), (b * .7, -b * .7), (-b * .7, b * .7)):
        mm = np.maximum(mm, shift(m, dx, dy))
    return mm


def engrave(rgb, m, style):
    m = embolden(m, style.get("bold", 0))
    hl = np.clip(shift(m, *style["hl_off"]) - m, 0, 1)[..., None] * style["hl_alpha"]
    out = rgb * (1 - hl) + np.array(style["hl"], np.float32) * hl
    # lekka faktura w literach: zachowaj 15% jasności tła
    fa = m[..., None] * style["fill_alpha"]
    fill = np.array(style["fill"], np.float32) + 0.08 * (rgb - rgb.mean())
    out = out * (1 - fa) + fill * fa
    return np.clip(out, 0, 255)


def process(name, src, dst, debug=False):
    cfg = SIGNS[name]
    style = cfg["style"]
    im = np.asarray(Image.open(os.path.join(src, name + ".png")).convert("RGBA"))
    rgb, alpha = im[..., :3], im[..., 3:]
    dname, dbox = cfg["donor"]
    dimg = np.asarray(Image.open(os.path.join(src, dname + ".png")).convert("RGB"))
    donor = dimg[dbox[1]:dbox[3], dbox[0]:dbox[2]]
    os.makedirs(dst, exist_ok=True)
    out, hole = erase(rgb, [l["box"] for l in cfg["labels"]], style, donor)
    if debug:
        Image.fromarray(out.astype(np.uint8)).save(os.path.join(dst, f"dbg_{name}_erased.png"))
    m = np.zeros(rgb.shape[:2], np.float32)
    for lab in cfg["labels"]:
        m = np.maximum(m, text_mask(rgb.shape[:2], lab, style))
    render = {"gold": gold, "paint": paint, "outline": outline}.get(style.get("kind"), engrave)
    out = render(out, m, style)
    res = np.concatenate([out.astype(np.uint8), alpha], axis=2)
    os.makedirs(dst, exist_ok=True)
    Image.fromarray(res, "RGBA").save(os.path.join(dst, name + ".png"))
    print("OK", name)


def main(argv):
    """hdsign.py <src> <dst> [nazwy...] [--debug] [--install <folder gry> <texconv.exe>]"""
    debug = "--debug" in argv
    args = [a for a in argv if a != "--debug"]
    inst = None
    if "--install" in args:
        i = args.index("--install")
        inst = args[i + 1:i + 3]
        args = args[:i] + args[i + 3:]
    src, dst = args[0], args[1]
    names = args[2:] or list(SIGNS)
    for n in names:
        process(n, src, dst, debug)
    if inst:
        install(names, dst, *inst)


if __name__ == "__main__":
    main(sys.argv[1:])
