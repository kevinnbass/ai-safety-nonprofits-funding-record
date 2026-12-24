"""python3 -IB build/count.py --check   reads the four tax returns again and holds README.md, LIMITS.md and the tables against them."""
import csv, hashlib, html, re
from pathlib import Path
P = Path(__file__).resolve().parents[1]
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def ok(x, w):
    if not x: raise SystemExit('count: FAIL ' + w)
def need(w, t, n=1): ok(t.count(w) == n, '{} times and not {}: {}'.format(t.count(w), n, w[:110]))
FT, EX, RT, Q, S, TN, DR = (rd(n) for n in ('tables/three_fortunes.tsv', 'tables/the_exchange.tsv', 'tables/the_returns.tsv', 'tables/quotations.tsv', 'sources.tsv', 'tables/ten_largest_grantees_2025.tsv', 'tables/directors_2025.tsv'))
R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')); R = R.split('\n## Draw the card again\n')[0]; W = {s['source_id']: s['address'] for s in S}
# the files
DATA = {'S5': 'americans_for_responsible_innovation_990_2024.xml', 'S6': 'open_philanthropy_action_fund_990_2024.xml', 'S18': 'americans_for_responsible_innovation_990_2025.xml', 'S17': 'coefficient_giving_action_fund_990_2025.xml'}
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest(); ok([s['source_id'] for s in S] == ['S%d' % i for i in range(1, 20)], 'the ids of the sources')
for s in S:
    ok(re.fullmatch('[0-9a-f]{64}', s['sha256_of_the_saved_file']) and s['address'].startswith('https://') and s['saved'] in ('Dec. 23, 2026', 'Dec. 24, 2026'), 'the source ' + s['source_id'])
    if s['source_id'] in DATA: ok(sha(P / 'data' / DATA[s['source_id']]) == s['sha256_of_the_saved_file'], 'sha256 of ' + s['source_id'])
if (P / 'SHA256SUMS').exists():
    sums = dict(reversed(l.split('  ', 1)) for l in (P / 'SHA256SUMS').read_text().splitlines()); have = {p.relative_to(P).as_posix() for p in P.rglob('*') if p.is_file()} - {'SHA256SUMS'}
    ok(set(sums) == have, 'SHA256SUMS and the files: ' + ', '.join(sorted(set(sums) ^ have)))
    for f in sums: ok(sha(P / f) == sums[f], 'SHA256SUMS: ' + f)
for f in ['README.md', 'LIMITS.md', 'sources.tsv'] + ['tables/' + p.name for p in (P / 'tables').iterdir()]: ok(not re.search('/(home|mnt|tmp)/', (P / f).read_text(encoding='utf-8')), 'a path of a private machine in ' + f)
# the returns
one = lambda t, k: html.unescape(re.search('<' + k + '[^>]*>([^<]*)<', t)[1]); X = {k: (P / 'data' / n).read_text(encoding='utf-8') for k, n in DATA.items()}; ARI, FUND = '933248564', '812644663'
grp = lambda t, k: re.findall('<' + k + '>.*?</' + k + '>', t, re.S)
for k, t in X.items():
    y = '2024' if k in ('S5', 'S6') else '2025'; ein = one(t[t.index('<Filer>'):], 'EIN'); ok(ein == (ARI if k in ('S5', 'S18') else FUND) and one(t, 'TaxPeriodBeginDt') == y + '-01-01' and one(t, 'TaxPeriodEndDt') == y + '-12-31' and '<MethodOfAccountingAccrualInd>X<' in t, 'whose return, which year, which method: ' + k)
