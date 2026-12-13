"""Podmiana odręcznych napisów na mapach HD (thiefee.kpf), misje 2-3.

Dla każdej etykiety (ramka w pikselach HD):
  - maska starego tuszu: ciemne piksele w ramce, bez czerwieni, bez składowych
    wychodzących poza ramkę (ściany, strzałki), bez prostokątów 'excl';
  - zamalowanie: inpaint + ziarno pergaminu z sąsiedztwa;
  - nowy tekst czcionką j.d (z polskimi znakami) pod kątem starego napisu,
    wysokość liter i położenie linii jak w oryginale, kolor tuszu z oryginału.
Nakładki pomieszczeń (PnnnRxxx) dostają ten sam zabieg + piksele ze strony.

Użycie: python handmap.py <misja: 2|3> <katalog_dds> <katalog_png>
"""
import os, struct, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

# j.d z polskimi znakami (nasza wersja czcionki z base.kpf)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'hook', 'hookfiles', 'fonts', 'j.d.ttf')
LUMW = np.array([0.299, 0.587, 0.114], np.float32)

L = dict  # skrót
CFG = {
    '2': {
        'PAGE001': [
            L(box=(80, 50, 440, 345), pl=['UWAŻAJ', 'NA PATROLE', 'W ŚRODKU!'],
              at=[(250, 92), (258, 165), (250, 240)], angle=-10, cap=40),
            L(box=(1695, 118, 2042, 365), pl=['POSIADŁOŚĆ', 'BAFFORDA', 'Parter'],
              at=[(1845, 172), (1845, 250), (1900, 330)], angle=-2, cap=46),
            L(box=(605, 330, 756, 460), pl=['NA 1.', 'PIĘTRO'], at=[(672, 405), (668, 447)], angle=-3, cap=28),
            L(box=(785, 345, 1060, 450), pl=['WYJŚCIE', 'NA ULICĘ?'], at=[(870, 398), (960, 426)], angle=-8, cap=26),
            L(box=(808, 474, 1052, 714), pl=['WEWNĘTRZNY', 'DZIEDZINIEC', '(SADZAWKA)'],
              at=[(925, 525), (930, 582), (910, 640)], angle=-14, cap=29),
            L(box=(279, 388, 576, 546), pl=['GŁÓWNE', 'WEJŚCIE'], incl=[(400, 420, 562, 497)],
              excl=[(440, 496, 640, 560), (568, 380, 640, 560)],
              at=[(395, 428), (420, 487)], angle=-10, cap=42),
            L(box=(70, 580, 462, 748), pl=['DOBRZE', 'STRZEŻONE!!'], excl=[(298, 590, 398, 655)],
              at=[(180, 612), (265, 688)], angle=-3, cap=44),
            L(box=(38, 748, 300, 1026), pl=['NIE', 'ATAKUJ', 'OD', 'FRONTU!'],
              at=[(120, 786), (120, 856), (150, 914), (180, 974)], angle=-8, cap=30),
            L(box=(646, 776, 904, 872), pl=['NA 1. PIĘTRO'], excl=[(720, 817, 800, 872)], at=[(772, 800)], angle=-2, cap=24),
            L(box=(1194, 1018, 1422, 1142), pl=['JEDEN', 'STRAŻNIK'], excl=[(1350, 1000, 1495, 1070)],
              at=[(1252, 1043), (1318, 1095)], angle=-4, cap=38),
            L(box=(1538, 983, 1654, 1047), pl=['STUD-', 'NIA'], at=[(1598, 990), (1598, 1040)], angle=0, cap=20),
            L(box=(1822, 972, 2172, 1162), pl=['WEJŚCIE', 'DO PIWNICY'], excl=[(1680, 970, 1822, 1040)],
              at=[(2000, 1012), (1985, 1085)], angle=-4, cap=46),
            L(box=(1538, 1118, 2022, 1362), pl=['(PRZEZ STUDNIĘ', 'MOŻNA SIĘ DOSTAĆ', 'KANAŁAMI', 'DO PIWNICY)'],
              at=[(1545, 1150), (1585, 1210), (1640, 1270), (1690, 1330)], angle=-2, cap=34, align='left'),
            L(box=(1108, 1218, 1572, 1362), pl=['(PIWNICA)'], incl=[(1108, 1225, 1150, 1360)],
              at=[(1335, 1290)], angle=-2, cap=56),
            L(box=(193, 1200, 702, 1395), pl=['ZAPAS', 'STRZAŁ -', 'ZABIERZ', 'PO DRODZE'],
              at=[(255, 1270), (292, 1310), (400, 1342), (555, 1305)], angle=-33, cap=36),
        ],
        'PAGE002': [
            L(box=(105, 65, 460, 360), pl=['UWAŻAJ', 'NA PATROLE', 'W ŚRODKU!'],
              at=[(275, 120), (290, 190), (295, 260)], angle=-11, cap=42),
            L(box=(1695, 118, 2062, 372), pl=['POSIADŁOŚĆ', 'BAFFORDA', '1. piętro']),
            L(box=(612, 455, 752, 618), pl=['NA', 'PARTER'], at=[(655, 495), (680, 552)], angle=-15, cap=28),
            L(box=(1598, 898, 2066, 1287), pl=['SALA', 'TRONOWA', '(BERŁO?)'],
              at=[(1775, 980), (1745, 1080), (1830, 1190)], angle=-5, cap=62),
        ],
    },
    '3': {
        'PAGE001': [
            L(box=(120, 190, 727, 602), pl=['WIĘZIENIE', 'ROZPADLIN'],
              at=[(420, 345), (400, 482)], angle=-25, cap=68),
            L(box=(1853, 263, 2146, 487), pl=['KOSZARY +', 'KWATERY', 'OFICERÓW']),
            L(box=(1763, 480, 2022, 598), pl=['WIĘZIENIE'], at=[(1890, 524)], angle=-5, cap=50),
            L(box=(1728, 590, 2007, 717), pl=['FABRYKA'], at=[(1870, 652)], angle=-12, cap=46),
            L(box=(1643, 883, 1872, 1002), pl=['KOPALNIA'], at=[(1760, 942)], angle=-8, cap=46),
        ],
        'PAGE002': [
            L(box=(600, 50, 988, 300), pl=['UWAŻAJ', 'POSTERUNKI', 'STRAŻY!'],
              excl=[(895, 30, 970, 102), (580, 238, 682, 318)],
              at=[(750, 116), (780, 180), (830, 232)], angle=-11, cap=40),
            L(box=(1222, 352, 1374, 472), pl=['DO', 'WIĘZIENIA'], at=[(1275, 384), (1295, 444)], angle=-3, cap=24),
            L(box=(1318, 558, 1587, 717), pl=['FABRYKA'], at=[(1450, 636)], angle=-5, cap=54),
            L(box=(428, 693, 682, 867), pl=['STEROWNIA'], at=[(550, 777)], angle=-10, cap=46),
            L(box=(820, 703, 1102, 897), pl=['MASZYNOWNIA'], at=[(962, 792)], angle=-6, cap=31),
            L(box=(770, 943, 1017, 1084), pl=['STACJA', 'ZASILANIA'], at=[(840, 994), (890, 1040)], angle=-15, cap=26),
            L(box=(558, 1174, 892, 1293), pl=['MAGAZYNY'], at=[(712, 1230)], angle=-5, cap=32),
            L(box=(1253, 1148, 1422, 1277), pl=['DO', 'KOPALNI'], excl=[(1165, 1130, 1263, 1192)],
              at=[(1290, 1184), (1340, 1236)], angle=-5, cap=30),
            L(box=(1588, 1198, 1912, 1305), pl=['= ROBOTNIK'], at=[(1600, 1236)], angle=-3, cap=44, align='left'),
            L(box=(1848, 820, 2152, 952), pl=['WINDA', 'TOWAROWA'], at=[(2000, 860), (2010, 914)], angle=-3, cap=32),
        ],
        'PAGE003': [
            L(box=(130, 95, 488, 262), pl=['POZIOM 1'], thr=40, excl=[(448, 212, 545, 300)],
              at=[(320, 190)], angle=-12, cap=60),
            L(box=(448, 128, 948, 302), pl=['DO KOSZAR', 'I KWATER OFICERÓW'], thr=45,
              excl=[(440, 95, 492, 196), (728, 260, 842, 302), (850, 240, 1000, 302)],
              at=[(628, 214), (732, 226)], angle=-17, cap=24),
            L(box=(1268, 37, 1625, 171), pl=['POZIOM 2'], thr=45, at=[(1444, 116)], angle=-8, cap=70),
            L(box=(1532, 168, 1800, 242), pl=['STRAŻNICY'], at=[(1670, 206)], angle=0, cap=28),
            L(box=(616, 783, 740, 877), pl=['PLAC'], at=[(680, 826)], angle=-25, cap=32),
        ],
    },
    '4': {  # Kościelisko
        'page001': [
            L(box=(1018, 12, 1315, 159), pl=['RODZINA', 'MARADÓW'], excl=[(1010, 100, 1070, 160)],
              at=[(1200, 75), (1222, 128)], angle=-12, cap=38),
            L(box=(85, 174, 487, 404), pl=['RODZINA', 'KWINTUSÓW??'], at=[(240, 232), (300, 340)], angle=-3, cap=52),
            L(box=(1221, 212, 1785, 390), pl=['"SALE', 'KOJĄCEGO POGŁOSU"'],
              at=[(1390, 250), (1500, 322)], angle=-8, cap=40),
            L(box=(227, 574, 548, 719), pl=['GROBOWCE', 'MŁOTODZIERŻCÓW'], at=[(390, 616), (385, 680)], angle=-3, cap=30),
            L(box=(926, 579, 1267, 730), pl=['GÓRNE KRYPTY', '(PÓŁNOCNE)'], at=[(1096, 610), (1088, 684)], angle=-2, cap=28),
            L(box=(578, 869, 813, 1003), pl=['WODA', 'ŚWIĘCONA?'], at=[(640, 892), (690, 960)], angle=-8, cap=30),
            L(box=(1095, 815, 1335, 1015), pl=['GÓRNE', 'KRYPTY', '(POŁUDNIOWE)'],
              at=[(1188, 846), (1220, 920), (1235, 985)], angle=-3, cap=28),
            L(box=(1408, 858, 1616, 1020), pl=['KUPCY'], at=[(1512, 940)], angle=-20, cap=32),
            L(box=(1671, 819, 1944, 953), pl=['DOBUDÓWKA', 'ALARUSA'], at=[(1790, 860), (1810, 908)], angle=-8, cap=30),
            L(box=(856, 1099, 1082, 1202), pl=['(GROBY', 'PATRYCJUSZY)'], at=[(945, 1125), (968, 1176)], angle=-3, cap=24),
            L(box=(1395, 1055, 1648, 1160), pl=['WEJŚCIE'], at=[(1520, 1105)], angle=-12, cap=34),
            L(box=(623, 1105, 775, 1215), pl=['SKRZYDŁO', 'EDINE'], at=[(698, 1130), (698, 1184)], angle=-3, cap=26),
            L(box=(778, 1325, 1385, 1385), pl=['PRAWDOPODOBNIE NIEDOSTĘPNE'], at=[(1080, 1352)], angle=0, cap=26),
            # tylko na nakładce P001R001 (pozycja HD 1352,392), współrzędne lokalne
            L(ov='P001R001', box=(60, 85, 420, 300), pl=['GDZIE', 'JESTEM?'],
              at=[(190, 145), (215, 235)], angle=-10, cap=50),
        ],
    },
    '5': {  # Zabójcy
        'PAGE001': [
            L(box=(1789, 109, 2083, 268), pl=['STARA', 'DZIELNICA'], at=[(1840, 160), (1950, 218)], angle=-5, cap=40),
            L(box=(84, 726, 363, 787), pl=['GÓRNA', 'DZIELNICA'], at=[(224, 722), (224, 792)], angle=-2, cap=38),
            L(box=(745, 1000, 1022, 1135), pl=['NOWY', 'TARG'], at=[(805, 1033), (916, 1096)], angle=-3, cap=40),
            L(box=(1962, 940, 2172, 1055), pl=['DOLNA', 'DZIELNICA'], at=[(2040, 975), (2060, 1025)], angle=-3, cap=28),
            L(box=(1378, 1360, 1672, 1420), pl=['OKOLICE DOMU'], at=[(1525, 1391)], angle=0, cap=38),
        ],
        'PAGE002': [
            L(box=(270, 125, 800, 205), pl=['PARTER'], at=[(535, 168)], angle=0, cap=48),
            L(box=(1337, 120, 1895, 208), pl=['PIERWSZE PIĘTRO'], at=[(1615, 165)], angle=0, cap=46),
            L(box=(1640, 850, 2010, 920), pl=['PIWNICA'], at=[(1760, 885)], angle=0, cap=40),
            L(box=(326, 1253, 910, 1396), pl=['STRÓŻÓWKA +', 'GŁÓWNE WEJŚCIE'], at=[(525, 1293), (674, 1358)], angle=-2, cap=38),
            L(box=(915, 1208, 1210, 1306), pl=['STRAŻ!'], at=[(1000, 1262)], angle=-2, cap=44, align='left'),
            L(box=(1515, 1070, 1950, 1317), pl=['POSIADŁOŚĆ', 'RAMIREZA'], at=[(1730, 1140), (1745, 1250)], angle=-3, cap=58),
        ],
    },
    '6': {  # Konstantyn
        'PAGE001': [
            L(box=(612, 285, 930, 435), pl=['OGRÓD?'], at=[(770, 362)], angle=-10, cap=62),
            L(box=(1692, 225, 2133, 446), pl=['POSIADŁOŚĆ', 'KONSTANTYNA'], at=[(1910, 300), (1890, 395)], angle=-6, cap=50),
            L(box=(555, 679, 810, 763), pl=['WNĘTRZE?'], at=[(682, 721)], angle=-3, cap=48),
            L(box=(35, 685, 136, 906), pl=['BALKON'], excl=[(122, 815, 200, 905)], at=[(85, 795)], angle=-80, cap=34),
            L(box=(43, 1252, 277, 1383), pl=['ZEWNĘTRZNY', 'MUR'], at=[(160, 1308), (185, 1360)], angle=-10, cap=32),
            L(box=(363, 1284, 547, 1402), pl=['DZIE-', 'DZINIEC'], at=[(452, 1315), (452, 1370)], angle=-3, cap=30),
            L(box=(618, 1312, 921, 1391), pl=['GŁÓWNA BRAMA'], at=[(770, 1352)], angle=-2, cap=38),
            L(box=(858, 1123, 1231, 1260), pl=['GŁÓWNE WEJŚCIE'], at=[(1045, 1192)], angle=-10, cap=40),
            # legenda pięter: osobno każdy wiersz, żeby nie łapać linii podziału
            L(box=(1522, 1137, 1990, 1180), pl=['2. PIĘTRO'], at=[(1780, 1160)], angle=0, cap=30),
            L(box=(1522, 1204, 1990, 1241), pl=['1. PIĘTRO'], at=[(1780, 1222)], angle=0, cap=30),
            L(box=(1522, 1263, 1990, 1302), pl=['PARTER'], at=[(1780, 1282)], angle=0, cap=30),
        ],
    },
    '7': {  # Nawiedzona Katedra — nazwy ulic drukiem (EB Garamond), „WALL” markerem
        'PAGE001': [
            L(box=(147, 63, 387, 202), pl=['MUR'], excl=[(320, 150, 400, 210)], at=[(245, 125)], angle=0, cap=62),
            L(box=(235, 545, 470, 790), pl=['UL. DE PERRINA'], font='serif', thr=130,
              excl=[(225, 545, 300, 690)], incl=[(380, 540, 468, 605)],
              at=[(340, 672)], angle=-48, cap=24),
            L(box=(1200, 480, 1415, 695), pl=['UL. TARGOWA'], font='serif', thr=130,
              excl=[(1305, 450, 1385, 535), (1190, 640, 1300, 700)], at=[(1300, 588)], angle=45, cap=27),
            L(box=(1640, 728, 1915, 772), pl=['UL. STARODALA'], font='serif', thr=130,
              at=[(1772, 754)], angle=0, cap=28),
            L(box=(712, 910, 796, 1158), pl=['UL. RUBINA'], font='serif', thr=130,
              at=[(754, 1035)], angle=90, cap=28),
            L(box=(1205, 1120, 1670, 1176), pl=['UL. KATEDRALNA'], font='serif', thr=130,
              at=[(1437, 1150)], angle=0, cap=32),
        ],
    },
    '10': {  # W przebraniu — druk (EB Garamond), dopiski markerem
        'PAGE001': [
            L(box=(140, 170, 550, 425), pl=['GÓRNY', 'POZIOM'], font='serif', at=[(330, 221), (330, 320)], angle=0, cap=70,
              excl=[(140, 370, 550, 425)]),
            L(box=(140, 372, 550, 425), pl=['mapa sporządzona przez RS'], font='serif', shear=0.22,
              at=[(330, 397)], angle=0, cap=21, scale=1.0),
            L(box=(990, 245, 1185, 335), pl=['GŁÓWNA', 'KAPLICA'], font='serif', at=[(1086, 271), (1086, 310)], angle=0, cap=30),
            L(box=(800, 318, 948, 512), pl=['BIBLIOTEKA'], font='serif', at=[(866, 420)], angle=-54, cap=22),
            L(box=(1228, 308, 1412, 528), pl=['RELIKWIARZ'], font='serif', at=[(1321, 418)], angle=-56, cap=24),
            L(box=(788, 828, 952, 1062), pl=['KOSZARY'], font='serif', at=[(871, 942)], angle=-58, cap=30),
            L(box=(1228, 828, 1412, 1062), pl=['KOSZARY'], font='serif', at=[(1319, 942)], angle=55, cap=30),
            L(box=(1005, 1050, 1195, 1145), pl=['BRAMA', 'WEJŚCIOWA'], font='serif', at=[(1100, 1075), (1100, 1117)], angle=0, cap=30),
            L(box=(1665, 942, 1870, 992), pl=['ULICE'], font='serif', at=[(1767, 967)], angle=0, cap=32),
            # tylko na nakładce P001R012 (pozycja HD 1104,56), współrzędne lokalne
            L(ov='P001R012', box=(170, 50, 680, 140), pl=['PODPIWNICZENIE?'], at=[(425, 98)], angle=0, cap=40),
            L(box=(440, 1278, 645, 1326), pl=['ULICE'], font='serif', at=[(543, 1302)], angle=0, cap=32),
        ],
        'PAGE002': [
            L(box=(130, 170, 550, 425), pl=['DOLNY', 'POZIOM'], font='serif', at=[(330, 221), (330, 320)], angle=0, cap=70,
              excl=[(130, 370, 550, 425)]),
            L(box=(130, 372, 550, 425), pl=['mapa sporządzona przez RS'], font='serif', shear=0.22,
              at=[(330, 397)], angle=0, cap=21, scale=1.0),
            L(box=(792, 465, 948, 520), pl=['NOWICJAT'], font='serif', at=[(870, 491)], angle=0, cap=18),
            L(box=(1236, 465, 1400, 520), pl=['NOWICJAT'], font='serif', at=[(1319, 491)], angle=0, cap=18),
            L(box=(995, 452, 1192, 530), pl=['SALA', 'ĆWICZEŃ'], font='serif', at=[(1091, 474), (1091, 511)], angle=0, cap=25),
            L(box=(648, 560, 828, 832), pl=['CMENTARZ'], font='serif', at=[(736, 694)], angle=-60, cap=30),
            L(box=(866, 640, 976, 905), pl=['KOMNATY', 'KAPŁANÓW'], font='serif', at=[(908, 770), (950, 770)], angle=-90, cap=28),
            L(box=(1240, 640, 1328, 912), pl=['KOMNATY', 'KAPŁANÓW'], font='serif', at=[(1263, 770), (1306, 770)], angle=-90, cap=28),
            L(box=(1398, 598, 1532, 802), pl=['OGRÓD'], font='serif', at=[(1464, 697)], angle=-60, cap=30),
            L(box=(875, 1013, 1037, 1062), pl=['MAGAZYN'], font='serif', at=[(958, 1036)], angle=0, cap=22),
            L(box=(1118, 998, 1262, 1072), pl=['JADALNIA'], font='serif', at=[(1188, 1036)], angle=0, cap=22),
            L(box=(530, 1060, 785, 1205), pl=['ARCYKAPŁAN?'], thr=100, at=[(655, 1130)], angle=-12, cap=38),
        ],
        'PAGE003': [
            L(box=(115, 150, 740, 310), pl=['PIWNICA'], font='serif', at=[(424, 199)], angle=0, cap=70,
              excl=[(115, 255, 740, 310)]),
            L(box=(115, 255, 740, 310), pl=['mapa sporządzona przez RS'], font='serif', shear=0.22,
              at=[(415, 276)], angle=0, cap=21, scale=1.0),
            L(box=(990, 465, 1205, 527), pl=['KUCHNIA'], font='serif', at=[(1097, 494)], angle=0, cap=28),
            L(box=(793, 526, 957, 560), pl=['SPIŻARNIA'], font='serif', at=[(872, 543)], angle=0, cap=16),
            L(box=(1238, 526, 1402, 560), pl=['SPIŻARNIA'], font='serif', at=[(1320, 543)], angle=0, cap=16),
            L(box=(955, 705, 1240, 750), pl=['INKWIZYTOR'], font='serif', at=[(1097, 727)], angle=0, cap=30),
        ],
        'PAGE004': [
            L(box=(830, 330, 1380, 712), pl=['TAJEMNICZE', 'MIEJSCE'], thr=100, at=[(1093, 470), (1104, 575)], angle=-14, cap=66),
        ],
    },
    '11': {  # Powrót do Katedry — Britannic Bold rozciągnięty (font='flare')
        'PAGE001': [
            # tylko na nakładce P001R000, współrzędne lokalne
            L(ov='P001R000', box=(60, 70, 420, 140), pl=['PIWNICA'], font='flare', xscale=1.3,
              at=[(237, 106)], angle=0, cap=36, scale=1.0),
        ],
        'PAGE002': [
            L(box=(1340, 160, 1675, 215), pl=['CMENTARZ'], font='flare', xscale=1.3, scale=1.0,
              at=[(1346, 188)], angle=0, cap=34, align='left'),
            L(box=(375, 350, 815, 405), pl=['ŚW. TENNOR'], font='flare', xscale=1.3, scale=1.0,
              at=[(800, 382)], angle=0, cap=34, align='right'),
            L(box=(1522, 347, 1812, 400), pl=['ŚW. VALE'], font='flare', xscale=1.3, scale=1.0,
              at=[(1528, 376)], angle=0, cap=34, align='left'),
            L(box=(1665, 434, 2125, 487), pl=['BRAMA', 'KLASZTORU'], font='flare', xscale=1.3, scale=1.0,
              at=[(1671, 448), (1671, 492)], angle=0, cap=30, align='left'),
            L(box=(195, 624, 591, 679), pl=['ŚW. YORA'], font='flare', xscale=1.3, scale=1.0,
              at=[(560, 653)], angle=0, cap=34, align='right'),
            L(box=(1516, 604, 1860, 665), pl=['ŚW. JENEL'], font='flare', xscale=1.3, scale=1.0,
              at=[(1522, 637)], angle=0, cap=34, align='left'),
            L(box=(378, 901, 651, 954), pl=['OGRÓD'], font='flare', xscale=1.3, scale=1.0,
              at=[(384, 929)], angle=0, cap=34, align='left'),
        ],
    },
    '13': {  # Niespodziewani sojusznicy — strony 1-3 i Page000 jak w misji 10 (dopisane niżej)
        'PAGE004': [
            L(box=(770, 1130, 1130, 1325), pl=['OKNO', 'OBLĘŻONYCH'], excl=[(700, 1115, 772, 1200)],
              at=[(855, 1195), (990, 1262)], angle=-18, cap=54),
        ],
        'PAGE006': [
            L(box=(1335, 340, 1545, 452), pl=['PRZYSTAŃ'], excl=[(1290, 432, 1362, 480)], at=[(1392, 412)], angle=-17, cap=40, align='left'),
            L(box=(1070, 735, 1312, 885), pl=['W DÓŁ'], at=[(1180, 812)], angle=-15, cap=50),
            L(box=(1895, 760, 2112, 905), pl=['DO', 'RZEKI'], at=[(1945, 795), (2010, 858)], angle=-10, cap=48),
            L(box=(1425, 1225, 1778, 1372), pl=['W GÓRĘ'], excl=[(1528, 1218, 1578, 1264)],
              at=[(1600, 1300)], angle=-12, cap=52),
        ],
    },
    '15': {  # Gildia Złodziei — marker
        'PAGE001': [
            L(box=(1560, 138, 2042, 216), pl=['RESTAURACJA'], at=[(1800, 177)], angle=-1, cap=54),
            L(box=(478, 312, 642, 476), pl=['SCHODY'], at=[(560, 395)], angle=-55, cap=36),
            L(box=(1684, 365, 2056, 468), pl=['TYLNE', 'WEJŚCIE'], at=[(1790, 395), (1900, 450)], angle=-4, cap=42),
            L(box=(925, 692, 1505, 765), pl=['UKRYTE DRZWI???'], at=[(1215, 730)], angle=0, cap=44),
            L(box=(965, 792, 1160, 846), pl=['STRAŻ'], at=[(1062, 819)], angle=0, cap=32),
            L(box=(105, 790, 485, 1002), pl=['PIWNICA'], at=[(290, 905)], angle=-24, cap=50),
            L(box=(155, 1075, 560, 1345), pl=['STRZEŻONE', 'DRZWI DO GILDII'], excl=[(390, 1255, 560, 1350)],
              at=[(335, 1160), (350, 1262)], angle=-22, cap=40),
            L(box=(703, 1223, 896, 1284), pl=['STRAŻ'], at=[(800, 1253)], angle=0, cap=34),
            L(box=(1000, 1150, 1246, 1205), pl=['STRAŻ'], at=[(1095, 1178)], angle=0, cap=32),
            L(box=(1060, 1236, 1246, 1290), pl=['SCHODY'], at=[(1152, 1262)], angle=0, cap=32),
        ],
        'PAGE002': [
            L(box=(30, 35, 410, 320), pl=['ŚRODKOWE', 'KANAŁY'], at=[(215, 138), (175, 265)], angle=-18, cap=50),
            L(box=(1520, 330, 2140, 815), pl=['KAPRYS', 'SUWERENA'], excl=[(1465, 740, 1600, 820)],
              at=[(1820, 510), (1740, 690)], angle=-26, cap=56),
            L(box=(35, 678, 530, 765), pl=['DO DONALA'], at=[(282, 722)], angle=0, cap=50),
            L(box=(1555, 985, 2140, 1305), pl=['POŁUDNIOWA', 'PIWNICA'], at=[(1760, 1095), (1880, 1205)], angle=-15, cap=56),
        ],
        'PAGE003': [
            L(box=(502, 111, 880, 238), pl=['DO', 'DONALA'], at=[(540, 140), (720, 200)], angle=-3, cap=40),
            L(box=(118, 1108, 434, 1292), pl=['DOLNE', 'KANAŁY'], at=[(240, 1162), (305, 1240)], angle=-12, cap=44),
        ],
        'PAGE004': [
            L(box=(1770, 155, 2070, 382), pl=['GÓRNE', 'KANAŁY'], excl=[(1655, 300, 1775, 390)],
              at=[(1895, 215), (1915, 318)], angle=-10, cap=48),
            L(box=(70, 295, 705, 715), pl=['PRZEJŚCIE', 'DO ŚRODKOWYCH', 'KANAŁÓW'], excl=[(600, 640, 830, 765)],
              at=[(365, 410), (390, 532), (420, 645)], angle=-14, cap=44),
            L(box=(1520, 758, 2046, 1080), pl=['PÓŁNOCNA', 'PIWNICA'], excl=[(1395, 880, 1545, 975)],
              at=[(1740, 838), (1785, 975)], angle=-10, cap=54),
        ],
        'PAGE005': [
            L(box=(130, 225, 506, 476), pl=['GÓRNE', 'KANAŁY'], at=[(300, 282), (320, 402)], angle=-5, cap=54),
            L(box=(1600, 195, 2122, 425), pl=['DO', 'REUBENA'], at=[(1680, 245), (1860, 370)], angle=0, cap=56),
            L(box=(1190, 900, 1925, 1346), pl=['PRZEJŚCIE', 'DO ŚRODKOWYCH', 'KANAŁÓW PRZEZ', 'PIWNICĘ'],
              excl=[(1060, 1280, 1230, 1400)],
              at=[(1530, 988), (1545, 1082), (1560, 1176), (1580, 1270)], angle=-8, cap=42),
        ],
        'PAGE006': [
            L(box=(1195, 55, 1495, 265), pl=['1. PIĘTRO'], at=[(1340, 170)], angle=-8, cap=54),
            L(box=(120, 293, 491, 533), pl=['SIEDZIBA', 'REUBENA'], at=[(300, 365), (330, 455)], angle=-12, cap=50),
            L(box=(1460, 660, 1736, 972), pl=['PARTER'], excl=[(1380, 735, 1525, 812)], at=[(1600, 860)], angle=-8, cap=56),
            L(box=(735, 1135, 1169, 1266), pl=['PIWNICA'], at=[(950, 1205)], angle=-4, cap=54),
        ],
        'PAGE007': [
            L(box=(80, 133, 459, 423), pl=['SIEDZIBA', 'DONALA'], at=[(270, 240), (300, 332)], angle=-15, cap=54),
            L(box=(300, 405, 575, 680), pl=['PARTER'], at=[(440, 590)], angle=-5, cap=54),
            L(box=(1670, 566, 2016, 777), pl=['1. PIĘTRO'], at=[(1840, 670)], angle=-8, cap=50),
            L(box=(1250, 1116, 1664, 1240), pl=['PIWNICA'], at=[(1455, 1172)], angle=-3, cap=54),
        ],
    },
    '16': {  # Wieże Magów — marker
        'PAGE001': [
            L(box=(450, 180, 628, 285), pl=['WIEŻA', 'OGNIA'], at=[(544, 204), (538, 262)], angle=0, cap=28),
            L(box=(1005, 152, 1196, 297), pl=['GŁÓWNA', 'BRAMA'], at=[(1100, 196), (1100, 263)], angle=0, cap=36),
            L(box=(1627, 166, 1779, 258), pl=['WIEŻA', 'POWIETRZA'], at=[(1703, 188), (1703, 236)], angle=0, cap=22),
            L(box=(1051, 427, 1207, 534), pl=['TWIERDZA', 'MAGÓW'], at=[(1129, 456), (1129, 508)], angle=0, cap=28),
            L(box=(630, 572, 812, 625), pl=['SCHODY'], at=[(721, 598)], angle=0, cap=30),
            L(box=(1396, 568, 1569, 618), pl=['SCHODY'], at=[(1482, 593)], angle=0, cap=30),
            L(box=(1036, 562, 1226, 646), pl=['WIEŻA', 'GŁÓWNA'], at=[(1132, 586), (1132, 626)], angle=0, cap=26),
            L(box=(1053, 771, 1247, 826), pl=['BIBLIOTEKA'], at=[(1150, 798)], angle=0, cap=28),
            L(box=(426, 1035, 617, 1144), pl=['WIEŻA', 'ZIEMI'], at=[(521, 1066), (521, 1116)], angle=0, cap=30),
            L(box=(1638, 1053, 1832, 1160), pl=['WIEŻA', 'WODY'], at=[(1735, 1081), (1735, 1131)], angle=0, cap=30),
        ],
        'PAGE002': [
            L(box=(730, 65, 1315, 173), pl=['TWIERDZA MAGÓW'], at=[(1022, 120)], angle=0, cap=66),
            L(box=(110, 487, 456, 681), pl=['DOLNA', 'BIBLIOTEKA'], at=[(262, 536), (284, 638)], angle=0, cap=50),
            L(box=(1545, 928, 1995, 1036), pl=['LOCHY'], at=[(1770, 982)], angle=0, cap=70),
            L(box=(780, 1230, 1221, 1330), pl=['PARTER'], at=[(1000, 1280)], angle=0, cap=66),
        ],
        'PAGE003': [
            L(box=(775, 108, 1384, 217), pl=['TWIERDZA MAGÓW'], at=[(1080, 162)], angle=0, cap=70),
            L(box=(296, 1228, 864, 1392), pl=['1. PIĘTRO'], at=[(595, 1305)], angle=0, cap=68),
            L(box=(1290, 1240, 1875, 1390), pl=['2. PIĘTRO'], at=[(1582, 1312)], angle=0, cap=68),
        ],
    },
    '17': {  # Pieśń jaskiń — marker
        'PAGE001': [
            L(box=(870, 100, 1272, 155), pl=['STRZEŻCIE SIĘ, BRACIA'], excl=[(870, 155, 1000, 200)],
              at=[(1050, 132)], angle=-2, cap=34),
            L(box=(895, 300, 1172, 380), pl=['1 CZŁOWIEK ZGINĄŁ'], at=[(1030, 342)], angle=-2, cap=32),
            L(box=(1724, 56, 2033, 205), pl=['BEZDENNA', 'JASKINIA', 'PŁYŃ'],
              at=[(1810, 95), (1840, 140), (1930, 185)], angle=-8, cap=32),
            L(box=(88, 503, 726, 780), pl=['BRACIA STRAŻNICY -', 'KTO PRZECIW NAM POWSTANIE,', 'POCZUJE UKŁUCIE',
              'KOLCÓW IGNORANCJI'], at=[(340, 540), (400, 605), (400, 660), (405, 715)], angle=-2, cap=32),
            L(box=(794, 605, 1164, 865), pl=['TRUDZILIŚMY SIĘ', '3 TYGODNIE, ŻEBY', 'ZBUDOWAĆ SANKTUARIUM'],
              at=[(960, 672), (980, 735), (1000, 797)], angle=-15, cap=34),
            L(box=(1828, 786, 2106, 925), pl=['ZGINĘŁO', '4 LUDZI!'], at=[(1950, 822), (1960, 885)], angle=-8, cap=38),
            L(box=(563, 1083, 957, 1273), pl=['NIESTETY, STRACILIŚMY', 'JESZCZE JEDNEGO', 'W DRODZE POWROTNEJ'],
              excl=[(890, 1180, 1000, 1240)], at=[(745, 1128), (740, 1176), (730, 1226)], angle=-12, cap=26),
            L(box=(1406, 1240, 1800, 1325), pl=['NIEZNANE'], excl=[(1650, 1270, 1800, 1325)],
              at=[(1540, 1280)], angle=-2, cap=44),
        ],
        'PAGE002': [
            L(box=(60, 65, 530, 240), pl=['PIWNICA'], at=[(290, 160)], angle=-5, cap=70),
            L(box=(1040, 562, 1228, 665), pl=['ŁAŹNIA'], at=[(1134, 616)], angle=0, cap=56),
            L(box=(490, 887, 698, 976), pl=['WINIARNIA'], at=[(594, 932)], angle=0, cap=44),
            L(box=(1318, 1036, 1531, 1137), pl=['SPIŻARNIA'], at=[(1424, 1090)], angle=0, cap=44),
        ],
        'PAGE003': [
            L(box=(443, 67, 714, 273), pl=['BIURO', 'SPRZEDAŻY', 'BILETÓW'],
              at=[(560, 120), (585, 180), (600, 240)], angle=-12, cap=40),
            L(box=(1253, 125, 1693, 327), pl=['POSTERUNEK', 'STRAŻY'], excl=[(1250, 200, 1330, 290)],
              at=[(1530, 190), (1550, 265)], angle=-10, cap=48),
            L(box=(90, 1170, 655, 1325), pl=['PARTER'], at=[(400, 1250)], angle=-2, cap=70),
        ],
        'PAGE004': [
            L(box=(85, 1150, 727, 1320), pl=['1. PIĘTRO'], at=[(440, 1235)], angle=-2, cap=70),
        ],
        'PAGE005': [
            L(box=(106, 100, 553, 338), pl=['2. PIĘTRO'], at=[(320, 220)], angle=-14, cap=70),
            L(box=(1464, 65, 1863, 204), pl=['BIBLIOTEKA'], at=[(1650, 140)], angle=-4, cap=64),
        ],
    },
}

