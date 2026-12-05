"""Koduje PNG z katalogu wynikowego do DDS BC7 (z mipmapami) w modfiles/.

Użycie: python encode_maps.py <katalog_png> <misja> [ścieżka_do_texconv.exe]
Pomija podglądy (dbg_*, prev_*, v_*). texconv: DirectXTex (Microsoft),
domyślnie szukany w PATH albo w zmiennej TEXCONV.
"""
import os
import shutil
import subprocess
import sys

SKIP = ('dbg_', 'prev_', 'v_')


def main(src, miss, texconv=None):
    texconv = texconv or os.environ.get('TEXCONV') or shutil.which('texconv')
    if not texconv:
        sys.exit('brak texconv (podaj ścieżkę albo ustaw TEXCONV)')
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    dst = os.path.join(repo, 'modfiles', 'intrface', f'miss{miss}', 'pl')  # podfolder języka (g_language "pl")
    os.makedirs(dst, exist_ok=True)
    pngs = [os.path.join(src, n) for n in sorted(os.listdir(src))
            if n.lower().endswith('.png') and not n.startswith(SKIP)]
    subprocess.run([texconv, '-nologo', '-y', '-f', 'BC7_UNORM', '-m', '0', '-o', dst] + pngs, check=True)
    print(len(pngs), 'plików ->', dst)


if __name__ == '__main__':
    main(*sys.argv[1:4])
