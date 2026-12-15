# Mapy HD po polsku

Narzędzia do podmiany napisów na mapach misji z remastera. Gotowe pliki trafiają
do `modfiles/intrface/missN/pl/` i są pakowane do `mods/thief_pl_mod.kpf`.

Podfolder `pl` to kod języka gry (`g_language "pl"`, w silniku Dark
`language $kexlang`). Silnik szuka każdego pliku najpierw w `missN/pl/`,
a gdy go tam nie ma — w `missN/english/`. Dzięki temu polskie mapy pokazują się
tylko przy języku polskim; po przełączeniu gry na angielski wracają oryginalne.

## Skąd gra bierze mapy

- Mapy HD są w ukrytym, wbudowanym modzie `mods/thiefee.kpf` (zip bez kompresji,
  1,3 GB), ścieżka `intrface/missN/english/`. Przykrywają stare PCX 552×360
  z `thief.kpf`.
- Pliki na misję:
  - `PAGEnnn.dds`: strona mapy, 2208×1440;
  - `PnnnRxxx.dds`: nakładki pomieszczeń, czyli wycinki strony z podświetleniem;
  - `PnnnRA.BIN`: prostokąty nakładek, `uint16 x1,y1,x2,y2` little-endian.
- Prostokąty w `PnnnRA.BIN` są w skali 552×360. Pozycja nakładki na stronie HD to
  `(x1*4, y1*4)`, a jej rozmiar to `(x2-x1)*4 × (y2-y1)*4`.
- Format plików: DDS z nagłówkiem DX10, `BC7_UNORM` (DXGI 98), pełne mipmapy.
  Pillow ≥ 12 czyta BC7, ale nie zapisuje go. Do zapisu jest `texconv`
  (DirectXTex), który zostawia mipmapy:
  `texconv -nologo -y -f BC7_UNORM -m 0 -o <katalog> <png...>`.
- `thief_pl_mod` musi się ładować **po** `thiefee` (kolejność w menu Mody).
- Wzorcowe polskie teksty map są w Thief Antologia (stare PCX
  `intrface/missN/english/page*.pcx`).

## Dwa style napisów

| styl | misje | skrypt | czcionka |
|---|---|---|---|
| drukowane kapitaliki z jasną poświatą | 1 | `glowmap.py` | MarcellusSC-Regular (z `base.kpf`) |
| odręczny marker, bez poświaty, czasem czerwone podkreślenia | 2, 3 | `handmap.py` | `hook/hookfiles/fonts/j.d.ttf` (nasza wersja z polskimi znakami) |

| druk szeryfowy (nazwy ulic, plany pięter) | 7, 10 | `handmap.py` z `font='serif'` | EB Garamond Bold (z `base.kpf`) |
| gruby krój z rozszerzanymi końcami kresek (Katedra) | 11 | `handmap.py` z `font='flare'`, `xscale=1.3` | Britannic Bold (Windows); brakujące Ś/Ć/Ń/Ź/Ż/Ą/Ę składane z akcentów, Ł niedostępne |

Misja 12 ma tę samą mapę co 6, a strony 1–3 i `Page000` misji 13 to strony misji 10. Ustawienia są skopiowane w `CFG`, na końcu definicji.
Misja 18 nie ma mapy HD; gra bierze stare PCX z `thief.kpf`, więc w `modfiles/intrface/miss18` leżą polskie PCX z Antologii (tylko pliki różne od angielskich).
Misja 8 nie ma mapy. Mapy misji 9 i 14 mają same rysunki, bez czytelnego tekstu. Antologia nie
ma map dla misji 9 i 10, więc teksty bierz z `loc_polish.txt` (np.
`[strings/titles]`, cele misji, książki).

Przy nowej misji najpierw obejrzyj strony i sprawdź, który styl pasuje.

## Kolejność pracy

