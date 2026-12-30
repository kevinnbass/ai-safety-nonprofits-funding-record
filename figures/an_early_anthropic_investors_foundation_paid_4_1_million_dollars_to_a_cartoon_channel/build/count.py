"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation and payment in its document and counts the words again."""
import argparse
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = "# An early Anthropic investor's foundation paid $4.1 million to a cartoon channel\n"
FILMS = (('film on Anthropic', 'lw_v_ai-sleeper-agents-how-anthropi.txt', 'Imagine an AI system tasked', 'sleeper agent disaster.'),
         ('film on AI personas', 'lw_v_how-misaligned-ai-personas-lea.txt', 'In previous videos, we talked', 'lights out for all of us.'),
         ('film with ControlAI', 'lw_v_ra-x-controlai-video-what-if-a.txt', 'In 2023, Nobel Prize winners', 'for links to join now.'),
         ('donation page', 'ra_donate.txt', '', ''))


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(s):
    return re.sub(r'\s+', ' ', s).replace('\u2019', "'").replace('\u2018', "'").strip()


def payments(p):
    """every payment of the year to Rational Animations, read out of the return's own XML; what is approved for later is another list"""
    out = []
    for g in ET.parse(p).getroot().iter():
        if g.tag.endswith('}GrantOrContributionPdDurYrGrp'):
            v = {e.tag.split('}')[1]: (e.text or '').strip() for e in g.iter()}
            if 'RATIONAL ANIMATIONS' in v.get('BusinessNameLine1Txt', '').upper():
                out.append((f"${int(v['Amt']):,}", v['GrantOrContributionPurposeTxt']))
    return out


def check(args):
    Q, R, C = [draw_card.table(n) for n in ('quotations', 'payments', 'words_counted')]
    need(len({r['what'] for r in Q}) == len(Q) == 20, '20 quotations')
    dollars = [int(r['paid'].strip('$').replace(',', '')) for r in R]
    need(len(R) == 4 and sum(dollars) == 4128473 and sum(dollars[:3]) == 2717615, 'the money')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith(TITLE) and len(alt) < 1000, 'headline or ALT')
    for r in Q:
        need(f"| {r['what']} | \"{r['exact words']}\" | " in page, 'quotation on the page: '+r['what'])
    for r in R:
        need(f"| {r['paid']} | {r['purpose, as the return prints it']} |" in page, 'payment on the page: '+r['paid'])
    for r in C:
        need('| '+' | '.join([r['words']]+[r[f[0]] for f in FILMS])+' |' in page, 'count on the page: '+r['words'])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        S = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in S:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        T = {r['file']: flat((args.papers/r['file']).read_text(encoding='utf-8-sig')) for r in S if not r['address'].startswith('tables/')}
        for r in Q:
            need(r['exact words'] in T[r['file']] and r['exact words']+'zz' not in T[r['file']], 'quotation: '+r['what'])
        for name in dict.fromkeys(r['file'] for r in R):
            need(payments(args.papers/name) == [(r['paid'], r['purpose, as the return prints it']) for r in R if r['file'] == name], 'payments read again: '+name)
        need('<Desc>Video production (ControlAI)</Desc> <BusinessCd>512110</BusinessCd> <TotalRevenueColumnAmt>89271</TotalRevenueColumnAmt>' in T['irs_202633149349302128.xml'], 'the $89,271')
        for name, file, first, last in FILMS:
            t = T[file]
            if first:
                a = t.index(first)
                t = t[a:t.index(last, a)+len(last)]
            for r in C:
                need(len(re.findall(r'\b(?:'+r['pattern']+r')\b', t, re.I)) == int(r[name]), f"words counted again: {r['words']}, {name}")
        print(len(Q), 'quotations and', len(R), 'payments found,', len(C), 'words counted again in three scripts and one page.')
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