# Strony identyczne z wcześniejszymi misjami (porównane piksel w piksel):
# misja 12 = mapa misji 6 (inna tylko pusta dolna część legendy),
# misja 13: PAGE001-003 = misja 10, Page000 = PAGE004 misji 10.
import copy  # noqa: E402
CFG['12'] = {'PAGE001': copy.deepcopy(CFG['6']['PAGE001'])}
for _p in ('PAGE001', 'PAGE002', 'PAGE003'):
    CFG['13'][_p] = copy.deepcopy(CFG['10'][_p])
CFG['13']['Page000'] = copy.deepcopy(CFG['10']['PAGE004'])


def lum(f):
    return f.astype(np.float32) @ LUMW


def darkness(rgb):
    # tło = najjaśniejsze w otoczeniu (mediana zawodzi w gęstym, grubym tekście)
    l = np.clip(lum(rgb), 0, 255).astype(np.uint8)
    bg = cv2.dilate(l, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    bg = cv2.GaussianBlur(bg.astype(np.float32), (0, 0), 12)
    return bg - l.astype(np.float32)


def is_red(rgb):
    f = rgb.astype(np.float32)
    # czerwone podkreślenia (~109,1,1); brązowy tusz (57,17,12) to nie czerwień
    return (f[..., 0] > 80) & (f[..., 1] < 0.5 * f[..., 0]) & (f[..., 0] - f[..., 1] > 50)


def old_mask(rgb, dk, lbl):
    H, W = dk.shape
    x1, y1, x2, y2 = lbl['box']
    thr = lbl.get('thr', 100 if lbl.get('font') == 'serif' else 60)  # druk jest czarny
    # 'red': napis czerwonym tuszem (TTM: BOAT!) — maska bierze TYLKO czerwień,
    # czarne kreski mapy pod napisem zostają
    if lbl.get('red'):
        f = rgb.astype(np.float32)
        nored = ~((f[..., 0] > 50) & (f[..., 0] - f[..., 1] > 35) & (f[..., 0] > 1.5 * f[..., 1]))
    else:
        nored = is_red(rgb)
    m = ((dk > thr) & ~nored).astype(np.uint8)
    # ściany/strzałki: składowe (po erozji, która rozcina cienkie mostki
    # między literą a ścianą) wystające poza ramkę
    er = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(er, connectivity=8)
    tol = 6
    wall = np.zeros((H, W), np.uint8)
    for i in np.unique(lab[y1:y2, x1:x2]):
        if i == 0:
            continue
        x, y, w, h, a = st[i]
        if x < x1 - tol or y < y1 - tol or x + w > x2 + tol or y + h > y2 + tol:
            wall[lab == i] = 1
    wall = cv2.dilate(wall, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    out = np.zeros((H, W), np.uint8)
    out[y1:y2, x1:x2] = m[y1:y2, x1:x2] & (1 - wall[y1:y2, x1:x2])
    for ex in lbl.get('excl', []):
        out[ex[1]:ex[3], ex[0]:ex[2]] = 0
    for ic in lbl.get('incl', []):
        out[ic[1]:ic[3], ic[0]:ic[2]] = m[ic[1]:ic[3], ic[0]:ic[2]]
    # histereza: dołącz jaśniejsze brzegi liter połączone z rdzeniem
    weak = np.zeros((H, W), np.uint8)
    weak[y1:y2, x1:x2] = ((dk[y1:y2, x1:x2] > thr * 0.6) & ~nored[y1:y2, x1:x2]
                          & (wall[y1:y2, x1:x2] == 0) | (out[y1:y2, x1:x2] > 0))
    for ex in lbl.get('excl', []):
        weak[ex[1]:ex[3], ex[0]:ex[2]] = 0
    near = cv2.dilate(out, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    out = (weak & near).astype(np.uint8)
    # odrzuć drobny szum
    n, lab, st, _ = cv2.connectedComponentsWithStats(out, connectivity=8)
    for i in range(1, n):
        if st[i, 4] < 12:
            out[lab == i] = 0
    return out


def deskew(mask):
    ys, xs = np.nonzero(mask)
    cx, cy = xs.mean(), ys.mean()
    pts = np.stack([xs - cx, ys - cy], 1)
    best = (-1, 0)
    for a in np.arange(-30, 30.01, 0.5):
        t = np.deg2rad(a)
        yr = -pts[:, 0] * np.sin(t) + pts[:, 1] * np.cos(t)
        hist = np.bincount((yr - yr.min()).astype(int))
        s = (hist.astype(np.float64) ** 2).sum()
        if s > best[0]:
            best = (s, a)
    return best[1], cx, cy


def lines_of(mask, ang, cx, cy, n):
    """Linie tekstu w układzie obróconym o ang (względem cx, cy).

    Litery = składowe spójne; wysokość liter = mediana wysokości składowych,
    linie = skupiska środków liter w osi Y. Zwraca (cap, [(yc, x0, x1)]).
    """
    t = np.deg2rad(ang)
    c, s = np.cos(t), np.sin(t)
    n, lab = cv2.connectedComponents(cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))), connectivity=8)
    comps = []
    for i in range(1, n):
        ys, xs = np.nonzero((lab == i) & (mask > 0))
        if len(ys) < 15:
            continue
        xr = (xs - cx) * c + (ys - cy) * s
        yr = -(xs - cx) * s + (ys - cy) * c
        comps.append((yr.min(), yr.max(), xr.min(), xr.max(), len(ys)))
    comps = np.array(comps, np.float64)
    hs = comps[:, 1] - comps[:, 0]
    ws = comps[:, 3] - comps[:, 2]
    big = hs >= 0.4 * np.percentile(hs, 90)
    letter = big & (ws <= 1.6 * hs)
    cap = float(np.median(hs[letter] if letter.sum() >= 2 else hs[big]))
    comps = comps[big]
    yc = (comps[:, 0] + comps[:, 1]) / 2
    wt = comps[:, 4]
    k = min(n, len(yc))
    cen = np.quantile(yc, (np.arange(k) + 0.5) / k)
    for _ in range(30):
        asg = np.argmin(np.abs(yc[:, None] - cen[None, :]), 1)
        cen = np.array([np.average(yc[asg == j], weights=wt[asg == j]) if (asg == j).any() else cen[j] for j in range(k)])
    lines = []
    for j in np.argsort(cen):
        sel = asg == j
        if sel.any():
            lines.append({'y': [cen[j]], 'x': list(comps[sel, 2]) + list(comps[sel, 3])})
    return cap, [(float(np.median(l['y'])), min(l['x']), max(l['x'])) for l in lines]