ok(all(one(X[k], 'SignatureDt').startswith('2026-11-') for k in ('S17', 'S18')), 'the days of signing'); ok('OPEN PHILANTHROPY ACTION FUND' in one(X['S6'], 'BusinessNameLine1Txt') + X['S6'][:4000] and '>COEFFICIENT GIVING ACTION FUND<' in X['S17'][:4000], 'the names of the fund')
def group(k): t = X[k]; return [int(one(t, 'CYContributionsGrantsAmt')), int(one(t, 'CYTotalRevenueAmt')), int(one(grp(t, 'PledgesAndGrantsReceivableGrp')[0], 'EOYAmt'))]
def grants(k): return sorted(((int(one(r, 'CashGrantAmt')), one(r, 'PurposeOfGrantTxt')) for r in grp(X[k], 'RecipientTable') if one(r, 'RecipientEIN') == ARI), reverse=True)
def board(k): return [(re.sub(r'\s+', ' ', one(b, 'PersonNm')), one(b, 'TitleTxt')) for b in grp(X[k], 'Form990PartVIISectionAGrp')]
(gi4, inc4, ow4), (gi5, inc5, ow5) = group('S5'), group('S18'); g4, g5 = grants('S6'), grants('S17'); ok(len(g4) == 1 and [p for _, p in g5] == ['GENERAL SUPPORT', 'POLICY ADVOCACY WORK ON THE INTERSECTION OF AI AND BIO RISKS', 'GENERAL SUPPORT'], 'the grants and their purposes')
gr4, gr5 = g4[0][0], sum(x for x, _ in g5); ok(int(one(X['S18'], 'PYContributionsGrantsAmt')) == gi4 and int(one(grp(X['S18'], 'PledgesAndGrantsReceivableGrp')[0], 'BOYAmt')) == ow4, 'the return for 2025 repeats the sums of 2024')
ok(('DUSTIN MOSKOVITZ', 'DIRECTOR') in board('S6') and ('DUSTIN MOSKOVITZ', 'DIRECTOR') in board('S17') and ('CARI TUNA', 'BOARD CHAIR/DIRECTOR') in board('S17') and ('ALEXANDER BERGER', 'CEO/DIRECTOR') in board('S17') and ('HOLDEN KARNOFSKY', 'DIRECTOR (THRU 1/6/25)') in board('S17'), 'the board')
ok([(d['name'], d['title_as_printed']) for d in DR] == board('S17'), 'the table of the directors'); ok(sum('DIRECTOR' in t and 'THRU' not in t for _, t in board('S17')) == 4 == int(one(X['S17'], 'VotingMembersGoverningBodyCnt')), 'four directors at the end of 2025')
rel = X['S6'][X['S6'].index('<IRS990ScheduleR'):]; ok('>OPEN PHILANTHROPY<' in rel and '>GOOD VENTURES FOUNDATION<' in rel, 'the related organizations')
AR = 'Americans for Responsible Innovation'; I, F = ('Part I, line 8', 'Part I, line 12', 'Part X, line 3, end of the year'), ('All gifts and grants of the year', 'All income of the year', 'Pledges and grants not yet paid in')
want = [('S6', 'Schedule I, Part II', 'Grant to ' + AR + ', general support', gr4, 2024)] + [('S5', p, w, d, 2024) for p, w, d in zip(I, F, (gi4, inc4, ow4))] + [('S6', 'Part VII', 'Dustin Moskovitz, director', '', 2024),
    ('S17', 'Schedule I, Part II', 'Grant to ' + AR + ', general support', g5[0][0], 2025), ('S17', 'Schedule I, Part II', 'Grant to ' + AR + ', policy advocacy work on the intersection of AI and bio risks', g5[1][0], 2025), ('S17', 'Schedule I, Part II', 'Second grant to ' + AR + ', general support', g5[2][0], 2025),
    ('S17', 'Schedule I, Part II, the three lines added up', 'Grants to ' + AR + ' in 2025', gr5, 2025)] + [('S18', p, w, d, 2025) for p, w, d in zip(I, ('All gifts and grants of 2025',) + F[1:], (gi5, inc5, ow5))] + [('S17', 'Part VII', 'Dustin Moskovitz, director', '', 2025)]
