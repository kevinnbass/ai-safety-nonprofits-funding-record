"""python3 -IB build/count.py --check   adds up every gift again and holds README.md, LIMITS.md and the tables against the count."""
import csv, hashlib, html, re
from collections import Counter, defaultdict
from pathlib import Path
P = Path(__file__).resolve().parents[1]
def rd(n):
    with open(P / n, encoding='utf-8', newline='') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def ok(x, w):
    if not x: raise SystemExit('count: FAIL ' + w)
def need(w, t, n=1): ok(t.count(w) == n, '{} times and not {}: {}'.format(t.count(w), n, w[:110].replace('\n', ' ')))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
A, O, W, BE, BR, Q, S = (rd('tables/' + n) for n in ('every_gift.tsv', 'the_older_pac.tsv', 'where_it_went.tsv', 'by_employer.tsv', 'by_report.tsv', 'quotations.tsv', '../sources.tsv'))
R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')); R = R.split('\n## Draw the card again\n')[0]
# the three tables copied out of the raw reports, as they were on the day they were read: a changed name, city or day shows here
PINS = {'every_gift.tsv': '390bc43dbd4cd5a6ae9cf6df0cb72a8805716d9d53a3cedaea3a110e15f04c7c', 'the_older_pac.tsv': '62b3dae3e4153a0b5a18e57fb453e2501a75cc64fd3c1923b52e325baa60850d', 'where_it_went.tsv': 'b25b088d83563ac342a0d495e8703292c90b3ee8d0b2dae76aff9019596e3750'}
# the files and the paths
if (P / 'SHA256SUMS').exists():
    sums = dict(reversed(l.split('  ', 1)) for l in (P / 'SHA256SUMS').read_text().splitlines()); have = {p.relative_to(P).as_posix() for p in P.rglob('*') if p.is_file()} - {'SHA256SUMS'}
    ok(set(sums) == have, 'SHA256SUMS and the files: ' + ', '.join(sorted(set(sums) ^ have)))
    for n, h in sums.items(): ok(sha(P / n) == h, 'sha256 of ' + n)
bad = ['/' + x + '/' for x in ('home', 'mnt', 'tmp')]
for p in list(P.glob('*.md')) + list(P.glob('*.tsv')) + list(P.glob('tables/*')) + list(P.glob('data/*')):
    t = p.read_text(encoding='utf-8'); ok(not any(b in t for b in bad), 'a path of a computer in ' + p.name)
# the gifts
D = lambda x: '${:,.0f}'.format(x); N = lambda g: float(g['dollars']); who = lambda g: (g['last_name'].upper(), g['first_name'].upper()); URL = 'https://docquery.fec.gov/dcdev/posted/{}.fec'
for g in A + O + W: ok(g['address_of_the_raw_report'] == URL.format(g['report']), 'the address of report ' + g['report'])
def group(e):
    if e in ('Anthropic', 'Anthropic PBC', 'Antrhopic'): return 'Anthropic'
    if e.lower().replace('-', ' ') in ('self', 'self employed'): return 'self-employed'
    if e in ('N/A', 'Student', 'Spouse', 'None', ''): return 'no employer named'
    return {'ARI': 'Americans for Responsible Innovation', 'Americans for Responsible Inno': 'Americans for Responsible Innovation', 'Google Deepmind': 'Google DeepMind'}.get(e, e)
for T in (A, O):
    mine = {who(g): g['counted_as'] for g in T if g['kind'] == 'gift'}
    for g in T: ok((g['kind'] == 'gift' and N(g) > 0 and g['counted_as'] == group(g['employer_as_printed'])) or (g['kind'] == 'refund' and N(g) < 0 and g['counted_as'] == mine.get(who(g))), 'the row of {} {}'.format(g['last_name'], g['day']))
gross = sum(N(g) for g in A if g['kind'] == 'gift'); net = sum(map(N, A)); people = len(set(map(who, A))); back = [g for g in A if g['kind'] == 'refund']; m = '{:.2f}'.format
rows = []
for e in {g['counted_as'] for g in A}:
    x = [g for g in A if g['counted_as'] == e]; i = [g for g in x if g['kind'] == 'gift']; a, n = sum(map(N, i)), sum(map(N, x))
    rows.append([e, '; '.join(sorted({g['employer_as_printed'] for g in i})), str(len(set(map(who, x)))), str(len(i)), m(a), m(a - n), m(n), '{:.1f}'.format(100 * n / net)])
