"""Check the table, the page, the card and all pixels. --papers FOLDER looks up every passage in the transcripts."""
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
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'He warns AI could end in hell. He invests in AI stocks.'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    """only letters and digits; without uh and um, without a word said twice in a row; the first transcript writes Paws for Pause"""
    t = re.sub(r'\bpaws ai\b|\bpause ?ai\b', 'pauseai', t.lower().replace('’', "'"))
    out = []
    for w in re.findall(r"[a-z0-9']+", t.replace('non-profit', 'nonprofit').replace('non profit', 'nonprofit')):
        if w not in ('uh', 'um') and (not out or out[-1] != w):
            out.append(w)
    return ''.join(out).replace("'", '')


def hearings(folder):
    """the two transcripts of each show; the first ones carry a speaker's mark before every line"""
    got = {}
    for show, name, mark in (('Doom Debates', 'doom_debates', r'\[SPEAKER_\d+\] '), ('The 1600', 'the_1600', r'[A-Z]: ')):
        first = (folder/(name+'_first_hearing.tsv')).read_text(encoding='utf-8')
        first = ' '.join(re.sub('^"?'+mark, '', x.split('\t', 1)[-1]) for x in first.splitlines())
        got[show] = loose(first), loose((folder/(name+'_second_hearing.txt')).read_text(encoding='utf-8'))
    return got


def loose(t):
    """for the machine hearings only: also without the fillers that the show's own transcript leaves out"""
    return flat(re.sub(r"\b(like|so|right)\b", ' ', re.sub(r'\b(uh|um)\b', ' ', t.lower())))


def published(folder, name):
    """the page of an episode as plain words, with the transcript that the show prints there"""
    t = re.sub(r'<(script|style).*?</\1>', ' ', (folder/name).read_text(encoding='utf-8', errors='replace'), flags=re.S)
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'</(p|h\d|div)>', ' ', t))).split())


def check(args):
    import draw_card
    S = draw_card.table('the_exchange')
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(len(S) == 26 and len({r['key'] for r in S}) == 26, 'a row is missing')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE) and len(alt) <= 1000, 'headline or ALT')
    for r in S:
        need(r['the words'] in page and r['minute'] in page, 'a passage is wrong on the page: '+r['key'])
    said = [flat(r['the words']) for r in S]
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt), ('the card', ' '.join('"'+q+'"' for q in draw_card.QUOTED))):
        for quoted in re.findall(r'"([^"]+)"', words):
            need(any(flat(quoted) in w for w in said) or quoted == 'If Anyone Builds It, Everyone Dies', name+' quotes what is not in the table: '+quoted[:60])
    for q in draw_card.QUOTED:
        need(any(flat(q) in flat(r['the words']) and r['in the transcript that the show publishes'] == 'yes' for r in S), 'the card quotes what the show does not print: '+q)
    for words in ('half in jest', 'no company', 'hold today', 'insincere', '50%'):
        need(words in limits, 'missing in the limits: '+words)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        T = hearings(args.papers)
        prints = {'2026-06-30': published(args.papers, 'holly-elmore-exposes-ai-doom-enablers.html'), '2026-02-10': published(args.papers, 'benthams-bulldog-ai-doom-debate.html')}
        need('I even invest in AI stocks like Nvidia' not in prints['2026-06-30'], 'control')
        for r in S:
            found = sum(loose(r['the words']) in t for t in T[r['show']]) if r['day'] != '2026-02-10' else 0
            need(found == {'none': 0, 'one': 1, 'two': 2}[r['found by how many machine hearings']], f"{r['key']}: found by {found}")
            if r['in the transcript that the show publishes'] == 'yes':
                need(r['the words'] in prints[r['day']], r['key']+': not in the transcript of the show')
        need(not any(loose('I even invest in AI stocks like Nvidia') in t for t in T['Doom Debates']), 'control')
        book = (args.papers/'book.html').read_text(encoding='utf-8', errors='replace')
        need('<title>If Anyone Builds It, Everyone Dies</title>' in book and 'content="Nate Soares"' in book, 'the book')
        n = {k: sum(r['found by how many machine hearings'] == k for r in S) for k in ('two', 'one', 'none')}
        yes = sum(r['in the transcript that the show publishes'] == 'yes' for r in S)
        print(f"{yes} passages word for word in the show's own transcript; machine hearings: {n['two']} in both, {n['one']} in one, {n['none']} not heard.")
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
