"""Cuts line 13 out of page 2 of five forms.
python3 -IB build/make_crop.py PAPERS OUT_FOLDER   (needs pdftoppm); prints where the ticked answer stands, for the yellow mark"""
import subprocess
import sys
from io import BytesIO
from pathlib import Path
from PIL import Image
FORMS = [('turkey', '20250228-26'), ('azerbaijan', '20250228-24'), ('taiwan', '20250228-22'), ('rwanda', '20260402-1'), ('uganda', '20260709-7')]
CUTS = [(f'line13_{n}.png', f'7404-Short-Form-{f}.pdf', 2, (205, 1570, 3345, 1786)) for n, f in FORMS]  # at 450 dots an inch


def cut(P, paper, page, box):
    r = subprocess.run(['pdftoppm', '-r', '450', '-gray', '-f', str(page), '-l', str(page), '-png', str(Path(P) / paper)], capture_output=True, check=True)
    return Image.open(BytesIO(r.stdout)).convert('L').crop(box)


if __name__ == '__main__':
    P, out = sys.argv[1:]
    for name, paper, page, box in CUTS:
        im = cut(P, paper, page, box)
        im.save(Path(out) / name, optimize=True)
        print(name, im.size)
