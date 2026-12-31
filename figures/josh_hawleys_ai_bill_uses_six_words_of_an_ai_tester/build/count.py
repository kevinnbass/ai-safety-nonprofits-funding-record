"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every passage in its saved document."""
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
import draw_card__v2
ROOT = Path(__file__).resolve().parent.parent
TITLE = "Josh Hawley's 2025 AI bill uses six words of an AI tester."
SAME = 'hiding its true capabilities and objectives'
OWN = {'scheming', 'misalignment', 'To scheme'}  # words named, not passages


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%<>.]', '', html.unescape(t).lower()).replace('.', '')


def numbers(t):
    t = re.sub(r'(?s)```.*?```|\]\([^)]*\)', '', t)
    return set(re.findall(r'\$?\d[\d,]*(?:\.\d+)?%?', t))


def check(args):
    W, S, B, Z = [draw_card.table(n) for n in ('the_words', 'the_passages', 'the_bill_search', 'the_bill_steps')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT__v2.txt')]
    need((len(W), len(S), len(B)) == (12, 66, 12), 'a row is missing')
    need([sum(r['where it stands'] == s for r in W) for s in ('law', 'bill', 'neither')] == [3, 5, 4], 'where the words stand')
    q = {r['key']: r for r in S}
    need(len(q) == len(S), 'a key stands twice')
    need(len(SAME.split()) == 6 and all(SAME in q[k]['its words'] for k in ('scheming_def', 'scheming_bill')), 'the six words')
    said = [flat(r['its words']) for r in S+Z]
    need(len(Z) == 7 and not any(re.search('passed|public law', r['its words'], re.I) for r in Z), 'a bill has passed')
    need(all(f"| {r['bill']} | {r['by']} | {r['last step']} |" in page for r in Z), 'the last steps on the page')
    for r in W:
        need(any(flat(r['their words'].replace('…', '')) in x for x in said), 'a definition is in no passage: '+r['word'])
        need(r['address'] in {x['address'] for x in S}, 'an address: '+r['word'])
        for x in re.findall('“([^”]+)”', r['for you']):
            need(any(flat(x) in y for y in said), 'the right column quotes what is in no passage: '+x)
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE), 'headline or description')
    plain = lambda s: s.replace('“', '"').replace('”', '"').replace('’', "'")
    for r in W:
        need(plain(r['their words']) in page and plain(r['for you']) in page, 'the page lacks '+r['word'])
    for day, who, key, words, part in draw_card.OTHERS:
        need(flat(words) in flat(q[key]['its words']) and part in words and f'{day}, {who}: "{words}".' in alt, 'the list of passages: '+words)
        need(key == 'scheming_def' or SAME not in words, 'a later passage has the six words: '+who)
    for name, word, key, words in draw_card.DOES:
        need(flat(words) in flat(q[key]['its words']) and plain(word) in alt, 'what the bill does: '+name)
    need('$1,000,000' in q['fine']['its words'], 'the fine')
    for who, what, key in draw_card.LINE:
        need(re.search(r'10(\^|º|\\)26', q[key]['its words']) and plain(what) in alt, 'the number: '+who)
    need(f'{10**26:,}' in alt, 'the number written out')
    # what the outside reader found, so that it can't come back
    need(q['apollo_mission']['its words'].startswith('some of the most dangerous risks'), 'Apollo Research says "some of"')
    need('December 6, 2024, page 3]' in page, 'the page of the passage')
    need(all('10 to 20 percent' in q[k]['its words'] for k in ('doom_bill', 'doom_ban')) and 'into two bills' in page, 'two bills with the guess')
    need('$500 million a year' in page and '$500 million a year' in limits and '$500 million a year' in alt, 'the limit of the two state laws')
    for r in B:
        need(f"| {r['word']} | {r['bills that have it']} |" in page, 'the search on the page: '+r['word'])
        need((r['texts searched'], r['bills searched']) == ('797', '648') and '797 texts of 648 bills' in page, 'the number of bills')
    found = {r['word']: int(r['bills that have it']) for r in B}
    need(found[SAME] == 1 and found['scheming'] == 2 and found['to scheme, said of AI'] == 2 and found['artificial intelligence (control word)'] > 500, 'the search')
    for name, text in (('the page', page), ('the limits', limits), ('the description', alt)):
        for x in re.findall(r'"([^"]+)"', text.replace(TITLE, '')):
            need(x in OWN or any(flat(x.replace('…', '')) in y for y in said), name+' quotes what is in no table: '+x[:60])
        need(not re.search(r'\b(copied|drafted by|lied|bribed|bought|coordinated|front group)\b', text, re.I), name+' says too much')
    known = set().union(*(numbers(' '.join(r.values())) for r in W+S+B+Z)) | {'119', '6', '1', '2', '3', '4', '5', '7', '8', '12', '30', '2024', '2025', '2026', '2027', '2938', '9965', '5300', '9925', '5493', '4214', '4784', '8828', '53', '821', '823', '390', '430', '1000', '3.11', '26'}
    known = {x.strip(',') for x in known} | {'13', '2023', '10538', '9', '10', '50%', f'{10**26:,}', '$500'}
    for name, text in (('the page', page), ('the limits', limits), ('the description', alt)):
        for x in numbers(text):
            need(x.strip(',') in known, name+' has a number that is in no table: '+x)
    need(round(int(q['sa_sum']['its words'].replace('$', '').replace(',', ''))/1e9, 1) == 9.3, 'the $9.3 billion')
    need(all(x in page for x in ("The bill doesn't say who wrote the definition", 'None of the bills named here had passed by December 23, 2026', 'The bill names no company', "The bill's definition is wider", 'my reading', 'worked under a nonprofit when it published them', 'registered as a federal lobbyist')), 'a limit is missing')
    need(all(x in limits for x in ('It had a hearing and no vote', "The bill doesn't say. That Apollo Research drafted it is not shown", 'They are its first example', 'names nobody')), 'a limit is missing in LIMITS.md')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        src = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    need({r['saved file'] for r in S} <= {r['file'] for r in src}, 'a document is not among the sources')
    for r in src:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {}
        for n in {r['saved file'] for r in S}:
            t = (args.papers/n).read_text(encoding='utf-8', errors='replace')
            if n == 's8828.txt':
                t = re.sub(r'(?m)^\s*\d{1,2}  ', ' ', t)
            if n == 'bostrom_concept.txt':
                t = (args.papers/'bostrom_plain.txt').read_text(encoding='utf-8', errors='replace')
            text[n] = flat(t)
        for r in S:
            need(flat(r['its words']) in text[r['saved file']], r['saved file']+': '+r['its words'][:60])
        front = (args.papers/'scheming_paper_v1.txt').read_text(encoding='utf-8', errors='replace').split('\f')
        need(flat('We say an AI system is scheming if it covertly pursues misaligned goals, hiding its true capabilities') in flat(front[2]), 'not on page 3')
        need(all(flat(SAME) not in text[r['saved file']] for r in S if r['key'] in ('scheming_first', 'scheming_house', 'scheme_ban', 'apollo_again')), 'the exact six words stand elsewhere')
        record = (args.papers/'s2938_billstatus.xml').read_text(encoding='utf-8')
        steps = re.findall(r'(?s)<item>\s*<actionDate>([^<]+)</actionDate>(.*?)<text>([^<]+)</text>|<item>\s*<actionDate>([^<]+)</actionDate>\s*<text>([^<]+)</text>', record.split('<actions>')[1].split('</actions>')[0])
        need(sorted((x[0] or x[3], x[2] or x[4]) for x in steps if 'earing' in (x[2] or x[4])) == [('2026-09-30', q['hearing_record']['its words'])] and len(steps) == 3, 'the record of the bill')
        need(flat('misalignedgoals') not in text['s2938.txt'], 'the bill has misaligned goals')
        need(not any(x in text['s2938.txt'] for x in ('apollo',)), 'the bill names the company')
        print(len(S), 'passages found in their documents.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for n, im in [*draw_card.pictures(), *draw_card__v2.pictures()]:
        with Image.open(ROOT/n) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+n)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
    print('Cards, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL: '+str(exc))
