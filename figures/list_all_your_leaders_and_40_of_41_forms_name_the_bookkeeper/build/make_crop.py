"""Cuts three pieces out of the papers: the officers box of two forms and the request of KSHB.
python3 -IB build/make_crop.py PAPERS OUT_FOLDER   (needs pdftoppm); prints the places that the card marks in yellow"""
import subprocess
import sys
from io import BytesIO
from pathlib import Path
from PIL import Image
CUTS = [  # name, paper, page, box at 450 dots an inch, the row of the answer in that box
    ('box_feb_11.png', '37ade815-6491-4351-a36e-121ce63ba79d.pdf', 3, (228, 2777, 3609, 3564), (215, 300)),
    ('box_july_2.png', 'fcc-doc-kctv-01-04.pdf', 1, (228, 2774, 3606, 3560), (215, 300)),
    ('kshb_july_9.png', 'fcc-doc-kshb-tv-01-04.pdf', 2, (215, 1725, 3470, 2250), None)]


def cut(P, paper, page, box):
    r = subprocess.run(['pdftoppm', '-r', '450', '-gray', '-f', str(page), '-l', str(page), '-png', str(Path(P) / paper)], capture_output=True, check=True)
    return Image.open(BytesIO(r.stdout)).convert('L').crop(box)


if __name__ == '__main__':
    P, out = sys.argv[1:]
    for name, paper, page, box, row in CUTS:
        im = cut(P, paper, page, box)
        im.save(Path(out) / name, optimize=True)
        mark = im.crop((15, row[0], im.size[0] - 15, row[1])).point(lambda v: 255 if v < 140 else 0).getbbox() if row else None
        print(name, im.size, 'the answer:', mark and (mark[0] + 15, mark[1] + row[0], mark[2] + 15, mark[3] + row[0]))
