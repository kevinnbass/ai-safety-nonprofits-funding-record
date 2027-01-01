"""For every member of the House of the 119th Congress: how many House bills with AI or chips in a title the member had brought in or signed up to a day, and after it.
python3 -I data/count_members.py BILLSTATUS-119-hr.zip            compares with every_member.tsv, the last line is "members: PASS"
python3 -I data/count_members.py BILLSTATUS-119-hr.zip --write    writes every_member.tsv
The zip is Congress's record of all House bills. The rule for a title stands in WORDS and OTHER."""
import re, sys, zipfile
import xml.etree.ElementTree as X
from pathlib import Path
WORDS = re.compile(r'artificial intelligence|\bAI\b|chatbot|deepfake|deep fake|semiconductor|integrated circuit|\bchips?\b|machine learning|algorithm|superintelligen', re.I)
DAY = '2026-04-25'
# in the titles of these House bills the letters are something else: CHIP, the children's health insurance, CHIP IN, or AI/AN, American Indians and Alaska Natives
OTHER = {'217', '719', '1509', '2491', '4028', '4209', '4484', '6364', '6516', '8048', '9867', '11374'}


def count(path):
    bills, seen = 0, {}
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            b = X.fromstring(z.read(n)).find('bill')
            hit = b.findtext('number') not in OTHER and bool(WORDS.search(' | '.join(t.findtext('title') or '' for t in b.findall('titles/item'))))
            bills += hit
            for who, day in [(s, b.findtext('introducedDate')) for s in b.findall('sponsors/item')] + [(c, c.findtext('sponsorshipDate')) for c in b.findall('cosponsors/item')]:
                r = seen.setdefault(who.findtext('bioguideId'), [who.findtext('fullName'), 0, 0])
                if hit:
                    r[1 if day <= DAY else 2] += 1
    return bills, sorted((r[0], str(r[1]), str(r[2])) for r in seen.values())


if __name__ == '__main__':
    bills, rows = count(sys.argv[1])
    out = 'member\tup_to_april_25_2026\tafter\n' + ''.join('\t'.join(r) + '\n' for r in rows)
    p = Path(__file__).resolve().parent / 'every_member.tsv'
    print(bills, 'bills,', len(rows), 'members')
    if '--write' in sys.argv:
        p.write_text(out, encoding='utf-8')
    else:
        same = p.read_text(encoding='utf-8') == out
        print('members: PASS' if same else 'members: FAIL')
        sys.exit(0 if same else 1)
