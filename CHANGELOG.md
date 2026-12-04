# Changelog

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
