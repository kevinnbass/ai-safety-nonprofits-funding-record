"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every passage in its saved page and counts the section's sentences in every copy again."""
import argparse
import csv
import hashlib
import html
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'Tarbell recruited AI reporters to "lead the public debate."'
WORDS = 'lead the public debate'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%?&]', '', html.unescape(t).lower())


class Text(HTMLParser):
    """a second way to read a page, apart from the program that made the tables"""
    def __init__(self):
        super().__init__()
        self.off, self.out = 0, []

    def handle_starttag(self, tag, attrs):
        self.off += tag in ('script', 'style')

    def handle_endtag(self, tag):
        self.off -= tag in ('script', 'style') and self.off > 0

    def handle_data(self, data):
        if not self.off:
            self.out.append(data)


def read(p):
    x = Text()
    x.feed(p.read_text(encoding='utf-8', errors='replace'))
    return ' '.join(x.out)


def check(args):
    S, C, M, G = [draw_card.table(n) for n in ('the_sentences', 'the_copies', 'the_menus', 'the_grants')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(S), len(C), len(M), len(G)) == (37, 11, 18, 5), 'a row is missing')
    q = {r['key']: r['its words'] for r in S}
    why = [q[f'why_{i}'] for i in (1, 2, 3, 4)]
    num = 'sentences of the section, of 4'
    need([(r['day'], r[num]) for r in C if r['page'] == 'fellowship page'] == [('2026-08-12', '4'), ('2026-10-19', '0'), ('2026-11-17', '0'), ('2026-11-24', '0'), ('2026-12-30', '0')], 'the copies')
    need(sum(r['day'] == '2026-12-30' for r in C) == 7 and 'I opened 7 of its pages' in limits, 'the pages of today')
    for day in ('2026-08-12', '2026-12-30'):
        need(', '.join(r['entry'] for r in M if r['day'] == day)+'.' in alt, 'the menu in the description')
    need(all(q[k] in page for k in ('good_policies', 'topics_2022', 'focus', 'goal_2026', 'extinction', 'open_minded', 'truth_now', 'call_2025', 'call_2025_who', 'call_2026', 'call_2026_when', 'grants_impact')), 'a passage is missing on the page')
    tarbell = [int(r['dollars']) for r in G if r['to'].startswith('Tarbell')]
    need((sum(tarbell), len(tarbell)) == (22101930, 4) and '$22,101,930 in four grants' in page, 'the grants')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE), 'headline or ALT')
    for r in C:
        link = f"[{r['page']}]({r['address']})" if r['address'].startswith('http') else f"{r['page']}, {r['address']}"
        need(f"| {r['day']} | {link} | {r[num]} of 4 | {r['a heading Why?']} | {r['the words lead the public debate']} |" in page, 'a copy on the page')
    known = {f"{int(r['dollars']):,}" for r in G} | {f'{sum(tarbell):,}'}
    known |= {x for r in S for x in re.findall(r'\$(\d[\d,]*\d)', r['its words'])}
    said = [flat(r['its words']) for r in S]+[flat(' '.join(why)), flat(' '.join(why[:3])), flat(q['control']+q['tell']), flat('Why?')]
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words):
            need(any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
        for x in re.findall(r'\$(\d[\d,]*\d)', words):
            need(x in known, name+' has a sum that is in no table: $'+x)
        need(not re.search(r'\b(hid|hidden|scrubbed|lied|secretly|quietly|paid Tarbell|propaganda)\b', words, re.I), name+' says too much')
    need(all(x in page for x in ('The new page doesn\'t say why', 'An award isn\'t a payment', 'isn\'t the same as support', 'complete control over everything they publish', 'mission statement', 'not older versions of the page', 'by the group that ran the program then', 'not a page of Tarbell\'s')), 'a limit is missing')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {n: read(args.papers/n) for n in {r['saved file'] for r in S+C}}
        for r in S:
            need(flat(r['its words']) in flat(text[r['saved file']]), r['saved file']+': '+r['its words'][:60])
        for day, n in (('2026-08-12', 'archive/aug12.html'), ('2026-12-30', 'today/tarbell_fellowship_20261230.html')):
            need(flat(''.join(r['entry'] for r in M if r['day'] == day)) in flat(text[n]), 'the menu in '+n)
        for r in C:
            t = text[r['saved file']]
            need(flat('AI journalism') in flat(t), 'control: a page without its own subject, '+r['saved file'])
            need(sum(flat(s) in flat(t) for s in why) == int(r[num]), 'the sentences in '+r['saved file'])
            need((WORDS in re.sub(r'\s+', ' ', t).lower()) == (r['the words lead the public debate'] == 'yes'), 'the words in '+r['saved file'])
            need(bool(re.search(r'\bWhy\?', t)) == (r['a heading Why?'] == 'yes'), 'the heading in '+r['saved file'])
        with (args.papers/'coefficient_giving_grants_table.tsv').open(encoding='utf-8', newline='') as f:
            need([(r['award_date_utc'], r['usd'], r['grantee']) for r in csv.DictReader(f, delimiter='\t')] == [(r['award day'], r['dollars'], r['to']) for r in G], 'the grants in their table')
        print(len(S), 'passages found in their pages;', len(C), 'pages counted again.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for n, im in draw_card.pictures():
        with Image.open(ROOT/n) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+n)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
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