```sh
G="C:/Program Files (x86)/Steam/steamapps/common/Thief The Dark Project Remastered"
python tools/maps/extract_maps.py "$G" 4 work/m4          # DDS + podglądy v_PAGE*.png
python tools/maps/inspect_page.py work/m4/PAGE001.dds work/m4/grid1.png   # siatka + ramki
python tools/maps/scan_overlays.py work/m4                # napisy tylko na nakładkach
#   -> dopisz etykiety misji do CFG w handmap.py / glowmap.py
python tools/maps/handmap.py 4 work/m4 work/o4            # PNG + dbg_/prev_ podglądy
python tools/maps/encode_maps.py work/o4 4 path/to/texconv.exe
sh build.sh
```

`work/` jest poza repo, więc nie commituj go. Do repo idą tylko DDS w `modfiles/`.

Podglądy:
- `prev_PAGEnnn.png`: wynik w połowie rozdzielczości;
- `dbg_PAGEnnn.png`: maska starego tekstu na niebiesko. Wszystko, co niebieskie, zostanie zamalowane;
- nakładki najlepiej sprawdzić, wklejając je na stronę w pozycji z `RA.BIN`.

## handmap.py: konfiguracja etykiety

Etykieta to `dict` w `CFG[misja][strona]`. Współrzędne są w pikselach strony HD.

- `box=(x1,y1,x2,y2)`: ramka starego napisu. Ramka:
  - powinna objąć wszystkie litery;
  - nie powinna obejmować ścian, strzałek ani krzyżyków.
- `pl=[...]`: polskie linie.
- `excl=[(x1,y1,x2,y2), ...]`: prostokąty wyłączone z maski (strzałki,
  krzyżyki, kawałki ścian w ramce).
- `incl=[...]`: prostokąty, w których brane są wszystkie ciemne piksele (litery
  sklejone ze ścianą, których automat nie odróżnia).
- `thr`: próg ciemności tuszu, domyślnie 60. Dla jasnego, brązowego tuszu daj 40–45.
- **Układ ręczny (zalecany):** podaj trzy klucze naraz:
  - `at=[(x,y), ...]`: środek każdej polskiej linii;
  - `angle`: kąt w stopniach; ujemny, gdy tekst wznosi się w prawo;
  - `cap`: wysokość wersalików w px, mnożona przez `scale` (domyślnie 1.15).

  Z `align='left'` współrzędna `x` w `at` oznacza początek linii.
  Liczby odczytuj z siatki `inspect_page.py`.
- **Układ automatyczny** (bez `at`): kąt z prostowania maski, linie liczone
  k-means po środkach liter. `n` ustawia liczbę linii oryginału, `maxw`
  maksymalną szerokość. Działa dla prostych etykiet, ale bywa niestabilny,
  bo zmiana maski potrafi go rozsypać. Dlatego w misjach 2–3 wszystko jest
  ustawione ręcznie.
- `bold`: pogrubienie jako ułamek rozmiaru czcionki, domyślnie 0.02.
- `font='serif'`: EB Garamond Bold zamiast markera. Domyślny `thr` wynosi
  wtedy 100 (czarny druk). Na jaskrawym tle, jak w misji 7, daj 130, żeby nie
  łapać kropek dróg.
- `align='right'`: `x` w `at` oznacza koniec linii.
- `xscale`: rozciągnięcie w poziomie (np. 1.3 dla wąskiego Britannic).
- `shear`: fałszywa kursywa (np. 0.22 dla „mapa sporządzona przez RS”).
- `ov='PnnnRxxx'`: napis występuje tylko na tej nakładce, nie na stronie
  (np. „WHERE AM I?” w misji 4). `box` i `at` podajesz wtedy we
  współrzędnych lokalnych nakładki. Takie napisy wyłapiesz, porównując
  ciemne piksele nakładki z odpowiadającym jej miejscem na stronie.

Jak działa:
1. Maska starego tuszu:
   - ciemność liczona względem najjaśniejszego otoczenia;
   - bez czerwieni;
   - bez składowych wystających poza ramkę (ściany), liczonych po erozji, która rozcina mostki litera–ściana;
   - plus histereza do 4 px wokół liter.
2. Zamalowanie: `cv2.inpaint` plus ziarno z kafla czystego pergaminu.
3. Polski tekst w kolorze tuszu pobranym z oryginału. Ziarno papieru przenika przez tusz.
4. Nakładki:
   - ta sama obróbka;
   - poza strefą napisów biorą piksele ze strony;
   - w strefie napisów zamalowanie idzie z samej nakładki, inaczej na niebieskim podświetleniu zostaje beżowy ślad;
   - czerwone podkreślenia zostają.

