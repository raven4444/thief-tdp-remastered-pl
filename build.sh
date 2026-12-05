#!/bin/sh
# Składa paczkę do skopiowania do folderu gry:
#   dist/package/D3DCOMPILER_47.dll
#   dist/package/lang/thief_pl.kpf        (z hook/hookfiles, montowane zawsze)
#   dist/package/lang/pl/thief_pl.kpf     (z hook/hookfiles_pl, tylko przy języku pl)
#   dist/package/mods/thief_pl_mod.kpf    (z modfiles, jeśli nie jest pusty)
#   dist/package/<ścieżka>                (luźne pliki z gamefiles, 1:1)
# oraz dist/thief-tdp-remastered-pl.zip (stała nazwa — link "latest/download" w README)
#
# Zmienne: CC (kompilator MinGW), PYTHON
set -e
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"
command -v "$PYTHON" >/dev/null 2>&1 || PYTHON=python
NAME="thief-tdp-remastered-pl"
PKG=dist/package

rm -rf dist
mkdir -p "$PKG/lang"

echo "== DLL"
OUT="../$PKG/D3DCOMPILER_47.dll" sh hook/build.sh

echo "== lang/thief_pl.kpf"
"$PYTHON" tools/pack_kpf.py hook/hookfiles "$PKG/lang/thief_pl.kpf"

# hook/hookfiles_pl/: montowane przez hook tylko przy języku pl (np. Skarbiec)
if [ -d hook/hookfiles_pl ] && [ -n "$(find hook/hookfiles_pl -type f ! -name '.*' | head -1)" ]; then
    echo "== lang/pl/thief_pl.kpf"
    mkdir -p "$PKG/lang/pl"
    "$PYTHON" tools/pack_kpf.py hook/hookfiles_pl "$PKG/lang/pl/thief_pl.kpf"
fi

if [ -d modfiles ] && [ -n "$(find modfiles -type f ! -name '.*' | head -1)" ]; then
    echo "== mods/thief_pl_mod.kpf"
    "$PYTHON" tools/pack_kpf.py modfiles "$PKG/mods/thief_pl_mod.kpf" --modinfo
else
    echo "== modfiles pusty — pomijam mods/thief_pl_mod.kpf"
fi

# gamefiles/: luźne pliki kopiowane 1:1 do folderu gry (np. movies/*_pl.srt)
if [ -d gamefiles ] && [ -n "$(find gamefiles -type f ! -name '.*' | head -1)" ]; then
    echo "== gamefiles"
    (cd gamefiles && find . -type f ! -name '.*' | sort) | while read -r f; do
        f="${f#./}"
        mkdir -p "$PKG/$(dirname "$f")"
        cp "gamefiles/$f" "$PKG/$f"
        echo "  $f"
    done
else
    echo "== gamefiles pusty — pomijam"
fi

echo "== $NAME.zip"
"$PYTHON" - "$PKG" "dist/$NAME.zip" <<'EOF'
import os, sys, zipfile
src, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk(src):
        dirs.sort()
        for f in sorted(files):
            full = os.path.join(root, f)
            rel = os.path.relpath(full, src).replace(os.sep, '/')
            z.write(full, rel)
            print('  +', rel)
print('OK:', out)
EOF
