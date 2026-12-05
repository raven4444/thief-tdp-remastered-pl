"""TSV z odczytanymi napisami -> SRT w formacie gry (UTF-8 z BOM, CRLF).

Wejście: <tsv> z liniami `start_s<TAB>end_s<TAB>tekst` (` | ` = nowa linia w napisie).
Wyjście: <srt>, np. gamefiles/movies/b01_pl.srt.

Użycie:
  python tools/movies/tsv2srt.py --all tools/movies/pl gamefiles/movies   (każdy *.pl.tsv)

Skąd TSV: segs.py wykrywa wypalone napisy w filmach Antologii (czasy + wycinki do
odczytu, work/movies/<film>/), frames.py robi pełne klatki w punktach z <film>_de.srt
(plansze z cytatami: w angielskich napisach ich nie ma, czasy bierzemy z niemieckich).
Filmy Antologii mają tę samą długość co filmy remastera, więc czasy pasują 1:1.
"""
import glob
import os
import sys


def stamp(t):
    ms = round(t * 1000)
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


MAXLEN = 45  # orientacyjna długość linii napisu


def reflow(text):
    """Łamie tekst na możliwie równe linie (podział z filmu Antologii był pod jej ekran)."""
    words = " ".join(p.strip() for p in text.split("|")).split()
    full = " ".join(words)
    n = max(1, -(-len(full) // MAXLEN))
    if n == 1:
        return [full]
    target = len(full) / n
    lines, cur = [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > target + 6 and len(lines) < n - 1:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}" if cur else w
    lines.append(cur)
    return lines


def convert(src, dst):
    rows = []
    for n, line in enumerate(open(src, encoding="utf-8-sig"), 1):
        line = line.rstrip("\r\n")
        if not line.strip() or line.startswith("#"):
            continue
        a, b, text = line.split("\t", 2)
        a, b = float(a), float(b)
        if "[?]" in text:
            print(f"  UWAGA {src}:{n}: niepewny odczyt: {text}")
        if b <= a:
            raise ValueError(f"{src}:{n}: koniec <= początek")
        rows.append((a, b, text.replace(" [?]", "").strip()))
    rows.sort()
    for (a1, b1, _), (a2, _, _) in zip(rows, rows[1:]):
        if a2 < b1 - 0.01:
            print(f"  UWAGA {src}: nakładanie {a1:.2f}-{b1:.2f} i {a2:.2f}")
    out = []
    for i, (a, b, text) in enumerate(rows, 1):
        lines = reflow(text)
        out.append(f"{i}\r\n{stamp(a)} --> {stamp(b)}\r\n" + "\r\n".join(lines) + "\r\n")
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    with open(dst, "wb") as f:
        f.write(b"\xef\xbb\xbf" + "\r\n".join(out).encode("utf-8"))
    print(f"OK {dst}: {len(rows)} napisów")


def main(argv):
    if argv[0] == "--all":
        src_dir, dst_dir = argv[1], argv[2]
        for tsv in sorted(glob.glob(os.path.join(src_dir, "*.pl.tsv"))):
            name = os.path.basename(tsv)[:-len(".pl.tsv")]
            convert(tsv, os.path.join(dst_dir, f"{name}_pl.srt"))
    else:
        convert(argv[0], argv[1])


if __name__ == "__main__":
    main(sys.argv[1:])