rows.sort(key=lambda r: (-float(r[6]), -int(r[2]), r[0].lower())); ok([list(b.values()) for b in BE] == rows and sum(int(r[2]) for r in rows) == people, 'the table of the employers against the gifts')
# each report against its own summary page
ok(Counter(b['pac'] for b in BR) == {'ARI PAC': 10, 'Responsible Innovation PAC': 6}, 'the number of reports'); last = None; extra = 0
for b in BR:
    T = A if b['pac'] == 'ARI PAC' else O; F = lambda k: float(b[k]); r = b['report']; g = [x for x in T if x['report'] == r and x['kind'] == 'gift']; f = -sum(N(x) for x in T if x['report'] == r and x['kind'] == 'refund'); old = r == '1796798'
    ok(b['address_of_the_raw_report'] == URL.format(r), 'the address of report ' + r); ok(int(b['rows_of_gifts']) == len(g) and m(sum(map(N, g))) == b['sum_of_the_gifts'], 'the gifts of report ' + r)
    ok(m(F('gifts_on_the_summary_page_line_11d') - F('sum_of_the_gifts')) == ('10.00' if old else '0.00'), 'gifts and summary page of report ' + r); ok(m(f) == b['sum_of_the_refunds'] and m(F('refunds_on_the_summary_page_line_28d') - f) == ('50.51' if old else '0.00'), 'refunds of report ' + r)
    if T is A: w = [x for x in W if x['report'] == r]; ok(str(len(w)) == b['rows_of_payments_to_campaigns'] and m(sum(map(N, w))) == b['sum_of_the_payments'], 'payments of report ' + r); extra += F('all_receipts_on_the_summary_page_line_19') - F('gifts_on_the_summary_page_line_11d')
    ok(b['sum_of_the_payments'] == b['payments_on_the_summary_page_line_23'], 'payments and summary page of report ' + r)
    ok(F('all_payments_on_the_summary_page_line_31') >= F('sum_of_the_payments') + F('refunds_on_the_summary_page_line_28d') and F('all_receipts_on_the_summary_page_line_19') >= F('gifts_on_the_summary_page_line_11d'), 'the totals of report ' + r)
    ok(all(b['first_day'] <= x['day'] <= b['last_day'] for x in g), 'the days of report ' + r)
    if last and last[0] == b['pac']: import datetime as dt; ok(dt.date.fromisoformat(b['first_day']) - dt.date.fromisoformat(last[1]) == dt.timedelta(1), 'a gap before report ' + r)
    last = (b['pac'], b['last_day'])
ok((BR[0]['first_day'], BR[9]['last_day'], BR[10]['first_day'], BR[15]['last_day']) == ('2024-12-11', '2026-11-23', '2024-01-01', '2025-06-20'), 'the first and the last day'); ok({g['report'] for g in A + O + W} <= {b['report'] for b in BR}, 'a row of an unknown report')
CASH = {('ARI PAC', '1994590'): ('49150.51', '73596.41')}   # cash at the end and at the start, by the summary page
for b in BR:
    if (b['pac'], b['report']) in CASH: e, s = CASH[b['pac'], b['report']]; ok(m(float(s) + float(b['all_receipts_on_the_summary_page_line_19']) - float(b['all_payments_on_the_summary_page_line_31'])) == e, 'the cash of report ' + b['report'])