_fc = {}
PRE_PAGE = None  # opcjonalnie fn(page, rgb, labels) -> rgb, wołane przed prepare()
# czcionki: 'jd' — odręczny marker (domyślna), 'serif' — EB Garamond Bold z base.kpf
# (extract_maps.py kładzie ją w katalogu źródłowym; ścieżka ustawiana w run())
# 'flare' — Britannic Bold z Windows (napisy jak w misji 11); brak polskich znaków,
# więc Ś/Ć/Ń/Ź/Ż/Ą/Ę składane są z litery i akcentu (draw_text)
FONTS = {'jd': FONT, 'serif': None, 'flare': 'C:/Windows/Fonts/BRITANIC.TTF'}
_cur = ['jd']
_cmaps = {}
DECOMP = {'Ś': ('S', '´'), 'Ć': ('C', '´'), 'Ń': ('N', '´'), 'Ź': ('Z', '´'), 'Ó': ('O', '´'),
          'Ż': ('Z', '˙'), 'Ą': ('A', '˛'), 'Ę': ('E', '˛')}


def cmap():
    path = FONTS[_cur[0]]
    if path not in _cmaps:
        from fontTools.ttLib import TTFont
        _cmaps[path] = set(TTFont(path, fontNumber=0).getBestCmap())
    return _cmaps[path]