## glowmap.py: konfiguracja etykiety

- `box`: ramka angielskiego tekstu.
- `en`: angielskie linie, używane do pomiaru wysokości liter.
- `pl`: polskie linie.
- `avail=(x1,x2)`: dostępna szerokość.
- `reglow=False`: zostaw starą poświatę i dołóż tylko brakującą. Dobre dla
  szerokich napisów przy krawędzi, np. tytuł strony.

Kapitaliki: małe litery w `pl` wychodzą jako kapitaliki, a wielkie jako duże kapitały.

## Znane pułapki

- `ImageDraw.text(stroke_width=...)` gubi akcenty (Ś, Ć) w `j.d.ttf`.
  Pogrubiaj dylatacją alfy, tak jak robi to `handmap.py`.
- Brązowy tusz (np. „LEVEL 1”, ~57,17,12) wygląda jak czerwień. Filtr
  podkreśleń łapie tylko R > 80 i G < R/2.
- Litery dotykające ścian: dodaj `incl` i `excl`. Ślady przy ścianach
  najprościej poprawić ręcznie w GIMP-ie na PNG, a potem zakodować `encode_maps.py`.
- Przy poświacie (styl misji 1) ciemny „pierścień” w profilu to cienie ścian, a nie
  część efektu. Kolor tła bierz tylko z pergaminu tego samego pomieszczenia.

## The Tarnished Mirror (misje 21–24)

Mapy TTM gra bierze z ukrytego moda `mods/ttm_hd.kpf` (`intrface/missN/english/`,
DDS BC7 2208×1440). Po wybraniu FM silnik dokłada `ttm_hd` **za** modami
użytkownika, więc nasz `thief_pl_mod` przegrywa. Dlatego polskie mapy TTM leżą
w `hook/hookfiles_pl/ubermod/intrface/missN/pl/` (→ `lang/pl/thief_pl.kpf`):
`kpf:/ubermod/` ma pierwszeństwo przed wszystkimi modami.

Nakładki pomieszczeń TTM to całe strony z podświetlonym pokojem (prostokąt
w `PkkkRA.BIN` = 0,0,552,360). `ttmmap.py encode` przycina je do podświetlenia
i zapisuje własny `PkkkRA.BIN` w `pl/` (sprawdzone w grze; 417 MB → 88 MB).

```sh
G="C:/Program Files (x86)/Steam/steamapps/common/Thief The Dark Project Remastered"
python tools/maps/ttmmap.py extract "$G" 21 work/ttm/hd21
python tools/maps/ttmmap.py run 21 work/ttm/hd21 work/ttm/o21 [strony...]   # nadpisuje o21!
python tools/maps/ttmmap.py apply 21 PAGE001 poprawiona.png                # poprawki z Photoshopa
python tools/maps/ttmmap.py encode 21 work/ttm/o21 path/to/texconv.exe
sh build.sh
```

Etykiety jak w `handmap.py`; dodatkowo `keep=[...]` (prostokąty, których nie
zamalowujemy, np. kreski mostu), `red=True` (czerwony tusz — maska bierze tylko
czerwień) i `glow=True` (jasna plama pod napisem: stara usuwana kolorem podłogi,
nowa rysowana wokół polskiego tekstu). Czcionki: Segoe Print Bold z pochyleniem
(komiksowa kursywa), `j.d` (cienki marker), Gabriola + Palatino (misja 23).

Niektóre napisy są **tylko na nakładce**, nie na stronie: „Cove” (misja 23,
`P002R001`) i „Where am I?” (misja 24, `P001R001`) na niebieskiej plamie. Etykiety
na stronie ich nie obejmują, więc są osobno w `OVL` w `ttmmap.py`: stary napis
wewnątrz niebieskiego podświetlenia jest zamalowywany (inpaint), a nowy rysowany
w punkcie `at` (`cap`, `bold`, `shear`, `angle`). `propagate` (czyli `run` i `apply`)
robi to automatycznie; same napisy na gotowych nakładkach: `ttmmap.py ovl <misja>`.