ok(m(sum(float(b['all_receipts_on_the_summary_page_line_19']) - float(b['all_payments_on_the_summary_page_line_31']) for b in BR[:10])) == '13901.51', 'the cash left on November 23, 2026'); ok(m(sum(float(b['all_receipts_on_the_summary_page_line_19']) - float(b['all_payments_on_the_summary_page_line_31']) for b in BR[10:])) == '4.84', 'the cash left in the older PAC')
for n, h in PINS.items(): ok(sha(P / 'tables' / n) == h, 'the fingerprint of ' + n)
# the finding
E = {r[0]: r for r in rows}; an, lab = E['Anthropic'], sum(int(E[k][2]) for k in ('Anthropic', 'OpenAI', 'Google DeepMind')); ok(E['OpenAI'][2] == '2' and len(back) == 2 and all(N(g) == -5000 for g in back) and sum(g['counted_as'] == 'Anthropic' for g in back) == 1, 'OpenAI and the two refunds')
H = R.split('\n'); ok(H[0] == '# Of the {} people who have given to the PAC of Americans for Responsible Innovation, the group for AI rules that Brad Carson leads, {} wrote Anthropic as their employer and two wrote OpenAI, and the {} gave {:.0f} cents of every dollar'.format(people, an[2], an[2], 100 * float(an[6]) / net), 'the title')
ok(H[1] == H[3] == '' and (H[2] == 'PICTURE_LINE_HERE' or re.fullmatch(r'!\[[^\]]+\]\(CARD\.png\)', H[2])), 'the picture line')
one = [r for r in rows if r[0] not in ('self-employed', 'no employer named')]; five = one[:5]; ten = [r for r in one if float(r[6]) == 10000]; ok([r[0] for r in five] == ['Anthropic', 'METR', 'Redwood Research', 'Open Philanthropy', 'OpenAI'] and len(ten) == 6 and all(r[2] == '1' for r in ten), 'the first employers')
se = E['self-employed']; rest = [r for r in rows if r not in five + ten + [se]]; line = lambda n, p, d, b='': '| {0}{1}{0} | {0}{2}{0} | {0}{3}{0} | {0}{4:.1f} percent{0} |\n'.format(b, n, p, D(d), 100 * d / net)
need('| Employer, as the giver wrote it | People | Dollars after refunds | Share |\n| --- | ---: | ---: | ---: |\n' + ''.join(line(r[0] + (', by the name it had until November 2025' if r[0] == 'Open Philanthropy' else ''), r[2], float(r[6]), '**' if r[0] == 'Anthropic' else '') for r in five) + line('Six employers with $10,000 each, one person each', 6, 60000) + line('Self-employed', se[2], float(se[6])) + line('All others', sum(int(r[2]) for r in rest), sum(float(r[6]) for r in rest)) + line('Together', people, net, '**') + '\n', R)
need('There were {} gifts, {} together. Two gifts of $5,000 went back, one of them to a giver who wrote Anthropic, and {} was left. The {} gave {}, or {} after that refund. Of the {} people, {} wrote Anthropic, OpenAI or Google DeepMind. The other {} did not.'.format(sum(g['kind'] == 'gift' for g in A), D(gross), D(net), an[2], D(float(an[4])), D(float(an[6])), people, lab, people - lab), R)
for w in ('in all ten reports that the PAC has filed, from December 11, 2024 to November 23, 2026.', '**It is their own money and it is legal. Anthropic itself gave nothing to this PAC.**', "In March 2026 Brad Carson, the group's president, said", 'It is a nonprofit and does not have to name its givers.', 'must name its own givers', 'said on a podcast that some people who give "might work for OpenAI or Anthropic". This page', 'Carson spoke of people who give "to us". Who gives to the group itself is not public, so this count is of the PAC alone.', '[LIMITS.md](LIMITS.md)', '(../brad_carson_no_money_from_the_tech_sector/)', "because they print the givers' streets"): need(w, R)
# where it went
c, k = defaultdict(float), {}
for w in W: c[w['committee_id']] += N(w); ok(k.setdefault(w['committee_id'], (w['kind_of_committee'], w['party_in_the_commissions_committee_file'], w['name_as_printed'])) == (w['kind_of_committee'], w['party_in_the_commissions_committee_file'], w['name_as_printed']), 'two names for ' + w['committee_id'])
tot = sum(c.values()); par = defaultdict(float)
for i, x in c.items(): par[k[i][1]] += x
camp = lambda p: sum(v[1] == p and 'campaign' in v[0] for v in k.values()); two = [v for v in k.values() if v[0] == 'party committee']; oth = [v for v in k.values() if not v[1]]; ok(len(two) == 2 and {v[1] for v in two} == {'Democrat'} and camp('Democrat') + camp('Republican') + 2 + len(oth) == len(c), 'the kinds of receivers')
need('The PAC has given {} to {} campaigns, party committees and other political funds, by line 23 of its reports. Of these, {} are campaigns of Democrats and {} are campaigns of Republicans. Two are party committees, both Democratic. The other {} are leadership PACs'.format(D(tot), len(c), camp('Democrat'), camp('Republican'), len(oth)), R)
need('Campaigns of Democrats and the two party committees got {}, campaigns of Republicans {}, the other funds {}.'.format(D(par['Democrat']), D(par['Republican']), D(par[''])), R)
big = sorted(((x, i) for i, x in c.items() if x > 5000), key=lambda z: (-z[0], k[z[1]][2])); mid = sum(x == 5000 for x in c.values()); ok(mid == 15, 'fifteen with $5,000'); T = R[R.index('| Receiver | Party'):]; got = re.findall(r'(?m)^\| ([^|*]+) \| (Democrat|Republican|none in the file) \| (\$[\d,]+) \|$', T)
low = lambda s: re.sub(r'[^A-Z]', '', s.upper()); ok([(p, d) for _, p, d in got] == [(k[i][1] or 'none in the file', D(x)) for x, i in big] and all(low(k[i][2]) in low(n) for (n, _, _), (_, i) in zip(got, big)), 'the largest receivers')
need('| Fifteen more with $5,000 each | see [the table](tables/where_it_went.tsv) | {} |\n| {} with less than $5,000 each | see [the table](tables/where_it_went.tsv) | {} |\n| **Together** | | **{}** |\n'.format(D(5000 * mid), len(c) - len(big) - mid, D(tot - sum(x for x, _ in big) - 5000 * mid), D(tot)), R)
# the older PAC
og = sum(N(g) for g in O if g['kind'] == 'gift'); oa = [g for g in O if g['counted_as'] == 'Anthropic']; ok(len(set(map(who, oa))) == 2 and {g['day'] for g in oa} == {'2024-12-14'}, 'who wrote Anthropic in the older PAC')
need('Responsible Innovation PAC took gifts from March 2024 to January 2025 and closed in June 2025, with the same treasurer. In all, {} people gave it {}, and two of them wrote Anthropic, {} together, both on December 14, 2024'.format(len(set(map(who, O))), D(og), D(sum(map(N, oa)))), R); ok(min(g['day'] for g in O)[:7] == '2024-03' and max(g['day'] for g in O)[:7] == '2025-01', 'the months of the older PAC')
# the tax returns
X = {y: (P / 'data' / 'americans_for_responsible_innovation_990_{}.xml'.format(y)).read_text(encoding='utf-8-sig') for y in ('2024', '2025')}; tag = lambda y, t: html.unescape(re.search('<' + t + '[^>]*>([^<]*)<', X[y])[1])
for y in X: ok(tag(y, 'EIN') and '<EIN>933248564<' in X[y][X[y].index('<Filer>'):][:200] and tag(y, 'TaxPeriodEndDt') == y + '-12-31', 'whose return, which year')
ok(tag('2025', 'SignatureDt') == '2026-11-13' and tag('2024', 'MembersOrStockholdersInd') == '0' and tag('2025', 'MembersOrStockholdersInd') == '1' and re.search('<PersonNm>BRAD CARSON</PersonNm>\\s*<PersonTitleTxt>PRESIDENT<', X['2025']), 'the day, the answers on members and the president')
need('signed on November 13, 2026', R); need('The same return has ${:,} in membership dues for 2025. The return for 2024 answered No to the question whether the group had members or stockholders'.format(int(tag('2025', 'MembershipDuesAmt'))), R)
# limits
op = len({who(g) for g in A if g['counted_as'] == 'Open Philanthropy' and g['day'] >= '2026'}); ok(op == 2, 'Open Philanthropy in 2026'); mis = {who(g) for g in A if g['employer_as_printed'] == 'Antrhopic'}; ok(len(mis) == 2, 'the misprint')
for w in ('does not show', "**It is not Anthropic's money.** The {} people gave their own money, and that is legal.".format(an[2]), 'Every gift in the ten reports came from a person, none from a company.', '**A gift to the PAC is not a gift to the group.**', 'Two people wrote Open Philanthropy in 2026, though', 'this page does not say where anybody works today', '**A gift does not make the giver a member.**', 'But it may take a gift from others:', '**Most of the {} wrote none of these three companies.** By their own words, {} of them have'.format(people, people - lab), '**Carson said it openly.**', 'comes mostly from one fund,**', 'The PAC is small beside it: {} in two years.'.format(D(net)), '**Why anybody gave is not known.**', 'Nothing here says that Anthropic asked anybody to give.', '**What the money did is not known.**', 'which two people have. Without the misprint it would be {} people.'.format(len({who(g) for g in A if g['employer_as_printed'] in ('Anthropic', 'Anthropic PBC')})), '**People are counted by name.**',
    'In one form or another, {} people wrote it. All of them together gave {}, less than the {}.'.format(se[2], D(float(se[6])), an[2]), 'The sums here are after those lines.', 'returned $50.51, by its summary page', 'one gift or more of $10 without a name', 'The {} is before that'.format(D(og)), 'The newest report ends on November 23, 2026.', 'The reports have {} more in receipts that are not gifts'.format('${:,.2f}'.format(extra))): need(w, L)
