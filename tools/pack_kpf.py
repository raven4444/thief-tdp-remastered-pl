#!/usr/bin/env python3
"""Pakuje katalog do archiwum .kpf w formacie jak oficjalne archiwa Kex:
bez kompresji (ZIP_STORED), bez wpisów katalogów, ścieżki z '/'.
Stałe daty plików — ten sam katalog daje identyczne archiwum.

Użycie: pack_kpf.py <katalog> <wyjście.kpf> [--modinfo]
  --modinfo  dodaj domyślny modinfo.json, jeśli katalog go nie zawiera
"""
import argparse
import os
import sys
import zipfile

FIXED_DATE = (1980, 1, 1, 0, 0, 0)
DEFAULT_MODINFO = b'{\n\t"hidden": false\n}\n'


def collect(src):
    files = []
    for root, dirs, names in os.walk(src):
        dirs.sort()
        for name in sorted(names):
            full = os.path.join(root, name)
            rel = os.path.relpath(full, src).replace(os.sep, '/')
            if name.startswith('.'):
                continue
            files.append((rel, full))
    return files


def check_localization(rel, data):
    """Pliki localization/loc_*.txt muszą być w UTF-8 i zaczynać się od [!meta]."""
    if not (rel.startswith('localization/') and rel.endswith('.txt')):
        return
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError as e:
        sys.exit(f'BLAD: {rel} nie jest w UTF-8: {e}')
    if not text.lstrip('\ufeff').startswith('[!meta]'):
        sys.exit(f'BLAD: {rel} nie zaczyna sie od [!meta]')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('out')
    ap.add_argument('--modinfo', action='store_true')
    args = ap.parse_args()

    files = collect(args.src)
    if not files:
        sys.exit(f'BLAD: katalog {args.src} jest pusty')

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    names = {rel for rel, _ in files}
    with zipfile.ZipFile(args.out, 'w', zipfile.ZIP_STORED) as z:
        if args.modinfo and 'modinfo.json' not in names:
            z.writestr(zipfile.ZipInfo('modinfo.json', FIXED_DATE), DEFAULT_MODINFO)
            print('  + modinfo.json (domyslny)')
        for rel, full in files:
            with open(full, 'rb') as f:
                data = f.read()
            check_localization(rel, data)
            info = zipfile.ZipInfo(rel, FIXED_DATE)
            info.compress_type = zipfile.ZIP_STORED
            z.writestr(info, data)
            print(f'  + {rel} ({len(data)} B)')
    print(f'OK: {args.out}')


if __name__ == '__main__':
    main()
