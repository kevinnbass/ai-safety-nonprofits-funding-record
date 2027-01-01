"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --check --papers FOLDER  (needs pdftotext and pdftoppm)"""
import hashlib, html, re, subprocess, sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(O / 'build'))
import draw_card
F = []


def ok(x, w):
    if not x:
        F.append(w)


def norm(t):
    return re.sub(r'[\W_]+', '', t).lower()


T, LI, AL = ((O / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
B, M, P, Q = (draw_card.table('tables/' + n + '.tsv') for n in ('bills', 'money', 'people', 'quotations'))
S = draw_card.table('sources.tsv')
AD = {z['address'] for z in S}
TITLE = 'One small group backed AI bills in ten states. Three are law.'
ok(T.split('\n')[0] == '# ' + TITLE and ' '.join(x.strip() for x in draw_card.HEAD) == TITLE and TITLE in AL, 'the title')
ok(f'![{AL}](CARD.png)' in T, 'the words under the picture')
# the count, worked out again from the rows
ai = [r for r in B if r['about'] == 'AI']
law = sorted(r['state'] for r in ai if r['law'] == 'yes')
ok(len(B) == 14 and len(ai) == 12 and len({r['bill'] for r in B}) == 14, 'the bills')
ok(len({r['state'] for r in ai}) == 10 and {r['state'] for r in B} == {r['state'] for r in ai}, 'ten states')
ok(law == ['California', 'Illinois', 'New York'] and all(r['status'].startswith('Signed') == (r['law'] == 'yes') for r in B), 'three laws')
ok(sorted(r['state'] for r in ai if r['checkers'] == 'required') == ['California', 'Illinois', 'Massachusetts', 'Michigan', 'New Jersey'], 'five with checkers')
ok(all(s in AL for s in {r['state'] for r in ai}), 'the states in the words under the picture')
m = {r['what']: int(r['value']) for r in M}
took = m['Contributions and grants, 2024'] + m['Contributions and grants, 2025']
for v in (m['Contributions and grants, 2024'], m['Contributions and grants, 2025'], took, took - 520000, m['Paid for lobbying, 2025'], m['Spent in all, 2025']):
    ok(f'${v:,}' in T, f'the sum {v}')
ok(2 * m['Paid for lobbying, 2025'] > m['Spent in all, 2025'], 'half for lobbying')
ok(took - 520000 > 5 * 10**6 and round(took / 10**6, 1) == 5.5, 'more than $5 million')
timeline, context, shared = draw_card.data()
original={r['bill']:r for r in ai}
ok(len(timeline)==len(ai) and {r['bill'] for r in timeline}==set(original),'coverage')
ok([r['date'] for r in timeline]==sorted(r['date'] for r in timeline),'date order')
for row in timeline:
    r=original[row['bill']]
    ok((row['state'],row['original_status'],row['outside'],row['law'])==
       (r['state'],r['status'],r['checkers'],r['law']), 'bill join '+row['bill'])
    ok((row['outcome']=='Law')==(r['law']=='yes'),'enactment '+r['bill'])
    ok((row['outcome'].endswith('*'))==(r['checkers']=='not shown here'),'unconfirmed outcomes')
    for k in ('date_source','status_source','duty_source'):
        ok(row[k] in {v['source_id'] for v in S},k)
award=max(int(r['value']) for r in M[2:4])
ok(int(context['award'])==award and took==int(context['gifts'])==5540879, 'contributions and award')
ok(took==award+int(context['unmatched_if_included']), 'bar sum')
ok(int(context['revenue'])==took+int(context['other'])==5541641,'other revenue')
ok(int(context['employees'])==int(M[4]['value'])==9,'employees')
ok(context['chief'] not in AL and context['chief'] in T and shared['words'] in T, 'officer only in notes and full quotation in README')
ok(draw_card.employee_line(context) in AL and draw_card.employee_line(context) in T, 'employee line')
ok(draw_card.funding_line(context)=="$5.5 million taken in. For more than $5 million no giver is named here.",'rounding and wording')
ok('The same 41 words in two states' in T and '41 words' in AL,'shared text heading')
register=draw_card.table('tables/register.tsv')
ok(register==draw_card.make_register(timeline) and len(register[0])==4,'four columns from dated records')
ok([r['outcome'] for r in register]==['Law']*3+['Passed Senate']+['Introduced']*3+['Died in committee','Lost','Postponed',"Didn't pass*","Didn't pass*"],'laws, pending, unsuccessful')
ok(sum(r['hire_or_pay']=='Yes' for r in register)==5 and sum(r['hire_or_pay']=='Unknown' for r in register)==2,'outside checks')
index={r['source_id']:r['address'] for r in S}
for r,v in zip(draw_card.register(timeline),register):
    dated=f"| {v['state_and_bill']} | {r['date']} | [{r['event']}]({index[r['date_source']]}) | [{r['duty']}]({index[r['duty_source']]}) |"
    ok(dated in T,'dated reference '+r['bill'])
ok(context['ma_page']=='158' and context['ma_lines']=='3424–3427' and shared['il_row'].endswith('|43'),'source locations')
ok(context['list_day']=='8 December 2026' and context['last_year']=='2025' and context['first_year']=='2024','dates')
ok(int(context['unmatched_if_included'])==5020879 and award==520000,'conditional balance')
ok(int(shared['count'])==len(shared['words'].split())==41, 'sentence length')
for r in draw_card.table('tables/matches.tsv'):
    ok(len(r['words'].split())==int(r['count']),'word count')
for v in [took,award,took-award]:
    ok(f'${v:,}' in AL,'alt amount')
manifest=(O/'MANIFEST.sha256').read_text().splitlines()
ok({item.split('  ',1)[1] for item in manifest}=={str(f.relative_to(O)) for f in O.rglob('*') if f.is_file() and f.name!='MANIFEST.sha256' and '__pycache__' not in f.parts},'manifest coverage')
for item in manifest:
    digest,name=item.split('  ',1)
    ok(hashlib.sha256((O/name).read_bytes()).hexdigest()==digest,'manifest '+name)
for r in B:
    ok(f"| {r['state']} | {r['bill']} | {r['about']} | {r['status']} | [{r['its_part']}]({r['paper']}) |" in T, 'the row ' + r['bill'])
    for k in ('paper', 'checkers_paper'):
        ok(r[k] == '-' or r[k] in AD, 'no source: ' + r[k])
for r in M + P + Q:
    ok(r['paper'] in AD, 'no source: ' + r['paper'])
for a in re.findall(r'\]\(([^)\s]+)\)', T + LI):
    ok(a in AD if a.startswith('http') else (O / a).exists(), 'address ' + a)
for z in S:
    ok(re.fullmatch('[0-9a-f]{64}', z['sha256_of_the_saved_file']), 'hash of ' + z['source_id'])
try:
    card=draw_card.draw()
    n = draw_card.difference(card)
    ok(card.size==(3000,3750),'full size')
    for w in (390,1000):
        with draw_card.Image.open(O/f'preview{w}.png') as preview:
            expected=card.resize((w,round(w*card.height/card.width)),draw_card.Image.Resampling.LANCZOS)
            ok(preview.size==expected.size and expected.tobytes()==preview.tobytes(),f'preview {w}')
    print('Map labels on clear paper, endpoints in their states, all four columns and both previews checked')
except (ValueError, KeyError, OSError) as x:
    n = -1
    F.append('the card cannot be drawn: ' + str(x))
ok(n == 0, f'the card: {n} pixels differ')
print(n, 'pixels of the card differ')
if '--papers' in sys.argv:
    D = Path(sys.argv[sys.argv.index('--papers') + 1])
    import derive
    try:
        derive.assemble(D)
        print('Rebuilt the chronology, register, matching sentences, PDF crop and funding totals from the saved papers')
    except (ValueError, OSError) as exc:
        F.append(str(exc))
    text = {}
    for z in S:
        p = D / z['file']
        raw = p.read_bytes()
        ok(hashlib.sha256(raw).hexdigest() == z['sha256_of_the_saved_file'], 'another copy: ' + z['file'])
        if raw[:4] == b'%PDF':
            t = subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, check=True).stdout.decode()
            t = re.sub(r'(?m)^\s*\d+\s{2,}', '', t)
        elif raw[:2] == b'PK':
            t = ''
        else:
            t = raw.decode('utf-8', 'replace')
            if '<' in t[:300]:
                t = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', t)))
        text[z['address']] = norm(t)
    c = [(r['exact_words'], r['paper']) for r in B + P] + [(r['words'], r['paper']) for r in Q] + [(r['checkers_words'], r['checkers_paper']) for r in B if r['checkers_words'] != '-']
    c += [(str(m['Contributions and grants, 2024']), M[0]['paper']), (str(m['Contributions and grants, 2025']), M[1]['paper']), ('$383,000 Speculation: ($520,000)', M[2]['paper']), ('A6453', B[1]['paper']), (str(m['Paid for lobbying, 2025']), M[6]['paper']), (str(m['Spent in all, 2025']), M[7]['paper']),
          ('12/14/2026 vetoed memo.40', next(z['address'] for z in S if 'A3283' in z['what'])), ("Secure AI Project", B[8]['paper']), ("Secure AI Project", B[10]['paper']), ("Secure AI Project", B[11]['paper'])]
    c += [(r['words'], next(z['address'] for z in S if z['source_id']==r[field]))
          for r in draw_card.table('tables/matches.tsv') for field in ('il_source','ma_source')]
    indexed={z['source_id']:z['address'] for z in S}
    c.extend([(r['duty_passage'],indexed[r['duty_source']]) for r in timeline if r['duty_source']!='S37'])
    c += [('gene synthesis providers',indexed['S26']), ('9 October 2026',indexed['S3']),
          ('significant free tokens',indexed['S27']), ('Nick Beckstead Co-Founder',indexed['S7']),
          ('Kyle Scott (Treasurer)',indexed['S31']), ('December 2026',indexed['S1'])]
    for q, a in c:
        ok(norm(q) in text[a], 'not in the paper: ' + q[:70])
    ok(norm('words that stand in no paper at all') not in ''.join(text.values()), 'the control')
    print(len(c), 'passages looked up in', len(S), 'papers')
print(len(B), 'bills,', len(ai), 'on AI,', len({r['state'] for r in ai}), 'states,', len(law), 'laws')
for x in F[:30]:
    print('FAULT', x)
print('count: FAIL' if F else 'count: PASS')
sys.exit(1 if F else 0)
