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
TITLE = '# AI program pays creators $10,000: "Embed with an org. Scale their message."\n'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(s):
    s = html.unescape(re.sub('<[^>]+>', ' ', s))
    return re.sub(r'\s+', ' ', s).replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')


def check(args):
    Q, G, A, W = [draw_card.table(n) for n in ('quotations', 'the_seven_organizations', 'the_questions', 'words_on_the_website')]
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith(TITLE) and len(alt) < 1000, 'headline or ALT')
    for r in Q:
        need(f"| {r['what']} | {r['planner']} | [{r['document']}]({r['address']}) | \"{r['exact words']}\" | {r['day']} |" in page, 'row: '+r['what'])
    for r in W:
        need(f"| {r['words']} | {r['times']} | {r['note']} |" in page, 'count: '+r['words'])
    need(len(G) == 7 and all(r['organization'] in page and r['organization'] in alt for r in G), 'the seven organizations')
    need(len(A) == 26 and f'has {len(A)} questions' in page and [r['question'] for r in A if r['on money'] == 'taxes on the stipend'] == ['Will I owe taxes on the stipend?'], 'the questions')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        T = {k: (args.papers/n).read_text(encoding='utf-8') for k, n in (('home', 'frame_home.html'), ('texts', 'frame_app.js.txt'), ('post', 'lw_quest.txt'))}
        where = {'its website, home page': 'home', 'its website, questions and answers': 'texts', 'post on LessWrong': 'post'}
        C = {k: clean(s) for k, s in T.items()}
        C['texts'] = re.sub(r'\s+', ' ', html.unescape(T['texts']))
        for r in Q:
            need(r['exact words'] in C[where[r['document']]], 'quotation: '+r['what'])
        for r in W:
            n = len(re.findall(r'\bFTC\b', T['texts'])) if r['words'] == 'FTC' else T['texts'].lower().count(r['words'])
            need(n == int(r['times']), 'counted again: '+r['words'])
        need(re.findall(r'class="track-org-tag">([^<]+)<', T['home']) == [r['organization'] for r in G], 'the seven, read again')
        need(re.findall(r'class="faq-question">([^<]+)<', html.unescape(T['home'])) == [r['question'] for r in A], 'the questions, read again on the home page')
        print(len(Q), 'quotations found,', len(W), 'words counted again,', len(A), 'questions read again.')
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