for w in ('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. That is another group that Carson runs, and none of that money is in this count.', 'were read and counted by Claude, an AI model made by Anthropic, the company that this page is about', 'This page puts the two together, adds the newest report and takes off the refund.', 'and names the group, but not this count.', 'Others may have made such a count, too.', "By a search engine's summary, a post on Substack, on Representative Grace Meng, has about $85,000 from Anthropic employees.", 'Carson said on the air that people from the companies give.', 'wrote in September 2026 about'): need(w, R)
new = sum(N(g) for g in A if g['report'] == '2055542' and g['counted_as'] == 'Anthropic'); wr = [int(re.search(r'\$([\d,]+)', q['exact_words'])[1].replace(',', '')) for q in Q if q['id'] in ('Q8', 'Q9')]; ok(sum(wr) + new == float(an[4]), 'the count of Citation Needed plus the newest report')
# the quotations, the addresses, the links
U = {s['source_id']: s for s in S}; ok(list(U) == ['S%d' % i for i in range(1, len(S) + 1)] and len(S) == 28, 'the ids of the sources'); ok([q['id'] for q in Q] == ['Q%d' % i for i in range(1, 12)], 'the ids of the quotations')
for s in S: ok(re.fullmatch('[0-9a-f]{64}', s['sha256_of_the_saved_file']) and s['day_read'] in ('2026-12-23', '2026-12-24') and s['address'].startswith('https://'), 'the source ' + s['source_id'])
for b, s in zip(BR, S): ok(s['address'] == b['address_of_the_raw_report'] and s['what'] == '{}, committee {}, report {} to the Federal Election Commission, {} to {}, raw file'.format(b['pac'], 'C00893883' if b['pac'] == 'ARI PAC' else 'C00873356', b['report'], b['first_day'], b['last_day']), 'the source of report ' + b['report'])
ok(hashlib.sha256('\n'.join(s['sha256_of_the_saved_file'] + s['address'] for s in S).encode()).hexdigest() == 'cd6846707cd56399588f38410430921e6bab4709ce4e9d96e9b77a5a760973d9', 'the fingerprint of the addresses and sums of sources.tsv')
for y, i in (('2024', 'S19'), ('2025', 'S20')): ok(sha(P / 'data' / 'americans_for_responsible_innovation_990_{}.xml'.format(y)) == U[i]['sha256_of_the_saved_file'], 'the return for ' + y)
both = R.replace(H[2], '', 1) + L; words = [q['exact_words'] for q in Q]; spell = {g['employer_as_printed'] for g in A}
for q in Q: ok('"' + q['exact_words'] + '"' in both or q['id'] == 'Q10', 'a quotation that is not used: ' + q['id']); ok(q['address'] == U[q['source_id']]['address'] and q['sha256_of_the_saved_original'] == U[q['source_id']]['sha256_of_the_saved_file'], 'the source of ' + q['id'])
ok(hashlib.sha256('\n'.join('\t'.join(q.values()) for q in Q).encode()).hexdigest() == '02e7898591fc2052b372780288ce417ee79ca3435f45cfb39347952a96970573', 'the fingerprint of the quotations')
ok(words[3] in re.sub(r'\s+', ' ', html.unescape(X['2025'])), 'the passage on membership in the return'); need('> "' + words[3] + '"', R)
for i, t in ((2, '5:39, Brad Carson'), (0, '6:05, Chuck Todd'), (1, '6:16, Brad Carson')): need('- **{}:** "{}"\n'.format(t, words[i]), R); ok(Q[i]['who'] == t[6:] and Q[i]['where'].endswith(t[:4]) and Q[i]['day'] == '2026-03-19', 'who says ' + Q[i]['id'])
for t in re.findall(r'"([^"]+)"', both): ok(any(t in w for w in words) or t in spell, 'a quotation that the table has not: ' + t[:70])
for a in re.findall(r'\]\((http[^)]+(?:\([^)]*\))?)\)', both): ok(a in {s['address'] for s in S}, 'an address that sources.tsv has not: ' + a)
for x in re.findall(r'\]\((?!http)([^)#]+)\)', both): ok(x in ('CARD.png', '../brad_carson_no_money_from_the_tech_sector/') or (P / x).exists(), 'link ' + x)
print('{} gifts, {} people, {} given, {} after refunds. Anthropic {} people, {}, {} percent. {} to {} receivers. Older PAC: {} people, {}. {} reports, {} quotations, {} sources'.format(sum(g['kind'] == 'gift' for g in A), people, D(gross), D(net), an[2], D(float(an[6])), an[7], D(tot), len(c), len(set(map(who, O))), D(og), len(BR), len(Q), len(S)))
print('PASS')
