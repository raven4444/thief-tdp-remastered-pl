"""Spolszczanie tekstur HD z napisami (mods/thiefee.kpf, DDS BC7).

Dla każdej tekstury z SIGNS:
  1. zamazuje angielski napis w podanych prostokątach (inpaint + faktura z „dawcy”),
  2. rysuje polski tekst (grawerunek: ciemne litery + jasna krawędź z prawej/dołu).

Wejście: PNG zdekodowane z DDS (texconv -ft png) w <src>.
Wyjście: PNG o tej samej nazwie w <dst> (potem encode -> DDS BC7).

Użycie:
  python tools/textures/hdsign.py <src> <dst> [nazwa ...] [--debug]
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


def lum(a):
    return a[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)


class Font:
    def __init__(self, name, px):
        self.path = WINFONTS + name
        # dopasuj rozmiar tak, by wersalik „H” miał px pikseli (w supersamplingu)
        size = px * SS
        for _ in range(4):
            f = ImageFont.truetype(self.path, size)
            b = f.getbbox("H")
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
                mb = self.f.getbbox(mark, anchor="ls")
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
    font = Font(style["font"], label["size"])
    big = Image.new("L", (w * SS, h * SS), 0)
    # pole na tekst: "fit" (może być szersze niż obszar zamazywania), domyślnie box
    x0, y0, x1, y1 = label.get("fit", label["box"])
    lines = label["lines"]
    maxw = (x1 - x0) * SS
    # za szeroko: najpierw zwężenie liter (do MIN_SX), dopiero potem mniejszy font
    k = maxw / max(font.width(t) for t in lines)
    sx, size = 1.0, label["size"]
    if k < 1:
        sx = max(k, MIN_SX)
        if k < MIN_SX:
            size = label["size"] * k / MIN_SX
            font = Font(style["font"], size)
            print(f"  {lines}: font {label['size']} -> {size:.1f}px, zwężenie {sx:.2f}")
        else:
            print(f"  {lines}: zwężenie {sx:.2f}")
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
        sub = (L[y0:y1, x0:x1] < style["dark_thr"]).astype(np.uint8)
        hole[y0:y1, x0:x1] |= sub
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * style["grow"] + 1,) * 2)
    hole = cv2.dilate(hole, k)
    bgr = cv2.cvtColor(rgb[..., :3], cv2.COLOR_RGB2BGR)
    filled = cv2.inpaint(bgr, hole * 255, 9, cv2.INPAINT_TELEA)
    filled = cv2.cvtColor(filled, cv2.COLOR_BGR2RGB).astype(np.float32)
    # faktura: górne częstotliwości z dawcy, kafelkowane
    dn = donor_rgb.astype(np.float32)
    hp = dn - cv2.GaussianBlur(dn, (0, 0), 5)
    dh, dw = hp.shape[:2]
    tile = np.tile(hp, (h // dh + 1, w // dw + 1, 1))[:h, :w]
    lo = cv2.GaussianBlur(filled, (0, 0), 5)
    soft = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1.5)[..., None]
    soft = np.clip(soft * 1.5, 0, 1)
    out = rgb[..., :3].astype(np.float32) * (1 - soft) + (lo + tile) * soft
    return np.clip(out, 0, 255), hole


def shift(m, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(m, M, (m.shape[1], m.shape[0]), flags=cv2.INTER_LINEAR)


def engrave(rgb, m, style):
    b = style.get("bold", 0)
    if b:
        # pogrubienie: max z maski przesuniętej w 8 kierunkach o b px
        mm = m.copy()
        for dx, dy in ((b, 0), (-b, 0), (0, b), (0, -b), (b * .7, b * .7), (-b * .7, -b * .7), (b * .7, -b * .7), (-b * .7, b * .7)):
            mm = np.maximum(mm, shift(m, dx, dy))
        m = mm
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
    out = engrave(out, m, style)
    res = np.concatenate([out.astype(np.uint8), alpha], axis=2)
    os.makedirs(dst, exist_ok=True)
    Image.fromarray(res, "RGBA").save(os.path.join(dst, name + ".png"))
    print("OK", name)


def main(argv):
    debug = "--debug" in argv
    args = [a for a in argv if a != "--debug"]
    src, dst = args[0], args[1]
    names = args[2:] or list(SIGNS)
    for n in names:
        process(n, src, dst, debug)


if __name__ == "__main__":
    main(sys.argv[1:])
