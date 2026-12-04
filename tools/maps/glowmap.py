"""Podmiana napisów na mapach HD (thiefee.kpf) — styl „drukowany z poświatą” (misja 1).

Napisy MarcellusSC z jasną poświatą wokół liter. Skrypt:
  1. maskuje angielski tekst i zamalowuje go (inpaint),
  2. szacuje starą poświatę i ją usuwa (kolor tła = czysty pergamin z tego
     samego pomieszczenia + ziarno przeniesione z czystego miejsca),
  3. wpisuje polski tekst (wysokość liter i środki linii jak w oryginale)
     z nową poświatą o profilu wyuczonym ze starej,
  4. nakładki pomieszczeń PnnnRxxx: tam, gdzie nakładka = strona, bierze
     wynik ze strony (spójność kolorów).

Czcionka: MarcellusSC-Regular.ttf z base.kpf — extract_maps.py kładzie ją
w katalogu źródłowym.

Użycie: python glowmap.py <misja> <katalog_dds> <katalog_png>
"""
import struct, sys, os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = None  # ustawiane w main(): <katalog_dds>/MarcellusSC-Regular.ttf

# box = prostokąt angielskiego tekstu (współrzędne strony 2208x1440)
# avail = (x1, x2) dostępna szerokość dla polskiego napisu
CFG = {'1': {
    'page': 'PAGE001',
    'labels': [
        dict(box=(1662, 412, 2122, 482), en=['courtyard'], pl=['dziedziniec'], avail=(1640, 2150)),
        dict(box=(738, 698, 1002, 806), en=['training', 'halls'], pl=['sale', 'treningowe'], avail=(700, 1010)),
        dict(box=(1422, 872, 1792, 1028), en=['obstacle', 'course'], pl=['tor', 'przeszkód'], avail=(1400, 1830)),
        dict(box=(692, 1097, 948, 1168), en=['library'], pl=['biblioteka'], avail=(668, 955)),
        dict(box=(1088, 1292, 2142, 1408), en=['Keeper compound'], pl=['Siedziba Opiekunów'], avail=(1000, 2150), reglow=False),
    ],
}}


def text_mask(rgb, box, pad=6):
    """Maska ciemnych pikseli tekstu w obrębie box."""
    x1, y1, x2, y2 = box
    H, W = rgb.shape[:2]
    x1 = max(x1 - pad, 0); y1 = max(y1 - pad, 0); x2 = min(x2 + pad, W); y2 = min(y2 + pad, H)
    sub = rgb[y1:y2, x1:x2].astype(np.float32)
    lum = sub @ np.array([0.299, 0.587, 0.114], np.float32)
    bg = cv2.medianBlur(lum.astype(np.uint8), 61).astype(np.float32)
    m = ((bg - lum) > 45).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((5, 5), np.uint8), iterations=2)
    full = np.zeros(rgb.shape[:2], np.uint8)
    full[y1:y2, x1:x2] = m
    return full


def raw_mask(rgb, box):
    """Maska tekstu bez dylatacji (do pomiaru linii)."""
    x1, y1, x2, y2 = box
    sub = rgb[y1:y2, x1:x2].astype(np.float32)
    lum = sub @ np.array([0.299, 0.587, 0.114], np.float32)
    bg = cv2.medianBlur(lum.astype(np.uint8), 61).astype(np.float32)
    return (bg - lum) > 60


def measure(rgb, box):
    """Linie oryginalnego tekstu: lista (y_środek, wysokość), oraz x_środek."""
    m = raw_mask(rgb, box)
    rows = m.sum(1) > 2
    lines, y = [], 0
    while y < len(rows):
        if rows[y]:
            s = y
            while y < len(rows) and rows[y]:
                y += 1
            if y - s > 8:
                lines.append((box[1] + (s + y) / 2, y - s))
        y += 1
    mx = max(h for _, h in lines)
    lines = [l for l in lines if l[1] > 0.5 * mx]
    cols = np.where(m.any(0))[0]
    cx = box[0] + (cols[0] + cols[-1]) / 2
    return lines, cx


def glyph_h(font, text):
    b = font.getbbox(text)
    return b[3] - b[1]


