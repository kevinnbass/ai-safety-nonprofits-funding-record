"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document and counts again."""
import argparse
import csv
import hashlib
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent
WORDS = (('third party voices', 'with or without a hyphen, one voice or more', r'\bthird[- ]party voices?\b'),
         ('surrogate program', 'these two words side by side', r'\bsurrogate program'),
         ('message discipline', 'these two words side by side', r'\bmessage discipline\b'),
         ('talking points', 'these two words side by side', r'\btalking points\b'),
         ('bipartisan', 'the word anywhere in the ad', r'\bbipartisan\b'),
         ('disclose, disclosure or disclaimer', 'every word that begins with disclos or disclaim', r'\bdiscl(?:os|aim)'))
BOARD = "Anthropic's 735 ads"
SEVEN = ('pac_civil', 'ari_comms', 'ari_dga', 'ari_regional', 'ari_sap', 'ari_spd', 'ari_vpstate')


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(s):
    for _ in range(3):
        s = html.unescape(s)
    s = re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', s))
    return re.sub(r'\s+', ' ', s).replace('\u2019', "'").replace('\u2013', '-')


def ad(p):
    """the ad alone, without the job board's menus"""
    s = clean(p.read_text(encoding='utf-8'))
    a, b = s.find('Organization: Americans for Responsible Innovation'), s.find('Earn a certificate')
    if b < 0:
        b = s.find('More News & Resources')
    need(0 < a < b, 'where the ad begins and ends: '+p.name)
    return s[a:b]


def seven(papers):
    out = []
    for n in SEVEN:
        raw, s = (papers/(n+'.html')).read_text(encoding='utf-8'), ad(papers/(n+'.html'))
        url = re.search(r'rel="canonical" href="([^"]+?)/?"', raw)[1]
        title = html.unescape(re.search(r'(?s)<h1[^>]*>(.*?)</h1>', raw)[1]).strip()
        m, d, y = re.search(r'Date Posted: (\d\d)/(\d\d)/(\d{4})', s).groups()
        out.append((title, f'{y}-{m}-{d}', url, 'yes' if re.search(WORDS[0][2], s, re.I) else 'no', n+'.html'))
    return out


def sets(papers):
    a = {r[0]: ad(papers/r[4]) for r in seven(papers)}
    j = json.loads((papers/'anthropic_735_ads_20261230.json').read_text(encoding='utf-8'))
    j = j['jobs'] if isinstance(j, dict) else j
    need(len(a) == 7 and len(j) == 735, 'seven and 735 ads')
    b = [(x['title'].strip(), clean(x['content'])) for x in j]
    return {'ari': {k: sorted(t for t, s in a.items() if re.search(r, s, re.I)) for k, _, r in WORDS},
            'anthropic': {k: sorted(t for t, s in b if re.search(r, s, re.I)) for k, _, r in WORDS}}


def grants(papers):
    x = ET.parse(papers/'ari_990_2025.xml').getroot()
    g = lambda e, n: next((c.text for c in e.iter() if c.tag.split('}')[-1] == n), '')
    rows = [(g(r, 'BusinessNameLine1Txt'), g(r, 'PurposeOfGrantTxt'), int(g(r, 'CashGrantAmt'))) for r in x.iter() if r.tag.split('}')[-1] == 'RecipientTable']
    total = int(g(x, 'CYGrantsAndSimilarPaidAmt'))
    return [*((a, b, f'{c:,}') for a, b, c in rows), ('not named in the return', '-', f'{total-sum(r[2] for r in rows):,}'), ('all', '-', f'{total:,}')]


def check(args):
    from PIL import Image, ImageChops
    import draw_card
    Q, J, N, A, G = [draw_card.table(n) for n in ('quotations', 'three_jobs', 'words_counted', 'seven_ads_of_the_group', 'grants_2025')]
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# A group for AI laws vets its "third party voices"\n') and len(alt) < 1100, 'headline or ALT')
    need(all(r['exact words'] in page for r in Q), 'a quotation is missing on the page')
    for r in J:
        need(f"| {r['job']} | \"{r['for whom, in the words of the ad']}\" | {r['pay a year']} | {r['posted']} |" in page, 'a job on the page: '+r['job'])
    for r in N:
        need(f"| {r['words']} | {r['the seven ads of the group']} | {r[BOARD]} |" in page, 'a count on the page: '+r['words'])
    for r in G:
        need(f"| {r['to']} | {r['for']} | ${r['dollars']} |" in page, 'a grant on the page: '+r['to'])
    d = [int(r['dollars'].replace(',', '')) for r in G]
    need(sum(d[:-1]) == d[-1] == 70600 and sum(r['names a third party voices program'] == 'yes' for r in A) == 1 and len(A) == 7, 'the grants or the ads')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        T = {f: clean((args.papers/f).read_text(encoding='utf-8')) for f in {r['file'] for r in Q}}
        for r in Q:
            need(r['exact words'] in T[r['file']] and r['exact words']+'zz' not in T[r['file']], 'not in its document: '+r['exact words'][:60])
        for f in ('pac_civil.html', 'ari_comms.html'):
            s = clean((args.papers/'live'/f).read_text(encoding='utf-8'))
            need(all(r['exact words'] in s for r in Q if r['file'] == f), 'the ad opened again: '+f)
        listed = (args.papers/'aisafetycom.html').read_text(encoding='utf-8')
        i = listed.index('"name\\":\\"Coalitions Associate, National Security and Data Centers')
        x = listed[i:listed.index('datePublished', i)+30]
        need('593 jobs' in listed and '$100,000 \u2013 $115,000' in x and '2026-12-21' in x, 'the twin job in the list')
        need('$265,000' in T['live/anthropic.html'] and '$295,000' in T['live/anthropic.html'], "Anthropic's pay")
        for r, k in zip(J, ('pac_civil.html', 'aisafetycom.html', 'ari_comms.html')):
            need(r['for whom, in the words of the ad'] in T[k], 'for whom: '+r['job'])
        S = sets(args.papers)
        for r in N:
            a, b = S['ari'][r['words']], S['anthropic'][r['words']]
            need([str(len(a)), '; '.join(a) or '-', str(len(b)), '; '.join(b) or '-'] == list(r.values())[2:], 'counted again: '+r['words'])
        need([tuple(r.values()) for r in A] == seven(args.papers), 'the seven ads, read again')
        need([tuple(r.values()) for r in G] == grants(args.papers), 'the grants, read again')
        c = (args.papers/'ari_990_2025.xml').read_text(encoding='utf-8')
        need(re.search(r'BRAD CARSON</PersonNm>\s*<PersonTitleTxt>PRESIDENT<', c), 'the president')
        print(len(Q), 'quotations found,', len(A), 'and 735 ads counted again.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, k = line.split('  ', 1)
        need(digest(ROOT/k) == a, 'manifest: '+k)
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
