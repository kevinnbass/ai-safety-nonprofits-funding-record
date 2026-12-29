"""What the investors whom Anthropic named in 2021 gave for media, out of the papers.  python3 -IB data/count_media.py FOLDER"""
import csv
import html
import re
import sys
import xml.etree.ElementTree as E
from pathlib import Path


def lines(p):
    """every grant line of a tax return: (name, dollars, purpose)"""
    r = E.parse(p).getroot()
    for g in r.iter():
        if g.tag.split('}')[-1] not in ('GrantOrContributionPdDurYrGrp', 'RecipientTable'):
            continue
        v = {x.tag.split('}')[-1]: (x.text or '').strip() for x in g.iter()}
        name = ' '.join(v.get(k, '') for k in ('BusinessNameLine1Txt', 'BusinessNameLine2Txt')).strip()
        yield name, int(float(v.get('Amt') or v.get('CashGrantAmt') or 0)), v.get('GrantOrContributionPurposeTxt') or v.get('PurposeOfGrantTxt') or ''


def head(p):
    t = Path(p).read_text(encoding='utf-8', errors='replace')
    f = lambda k: (re.findall(rf'<{k}>([^<]*)', t) or [''])[0]
    return f('TaxPeriodEndDt'), f('ReturnTypeCd'), bool(re.search(r'<AmendedReturnInd>X', t))


def returns(folder):
    out = []
    for p in sorted(Path(folder).glob('bemc_*.xml')) + sorted(Path(folder).glob('schmidt_family_*.xml')):
        end, kind, amended = head(p)
        for n, d, w in lines(p):
            if re.search(r'VOX|GRIST|NATIONAL PUBLIC RADIO|KQED', n.upper()):
                out.append((p.name, end, amended, n, d, w))
    return out


def tables(folder):
    F = Path(folder)
    R = [r for r in returns(F) if not r[2] and 'KQED' not in r[3].upper()]  # the amended return for 2021 has the same sum and counts once
    paid = [('James McClave' if r[0].startswith('bemc') else 'Eric Schmidt', 'BEMC Foundation' if r[0].startswith('bemc') else 'Schmidt Family Foundation', {'V': "Vox Media, Future Perfect", 'G': 'Grist', 'N': 'National Public Radio'}[r[3][0].upper()], r[1][:4], f'${r[4]:,}', 'paid, tax return ' + re.sub(r'\D', '', r[0])) for r in R]
    cg = []
    for r in csv.DictReader(open(F / 'funder_list_2026-12-23.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        if r['grantee'] in ('Tarbell Center for AI Journalism', 'ChinaTalk'):
            cg.append((r['dated'], ('Dustin Moskovitz', 'Coefficient Giving', r['grantee'], r['dated'][:4], f"${int(float(r['dollars'])):,}", 'awarded, list of December 23, 2026')))
    cg = [x for _, x in sorted(cg)]
    sff = []
    for y, want in ((2024, 520000), (2025, 783000), (2026, 807000)):
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', (F / f'sff_{y}_recommendations.html').read_text(encoding='utf-8', errors='replace'))))
        m = re.search(r'Jaan Tallinn Tarbell (?:Fellowship|Center for AI Journalism)((?: (?:Main: |Freedom: |Fairness: |Mean: )?\$[\d,]+)+)', t)
        v = [int(x.replace(',', '')) for x in re.findall(r'\$([\d,]+)', m[1])]
        if v[-1] != want or sum(v[:-1]) != want:
            raise ValueError(('the fund', y, v))
        sff.append(('Jaan Tallinn', 'Survival and Flourishing Fund', 'Tarbell Center for AI Journalism', str(y), f'${want:,}', 'recommended for Jaan Tallinn'))
    last = [('Center for Emerging Risk Research', 'Macroscopic Ventures, its name since March 2025', 'ChinaTalk', 'not printed', 'not printed', "named on ChinaTalk's page")]
    G = cg + sff + paid + last
    v = lambda s: int(s.strip('$').replace(',', '')) if s[0] == '$' else 0
    five = []
    for i, through in (('Dustin Moskovitz', 'Coefficient Giving'), ('Jaan Tallinn', 'Survival and Flourishing Fund'), ('James McClave', 'BEMC Foundation'), ('Eric Schmidt', 'Schmidt Family Foundation'), ('Center for Emerging Risk Research', 'itself, today Macroscopic Ventures')):
        g = [x for x in G if x[0] == i]
        s = sum(v(x[4]) for x in g)
        five.append((i, through, ', '.join(dict.fromkeys(x[2] for x in g)), f'${s:,}' if s else 'not printed'))
    moved = [('July 2024', 'TIME', 'an executive editor', 'cg_bajekal_20261124.txt'), ('July 2024', 'TIME', 'an editorial fellow who covered AI', 'cg_henshall_20261124.txt'), ('December 2025', 'Vox', 'the creator of Future Perfect', 'cg_matthews_20261124.txt'), ('April 2026', 'Vox', 'the founding editor of Future Perfect', 'cg_ventura_20261124.txt'), ('September 2026', 'Vox', 'a later editor of Future Perfect', 'cg_walsh_20261124.txt')]
    for m, _, _, f in moved:
        if not re.search(r'joined Coefficient(?: Giving)? in ' + m, (F / f).read_text(encoding='utf-8')):
            raise ValueError(f)
    return {'the_gifts.tsv': (['investor', 'through', 'for', 'year', 'dollars', 'what_it_is'], G),
            'the_five_investors.tsv': (['investor', 'through', 'media', 'dollars'], five),
            'five_journalists.tsv': (['month', 'came_from', 'what_they_were_there'], [x[:3] for x in moved])}


if __name__ == '__main__':
    for r in returns(sys.argv[1]):
        print(r)
