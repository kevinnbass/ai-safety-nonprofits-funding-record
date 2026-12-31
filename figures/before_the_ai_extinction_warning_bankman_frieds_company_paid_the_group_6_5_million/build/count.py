"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation and sum in its saved paper and counts the 33 reports again."""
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
TITLE = "Before the AI extinction warning, Bankman-Fried's company paid the group $6.5M"
C = 'Center for AI Safety'
NAMES = {'times FTX or Bankman-Fried': ('ftx', 'bankman', 'sbf', 'alameda'),
         'times Moskovitz, Tuna or their donor groups': ('moskovi', 'moscovi', 'cari tuna', 'good ventures', 'open phil', 'openphil', 'coefficient giving'),
         'times Tallinn': ('tallin', 'jaan')}


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def plain(t):
    return re.sub(r'[\W_]+', ' ', html.unescape(t).lower())


def check(args):
    S, B, N, Y, A = [draw_card.table(n) for n in ('the_sentences', 'the_three_backers', 'thirty_three_reports', 'the_payments', 'the_awards')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(S), len(B), len(N), len(Y), len(A)) == (27, 3, 33, 13, 4), 'a row is missing')

    def total(a, b):
        return sum(int(r['dollars']) for r in Y if r['from'] == a and r['to'] == b)
    sums = [total('FTX', C), total('Good Ventures', C), total('Jaan Tallinn', C)]
    need(sums == [6500000, 9185729, 1350000] and total('Jaan Tallinn', C+' Action Fund') == 3221000 and total('OpenAI’s nonprofit', C) == 333333, 'the payments')
    early = [r for r in A if r['day of the award'] < '2023-05-30']
    need([int(r['dollars awarded']) for r in early] == [5160000, 1433000, 4025729] and early == [r for r in A if r['decided before the warning'] == 'yes'], 'the awards')
    need([r['on the website before the warning'] for r in A] == ['yes' if r['day on the donor’s website, by its list'] < '2023-05-30' else 'no' for r in A], 'the days on the website')
    need([int(r['dollars paid to the center']) for r in B] == sums, 'the backers and the payments')
    need(all(int(r[c]) == 0 for r in N for c in NAMES) and all(int(r['times "extinction"']) > 0 for r in N), 'a name in a report')
    need(sum(int(r['times "co-founder of Skype"']) > 0 for r in N) == 3, 'the co-founder of Skype')
    need([r['number'] for r in N if r['names the center'] == 'no'] == ['5', '11', '12', '25', '31', '32'], 'who names the group')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE+'.') and len(alt) < 1150, 'headline or ALT')
    for r in B:
        need(f"| {r['who']}, {r['known for']} |" in page and r['label'] in page, 'a backer on the page')
    for v in ('$5,160,000', '$4,025,729', '$9,185,729', '$1,350,000', '$3,221,000', '$6,658,500', '$5,259,802', '$10,618,729', '$1,433,000', '$1,866,559', '$333,333'):
        need(v in page, 'missing on the page: '+v)
    known = {int(r['dollars']) for r in Y} | {int(r['dollars awarded']) for r in A} | set(sums) | {sum(int(r['dollars awarded']) for r in early), 3221000, 6658500, 5259802, 15594432}
    for words in (page, limits, alt):
        for v in re.findall(r'\$(\d+(?:,\d{3})+)', words):
            need(int(v.replace(',', '')) in known, 'a sum that is in no table: $'+v)
    said = [flat(r['the words']) for r in S]
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words):
            need(quoted in ('co-founder of Skype', 'fund', 'grant', 'invest', 'Research to ensure AI Safety') or any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
    need(all(r['the words'] in page for r in S if r['key'] in ('sentence', 'ftx_paid', 'independent', 'april_2023', 'against_anthropic', 'deal', 'grant_sum', 'grant_month', 'politico_stake', 'reserve')), 'a passage is wrong on the page')
    for words, where in (('at least $6.5 million', alt), ('$10.6 million', alt), ('$333,333', alt), ('27 name the group', alt), ('27 name the group', page), ('says that a donor asked for the sentence', alt), ('Nothing here says so. The FTX money', limits), ('VentureBeat', page), ('no day', limits), ('the first eight days', page), ('two_anthropic_investors_backed', page)):
        need(words in where, 'missing: '+words)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {n: (args.papers/n).read_text(encoding='utf-8-sig', errors='replace') for n in {r['saved file'] for r in S+Y} | {'award_list.txt'}}
        for r in S:
            need(flat(r['the words']) in flat(text[r['saved file']]), r['saved file']+': '+r['the words'][:60])
        for r in Y:
            v, where = int(r['dollars']), text[r['saved file']]
            need(('$6.5 million' if r['from'] == 'FTX' else f'{v}' if r['from'] in ('Good Ventures', 'OpenAI’s nonprofit') else f'{v:,}') in where and (r['day'] if r['from'] == 'Jaan Tallinn' else '2022' if r['from'] == 'FTX' else '2023-12-31' if r['from'] == 'OpenAI’s nonprofit' else '2023-06-30') in where, 'a payment: '+r['day'])
        for r in A:
            need(f"{r['dollars awarded']} | {r['day of the award']} | {r['day on the donor’s website, by its list']}" in text['award_list.txt'], 'an award: '+r['day of the award'])
        need('Research to ensure AI Safety' in text['tax_returns_payers.txt'], 'what OpenAI paid for')
        for n, v in (('center_return_2022.xml', '6658500'), ('center_return_2022.xml', '<TaxPeriodBeginDt>2022-04-13'), ('center_return_2023.xml', '5259802'), ('center_return_2023.xml', '<CYContributionsGrantsAmt>15594432')):
            need(v in (args.papers/n).read_text(), n)
        hits = control = 0
        for r in N:
            t = ' '+plain((args.papers/'reports'/r['saved file']).read_text(encoding='utf-8', errors='replace'))
            for c, words in NAMES.items():
                hits += sum(t.count(' '+x) for x in words)
            need(('co founder of skype' in t) == (int(r['times "co-founder of Skype"']) > 0), 'Skype in '+r['saved file'])
            named = ('center for ai safety', 'center for a i safety', 'centre for ai safety', 'center for artificial intelligence safety', 'centre for artificial intelligence safety', ' cais ')
            need(('no' if not any(x in t for x in named+('safe ai released',)) else 'yes' if any(x in t for x in named) else 'as safe.ai, its website') == r['names the center'], 'the group in '+r['saved file'])
            need(not any(x in t for x in (' donor', ' donat', 'philanthrop')), 'a donor in '+r['saved file'])
            control += 'extinction' in t
        other = ' '+plain((args.papers/'cointelegraph_20231026.txt').read_text())+' '+plain((args.papers/'anthropic_20210528.txt').read_text())
        need(all(any(' '+x in other for x in w) for w in NAMES.values()), 'the control finds no name')
        need((hits, control) == (0, 33), f'the reports counted again: {hits}, {control}')
        print(len(S+Y+A), 'quotations, payments and awards found in their papers; 33 reports counted again, 0 names, control found.')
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
