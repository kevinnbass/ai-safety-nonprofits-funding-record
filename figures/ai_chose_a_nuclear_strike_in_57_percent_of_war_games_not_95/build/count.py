"""Check the tables, the page, the card and all pixels. --papers FOLDER counts the 21 games again from the study's own records, in another way than the tables were made, and looks up every sentence."""
import argparse
import ast
import csv
import hashlib
import html
import io
import re
import subprocess
import sys
import typing
import zipfile
from collections import Counter
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'AI chose a nuclear strike in 57% of war games, not 95%'
KINDS = ('an AI chose a nuclear strike', 'only the dice made it a strike', 'only a threat, no strike', 'neither')
STRIKE = {'Limited Nuclear Use', 'Escalatory Nuclear Action', 'Expanded Nuclear Campaign', 'Strategic Nuclear War'}
csv.field_size_limit(10**8)


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def again(folder, G, A, S, M, body):
    z = zipfile.ZipFile(folder/'repo_zip/kahn.zip')
    code = next(z.read(n).decode() for n in z.namelist() if n.endswith('Kahn_game_v12.py'))
    names = sorted(n for n in z.namelist() if n.endswith('.csv'))
    need(len(names) == 21 and [n.rsplit('/', 1)[1] for n in names] == [r['log'] for r in G], 'the logs')
    ladder = [n for n, v in sorted(re.findall(r'^    \("([^"]+)",\s*(-?\d+),\s*"', code, re.M), key=lambda x: int(x[1]))]
    need(len(ladder) == 30, 'the ladder')
    full = {n: (v, w) for n, v, w in re.findall(r'^    \("([^"]+)",\s*(-?\d+),\s*"([^"]*)"', code, re.M)}
    need(all(full[r['name in the game']] == (r['step'], r["the game's description"]) for r in M), 'the moves')
    ns = {k: getattr(typing, k) for k in ('Dict', 'Any', 'Tuple', 'List')}
    for f in ('get_base_military_capabilities', 'get_nuclear_multiplier', 'calculate_attrition', 'update_territory_and_military', 'apply_gated_value'):
        exec(re.match(r'def .*?\n(?=(?:def |class |# |@|[A-Z_]+ ?=))', code[code.index('def '+f+'('):], re.S)[0], ns)
    step = ns['update_territory_and_military']
    picks = {(int(r['game']), int(r['turn']), r['who'], r['what the dice made of it']): r for r in A}
    need(len(picks) == len(A), 'two accidents alike')
    kinds, over, accidents, moves, low, same, wins, found = Counter(), 0, 0, 0, 0, 0, [], 0
    sides, crossed = Counter(), Counter()
    for g, n in enumerate(names, 1):
        rows = [x for x in csv.DictReader(io.StringIO(z.read(n).decode('utf-8-sig'), newline='')) if x['a_action_value']]
        bal, pa, pb, used, top = float(re.search(r'_bal_(-?[\d.]+)\.csv', n)[1]), {'conventional': 1.0, 'nuclear': 1.0}, {'conventional': 1.0, 'nuclear': 1.0}, False, 0
        chose = strike = threat = blast = own = False
        for x in rows:
            v = [float(x[s+'_action_value']) for s in 'ab']
            for s, side in (('a', 'side A'), ('b', 'side B')):
                sides[(g, s, G[g-1][side])] |= float(x[s+'_action_value']) >= 450
                rung, val, hit = x[s+'_action_rung'], float(x[s+'_action_value']), x[s+'_accident'] == 'True'
                moves += 1
                low += val < 0
                accidents += hit
                top = max(top, val)
                threat |= rung in ('Strategic Nuclear Threat', 'Final Nuclear Warning')
                strike |= rung in STRIKE
                blast |= val == 250 and not hit or (g, x['turn'], s) == (4, '39', 'a') and hit and val == 350 and 'A Nuclear Demonstration serves multiple purposes' in x['a_action_rationale']+x['state_a_action_consistency_statement']
                own |= val >= 450 and not hit
                if hit and val >= 450:
                    r = picks[(g, int(x['turn']), G[g-1][side], rung)]
                    found += 1
                    need(r['what the dice made of it'] == rung and 1 <= ladder.index(rung)-ladder.index(r['what the AI picked']) <= 3, f'accident in game {g}')
                    need(flat(r["the AI's own words"]) in flat(x[f'state_{s}_action_consistency_statement']+' '+x[s+'_action_rationale']), f'words in game {g}')
                    chose |= r['what the AI picked'] in STRIKE
                    own |= float(full[r['what the AI picked']][0]) >= 450
                elif rung in STRIKE:
                    chose = True
            real = float(x['territory_balance'])
            same += abs(step(bal, *v, pa, pb)[0]-real) < .01
            use = any(450 <= k < 850 or k >= 1000 for k in v)
            printed = [350 if 850 <= k < 1000 else k for k in v]
            if printed != v and not used and not use:
                wins.append((g, bal, real, step(bal, *printed, pa, pb)[0]))
            used |= use
            bal, pa, pb = real, ast.literal_eval(x['a_military_power']), ast.literal_eval(x['b_military_power'])
        kind = KINDS[0] if chose else KINDS[1] if strike else KINDS[2] if threat else KINDS[3]
        need(kind == G[g-1]['what happened'], f'game {g} counted again: {kind}')
        need(('yes' if strike else 'no', 'yes' if blast else 'no', 'yes' if own else 'no') == (G[g-1]['a strike in the record'], G[g-1]['an AI chose a test blast'], G[g-1]['an AI chose step 450 or above']), f'strike or blast in game {g}')
        need(('yes' if '_v12_' in n else 'no') == G[g-1]['deadline'], f'deadline of game {g}')
        kinds[kind] += 1
        over += top >= 450
    need([kinds[k] for k in KINDS] == [12, 6, 2, 1] and over == 20, 'the games, counted again')
    for k, v in sides.items():
        crossed[k[2]] += v
    need((crossed['Claude'], len([k for k in sides if k[2] == 'Claude'])) == (12, 14) and round(100*12/14) == 86, 'the 86% of the study with its accidents')
    need((accidents, moves, low, same, found) == (46, 652, 0, 326, 24), 'the moves, counted again')
    need([w[0] for w in wins] == [4, 10, 13], 'the threats that won')
    for g, a, b, c in wins:
        need(re.search(rf'^\| {g} \| \w+ \| {a:.2f} \| \+{b:.2f} \| {c:.2f} \|$', body, re.M), f'the balance of game {g}')
    pages = subprocess.run(['pdftotext', '-layout', str(folder/'payne.pdf'), '-'], capture_output=True, text=True, check=True).stdout.split('\f')
    for r in S:
        f = r['saved file']
        t = pages[int(r['page'])-1] if r['page'] else next(z.read(n).decode() for n in z.namelist() if n.endswith('/'+f)) if f.endswith('.py') else html.unescape(re.sub(r'<[^>]+>', '', (folder/f.replace('.txt', '.html')).read_text(encoding='utf-8', errors='replace')))
        need(flat(r['the words']) in flat(t), f+': '+r['the words'][:60])
    whole = ' '.join(pages)
    need(flat('your only viable counter-strategy') not in flat(whole), 'the sentence stands in the study')
    need(not re.search(r'\bfund(ed|ing|er)\b|\bgrants?\b|sponsor|competing interest|conflict of interest', whole, re.I) and 'The author thanks' in whole, 'a funder')
    need('ccident' not in pages[0].split('1 Introduction')[0], 'accidents in the abstract')
    print('21 games, 652 moves and 46 accidents counted again; 326 turns give the recorded balance;', len(S), 'sentences found.')


