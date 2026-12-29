# Spolszczenie Thief: The Dark Project Remastered

Polska wersja językowa do **Thief: The Dark Project Remastered** (Nightdive Studios).

Spolszczenie bazuje na tłumaczeniu z polskiego wydania **Thief Antologia** oraz licznych
poprawkach stworzonych przez społeczność zrzeszoną na forum
[thief-forum.pl](https://thief-forum.pl).

Treści dodane w remasterze, których nie było w oryginalnym tłumaczeniu, zostały
przetłumaczone na nowo.

## Instalacja

1. **[Pobierz najnowszą wersję](https://github.com/raven4444/thief-tdp-remastered-pl/releases/latest/download/thief-tdp-remastered-pl.zip)**
2. Rozpakuj zawartość zipa do folderu gry — tam, gdzie leży `Thief1Remastered.exe`.
   Domyślnie w Steam:
   `C:\Program Files (x86)\Steam\steamapps\common\Thief The Dark Project Remastered`

   Po rozpakowaniu folder gry powinien zawierać:
   ```
   Thief1Remastered.exe
   D3DCOMPILER_47.dll
   lang\thief_pl.kpf
   mods\thief_pl_mod.kpf
   movies\b01_pl.srt  (i pozostałe napisy do filmów *_pl.srt)
   ```
3. Uruchom grę — powinna od razu wystartować po polsku. Jeśli nie, wybierz
   **Polski** w *Options → Game → Language*.
4. Włącz mod `thief_pl_mod` (polskie mapy misji i tekstury z napisami) w menu **Dodatki → Mody**.
   Najlepiej ustaw go jako ostatni na liście.

### Steam Deck / Linux (Proton)

1. Wypakuj zip do folderu gry tak samo jak na Windowsie. Folder gry otworzysz
   w Steamie: gra → **⚙ → Zarządzaj → Przeglądaj pliki lokalne**
   (na Steam Decku w trybie pulpitu).
2. W Steamie: gra → **⚙ → Właściwości → Ogólne → Opcje uruchamiania** wpisz:
   ```
   WINEDLLOVERRIDES="d3dcompiler_47=n,b" %command%
   ```
   Bez tego Proton może użyć własnej biblioteki `d3dcompiler_47` zamiast tej
   ze spolszczenia i polski język się nie pojawi.
3. Uruchom grę i wybierz **Polski** w *Options → Game → Language*, potem
   zrestartuj grę (Skarbiec przełącza się na polski dopiero po restarcie).

Czy spolszczenie się załadowało, sprawdzisz w pliku `lang/langhook.log`
w folderze gry — powinien powstać przy każdym uruchomieniu.

### Opcjonalnie: filmy The Tarnished Mirror z polskim tekstem w obrazie

Filmy kampanii **The Tarnished Mirror** mają w obrazie angielski tekst: plansze
z cytatami na początku briefingów i wstęp. Spolszczenie dodaje do nich polskie
napisy, ale angielskie plansze nadal widać pod spodem. Osobna paczka zawiera
te same filmy z polskim tekstem wpisanym w obraz (ok. 180 MB). Paczka podmienia
pliki gry, więc polski tekst w filmach zobaczysz w każdej wersji językowej.

**Skryptem (zalecane).** Skrypt zrobi kopię oryginalnych filmów, pobierze
i wgra polskie. Przy kolejnym uruchomieniu zaproponuje przywrócenie oryginałów
albo ponowną instalację.

- **Windows:** uruchom dwuklikiem `filmy-ttm-pl.cmd` z folderu gry (jest
  w paczce spolszczenia).
- **Linux / Steam Deck:** uruchom `filmy-ttm-pl.sh` z folderu gry (dwuklik
  w menedżerze plików albo `bash filmy-ttm-pl.sh` w terminalu).

Oba skrypty możesz też pobrać osobno z
[release'u z filmami](https://github.com/raven4444/thief-tdp-remastered-pl/releases/tag/filmy-ttm).
Jeśli skrypt nie leży w folderze gry, sam poszuka gry w bibliotekach Steama
albo zapyta o folder.

**Ręcznie.**

1. Zrób kopię plików `b21`, `b22`, `b23`, `b24`, `cs24` i `intro` (`.webm`
   i `_pl.srt`) z folderu `movies\thief-ttm` w folderze gry.
2. **[Pobierz filmy](https://github.com/raven4444/thief-tdp-remastered-pl/releases/download/filmy-ttm/thief-ttm-filmy-pl.zip)**
   i rozpakuj zip do folderu gry, zastępując istniejące pliki.

Paczka zawiera też puste pliki `*_pl.srt` dla tych filmów, żeby napisy nie
dublowały tekstu z obrazu. Po aktualizacji spolszczenia zainstaluj więc filmy
ponownie (w skrypcie opcja „zainstaluj ponownie”), bo spolszczenie przywraca
pełne napisy.

Oryginalne filmy przywrócisz skryptem, z własnej kopii albo w Steamie:
gra → **⚙ → Właściwości → Zainstalowane pliki → Sprawdź spójność plików**.
Steam przywraca je też przy weryfikacji plików i czasem po aktualizacji gry.

### Odinstalowanie

Usuń z folderu gry `D3DCOMPILER_47.dll`, folder `lang\`, `mods\thief_pl_mod.kpf`,
skrypty `filmy-ttm-pl.cmd` i `filmy-ttm-pl.sh` oraz pliki `movies\*_pl.srt`
i `movies\thief-ttm\*_pl.srt`. Jeśli instalowałeś filmy z polskim tekstem,
najpierw przywróć oryginały (patrz wyżej).

Spolszczenie nie modyfikuje żadnych plików gry, więc aktualizacje i weryfikacja
plików w Steam go nie usuwają.
Wyjątkiem są opcjonalne filmy The Tarnished Mirror z polskim tekstem w obrazie.

### Opcjonalnie: napisy bez kropek i nazw postaci, z kolorami

Domyślnie remaster pokazuje przy napisach wskaźnik głośności (kropki po lewej)
i nazwę mówiącego (np. „STRAŻNIK:”, „GARRETT (DO SIEBIE):”). Można to wyłączyć
i nadać napisom kolory jak w starszych wersjach gry. To ustawienie gry, nie część
spolszczenia — działa w każdym języku.

1. Zamknij grę.
2. Otwórz w Notatniku plik
   `C:\Users\<użytkownik>\Saved Games\Nightdive Studios\Thief Remastered\cam_user.cfg`
   (w Eksploratorze: **Zapisane gry → Nightdive Studios → Thief Remastered**).

   Na Steam Decku / Linuksie (Proton) plik leży w prefiksie Protona gry (ID 4200960):
   ```
   ~/.local/share/Steam/steamapps/compatdata/4200960/pfx/drive_c/users/steamuser/Saved Games/Nightdive Studios/Thief Remastered/cam_user.cfg
   ```
   Jeśli gra jest zainstalowana na karcie SD lub w innej bibliotece Steama, folder
   `compatdata` jest w `steamapps` tej biblioteki. Na Steam Decku edytuj plik
   w trybie pulpitu (np. edytorem Kate). Folder `.local` jest ukryty — w menedżerze
   plików Dolphin pokażesz go skrótem Ctrl+H.
3. **Nie usuwaj** niczego z pliku — to Twoje ustawienia gry. Dopisz na samym końcu:
   ```
   subtitles_show_descr 0
   subtitles_show_volume 0
   subtitles_color_player 110 200 220
   subtitles_color_convo 255 235 170
   subtitles_color_urgent 255 130 110
   ```
4. Zapisz plik i uruchom grę.

Co robią poszczególne linie:

| Linia | Działanie |
|---|---|
| `subtitles_show_descr 0` | ukrywa nazwę mówiącego przed kwestią |
| `subtitles_show_volume 0` | ukrywa wskaźnik głośności (kropki) |
| `subtitles_color_player` | kolor kwestii Garretta (turkusowy) |
| `subtitles_color_convo` | kolor rozmów postaci (jasnożółty) |
| `subtitles_color_urgent` | kolor okrzyków alarmowych, np. „Intruz!” (czerwonawy) |

Kolory podaje się jako trzy liczby R G B od 0 do 255; każdą linię można pominąć
albo zmienić. Pozostałe kwestie strażników i innych postaci (`subtitles_color_bark`)
są domyślnie białe. Gra nie pozwala nadać osobnego koloru każdej postaci — kolor
zależy od rodzaju kwestii.

Żeby wrócić do domyślnego wyglądu, usuń dopisane linie.

## Czego spolszczenie nie zmienia

- Głosy postaci zostają oryginalne (angielskie); przetłumaczone są napisy.
- Nazwa kampanii **The Tarnished Mirror** zostaje angielska. Sama kampania jest
  przetłumaczona: napisy, książki, mapy, cele, przedmioty i napisy do filmów.

## Rozwijanie

### Dlaczego proxy DLL

Menedżer modów w remasterze ładuje mody tylko do silnika Dark (`.mis`, `.dml`,
tekstury, dźwięki…). Pliki interfejsu i tłumaczeń (`localization/loc_*.txt`,
czcionki) silnik Kex czyta wyłącznie z archiwów wbudowanych (`base.kpf` i pozostałe),
i to przy starcie gry — mod nie jest w stanie dodać nowego języka.

Dlatego w `hook/` jest proxy `D3DCOMPILER_47.dll`, które przy starcie gry montuje
archiwa `lang\*.kpf` razem z archiwami wbudowanymi. Język z naszego archiwum jest
wtedy widoczny tak samo jak wbudowane.

Dodatkowo hook czyta język gry (`g_language` z
`Zapisane gry\Nightdive Studios\Thief Remastered\kexengine.cfg`) i montuje
`lang\<język>\*.kpf` — u nas `lang\pl\thief_pl.kpf` z plikami, które nie mają
w grze mechanizmu wielu języków (Skarbiec, ekran ostrzeżenia o epilepsji —
gra dla nieznanego języka bierze `gfx/warn_english_*.dds`). Po zmianie języka w menu ta część
przełącza się dopiero po restarcie gry.

### Struktura repo

```
hook/
  src/            kod proxy DLL (C, MinGW)
  hookfiles/      pliki dla silnika Kex → pakowane do lang/thief_pl.kpf
    localization/loc_polish.txt   tłumaczenie (UTF-8, końce linii CRLF)
    fonts/                        czcionki z polskimi znakami
  hookfiles_pl/   pliki dla Kex tylko przy języku pl → lang/pl/thief_pl.kpf (np. vault/)
modfiles/         pliki dla silnika Dark → pakowane do mods/thief_pl_mod.kpf
gamefiles/        luźne pliki → kopiowane 1:1 do folderu gry (np. movies/*_pl.srt)
tools/pack_kpf.py pakowanie katalogu do .kpf
tools/maps/       podmiana napisów na mapach HD (opis w tools/maps/README.md)
tools/textures/   podmiana napisów na teksturach HD (hdsign.py) i bez HD (build_textures.py)
tools/movies/     napisy do filmów: odczytane teksty (pl/*.pl.tsv) → gamefiles/movies/*_pl.srt
tools/vault/      Skarbiec: tabela EN→PL (vault_pl.tsv) → hook/hookfiles_pl/vault/*.json
tools/warn/       ekran ostrzeżenia o epilepsji → hook/hookfiles_pl/gfx/warn_english_*.dds
glossary/         glosariusz EN→PL (glossary.tsv) i zasady stylu (STYLE.md), nie trafia do paczki
build.sh          buduje całą paczkę
```

- **`hook/hookfiles/`** — wszystko, co czyta silnik Kex z `base.kpf`: tłumaczenia
  interfejsu, napisów, książek i celów misji (`localization/`), czcionki (`fonts/`).
  Ścieżki muszą odpowiadać ścieżkom w `base.kpf`.
- **`hook/hookfiles_pl/`** — podmiany plików Kex, które mają działać tylko przy
  polskim języku (np. `vault/*.json` z `t1vault.kpf`). Ścieżki jak w archiwach gry.
- **`modfiles/`** — zwykły mod silnika Dark: tekstury, obiekty, dźwięki, pliki
  `.dml` itp. Wrzucaj je **zachowując ścieżki** takie jak w grze
  (np. `obj/txt16/...`, `intrface/...`, `snd/...`). `modinfo.json` opisuje mod w menu Dodatki → Mody (title, author, version, description); jeśli go nie ma,
  zostanie dodany domyślny. Pusty katalog = paczka bez moda.
  Tekstury HD remastera leżą w ukrytym `mods/thiefee.kpf` (DDS w `fam/_ND/...`
  i `obj/txt16/...`). Podmieniając je, wrzuć też kopie plików `.mtl`/`.inc`
  danej tekstury, a **nie** wrzucaj starych PCX/GIF o tej samej nazwie —
  wyłączają one materiał HD.
- **`gamefiles/`** — pliki, których gra nie czyta z archiwów, tylko luzem z folderu
  gry (np. napisy do filmów `movies/<film>_pl.srt`). Struktura katalogu = struktura
  folderu gry; `build.sh` kopiuje je 1:1 do paczki. Każdy dodany tu plik dopisz też
  do instrukcji odinstalowania.

### Budowanie

Wymagany MinGW-w64 x86_64 i Python 3.

```
sh build.sh                                # Windows, MSYS2 ucrt64
CC=x86_64-w64-mingw32-gcc sh build.sh      # Linux
```

Wynik: `dist/package/` (zawartość do skopiowania do folderu gry)
oraz `dist/thief-tdp-remastered-pl.zip`.

Archiwa `.kpf` są pakowane jak oficjalne: bez kompresji, bez wpisów katalogów.

### Wydanie

Workflow `.github/workflows/release.yml` po opublikowaniu release'u na GitHubie
buduje paczkę i dołącza do niego `thief-tdp-remastered-pl.zip`. Link
„Pobierz najnowszą wersję” zawsze wskazuje zip z najnowszego release'u.

Filmy The Tarnished Mirror z polskim tekstem w obrazie leżą w osobnym release'ie
z tagiem `filmy-ttm` (`thief-ttm-filmy-pl.zip` + `.sha256` + skrypty
`gamefiles/filmy-ttm-pl.*`). Nie jest on oznaczony jako najnowszy
(`--latest=false`), więc nie psuje linku „Pobierz najnowszą wersję”. Workflow
pomija tagi `filmy-*`. Nowa wersja filmów to podmiana plików w tym samym release'ie
(`gh release upload filmy-ttm ... --clobber`), więc linki w skryptach się nie zmieniają.

### Diagnostyka hooka

Hook zapisuje log w `<folder gry>\lang\langhook.log`. Poprawne uruchomienie:

```
Znaleziono: wywolanie RVA 0x..., obiekt RVA 0x..., slot vtable +0x28
Podmieniono vtable ...
AddArchive("base.kpf", 0x0) -> ...
AddArchive("t1vault.kpf", 0x10) -> ...
Montuje lang\thief_pl.kpf (flags 0x10) -> ...
Jezyk gry (g_language): "pl"
Montuje lang\pl\thief_pl.kpf (flags 0x10) -> ...
```

Jeśli po aktualizacji gry hook nie znajdzie potrzebnego kodu, zapisze błąd w logu
i nic nie zmieni — gra uruchomi się normalnie, tylko bez polskiego języka.

**Jak działa:** proxy przekazuje wszystkie 29 funkcji do systemowego
`D3DCOMPILER_47.dll`. W pamięci exe szuka sekwencji
`lea rdx, "t1vault.kpf"; lea rcx, g_pakFile; call [rax+0x28]` — stąd ma adres
obiektu systemu plików i slot metody `AddArchive(this, name, flags)` w vtable.
Podmienia ten wpis w vtable (kod exe zostaje nietknięty) i po zamontowaniu
`t1vault.kpf` montuje każdy `lang\*.kpf` z tymi samymi flagami, a potem
`lang\<g_language>\*.kpf`.

## Licencja

Projekt fanowski, niekomercyjny. Każdy element należy do swojego właściciela:

- **Kod** (`hook/src`, `tools/`, skrypty budowania, workflow GitHub Actions) —
  licencja [MIT](LICENSE). Każda kopia lub przeróbka (np. hooka w innym projekcie)
  musi zachować notę licencyjną wraz z adresem tego repozytorium.
- **Tłumaczenie** (`hook/hookfiles/localization`, napisy do filmów
  `gamefiles/movies`, `tools/movies/pl`, Skarbiec `tools/vault`, `glossary`,
  `hook/hookfiles_pl`) — bazuje na tłumaczeniu
  z polskiego wydania *Thief Antologia*; prawa do niego należą do ich właścicieli.
  Poprawki są dziełem społeczności [thief-forum.pl](https://thief-forum.pl).
  Licencja MIT nie obejmuje tłumaczenia.
- **Czcionki** (`hook/hookfiles/fonts`) — należą do ich autorów i podlegają ich
  własnym licencjom. Licencja MIT ich nie obejmuje. Jeśli korzystasz z naszych
  zmian w czcionkach (np. dodanych polskich znaków), prosimy o wskazanie tego
  repozytorium.
- **Mapy** (`modfiles/intrface`) — przerobione grafiki map z gry
  (Nightdive Studios, Looking Glass Studios) z polskimi napisami; mapa misji 18
  pochodzi z *Thief Antologia*. Prawa do grafik należą do ich właścicieli,
  licencja MIT ich nie obejmuje.
- **Tekstury** (`modfiles/fam`, `modfiles/obj`) — przerobione tekstury z gry
  (Nightdive Studios, Looking Glass Studios) z polskimi napisami; list gończy
  i tabliczka „Cela blok 4” według starego polskiego spolszczenia. Prawa do
  grafik należą do ich właścicieli, licencja MIT ich nie obejmuje.
- **Gra** — *Thief* i *Thief: The Dark Project* są znakami towarowymi ich
  właścicieli. Poza przerobionymi mapami i teksturami spolszczenie nie zawiera plików gry
  i wymaga legalnej kopii *Thief: The Dark Project Remastered*.

Projekt nie jest powiązany z Nightdive Studios, Eidos, Square Enix, Embracer Group
ani innymi właścicielami praw do gry, ani przez nich wspierany.
