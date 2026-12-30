"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document and counts the words again."""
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
TITLE = '# They planned an AI doom film for worried parents on Friday night\n'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(s):
    s = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', s)
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    return re.sub(r'\s+', ' ', s).replace('\u2019', "'").replace('\u2018', "'").strip()


def pitch(t, first):
    """the makers' own text, without the comments"""
    a = t.index(first)
    return t[a:re.compile(r'Comments \d+ Donations').search(t, a).start()]


def check(args):
    Q, C = draw_card.table('quotations'), draw_card.table('words_counted')
    q = {r['what']: r['exact words'] for r in Q}
    also = list(Q[0])[6]
    need(len(q) == len(Q) == 20 and sum(bool(r[also]) for r in Q) == 9, '20 quotations, 9 of them also in the post of April 2025')
    need('$1.8 million' in q['the money'] and '$205,094 from 47 donors' in q['the money'], 'the money')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith(TITLE) and len(alt) < 1000, 'headline or ALT')
    for r in Q:
        need(f"| {r['what']} | \"{r['exact words']}\" | " in page, 'quotation on the page: '+r['what'])
    for r in C:
        need(f"| {r['words']} | {r['pitch of 2025']} | {r['pitch of November 2026']} |" in page, 'count on the page: '+r['words'])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        S = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in S:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        T = {r['file']: flat((args.papers/r['file']).read_text(encoding='utf-8')) for r in S if not r['address'].startswith('tables/')}
        for r in Q:
            need(r['exact words'] in T[r['file']] and r['exact words']+'zz' not in T[r['file']], 'quotation: '+r['what'])
            need(bool(r[also]) == (r['exact words'] in T['lw_making_god.html']), 'the post of April 2025: '+r['what'])
        need('Nov 19, 2026' in T['tailend.html'] and 'Mar 31, 2025' in T['making_god.html'] and '15th Apr 2025' in T['lw_making_god.html'], 'the days')
        old = pitch(T['making_god.html'], 'Making God Update [4th July 2025]')
        new = pitch(T['tailend.html'], 'Tail End Films is raising seed funding')
        for r in C:
            for t, col in ((old, 'pitch of 2025'), (new, 'pitch of November 2026')):
                need(len(re.findall(r'\b(?:'+r['pattern']+r')\b', t, re.I)) == int(r[col]), 'words counted again: '+r['words'])
        print(len(Q), 'quotations found,', len(C), 'words counted again in two pitches.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, k = line.split('  ', 1)
        need(digest(ROOT/k) == a, k)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, OSError) as exc:
        sys.exit('count: FAIL: '+str(exc))
