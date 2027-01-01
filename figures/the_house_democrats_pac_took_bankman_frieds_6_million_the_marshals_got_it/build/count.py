"""Check the tables, the page, the card and all pixels. --papers FOLDER checks the ten timeline excerpts and selected totals."""
import argparse
import collections
import csv
import hashlib
import re
import sys
import zipfile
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


def flat(t):
    return re.sub(r'[^a-z0-9$]', '', t.lower())


def usd(v):
    v = float(v)
    return f'${v:,.0f}' if v == int(v) else f'${v:,.2f}'


def rows(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def live(R):
    gone = {r['prev_file_num'] for r in R}-{''}
    return [r for r in R if r['file_num'] not in gone]


def cents(R):
    return sum(round(float(r['exp_amo'] or 0)*100) for r in R)


def check(args):
    A, S, V, P, E, G, Q, K, B = [draw_card.table(n) for n in ('spending_for_carrick_flynn_day_by_day', 'the_6_million_in_and_out', 'the_primary_of_may_17_2022', 'who_paid_when', 'what_happened_when', 'house_majority_pac_on_the_races_of_2024', 'house_majority_pac_in_primaries_of_2022_and_in_oregon_6', 'what_three_super_pacs_took_from_ftx', 'pac_money_for_flynn_and_salinas_in_the_primary')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(A), len(S), len(V), len(P), len(E), len(G), len(Q), len(K), len(B)) == (31, 2, 2, 5, 10, 3, 4, 8, 7), 'a row is missing')
    total = {}
    for who in {r['who paid'] for r in A}:
        c = 0
        for r in A:
            if r['who paid'] == who:
                c += round(float(r['dollars of that day'])*100)
                need(c == round(float(r['dollars so far'])*100), 'the running sum, '+r['date of public distribution, as reported'])
        total['hmp' if who == 'House Majority PAC' else 'own'] = c/100
    need(total == {'hmp': 939476.69, 'own': 10452690.28}, 'the spending for Flynn')
    need(all(usd(v) in page and usd(v) in alt for v in total.values()), 'the spending on the page')
    need(S[0]['dollars'] == S[1]['dollars'] == P[0]['dollars'] and all(f"| {r['day']} | {usd(r['dollars'])} | {r['from']} | {r['to']} | {r['FEC report']} | {r['image']} |" in page for r in S), 'the $6 million on the page')
    need(all(f"| {r['day']} | {usd(r['dollars'])} | {r['paid to, as printed']} | {r['purpose, as printed']} | {r['FEC report']} |" in page for r in P), 'a payment on the page')
    need(all(f"| {r['day']} | {usd(r['dollars'])} | {r['giver']}, {r['who that is']} | {r['FEC report']} |" in page for r in K), 'a gift on the page')
    for name, took, paid in (('House Majority PAC', 6, 6), ('Senate Majority PAC', 3, 2), ('Senate Leadership Fund', 3.5, 2.1)):
        need(sum(int(r['dollars']) for r in K if r['super PAC'] == name) == took*10**6 and sum(int(r['dollars']) for r in P if r['super PAC'] == name) == round(paid*10**6), 'taken and paid, '+name)
        need(f'{name} ${took:g} million' in page or f'{name} took ${took:g} million' in page, 'the sum taken on the page, '+name)
        need(took == paid or (f'had taken ${took:g} million' in page and f'had paid ${paid:g} million' in page), 'taken and paid on the page, '+name)
    need(all(f"| {r['way of counting']} | {usd(r['dollars'])} |" in page and float(r['dollars']) > 195e6 for r in G), 'the races of 2024')
    need(all(f"| {r['candidate']} | {r['for or against']} | {r['race']} | {usd(r['dollars'])} |" in page for r in Q), 'another race on the page')
    both = {who: sum(round(float(r['dollars'])*100) for r in B if r['for'] == who) for who in ('Carrick Flynn', 'Andrea Salinas')}
    need(collections.Counter(r['for'] for r in B) == {'Carrick Flynn': 3, 'Andrea Salinas': 4} and 'the primary four PACs reported' in page and 'Three PACs reported' in page, 'three PACs for Flynn and four for Salinas')
    need(both['Carrick Flynn'] > both['Andrea Salinas'] > 0 and f"reported spending {usd(both['Andrea Salinas']/100)} for her, {usd(next(r['dollars'] for r in B if r['PAC'] == 'CHC BOLD PAC'))} of it from CHC BOLD PAC" in page and f"reported {usd(both['Carrick Flynn']/100)} for Flynn" in page, 'the PAC money for both on the page')
    need({r['PAC']: float(r['dollars']) for r in B if r['PAC'] in ('House Majority PAC', 'Protect Our Future PAC')} == {'House Majority PAC': total['hmp'], 'Protect Our Future PAC': total['own']}, 'the PAC money for Flynn in two tables')
    need('means giving up money that came from wrongdoing' in page and 'means giving up money that came from wrongdoing' in alt, 'what the word means')
    need('a jury convicted Bankman-Fried of fraud' in page and 'a jury convicts Bankman-Fried of fraud' in alt, 'the conviction')
    need(all(f"{int(r['votes']):,}" in page and f"{int(r['votes']):,}" in alt for r in V), 'the votes')
    need(all('"'+r['words of the paper'].rstrip(',')+'"' in page for r in E), 'a quotation on the page')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        for r in E:
            need(flat(r['words of the paper']) in flat((args.papers/r['saved file']).read_text(encoding='utf-8', errors='replace')), r['saved file']+': '+r['words of the paper'][:60])
        R = rows(args.papers/'fec_ads_2022_flynn_two_super_pacs.tsv')
        for k, i in (('hmp', 'C00495028'), ('own', 'C00801514')):
            mine = [r for r in R if r['spe_id'] == i]
            need({r['sup_opp'] for r in mine} == {'S'} and cents(live(mine)) == round(total[k]*100), 'the spending in the FEC file, '+k)
        newest = {r['tran_id']: r for r in sorted((r for r in R if r['spe_id'] == 'C00801514'), key=lambda r: int(r['file_num']))}
        need(usd(cents(newest.values())/100) in page, 'the second count')
        ID = {'H2OR06090': 'Carrick Flynn', 'H2OR06066': 'Andrea Salinas'}
        for name in ('fec_reports_2022_oregon_6_primary_flynn_and_salinas.tsv', 'fec_database_2022_schedule_e_flynn_and_salinas.tsv'):
            got = collections.defaultdict(int)
            reports = collections.defaultdict(set)
            for r in rows(args.papers/name):
                if r['election'] == 'P2022' and r['for or against'] == 'S' and r['memo flag'] != 'X':
                    key = (ID[r['candidate id']], r['PAC'].upper())
                    got[key] += round(float(r['dollars'])*100)
                    reports[key].add(r['report'])
            need(got == {(r['for'], r['PAC'].upper()): round(float(r['dollars'])*100) for r in B}, 'each PAC in '+name)
            need(reports == {(r['for'], r['PAC'].upper()): set(r['FEC reports'].split()) for r in B}, 'the reports in '+name)
        early = [r for r in live(rows(args.papers/'fec_ads_2022_oregon_6_primary_for_flynn_and_salinas.tsv')) if r['cand_id'] == 'H2OR06066']
        need(cents(early) > both['Andrea Salinas'] and len({r['file_num'] for r in early if r['spe_id'] == 'C00365536' and float(r['exp_amo']) >= 450000}) == 2, 'the quick notices')
        R = rows(args.papers/'fec_ads_2024_house_majority_pac.tsv')
        need(cents(live(R)) == round(float(G[1]['dollars'])*100), 'the races of 2024 in the FEC file')
        summary = [x.split('\t') for x in (args.papers/'fec_pac_summaries.tsv').read_text().splitlines()]
        need([x[8] for x in summary if x[0].endswith('2024') and x[1] == 'C00495028'] == [G[0]['dollars']], 'the summary')
        R = live(rows(args.papers/'fec_ads_2022_house_majority_pac_primaries_and_oregon_6.tsv'))
        need(cents(R) == sum(round(float(r['dollars'])*100) for r in Q), 'the other races')
        gift = rows(args.papers/'fec_gift_of_april_4_2022.tsv')
        need([(g['day'], g['amount'], g['report']) for g in gift] == [('04042022', S[0]['dollars'], S[0]['FEC report'])], 'the gift in the FEC file')
        IDS = {'House Majority PAC': 'C00495028', 'Senate Majority PAC': 'C00484642', 'Senate Leadership Fund': 'C00571703'}
        ftx = rows(args.papers/'fec_ftx_gifts_to_three_super_pacs_2021_2022.tsv')
        need(sorted((r['cmte_id'], r['name'], r['day'][4:]+'-'+r['day'][:2]+'-'+r['day'][2:4], r['amount'], r['report']) for r in ftx) == sorted((IDS[r['super PAC']], r['name as printed'], r['day'], r['dollars'], r['FEC report']) for r in K), 'the gifts of FTX in the FEC file')
        pay = [x.split(': ', 1)[1].split('|') for x in (args.papers/'fec_payments_marshals_ftx_20261231.txt').read_text().splitlines()]
        got = sorted((c[12][6:]+'-'+c[12][:2]+'-'+c[12][3:5], c[13], c[8], c[15], c[22]) for c in pay if c[0] != 'C00788679')
        need(got == sorted((r['day'], r['dollars'], r['paid to, as printed'], r['purpose, as printed'], r['FEC report']) for r in P), 'the payments in the FEC file')
        book = zipfile.ZipFile(args.papers/'fec_federalelections2022.xlsx')
        words = [''.join(re.findall(r'<t[^>]*>([^<]*)</t>', s)) for s in re.findall(r'<si>(.*?)</si>', book.read('xl/sharedStrings.xml').decode(), re.S)]
        sheet = book.read('xl/worksheets/sheet8.xml').decode()
        for r in V:
            line = [x for x in re.findall(r'<row [^>]*>.*?</row>', sheet, re.S) if f">{words.index({'Andrea Salinas': 'H2OR06066', 'Carrick Flynn': 'H2OR06090'}[r['candidate']])}</v>" in x]
            need(len(line) == 1 and f"<v>{r['votes']}</v>" in line[0], 'the votes of '+r['candidate'])
        bulk = [x.split('|') for x in (args.papers/'fec_bulk_oppexp_marshals_ftx_rows.txt').read_text().splitlines() if x.count('|') > 6]
        same = {x[1] for x in bulk if 'MARSHAL' in x[3] and 'DISGORG' in x[6] and x[4].endswith('2023')}
        need(f'at least {len(same)} other committees' in page, 'the committees that used the word')
        for f, s in (('cornell_wex_disgorgement.txt', 'Disgorgement is a remedy requiring a party who profits from illegal or wrongful acts to give up any profits'), ('rawstory_2023-04-28.txt', 'seizing assets gained by illegal means'), ('cointelegraph_2024-07-26.txt', 'During his 2023 criminal trial'), ('usc_21_853.txt', 'petition the court for a hearing to adjudicate the validity of his alleged interest in the property')):
            need(flat(s) in flat((args.papers/f).read_text(encoding='utf-8')), f)
        print(len(E), 'timeline excerpts found in their papers, selected totals counted again.')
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
        sys.exit('count: FAIL: '+str(exc))
