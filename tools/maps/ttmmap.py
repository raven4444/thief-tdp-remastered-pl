"""Mapy misji The Tarnished Mirror (misje 21-24).

Gra pokazuje mapy HD z ukrytego moda mods/ttm_hd.kpf (intrface/missN/english/,
DDS BC7 2208x1440). Stare PNG 552x360 z fms/thief-ttm.kpf są przez nie przykryte.
Różnice względem TDP: nakładki pomieszczeń PkkkRxxx to całe strony
z podświetlonym pokojem (prostokąt w PkkkRA.BIN = 0,0,552,360), a wielkość
liter w nazwach stron jest różna (PAGE001, page002).

Etykiety jak w handmap.py: L(box=..., pl=..., at=..., angle=..., cap=...),
współrzędne HD. Czcionka 'jd' z shear (pochylenie) i bold udaje komiksowy
krój oryginału.

Użycie:
  python ttmmap.py extract <folder_gry> <misja> <katalog_dds>
  python ttmmap.py run <misja> <katalog_dds> <katalog_png> [strony...]   # UWAGA: nadpisuje o<misja>/<strona>.png
  python ttmmap.py encode <misja> <katalog_png> <texconv.exe>
  python ttmmap.py apply <misja> <strona> <poprawiona.png>   # ręczne poprawki (Photoshop)

apply: poprawiona strona trafia do work/ttm/o<misja>/<strona>.png (stara wersja do
work/ttm/backup_o<misja>/), a nakładki PkkkR* tej strony dostają poprawioną stronę
wszędzie poza podświetlonym pokojem (obszar, w którym angielska nakładka różni się
od angielskiej strony); w pokoju dodawana jest różnica poprawka - stara wersja.
Potem: encode + build.sh.

Gotowe DDS idą do hook/hookfiles_pl/ubermod/intrface/missN/pl/ (lang/pl/thief_pl.kpf),
NIE do modfiles: po wybraniu FM silnik dokłada ttm_hd za modami użytkownika
i jego angielskie mapy wygrywają z naszym modem. kpf:/ubermod/ ma pierwszeństwo
przed wszystkimi modami (patrz kexengine.log, darkdbmod).
"""
import os
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handmap  # noqa: E402

L = dict
# Odręczna kursywa map TTM: Segoe Print Bold (Windows) + pochylenie.
# j.d z bold zlewał małe litery.
handmap.FONTS['print'] = 'C:/Windows/Fonts/segoeprb.ttf'
I = dict(font='print', shear=0.35, bold=0.0)
J = dict(font='jd', bold=0.02)          # cienki marker (misja 22 str. 1, misja 24) — jak w TDP
handmap.FONTS['gab'] = 'C:/Windows/Fonts/Gabriola.ttf'
handmap.FONTS['pala'] = 'C:/Windows/Fonts/pala.ttf'
S = dict(font='gab', bold=0.015)         # kaligrafia (misja 23)
P = dict(font='pala', bold=0.03)        # tytuł zamku (misja 23)
T = dict(I, bold=0.02)                  # duże tytuły kursywą

NOTES = [L(box=(840, 95, 1215, 260), pl=['Notatki'], at=[(1030, 178)], angle=-3, cap=80, **T)]


def castle(sub, sub_at=(335, 292), sub_box=(180, 255, 500, 325)):
    """Nagłówek map zamku (misja 23, strony 3-6)."""
    return [L(box=(70, 60, 545, 262), pl=['ZAMEK', 'THYELLASÓW'], at=[(306, 110), (306, 196)], angle=0, cap=40, **P),
            L(box=sub_box, pl=[sub], at=[sub_at], angle=-2, cap=26, **S)]


