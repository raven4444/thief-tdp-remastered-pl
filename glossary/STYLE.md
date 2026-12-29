# Zasady stylu tłumaczenia EN→PL (Thief)

Uzupełnienie `glossary.tsv`. Terminy są w tabeli, tutaj są reguły.

## Jak używać `glossary.tsv`

TSV, UTF-8, jeden termin na linię, nagłówek w pierwszej linii.

| Kolumna | Znaczenie |
|---|---|
| `en` | termin angielski |
| `pl` | obowiązujące tłumaczenie, w mianowniku |
| `category` | faction, character, role, creature, place, religion, slang, item, title, other, ui |
| `status` | `approved`: stosuj zawsze. `check`: teksty są niejednolite albo tłumaczenie jest niepewne; użyj `pl` i zgłoś to |
| `source` | gdzie para występuje: `TDP` (The Dark Project), `TTM` (The Tarnished Mirror), `T2` (oficjalne polskie wydanie Thief 2) |
| `avoid` | formy, których nie wolno użyć w polskim tekście, rozdzielone `; ` |
| `note` | odmiana, rodzaj, kontekst |

- Odmieniaj `pl` przez przypadki zgodnie ze zdaniem; formy nieregularne są w `note`.
- Przy kilku pasujących terminach wybierz najdłuższy (`Hammer High Priest` przed `High Priest`).
- Przy konflikcie źródeł pierwszeństwo mają decyzje tego projektu, potem TDP/TTM, na końcu T2.
- Brak terminu w tabeli: nie wymyślaj po cichu, zaproponuj tłumaczenie i zaznacz je jako nowe.

## Głosy postaci

- **Młotodzierżcy i Mechaniści**: polszczyzna archaizowana: „y” zamiast „i”, „iże”,
  „zasię”, „zaiste”, „onego”, „jeno”, szyk z czasownikiem na końcu.
  Przykład: „Dolan rzecze, iże młodzieniec żył będzie, jednakże Zakon opuścić może.”
- **Bestie Szachraja**: łamana mowa z końcówką „-wszy”.
  Przykład: „Tędy! Zatrzymajwszy głupoluda!”
- **Poganie** (T2): podobnie, imiesłowy na „-wszy” i formy gwarowe.
- **Służba**: o swoim panu mówi „jaśnie pan”.
- **Garrett, strażnicy, złodzieje**: współczesna, potoczna polszczyzna.

## Pisownia

- Listy i notatki do konkretnej osoby: zaimki wielką literą (Ci, Cię, Twój, Pan, Wy).
  Ogłoszenia publiczne i dialogi: małą.
- W nowych tekstach używaj cudzysłowów „…”.
- Wielokropek to trzy kropki `...`, nie znak `…`.
- W TTM „Lustro” wielką literą tylko w tekstach kultu; poza nimi „lusterko”.
- Opisy dźwięków w napisach: w nawiasie, małą literą, czasownik w 3. osobie: „(kaszle)”, „(nuci)”.
- Opisy osiągnięć: tryb rozkazujący („Znajdź”, „Ukradnij”).

## Nie tłumacz

- Nazw kampanii i gier: The Dark Project, The Tarnished Mirror, Looking Glass Studios.
- Pozostałości po System Shock 2 w `loc_polish.txt` (psi, MFD, nazwy broni palnej).
- Zmiennych, znaczników i sekwencji: `{{ cash }}`, `@c%d`, `\n`, `\"`.