def layout(page_rgb, lbl):
    """Rozmiar i pozycje polskich linii — liczone raz, na stronie."""
    lines, cx = measure(page_rgb, lbl['box'])
    assert len(lines) == len(lbl['en']), (lbl['en'], lines)
    target = lines[0][1]
    size = 10
    while glyph_h(ImageFont.truetype(FONT, size + 1), lbl['en'][0]) <= target:
        size += 1
    f = ImageFont.truetype(FONT, size)
    ax1, ax2 = lbl['avail']
    w = max(f.getlength(l) for l in lbl['pl'])
    if w > (ax2 - ax1) - 20:
        size = int(size * ((ax2 - ax1) - 20) / w)
        f = ImageFont.truetype(FONT, size)
        w = max(f.getlength(l) for l in lbl['pl'])
    cx = min(max(cx, ax1 + 10 + w / 2), ax2 - 10 - w / 2)
    ys = [c for c, h in lines]
    if len(lbl['pl']) != len(ys):  # inna liczba linii — rozłóż równo wokół środka
        mid = sum(ys) / len(ys)
        pitch = (ys[-1] - ys[0]) / (len(ys) - 1) if len(ys) > 1 else size
        n = len(lbl['pl'])
        ys = [mid + (i - (n - 1) / 2) * pitch for i in range(n)]
    lbl['_lay'] = (size, cx, ys)


def render(lbl, off, canvas_size):
    size, cx, ys = lbl['_lay']
    f = ImageFont.truetype(FONT, size)
    m = Image.new('L', canvas_size, 0)
    d = ImageDraw.Draw(m)
    for l, y in zip(lbl['pl'], ys):
        b = f.getbbox(l, anchor='ls')
        # środek pionowy bboxa glifów = środek linii oryginału
        base = y - (b[1] + b[3]) / 2
        d.text((cx - off[0], base - off[1]), l, font=f, fill=255, anchor='ms')
    return m


LUMW = np.array([0.299, 0.587, 0.114], np.float32)
GLOW_R = 110  # zasięg poświaty od liter (px strony)


WALL_PAD = 41   # ściana + jej cień (px)
BG_SIGMA = 45   # zasięg uśredniania tła


def wall_mask(f, pad=0):
    ff = np.clip(f, 0, 255)
    w = (cv2.GaussianBlur(ff, (0, 0), 2) @ LUMW) < 0.8 * (cv2.GaussianBlur(ff, (0, 0), 20) @ LUMW)
    if pad:
        w = cv2.dilate(w.astype(np.uint8), np.ones((pad, pad), np.uint8)) > 0
    return w


