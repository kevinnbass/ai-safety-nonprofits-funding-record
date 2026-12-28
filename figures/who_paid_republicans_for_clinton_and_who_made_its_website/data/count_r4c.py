"""Counts who paid the super PAC "Republicans for Clinton" (R4C16, C00625509) and whom it paid for the race, out of its raw reports to the Federal Election Commission, and reads the saved copies of its home page.
python3 -IB data/count_r4c.py FOLDER     FOLDER holds fec_1108255.fec, fec_1117839.fec, fec_1145668.fec, fec_1156291.fec (https://docquery.fec.gov/dcdev/posted/N.fec) and home_DAY.html, the copies of the Internet Archive"""
import html
import re
import sys
from pathlib import Path

REPORTS = ('1108255', '1117839', '1145668', '1156291')


def lines(folder, n):
    for x in (Path(folder) / f'fec_{n}.fec').read_bytes().decode('cp1252', 'replace').replace('\r', '').split('\n'):
        p = [c.strip().strip('"') for c in x.split('\x1c')]
        if len(p) > 20:
            yield p


def day(t):
    return f'{t[:4]}-{t[4:6]}-{t[6:8]}'


def took_in(folder):
    """total receipts of the three reports, and every gift of a person: day, last name, dollars, report"""
    total, gifts = 0.0, []
    for n in REPORTS:
        for p in lines(folder, n):
            if p[0].startswith('F3X'):
                total += float(p[23])
            elif p[0].startswith('SA11AI'):
                gifts.append((day(p[19]), p[7], float(p[20]), n))
    return total, sorted(gifts)


def paid(folder):
    """every payment for the race (Schedule E): day, payee, dollars, purpose, for or against, whom, report"""
    out = []
    for n in REPORTS:
        for p in lines(folder, n):
            if p[0].startswith('SE'):
                out.append((day(p[19]), p[6], float(p[20]), p[23], p[26], p[28], n))
    return sorted(out)


def words(path):
    t = Path(path).read_text(encoding='utf-8', errors='replace')
    t = re.sub(r'(?is)<(script|style|noscript)\b.*?</\1>', ' ', t)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))


def home(folder):
    """each saved copy of the home page: day, 'save the Senate' in the head, the majorities in the mission, how often the word Senate stands"""
    out = []
    for f in sorted(Path(folder).glob('home_*.html')):
        t = words(f)
        out.append((day(f.stem[5:]), 'save the Senate' in t, 'Republican leaders retain their majorities in the House and Senate' in t and 'to also vote for Republican leaders in the House and Senate' in t, len(re.findall(r'\bsenate\b', t, re.I)), 'POWERED BY REPUBLICANS' in t))
    return out


if __name__ == '__main__':
    t, g = took_in(sys.argv[1])
    m = [x for x in g if x[1] == 'Moskovitz']
    print('took in', t, '; Moskovitz', sum(x[2] for x in m), [(x[0], x[2]) for x in m], '; share', sum(x[2] for x in m) / t)
    s = paid(sys.argv[1])
    print('paid for the race', round(sum(x[2] for x in s), 2), '; Talbot Digital', sum(x[2] for x in s if x[1] == 'Talbot Digital'), '; all for', {(x[4], x[5]) for x in s})
    for x in home(sys.argv[1]):
        print(x)
