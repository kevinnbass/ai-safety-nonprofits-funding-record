"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved paper and counts the grants again."""
import argparse
import csv
import hashlib
import html
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
LEFT = {'Institute for Family Studies', 'Mindstream Project Ltd.'}
ABROAD = {'Facta est Lux', 'IBA Karachi', 'ILINA Project', 'Impact Academy', 'Lausanne Movement', 'MOUATANA', 'The World Council of Churches', 'University of Ljubljana'}


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$]', '', html.unescape(t).lower())


def check(args):
    E, Q, T, A, C = [draw_card.table(n) for n in ('the_event_page', 'the_requests', 'the_ten_grants', 'what_speaks_against', 'the_other_course')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    money = [int(r['dollars recommended']) for r in T]
    need(len(T) == 10 and sum(money) == 1447530, 'the ten and their sum')
    need((len(E), len(Q), len(A), len(C)) == (8, 8, 15, 2), 'a row is missing')
    need(page.startswith('# An AI-safety event page called churches "distribution networks".\n') and len(alt) < 1000, 'headline or ALT')
    said = {r['part']: r['its words'] for r in E}
    need(all(said[x] in alt for x in ('the line before', 'the sentence', 'the line after')), 'a passage in ALT')
    body = page.split('](CARD.png)', 1)[1]
    need(all(r['its words'] in body for r in E+Q+A+C[1:]), 'a passage is wrong below the picture')
    need(f'**${sum(money):,} together**' in body, 'the sum below the picture')
    need(all(f"| {r['who']} | {r['for what, in short']} | {r['year']} | [${v:,}]({r['address']}) |" in body for r, v in zip(T, money)), 'a row of the ten on the page')
    need(all(f"| {r['in one word']} | {r['page']} | \"{r['its words']}\" |" in body for r in Q), 'a request on the page')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = lambda n: (args.papers/n).read_text(encoding='utf-8', errors='replace')
        flats = {r['saved file']: flat(text(r['saved file'])) for r in E+Q+T+A+C}
        for r in E+Q+T+A+C[:1]:
            need(flat(r['its words']) in flats[r['saved file']] and flat(r['its words'])+'zz' not in flats[r['saved file']], r['saved file']+': '+r['its words'][:60])
        need(b'/CreationDate(D:20261101' in (args.papers/'pid_mord_complete.pdf').read_bytes(), 'the day of the lessons')
        need('"start_at":"2026-08-01' in text('imago_luma.html'), 'the day of the event')
        # the guide's page has two columns: the right one, line by line
        right = ' '.join(re.split(r' {3,}', z.strip())[-1] for z in text('pid_facil.txt').split('\f')[int(C[1]['page'])-1].splitlines())
        need(flat(C[1]['its words']) in flat(right), 'the sign-up sheet in the guide')
        # each request stands on its page
        pages = text('pid_mord_complete.txt').split('\f')
        need(len(pages) == 39 and pages[38].strip() == '', '38 pages')
        for r in Q:
            need(flat(r['its words']) in flat(pages[int(r['page'])-1]), 'page '+r['page'])
        need(not any(x in flat(text(f)) for f in ('pid_mord_complete.txt', 'pid_facil.txt') for x in ('distributionnetwork', 'futureoflife')), 'the lessons name the sentence or the donor')
        need(not re.search(r'\b(congress|senator|senate)\b', text('pid_mord_complete.txt'), re.I), 'a senator in the lessons')
        # the grants, counted again: by project blocks, and by the amounts in the page's code
        blocks = {f: {n: int(v.replace(',', '')) for n, v in re.findall(r'Project title\n(.+)\nAmount recommended\n\$([\d,]+)\.00', text(f))} for f in ('fli_rfp.txt', 'fli_2025.txt', 'fli_multi.txt')}
        rfp = blocks['fli_rfp.txt']
        code = [int(x.replace(',', '')) for x in re.findall(r'\$([\d,]+)\.00', html.unescape(text('fli_rfp.html')))]
        need(len(rfp) == len(code) == 16 and sum(rfp.values()) == sum(code) == 1560276, 'the 16')
        mine = {(r['saved file'], r['name on the page of the donor']): int(r['dollars recommended']) for r in T}
        need(all(blocks[f][n] == v for (f, n), v in mine.items()), 'an amount')
        need({n for f, n in mine if f == 'fli_rfp.txt'} == set(rfp)-ABROAD, 'the eight of 2026')
        need(sum(v for n, v in rfp.items() if n not in ABROAD)+174000+484050 == sum(money), 'the sum, the other way')
        need(all(any(n in b for b in blocks.values()) for n in LEFT), 'the two left out')
        print(len(E+Q+T+A+C), 'quotations found in their papers, the grants counted again two ways.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
    need(len({r['who'] for r in T}) == 9, 'nine recipients')
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
