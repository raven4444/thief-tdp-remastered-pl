#!/bin/sh
# Buduje proxy D3DCOMPILER_47.dll.
# Kompilator: MinGW-w64 x86_64. Domyślnie "gcc" (MSYS2 ucrt64);
# przy kompilacji skrośnej z Linuksa: CC=x86_64-w64-mingw32-gcc sh build.sh
# Wynik: $OUT (domyślnie hook/out/D3DCOMPILER_47.dll)
set -e
cd "$(dirname "$0")"
CC="${CC:-gcc}"
OUT="${OUT:-out/D3DCOMPILER_47.dll}"
mkdir -p "$(dirname "$OUT")"

"$CC" -shared -O2 -s -Wall -Wno-format-truncation \
    -o "$OUT" \
    src/main.c src/exports.def \
    -static -static-libgcc

echo "OK: hook/$OUT"