def smooth_bg(f, zone):
    """Gładkie tło: ważona średnia czystego pergaminu (poza strefą efektu, z dala od ścian,
    w tym samym pomieszczeniu). Wieloskalowo, bez dzielenia przez ~0."""
    H, W = zone.shape
    valid = (cv2.GaussianBlur(np.clip(f, 0, 255), (0, 0), 5) @ LUMW) > 50
    wts = (~zone) & (~wall_mask(f, WALL_PAD)) & valid
    open_ = (~wall_mask(f, 7)).astype(np.uint8)
    n, lab = cv2.connectedComponents(open_, connectivity=4)
    ids = np.unique(lab[zone & (open_ > 0)])
    ids = ids[ids > 0]
    same = np.isin(lab, ids)
    if (wts & same).sum() > 2000:
        wts = wts & same
    sc = 4
    fs = cv2.resize(f, (W // sc, H // sc), interpolation=cv2.INTER_AREA)
    ws = cv2.resize(wts.astype(np.float32), (W // sc, H // sc), interpolation=cv2.INTER_AREA)
    L = None
    conf_prev = None
    for k in (1, 2.5, 6):
        sig = BG_SIGMA * k / sc
        num = cv2.GaussianBlur(fs * ws[..., None], (0, 0), sig)
        den = cv2.GaussianBlur(ws, (0, 0), sig)[..., None]
        Lk = num / np.maximum(den, 1e-6)
        conf = np.clip(den / 0.05, 0, 1)
        L = Lk if L is None else L * conf_prev + Lk * (1 - conf_prev)
        conf_prev = conf if conf_prev is None else np.maximum(conf, conf_prev)
    if ws.sum() > 0:
        L = L * conf_prev + np.average(fs.reshape(-1, 3), axis=0, weights=ws.reshape(-1))[None, None, :] * (1 - conf_prev)
    return cv2.resize(L, (W, H), interpolation=cv2.INTER_CUBIC)


def nblur(img, w, sigma):
    """Rozmycie znormalizowane wagami w (ignoruje piksele z w=0)."""
    w = w.astype(np.float32)
    if img.ndim == 3:
        num = cv2.GaussianBlur(img * w[..., None], (0, 0), sigma)
        den = cv2.GaussianBlur(w, (0, 0), sigma)[..., None]
    else:
        num = cv2.GaussianBlur(img * w, (0, 0), sigma)
        den = cv2.GaussianBlur(w, (0, 0), sigma)
    return num / np.maximum(den, 1e-4)


def glow_alpha(f, text_m):
    """Oszacuj poświatę wokół maski tekstu: zwraca (G, kolor_poświaty, dist)."""
    dist = cv2.distanceTransform((text_m == 0).astype(np.uint8), cv2.DIST_L2, 5)
    region = dist < GLOW_R
    lsm = cv2.GaussianBlur(f, (0, 0), 5)
    lum = lsm @ LUMW
    valid = lum > 70  # bez ścian i czarnej ramki
    bg = nblur(lsm, (~region) & valid, 45)
    near = (dist > 2) & (dist < 12) & valid
    gc = np.median(lsm[near], axis=0)
    d = gc[None, None, :] - bg
    g = ((lsm - bg) * d).sum(-1) / np.maximum((d * d).sum(-1), 1.0)
    g = np.clip(g, 0, 0.95)
    g[~region] = 0
    g = nblur(g, valid | ~region, 6)
    g[~region] = 0
    return g, gc, dist


def restore_base(f, g, gc, dist):
    """Tło bez poświaty: odwrócenie tam, gdzie G małe; w rdzeniu tekstura z sąsiedztwa."""
    H, W = g.shape
    lum = f @ LUMW
    gi = np.minimum(g, 0.35)[..., None]
    rec = (f - gi * gc) / (1 - gi)
    wall = cv2.GaussianBlur(f, (0, 0), 3) @ LUMW < 70
    rec[wall] = f[wall]
    # gładkie tło: inpainting w zmniejszonej skali obszaru z poświatą (kolory z jego brzegu)
    region = dist < GLOW_R
    valid = (cv2.GaussianBlur(f, (0, 0), 5) @ LUMW) > 70
    bg = smooth_bg(f, (g > 0.02) | region)
    # tekstura: stosunek obrazu do jego rozmycia, z przesuniętego miejsca bez poświaty
    hf = f / np.maximum(cv2.GaussianBlur(f, (0, 0), 4), 1)
    hl = hf @ LUMW
    # czysty pergamin: brak ścian w pobliżu (porównanie z szerokim rozmyciem)
    wide = cv2.GaussianBlur(f, (0, 0), 12) @ LUMW
    lum3 = cv2.GaussianBlur(f, (0, 0), 3) @ LUMW
    clean = (lum3 > 0.85 * wide) & valid
    clean = cv2.erode(clean.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    hf = np.clip(hf, 0.9, 1.1)
    ys, xs = np.where(region)
    best, shift = -1, (0, 0)
    for k in range(2, 9):
        for dy, dx in [(-k * GLOW_R // 2, 0), (k * GLOW_R // 2, 0), (0, -k * GLOW_R // 2), (0, k * GLOW_R // 2)]:
            yy, xx = ys + dy, xs + dx
            ok = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < W)
            if ok.mean() < 0.98:
                continue
            sc = (clean[yy[ok], xx[ok]] & ~region[yy[ok], xx[ok]]).mean()
            if sc > best:
                best, shift = sc, (dy, dx)
    tex = np.ones_like(f)
    if best >= 0:
        yy = np.clip(ys + shift[0], 0, H - 1); xx = np.clip(xs + shift[1], 0, W - 1)
        t = hf[yy, xx]
        t[~clean[yy, xx]] = 1.0
        tex[ys, xs] = t
    fill = bg * tex
    w = np.clip((0.5 - g) / 0.48, 0, 1)[..., None] ** 2
    out = rec * w + fill * (1 - w)
    # widoczne ściany (niezakryte rdzeniem poświaty) zostają z oryginału
    wall_raw = (cv2.GaussianBlur(f, (0, 0), 2) @ LUMW) < 0.8 * (cv2.GaussianBlur(f, (0, 0), 20) @ LUMW)
    keep = cv2.GaussianBlur((wall_raw & (g < 0.6) & (dist > 12)).astype(np.float32), (0, 0), 1.5)[..., None]
    return out * (1 - keep) + f * keep


def edit(rgba, labels, off=(0, 0), learn=False):
    """Usuń angielski tekst z poświatą i wstaw polski z nową poświatą."""
    ox, oy = off
    rgb = np.ascontiguousarray(rgba[:, :, :3])
    H, W = rgb.shape[:2]
    for lbl in labels:
        x1, y1, x2, y2 = lbl['box']
        lb = (x1 - ox, y1 - oy, x2 - ox, y2 - oy)
        cb = (max(lb[0], 0), max(lb[1], 0), min(lb[2], W), min(lb[3], H))
        if cb[2] <= cb[0] or cb[3] <= cb[1]:
            continue
        mask = text_mask(rgb, cb)
        sel = rgb[mask > 0]
        lum = sel @ LUMW
        ink = np.median(sel[lum <= np.percentile(lum, 20)], axis=0)
        rgb = cv2.inpaint(rgb, mask, 7, cv2.INPAINT_TELEA)
        f = rgb.astype(np.float32)

        g, gc, dist = glow_alpha(f, mask)
        if learn:  # profil poświaty: mediana G w funkcji odległości od liter
            bins = np.arange(0, GLOW_R)
            prof = []
            m = g > 0
            for b in bins:
                sel_b = m & (dist >= b) & (dist < b + 1)
                prof.append(np.median(g[sel_b]) if sel_b.sum() > 20 else 0)
            prof = np.maximum.accumulate(np.array(prof)[::-1])[::-1]  # monotonicznie malejący
            lbl['_prof'] = np.minimum(prof * 1.12, 0.95)
        reglow = lbl.get('reglow', True)
        base = restore_base(f, g, gc, dist) if reglow else f

        tm = np.array(render(lbl, off, (W, H)), np.float32) / 255
        dn = cv2.distanceTransform((tm < 0.3).astype(np.uint8), cv2.DIST_L2, 5)
        prof = lbl['_prof']
        gn = np.interp(dn, np.arange(len(prof)), prof, right=0).astype(np.float32)
        gn = cv2.GaussianBlur(gn, (0, 0), 2)[..., None]
        if not reglow:
            gn = 0.5 * np.maximum(gn - g[..., None], 0)  # tylko tam, gdzie brakuje starej poświaty
        f = base + gn * (gc - base)
        a = tm[..., None]
        f = f * (1 - a) + ink[None, None, :] * a
        rgb = np.clip(f, 0, 255).astype(np.uint8)
    out = rgba.copy()
    out[:, :, :3] = rgb
    return out


def main(miss, src, dst):
    global FONT
    FONT = os.path.join(src, 'MarcellusSC-Regular.ttf')
    cfg = CFG[miss]
    os.makedirs(dst, exist_ok=True)
    page = cfg['page']
    img = np.array(Image.open(os.path.join(src, page + '.dds')).convert('RGBA'))
    for lbl in cfg['labels']:
        layout(np.ascontiguousarray(img[:, :, :3]), lbl)
        print(lbl['pl'], lbl['_lay'])
    page_out = edit(img, cfg['labels'], learn=True)
    Image.fromarray(page_out).save(os.path.join(dst, page + '.png'))
    num = page[-3:]
    rects = open(os.path.join(src, f'P{num}RA.BIN'), 'rb').read()
    for i in range(len(rects) // 8):
        x1, y1, x2, y2 = struct.unpack_from('<4H', rects, i * 8)
        name = f'P{num}R{i:03d}'
        r = np.array(Image.open(os.path.join(src, name + '.dds')).convert('RGBA'))
        ox, oy = x1 * 4, y1 * 4
        h, w = r.shape[:2]
        own = edit(r, cfg['labels'], (ox, oy))
        # gdzie nakładka = strona, bierz wynik strony (spójność, brak obcych kolorów)
        po, pi = page_out[oy:oy + h, ox:ox + w], img[oy:oy + h, ox:ox + w]
        same = (np.abs(r[..., :3].astype(int) - pi[..., :3].astype(int)).max(-1) <= 8).astype(np.float32)
        same = cv2.GaussianBlur(same, (0, 0), 1.0)[..., None]
        out = own.astype(np.float32)
        out[..., :3] = own[..., :3] * (1 - same) + po[..., :3] * same
        Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(os.path.join(dst, name + '.png'))
    print('OK', dst)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
