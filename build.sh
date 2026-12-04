#!/bin/sh
# Składa paczkę do skopiowania do folderu gry:
#   dist/package/D3DCOMPILER_47.dll
#   dist/package/lang/thief_pl.kpf        (z hook/hookfiles)
#   dist/package/mods/thief_pl_mod.kpf    (z modfiles, jeśli nie jest pusty)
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

if [ -d modfiles ] && [ -n "$(find modfiles -type f ! -name '.*' | head -1)" ]; then
    echo "== mods/thief_pl_mod.kpf"
    "$PYTHON" tools/pack_kpf.py modfiles "$PKG/mods/thief_pl_mod.kpf" --modinfo
else
    echo "== modfiles pusty — pomijam mods/thief_pl_mod.kpf"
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
