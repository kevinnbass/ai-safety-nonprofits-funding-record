"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document and counts names, grants and sums again."""
import argparse
import csv
import hashlib
import html
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
TITLE = "# Two early Anthropic investors paid $351,817 for a film about AI's risks\n"


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(s):
    s = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', s)
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    return re.sub(r'\s+', ' ', s).replace('\u2019', "'").replace('\u2018', "'").strip()


def check(args):
    from PIL import Image, ImageChops
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import draw_card
    Q, M, C = [draw_card.table(n) for n in ('quotations', 'payments', 'what_was_counted')]
    sums = [int(r['dollars']) for r in M]
    need(len(sums) == 3 and sum(sums) == 351817 and sum(sums[:2]) == 222755, 'the three payments add up')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith(TITLE) and len(alt) < 1000, 'headline or ALT')
    for r in Q:
        need(f"| {r['what']} | \"{r['exact words']}\" | " in page, 'quotation on the page: '+r['what'])
    for r in M:
        need(f"| ${int(r['dollars']):,} |" in page, 'sum on the page')
    for r in C:
        need(f"| {r['set']}, {r['part']} | {r['what was counted']} | {int(r['number']):,} |" in page, 'count on the page: '+r['what was counted'])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        S = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in S:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        raw = {r['file']: (args.papers/r['file']).read_text(encoding='utf-8-sig') for r in S if not r['address'].startswith('tables/')}
        T = {k: flat(v) for k, v in raw.items()}
        for r in Q:
            need(r['exact words'] in T[r['file']] and r['exact words']+'zz' not in T[r['file']], 'quotation: '+r['what'])
        # the sums a second time, by plain text search and not by the way the tables were made
        back = re.findall(r'<PurposeOfGrantTxt>([^<]*DOCUMENTARY[^<]*)</PurposeOfGrantTxt>\s*<CashGrantAmt>(\d+)<', raw['irs_202513209349301211.xml'])
        need(sorted(int(b) for _, b in back) == sorted(sums[:2]) and all('POTENTIAL RISKS' in a for a, _ in back), 'the two payments in the tax return')
        lines = [x for x in raw['tallinn_personal_ledger.csv'].splitlines() if 'Intelligence Rising' in x]
        need(len(lines) == 1 and f'"{sums[2]:,}"' in lines[0] and '2024-11-14' in lines[0] and 'Technology Strategy Roleplay' in lines[0], "the payment on Tallinn's list")
        grants = json.loads(raw['openphil_grants_20260911.json'])
        for r in M[:2]:
            need(sum(g.get('grant_amount') == int(r["dollars on the nonprofit's list"]) and 'AI Documentary' in g['title'] and r['receiver'] in g['organization_name'][0] for g in grants) == 1, "the nonprofit's list: "+r['receiver'])
        site = T['ir_site.html'].lower()
        need('tallinn' not in site and 'moskovitz' not in site and 'produced by' in site and 'score by' in site and 'tallinn' in T['ir_sxsw.html'].lower(), "the film's website")
        n = {(r['set'], r['part'], r['what was counted']): int(r['number']) for r in C}
        for (a, b, c), k in n.items():
            f = {"the film's website": 'ir_site.html', "the makers' donation page": 'ir_fundraiser.html', "the British Council's page": 'ir_bc.html', "SXSW London's page, with the cast": 'ir_sxsw.html'}.get(b)
            if f:
                need(T[f].lower().count(re.search('"(.+)"', c)[1].lower()) == k, 'name counted again: '+b+', '+c)
        need(raw['irs_202513209349301211.xml'].count('<GrantsToOrgOutsideUSGrp>') == n[('tax return for 2024', 'grants outside the US', 'all')], 'grants outside the US')
        need(len(grants) == n[("the nonprofit's list of grants", 'saved Sept. 11, 2026', 'all')], 'the list of grants')
        print(len(Q), 'quotations found, three payments and', len(C), 'counts read again.')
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