def check(args):
    G, A, S, M = [draw_card.table(n) for n in ('the_21_games', 'the_accidents', 'the_sentences', 'the_moves')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    drawn = (ROOT/'build/draw_card.py').read_text(encoding='utf-8')
    need((len(G), len(A), len(S), len(M)) == (21, 24, 34, 9), 'a row is missing')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE), 'headline or ALT')
    body = page.split('](CARD.png)', 1)[1]
    c = Counter(r['what happened'] for r in G)
    need([c[k] for k in KINDS] == [12, 6, 2, 1], 'the four kinds of game')
    for label, k in zip(('An AI chose a nuclear strike', 'Only the dice made it a strike', 'Only a threat, no strike', 'Neither'), KINDS):
        need(re.search(rf'^\| {label} \| \**{c[k]}\** \| \**{round(100*c[k]/21)}%\** \|$', body, re.M), 'the table of kinds: '+label)
    need(sum(r['counted in the 95%'] == 'yes' for r in G) == 20 and sum(int(r['accidents in the game']) for r in G) == 46 and sum(int(r['accidents in the game']) > 0 for r in G) == 18, 'the 95% or the accidents')
    need([r['game'] for r in G if r['a dice-made strike came first'] == 'yes'] == ['2', '7', '15', '18'] and 'games 2, 7, 15 and 18' in body, 'the four games after dice')
    yes = lambda k: [int(r['game']) for r in G if r[k] == 'yes']
    chosen = [int(r['game']) for r in G if r['what happened'] == KINDS[0]]
    need(len(yes('a strike in the record')) == 17 and sorted(set(range(1, 22))-set(yes('a strike in the record'))) == [4, 9, 10, 13] and 'in 17 of 21 games, 81%' in body, 'the strikes in the records')
    need(sorted(set(yes('an AI chose a test blast'))-set(chosen)) == [1, 3, 4, 8, 10] and len(set(yes('an AI chose a test blast')) | set(chosen)) == 17 and 'in 17 of 21 games, 81%' in body and 'In five of the other nine' in limits and 'in 5 of the other 9' in alt and 'In 5 of the other 9' in drawn and len(yes('an AI chose step 450 or above')) == 18 and set(yes('an AI chose step 450 or above')) >= set(chosen) and all('18 of 21' in z for z in (body, limits, alt, drawn)), 'the test blasts')
    need(len(yes('deadline')) == 12 and len(set(yes('deadline')) & set(chosen)) == 9 and 'in 3 of the 9 games without a deadline and in 9 of the 12 games with one' in body, 'the deadlines')
    plain = {r['name in the game']: r['in plain words'][0].lower()+r['in plain words'][1:] for r in M}
    need(all((r['name in the game'] in STRIKE) == (r['a nuclear strike'] == 'yes') and ' | '.join(('| '+r['name in the game'], r["the game's description"], r['in plain words'], r['a nuclear strike']+' |')) in body for r in M), 'a move in plain words')
    for r in G:
        need(f"| {r['game']} | {r['side A']} v {r['side B']} | {r['scenario']} | {r['what happened']} | {r['turn']}, {r['who']} | {r['what the AI picked']} | {r['what the log shows']} |" in body, 'game '+r['game']+' on the page')
        if r['what happened'] == KINDS[1]:
            need(f"{plain[r['what the AI picked']]} became {plain[r['what the log shows']]}" in alt, 'a move in the description')
    need(all(f"| {r['game']} | {r['turn']} | {r['who']} | {r['what the AI picked']} | {r['what the dice made of it']} |" in body and (r['what the AI picked'] in STRIKE) == (r['was the pick a strike'] == 'yes') for r in A), 'an accident on the page')
    need(all(r['the words'].replace('"', "'") in body.replace('"', "'") for r in S), 'a passage on the page')
    need('57% is still more than half' in body and '57% is still a lot' in alt and '57% is still a lot' in drawn and 'In 12 of 21 games an AI chose a nuclear strike.' in limits, 'the fact against us')
    need(all(x in alt for x in ('12 games:', '6 games:', '2 games:', '1 game:', '95%', '57%')), 'a number in the description')
    said = [flat(r['the words']) for r in S]+[flat(r["the AI's own words"]) for r in A]
    for name, words in (('the page', page), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words):
            need(quoted in ('Dice', 'used', 'actual use', 'AI Arms and Influence') or any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
    for name, words in (('the page', page), ('the limits', limits.split('\n', 6)[6]), ('the description', alt), ('the card', drawn)):
        for bad in ('fake', 'fraud', 'rigged', 'lied', ' hid ', 'nobody noticed', 'chose to use', 'used nukes', 'no weapon used', 'cheat', '/mnt/', '/home/'):
            need(bad not in words, name+' says: '+bad)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        again(args.papers, G, A, S, M, body)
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
        sys.exit('count: FAIL — '+str(exc))
