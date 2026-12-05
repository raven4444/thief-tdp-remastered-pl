"""Tłumaczenie Skarbca (Vault): t1vault.kpf/vault/*.json <-> tabele EN→PL.

Skarbiec nie ma mechanizmu wielu języków, więc spolszczone JSON-y idą do
hook/hookfiles_pl/vault/ (montowane przez hook tylko przy języku pl).

Tabela: tools/vault/vault_pl.tsv, jedna linia na unikalny tekst z danego pliku:
    plik<TAB>EN<TAB>PL        (plik = nazwa JSON-a bez .json, np. defs)
Puste PL = tekst zostaje angielski. Znaki nowej linii/tabulacji zapisane jako \\n / \\t.
Linie zaczynające się od # to komentarze.

Użycie:
  python tools/vault/vault.py extract <folder gry>   # dopisuje brakujące teksty do tabeli
  python tools/vault/vault.py build <folder gry>     # generuje hook/hookfiles_pl/vault/*.json
  python tools/vault/vault.py stats                  # postęp tłumaczenia
"""
import glob
import json
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, "vault_pl.tsv")
OUT = os.path.join(HERE, "..", "..", "hook", "hookfiles_pl", "vault")
KEYS = ("title", "description")


def esc(s):
    return s.replace("\\", "\\\\").replace("\n", "\\n").replace("\t", "\\t")


def unesc(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            out.append({"n": "\n", "t": "\t", "\\": "\\"}.get(s[i + 1], s[i:i + 2]))
            i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def vault_files(game):
    z = zipfile.ZipFile(os.path.join(game, "t1vault.kpf"))
    names = sorted(n for n in z.namelist()
                   if n.startswith("vault/") and n.endswith(".json") and "schema" not in n)
    return z, names


def strings(node, acc):
    """Teksty do tłumaczenia w kolejności występowania (bez powtórzeń)."""
    if isinstance(node, dict):
        for k in KEYS:
            v = node.get(k)
            if isinstance(v, str) and v.strip() and v not in acc:
                acc.append(v)
        for v in node.values():
            if isinstance(v, (dict, list)):
                strings(v, acc)
    elif isinstance(node, list):
        for v in node:
            strings(v, acc)
    return acc


def stem(name):
    return os.path.basename(name)[:-5]


def load_table():
    """[(plik, EN, PL)] w kolejności z tabeli."""
    rows = []
    if os.path.exists(TABLE):
        for line in open(TABLE, encoding="utf-8"):
            line = line.rstrip("\r\n")
            if not line or line.startswith("#"):
                continue
            f, en, pl = (line.split("\t") + ["", ""])[:3]
            rows.append((f, unesc(en), unesc(pl)))
    return rows


def save_table(rows):
    with open(TABLE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# plik<TAB>EN<TAB>PL — Skarbiec (t1vault.kpf/vault/<plik>.json); puste PL = bez zmian\n")
        for f, en, pl in rows:
            fh.write(f"{f}\t{esc(en)}\t{esc(pl)}\n")


def load_tr(file_stem):
    return {en: pl for f, en, pl in load_table() if f == file_stem}


def extract(game):
    z, names = vault_files(game)
    rows = load_table()
    have = {(f, en) for f, en, _ in rows}
    out = []
    for n in names:
        f = stem(n)
        src = strings(json.loads(z.read(n)), [])
        old = [r for r in rows if r[0] == f]
        new = [(f, s, "") for s in src if (f, s) not in have]
        out += old + new
        print(f"{f:50} {len(src):4} tekstów, nowych {len(new)}")
    save_table(out)


def apply(node, tr):
    if isinstance(node, dict):
        for k in KEYS:
            v = node.get(k)
            if isinstance(v, str) and tr.get(v):
                node[k] = tr[v]
        for v in node.values():
            if isinstance(v, (dict, list)):
                apply(v, tr)
    elif isinstance(node, list):
        for v in node:
            apply(v, tr)


def build(game):
    z, names = vault_files(game)
    os.makedirs(OUT, exist_ok=True)
    done = total = 0
    for n in names:
        tr = load_tr(stem(n))
        if not any(tr.values()):
            continue                      # nic przetłumaczone — zostaje oryginał z gry
        d = json.loads(z.read(n))
        src = strings(d, [])
        total += len(src)
        done += sum(1 for s in src if tr.get(s))
        apply(d, tr)
        with open(os.path.join(OUT, os.path.basename(n)), "w", encoding="utf-8", newline="\n") as f:
            json.dump(d, f, ensure_ascii=False, indent="\t")
        print("OK", n)
    print(f"przetłumaczone w zapisanych plikach: {done}/{total}")


def stats():
    per = {}
    for f, en, pl in load_table():
        a = per.setdefault(f, [0, 0])
        a[1] += 1
        a[0] += bool(pl)
    for f, (ok, n) in per.items():
        print(f"{f:50} {ok:4}/{n:4}")
    print("razem", sum(v[0] for v in per.values()), "/", sum(v[1] for v in per.values()))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "extract":
        extract(sys.argv[2])
    elif cmd == "build":
        build(sys.argv[2])
    else:
        stats()