def ink_bbox(f, ch):
    """Rzeczywisty zasięg tuszu glifu względem (środek, linia bazowa);
    getbbox zwraca bzdury dla znaków odstępowych typu ´ ˙."""
    S = f.size * 3
    im = Image.new('L', (S, S), 0)
    ImageDraw.Draw(im).text((S // 2, S * 2 // 3), ch, font=f, fill=255, anchor='ms')
    ys, xs = np.nonzero(np.array(im))
    return xs.min() - S // 2, ys.min() - S * 2 // 3, xs.max() + 1 - S // 2, ys.max() + 1 - S * 2 // 3


def draw_text(d, xy, text, f, anchor):
    """Jak d.text, ale składa brakujące polskie litery z litery bazowej i akcentu."""
    cm = cmap()
    missing = [c for c in text if ord(c) not in cm]
    if not missing:
        d.text(xy, text, font=f, fill=255, anchor=anchor)
        return
    base = ''.join(DECOMP[c][0] if ord(c) not in cm else c for c in text)
    assert all(ord(c) in cm for c in base), f'czcionka nie ma znaków: {missing}'
    d.text(xy, base, font=f, fill=255, anchor=anchor)
    x, y = xy
    x0 = x - f.getlength(base) / 2 if anchor[0] == 'm' else (x - f.getlength(base) if anchor[0] == 'r' else x)
    size = f.size
    for i, c in enumerate(text):
        if ord(c) in cm:
            continue
        b, acc = DECOMP[c]
        lb = f.getbbox(b, anchor='ls')  # litera: góra = lb[1]
        cx = x0 + f.getlength(base[:i]) + (lb[0] + lb[2]) / 2
        if acc == '˛':  # ogonek pod prawym dolnym rogiem
            ab = ink_bbox(f, acc)
            ab = (ab[0] + f.getlength(acc) / 2, ab[1], ab[2] + f.getlength(acc) / 2, ab[3])  # względem lewej krawędzi
            d.text((x0 + f.getlength(base[:i]) + lb[2] - (ab[2] - ab[0]) * 0.9 - ab[0], y - ab[1] + lb[3] - 0.02 * size),
                   acc, font=f, fill=255, anchor='ls')
        else:  # kreska/kropka z Arial Black (w Britannic te glify są puste)
            af = ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf', int(size * 0.9))
            ab = ink_bbox(af, acc)
            d.text((cx - (ab[0] + ab[2]) / 2, y + lb[1] - 0.06 * size - ab[3]), acc, font=af, fill=255, anchor='ms')


def use_font(name):
    _cur[0] = name


def font(size):
    key = (_cur[0], size)
    if key not in _fc:
        _fc[key] = ImageFont.truetype(FONTS[_cur[0]], size)
    return _fc[key]


def cap_ratio():
    f = font(200)
    b = f.getbbox('EHNM', anchor='ls')
    return (b[3] - b[1]) / 200.0


def layout(lbl, mask):
    use_font(lbl.get('font', 'jd'))
    if 'at' in lbl:  # ręczny układ: środki linii (HD), kąt, wysokość liter
        ang = lbl['angle']
        cx = float(np.mean([p[0] for p in lbl['at']])); cy = float(np.mean([p[1] for p in lbl['at']]))
        t = np.deg2rad(ang)
        pos = [((x - cx) * np.cos(t) + (y - cy) * np.sin(t), -(x - cx) * np.sin(t) + (y - cy) * np.cos(t)) for x, y in lbl['at']]
        size = max(8, int(round(lbl['cap'] * lbl.get('scale', 1.15) / cap_ratio())))
        lbl['_lay'] = (ang, cx, cy, pos, [size] * len(pos))
        lbl['_x0'] = 0
        return
    ang, cx, cy = lbl.get('angle', None), None, None
    a2, cx, cy = deskew(mask)
    if ang is None:
        ang = a2
    cap, lines = lines_of(mask, ang, cx, cy, lbl.get('n', len(lbl['pl'])))
    cap *= lbl.get('scale', 0.95)
    pl = lbl['pl']
    cr = cap_ratio()
    widths_en = [l[2] - l[1] for l in lines]
    maxw = lbl.get('maxw', max(widths_en) * 1.2)
    if len(pl) == len(lines):
        pos = [((l[1] + l[2]) / 2, l[0]) for l in lines]
    else:
        ycs = [l[0] for l in lines]
        sp = float(np.mean(np.diff(ycs))) if len(ycs) > 1 else cap * 1.45
        sp = max(sp, cap * 1.3)
        ymid = (ycs[0] + ycs[-1]) / 2
        xmid = (min(l[1] for l in lines) + max(l[2] for l in lines)) / 2
        n = len(pl)
        pos = [(xmid, ymid + (i - (n - 1) / 2) * sp) for i in range(n)]
    size = cap / cr
    wmax = max(font(max(8, int(round(size)))).getlength(t) for t in pl)
    k = min(1.0, maxw / wmax)
    size = max(8, int(round(size * k)))
    if len(pl) != len(lines) and k < 1:
        ymid = np.mean([p[1] for p in pos])
        pos = [(p[0], ymid + (p[1] - ymid) * max(k, 0.75)) for p in pos]
    lbl['_lay'] = (ang, cx, cy, pos, [size] * len(pl))
    lbl['_x0'] = min(l[1] for l in lines)


def render_alpha(lbl, shape):
    use_font(lbl.get('font', 'jd'))
    ang, cx, cy, pos, sizes = lbl['_lay']
    H, W = shape
    canvas = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(canvas)
    left = lbl.get('align') == 'left'
    for (x, y), s, t in zip(pos, sizes, lbl['pl']):
        f = font(s)
        b = f.getbbox('EHNM', anchor='ls')
        base = y + (b[3] - b[1]) / 2  # środek wersalików na y
        sw = int(round(s * lbl.get('bold', 0.025)))
        if left:
            xl = x if 'at' in lbl else lbl['_x0']
            draw_text(d, (cx + xl / lbl.get('xscale', 1.0), cy + base), t, f, 'ls')
        elif lbl.get('align') == 'right':
            draw_text(d, (cx + x / lbl.get('xscale', 1.0), cy + base), t, f, 'rs')
        else:
            draw_text(d, (cx + x, cy + base), t, f, 'ms')
    a = np.array(canvas, np.float32) / 255
    if lbl.get('xscale', 1.0) != 1.0:  # rozciągnięcie w poziomie wokół cx
        xs = float(lbl['xscale'])
        a = cv2.warpAffine(a, np.float32([[xs, 0, cx * (1 - xs)], [0, 1, 0]]), (W, H), flags=cv2.INTER_LINEAR)
    if lbl.get('shear'):  # fałszywa kursywa: pochylenie wokół (cx, cy)
        sh = float(lbl['shear'])
        S = np.float32([[1, -sh, sh * cy], [0, 1, 0]])
        a = cv2.warpAffine(a, S, (W, H), flags=cv2.INTER_LINEAR)
    M = cv2.getRotationMatrix2D((float(cx), float(cy)), -ang, 1.0)
    a = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR)
    r = int(round(sizes[0] * lbl.get('bold', 0.02 if lbl.get('font', 'jd') == 'jd' else 0)))
    if r > 0:
        a = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    return cv2.GaussianBlur(a, (0, 0), 0.6)


def prepare(rgb, labels):
    dk = darkness(rgb)
    H, W = dk.shape
    allm = np.zeros((H, W), np.uint8)
    for lbl in labels:
        m = old_mask(rgb, dk, lbl)
        assert m.sum() > 50, lbl['pl']
        lbl['_old'] = m
        layout(lbl, m)
        lbl['_alpha'] = render_alpha(lbl, (H, W))
        sel = m > 0
        core = dk[sel] >= np.percentile(dk[sel], 80)
        lbl['_ink'] = np.median(rgb[sel][core].astype(np.float32), axis=0)
        allm |= m
    # maska do zamalowania: tusz + otoczka antyaliasingu
    ins = cv2.dilate(allm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    # 'keep': prostokąty, w których nic nie jest zamalowywane (kreski mapy dotykające napisu)
    for lbl in labels:
        for x1, y1, x2, y2 in lbl.get('keep', []):
            ins[y1:y2, x1:x2] = 0
    return ins


T = 160
_grain = {}


def make_grain(rgb, ins):
    """Kafel ziarna pergaminu z najczystszego, najbardziej płaskiego fragmentu strony."""
    f = rgb.astype(np.float32)
    dk = darkness(rgb)
    bad = (cv2.dilate(ins, np.ones((25, 25), np.uint8)) > 0) | (dk > 60) | (lum(f) < 60)
    lo = cv2.GaussianBlur(lum(f), (0, 0), 10)
    H, W = bad.shape
    best = None
    for lim in (0.002, 0.02, 0.1, 1.0):  # mocno zadrukowane strony: luzuj warunek
        for y in range(40, H - T - 40, 32):
            for x in range(40, W - T - 40, 32):
                if bad[y:y + T, x:x + T].mean() > lim:
                    continue
                sc = lo[y:y + T, x:x + T].std()
                if best is None or sc < best[0]:
                    best = (sc, x, y)
        if best is not None:
            break
    _, x, y = best
    hp = f - cv2.GaussianBlur(f, (0, 0), 4)
    _grain['tile'] = np.clip(hp[y:y + T, x:x + T], -10, 10)
    print('  ziarno z', x, y)


def grain_at(hole, off):
    ys, xs = np.nonzero(hole)
    out = np.zeros(hole.shape + (3,), np.float32)
    t = _grain['tile']
    out[ys, xs] = t[(ys + off[1]) % T, (xs + off[0]) % T]
    return out


def edit(rgb, labels, ins_page, off=(0, 0), grow=0):
    ox, oy = off
    h, w = rgb.shape[:2]
    sl = (slice(oy, oy + h), slice(ox, ox + w))
    ins = ins_page[sl].copy()
    if grow:
        ins = cv2.dilate(ins, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (grow, grow)))
        red = cv2.dilate(is_red(rgb).astype(np.uint8), np.ones((3, 3), np.uint8))
        dark = cv2.dilate((darkness(rgb) > 60).astype(np.uint8), np.ones((5, 5), np.uint8))
        ins = (ins & (1 - red) & (1 - dark)) | ins_page[sl]
    out = rgb.astype(np.float32)
    if ins.any():
        inp = cv2.inpaint(rgb, ins, 9, cv2.INPAINT_TELEA).astype(np.float32)
        g = grain_at(ins > 0, (ox, oy))
        soft = cv2.GaussianBlur(ins.astype(np.float32), (0, 0), 1.2)[..., None]
        out = out * (1 - soft) + (inp + g) * soft
    paper = cv2.GaussianBlur(out, (0, 0), 6)
    tex = np.clip(out / np.maximum(paper, 1), 0.85, 1.15)
    for lbl in labels:
        a = lbl['_alpha'][sl][..., None]
        if a.max() <= 0:
            continue
        if lbl.get('_glow') is not None and off == (0, 0) and not grow:
            # nowa poświata wokół nowego tekstu (profil wyuczony ze starej, TTM)
            prof, gc = lbl['_glow']
            dn = cv2.distanceTransform((lbl['_alpha'] < 0.3).astype(np.uint8), cv2.DIST_L2, 5)
            gn = np.interp(dn, np.arange(len(prof)), prof, right=0).astype(np.float32)
            gn = cv2.GaussianBlur(gn, (0, 0), lbl.get('glow_blur', 2))[..., None]
            out = out + gn * (gc[None, None, :] - out)
            paper = cv2.GaussianBlur(out, (0, 0), 6)
            tex = np.clip(out / np.maximum(paper, 1), 0.85, 1.15)
        ink = lbl['_ink'][None, None, :] * tex
        out = out * (1 - a) + ink * a
    return np.clip(out, 0, 255).astype(np.uint8)


def run(miss, src, dst):
    FONTS['serif'] = os.path.join(src, 'EBGaramond-Bold.ttf')
    os.makedirs(dst, exist_ok=True)
    for page, all_labels in CFG[miss].items():
        # etykiety z 'ov' są tylko na nakładce (współrzędne lokalne nakładki)
        labels = [l for l in all_labels if 'ov' not in l]
        ov_labels = [l for l in all_labels if 'ov' in l]
        img = np.array(Image.open(os.path.join(src, page + '.dds')).convert('RGBA'))
        rgb = np.ascontiguousarray(img[..., :3])
        if PRE_PAGE is not None:  # np. usunięcie starej poświaty (ttmmap.py)
            rgb = np.ascontiguousarray(PRE_PAGE(page, rgb, labels))
            img[..., :3] = rgb
        ins = prepare(rgb, labels)
        make_grain(rgb, ins)
        po = img.copy()
        po[..., :3] = edit(rgb, labels, ins)
        if labels:  # strona bez napisów (tylko nakładki) — zostaje oryginalna
            Image.fromarray(po).save(os.path.join(dst, page + '.png'))
        dbg = rgb.copy()
        for lbl in labels:
            dbg[lbl['_old'] > 0] = (0, 200, 255)
        Image.fromarray(dbg).resize((rgb.shape[1] // 2, rgb.shape[0] // 2)).save(os.path.join(dst, 'dbg_' + page + '.png'))
        Image.fromarray(po[..., :3]).resize((rgb.shape[1] // 2, rgb.shape[0] // 2)).save(os.path.join(dst, 'prev_' + page + '.png'))
        num = page[-3:]
        ra = os.path.join(src, f'P{num}RA.BIN')
        if not os.path.exists(ra):  # strona bez nakładek pomieszczeń
            print('OK', page, '(bez nakładek)')
            continue
        rects = open(ra, 'rb').read()
        for i in range(len(rects) // 8):
            x1, y1, x2, y2 = struct.unpack_from('<4H', rects, i * 8)
            name = f'P{num}R{i:03d}'
            r = np.array(Image.open(os.path.join(src, name + '.dds')).convert('RGBA'))
            ox, oy = x1 * 4, y1 * 4
            hh, ww = r.shape[:2]
            mine = [l for l in ov_labels if l['ov'] == name]
            if (not mine and not ins[oy:oy + hh, ox:ox + ww].any()
                    and not any(l['_alpha'][oy:oy + hh, ox:ox + ww].max() > 0 for l in labels)):
                continue  # nakładka bez napisów — bez zmian
            own = r.copy()
            own[..., :3] = edit(np.ascontiguousarray(r[..., :3]), labels, ins, (ox, oy), grow=11)
            pi, pe = img[oy:oy + hh, ox:ox + ww], po[oy:oy + hh, ox:ox + ww]
            same = (np.abs(r[..., :3].astype(int) - pi[..., :3].astype(int)).max(-1) <= 8).astype(np.float32)
            zone = cv2.dilate(ins[oy:oy + hh, ox:ox + ww], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
            red = is_red(r[..., :3]).astype(np.float32)
            same = same * (1 - zone * (1 - red))  # w strefie napisów — zamalowanie z samej nakładki
            same = cv2.GaussianBlur(same, (0, 0), 1.0)[..., None]
            o = own.astype(np.float32)
            o[..., :3] = own[..., :3] * (1 - same) + pe[..., :3] * same
            if mine:  # napisy występujące tylko na tej nakładce
                o = np.clip(o, 0, 255).astype(np.uint8)
                orgb = np.ascontiguousarray(o[..., :3])
                oins = prepare(orgb, mine)
                o[..., :3] = edit(orgb, mine, oins, (0, 0))
            Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(os.path.join(dst, name + '.png'))
            print('  nakładka', name)
        print('OK', page)


if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], sys.argv[3])
