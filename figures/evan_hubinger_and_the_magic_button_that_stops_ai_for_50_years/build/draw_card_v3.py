"""Draws CARD_v3.png: Evan Hubinger's sentence of October 2023, large, and Dario Amodei's of October 2024 under it, both word for word (the second without its first four words).
Needs Pillow: python3 -IB build/draw_card_v3.py [FOLDER]   (without a folder: into the page itself)
The words come from tables/what_they_wrote.tsv, the letters from build/fonts. The line breaks and the yellow are ours."""
import csv
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, L, R = 3000, 130, 2870
PAPER, INK, SEC, MUTED, RUST, YELLOW, EDGE = '#faf9f5', '#141413', '#4a4843', '#6b675f', '#9a3e20', '#ffe37a', '#a49c8c'
# our line breaks; what stands between two stars gets the yellow
BUTTON = ("I'm happy to state on the record",
          'that, if I had a magic button',
          'that I could press that would',
          '*stop all AGI progress for 50 years,*',
          'I would *absolutely press*',
          '*that button.*')
CENTURY = ('… my basic prediction is that AI-enabled biology and medicine',
           'will allow us to compress the progress that human biologists',
           'would have achieved over *the next 50-100 years into 5-10 years.*')


def font(n, w, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def check_words():
    with (ROOT/'tables/what_they_wrote.tsv').open(encoding='utf-8', newline='') as f:
        words = {r['source_id']: r['words'] for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)}
    for source, lines in (('S1', BUTTON), ('S5', CENTURY)):
        said = ' '.join(lines).replace('*', '')
        # three dots at the start: the sentence begins a little earlier, and from here on it is whole
        if not (words[source].endswith(said[2:]) if said.startswith('… ') else words[source] == said):
            raise SystemExit('the words on the card are not the words in the table: '+source)


def draw():
    check_words()
    im = Image.new('RGB', (W, 3600), PAPER)
    g = ImageDraw.Draw(im)

    def text(x, y, s, n, w=450, c=INK, serif=False):
        f = font(n, w, serif)
        s = s.replace("'", '\u2019')
        b = g.textbbox((x, y), s, font=f, anchor='ls')
        if n < 44 or b[0] < L-14 or b[2] > R+14:
            raise SystemExit(f'too small or out of the card: {s} {b}')
        g.text((x, y), s, font=f, fill=c, anchor='ls')
        return x+f.getlength(s)

    def passage(lines, top, n, step, pad):
        """a whole sentence on white in a thin frame, the yellow under its marked words"""
        f, x0 = font(n, 500, True), L+70
        end = top+2*pad+step*(len(lines)-1)+round(n*.92)
        g.rectangle((L, top, R, end), fill='white', outline=EDGE, width=4)
        for i, line in enumerate(lines):
            y, x = top+pad+round(n*.70)+i*step, x0
            for k, part in enumerate(line.replace("'", '\u2019').split('*')):
                wide = f.getlength(part)
                if k % 2:
                    g.rectangle((x-round(n*.07), y-round(n*.84), x+wide+round(n*.07), y+round(n*.27)), fill=YELLOW)
                if x+wide > R-40:
                    raise SystemExit('out of the frame: '+line)
                g.text((x, y), part, font=f, fill=INK, anchor='ls')
                x += wide
        return end

    text(L-6, 262, 'A man at Anthropic wrote he\'d', 184, 640, INK, True)
    text(L-6, 462, 'stop human-level AI for 50 years', 184, 640, RUST, True)
    text(L, 588, 'If he had a magic button. That was in 2023. Today he heads a safety team there.', 70, 420, SEC)

    x = text(L, 762, 'Evan Hubinger', 66, 700)
    text(x+26, 762, 'on the forum LessWrong, October 25, 2023', 66, 450, SEC)
    y = passage(BUTTON, 800, 176, 244, 84)

    x = text(L, y+136, 'His boss, Dario Amodei', 66, 700)
    text(x+26, y+136, 'on what AI could do for medicine, October 2024', 66, 450, SEC)
    y = passage(CENTURY, y+174, 90, 132, 54)

    text(L, y+110, 'AGI is an AI that can do about everything a person can. There\'s no such button. Hubinger speaks for himself,', 50, 450, SEC)
    text(L, y+182, 'and he wrote that a general pause by governments wouldn\'t be good policy. Amodei\'s essay doesn\'t mention him.', 50, 450, SEC)
    text(L, y+270, 'Sources: LessWrong; Amodei\'s essay "Machines of Loving Grace." Set in our type, the yellow is ours.'.replace(' "', ' \u201c').replace('"', '\u201d'), 46, 450, MUTED)
    end = y+350
    if end > 3600:
        raise SystemExit('too high: '+str(end))
    return im.crop((0, 0, W, end))


if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
    out.mkdir(parents=True, exist_ok=True)
    draw().save(out/'CARD_v3.png', optimize=True)
    print('card: drawn')
