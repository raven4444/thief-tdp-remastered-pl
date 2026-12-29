# Changelog

## 1.4.1 — 2026-12-29

### Tłumaczenie

- Mapa z położeniem talizmanów w misji „Nawiedzona Katedra” po polsku
  (wcześniej angielska).
- Ujednolicone nazwy i terminy w dialogach, książkach i celach misji:
  - zakon Keeperów to wszędzie „Opiekunowie” (miejscami byli „Strażnicy”),
  - „Kamienny Targ” zamiast „Skalny Targ”,
  - „Mistrz Odlewnik” zamiast „Mistrz Forger” i „Mistrz Kowal”,
  - „Odwieczny Ogień” zamiast „Odwieczne Płomienie”,
  - „Magowie Dłoni” zamiast „Dłoń Magów”,
  - „Dolne Miasto” zamiast „Śródmieście”,
  - odmiana nazwy miasta Cyric („do Cyriku”), „trowiański” zamiast
    „throviański”.
- Poprawki w księgach i listach misji „Gildia Złodziei” („Działka” zamiast
  „Premia”, sędzia Gilby, Reuben zamiast Rueben) oraz literówka w imieniu
  Raputo.
- Interfejs: „Cele” zamiast „Zadania”, „Odprawa” zamiast „Wprowadzenie”.
- Skarbiec: te same poprawki w opisach nieużywanych nagrań.

### Narzędzia

- `glossary/` — glosariusz EN→PL (669 terminów) i zasady stylu, przygotowane
  z myślą o tłumaczeniu z pomocą LLM.
- `tools/textures/hdsign.py` — obsługa mapy talizmanów z książki `keepmap`.

## 1.4 — 2026-12-15

### Tłumaczenie

- Kampania **The Tarnished Mirror** (misje 21–24): napisy dialogów i opisy
  dźwięków, książki, listy i tabliczki, cele misji, nazwy i opisy przedmiotów,
  tytuły misji („Samotny statek w porcie”, „Dalekie pływy”, „Szepczące rafy”,
  „Niezgłębione otchłanie”), opis kampanii i osiągnięcia. Nazwa kampanii
  zostaje angielska, głosy postaci są oryginalne.
- Mapy misji The Tarnished Mirror po polsku, razem z podświetleniami
  pomieszczeń (tylko przy języku polskim).
- Napisy do filmów The Tarnished Mirror (`movies\thief-ttm\*_pl.srt`): odprawy
  misji 21–24, wstęp i scena końcowa, łącznie z cytatami z plansz.
- Opcjonalny dodatek: filmy The Tarnished Mirror z polskim tekstem w obrazie
  (osobny release `filmy-ttm`) oraz skrypty `filmy-ttm-pl.cmd` (Windows)
  i `filmy-ttm-pl.sh` (Linux / Steam Deck), które je instalują i przywracają
  oryginały.
- Uzupełnione 4 brakujące tłumaczenia w misji „Gildia Złodziei”.
- README: opcjonalne napisy bez kropek i nazw postaci, z kolorami.

### Narzędzia

- `tools/maps/ttmmap.py` — mapy The Tarnished Mirror (z ukrytego moda
  `ttm_hd.kpf`), w tym napisy obecne tylko na nakładkach pomieszczeń.
- `tools/movies/ttmsegs.py`, `tools/movies/ttmcards.py` — odczyt polskich
  napisów z filmów z wypalonym tekstem.
- `hook/README.md` — opis działania proxy DLL.

## 1.3 — 2026-12-05

### Tłumaczenie

- Polskie napisy do filmów (`movies\*_pl.srt`): odprawy misji 1–7 i 9–17
  oraz przerywniki `cs06`, `cs11`, `cs14`. Tekst odczytany z napisów wypalonych
  w filmach *Thief Antologia*, łącznie z cytatami z plansz na początku odpraw
  i kwestiami, których brakuje w angielskich napisach remastera.
  „Strażnik” (Keeper) zmieniony na „Opiekun”, jak w reszcie spolszczenia.
- Skarbiec (Vault) po polsku: nazwy działów, opisy grafik, wydań, czasopism,
  filmów i nieużywanych kwestii głosowych (3202 teksty). Kwestie, które są
  w grze, mają tekst z polskich napisów. Działa tylko przy języku polskim.
- Tytuł misji 1 zmieniony na „Szkolenie Opiekuna”.
- Ekran ostrzeżenia o epilepsji przy starcie gry po polsku (tylko przy języku
  polskim).
- Poprawione napisy: 6 kwestii, które zostały po angielsku (m.in. Młotodzierżcy
  przy świeczniku w „W przebraniu”), błędne tłumaczenia (m.in. błogosławieństwa
  Młotodzierżców, „Jestem nietknięty”, „Nie ma łyżki”) i literówki
  („Murus”, „Ramireza”).

### Narzędzia

