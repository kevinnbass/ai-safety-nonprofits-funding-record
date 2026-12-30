"""Check the tables, the page and all pixels. --papers FOLDER reads the signers out of the letter again and finds every quotation in its paper."""
import argparse
import csv
import datetime
import hashlib
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = '19 asked lawmakers about AI money. 8 have ties of their own.'
NAME = 'name, if the signer leads a group or holds office'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$|]', '', t.lower())


def check(args):
    S, M, Q = [draw_card.table(n) for n in ('the_19_signers', 'the_money_and_its_days', 'passages')]
    tied = [r for r in S if r['tie to AI-safety money'] == 'yes']
    need([int(r['place in the letter']) for r in S] == list(range(1, 20)) and len(tied) == 8, '8 of 19')
    n = {g: sum(r['signed as'].endswith(g) for r in tied) for g in ('Humans First', 'Young People’s Alliance', 'Institute for Family Studies', 'Future of Life Institute')}
    need(list(n.values()) == [3, 2, 1, 1] and [r['signed as'] for r in tied if r[NAME] == 'Max Tegmark'] == ['Professor, MIT'], 'who the eight are')
    need(all((r['the tie'] == 'none found') == (r not in tied) for r in S), 'the eleven')
    for g, who in (('Institute for Family Studies', 'Institute for Family Studies'), ('Young People’s Alliance', 'Young People’s Alliance Education Fund')):
        usd = {f"${int(m['dollars']):,}" for m in M if m['group'] == who and m['what'] == 'grant, recommended'}
        need({r['how much'] for r in tied if r['signed as'].endswith(g) and r['how much'] != 'the same grant'} == usd, 'the sum of '+g)
    for m in M:
        if m['dollars'] and m['what'].startswith('another giver'):
            need(f"${int(m['dollars']):,}" in (ROOT/'README.md').read_text(encoding='utf-8'), 'another giver on the page')
    page, limits, alt = [(ROOT/f).read_text(encoding='utf-8') for f in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# '+TITLE+'\n') and len(alt) < 1000, 'headline or ALT')
    need(all(q['the words'] in page for q in Q if q['what'] != 'who signs') and all(r['signed as'] in page for r in S), 'passages on the page')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        listed = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in listed:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        def read(f):
            return (args.papers/f).read_text(encoding='utf-8')
        text = read('letter_20260427.txt')
        signed = [x.split(': ', 1) for x in text.split('Sincerely,\n', 1)[1].split('\nFootnotes', 1)[0].split('\n')]
        need([x[1] for x in signed] == [r['signed as'] for r in S], 'the signers in the letter')
        need(all(r[NAME] in ('', x[0]) for r, x in zip(S, signed)), 'the names in the letter')
        copy = flat(read('letter_copy_20261124.txt'))
        need(all(flat(a+b) in copy for a, b in signed), 'the signers in the copy of November')
        body = text[text.index('Dear Speaker'):text.index('Sincerely,')]+text[text.rindex('\nFootnotes'):]
        words = ('Future of Life', 'Center for AI Safety', 'grant', 'loan', 'Humans First.', 'Tegmark', 'Aguirre', 'Family Studies', 'Young People')
        found = [w for w in words if w.lower() in body.split('Paid for by')[0].replace('\nHumans First.\n', '').lower()]
        need(not found and 'Leading the Future' in body, 'the letter does speak of it: '+str(found))
        need(len(re.findall(r'^\[\d+\]', body, re.M)) == 14, 'the footnotes')
        for r in Q+M:
            p = flat(read(r['saved file']))
            need(flat(r['the words']) in p and flat(r['the words'])+'zz' not in p, r['saved file']+': '+r['the words'][:50])
            if r.get('dollars'):
                need(f"{int(r['dollars']):,}" in read(r['saved file']) or r['dollars'] in read(r['saved file']), 'dollars in '+r['saved file'])
        order = [x[0] for x in signed]
        need(order[0] == 'Amy Kremer' and order.index('Anthony Aguirre') == order.index('Max Tegmark')+1, 'the first name and the two signatures')
        need(re.search(r'III\.\s+Our Demands.*?\n1\.\nPublicly renounce the endorsement and disclose any financial ties', body, re.S), 'the first demand')
        nbc, letter = datetime.date(2026, 3, 19), datetime.date(2026, 4, 27)
        need(f'{nbc:%B %d, %Y}' in read('nbc_20260319.txt') and f'{letter:%B %d, %Y}' in text and f'{(letter-nbc).days} days before the letter' in page, 'days between NBC News and the letter')
        need((datetime.date(2026, 5, 12)-letter).days == 15 and '15 days after the letter' in page, 'days between the letter and the grant page')
        need('Primary investigator\nSam Hiner' in read('grant_youth.txt') and 'Sam Hiner' in order, 'the signer on the grant page')
        need('"honors":"President, FLI' in read('super.html') and '"jobTitle":"Professor of Physics","adminAuthenticated":true,"confirmedNameEmailMatch":true,"name":"Max Tegmark"' in read('super.html'), 'the other statement')
        need('flatly denying that FLI was funding them' in read('verge_abf_copy.txt'), 'the denial')
        for f, w in (('grant_youth.txt', '12 May, 2026'), ('grant_family.txt', '17 July, 2026'), ('institute_grants.txt', '$498,114'), ('institute_grants.txt', '$550,000')):
            need(flat(w) in flat(read(f)), w)
        print(len(S), 'signers read in the letter again,', len(Q)+len(M), 'passages found, no word in the letter on the signers’ own money.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, f = line.split('  ', 1)
        need(digest(ROOT/f) == a, f)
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
