"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved page and counts the names in all 17 transcripts again."""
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
THANK, TA, MO, CG, SAYS = 'credits thank the Tarbell Center', 'times Tarbell is named', 'times Moskovitz is named', 'times Coefficient Giving or Open Philanthropy is named', 'says who funds Tarbell'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$]', '', html.unescape(t).lower())


def check(args):
    E, M, A, G, S = [draw_card.table(n) for n in ('the_17_episodes', 'money_on_record', 'the_four_awards', 'the_two_grants', 'the_sentences')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    usd = lambda n: f'${int(n):,}'
    need((len(E), len(M), len(A), len(G), len(S)) == (17, 3, 4, 2, 33), 'a row is missing')
    thank = sum(r[THANK] == 'yes' for r in E)
    named = [r['episode'] for r in E if int(r[MO])+int(r[CG])]
    need((thank, named, {r[SAYS] for r in E}) == (16, ['Episode 10', 'Episode 16'], {'no'}), 'the episodes')
    cg, tot = int(M[0]['dollars']), sum(int(r['dollars']) for r in M)
    need(cg == sum(int(r['dollars awarded']) for r in A) == 22101930 and tot == 24666973, 'the money')
    both = [int(r['dollars']) for r in G]
    need(both == [480000, 250000] and sum(both) == 730000, 'the two grants')
    need(all(f"| {r['to whom']} | {usd(r['dollars'])} | {r['announced']} |" in page for r in G), 'a grant on the page')
    need(page.startswith("# NPR's AI podcast praised a billionaire who backs one of its funders\n") and len(alt) < 2000, 'headline or ALT')
    pic, body = page.split('](CARD.png)', 1)
    need(all(f"| [{r['episode']}]({r['address']}) | {r['day']} | {r['title']} | {r[THANK]} | {r[MO]} | {r[CG]} | {r[SAYS]} |" in body for r in E), 'an episode on the page')
    need(all(f"| {r['day']} | {usd(r['dollars awarded'])} | {r['title']} |" in body for r in A), 'an award on the page')
    need(all(f"| {r['who gave']} | {r['grants']} | {usd(r['dollars'])} |" in body for r in M), 'a funder on the page')
    need(all(r['its words'] in body for r in S), 'a passage is wrong below the picture')
    need(f'**{usd(cg)}** awarded' in body and f'Together {usd(tot)}, {100*cg/tot:.0f}%' in body and usd(tot) in limits and all(f'**{usd(x)}**' in body for x in both+[sum(both)]), 'a sum below the picture')
    need(all(x in alt and x in pic for x in (f'${cg/1e6:.1f} million', f'${tot/1e6:.1f} million', f'{thank} thank', '2 name', '0 say')) and all(usd(x) in alt for x in both+[sum(both)]), 'a number in the description')
    allq = flat(' '.join(r['its words'] for r in S))
    for text, n in ((alt, 'the description'), (body, 'the page')):
        for x in re.findall(r'"([^"]{12,})"', re.sub(r'\]\([^)]*\)', ']', text)):
            need(all(flat(z) in allq for z in x.split(' ... ')), n+' quotes what is in no table: '+x[:70])
    need(not re.search(r'\b(bought|bribed|secretly|hid|his charity|broke the rule)\b', page+limits+alt, re.I), 'a word that no page carries')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = lambda n: (args.papers/n).read_text(encoding='utf-8-sig', errors='replace')
        for r in S:
            need(flat(r['its words']) in flat(text(r['saved file'])), r['saved file']+': '+r['its words'][:60])
        need([x for x in re.findall(r'Episode (\d+) ·', text('mg_index.txt'))] == [str(i) for i in range(17, 0, -1)], 'the list of the transcripts')
        for r in E:
            t = text(r['saved file'])
            c = lambda p: len(re.findall(p, t, re.I))
            need((c('tarbell'), c('moskovitz'), c('coefficient giving|open philanthropy')) == (int(r[TA]), int(r[MO]), int(r[CG])), 'names in '+r['episode'])
            lines = [z for z in t.splitlines() if re.search('tarbell', z, re.I)]
            need(all('with generous support from the Tarbell Center for AI Journalism, the William and Flora Hewlett Foundation, and Emerson Collective.' in z for z in lines) and (r[THANK] == 'yes') == (len(lines) == 1), 'the credits of '+r['episode'])
            need(c(r'\bthe\b') > 100 and c('machine gods') > 0, 'control: '+r['episode'])
        t10 = text('mg_10.txt')
        need(0 < t10.find('see my full ethics disclosure') < t10.find('a very farsighted individual'), 'the disclosure of November 20 before the praise')
        t16 = text('mg_16.txt')
        need(0 < t16.find('So donate and get those perks now') < t16.find('You spent a long time at Coefficient Giving') < t16.find('with generous support from'), 'the order on December 16')
        need('a philanthropic funder and advisor' in text('coefficient_about.txt'), 'a grant-maker')
        need('in its Nasdaq debut on Thursday' in text('cnbc_ipo_nov19.txt'), 'the first day of trading')
        need(all('a grant of '+usd(x) in text('tarbell_oct5.txt') for x in both) and 'PUBLISHED: 2026-10-05' in text('tarbell_oct5.txt'), 'the announcement')
        need('Operating Costs and Tarbell Fellowship' in text('coefficient_giving_search_tarbell.json') and '"grant_amount": 999000' in text('coefficient_giving_search_tarbell.json') and '999000' not in text('tarbell_grants_public_table.tsv'), 'the award that is left out')
        need('Longview Philanthropy' in text('tarbell_about.txt'), 'Longview')
        with (args.papers/'tarbell_grants_public_table.tsv').open(encoding='utf-8', newline='') as f:
            G = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
        need(sum(int(r['dollars']) for r in G) == tot and sorted(int(r['dollars']) for r in G if r['funder'] == 'Coefficient Giving') == sorted(int(r['dollars awarded']) for r in A), 'the grants')
        raw = re.findall(r'"Tarbell Center for AI Journalism"\s*\],\s*"grant_amount": (\d+)', text('coefficient_giving_search_tarbell.json'))
        need(sorted(map(int, raw)) == sorted(int(r['dollars awarded']) for r in A), "the funder's list")
        col = text('nhpr_public_editor.txt')
        need(all(z not in col.lower() for z in ('tarbell', 'hewlett', 'emerson collective')) and all(x in col for x in ('Doppel', 'Mercury', '80,000 Hours', 'Lovable', 'Cloudflare')), 'the column')
        need(all(not re.search('tarbell|coefficient|moskovitz', text(n), re.I) for n in ('apple_ep10.txt', 'apple_ep16.txt', 'npr_org_episode10.txt')), 'the notes on Apple Podcasts and NPR')
        print(len(S), 'quotations found in their pages, 17 transcripts counted again.')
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