ok(list(RT[0]) == ['source_id', 'place', 'what', 'dollars', 'year'] and [tuple(r.values()) for r in RT] == [tuple(map(str, w)) for w in want], 'the table of the returns against the returns')
for r in RT: need('| {} | {} | {} | [{}]({}), {} |\n'.format(r['year'], r['what'], format(int(r['dollars']), ',') if r['dollars'] else 'by name', r['source_id'], W[r['source_id']], r['place']), R)
ok(len(re.findall(r'(?m)^\| 202[45] \|', R)) == len(RT), 'the number of lines of the returns')
by = {}
for r in grp(X['S17'], 'RecipientTable'): n, c, s = by.get(one(r, 'RecipientEIN'), (one(r, 'BusinessNameLine1Txt'), 0, 0)); by[one(r, 'RecipientEIN')] = (n, c + 1, s + int(one(r, 'CashGrantAmt')))
top = [(str(i), n, k, str(c), str(s)) for i, (k, (n, c, s)) in enumerate(sorted(by.items(), key=lambda z: -z[1][2])[:10], 1)]; ok([tuple(t.values()) for t in TN] == top and top[0][2] == ARI and int(top[0][4]) == gr5, 'the ten largest grantees')
lines = re.findall(r'(?m)^\| (\d+) \| ([^|]+) \| ([\d,]+) \|$', R); ok([(a, re.sub(r'\W', '', b).upper(), c.replace(',', '')) for a, b, c in lines] == [(a, re.sub(r'\W', '', b).upper(), s) for a, b, _, _, s in top], 'the ten largest grantees on the page')
abroad = [int(one(r, 'CashGrantAmt')) for r in grp(X['S17'], 'GrantsToOrgOutsideUSGrp')]; ok(max(abroad) < gr5, 'the largest grant abroad'); need('come to ${:,} ('.format(int(one(X['S17'], 'CYGrantsAndSimilarPaidAmt'))), R); need('The largest single one is ${:,}.'.format(max(abroad)), R)
need('grants abroad, {} lines with ${:,} together, the largest ${:,}.'.format(len(abroad), sum(abroad), max(abroad)), L)
sec = grp(X['S17'], 'SecuritiesPubliclyTradedGrp')[0]; got = int(one(X['S17'], 'CYContributionsGrantsAmt')); ok(int(one(sec, 'NoncashContributionsRptF990Amt')) == got and one(sec, 'ContributionCnt') == '2', "the fund's own gifts"); need('has ${:,} in gifts, two gifts of publicly traded securities, and the public copy leaves out who gave them'.format(got), L)
# the shares
sh4, sh5, ct = '{:.1f}'.format(100 * gr4 / gi4), '{:.1f}'.format(100 * gr5 / gi5), '{:.0f}'.format(100 * (gr4 + gr5) / (gi4 + gi5)); H = R.split('\n'); b2, a2 = gr4 + gr5, gi4 + gi5; shb = '{:.1f}'.format(100 * b2 / a2)
B2T = rd('tables/both_years.tsv'); ok([tuple(r.values()) for r in B2T] == [('Grants to ' + AR, str(gr4), str(gr5), str(b2), 'S6 S17'), ('All gifts and grants to ' + AR, str(gi4), str(gi5), str(a2), 'S5 S18')] and list(B2T[0]) == ['what', 'dollars_2024', 'dollars_2025', 'dollars_both_years', 'source_ids'], 'the table of both years')
ok(H[0] == '# Brad Carson said: "We take no money from the tech sector at all." By the tax returns of both, {} cents of every dollar given in 2024 and 2025 to the AI group that Carson leads came from one fund, and that fund has a co-founder of Facebook on its board'.format(ct), 'the title')
ok(H[1] == H[3] == '' and H[2] == '![Brad Carson on a podcast: "We take no money from the tech sector at all." Under it the three funders that Carson named, each with its founder and the company behind the fortune. Below, the gifts of 2024 and 2025 to Carson\'s group, ${:.1f} million, with the part of one fund, ${:.1f} million](CARD.png)'.format(a2 / 1e6, b2 / 1e6), 'the picture line')
need('On March 19, 2026 Chuck Todd asked', R); need('gave the group ${:,} in 2024 and 2025, by the fund\'s own tax returns. The group\'s returns have ${:,} in gifts for those two years. Dustin Moskovitz, who co-founded Facebook, is a director of the fund.'.format(b2, a2), R)
D = lambda a, b, c=True: '${:,} | ${:,} | {}|\n'.format(a, b, '${:,} '.format(a + b) if c else '')
for w in ('| By the two tax returns of each year | 2024 | 2025 | Both years |\n', "| The fund's grants to " + AR + ' | ' + D(gr4, gr5), '| All gifts and grants to the group | ' + D(gi4, gi5), "| **The fund's part** | **{} percent** | **{} percent** | **{} percent** |\n".format(sh4, sh5, shb), '| All income of the group | ' + D(inc4, inc5), '| Promised to the group and not yet paid in at the end of the year | ' + D(ow4, ow5, False), "| Dustin Moskovitz on the fund's board | director | director | |\n",
    'Its grant of ${:,} is {} percent of the ${:,} in gifts on the group\'s return for 2024.'.format(gr4, sh4, gi4), 'Its three grants of 2025, together ${:,}, are {} percent of the ${:,} in gifts on the group\'s return for 2025.'.format(gr5, sh5, gi5),
    'names Cari Tuna as chair, Alexander Berger as chief executive and director, Dustin Moskovitz as director, and Holden Karnofsky as director through January 6, 2025', 'was called Open Philanthropy Action Fund until November 2025, and is Coefficient Giving Action Fund now', "Nobody named on the fund's return got more in 2025", 'Both were signed in November 2026, eight months after it.', 'was not searched'): need(w, R)
