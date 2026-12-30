"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation and grade in its document and counts the copies again."""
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
TITLE = "Anthropic's website still uses a safety grade Claude has lost"
GRADES = [('Claude', 'Minimal', '2024-08-27'), ('OpenAI (no product named)', 'Moderate', 'no day given'), ('Claude, on the web and on phones', 'Moderate', '2026-03-25'),
          ('AI teacher assistants: MagicSchool, Khanmigo, Curipod, Gemini in Google Classroom', 'Moderate', '2025-08-06'), ('ChatGPT', 'High', '2025-10-23'),
          ('ChatGPT for Teens', 'Unacceptable', '2026-10-07'), ('Gemini', 'Low', '2024-08-27'), ('Gemini with Teen Protections', 'High', '2025-09-05'), ('Gemini Under 13', 'High', '2025-09-05'), ('Gemini K-12, for schools', 'High', '2026-01-09'),
          ('Perplexity', 'High', '2024-08-27'), ('Perplexity', 'Unacceptable', '2026-09-15')]
COPIES = [('2024-10-31', '3', 'no'), ('2025-10-08', '3', 'no'), ('2026-03-12', '7', 'no'), ('2026-04-15', '7', 'no'), ('2026-06-10', '7', 'yes'), ('2026-10-07', '7', 'yes'), ('2026-12-30', '7', 'yes')]


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def check(args):
    G, C, S = [draw_card.table(n) for n in ('the_grades', 'the_seven_copies', 'the_sentences')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need([(r['what was graded'], r['grade'], r['day']) for r in G] == GRADES, 'the grades')
    need([(r['day of the copy'], r['educators on the page'].split()[0], r['has the label Beneficial Deployments']) for r in C] == COPIES, 'the copies')
    need(all(r['has the minimal risk sentence'] == 'yes' and r['the story names a year for the grade'] == 'no' for r in C) and len(S) == 37, 'a row is wrong or missing')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE+'.') and len(alt) < 1300, 'headline or ALT')
    for r in G:
        need(f"| {r['what was graded']} | **{r['grade']}** | {r['day']} |" in page, 'a grade on the page')
        need(r['grade'].lower() in r['the words'].lower(), 'a grade and its words')
    for r in C:
        need(f"| [{r['day of the copy']}]({r['address']}) | yes | {r['educators on the page']} | {r['has the label Beneficial Deployments']} | no |" in page, 'a copy on the page')
    for w in ('Claude minimal, OpenAI moderate', 'Claude moderate', 'ChatGPT for Teens unacceptable', 'Gemini high', 'Perplexity unacceptable', 'all seven copies'):
        need(w in alt, 'the description lacks: '+w)
    drawn = (ROOT/'build/draw_card.py').read_text(encoding='utf-8')
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt), ('the card', drawn)):
        for bad in ('lied', 'false advertising', 'bought a grade', 'Grok'):
            need(bad not in words, name+' says: '+bad)
    said = [flat(r['the words']) for r in S+G]+[flat('Beneficial Deployments'), flat('our current testing approach')]
    for name, words in (('the page', page), ('the description', alt)):
        for line in words.split('\n'):
            # a quotation can hold quotation marks: every piece between two marks must be in the tables, or be our own words between two quotations
            parts = line.split('"')
            for i in range(1, len(parts), 2):
                if len(flat(parts[i])) > 12:
                    need(any(flat(parts[i]) in w for w in said), name+' quotes what is in no table: '+parts[i][:60])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        raw = {n: (args.papers/n).read_text(encoding='utf-8-sig', errors='replace') for n in {r['saved file'] for r in S+G+C}}
        text = {n: flat(t) for n, t in raw.items()}
        need('minimalrisk' in text['ms_20261230.txt'] and 'minimalrisk' not in text['claude.txt'], 'control: the word is on one page and not on the other')
        for r in S+G:
            need(flat(r['the words']) in text[r['saved file']], r['saved file']+': '+r['the words'][:60])
        pitch = next(flat(r['the words']) for r in S if r['key'] == 'pitch')
        for r in C:
            t = text[r['saved file']]
            need(t.count(pitch) == 1 and f"{r['educators on the page'].split()[0]}millioneducatorsactivelyusingtheplatform" in t, 'the copy of '+r['day of the copy'])
            story = raw[r['saved file']]
            story = story[story.index('MagicSchool transforms'):story.index('have access to these tools')]
            need(('Beneficial Deployments' in story) == (r['has the label Beneficial Deployments'] == 'yes') and not re.search(r'\b20\d\d\b', story), 'label or year, '+r['day of the copy'])
        need('minimalrisk' not in text['ms_qa_20261230.txt'] and 'commonsense' not in text['ms_qa_20261230.txt'], 'the newer story names the grade')
        print(len(S+G), 'quotations and grades and', len(C), 'copies found in their documents.')
    for link in re.findall(r'\]\((?!https?:|\.\./)([^)#]+)[^)]*\)', page+limits):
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
