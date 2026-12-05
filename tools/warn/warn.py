"""Polskie ostrzeżenie o epilepsji (ekran startowy) -> hook/hookfiles_pl/gfx/warn_english_{720,2160}.dds.

Gra wybiera gfx/warn_<nazwa>_<rozdz>.dds według tabeli kod->nazwa w exe; dla "pl"
jej nie ma, więc bierze "english". Podmieniamy więc warn_english_* w lang/pl/
(montowane przez hook tylko przy języku pl).

Tło: minimum jasności po wersjach we wszystkich językach (tekst w każdej leży
gdzie indziej) -> obraz bez napisów. Tekst: font gry CARLETON (kapitaliki).

Użycie: python tools/warn/warn.py <folder gry> <texconv.exe> [--preview out.png]
"""
import os, subprocess, sys, tempfile, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
FONT = os.path.join(REPO, "hook", "hookfiles", "fonts", "CARLETON_HEADLINE_FONT.ttf")
OUT = os.path.join(REPO, "hook", "hookfiles_pl", "gfx")
LANGS = ["english", "french", "german", "italian", "spanish", "brazport", "japanese", "chinese_hans", "chinese_hant"]

TITLE = "OSTRZEŻENIE O NADWRAŻLIWOŚCI NA ŚWIATŁO"
BODY = [
    "U niewielkiego odsetka osób mogą wystąpić napady padaczkowe pod wpływem niektórych migających świateł lub wzorów świetlnych.",
    "Kontakt z określonymi wzorami lub tłami na ekranie, także podczas grania w gry wideo, może wywołać u tych osób napad padaczkowy.",
    "Pewne okoliczności mogą wywołać niewykryte wcześniej objawy padaczki nawet u osób, które nigdy nie miały napadów ani nie chorowały na padaczkę.",
    "Jeśli ty lub ktoś z twojej rodziny choruje na padaczkę, przed rozpoczęciem gry skonsultuj się z lekarzem.",
    "Jeśli podczas gry wideo lub komputerowej wystąpi u ciebie którykolwiek z następujących objawów — zawroty głowy, zaburzenia widzenia, drganie oczu lub mięśni, utrata świadomości, dezorientacja, mimowolne ruchy lub drgawki — NATYCHMIAST przerwij grę i przed jej wznowieniem skonsultuj się z lekarzem.",
]
W, H = 3840, 2160
COLOR = (236, 234, 240)


def background(game, texconv, tmp):
    z = zipfile.ZipFile(os.path.join(game, "base.kpf"))
    dds = []
    for l in LANGS:
        p = os.path.join(tmp, f"w_{l}.dds")
        open(p, "wb").write(z.read(f"gfx/warn_{l}_2160.dds"))
        dds.append(p)
    subprocess.run([texconv, "-nologo", "-y", "-ft", "png", "-o", tmp] + dds, check=True, stdout=subprocess.DEVNULL)
    st = np.stack([np.asarray(Image.open(p[:-4] + ".png").convert("RGB")).astype(np.int16) for p in dds])
    idx = st.sum(3).argmin(0)
    return np.take_along_axis(st, idx[None, ..., None].repeat(3, 3), 0)[0].astype(np.uint8)


def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = f"{cur} {w}" if cur else w
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def layout(body_px):
    title_px = 170
    while ImageFont.truetype(FONT, title_px).getlength(TITLE) > 3300:
        title_px -= 2
    title_f = ImageFont.truetype(FONT, title_px)
    body_f = ImageFont.truetype(FONT, body_px)
    d = ImageDraw.Draw(Image.new("L", (W, H)))
    paras = [wrap(d, p, body_f, 3500) for p in BODY]
    line_h = body_px * 1.0
    gap = body_px * 0.85
    h = sum(len(p) * line_h for p in paras) + gap * (len(paras) - 1)
    return title_f, body_f, paras, line_h, gap, h


def render(bg):
    body_px = 92
    while True:
        title_f, body_f, paras, line_h, gap, h = layout(body_px)
        if h <= 1380 or body_px <= 60:
            break
        body_px -= 2
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.text((W / 2, 285), TITLE, font=title_f, fill=255, anchor="mm")
    y = 470 + (1380 - h) / 2
    for p in paras:
        for line in p:
            d.text((W / 2, y), line, font=body_f, fill=255, anchor="ma")
            y += line_h
        y += gap
    img = Image.fromarray(bg).convert("RGB")
    shadow = mask.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.8))
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, shadow)
    img = Image.composite(Image.new("RGB", (W, H), COLOR), img, mask)
    print("rozmiar tekstu:", body_px, "px")
    return img


def main(game, texconv, preview=None):
    with tempfile.TemporaryDirectory() as tmp:
        img = render(background(game, texconv, tmp))
        if preview:
            img.resize((1280, 720), Image.LANCZOS).save(preview)
            return
        os.makedirs(OUT, exist_ok=True)
        for res, size in (("2160", (W, H)), ("720", (1280, 720))):
            p = os.path.join(tmp, f"warn_english_{res}.png")
            img.resize(size, Image.LANCZOS).convert("RGBA").save(p)
            subprocess.run([texconv, "-nologo", "-y", "-f", "BC7_UNORM", "-m", "0", "-o", OUT, p],
                           check=True, stdout=subprocess.DEVNULL)
            print("OK", os.path.join(OUT, f"warn_english_{res}.dds"))


if __name__ == "__main__":
    a = sys.argv[1:]
    prev = a[a.index("--preview") + 1] if "--preview" in a else None
    main(a[0], a[1], prev)
