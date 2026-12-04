"""Wypakowuje mapy HD misji z mods/thiefee.kpf (+ czcionkę MarcellusSC z base.kpf).

Użycie: python extract_maps.py <folder_gry> <misja> <katalog_docelowy>
  np.   python extract_maps.py "C:/Program Files (x86)/Steam/steamapps/common/Thief The Dark Project Remastered" 4 work/m4

Wynik: PAGEnnn.dds, PnnnRxxx.dds, PnnnRA.BIN, MarcellusSC-Regular.ttf, EBGaramond-Bold.ttf
oraz podglądy v_PAGEnnn.png (połowa rozdzielczości).
"""
import os
import sys
import zipfile

from PIL import Image


def main(game, miss, dst):
    os.makedirs(dst, exist_ok=True)
    prefix = f'intrface/miss{miss}/english/'
    with zipfile.ZipFile(os.path.join(game, 'mods', 'thiefee.kpf')) as z:
        names = [n for n in z.namelist() if n.lower().startswith(prefix)]
        if not names:
            sys.exit(f'brak {prefix} w thiefee.kpf')
        for n in names:
            with open(os.path.join(dst, os.path.basename(n)), 'wb') as f:
                f.write(z.read(n))
    with zipfile.ZipFile(os.path.join(game, 'base.kpf')) as z:
        for fn in ('MarcellusSC-Regular.ttf', 'EBGaramond-Bold.ttf'):
            with open(os.path.join(dst, fn), 'wb') as f:
                f.write(z.read('fonts/' + fn))
    for n in sorted(os.listdir(dst)):
        if n.upper().startswith('PAGE') and n.lower().endswith('.dds'):
            im = Image.open(os.path.join(dst, n)).convert('RGB')
            im.resize((im.width // 2, im.height // 2)).save(os.path.join(dst, 'v_' + n[:-4] + '.png'))
    print(len(names), 'plików ->', dst)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
