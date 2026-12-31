"""Adds up every number of the page from its tables, looks up the quotations in the documents and draws the card again."""
import argparse
import csv
import hashlib
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bigcard
import make_tables
ROOT = Path(__file__).resolve().parent.parent
T = ROOT/'tables'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def rows(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def plain(s):
    s = html.unescape(re.sub('<[^>]*>', ' ', s))
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"')):
        s = s.replace(a, b)
    return ' '.join(s.split())


def total(rs, key='dollars'):
    return sum(int(r[key]) for r in rs)


def check(args):
    two, every, ai = rows(T/'grants_to_the_two_groups.tsv'), rows(T/'every_grant_2020_to_2025.tsv'), rows(T/'gifts_to_the_ai_group.tsv')
    da, party, own = rows(T/'gifts_for_prosecutor_elections.tsv'), rows(T/'gifts_to_the_party_pac.tsv'), rows(T/'the_ai_groups_pac_by_party.tsv')
    said, seats, quotes = rows(T/'the_fund_on_elections.tsv'), rows(T/'moskovitz_on_the_board.tsv'), rows(T/'quotations.tsv')
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    m = lambda n: f'${n:,}'
    use = []                                                    # every sum counted here has to stand on the page
    A, B = [[r for r in two if r['what_it_is_here'] == k] for k in ('criminal justice group', 'AI group')]
    for y in range(2020, 2026):
        a, b = [total(r for r in g if r['year'] == str(y)) for g in (A, B)]
        need(f'| {y} | {m(a)} | {m(b)+" " if b else ""}|' in page, f'the row of {y}')
    need((total(A), total(B)) == (46150000, 12729600), 'the two groups')
    gifts, fund = total(ai, 'gifts_on_the_groups_return'), total(ai, 'from_the_fund')
    need(gifts == 15347083 and fund == total(B) and round(100*fund/gifts, 1) == 82.9, 'the share')
    late = total(r for r in A if r['year'] in ('2024', '2025'))
    need(late == 8400000 and total(ai, 'from_all_others') == 2617483, 'two years')
    by, name = Counter(), {}
    for r in every:
        by[r['ein']] += int(r['dollars'])
        name[r['ein']] = r['to']
    need(len(every) == 198, 'lines')
    six = by.most_common(6)
    need([v for _, v in six] == [49983346, 46150000, 12729600, 11100000, 9264043, 9219644], f'the six largest {six}')
    three = [total(r for r in every if r['ein'] == e) for e in ('943153687', '204496889', '461465650')]
    use += [m(x) for x in (total(A), total(B), gifts, late, total(every), sum(three)+total(A), *three, *(v for _, v in six))]
    need(sum(three)+total(A) == 48731143, 'the four bodies')
    mixed = [r for r in da if r['purpose_as_printed'] == 'Prosecutor elections & crim justice ref']
    states = {r['state_named'] for r in da if r['state_named']}
    need((len(da), len(states), sum(bool(r['state_named']) for r in da), len(mixed)) == (33, 13, 22, 6), 'prosecutor elections')
    need(sum(r['purpose_as_printed'] == 'SUPPORT WORK TO ELECT REFORM-ORIENTED PROSECUTORS' for r in da) == 2 and round(100*total(da)/34927552) == 26, 'their words')
    need({r['year_to_august'] for r in da} == {'2019', '2020', '2021', '2022'}, 'years of the prosecutor elections')
    after = total(r for r in A if r['year'] in ('2022', '2023', '2024', '2025'))
    need(after == 26150000 and [r['president_on_the_return'] for r in ai] == ['BRAD CARSON']*2, 'after the spin-off, the president')
    need(len(party) == 10 and (party[0]['day'], party[-1]['day']) == ('2022-06-29', '2026-07-02'), 'the PAC')
    ads, two_sides = rows(T/'the_party_pacs_ads.tsv'), Counter()
    for r in ads:
        two_sides[r['for_or_against'], 'R' if r['party_as_printed'].startswith('REP') else 'D', r['same_line_again']] += float(r['usd'])
    need({r['party_as_printed'] for r in ads} == {'', 'DEMOCRATIC PARTY', 'DEMOCRATIC-FARMER-LABOR', 'REPUBLICAN PARTY'} and {r['candidate'] for r in ads if not r['party_as_printed']} == {'Harris, Kamala'}, 'parties of the ads')
    what = Counter()
    for r in ads:
        if r['for_or_against'] == 'for' and not r['same_line_again']:
            p = r['purpose_as_printed'].upper()
            what['canvassing' if re.search('CANVAS|DOOR|FIELD', p) else 'other' if re.search('TEXT|PHONE|SMS|CALL|MAIL|PRINT|LITERAT|POST', p) else 'ads' if re.search(r'AD\b|ADS|ADVERT|MEDIA|TV|DIGITAL|RADIO|TELEV', p) else 'other'] += float(r['usd'])
    use += [m(round(what[k])) for k in ('ads', 'canvassing')]
    need(not two_sides['for', 'R', ''] and not two_sides['for', 'R', 'yes'], 'no ad for a Republican')
    use += [m(round(x)) for x in (two_sides['for', 'D', ''], two_sides['for', 'D', '']+two_sides['for', 'D', 'yes'], two_sides['against', 'D', ''], two_sides['against', 'R', ''])]
    side = Counter()
    for r in own:
        side[r['side']] += int(float(r['dollars']))
    need(dict(side) == {'Republican': 204500, 'Democratic': 199000}, 'both parties')
    need([int(r['dollars_for_political_activity']) for r in said] == [0, 1000000, 1000000, 1500000, 1200000, 4043279] and [bool(r['words']) for r in said] == [False]+[True]*5, 'the fund on elections')
    need([r['title'] for r in seats] == ['DIRECTOR']*6, 'the board')
    use += [m(x) for x in (total(da), total(mixed), total(party), 34927552, 204500, 199000, 4043279, after)]
    for s in use:
        need(s in page, 'not on the page: '+s)
    for r in quotes:
        need(plain(r['words']).rstrip('.') in plain(page) or r['id'] in ('Q3', 'Q4', 'Q5', 'Q7'), 'quotation not on the page: '+r['id'])
    if args.papers:
        P = args.papers
        for n, rs in make_tables.tables(P).items():
            need(make_tables.as_tsv(rs) == (T/f'{n}.tsv').read_text(encoding='utf-8'), 'the table differs from the documents: '+n)
        with (P/'cg_grants_archive.csv').open(encoding='utf-8-sig', newline='') as f:
            acu = [int(float(r['Amount'].strip('$').replace(',', ''))) for r in csv.DictReader(f) if r['Organization Name'] == 'American Conservative Union Foundation']
        need((len(acu), sum(acu)) == (5, 993000) and '$993,000' in page, 'the conservative foundation')
        need(sum(r['dollars'] for y in range(2019, 2026) for r in make_tables.grants(P/f'ajaf_990_to_aug_{y}.xml')[1]) == 34927552, 'all gifts of the criminal justice group')
        early = {y: sum(r['dollars'] for r in make_tables.grants(P/f'fund_990_{y}.xml')[1] if r['ein'] == make_tables.AJAF) for y in (2017, 2018, 2019)}
        need(early == {2017: 6300000, 2018: 0, 2019: 7000000} and m(sum(early.values())+total(A)) in limits, 'the years before')
        lines = sum(float(r[20]) for _, r in make_tables.reports(P, 'C00893883') if r[0] == 'SB23')
        need(lines == 403500, f'the reports of the PAC {lines}')
        slip = rows(P/'wfp_pac_four_lines_with_the_wrong_number.tsv')
        need((len(slip), round(sum(float(r['expenditure_amount']) for r in slip)), {r['candidate_name'] for r in slip}, {r['file_number'] for r in slip}) == (4, 63807, {'HARRIS, KAMALA', 'GRAY, ADAM C.'}, {'1883651'}), 'the four lines')
        for r in quotes:
            need(plain(r['words']) in plain((P/r['file']).read_text(encoding='utf-8', errors='replace')), 'not in its document: '+r['id'])
        for r in rows(ROOT/'sources.tsv'):
            need(digest(P/r['file']) == r['sha256'], r['file'])
        print('Every row, quotation and fingerprint stands in the documents.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    d = json.loads((ROOT/'card.json').read_text(encoding='utf-8'))
    need(not bigcard.rules(d) and bigcard.alt(d) == alt and page.startswith('# '+d['title'].replace('*', '')+'\n'), 'card.json, ALT.txt and title')
    need([r['value'] for r in d['bars']['rows']] == [total(A), total(B)], 'the bars')
    im, _ = bigcard.Card(bigcard.curl(d)).draw(ROOT)
    small = {w: im.resize((w, round(im.height*w/bigcard.W)), Image.Resampling.LANCZOS) for w in (390, 1000)}
    for f, x in (('CARD.png', im), ('preview390.png', small[390]), ('preview1000.png', small[1000])):
        with Image.open(ROOT/f) as saved:
            need(saved.size == x.size and ImageChops.difference(saved.convert('RGB'), x).getbbox() is None, 'Image differs: '+f)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = line.split('  ', 1)
        need(digest(ROOT/n) == h, n)
    print('$46,150,000 to the criminal justice group, $12,729,600 to the AI group, 82.9 percent of its gifts.')
    print('Tables, page, card and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, OSError) as exc:
        sys.exit('count: FAIL: '+str(exc))
