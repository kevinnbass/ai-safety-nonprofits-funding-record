"""Cuts the four pieces for the card out of pictures of the saved pages.
python3 -IB build/make_crop.py PICTURES OUT_FOLDER   (PICTURES holds how2023_led.png, staff_bajekal.png, time_masthead.png and tuna_byline.png)"""
import sys
from pathlib import Path
from PIL import Image
CUTS = [('cut_2023.png', 'how2023_led.png', (36, 858, 2084, 954)),
        ('cut_staff.png', 'staff_bajekal.png', (3, 3, 1749, 114)),
        ('cut_masthead.png', 'time_masthead.png', (300, 82, 1980, 262)),
        ('cut_tuna.png', 'tuna_byline.png', (50, 24, 1730, 400))]


def cut(P, picture, box):
    with Image.open(Path(P) / picture) as f:
        return f.convert('RGB').crop(box)


if __name__ == '__main__':
    P, out = sys.argv[1:]
    for name, picture, box in CUTS:
        im = cut(P, picture, box)
        im.save(Path(out) / name, optimize=True)
        print(name, im.size)
