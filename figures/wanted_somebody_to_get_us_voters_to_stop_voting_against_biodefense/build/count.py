"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document, counts the ten pages and adds up the awards again."""
import argparse
import csv
import datetime
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = '# Wanted: somebody to get US voters to "stop voting against" biodefense\n\n!['
WORDS = ('voters', 'stop voting', 'public opinion', 'biosecurity')


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def seen(p):
    s = re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', p.read_text(encoding='utf-8'))
    return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', s))).replace('\u2019', "'").replace('\u2018', "'")


def tight(s):
    return re.sub(r'\s', '', s)


def check(args):
    Q, A, P = [draw_card.table(n) for n in ('quotations', 'awards', 'ten_projects_counted')]
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith(TITLE) and len(alt) < 1000, 'headline or ALT')
    for r in Q:
        need(f"| \"{r['exact words']}\" | {r['day']} |" in page and r['address'] in page, 'quotation on the page: '+r['key'])
    K = {r['key']: r['exact words'] for r in Q}
    for s in re.findall(r'"([^"]+)"', alt)[1:]:
        need(any(s in v for v in K.values()) or s == 'stop voting against', 'quotation in ALT: '+s)
    total = sum(int(r['dollars awarded']) for r in A)
    need(total == 32058653 and page.count(f'${total:,}') == 2 and f'${total:,}' in limits, 'the sum of the awards')
    for r in A:
        need(f"| [{r['day']}]({r['address']}) | ${int(r['dollars awarded']):,} |" in page, 'award on the page: '+r['day'])
    for r in P:
        need(f"| [{r['project']}]({r['address']}) | "+' | '.join(r['times: '+w] for w in WORDS)+' |' in page, 'project on the page: '+r['project'])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        X = {f: tight(seen(args.papers/f)) for f in {r['saved file'] for r in Q}}
        for r in Q:
            need(tight(r['exact words']) in X[r['saved file']] and tight(r['exact words'])+'zz' not in X[r['saved file']], 'not in its document: '+r['key'])
        live = tight((args.papers/'project_page_live.txt').read_text(encoding='utf-8'))
        for k in ('political', 'voters', 'goal', 'fifty', 'owner 3', 'question 4', 'question 5', 'funded'):
            need(tight(K[k]) in live.replace('\u2019', "'"), 'not on the live page: '+k)
        J = sorted(json.loads((args.papers/'coefficient_giving_rows.json').read_text(encoding='utf-8')), key=lambda r: r['award_date'])
        need([(datetime.datetime.fromtimestamp(j['award_date'], datetime.timezone.utc).strftime('%Y-%m-%d'), str(j['grant_amount']), j['title'], j['organization_name']) for j in J] == [(r['day'], r['dollars awarded'], 'General Support', ['BlueDot Impact']) for r in A], 'the list of awards')
        for r in P:
            s = seen(args.papers/r['saved file']).lower()
            for w in WORDS:
                need(len(re.findall(r'\b'+w+r'\b', s)) == int(r['times: '+w]), f"counted again, {w}: {r['project']}")
            need(tight(r['project']) in X['research.html'], 'not on the list: '+r['project'])
        print(len(Q), 'quotations found, ten pages counted again, five awards added up again.')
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
    except (ValueError, KeyError, AttributeError) as exc:
        sys.exit('count: FAIL: '+str(exc))
