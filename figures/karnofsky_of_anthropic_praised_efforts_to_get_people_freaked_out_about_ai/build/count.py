"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation and count in its saved document."""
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
TITLE = 'Anthropic\'s Karnofsky praised efforts to get people "freaked out about AI"'
START, END = 'I would default to personal fit. I often default', 'Rob Wiblin:'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def check(args):
    A, S, C, G = [draw_card.table(n) for n in ('the_whole_answer', 'the_sentences', 'the_chapters', 'the_grants')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(A), len(S), len(C), len(G)) == (15, 19, 6, 2), 'a row is missing')
    need([r['sentence'] for r in A] == [str(i) for i in range(1, 16)], 'the order of the answer')
    need(sum(r['the words'].count('freaked out') for r in A) == 2, 'the words "freaked out" in the answer')
    need(sum(int(r['dollars']) for r in G) == 9300000 and [r['dollars'] for r in G] == ['6600000', '2700000'], 'the grants')
    need('$9.3 million' in page and '$6.6 million' in page and '$2.7 million' in page, 'the grants on the page')
    need(page.startswith('# '+TITLE+'\n\n![') and alt.startswith('Title: '+TITLE+'.') and len(alt) <= 1000, 'headline, card or ALT')
    need(all(r['the words'] in page for r in A), 'a sentence of the answer is wrong on the page')
    need(all(r['the words'] in page for r in S if r['key'] not in ('recorded', 'published')), 'a passage is wrong on the page')
    said = [flat(r['the words']) for r in A+S]+[flat(r['chapter of the transcript']) for r in C]+[flat(r['purpose']) for r in G]
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words):
            need(any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
    for words in ('speaking for himself', 'exaggerate', 'paid for', 'Neither entry names the podcast', 'can differ from the recording', 'overrated'):
        need(words in limits, 'missing in the limits: '+words)
    need(all(w in page for w in ('I’m not sure the marginal impact of more public discourse is very high right now.', 'It doesn’t seem to have much effect.')), 'his doubt about talk is missing on the page')
    need('He gave no numbers' in alt and 'spoke for himself' in alt, 'the limits in the ALT')
    need('[What this page does not show](LIMITS.md)' in page and '## Check it\n' in page, 'the links of the page')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        raw = (args.papers/'226.txt').read_text(encoding='utf-8')
        a = raw.index(START)
        need(flat(raw[a:raw.index(END, a)]) == flat(' '.join(r['the words'] for r in A)), 'the answer is not whole')
        # the second way: the saved page itself, without its scripts and tags
        site = re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>', ' ', (args.papers/'226.html').read_text(encoding='utf-8', errors='replace'))
        site = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', site)))
        need(raw.count('freaked out') == site.count('freaked out') == 2, 'how often the words are said')
        text = {'226.txt': flat(site), 'v3.txt': flat((args.papers/'v3.txt').read_text(encoding='utf-8'))}
        for r in A:
            need(flat(r['the words']) in text['226.txt'], 'the answer: '+r['the words'][:60])
        for r in S:
            need(flat(r['the words']) in text[r['saved file']], r['key'])
        for r in C:
            need(flat(r['chapter of the transcript']+' ['+r['starts at']+']') in text['226.txt'], 'the chapter '+r['starts at'])
        for n, form in (('IRS-lines.txt', r'<BusinessNameLine1Txt>80000 HOURS LTD<.*?PurposeTxt>([^<]+)<.*?<Amt>(\d+)<'), ('paid.txt', r'80000 HOURS LTD\n\d+ GrantOrContributionPurposeTxt ([^\n]+)\n\d+ Amt (\d+)')):
            need(re.findall(form, (args.papers/n).read_text(), re.S) == [(r['purpose'], r['dollars']) for r in G], 'the grants in '+n)
        need(flat('Anthropic asked them to get people freaked out') not in text['226.txt'], 'control')
        print(len(A+S+C+G), 'passages, times and grants found in their documents.')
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
