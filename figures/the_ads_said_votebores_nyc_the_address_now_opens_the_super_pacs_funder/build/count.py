"""Check the tables, the page, the card and all pixels. --papers FOLDER counts the ads and gifts again and looks up every quotation."""
import argparse
import csv
import hashlib
import html
import json
import re
import sys
import zipfile
from datetime import date, timedelta
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = "The ads said votebores.nyc. It now opens the super PAC's biggest funder."
PQ = "Anthropic's the biggest of those donors, but there's other multimillion-dollar guys who are anonymous"


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(s):
    s = re.sub(r'<(script|style)\b.*?</\1>', ' ', s, flags=re.S)
    s = html.unescape(re.sub('<[^>]+>', ' ', s))
    return re.sub(r'\s+', ' ', s).replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')


def check(args):
    A, G, H = [draw_card.table(n) for n in ('the_127_ads', 'gifts_of_june_2026', 'what_opens')]
    low = [int(r['times shown, lower end']) for r in A]
    need(len(A) == 127 and len({r['library number'] for r in A}) == 127, '127 ads')
    need(sum(low) == 7190500, 'times shown')
    need(sum(r['times shown, as Meta gives it'].startswith('>') for r in A) == 1, 'one entry without an upper end')
    need([sum(int(r[k]) for r in A) for k in ('cost, lower end', 'cost, upper end')] == [91800, 117700], 'the cost')
    need(min(r['first day'] for r in A) == '2026-06-12' and max(r['last day'] for r in A) == '2026-06-25', 'the days')
    need({r['paid for by'] for r in A} == {'Jobs and Democracy PAC'} and {r['address under the ad'] for r in A} == {'votebores.nyc'}, 'payer or address')
    B = draw_card.table('the_8_earlier_ads')
    need(len(B) == 8 and sum(int(r['times shown, lower end']) for r in B) == 2830000 and min(r['first day'] for r in B) == '2026-02-27' and max(r['last day'] for r in B) == '2026-03-12', 'the 8 earlier ads')
    need({r['paid for by'] for r in B} == {'Jobs and Democracy PAC'} and {r['address under the ad'] for r in B} == {'jobsanddemocracy.us'} and len({r['words of the ad'] for r in B}) == 1, 'payer, address or words of the earlier ads')
    C = draw_card.table('the_13_ads_with_the_other_link')
    need(len(C) == 13 and len({r['library number'] for r in C}) == 13 and sum(int(r['times shown, lower end']) for r in C) == 4867000 and min(r['first day'] for r in C) == '2026-04-15' and max(r['last day'] for r in C) == '2026-06-14' and sum('right-wing billionaires' in r['words of the ad'] for r in C) == 4, 'the 13 ads with the other link')
    need({r['paid for by'] for r in C} == {'Jobs and Democracy PAC'} and {r['address under the ad'] for r in C} == {'jobsanddemocracy.us'} and {r['words of the ad'] for r in C} == {r['words of the ad'] for r in A}, 'payer, address or words of the 13 ads')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    for words in {r['words of the ad'] for r in A}:
        some = [n for n, r in zip(low, A) if r['words of the ad'] == words]
        need(any(words in l and f'| {len(some)} | {sum(some):,} |' in l for l in page.split('\n')), 'the page on: '+words)
    same = sum(r['words of the ad'] == next(x for x in A if x['library number'] == draw_card.AD)['words of the ad'] for r in A)
    need(f'{len(A)} entries with two texts lead to this address' in alt and f'This text is in {same} of them.' in alt, 'the ALT on the two texts')
    need('"'+B[0]['words of the ad']+'"' in page and '8 entries' in page and '2,830,000' in page and B[0]['words of the ad'].split('. ')[0]+'.' in alt, 'the page or ALT on the earlier ads')
    need('From April 15 to June 14, 2026 it had [13 more entries]' in page and 'shown at least 4,867,000 times' in page and 'are in 4 of them.' in page and 'Neither are 13 entries of April 15 to June 14, 2026 with the same two texts' in limits, 'the page or limits on the 13 ads')
    m = [r for r in G if r['kind'] == 'money']
    need(len(m) == 4 and sum(float(r['dollars']) for r in m) == 9700000, 'the gifts')
    need(round(sum(float(r['dollars']) for r in G if r['kind'] != 'money'), 2) == 48985.04 and round(sum(float(r['dollars']) for r in G), 2) == 9748985.04, 'the gifts in kind')
    need(all('2026-06-09' <= r['day'] < '2026-06-23' for r in m) and 'All four gifts came in the 14 days before the primary of June 23.' in page, 'the gifts in the 14 days before the primary')
    for r in m:
        need(f"| June {int(r['day'][8:])} | ${float(r['dollars']):,.0f} |" in page, 'the page on the gift of '+r['day'])
    F, took = draw_card.table('from_public_first_action_2026'), draw_card.table('what_the_super_pac_took_in_2026')
    need(len(F) == 10 and round(sum(float(r['dollars']) for r in F), 2) == 15398985.04 and sum(float(r['dollars']) for r in F if r['kind'] == 'money') == 15350000, 'all gifts of the nonprofit')
    need({(r['line of the report'], r['day'], r['dollars']) for r in F if r['report'] == '2056821'} == {(r['line of the report'], r['day'], r['dollars']) for r in G}, 'the gifts of June in both tables')
    need(sum(float(r['dollars']) for r in F if r['report'] != '2056821') == 5650000 and max(r['day'] for r in F if r['report'] != '2056821') <= '2026-06-03' and 'with $5,650,000.' in page, 'the gifts up to June 3')
    need(len(took) == 1 and took[0]['dollars taken in'] == '21025723.37' and took[0]['to the day'] == '2026-11-23' and int(100*15398985.04/21025723.37) == 73 and '73 of every 100 dollars' in page, 'what the super PAC took in')
    need(round(100*15398985.04/(21025723.37-1037128.33)) == 77 and 'refunds of $1,037,128.33 from its ad firm; without them it is 77.' in page, 'the share without the refunds')
    V = draw_card.table('from_public_first_action_to_the_republican_super_pac')
    need(len(V) == 7 and sum(float(r['dollars']) for r in V if r['kind'] == 'money') == 7900000 and sum(r['kind'] == 'money' for r in V) == 5 and round(sum(float(r['dollars']) for r in V), 2) == 7935067.63 and (V[0]['day'], V[-1]['day']) == ('2025-12-24', '2026-07-16'), 'the gifts to the super PAC for Republicans')
    need('[$7,900,000 in five gifts of money]' in page and 'from December 24, 2025 to July 16, 2026. With staff time it is $7,935,067.63.' in page and '"one Republican and one Democratic"' in page and '"Public First Action is a bipartisan organization"' in page and 'The $7.9 million is the money' in limits, 'the page or limits on the super PAC for Republicans')
    need('New York City and lost.' in page and 'This race was over in June.' in page, 'the page on the result of the primary')
    for s in ('**7,190,500**', '**$9,700,000**', '$91,800 to $117,700', '$48,985.04', 'a PAC called Public First, $2,000,000 on June 12', '$21,025,723.37', '$15,398,985.04'):
        need(s in page, 'a value on the page: '+s)
    need('$9,748,985.04' in limits, 'a value in the limits')
    need(H[0]['address'] == 'https://votebores.nyc/' and H[0]['answer'] == '301' and H[0]['where it sends you, or the title of the page'] == 'https://www.publicfirstaction.us' and H[-1]['address'] == 'https://publicfirstaction.us/', 'what opens')
    need(page.startswith('# '+TITLE+'\n') and TITLE in alt and '127 entries' in alt and '7.1 million' in alt and '$9.7 million' in alt and '$21 million' in alt and 'at least $15.3 million' in alt and len(alt) < 1000, 'headline or ALT')
    need("Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can't be used to influence elections." in page and 'Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.' in alt and "can't be used to influence elections. No filing says whose money paid for the ads." in alt, 'the donor who named itself')
    need('"'+PQ+'".' in page and 'for its story of October 9, 2026' in page, 'the page on the anonymous donors')
    need('The super PAC is led by former congressman Brad Carson, as [its website]' in page and 'calls Anthropic "the biggest of those donors". That sentence gives no name and no sum for the others.' in page, 'the page on who leads the super PAC')
    for bad in ('belongs to Public', 'fake', 'posed', 'hid ', 'illegal', 'coordinated with'):
        need(bad not in page+limits+alt, 'the page says: '+bad)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        S = list(csv.DictReader(f, delimiter='\t'))
    for r in S:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        P = args.papers
        J = json.loads((P/'jobs-indexed.json').read_text(encoding='utf-8'))
        ids = {a['ad_archive_id'] for a in J if 'votebores.nyc' in json.dumps(a)}
        need(len(J) == 156 and ids == {r['library number'] for r in A}, 'the ads, found again by a search of the whole record')
        by = {a['ad_archive_id']: a for a in J}
        need({a['ad_archive_id'] for a in J if 'Right-wing billionaires are trying to buy' in json.dumps(a)} == {r['library number'] for r in B}, 'the earlier ads, found again')
        need({a['ad_archive_id'] for a in J if 'Bores' in json.dumps(a['snapshot']['body'])} == {r['library number'] for r in A+B+C}, 'every ad that names Bores, found again')
        need(all(by[r['library number']]['snapshot']['link_url'] == 'https://www.jobsanddemocracy.us/' for r in B+C), 'where the other ads lead')
        for r in A+B+C:
            a = by[r['library number']]
            need((a['impressions_with_index']['impressions_text'], a['spend'], a['snapshot']['body']['text'], a['snapshot']['title']) == (r['times shown, as Meta gives it'], r['cost, as Meta gives it'], r['words of the ad'], r['headline']), 'entry '+r['library number'])
        raw = (P/'2056821.fec').read_text(encoding='latin-1')
        for r in G:
            l = [x for x in raw.split('\n') if x.startswith('SA17') and r['line of the report'] in x.split('\x1c')]
            need(len(l) == 1 and 'Public First Action Inc' in l[0] and {r['day'].replace('-', ''), r['dollars']} <= set(l[0].split('\x1c')), 'the gift '+r['line of the report'])
        heads = {n: next(x.split('\x1c') for x in (P/(n+'.fec')).read_text(encoding='latin-1').split('\n') if x.startswith('F3X')) for n in ('2056808', '2056821')}
        need(heads['2056808'][9:15] == ['12P', 'P2026', '20260623', 'NY', '20260401', '20260603'] and heads['2056821'][9] == 'Q2' and heads['2056821'][13:15] == ['20260604', '20260630'], 'the days of the two reports')
        need('New York Primary 06/23/2026 06/03/2026 06/08/2026 06/11/2026' in clean((P/'fec_pre_election_dates_2026.html').read_text(encoding='utf-8')), 'the calendar of the FEC')
        need(sum(x.startswith('SA17') and 'Public First Action' in x for x in raw.split('\n')) == 6, 'six lines of Public First Action')
        need(['SA11C.4534', 'PUBLIC FIRST', '20260612', '2000000.00'] == [x.split('\x1c')[i] for x in raw.split('\n') if x.startswith('SA11C') for i in (2, 6, 19, 20)], 'the gift of the PAC Public First')
        gave = [x.split('\x1c') for n in ('2020738', '2056808', '2056821') for x in (P/(n+'.fec')).read_text(encoding='latin-1').split('\n') if x.startswith('SA')]
        need(round(sum(float(x[20]) for x in gave if x[6] in ('Public First Action', 'Public First Action Inc')), 2) == 15398985.04, 'all gifts of Public First Action')
        need(sorted((x[2], x[20]) for x in gave if x[6].startswith('Public First Action')) == sorted((r['line of the report'], r['dollars']) for r in F), 'each gift of the nonprofit, found again')
        need(sum(float(x[20]) for x in gave if x[6] == 'PUBLIC FIRST' and not x[22].startswith('In-kind')) == 4040000 and sum(float(x[20]) for x in gave if x[0] == 'SA11AI') == 236000 and '$4,040,000' in page and '$236,000' in page, 'the other givers')
        need(round(sum(float(x[20]) for x in gave if x[0] == 'SA15'), 2) == 1037128.33, 'the refunds')
        with zipfile.ZipFile(P/'webk26.zip') as z:
            took = [x.split('|') for x in z.read('webk26.txt').decode('latin-1').splitlines() if x.startswith('C00928374|')]
        need(len(took) == 1 and took[0][5] == '21025723.37' and took[0][-1] == '11/23/2026' and 2*15398985.04 > float(took[0][5]), 'what the super PAC took in, more than half of it from one giver')
        opens = clean((P/'votebores_nyc_in_a_browser.html').read_text(encoding='utf-8'))
        T = {'opens': opens, 'abc': clean((P/'abc_0402.html').read_text(encoding='utf-8', errors='replace')), 'bores': clean((P/'www_alexbores_nyc_.html').read_text(encoding='utf-8', errors='replace')), 'pac': clean((P/'www_jobsanddemocracy_us_.html').read_text(encoding='utf-8', errors='replace'))}
        for k, q in (('opens', 'Public First Action is a 501(c)(4) organization dedicated to educating Americans on key AI issues and advancing an AI policy agenda in Washington D.C. and across the country that prioritizes the public interest.'), ('opens', 'Paid for by Public First Action'), ('abc', "Public First Action doesn't disclose its donors"), ('bores', 'Paid for by Alex Bores for NY'), ('pac', "Not authorized by any candidate or candidate's committee.")):
            need(q in T[k] and q+'zz' not in T[k] and q in page, 'quotation: '+q[:50])
        need('announced it would give $20 million to an organization called Public First Action' in T['abc'], 'the donor whom the ABC story names')
        for n, q in (('anthropic_0212', 'Anthropic is contributing $20 million to Public First Action'), ('anthropic_0212', 'Published Feb 12, 2026'), ('anthropic_0721', 'bringing our total support to $40 million'), ('anthropic_0721', 'cannot be used to influence the election of any candidate'), ('anthropic_0721', 'Published Jul 21, 2026')):
            need(q in clean((P/(n+'.html')).read_text(encoding='utf-8', errors='replace')), 'the donor: '+q)
        ipm = clean((P/'insidepm.html').read_text(encoding='utf-8', errors='replace'))
        need(PQ in ipm and PQ+'zz' not in ipm and 'October 9, 2026' in ipm, 'the words on the anonymous donors')
        need('Jobs and Democracy PAC is led by former Congressman Brad Carson' in T['pac'] and 'Carson leads the Democratic arm, Jobs and Democracy PAC' in ipm and 'founded by former U.S. representatives Brad Carson' in ipm, 'who leads the super PAC')
        need(re.search(r'href="https://secure\.actblue\.com/donate/jobsanddemocracy"[^>]*>(?:\s|<[^>]+>)*Jobs and Democracy PAC', (P/'votebores_nyc_in_a_browser.html').read_text(encoding='utf-8')) and 'a link for gifts to Jobs and Democracy PAC, by name.' in page, 'the link for gifts')
        need('Public First Action is a bipartisan organization' in opens and 'two separate independent expenditure-only political action committees (Super PACs), one Republican and one Democratic' in clean((P/'pfa_launch_20251125.html').read_text(encoding='utf-8')) and 'Republican-facing super PACs' in ipm and 'Chris Stewart heads up Defending Our Values PAC' in ipm, 'one super PAC for each party')
        red, days = [], []
        for n in ['1942380', '2007298', '1975047', '1981393', '1982724', '1997889', '2004796', '2004797', '2027592', '2056666']:
            L = [x.rstrip('\r').split('\x1c') for x in (P/(n+'.fec')).read_text(encoding='latin-1').split('\n')]
            h = next(x for x in L if x[0].startswith('F3X'))
            need(h[1] == 'C00928390' and h[2] == 'DEFENDING OUR VALUES PAC' and round(sum(float(x[20]) for x in L if x[0].startswith('SA')), 2) == float(h[23]), 'the report '+n)
            days.append((h[13], h[14]))
            red += [(n, x[2], x[20]) for x in L if x[0].startswith('SA') and x[6].startswith('Public First Action')]
        need(sorted(red) == sorted((r['report'], r['line of the report'], r['dollars']) for r in V), 'each gift to the super PAC for Republicans, found again')
        days.sort()
        need(days[0][1] == '20251231' and days[-1][1] == '20261123' and all(date(int(b[0][:4]), int(b[0][4:6]), int(b[0][6:])) - date(int(a[1][:4]), int(a[1][4:6]), int(a[1][6:])) == timedelta(1) for a, b in zip(days, days[1:])), 'ten reports without a gap')
        need('Bores' not in opens, 'the page that opens names Bores')
        need('Location: https://www.publicfirstaction.us' in (P/'votebores_com_redirect_headers.txt').read_text(), 'votebores.com')
        g = json.loads((P/'rdap_votebores_nyc.json').read_text())
        need(g['events'][0]['eventDate'].startswith('2026-06-11') and next(v for v in g['entities'][0]['vcardArray'][1] if v[0] == 'fn')[3] == '', 'the registry')
        print(len(ids), '+', len(B), '+', len(C), 'ads and', len(G), 'gifts counted again,', len(V), 'to the other super PAC, 8 quotations found.')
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
