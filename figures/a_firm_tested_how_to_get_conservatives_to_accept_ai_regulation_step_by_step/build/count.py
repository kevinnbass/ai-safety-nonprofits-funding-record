"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document and counts the words again."""
import argparse
import csv
import hashlib
import html
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def norm(s):
    """one kind of quotation mark, one space, words joined again at the end of a line"""
    return re.sub(r'(\w)- (\w)', r'\1-\2', re.sub(r'\s+', ' ', re.sub('[“”"‘’]', "'", s))).strip()


def read(p):
    if p.suffix == '.pdf':
        return norm(subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, text=True, check=True).stdout)
    s = re.sub(r'(?s)<(script|style).*?</\1>', ' ', p.read_text(encoding='utf-8', errors='replace'))
    return norm(html.unescape(re.sub(r'<[^>]+>', ' ', s)))


def check(args):
    Q, S, C = [draw_card.table(n) for n in ('quotations', 'the_four_steps', 'counted_in_the_document')]
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# How to get conservatives to accept AI regulation, in four steps\n') and len(alt) < 1000, 'headline or ALT')
    n = {r['what']: int(r['times']) for r in C}
    need((n['script'], n['how many took part'], n['who paid'], n['campaign or campaigns']) == (4, 0, 0, 0) and n['respondent or respondents'] > 0, 'the counted words')
    need('"Script" stands there 4 times, a number of people 0 times, a payer 0 times.' in page, 'the counts on the page')
    need((date(2026, 7, 28)-date(2026, 7, 23)).days == 5 and 'five days before the first test' in page, 'the days')
    # every passage in quotation marks on the card's list and on the page stands in the table of quotations
    pool = ' '.join(norm(r['exact words']) for r in Q)
    for r in S:
        need(norm(r['name']) in pool, r['name'])
        for s in re.findall('“([^”]+)”', r['words']+' '+r['what the firm says about it']):
            need(norm(s) in pool, 'step '+r['step']+': '+s)
    need('grudgingly willing to accept government regulation' in pool, 'the end')
    p = norm(page)
    for r in S:
        need(all(norm(s) in p for s in re.findall('“([^”]+)”', r['words'])), 'step on the page '+r['step'])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        src = list(csv.DictReader(f, delimiter='\t'))
    for r in src:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        T = {r['file']: read(args.papers/r['file']) for r in src if not r['address'].startswith('tables/')}
        for r in Q:
            s = norm(r['exact words'])
            need(s in T[r['file']], 'not in its document: '+s[:70])
            need(s+'zz' not in T[r['file']], 'control')
        E = T['engagious_aug2026.pdf']
        for r in C:
            need(len(re.findall(r['rule'], E, re.I)) == int(r['times']), 'counted again: '+r['what'])
        rule = {r['what']: r['rule'] for r in C}
        need(re.search(rule['how many took part'], 'with 48 respondents') and re.search(rule['who paid'], 'paid for by a client'), 'the rules can hit')
        need('Engagious' in E and 'Engagious' not in T['lieu_moran_killswitch.html'], 'the press release and the firm')
        print(len(Q), 'quotations found,', len(C), 'words counted again.')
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
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