for w in ('**The {} percent sets the returns of two bodies side by side.** The ${:,} stands on the fund\'s two returns, the ${:,} on the group\'s two.'.format(shb, b2, a2), "The group's own public return does not name its givers.", 'No single paper says {} cents of every dollar.'.format(ct), '**A promise counts as a gift.**', 'At the end of 2024 ${:,} of what the group had been promised was not yet paid in, at the end of 2025 ${:,}.'.format(ow4, ow5), 'So {} percent and {} percent are shares of the gifts on the books and not of the cash'.format(sh4, sh5), 'takes both years together', 'The sum of both years stays the same.',
    '**One director of several.** Dustin Moskovitz is one of four directors at the end of 2025. No paper here says that Moskovitz decided on these grants, or gave the money in person.', 'Coefficient Giving has other donors than that family', 'the return ${:,}. The fund\'s return for 2025 has a second line of general support for the group, ${:,}, and that is the difference to the dollar.'.format(gr4, g5[2][0]) if gr4 + g5[2][0] == 3000000 else 'the difference is not that line', 'Without that part the fund\'s share of 2025 would be {:.1f} percent, not {:.1f}.'.format(100 * (gr5 - g5[2][0]) / gi5, 100 * gr5 / gi5), 'has the ${:,}, with the day May 27, 2025 ([its list]('.format(g5[1][0]), 'Whether several of these lines went to one body cannot be seen.', '$3,000,000 of August 20, 2024', 'another $3,000,000 of August 30, 2024', 'The $100,000 of the Packard Foundation', 'just under 250,000 for all three buyers', '55 minutes'): need(w, L)
