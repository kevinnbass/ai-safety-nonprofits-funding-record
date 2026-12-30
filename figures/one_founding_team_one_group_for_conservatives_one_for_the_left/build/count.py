"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved paper."""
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
TITLE = 'One founding team. One group for conservatives. One for the left.'
LEFT, RIGHT = 'the new group, its job ads of May 1, 2026', 'Humans First, its site on December 29, 2026'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    t = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', t)
    return re.sub(r'[^a-z0-9$]', '', html.unescape(re.sub(r'<[^>]+>', '', t)).lower())


def check(args):
    A, O, D, E, P, M = [draw_card.table(n) for n in ('the_four_ads', 'the_same_opening', 'three_demands', 'from_one_group_to_two', 'who_paid', 'only_humans_first')]
    need(len(A) == 4 and all(a['posted'] == '2026-05-01' for a in A), 'four ads of May 1')
    need(sorted(a['job'].split(', ')[1] for a in A) == ['Michigan', 'Michigan', 'New York', 'Virginia'], 'the states')
    need(sorted(a['pay a year'] for a in A) == ['$120,000', '$90,000', '$90,000', '$90,000'], 'the pay')
    for c in ('why the group exists', 'the opening', 'the demands'):
        need(len({a[c] for a in A}) == 1, 'the four ads differ in '+c)
    need([o['side'] for o in O] == ['conservatives', 'left'] and O[1]['the words'] == A[0]['the opening'], 'the two openings')
    need((len(D), len({d['subject'] for d in D}), len({d[LEFT] for d in D})) == (4, 3, 3) and all(d[LEFT] in A[0]['the demands'] and d[RIGHT] for d in D), 'three demands')
    need(all(d[LEFT].endswith('.') for d in D) and re.sub(r'\W', '', A[0]['the demands']).endswith(re.sub(r'\W', '', ''.join(dict.fromkeys(d[LEFT] for d in D)))), 'the three demands are whole')
    need(all(a['where applications go'] == 'a mailbox at humansfirst.com' for a in A), 'the mailbox')
    need([r['day'] for r in E] == sorted(r['day'] for r in E), 'days in order')
    page, limits = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')]
    need(page.startswith('# '+TITLE+'\n') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
    need(A[0]['why the group exists'] in page and all(o['the words'] in page for o in O) and all(d[k] in page for d in D for k in (LEFT, RIGHT)), 'passages on the page')
    need(all(r['the words'] in page for r in E+P) and all(m[RIGHT] in page for m in M), 'words on the page')
    need('@' not in page+limits+(ROOT/'ALT.txt').read_text(encoding='utf-8')+''.join(p.read_text(encoding='utf-8') for p in (ROOT/'tables').glob('*.tsv')), 'a mail address')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        listed = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in listed:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {}

        def paper(f):
            if f not in text:
                text[f] = flat((args.papers/f).read_text(encoding='utf-8', errors='replace'))
            return text[f]

        def find(f, words):
            need(flat(words) in paper(f) and flat(words)+'zz' not in paper(f), f+': '+words[:60])
            return 1
        n = sum(find(a['saved file'], a[c]) for a in A for c in ('why the group exists', 'the opening', 'the demands', 'pay a year'))
        n += sum(find(r['saved file'], r['the words']) for r in O+E+P)
        n += sum(find(d['saved file'], d[RIGHT])+find(d['saved file of the ad'], d[LEFT]) for d in D)
        n += sum(find(m['saved file'], m[RIGHT]) for m in M)
        raw = [(args.papers/a['saved file']).read_text(encoding='utf-8', errors='replace').lower().count('@humansfirst.com') for a in A]
        need(all(k >= 2 for k in raw), 'the mailbox in four ads')
        days = (args.papers/'web/ad_dates.tsv').read_text(encoding='utf-8')
        need(all(a['address'].split('/jobs/')[1]+'\t05/01/2026' in days for a in A), 'the day of the ads')
        ads = [a['saved file'] for a in A]+[r['saved file'] for r in P if r['the words'] == 'real funding, serious backers']
        need(len(ads) == 5, 'five ads')
        for f in ads:
            need(not any(flat(w) in paper(f) for w in ('photo ID', 'H-1B', 'AI Race', 'China', 'Flock', 'preemption', 'Center for AI Safety')), 'the lender or a demand of Humans First alone in an ad: '+f)
        print(n, 'quotations found in their papers; the mailbox stands in four ads; the lender, the AI race, China, photo ID and H-1B in none of five.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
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