CFG = {
    '21': {
        'PAGE000': NOTES,
        # PAGE001 = DOKI DZIENNEGO PORTU (nakładki P001R*)
        'PAGE001': [
            L(box=(868, 50, 1298, 204), pl=['na ulice'], at=[(1085, 128)], angle=-8, cap=72, **I),
            L(box=(868, 505, 1025, 838), pl=['MOST'], keep=[(855, 505, 874, 840), (1017, 505, 1075, 840)],  # kreski mostu
              at=[(946, 672)], angle=-71, cap=62, **T),
            L(box=(1324, 575, 1692, 730), pl=['ŁÓDŹ!'], red=True, thr=35, at=[(1525, 640)], angle=-5, cap=72, **T),
            L(box=(1740, 1122, 2182, 1394), pl=['DOKI', 'DZIENNEGO', 'PORTU'],
              at=[(1890, 1172), (1935, 1256), (1975, 1338)], angle=-15, cap=44, **T),
        ],
        # page002 = ULICE DZIENNEGO PORTU (nakładki P002R*)
        'page002': [
            L(box=(40, 30, 610, 430), pl=['ULICE', 'DZIENNEGO', 'PORTU'],
              at=[(285, 120), (335, 240), (375, 360)], angle=-19, cap=62, **T),
            L(box=(774, 418, 979, 580), pl=['Pod Utopionym', 'Rybakiem'], glow=True,
              at=[(888, 492), (890, 545)], angle=-20, cap=26, **I),
            L(box=(1574, 453, 1827, 601), pl=['Odlewnia', 'Młotodzierżców'], glow=True,
              at=[(1705, 492), (1705, 552)], angle=-16, cap=26, **I),
            L(box=(1367, 903, 1480, 953), pl=['Biura'], glow=True, at=[(1424, 926)], angle=-10, cap=30, **I),
            L(box=(1491, 1177, 1792, 1324), pl=['do doków'], excl=[(1480, 1160, 1555, 1230)],
              at=[(1650, 1250)], angle=-12, cap=58, **I),
            L(box=(488, 1314, 709, 1380), pl=['do doków'], at=[(598, 1346)], angle=-6, cap=36, **I),
            L(box=(976, 1320, 1183, 1397), pl=['na most'], at=[(1080, 1360)], angle=-8, cap=36, **I),
        ],
    },
    '22': {
        'page000': NOTES,
        'PAGE001': [  # mapa okolicy
            L(box=(1565, 45, 1795, 176), pl=['Komora', 'Celna'], at=[(1680, 78), (1686, 146)], angle=0, cap=36, **J),
            L(box=(158, 136, 506, 212), pl=['Bramy wioski'], at=[(332, 176)], angle=2, cap=36, **J),
            L(box=(848, 1095, 1012, 1150), pl=['Winda'], at=[(930, 1123)], angle=-5, cap=28, **J),
            L(box=(415, 1150, 735, 1276), pl=['Dwór Mistrza', 'Gildii'], at=[(574, 1186), (576, 1250)], angle=2, cap=30, **J),
            L(box=(425, 1275, 690, 1356), pl=['Dostęp do studni', 'przez kopalnię'],
              at=[(548, 1296), (552, 1330)], angle=4, cap=18, **J),
            L(box=(1902, 1224, 2128, 1306), pl=['Więzienie'], at=[(2018, 1265)], angle=-2, cap=36, **J),
        ],
        'PAGE002': [  # piwnica
            L(box=(437, 77, 690, 262), pl=['Północna', 'klatka schodowa'], at=[(520, 140), (500, 212)], angle=-10, cap=30, **I),
            L(box=(1260, 60, 2100, 370), pl=['Dwór Mistrza', 'Gildii'], at=[(1740, 165), (1740, 292)], angle=0, cap=72, **T),
            L(box=(897, 421, 1322, 580), pl=['Ogród'], at=[(1110, 482)], angle=-5, cap=58, **I),
            L(box=(610, 556, 799, 732), pl=['Ogród'], at=[(702, 622)], angle=-34, cap=38, **I),
            L(box=(1823, 611, 2098, 798), pl=['Południowa', 'klatka schodowa'], at=[(1950, 648), (1955, 716)], angle=-8, cap=30, **I),
            L(box=(1151, 1169, 1472, 1396), pl=['Kwatery', 'służby'], at=[(1300, 1238), (1310, 1318)], angle=-8, cap=48, **I),
            L(box=(115, 1223, 609, 1358), pl=['Piwnica'], at=[(360, 1292)], angle=-3, cap=66, **T),
        ],
        'PAGE003': [  # parter
            L(box=(121, 81, 421, 249), pl=['Północna', 'klatka schodowa'], at=[(205, 128), (215, 196)], angle=-8, cap=28, **I),
            L(box=(1635, 57, 2128, 197), pl=['Parter'], at=[(1880, 130)], angle=6, cap=72, **T),
            L(box=(320, 439, 568, 518), pl=['Kuchnia'], at=[(444, 478)], angle=4, cap=44, **I),
            L(box=(441, 699, 773, 795), pl=['Jadalnia'], at=[(607, 748)], angle=-5, cap=44, **I),
            L(box=(1399, 518, 1682, 650), pl=['Hol'], at=[(1540, 585)], angle=3, cap=68, **T),
            L(box=(1909, 420, 2145, 503), pl=['Brama frontowa'], at=[(2030, 462)], angle=-8, cap=26, **I),
            L(box=(1674, 852, 1877, 1010), pl=['Salon'], at=[(1775, 928)], angle=-5, cap=48, **I),
            L(box=(84, 1106, 776, 1373), pl=['Dwór Mistrza', 'Gildii'], at=[(430, 1182), (420, 1300)], angle=-5, cap=66, **T),
            L(box=(1753, 1221, 2148, 1387), pl=['Południowa', 'klatka schodowa'], at=[(1975, 1272), (1985, 1336)], angle=-8, cap=28, **I),
        ],
        'PAGE004': [  # piętro
            L(box=(55, 55, 750, 385), pl=['Dwór Mistrza', 'Gildii'], at=[(400, 200), (420, 302)], angle=-8, cap=62, **T),
            L(box=(757, 193, 963, 300), pl=['do jadalni'], at=[(858, 250)], angle=8, cap=30, **I),
            L(box=(1525, 225, 1980, 420), pl=['Gabinet', 'Mistrza Gildii'], red=True, excl=[(1370, 345, 1645, 425)],
              at=[(1790, 300), (1815, 375)], angle=-3, cap=38, **I),
            L(box=(1105, 772, 1457, 1001), pl=['Biblioteka'], at=[(1255, 890)], angle=-15, cap=44, **I),
            L(box=(760, 1119, 1028, 1212), pl=['Pokój gościnny'], at=[(915, 1166)], angle=-5, cap=28, **I),
            L(box=(1713, 1024, 2035, 1132), pl=['Sypialnia'], at=[(1875, 1080)], angle=-5, cap=48, **I),
            L(box=(93, 1242, 698, 1376), pl=['Piętro'], at=[(395, 1310)], angle=3, cap=68, **T),
        ],
    },
    '23': {
        'page000': NOTES,
        'PAGE001': [  # list + okolica zamku
            L(box=(108, 90, 375, 152), pl=['Panie Garrett,'], at=[(240, 122)], angle=0, cap=24, **S),
            L(box=(118, 208, 638, 570), pl=['Przez główną bramę nie', 'wejdziesz, ale istnieje', 'rzadko uczęszczana',
                                            'ścieżka przez jaskinie', 'na zachód od zamku.'],
              at=[(372, 252), (372, 312), (372, 372), (372, 432), (372, 494)], angle=-4, cap=30, **S),
            L(box=(986, 918, 1368, 1110), pl=['ZAMEK', 'THYELLASÓW'], at=[(1176, 972), (1176, 1066)], angle=0, cap=40, **P),
        ],
        'PAGE002': [  # niższe poziomy
            L(box=(366, 112, 525, 150), pl=['do zatoczki'], at=[(445, 130)], angle=-3, cap=24, **S),
            L(box=(1174, 422, 1332, 466), pl=['do zatoczki'], at=[(1253, 444)], angle=-3, cap=24, **S),
            L(box=(1010, 665, 1222, 735), pl=['na dziedziniec'], at=[(1115, 700)], angle=-5, cap=22, **S),
            L(box=(145, 930, 365, 1006), pl=['do koszar'], at=[(255, 966)], angle=5, cap=24, **S),
            L(box=(1088, 952, 1234, 1059), pl=['Dolna', 'kuchnia'], at=[(1162, 972), (1162, 1036)], angle=0, cap=24, **S),
            L(box=(120, 1125, 865, 1300), pl=['ZAMEK THYELLASÓW'], at=[(490, 1190)], angle=0, cap=38, **P),
            L(box=(120, 1125, 865, 1300), pl=['Niższe poziomy'], at=[(482, 1258)], angle=-2, cap=28, **S),
            L(box=(1334, 1260, 1486, 1369), pl=['na wyższe', 'poziomy'], at=[(1410, 1286), (1410, 1340)], angle=0, cap=22, **S),
            L(box=(1885, 1198, 2125, 1272), pl=['na nadmorską ścieżkę'], at=[(1990, 1248)], angle=3, cap=19, **S),
        ],
        'PAGE003': castle('Parter') + [
            L(box=(471, 448, 683, 551), pl=['na niższe', 'poziomy'], at=[(572, 466), (572, 524)], angle=0, cap=22, **S),
            L(box=(765, 363, 848, 523), pl=['Koszary'], at=[(806, 445)], angle=-75, cap=24, **S),
            L(box=(967, 592, 1209, 662), pl=['Dziedziniec'], at=[(1088, 628)], angle=-3, cap=30, **S),
            L(box=(1382, 210, 1497, 284), pl=['Kaplica'], at=[(1440, 248)], angle=-3, cap=22, **S),
            L(box=(1383, 540, 1656, 629), pl=['Sala tronowa'], at=[(1520, 590)], angle=0, cap=30, **S),
            L(box=(690, 745, 845, 845), pl=['Maszynownia'], at=[(755, 795)], angle=0, cap=17, **S),
            L(box=(307, 782, 462, 828), pl=['do galerii'], at=[(385, 806)], angle=0, cap=22, **S),
            L(box=(1500, 833, 1675, 890), pl=['Mesa'], at=[(1588, 862)], angle=0, cap=26, **S),
            L(box=(1320, 1075, 1422, 1145), pl=['Górna', 'kuchnia'], at=[(1371, 1090), (1371, 1130)], angle=0, cap=17, **S),
            L(box=(965, 1262, 1125, 1370), pl=['do dolnej', 'kuchni'], at=[(1044, 1290), (1044, 1340)], angle=0, cap=22, **S),
            L(box=(1397, 1296, 1545, 1395), pl=['na niższe', 'poziomy'], at=[(1470, 1320), (1470, 1372)], angle=0, cap=22, **S),
        ],
        'PAGE004': castle('Pierwsze piętro') + [
            L(box=(1585, 88, 1752, 195), pl=['Kwatery', 'zarządcy'], at=[(1667, 110), (1672, 172)], angle=0, cap=24, **S),
            L(box=(458, 431, 621, 535), pl=['Kwatery', 'kapitana'], at=[(540, 456), (540, 512)], angle=0, cap=24, **S),
            L(box=(1430, 582, 1600, 632), pl=['Ogród'], at=[(1515, 607)], angle=0, cap=30, **S),
            L(box=(680, 768, 792, 812), pl=['Galeria'], at=[(736, 790)], angle=0, cap=20, **S),
            L(box=(355, 782, 562, 840), pl=['do biblioteki'], at=[(455, 812)], angle=0, cap=26, **S),
            L(box=(957, 751, 1145, 803), pl=['do biblioteki'], at=[(1050, 778)], angle=0, cap=26, **S),
            L(box=(1514, 891, 1624, 987), pl=['Salon'], at=[(1569, 940)], angle=0, cap=26, **S),
            L(box=(993, 1070, 1105, 1162), pl=['Jadalnia'], at=[(1049, 1116)], angle=0, cap=22, **S),
            L(box=(1328, 1071, 1424, 1159), pl=['Pokój', 'muzyczny'], at=[(1376, 1090), (1376, 1146)], angle=0, cap=18, **S),
            L(box=(612, 1238, 832, 1366), pl=['Komnaty', 'księżnej'], red=True, excl=[(560, 1220, 624, 1298)],
              at=[(728, 1272), (715, 1332)], angle=4, cap=30, **S),
        ],
        'PAGE005': castle('Drugie piętro') + [
            L(box=(569, 393, 678, 462), pl=['do wieży', 'gościnnej'], at=[(623, 406), (623, 450)], angle=0, cap=19, **S),
            L(box=(1120, 420, 1272, 472), pl=['do ogrodu'], at=[(1192, 446)], angle=5, cap=24, **S),
            L(box=(745, 608, 889, 661), pl=['Biblioteka'], at=[(817, 636)], angle=0, cap=22, **S),
            L(box=(940, 800, 1200, 900), pl=['Komnaty', 'Gilberta Thyellasa'], at=[(1040, 824), (1040, 880)], angle=0, cap=22, **S),
        ],
        'PAGE006': castle('Wieża gościnna', sub_at=(335, 296), sub_box=(215, 268, 455, 324)),
    },
    '24': {
        'page000': NOTES,
        'PAGE001': [
            L(box=(626, 250, 969, 351), pl=['Ścieżka Srebra', 'i Złota'], at=[(797, 282), (797, 330)], angle=0, cap=34, **J),
            L(box=(61, 318, 386, 428), pl=['SHRYKE, Ci', 'Z Wody'], at=[(225, 352), (220, 410)], angle=-3, cap=30, **J),
            L(box=(126, 907, 368, 1016), pl=['Spadające', 'Wody'], at=[(245, 938), (252, 992)], angle=-8, cap=30, **J),
            L(box=(1529, 874, 1908, 990), pl=['PAŁAC -Tego', 'Który Patrzy-'], at=[(1718, 906), (1730, 962)], angle=-3, cap=30, **J),
        ],
    },
}


