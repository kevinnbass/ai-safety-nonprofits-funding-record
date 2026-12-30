"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every passage in its saved page and counts the grades again."""
import argparse
import csv
import hashlib
import html
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'The man behind "AI 2027" already wrote a story about 2026'
GRADES = ('completely right', 'partly right or unclear', 'completely wrong')


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def check(args):
    Q, S, N, G, B = [draw_card.table(n) for n in ('the_passages', 'the_story_and_the_years', 'the_count', 'the_35_grades', 'the_bet')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    q = {r['key']: r for r in Q}
    need((len(Q), len(q), len(S), len(N), len(G), len(B)) == (56, 56, 9, 3, 35, 2), 'a row is missing')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE+'.'), 'headline or ALT')
    need([r['how it came out'] for r in S] == ['came', 'came', 'came', 'did not come', 'came', 'came', 'did not come', 'told in the story', 'open'], 'how the lines came out')
    said = [flat(r['the words']) for r in Q]
    # the count: the printed grades add up in every row, the sheet's grades are counted from the 35 rows
    k = list(N[0])
    printed = [0, 0, 0]
    for r in N:
        a, b = [int(r[x]) for x in k[2:5]], [int(r[x]) for x in k[5:8]]
        mine = [sum(g['chapter'] == r['chapter'] and g['grade in the sheet on Dec. 30, 2026'] == w for g in G) for w in GRADES]
        need(sum(a) == sum(b) == int(r['predictions']), 'the grades do not add up in '+r['chapter'])
        need(b == mine, 'the sheet, counted again, differs in '+r['chapter'])
        need(f'{a[0]} of {r["predictions"]}' in alt, 'the count in the description')
        need('| '+' | '.join(r[x] for x in k)+' |' in page, 'the count on the page')
        printed = [x+y for x, y in zip(printed, a)]
    need(sum(printed) == 35 and printed[0]*2 > 35 and sum(int(r[k[5]]) for r in N)*2 > 35, 'more than half of 35')
    need(all(r['what the reader graded'] for r in G), 'a grade without what was graded')
    need({r['who gets it']: r['dollars'] for r in B} == {'the authors of AI 2027': '800', 'Jan Kulveit': '100'}, 'the bet')
    for r in S:
        need(f"| {r['year']} | {r['what he wrote']} | {r['what came']} | {r['how it came out']} |" in page, 'a line of the story on the page')
        need(r['its passage'] in q, 'a line without its passage')
        for quoted in re.findall('“([^”]+)”', r['what he wrote']):
            need(all(flat(x) in flat(q[r['its passage']]['the words']) for x in quoted.split('...')), 'not his words: '+quoted)
        for key in r['passages behind it'].split(', '):
            need(key in q or (ROOT/'tables'/key).is_file(), 'nothing behind: '+r['what came'])
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words):
            if quoted not in ('AI 2027', 'What 2026 looks like'):
                need(any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
    for words, where in (('one of two endings', alt), ('There is no civil war in the story', page), ('That he predicted a civil war', limits), ('asked senators', page), ('asked senators', alt), ('above 70%', page), ('above 70%', alt), ('ten percent', page), ('ten percent', limits), ('something like 2029', alt), ('something like 2029', limits), ('names no opponent', limits), ('add up to 9 and 7', page), ('not in it', page), ('from his comment of December 2022', page), ('from his comment of December 2022', alt), ('from his comment of December 2022', limits)):
        need(words in where, 'missing: '+words)
    drawn = (ROOT/'build/draw_card.py').read_text(encoding='utf-8')
    for where in (alt, drawn):
        need('to slow the AI race. In a podcast he put the odds' in where, 'the odds are from the podcast, not from the talk to the senators')
    for where in (alt, drawn, page, limits):
        need('skeptic' not in where.lower(), 'Jan Kulveit stands without a label')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {n: flat((args.papers/n).read_text(encoding='utf-8-sig', errors='replace')) for n in {r['saved file'] for r in Q}}
        for r in Q:
            need(flat(r['the words']) in text[r['saved file']], r['saved file']+': '+r['the words'][:60])
        need(flat('The Internet is now one happy territory') not in text['what_2026_looks_like.txt'], 'the control was found')
        table = (args.papers/'spicer_grading_20250224.txt').read_text(encoding='utf-8')
        for r in N:
            need(f"| {r['chapter']} | {r[k[2]]} | {r[k[3]]} | {r[k[4]]} | {r['predictions']}" in table, 'the printed grades of '+r['chapter'])
        year, sheet = '', []
        with (args.papers/'spicer_sheet_as_of_20261230.csv').open(encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f):
                year = r['Year'] or year
                if r['Human correctness score'] and year in ('2022', '2023', '2024'):
                    sheet.append((year, ' '.join(r['Human prediction'].split()), GRADES[2-int(r['Human correctness score'])]))
        need([(a, c) for a, b, c in sheet] == [(r['chapter'], r['grade in the sheet on Dec. 30, 2026']) for r in G], 'the 35 grades')
        need(sum(not b for a, b, c in sheet) == 2, 'two rows of the sheet do not say what was graded')
        for (a, b, c), r in zip(sheet, G):
            need(b == r['what the reader graded'] if b else flat(r['what the reader graded']) in flat(table), 'what was graded: '+r['what the reader graded'][:60])
        print(len(Q), 'passages found in their pages, 35 grades counted again.')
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
