"""Check the two stories, the grant, the awards, the page, the papers and all image pixels."""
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
NEVER = ('Resolution', 'Sequent', 'Coefficient', 'Open Philanthropy', 'Moskovitz', 'Tarbell', '160')


def equal(a, b, what):
    if a != b:
        raise ValueError(f'{what}: {str(a)[:160]} / {str(b)[:160]}')


def rows(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(args):
    five, two, days, awards = [rows(ROOT/'tables'/(n+'.tsv')) for n in ('who_told_you_what', 'the_two_reporters', 'the_days', 'awards_to_the_tarbell_center')]
    money = 'names the $160 million or its donor'
    equal((len(five), len(two), len(days)), (5, 2, 7), 'rows')
    equal([r[money] for r in five], ['no']*5, 'the money')
    equal((len(awards), sum(int(r['dollars']) for r in awards), max(int(r['dollars']) for r in awards)), (4, 22101930, 16810000), 'awards')
    equal(sum(int(r['dollars']) for r in awards if r['day'] > '2025-02-28'), 21285930, 'awards after February 2025')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# NBC and TIME ran the 50% doom warning, not the $160 million.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000), (True, True), 'limits, alt')
    for r in rows(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        flat = lambda s: ' '.join(html.unescape(s).replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"').split())
        read = lambda f: flat((args.papers/f).read_text(encoding='utf-8', errors='replace'))
        for f in ('nbc_in_aols_copy_20260910.txt', 'time_20260915.txt'):
            text = read(f)
            equal([w for w in NEVER if w in text], [], f+': words that are not there')
            equal('Irving' in text, True, f+': control')
        for f, w in (('nbc_in_aols_copy_20260910.txt', "Geoffrey Irving, who was the chief scientist at the United Kingdom's AI Security Institute and served stints at Google and OpenAI"), ('nbc_in_aols_copy_20260910.txt', 'This article was originally published on NBCNews.com'),
                     ('time_20260915.txt', 'a former senior alignment researcher at OpenAI and DeepMind and former chief scientist of the U.K. AI Security Institute'), ('time_20260915.txt', 'Irving estimates AI poses a 50% chance of human extinction in the coming decade.'),
                     ('time_20260915.txt', '(Salesforce, where TIME owner Marc Benioff is CEO, is an investor in Anthropic and Cohere. TIME has a licensing and technology agreement with OpenAI.)'),
                     ('irving_x_20260910.txt', 'I think we have a ~50% chance of all dying as a result of superintelligence, mostly due to actions in the next few to 10 years.'), ('brit_brief_20260910.txt', "a few years ago converged on '10-90%, but I don't feel calibrated within that range'"),
                     ('irving_bluesky_june_july_2026.txt', 'Resolution has a $160M grant from Coefficient Giving: $108M unconditional, with a further $52M conditional on hiring and compute needs.'), ('grant_20260707.txt', 'Coefficient Giving will be our sole funder to start'),
                     ('donor_20260909.txt', 'we recently approved $160 million for Resolution, our largest ever AI safety grant, to support a new organization led by Geoffrey Irving'), ('moskovitz_team_page.txt', "he and Cari are Coefficient Giving's main funders"),
                     ('tarbell_about.txt', 'Our donors have no editorial control over the work of Tarbell, our fellows, or our grantees.'), ('tarbell_fellowship.txt', 'covering artificial intelligence for nine months'), ('hours_20260917.txt', "Disclosure: Coefficient Giving is 80,000 Hours's largest donor, though we haven't received funding directly from Max's team."),
                     ('hours_20260917.txt', 'This episode was recorded on August 18, 2026.'), ('reuters_20260929.txt', 'co-founder and chief scientist at AI nonprofit Resolution'), ('openai_credits_20260831.txt', '$10M in API credits'), ('vox_20261027.txt', 'Future Perfect is funded in part by the BEMC Foundation, whose major funder was also an early investor in Anthropic')):
            equal(w in read(f), True, f+': '+w)
        for r in five:
            f = next(x['file'] for x in rows(ROOT/'sources.tsv') if x['address'] == r['address'])
            text = read(f)
            equal([('50% chance' in text), 'Resolution' in text, bool(re.search(r'\$160|Coefficient', text))], [r[k] == 'yes' for k in ('has the 50 percent', 'names the new group Resolution', money)], r['report'])
        listed = {(int(x['dollars'])) for x in awards}
        text = (args.papers/'new_list_20261223.tsv').read_text(encoding='utf-8', errors='replace').replace(',', '')
        equal([x for x in listed if str(x) not in text], [], 'awards in the list')
        print('Papers match.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        equal((ROOT/link).is_file(), True, 'local link '+link)
    import draw_card
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            equal(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, True, 'image '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, f = line.split('  ', 1)
        equal(digest(ROOT/f), h, f)
    print('Two stories, five reports, $160 million in none of them.')
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, AttributeError, StopIteration) as exc:
        sys.exit('count: FAIL — '+str(exc))