- `gamefiles/` — luźne pliki kopiowane 1:1 do folderu gry.
- `tools/movies/` — wykrywanie wypalonych napisów w filmach Antologii
  i składanie plików `.srt`.
- `tools/vault/` — tłumaczenie Skarbca (tabela EN→PL, generowanie JSON-ów).
- `tools/warn/` — polski ekran ostrzeżenia o epilepsji.

### Zmiany

- Hook montuje dodatkowo `lang\<język>\*.kpf` według języka gry (`g_language`
  z `kexengine.cfg`) — miejsce na pliki, które mają być polskie tylko przy
  języku polskim (Skarbiec).
- Mapy misji przeniesione do podfolderu języka polskiego
  (`intrface/missN/pl/` zamiast `english/`): polskie mapy pokazują się tylko
  przy języku polskim, po przełączeniu gry na angielski wracają oryginalne.
- To samo dla znaków w więzieniu Cragscleft (`fam/mine/pl/`, `fam/_ND/mine/pl/`).
  Pozostałe tekstury nie mają podfolderów języka i są polskie niezależnie
  od wybranego języka.

## 1.2 — 2026-12-05

### Tłumaczenie

- Polskie tekstury z napisami (mod `thief_pl_mod`, tekstury HD z remastera):
  - znaki w więzieniu Cragscleft: FABRYKA, KOSZARY, KOPALNIA, WIĘZIENIE,
    POZIOM 1/2, BLOK 1–4,
  - tabliczki ulic: ul. Starodala, Katedralna, Targowa, de Perrina, Rubina
    (nazwy jak na mapach),
  - napis „kasa biletowa” w Operze,
  - kratka „KANAŁ”, skrzynka „WYSOKIE NAPIĘCIE”, przełączniki wł./wył.,
  - słoiki MĄKA, SÓL, CUKIER,
  - afisz „Złodziej i jego żona”.
- List gończy i tabliczka „Cela blok 4” (brak wersji HD w remasterze) —
  polskie napisy według starego spolszczenia.

### Narzędzia

- `tools/textures/` — podmiana napisów na teksturach HD (zamazanie angielskiego
  tekstu, polski tekst w stylu oryginału, kodowanie BC7).

## 1.1 — 2026-12-04

### Tłumaczenie

- Polskie napisy na mapach misji (mod `thief_pl_mod`, mapy HD z remastera):
  misje 1–7, 10–13, 15–17; teksty według *Thief Antologia*.
  Misja 18 — polska mapa z *Thief Antologia* (brak wersji HD).
  Misje 8, 9 i 14 nie mają napisów na mapach.

### Narzędzia

- `tools/maps/` — wypakowywanie, podmiana napisów i kodowanie map HD (BC7).

## 1.0 — 2026-12-04

Pierwsze wydanie.

### Tłumaczenie

- Teksty przeniesione z polskiego wydania **Thief Antologia** wraz z poprawkami
  społeczności [thief-forum.pl](https://thief-forum.pl):
  - interfejs i menu ze starej gry (`intrface`): ustawienia, sterowanie, zapis/wczytywanie,
    podsumowanie misji, sklep, mapa,
  - cele misji 1–18,
  - książki, listy i notatki (184 teksty),
  - nazwy i opisy przedmiotów, tytuły misji, podpowiedzi (`strings`),
  - napisy dialogów (ok. 2400 kwestii).
- Nowe tłumaczenia treści dodanych w remasterze:
  - menu remastera (`rmlui`): ustawienia obrazu, dźwięku i sterowania, mody, skarbiec,
    statystyki, okna dialogowe, przypisania klawiszy,
  - osiągnięcia (nazwy i opisy),
  - brakujące teksty interfejsu (m.in. poziom trudności „Niemożliwy”, szybki zapis,
    dodatkowe przypisania klawiszy),
  - podpowiedzi sterowania i komunikaty o celach,
  - napisy dla kwestii, których nie obejmowało stare tłumaczenie: odzywki strażników,
    Młotodzierżców, służby i złodziei, uwagi Garretta, opisy dźwięków
    w stylu napisów dla niesłyszących (np. „(kaszle)”), imiona mówców.
- Poprawki błędów ze starego tłumaczenia (m.in. nazwa przedmiotu „Młot”, brakujące
  cudzysłowy w plikach źródłowych).
- Bez tłumaczenia (zostają po angielsku): kampania **The Tarnished Mirror**,
  etykiety po System Shock 2, nazwy języków, okrzyki typu „Aaargh!”.

### Instalacja

- Proxy `D3DCOMPILER_47.dll` montujące `lang\thief_pl.kpf` przy starcie gry —
  polski jest dostępny jako zwykły język w ustawieniach, bez modyfikowania plików gry.
- Log diagnostyczny `lang\langhook.log`.
- Czcionki z polskimi znakami.
- Automatyczne budowanie paczki i dołączanie zipa do release'u na GitHubie.