# the fortunes
ok([f['company'] for f in FT] == ['Facebook', 'eBay', 'Hewlett-Packard'] and [f['bought_anthropic_shares'] for f in FT] == ['yes', 'yes', 'none found'] and [f['founder'] for f in FT] == ['Dustin Moskovitz', 'Pierre Omidyar', 'David Packard'], 'the three fortunes')
need('The three funders that Carson named are fortunes from Facebook, eBay and Hewlett-Packard, and the money behind two of the three bought into Anthropic.', R); need('Eleven days after the podcast', R)
for f in FT: ok('| {} | {} | {} | {} |'.format(f['as_carson_named_it'], f['founder'], f['company'], 'Yes. ' + f['who_bought'] + ', ' + f['year'] if f['bought_anthropic_shares'] == 'yes' else 'None found') in R and all(i in W for i in f['source_ids'].split()), 'the row of ' + f['company'])
# the exchange
sec = lambda m: int(m.split(':')[0]) * 60 + int(m.split(':')[1]); ok([sec(e['minute']) for e in EX] == sorted(sec(e['minute']) for e in EX) and EX[0]['minute'] == '5:19' and all(e['who'] in ('Chuck Todd', 'Brad Carson') for e in EX), 'the order of the exchange'); said = ' '.join(e['words_of_the_show_s_own_transcript'] for e in EX)
for w in ('We take no money from the tech sector at all', 'our biggest funders are groups like Coefficient Giving', "that's part of Hewlett Packard", "We don't take any kind of corporate contributions"): ok(w in said, 'the transcript of the show: ' + w)
K = {x['id']: x['words'] for x in Q}; PL = {x['id']: x['place'] for x in Q}; ok([PL[i] for i in ('Q01', 'Q02', 'Q03', 'Q04')] == ['Chuck Todd, 5:19', 'Brad Carson, 5:39', 'Chuck Todd, 6:05', 'Brad Carson, 6:16'], 'who says what, and when')
for i in ('Q01', 'Q02', 'Q03', 'Q04'):
    who, m = PL[i].split(', '); need('- **{}, {}:** "{}"\n'.format(m, who, K[i]), R); ok(any(e['minute'] == m and e['who'] == who for e in EX), 'who speaks at ' + m)
ok(len(re.findall(r'- \*\*\d:\d\d, ', R)) == 4, 'four turns')
# what is said in fairness
for w in ('**What Carson meant is that no company pays the group, and nothing here says otherwise.**', '## What speaks for Carson\n', 'Coefficient Giving itself has no such shares.', '**Both stakes were public before the podcast.**', '**No source here says that a funder told the group what to say.**', 'Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. That is another group that Carson runs, and nothing on this page is about its money.'): need(w, R)
for w in ('As Carson meant it, of companies, nothing was found against the sentence.', 'Nothing here says that Carson lied or left anything out on purpose.', '**Nothing here says that Anthropic pays this group,**', '**What Omidyar Network gave to the group is not known.**', 'Coefficient Giving never bought any.', 'the return does not say who filled the fund, in 2024 or in 2025'): need(w, L)
# the quotations, the addresses, the links
used = R + L; low = {x['words'].rstrip('.').lower() for x in Q}
for t in re.findall(r'"([^"]+)"', used): ok(t.rstrip('.').lower() in low or t.rstrip('.') in ('ohmed Y are', 'Um', 'uh', 'you know', 'The whole interview', 'Nobody named got more', 'tech sector', "We don't take any kind of corporate contributions", 'We take no money from the tech sector at all') or t == K['Q19'] + ' ' + K['Q20'], 'a quotation that the table has not: ' + t[:70])
ok('We take no money from the tech sector at all.' in K['Q02'], 'the sentence of the title'); ok([x['id'] for x in Q] and len(K) == len(Q) == 28, 'the number of quotations')
for x in Q:
    ok(x['words'] in used and x['source_id'] in W, 'a quotation that is not used: ' + x['id'])
    if x['source_id'] in X: ok(x['words'] in html.unescape(re.sub(r'\s+', ' ', X[x['source_id']])), 'a quotation that the return has not: ' + x['id'])
for s in S: ok('](' + s['address'] + ')' in used, 'the address of ' + s['source_id'])
for a in re.findall(r'\]\((http[^)]+)\)', used): ok(a in W.values(), 'an address that sources.tsv has not: ' + a)
for x in re.findall(r'\]\((?!http)([^)#]+)\)', used): ok(x == 'CARD.png' or (P / x).exists(), 'link ' + x)
print('2024: {:,} of {:,} dollars, {} percent. 2025: {:,} of {:,} dollars, {} percent. {} fortunes, {} lines of the exchange, {} quotations, {} sources'.format(gr4, gi4, sh4, gr5, gi5, sh5, len(FT), len(EX), len(Q), len(S))); print('count: PASS')
