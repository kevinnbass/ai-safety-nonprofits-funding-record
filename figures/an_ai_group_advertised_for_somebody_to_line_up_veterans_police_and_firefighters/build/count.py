"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document, reads the tax returns and counts the 56 ads again."""
import argparse
import csv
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
need = draw_card.need


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(s):
    s = html.unescape(re.sub('<[^>]+>', ' ', re.sub(r'(?s)<(script|style).*?</\1>', ' ', s)))
    for a, b in (('\u2019', "'"), ('\u201c', '"'), ('\u201d', '"')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s)


def has(words, text):
    if words == 'veterans':
        text = re.sub(r'(?i)[^.\n]*(veteran status|people with disabilities)[^.\n]*', '', text)
    return words.lower() in text.lower()


def check(args):
    Q, S, M, C, A = [draw_card.table(n) for n in ('quotations', 'two_ads_side_by_side', 'the_money', 'counted_in_the_56_ads', 'all_56_ads')]
    said = {}
    for r in Q:
        said[r['document']] = said.get(r['document'], '')+' '+r['exact words']
    need(len(said) == 3, 'two ads and the release')
    for r in S:
        need(all(r[k] in said[k] for k in r if k != 'what'), 'side by side: '+r['what'])
    need([int(r['dollars']) for r in M] == [100000, 100000, 5133680], 'the money')
    need(len(A) == 56 and len({r['address']+r['title'] for r in A}) == 56, '56 ads')
    for r in C[:-1]:
        need(int(r['ads that have them']) == sum(a[r['words']] == 'yes' for a in A), 'the count: '+r['words'])
    need(C[-1]['ads that have them'] == '0', 'the control')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# Veterans, cops, firefighters: an AI group was hiring to line them up\n\n![') and len(alt) < 1000, 'headline or ALT')
    need(page.count('$80,000 to $120,000') == 2 and '$80,000 to $120,000' in alt and '$80,000–$120,000' in said['the ad for veterans, police and firefighters'], 'the pay')
    need(all(f"{int(r['dollars']):,}" in page for r in M) and all(f"| {r['words']} | {r['ads that have them']} |" in page for r in C), 'the numbers on the page')
    body = page.split('## Check it')[0]
    everything = ' '.join(said.values())
    own = {'advertised', 'was hiring', 'veterans', 'coordinate', 'parents, workers, veterans, and neighbors'}
    for q in re.findall(r'(?m)^> (.+)$', body)+[q for line in body.splitlines() if not line.startswith(('>', '![')) for q in re.findall(r'"([^"]+)"', line)]:
        need(q in everything or q in own, 'on the page and not in the table: '+q[:70])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        for r in Q:
            s = clean((args.papers/r['file']).read_text(encoding='utf-8'))
            need(r['exact words'] in s and r['exact words']+'zz' not in s, 'not in its document: '+r['exact words'][:60])
        X = [(args.papers/r['file']).read_text(encoding='utf-8') for r in M]
        grants = [z for z in re.findall(r'(?s)<RecipientTable>.*?</RecipientTable>', X[1]) if '<RecipientEIN>994575862<' in z]
        need('<EIN>994575862<' in X[0] and f"<ContributionsGiftsGrantsEtcAmt>{M[0]['dollars']}<" in X[0], 'the first return')
        need(len(grants) == 1 and f"<CashGrantAmt>{M[1]['dollars']}<" in grants[0] and 'IMPROVING PUBLIC UNDERSTANDING OF AI SAFETY' in grants[0], 'the grant')
        need('<EIN>994575862<' in X[2] and f"<CYContributionsGrantsAmt>{M[2]['dollars']}<" in X[2] and 'RESTRICTED' in X[2], 'the second return')
        need('<PersonNm>JASON SCHUKRAFT</PersonNm>' in X[0] and '<TitleTxt>PRESIDENT/TREASURER</TitleTxt>' in X[0], 'the president on the first return')
        need('Jason Schukraft' in (args.papers/'worldviews_winners.html').read_text(encoding='utf-8'), 'the article of 2023')
        J = json.loads((args.papers/'ads_56.json').read_text(encoding='utf-8'))
        need([j['address'] for j in J] == [a['address'] for a in A], 'the ads')
        for r in C:
            hits = [j['group']+': '+j['title'].strip() for j in J if has(r['words'], j['text'])]
            need(len(hits) == int(r['ads that have them']) and '; '.join(hits) == r['which'], 'counted again: '+r['words'])
        need(any('parents, workers, veterans, and neighbors' in j['text'] for j in J if j['group'] == 'Humans in Control'), 'the other group')
        print(len(Q), 'quotations found, three tax returns read, 56 ads counted again.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for f, im in draw_card.pictures():
        with Image.open(ROOT/f) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+f)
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
        sys.exit('count: FAIL — '+str(exc))
