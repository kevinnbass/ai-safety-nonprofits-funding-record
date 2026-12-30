"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved paper and adds up awards and payments again."""
import argparse
import collections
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
TITLE = 'AI safety claims a "major impact" on "approximately all" big AI policy.'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$]', '', html.unescape(t).replace('\ufb01', 'fi').lower())


def check(args):
    R, A, Q, M = [draw_card.table(n) for n in ('who_claims_a_part_in_14_acts', 'ai_awards_added_up_day_by_day', 'the_donor_on_its_own_impact', 'what_the_donor_had_paid')]
    acts = {r['act'] for r in R}
    need((len(R), len(acts), len({r['who claims a part'] for r in R})) == (26, 14, 11), '14 acts, 11 claimants, 26 rows')
    need(collections.Counter(r['had this donor paid it before'] for r in R) == {'yes': 6, 'its sister charity': 2, 'none found': 16, 'works at this donor': 1, 'not counted': 1}, 'the marks')
    need(len({r['act'] for r in R if r['had this donor paid it before'] == 'yes'}) == 6, 'six acts')
    need({r['act'] for r in R if r['on the list before the search'] == 'no'} == {'CHIPS Act', 'AI Action Plan', 'Trump’s AI security order'}, 'the list before the search')
    for r in R:
        need(flat(r['its words on the card']).removeprefix('the') in flat(r['the passage']), 'words on the card: '+r['its words on the card'])
        g = 'Center for AI Safety' if r['who claims a part'] == 'Center for AI Safety Action Fund' else r['who claims a part']
        to = r['paid by the end of the tax year'].removeprefix('by ')
        need(to < r['day'], 'paid before the act: '+r['act'])
        need(int(r['dollars paid before']) == sum(int(m['dollars paid']) for m in M if m['group'] == g and m['tax year to'] <= to), 'payments: '+g)
    need(sum(r['had this donor paid it before'] == 'yes' and r['on the list before the search'] == 'yes' for r in R) == 3, 'three acts of the first eleven')
    rand = draw_card.table('rand_awards_before_the_order')
    need([sum(int(x['dollars awarded']) for x in rand if w in x['area on the donor’s list']) for w in ('Transformative AI', 'Biosecurity')] == [16030751, 16500000], 'awards to RAND')
    s, day = 0, ''
    for a in A:
        s += int(a['dollars'])
        need(s == int(a['all AI awards up to here']) and a['day of the award'] >= day, 'running sum at '+a['number on the donor’s list'])
        day = a['day of the award']
    need((len(A), s, day) == (640, 1170554275, '2026-11-12'), 'all awards')
    need([q['day'] for q in Q] == ['2017-03-14', '2024-03-27', '2025-03-06', '2026-08-17'], 'the days, the talk on the day of its recording')
    for q in Q:
        need(int(q['AI awards by that day']) == sum(int(a['dollars']) for a in A if a['day of the award'] <= q['day']), 'awards by '+q['day'])
        need(flat(q['words on the card']) in flat(q['the whole sentence']), 'words of '+q['day'])
    page, limits = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')]
    need(page.startswith('# '+TITLE+'\n') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
    need(all(r['the passage'] in page and r['address'] in page for r in R) and all(q['the whole sentence'] in page for q in Q), 'passages on the page')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        listed = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in listed:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        n, text = 0, {}

        def find(f, words):
            if f not in text:
                text[f] = flat((args.papers/f).read_text(encoding='utf-8', errors='replace'))
                if f == 'lawai_2025.txt':  # two printed columns run into each other
                    text[f] = text[f].replace(flat('becoming the inform California policy going forward.'), 'becomingthe').replace('injunemoreeffectively', '').replace(flat('in June, which should more effectively June, we found'), 'injunewefound')
            need(flat(words) in text[f] and flat(words)+'zz' not in text[f], f+': '+words[:60])
            return 1
        for r in R:
            n += find(r['saved file'], r['the passage'])
        for q in Q:
            n += find(q['saved file'], q['the whole sentence'])
        for f, w in (('talk_20261029.txt', 'This episode was recorded on August 16 and 17, 2026.'), ('talk_20261029.txt', 'Published October 29, 2026'),
                     ('talk_20261029.txt', 'I totally disagree'), ('talk_20261029.txt', 'various bits of progress were rescinded'),
                     ('whitehouse_20250120.txt', 'Executive Order 14110 of October 30, 2023'), ('senate_vote_363.txt', 'July 1, 2025'),
                     ('trump_order_20260602.txt', 'design a voluntary framework with AI developers'), ('trump_order_20260602.txt', 'authorize the creation of a mandatory governmental licensing'),
                     ('s6088_enrolled.txt', 'ping-based location verification through a trusted landmark server'), ('cset_annual_2023.txt', 'CSET pivoted to helping understand'),
                     ('secure_ai_project_about.txt', 'Thanks in part to our work and the work of many others'), ('rand_politico_reprint.txt', 'a recording of an internal RAND meeting obtained by POLITICO'),
                     ('talk_20261029.txt', 'I think the child safety coalition was more important than the AI safety coalition in that battle.'),
                     ('talk_20261029.txt', 'I should note that CG is one of 80K’s biggest funders — so conflict of interest flag.'),
                     ('talk_20261029.txt', 'If you just ask AI, “What are the 10 most important things that have happened in government policy related to AI?,” I think approximately all of them'),
                     ('resigned_20240612.txt', 'I’ve never held any Anthropic equity'), ('resigned_20240612.txt', 'On May 28th, I resigned from the Anthropic Board of Directors'),
                     ('rand_own_page.txt', 'were consistent with recommendations about AI safety and governance discussed in RAND congressional testimony'),
                     ('jacobs_nuclear.txt', 'my amendment'), ('anthropic_20210528.txt', 'Dustin Moskovitz')):
            n += find(f, w)
        before = (args.papers/'order_of_the_search.txt').read_text(encoding='utf-8')
        need('CHIPS Act' not in before and all(w in before for w in ('chip rules of October 2022', 'executive order', 'AI Safety Institute', 'SB 1047', 'SB 53', 'RAISE', 'SB 315', 'ban on state AI laws', 'TAKE IT DOWN', 'S. 6088', 'defense bills')), 'eleven acts on the list')
        need([tuple(x.values()) for x in rand] == [tuple(x.split('\t')) for x in (args.papers/'rand_awards_before_the_order.tsv').read_text(encoding='utf-8').splitlines()[1:]], 'awards to RAND, row by row')
        votes = re.sub(r'\s+', ' ', (args.papers/'senate_vote_363.txt').read_text(encoding='utf-8'))
        need(re.search(r'YEAs ?99 ?NAYs ?1\b', votes) and '2814' in votes, 'the vote, 99 to 1')
        with (args.papers/'ai_awards_640_rows.tsv').open(encoding='utf-8', newline='') as f:
            W = {(r['record'], r['dated'], r['dollars'], r['grantee']) for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)}
        need(W == {(a['number on the donor’s list'], a['day of the award'], a['dollars'], a['receiver']) for a in A}, 'the awards, row by row')
        raw = collections.Counter(x for x in (args.papers/'donor_tax_return_rows.psv').read_text(encoding='utf-8').splitlines())
        mine = collections.Counter('|'.join((m['receiver on the tax return'], m['tax year to'], 'PF-paid', 'f', m['dollars paid'], m['purpose as printed'], m['return, IRS object id'])) for m in M)
        for row, k in mine.items():  # two equal payments in one year stand twice
            need(raw[row] == k, 'payment not in the returns: '+row)
        print(n, 'quotations found in their papers, 640 awards and', len(M), 'payments matched.')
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
