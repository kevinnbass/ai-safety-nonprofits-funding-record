"""Check the sums, the odds, the first day, the quotations, the page, the papers and all image pixels."""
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


def equal(a, b, what):
    if a != b:
        raise ValueError(f'{what}: {str(a)[:160]} / {str(b)[:160]}')


def rows(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(args):
    S, O, F = rows('the_sums'), rows('the_odds'), rows('first_day')
    equal([int(r['dollars']) for r in S], [85000, 1000000000, 50000000], 'the sums')
    equal([int(r['number']) for r in O], [20, 5, 30], 'the odds')
    f = [int(r['dollars'].replace('$', '').replace(',', '')) for r in F]
    equal((f[0], sum(f)), (488340, 1478472), 'the first day')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# One seat in Congress: $50 million a year for AI safety.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000), (True, True), 'limits, alt')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        def read(f):
            s = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'(?s)<(script|style).*?</\1>', '', (args.papers/f).read_text(encoding='utf-8', errors='replace'))))
            return ' '.join(s.replace('*', '').replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"').split())
        blog, bet, dec = 'neyman_bores_20251020.html', 'lw_bet.txt', 'lw_giving_dec.html'
        for f, w in [(r['paper'], r['words']) for r in S+O]+[(blog, w) for w in (
                'Written in my personal capacity', 'influencing big spending bills on the margin, to direct more government money toward AI safety.', 'The billionaires have it covered.',
                "won't be as good as the marginal technical AI safety grants funded by members of this community, but would still be pretty good.",
                'While we are not currently in a political environment in which major AI safety legislation can pass, this could easily change, either because people become more scared of AI, or because we get a presidential administration that is more favorable to AI regulation (e.g. in 2029).',
                'Cabinet-level official: 4%', 'President: 0.2%', "you shouldn't trust my numbers very much", "I'm not making any claim like")]+[
                (bet, 'was dramatically larger (like, by more than a factor of 100) than the bridge-burning effect'), (dec, 'at a high level, I stand by those posts'), (dec, 'My new organization, Citizens for Safe AI, advises its members on political giving.'),
                ('bores_framework_described.html', 'It proposes funding the Center for AI Standards and Innovation within NIST'), ('bores_dividend_slashdot.html', 'government capacity to "govern AI safely and fund independent oversight," per the plan memo'), (dec, 'how large of an effect a newly elected Democratic AI safety champion would have on Congress'), ('gizmodo_jun.html', 'Bores lost the Democratic primary')]:
            equal(w in read(f), True, f+': '+w)
        post = read(blog)
        post = post[post.index('Written in my personal capacity'):post.index('Share this:')]
        equal((8400 < len(post.split()) < 8600, post.lower().count('government money'), post.lower().count('taxpayer')), (True, 1, 0), 'the words of the post')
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
    print('Three sums, three odds and the first day match.')
    print('Card, previews and manifest match.')
    print('count: PASS')


def rows_of(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, AttributeError) as exc:
        sys.exit('count: FAIL — '+str(exc))
