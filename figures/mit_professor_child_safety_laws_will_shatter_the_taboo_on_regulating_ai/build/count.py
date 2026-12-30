"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every passage in its saved document."""
import argparse
import csv
import hashlib
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'MIT professor: Child safety laws will "shatter the taboo" on regulating AI'
SAID = ['why', 'evil', 'first', 'test', 'place', 'drugs', 'fda_question', 'fda', 'again', 'again2', 'elevator_question', 'elevator']
FACTS = {'README.md': ('released on March 4, 2026', 'July 24, 2026', '| December 4, 2026 |', 'five kinds of harm to minors', 'It is a prediction.', 'has no test for overthrowing the government', "This page doesn't show how many others expect the same.", 'His institute published the', 'with a "maybe" before each test'),
         'LIMITS.md': ('He predicted it. Nobody measured it here.', 'for their own sake', 'nobody was counted here'),
         'ALT.txt': ('a prediction and two proposals', 'has no test for overthrowing the government', 'page 4', 'page 18', 'March 2026', 'Yeah, absolutely.')}


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9]', '', t.lower())


def words(t):
    """the second way: word by word, marks dropped, hyphens as spaces"""
    return ' '.join(re.findall(r"[a-z0-9']+", t.lower().replace('’', "'").replace('-', ' ')))


def check(args):
    S, P = draw_card.table('what_he_said'), draw_card.table('what_the_two_proposals_say')
    C = draw_card.table('what_the_declaration_says')
    text = {n: (ROOT/n).read_text(encoding='utf-8') for n in FACTS}
    need([r['key'] for r in S] == SAID and len(P) == 10 and len(C) == 4, 'a row is missing')
    page = text['README.md']
    need(page.startswith('# '+TITLE+'\n') and text['ALT.txt'].startswith('Title: '+TITLE+'.') and len(text['ALT.txt']) <= 1000, 'headline or ALT')
    for n, L in FACTS.items():
        for w in L:
            need(w in text[n], n+' has lost: '+w)
        need(not re.search(r'@|/(home|mnt)/', text[n]), n+': an address or a path')
    need(all(r['the words'] in page for r in S), 'a passage of the interview is wrong on the page')
    need(all(r['the words'] in page for r in P if r['key'] in ('child_test', 'child_suicide', 'child_state', 'threat_test', 'threat_internal', 'threat_control')), 'a passage of a proposal is wrong on the page')
    need(all(r['the words'] in page for r in C if r['key'] in ('control', 'chatbots')), 'a passage of the declaration is wrong on the page')
    known = [flat(r['the words']) for r in S+P+C]+[flat(TITLE)]
    for n, t in text.items():
        for quoted in re.findall(r'"([^"\n]+)"', t):
            need(quoted in ('…', "Let's", 'internal use', 'FDA for AI', 'maybe') or any(flat(quoted) in k for k in known), n+' quotes what is in no table: '+quoted[:60])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        read = {n: (args.papers/n).read_text(encoding='utf-8') for n in ('hearing_1.txt', 'hearing_2.txt', 'child_act.txt', 'threat_act.txt', 'episode_feed_row.tsv', 'tegmark_page.txt', 'declaration_page.txt', 'declaration.txt', 'child_act_page.txt', 'threat_act_page.txt')}
        for n in ('hearing_1.txt', 'hearing_2.txt'):
            for r in S:
                need(flat(r['the words']) in flat(read[n]), n+': '+r['the words'][:60])
                need(words(r['the words']).replace(' ', '') in words(read[n]).replace(' ', ''), n+', word by word: '+r['the words'][:60])
            need(flat('a chatbot was the first thing to') not in flat(read[n]), 'control')
        for r in P:
            pages = read[r['saved file']].split('\f')
            on = pages[int(r['page'])-1]
            need(flat(r['the words']) in flat(on), r['proposal']+', page '+r['page']+': '+r['the words'][:60])
            need(words(r['the words']) in words(re.sub(r'-\n', '-', on)), r['proposal']+', word by word, page '+r['page'])
        for r in C:
            need(words(r['the words']) in words(read['declaration.txt']), 'the declaration: '+r['the words'][:60])
        need('2026 Future of Life Institute' in read['declaration.txt'], 'the publisher of the declaration')
        need('Wed, 04 Mar 2026' in read['episode_feed_row.tsv'] and 'Founder and Chair' in read['tegmark_page.txt'], 'the day of release or the chair')
        need('24 July, 2026' in read['child_act_page.txt'] and '4 December, 2026' in read['threat_act_page.txt'], 'the days of the proposals')
        d = read['declaration_page.txt']
        need(re.search(r'Max Tegmark\n•\nFuture of Life Institute', d) and 'have signed' in d and d.index('Human Control Is Non-Negotiable') < d.index('Child Protection:'), 'the declaration')
        print(len(S), 'passages found in both transcripts,', len(P), 'on their pages of the proposals,', len(C), 'in the declaration.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page):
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
