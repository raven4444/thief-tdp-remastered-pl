# langhook — D3DCOMPILER_47.dll proxy for Thief: The Dark Project Remastered

[English](#english) | [Polski](#polski)

---

## English

### What it is

**Thief: The Dark Project Remastered** (Nightdive Studios, Kex engine) cannot get
new languages from its built-in mod manager. Mods only reach the Dark engine
(`.mis`, `.dml`, textures, sounds…). The Kex part — UI strings, subtitles, books,
objectives (`localization/loc_*.txt`), fonts, the Vault — is read only from the
built-in archives (`base.kpf`, `thief.kpf`, `thiefee.kpf`, `t1vault.kpf`), and the
language list is built at startup from those archives.

`langhook` is a small proxy `D3DCOMPILER_47.dll`. The game loads it from its own
folder at startup. It forwards all real D3DCompiler calls to the system DLL and,
on the side, mounts extra `.kpf` archives **together with the built-in ones**,
before the engine builds the language list. A language shipped this way shows up
in *Options → Game → Language* exactly like a built-in one.

No game file is modified. Steam updates and "Verify integrity of game files" do
not remove it.

### What it mounts

Right after the game mounts `t1vault.kpf`, the hook mounts, in this order:

1. every `<game>\lang\*.kpf` — always, whatever language is selected;
2. every `<game>\lang\<code>\*.kpf`, where `<code>` is the current game language
   (`g_language` from `kexengine.cfg`, e.g. `pl`, `en`, `de`).

Archives are mounted after the built-in ones, so a file in them with the same
path as a built-in file replaces it. Folder 2 is for files that have no
multi-language mechanism in the game (e.g. Vault `vault/*.json`, or the epilepsy
warning screen `gfx/warn_english_*.dds`, which the game uses for any language it
does not know). Folder 2 is chosen at startup, so after you change the language
in the menu, restart the game.

Limit: 32 archives in total.

### Installation (players)

Put these files in the game folder (where `Thief1Remastered.exe` is):

```
Thief1Remastered.exe
D3DCOMPILER_47.dll        <- langhook
lang\<your>.kpf           <- always mounted
lang\<code>\<your>.kpf    <- optional, only when language <code> is selected
```

Default Steam folder:
`C:\Program Files (x86)\Steam\steamapps\common\Thief The Dark Project Remastered`

**Steam Deck / Linux (Proton):** Proton may use its own `d3dcompiler_47`
instead of the one in the game folder. In Steam: game → **⚙ → Properties →
General → Launch Options**, enter:

```
WINEDLLOVERRIDES="d3dcompiler_47=n,b" %command%
```

**Check it works:** every launch writes `<game>\lang\langhook.log`. Lines
`Montuje lang\...kpf` mean an archive was mounted. (Log messages are in Polish
without diacritics: `Montuje` = mounting, `BLAD` = error, `UWAGA` = warning,
`Brak` = missing, `Jezyk gry` = game language.) No log file at all means the DLL
was not loaded (on Proton: check the launch option above).

**Uninstall:** delete `D3DCOMPILER_47.dll` and the `lang\` folder.

### Making your own language

1. Extract `localization/loc_english.txt` from `base.kpf` in the game folder.
   A `.kpf` is a plain ZIP — rename it or open it with 7-Zip.
2. Copy it to `localization/loc_<name>.txt` and translate the values. Keep the
   file in **UTF-8**. The file must start with `[!meta]`:

   ```
   [!meta]
   id = "xx"
   name = "Your language name"
   weight = "100"
   ```

   `id` is the language code: the game saves it as `g_language`, and the hook uses
   it for the `lang\<id>\` folder. Use only letters, digits, `-` and `_`. `name` is
   the label in the language menu. `weight` sets its position in the list.
3. If your language needs characters missing from the stock fonts, add fonts
   with the same paths and names as in `base.kpf` (e.g. `fonts/*.ttf`, `fonts/*.otf`).
4. Pack it as a ZIP with **no compression** (store), paths with `/`, no directory
   entries, and rename it to `.kpf`, e.g.:

   ```
   my_lang/
     localization/loc_mylang.txt
     fonts/...
   ```
   → `lang\my_lang.kpf`

   This repo has a script that does exactly that (and checks the UTF-8 / `[!meta]`
   rules): `python tools/pack_kpf.py my_lang lang/my_lang.kpf`
5. Files that should replace game files only for your language (Vault JSONs,
   images…) go into a second archive in `lang\<id>\`, with paths as in the game
   archives.

The Dark engine part (mission maps, textures with text, `.str` strings in the
original game data) is not handled by the hook. Ship it as a normal mod in
`mods\` and enable it in **Extras → Mods**.

### Building

Needs MinGW-w64 x86_64 (e.g. MSYS2 ucrt64 `gcc`):

```
sh hook/build.sh                                  # -> hook/out/D3DCOMPILER_47.dll
CC=x86_64-w64-mingw32-gcc sh hook/build.sh        # cross-compile from Linux
OUT=/path/D3DCOMPILER_47.dll sh hook/build.sh     # custom output
```

Sources: `src/main.c` (hook), `src/exports.def` (proxied exports).

### How it works (technical)

1. All `D3DCOMPILER_47` exports are stubs that jump to the real DLL from System32.
2. In the exe, the hook finds the string `t1vault.kpf` and the code
   `lea rdx, "t1vault.kpf" ; lea rcx, <file system object> ; call [rax+slot]`.
   That gives the global file system object and the vtable slot of its
   "add archive" method.
3. It hooks `CreateFileW`/`CreateFileA` in the exe import table. On the first call
   where the object already has its vtable, it replaces that single vtable entry
   with its own function. Exe code is not patched.
4. Its function calls the original. After `t1vault.kpf` it mounts the `lang\`
   archives with the same flags.

There are no hardcoded addresses, so it should survive game patches as long as
that code pattern stays. If the pattern is not found, the log says so
(`BLAD: ...`, `Hook wylaczony`) and the game runs normally, without the extra
archives. Tested only with Thief: The Dark Project Remastered (64-bit) — not with
other Kex games.

### License

MIT, like the rest of the repository. Made for the Polish translation:
https://github.com/raven4444/thief-tdp-remastered-pl — you can use it for any
other language.

---

## Polski

### Co to jest

W **Thief: The Dark Project Remastered** (Nightdive Studios, silnik Kex)
wbudowany menedżer modów nie potrafi dodać nowego języka. Mody trafiają tylko
do silnika Dark (`.mis`, `.dml`, tekstury, dźwięki…). Część Kex — teksty
interfejsu, napisy, książki, cele misji (`localization/loc_*.txt`), czcionki,
Skarbiec — gra czyta tylko z archiwów wbudowanych (`base.kpf`, `thief.kpf`,
`thiefee.kpf`, `t1vault.kpf`), a listę języków buduje przy starcie właśnie z nich.

`langhook` to małe proxy `D3DCOMPILER_47.dll`. Gra ładuje je przy starcie
z własnego folderu. Wszystkie prawdziwe wywołania D3DCompiler przekazuje do
biblioteki systemowej, a przy okazji montuje dodatkowe archiwa `.kpf` **razem
z wbudowanymi** — zanim silnik zbuduje listę języków. Język dodany w ten sposób
widać w *Options → Game → Language* tak samo jak wbudowane.

Żaden plik gry nie jest modyfikowany. Aktualizacje Steama i „Zweryfikuj
spójność plików gry” go nie usuwają.

### Co montuje

Zaraz po tym, jak gra zamontuje `t1vault.kpf`, hook montuje kolejno:

1. każdy `<gra>\lang\*.kpf` — zawsze, niezależnie od wybranego języka;
2. każdy `<gra>\lang\<kod>\*.kpf`, gdzie `<kod>` to aktualny język gry
   (`g_language` z `kexengine.cfg`, np. `pl`, `en`, `de`).

Archiwa są montowane po wbudowanych, więc plik o tej samej ścieżce co plik
gry zastępuje go. Folder z punktu 2 jest na pliki, które w grze nie mają
mechanizmu wielu języków (np. Skarbiec `vault/*.json` albo ekran ostrzeżenia
o epilepsji `gfx/warn_english_*.dds`, który gra bierze dla każdego nieznanego
języka). Folder z punktu 2 jest wybierany przy starcie, więc po zmianie języka
w menu zrestartuj grę.

Limit: łącznie 32 archiwa.

### Instalacja (dla graczy)

Wrzuć do folderu gry (tam, gdzie leży `Thief1Remastered.exe`):

```
Thief1Remastered.exe
D3DCOMPILER_47.dll        <- langhook
lang\<twoje>.kpf          <- montowane zawsze
lang\<kod>\<twoje>.kpf    <- opcjonalnie, tylko przy języku <kod>
```

Domyślny folder w Steam:
`C:\Program Files (x86)\Steam\steamapps\common\Thief The Dark Project Remastered`

**Steam Deck / Linux (Proton):** Proton może użyć własnej biblioteki
`d3dcompiler_47` zamiast tej z folderu gry. W Steamie: gra → **⚙ → Właściwości →
Ogólne → Opcje uruchamiania** wpisz:

```
WINEDLLOVERRIDES="d3dcompiler_47=n,b" %command%
```

**Sprawdzenie:** przy każdym uruchomieniu powstaje `<gra>\lang\langhook.log`.
Linie `Montuje lang\...kpf` oznaczają, że archiwum zostało zamontowane. Brak
pliku logu oznacza, że DLL się nie załadowała (na Protonie sprawdź opcję
uruchamiania powyżej).

**Odinstalowanie:** usuń `D3DCOMPILER_47.dll` i folder `lang\`.

### Własny język

1. Wyciągnij `localization/loc_english.txt` z `base.kpf` w folderze gry.
   `.kpf` to zwykły ZIP — zmień rozszerzenie albo otwórz 7-Zipem.
2. Skopiuj go jako `localization/loc_<nazwa>.txt` i przetłumacz wartości. Plik
   musi być w **UTF-8** i zaczynać się od `[!meta]`:

   ```
   [!meta]
   id = "xx"
   name = "Nazwa języka"
   weight = "100"
   ```

   `id` to kod języka: gra zapisuje go jako `g_language`, a hook używa go jako
   nazwy folderu `lang\<id>\`. Tylko litery, cyfry, `-` i `_`. `name` to napis
   w menu języka. `weight` ustala pozycję na liście.
3. Jeśli w języku są znaki, których brakuje w czcionkach gry, dodaj czcionki
   o tych samych ścieżkach i nazwach co w `base.kpf` (np. `fonts/*.ttf`, `fonts/*.otf`).
4. Spakuj jako ZIP **bez kompresji** (store), ścieżki z `/`, bez wpisów
   katalogów, i zmień rozszerzenie na `.kpf`, np.:

   ```
   moj_jezyk/
     localization/loc_mojjezyk.txt
     fonts/...
   ```
   → `lang\moj_jezyk.kpf`

   W tym repo robi to skrypt (sprawdza też UTF-8 i `[!meta]`):
   `python tools/pack_kpf.py moj_jezyk lang/moj_jezyk.kpf`
5. Pliki, które mają zastąpić pliki gry tylko przy Twoim języku (JSON-y Skarbca,
   grafiki…), włóż do drugiego archiwum w `lang\<id>\`, ze ścieżkami jak
   w archiwach gry.

Części silnika Dark (mapy misji, tekstury z napisami, teksty `.str` z danych
oryginalnej gry) hook nie obsługuje. Dostarcz ją jako zwykły mod w `mods\`
i włącz w **Dodatki → Mody**.

### Budowanie

Potrzebny MinGW-w64 x86_64 (np. `gcc` z MSYS2 ucrt64):

```
sh hook/build.sh                                  # -> hook/out/D3DCOMPILER_47.dll
CC=x86_64-w64-mingw32-gcc sh hook/build.sh        # kompilacja skrośna z Linuksa
OUT=/sciezka/D3DCOMPILER_47.dll sh hook/build.sh  # własna ścieżka wyniku
```

Źródła: `src/main.c` (hook), `src/exports.def` (przekazywane eksporty).

### Jak to działa (technicznie)

1. Wszystkie eksporty `D3DCOMPILER_47` to stuby skaczące do prawdziwej DLL z System32.
2. W exe hook szuka napisu `t1vault.kpf` i kodu
   `lea rdx, "t1vault.kpf" ; lea rcx, <obiekt systemu plików> ; call [rax+slot]`.
   Stąd ma globalny obiekt systemu plików i slot vtable metody montującej archiwum.
3. Przechwytuje `CreateFileW`/`CreateFileA` w tabeli importów exe. Przy pierwszym
   wywołaniu, gdy obiekt ma już vtable, podmienia ten jeden wpis vtable na własną
   funkcję. Kod exe nie jest zmieniany.
4. Jego funkcja woła oryginał, a po `t1vault.kpf` montuje archiwa z `lang\`
   z tymi samymi flagami.

Nie ma zaszytych adresów, więc hook powinien przetrwać łatki gry, dopóki ten
wzorzec kodu się nie zmieni. Jeśli wzorca nie znajdzie, zapisze to w logu
(`BLAD: ...`, `Hook wylaczony`), a gra uruchomi się normalnie, bez dodatkowych
archiwów. Testowane tylko z Thief: The Dark Project Remastered (64 bit) — nie
z innymi grami na Kex.

### Licencja

MIT, jak całe repozytorium. Powstał na potrzeby spolszczenia:
https://github.com/raven4444/thief-tdp-remastered-pl — można go użyć dla
dowolnego innego języka.