# Napisy, które są tylko na nakładce pokoju, nie na stronie (np. „Cove” na
# niebieskiej plamie, misja 23 str. 3). Współrzędne HD całej strony.
# erase = ramka starego napisu (ciemne piksele w niej są zamalowywane tłem),
# at = środek nowego napisu, cap = wysokość liter, bold = grubość obrysu (px).
OVL = {
    '23': {
        'P002R001': [dict(erase=(1010, 160, 1375, 325), text='Zatoczka', at=(1192, 240), cap=76,
                          font='C:/Windows/Fonts/POORICH.TTF', bold=3, angle=4)],
    },
    '24': {
        'P001R001': [dict(erase=(780, 1010, 1460, 1260), text='Gdzie jestem?', at=(1122, 1150), cap=64,
                          font='C:/Windows/Fonts/segoeprb.ttf', bold=1, shear=0.25, angle=12)],
    },
}


def ovl_labels(miss, name, ov):
    """Podmienia napisy z OVL na gotowej nakładce (tablica RGB int32, HxWx3)."""
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    for c in OVL.get(miss, {}).get(name, []):
        x0, y0, x1, y1 = c['erase']
        img = np.clip(ov, 0, 255).astype(np.uint8)
        lum = img @ np.array([0.299, 0.587, 0.114])
        m = np.zeros(lum.shape, np.uint8)
        m[y0:y1, x0:x1] = (lum[y0:y1, x0:x1] < 110).astype(np.uint8) * 255
        # tylko napis wewnątrz podświetlenia (niebieskie tło), bez ścian i zagięć papieru
        blue = (img[:, :, 2].astype(int) - img[:, :, 0] > 60).astype(np.uint8)
        blue = cv2.morphologyEx(blue, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))
        blue = cv2.erode(blue, np.ones((15, 15), np.uint8))
        m &= blue * 255
        m = cv2.dilate(m, np.ones((9, 9), np.uint8))
        img = cv2.inpaint(np.ascontiguousarray(img[:, :, ::-1]), m, 12, cv2.INPAINT_TELEA)[:, :, ::-1]
        # napis rysowany na osobnej warstwie, obrócony i wklejony w środek `at`
        ft = ImageFont.truetype(c['font'], 100)
        bb = ft.getbbox('H')
        ft = ImageFont.truetype(c['font'], round(100 * c['cap'] / (bb[3] - bb[1])))
        tb = ft.getbbox(c['text'], stroke_width=c['bold'])
        lay = Image.new('L', (tb[2] - tb[0] + 40, tb[3] - tb[1] + 40), 0)
        ImageDraw.Draw(lay).text((20 - tb[0], 20 - tb[1]), c['text'], font=ft, fill=255,
                                 stroke_width=c['bold'], stroke_fill=255)
        sh = c.get('shear', 0)
        if sh:  # pochylenie w prawo (kursywa)
            lay = lay.transform((lay.width + int(sh * lay.height), lay.height), Image.AFFINE,
                                (1, sh, -sh * lay.height, 0, 1, 0), resample=Image.BICUBIC)
        lay = lay.rotate(c.get('angle', 0), resample=Image.BICUBIC, expand=True)
        pil = Image.fromarray(img)
        ax, ay = c['at']
        pil.paste(Image.new('RGB', lay.size, (12, 10, 12)), (ax - lay.width // 2, ay - lay.height // 2), lay)
        ov[:] = np.array(pil).astype(ov.dtype)
    return ov


def propagate(page_png, hd, page, out, miss=None):
    """Nakładki PkkkR* strony = gotowa strona + podświetlenie pokoju przeniesione
    z angielskich plików (różnica nakładka - strona w obszarze pokoju)."""
    import glob
    import cv2
    import numpy as np
    from PIL import Image
    k = page[-3:]
    fin = np.array(Image.open(page_png).convert('RGB')).astype(np.int32)
    en = np.array(Image.open(os.path.join(hd, page + '.dds')).convert('RGB')).astype(np.int32)
    import glowmap
    # piksele usuniętego angielskiego napisu: w EN ciemne, w gotowej stronie inne.
    # Tam różnica nakładka - strona jest ~0 (napis czarny w obu), więc stary napis
    # zostałby w podświetleniu jako "dziura" - różnicę bierzemy z otoczenia.
    gone = ((en @ glowmap.LUMW) < 120) & (np.abs(fin - en).max(-1) > 40)
    gone = cv2.dilate(gone.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    inbox = np.zeros_like(gone)
    inbox0 = np.zeros_like(gone)
    for lbl in CFG.get(miss, {}).get(page, []):
        x0, y0, x1, y1 = lbl['box']
        inbox[max(y0 - 25, 0):y1 + 25, max(x0 - 25, 0):x1 + 25] = True  # napis EN bywa szerszy niż box
        inbox0[y0:y1, x0:x1] = True
    gone &= inbox
    lf, le = fin @ glowmap.LUMW, en @ glowmap.LUMW
    for f in sorted(glob.glob(os.path.join(hd, f'P{k}R*.dds'))):
        n = os.path.basename(f)[:-4]
        eo = np.array(Image.open(f).convert('RGB')).astype(np.int32)
        hl = (np.abs(eo - en).max(-1) > 12).astype(np.uint8)
        hl = cv2.morphologyEx(hl, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        hl = cv2.dilate(hl, np.ones((5, 5), np.uint8)) > 0
        delta = (eo - en).astype(np.float32)
        # dziury z napisu też należą do pokoju (zamknięcie maski)
        hlc = cv2.morphologyEx(hl.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)) > 0
        fill = hlc & gone
        if fill.any():
            hl = hl | fill
            sm = glowmap.nblur(delta, hl & ~gone, 6)
            delta[fill] = sm[fill]
        # polski napis (ciemniejszy niż EN) zostaje czarny jak w oryginale
        txt = hl & (fill | (inbox0 & (lf < le - 40)))
        delta[txt] *= np.clip((lf[txt] - 30) / 50, 0, 1)[:, None]
        ov = fin.copy()
        ov[hl] = np.clip(fin[hl] + delta[hl], 0, 255)
        ovl_labels(miss, n, ov)
        Image.fromarray(ov.astype(np.uint8)).convert('RGBA').save(os.path.join(out, n + '.png'))
        print('  nakładka', n)


def apply(miss, page, edited, work='work/ttm'):
    """Ręczna poprawka strony (Photoshop) -> o<misja>/<strona>.png + nakładki."""
    import glob
    import shutil
    from PIL import Image
    out, hd, bak = (os.path.join(work, d + miss) for d in ('o', 'hd', 'backup_o'))
    os.makedirs(bak, exist_ok=True)
    gen_path = os.path.join(out, page + '.png')
    for f in [gen_path] + sorted(glob.glob(os.path.join(out, f'P{page[-3:]}R*.png'))):
        shutil.copy(f, bak)
    Image.open(edited).convert('RGBA').save(gen_path)
    propagate(gen_path, hd, page, out, miss)
    print('OK', page)


def glowmap_alpha_with(f, m, gc, dist, glowmap):
    """Jak glowmap.glow_alpha, ale z zadanym kolorem poświaty."""
    import cv2
    import numpy as np
    region = dist < glowmap.GLOW_R
    lsm = cv2.GaussianBlur(f, (0, 0), 5)
    valid = (lsm @ glowmap.LUMW) > 70
    bg = glowmap.nblur(lsm, (~region) & valid, 45)
    dd = gc[None, None, :] - bg
    g = ((lsm - bg) * dd).sum(-1) / np.maximum((dd * dd).sum(-1), 1.0)
    g = np.clip(g, 0, 0.95)
    g[~region] = 0
    g = glowmap.nblur(g, valid | ~region, 6)
    g[~region] = 0
    return g


def deglow(page, rgb, labels):
    """PRE_PAGE dla handmap: usuwa starą jasną poświatę wokół etykiet z glow=True
    (narzędzia z glowmap.py); profil poświaty idzie do lbl['_glow'], a handmap.edit
    rysuje nową wokół polskiego tekstu."""
    import cv2
    import numpy as np
    import glowmap
    rgb = rgb.copy()
    for lbl in labels:
        if not lbl.get('glow'):
            continue
        m = handmap.old_mask(rgb, handmap.darkness(rgb), lbl)
        md = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
        f = cv2.inpaint(rgb, md, 7, cv2.INPAINT_TELEA).astype(np.float32)
        glowmap.GLOW_R = lbl.get('glow_r', 90)
        g, gc, dist = glowmap.glow_alpha(f, m)
        # kolor poświaty = najjaśniejszy pergamin przy napisie (glow_alpha bierze antyaliasing liter)
        reg = (dist > 4) & (dist < 40)
        lum = f @ glowmap.LUMW
        top = reg & (lum >= np.percentile(lum[reg], 90))
        gc = np.median(f[top], axis=0)
        g, _, _ = (lambda gg: (gg, None, None))(glowmap_alpha_with(f, m, gc, dist, glowmap))
        gmax = float(np.percentile(g[reg], 97))
        # nowa poświata: plama wokół liter (pełna do r_in, zanik do r_out), rozmyta
        r_in, r_out = lbl.get('glow_in', 10), lbl.get('glow_out', 45)
        d = np.arange(glowmap.GLOW_R, dtype=np.float32)
        prof = gmax * np.clip((r_out - d) / (r_out - r_in), 0, 1)
        lbl['_glow'] = (prof, gc.astype(np.float32))
        lbl.setdefault('glow_blur', 10)
        # usunięcie starej plamy: kolor podłogi pokoju (mediana pikseli bez poświaty,
        # w tej samej składowej nie-ścian, blisko napisu) * tekstura papieru
        x1, y1, x2, y2 = lbl['box']
        R = glowmap.GLOW_R
        H, W = m.shape
        sx1, sy1, sx2, sy2 = max(x1 - 2 * R, 0), max(y1 - 2 * R, 0), min(x2 + 2 * R, W), min(y2 + 2 * R, H)
        wall = glowmap.wall_mask(f, 9)
        n, lab = cv2.connectedComponents((~wall).astype(np.uint8), connectivity=4)
        ids = np.unique(lab[(dist < 30) & ~wall])
        room = np.isin(lab, ids[ids > 0]) & ~wall
        win = np.zeros_like(room); win[sy1:sy2, sx1:sx2] = True
        floor = room & win & (g < 0.03) & (dist > 20)
        if floor.sum() < 500:
            floor = win & ~wall & (g < 0.03) & (dist > 20)
        med = np.median(f[floor], axis=0)
        fl = cv2.GaussianBlur(f, (0, 0), 3)
        bgc = None
        for sig in (60, 30):  # gładka interpolacja podłogi; brak danych -> mediana
            den = cv2.GaussianBlur(floor.astype(np.float32), (0, 0), sig)[..., None]
            est = cv2.GaussianBlur(fl * floor[..., None], (0, 0), sig) / np.maximum(den, 1e-4)
            conf = np.clip(den / 0.15, 0, 1)
            est = est * conf + med[None, None, :] * (1 - conf)
            bgc = est if bgc is None else bgc * (1 - conf) + est * conf
        tex = np.clip(f / np.maximum(cv2.GaussianBlur(f, (0, 0), 4), 1), 0.85, 1.15)
        w = np.clip(g / 0.25, 0, 1)
        w[wall] = 0
        w = cv2.GaussianBlur(w, (0, 0), 3)[..., None]
        base = f * (1 - w) + (bgc * tex) * w
        ts = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1)[..., None]
        rgb = np.clip(base * (1 - ts) + rgb.astype(np.float32) * ts, 0, 255).astype(np.uint8)
        print('  poświata', lbl['pl'], 'kolor', gc.round())
    return rgb


def crop_rect(eo, en, pad=2):
    """Prostokąt podświetlenia (skala 552x360) z różnicy angielska nakładka - strona."""
    import cv2
    import numpy as np
    d = (np.abs(eo - en).max(-1) > 12).astype(np.uint8)
    d = cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    ys, xs = np.nonzero(d)
    if len(xs) == 0:
        return None
    H, W = d.shape
    return (max(xs.min() // 4 - pad, 0), max(ys.min() // 4 - pad, 0),
            min(xs.max() // 4 + 1 + pad, W // 4), min(ys.max() // 4 + 1 + pad, H // 4))


def encode(miss, src, texconv, work='work/ttm'):
    """PNG -> DDS BC7 w hook/hookfiles_pl/ubermod/intrface/missN/pl/.
    Nakładki TTM są całymi stronami; tu przycinamy je do prostokąta podświetlenia
    i zapisujemy własny PkkkRA.BIN (silnik bierze go z pl/ przed english/).
    Rozmiar: ~417 MB -> kilkadziesiąt MB."""
    import glob
    import shutil
    import struct
    import subprocess
    import tempfile
    import numpy as np
    from PIL import Image
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    dst = os.path.join(repo, 'hook', 'hookfiles_pl', 'ubermod', 'intrface', f'miss{miss}', 'pl')
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    os.makedirs(dst)
    hd = os.path.join(work, 'hd' + miss)
    tmp = tempfile.mkdtemp()
    pngs = []
    pages = {}
    for n in sorted(os.listdir(src)):
        if not n.lower().endswith('.png') or n.startswith(('dbg_', 'prev_', 'v_')):
            continue
        if n.upper().startswith('PAGE'):
            pngs.append(os.path.join(src, n))
            pages[n[-7:-4]] = n[:-4]
    by_page = {}
    for n in sorted(os.listdir(src)):
        if len(n) == 12 and n[0] == 'P' and n[4] == 'R' and n.endswith('.png'):
            by_page.setdefault(n[1:4], []).append(n[:-4])
    for k, names in by_page.items():
        en = np.array(Image.open(os.path.join(hd, pages[k] + '.dds')).convert('RGB')).astype(np.int32)
        rects = b''
        for name in names:
            pl = Image.open(os.path.join(src, name + '.png'))
            eo = np.array(Image.open(os.path.join(hd, name + '.dds')).convert('RGB')).astype(np.int32)
            r = crop_rect(eo, en) or (0, 0, 2, 2)  # nakładka bez podświetlenia: mały wycinek
            x1, y1, x2, y2 = r
            pl.crop((x1 * 4, y1 * 4, x2 * 4, y2 * 4)).save(os.path.join(tmp, name + '.png'))
            pngs.append(os.path.join(tmp, name + '.png'))
            rects += struct.pack('<4H', *r)
        ra = [n for n in os.listdir(hd) if n.upper() == f'P{k}RA.BIN'][0]
        assert len(rects) == os.path.getsize(os.path.join(hd, ra)), (ra, len(rects))
        with open(os.path.join(dst, ra), 'wb') as f:
            f.write(rects)
    subprocess.run([texconv, '-nologo', '-y', '-f', 'BC7_UNORM', '-m', '0', '-o', dst] + pngs, check=True,
                   stdout=subprocess.DEVNULL)
    shutil.rmtree(tmp)
    size = sum(os.path.getsize(os.path.join(dst, n)) for n in os.listdir(dst))
    print(len(os.listdir(dst)), 'plików,', round(size / 2**20, 1), 'MB ->', dst)


def extract(game, miss, dst):
    os.makedirs(dst, exist_ok=True)
    prefix = f'intrface/miss{miss}/english/'
    with zipfile.ZipFile(os.path.join(game, 'mods', 'ttm_hd.kpf')) as z:
        for n in z.namelist():
            if n.lower().startswith(prefix) and not n.endswith('/'):
                with open(os.path.join(dst, os.path.basename(n)), 'wb') as f:
                    f.write(z.read(n))
    with zipfile.ZipFile(os.path.join(game, 'base.kpf')) as z:
        with open(os.path.join(dst, 'EBGaramond-Bold.ttf'), 'wb') as f:
            f.write(z.read('fonts/EBGaramond-Bold.ttf'))
    print('->', dst)


if __name__ == '__main__':
    if sys.argv[1] == 'extract':
        extract(*sys.argv[2:5])
    elif sys.argv[1] == 'apply':
        apply(*sys.argv[2:5])
    elif sys.argv[1] == 'ovl':  # ovl <misja>: tylko napisy z OVL na gotowych nakładkach o<misja>/
        import numpy as np
        from PIL import Image
        for n in OVL.get(sys.argv[2], {}):
            f = os.path.join('work/ttm', 'o' + sys.argv[2], n + '.png')
            ov = np.array(Image.open(f).convert('RGB')).astype(np.int32)
            Image.fromarray(ovl_labels(sys.argv[2], n, ov).astype(np.uint8)).convert('RGBA').save(f)
            print('  napis na nakładce', n)
    elif sys.argv[1] == 'encode':  # encode <misja> <katalog_png> <texconv.exe>
        encode(*sys.argv[2:5])
    elif sys.argv[1] == 'run':  # run <misja> <katalog_dds> <katalog_png> [strony...]
        miss, src, dst = sys.argv[2:5]
        pages = sys.argv[5:] or list(CFG[miss])
        handmap.CFG['ttm' + miss] = {p: CFG[miss][p] for p in pages}
        handmap.PRE_PAGE = deglow
        handmap.run('ttm' + miss, src, dst)
        for p in pages:
            propagate(os.path.join(dst, p + '.png'), src, p, dst, miss)
