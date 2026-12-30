"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved paper and reads the sign-up form again out of the page code."""
import argparse
import csv
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
WANT = [('Zip Code', 'yes'), ('What kind of work do you do?', 'no'), ('What draws you to this conversation?', 'no'), ('Receive future coalition updates?', 'no')]
SHOW = 'the words, as the show prints them'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9]', '', html.unescape(t).lower())


def check(args):
    I, C, F, A = [draw_card.table(n) for n in ('the_invitation', 'the_show_chapter', 'the_sign_up_form', 'what_speaks_against')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(I), len(C), len(F), len(A)) == (13, 6, 4, 7), 'a row is missing')
    body = page.split('](CARD.png)', 1)[1]
    title = 'AI-safety group\'s CEO on worried people: "get them into the system"'
    need(page.startswith('# '+title+'\n') and alt.startswith('Title: '+title) and len(alt) < 1300, 'headline or ALT')
    form = [(r['the question'], r['required']) for r in F]
    need(form == WANT and {r['saved on'] for r in F} == {'Dec. 29, 2026'}, 'the form in the table')
    need(all(f"| {r['the question']} | {r['required']} | {r['kind of field in the page code']} |" in body for r in F), 'the form on the page')
    need('as saved on Dec. 29, 2026, after the call' in body and 'December 29, 2026' in limits, 'the day of the form')
    need(all(x in alt for x in ('Zip Code, required;', '"Receive future coalition updates?", not required')) and all(q in alt for q, _ in form), 'the form in ALT')
    need({r['who speaks'] for r in C} == {'Brendan Steinhauser', 'Liron Shapira, host'}, 'a speaker of the chapter')
    need(all(r['its words'] in body for r in A+I[:5]), 'a passage is wrong on the page')
    need(all(C[i][SHOW] in body for i in (2, 3, 4, 5)), 'a turn of the show is wrong on the page')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {r['saved file']: flat((args.papers/r['saved file']).read_text(encoding='utf-8')) for r in I+C+A if r['saved file'].endswith('.txt')}
        code = {f: flat((args.papers/f.replace('.txt', '.html')).read_text(encoding='utf-8')) for f in text}
        text['blackburn.senate.gov.html'] = flat(re.sub(r'<[^>]+>', ' ', (args.papers/'blackburn.senate.gov.html').read_text(encoding='utf-8')))
        for r in I+C+A:
            q = flat(r.get('its words') or r[SHOW])
            need(q in text[r['saved file']] and q+'zz' not in text[r['saved file']], r['saved file']+': '+q[:60])
        need('getthemintothesystem' in code['doomdebates_steinhauser.txt'], 'the sentence in the page code')
        need('copyrightprotectionsanddigitalcloning' in code['luma_creatives.txt'], 'the invitation in the page code')
        need('sep17' in code['luma_creatives.txt'] or '20260917t' in code['luma_creatives.txt'], 'the day of the call')
        raw = (args.papers/'luma_creatives.html').read_text(encoding='utf-8')
        event = json.loads(raw.split('<script id="__NEXT_DATA__" type="application/json"', 1)[1].split('>', 1)[1].split('</script>', 1)[0])

        def find(x, key):
            if isinstance(x, dict):
                return ([x[key]] if key in x else [])+[z for v in x.values() for z in find(v, key)]
            return [z for v in x for z in find(v, key)] if isinstance(x, list) else []
        got = find(event, 'registration_questions')
        need(len(got) == 1 and [(z['label'], 'yes' if z['required'] else 'no') for z in got[0]] == form, 'the form, read from the page code')
        need([{'text': 'text', 'agree-check': 'box to tick'}[z['question_type']] for z in got[0]] == [r['kind of field in the page code'] for r in F], 'the fields')
        need(find(event, 'name_requirement') == ['full-name'], 'the full name')
        need('nov032026' in text['doomdebates_steinhauser.txt'], 'the day of the show')
        t = (args.papers/'doomdebates_steinhauser.txt').read_text(encoding='utf-8')
        ch = t.split('Data Center Protests and Movement Building\nLiron', 1)[1].split('\nTalking to People About AI Risk\n', 1)[0]
        need(ch.count('\nBrendan 01:') == 3 and all(flat(r[SHOW]) in flat(ch) for r in C), 'the chapter')
        print(len(I+C+A), 'passages found in their papers, the form read again.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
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
