"""Makes the tables of this page out of the papers.
python3 -IB build/make_tables.py PAPERS OUT_FOLDER   (needs pdftotext and pdftoppm)"""
import hashlib
import html
import re
import subprocess
import sys
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
from PIL import Image
FARA = 'https://efile.fara.gov/docs/%s.pdf'
LDA = 'https://lda.gov/filings/public/filing/%s/print/'
# the six forms, as in the department's index; the last cell is typed after reading page 3 by eye, because it is handwriting
FORMS = [('20250228-22', "Taiwan's office in Washington", 'taipeieconomic', "Stewart's, dated Feb. 28, 2025"),
         ('20250228-24', 'Azerbaijan', 'azerbaijan', "Stewart's, dated Feb. 28, 2025"),
         ('20250228-26', 'Turkey', 'turkey', "Stewart's, dated Feb. 28, 2025"),
         ('20260402-1', 'Rwanda', 'rwanda', "that of Clay White, also of the firm, dated Apr. 2, 2026"),
         ('20260625-5', 'Rwanda', 'rwanda', "Stewart's, dated Apr. 2, 2026"),
         ('20260709-7', 'Uganda', 'uganda', "Stewart's, dated July 7, 2026")]
# the middles of the boxes on page 2, at 110 dots an inch
BOX = {'12': {'Yes': (200.5, 234.5), 'No': (306, 234.5)},
       '13': {'full time basis': (118.5, 414), 'part time basis': (412, 414), 'special basis': (706, 414)},
       '14': {'Salary: Amount': (118.5, 477), 'Commission': (504, 477), 'Salary: Not based solely on services rendered to the foreign principal(s).': (118.5, 503.5), 'Fee': (118.5, 528), 'Other thing of value': (504, 529)}}
REPORTS = [('20241218-1', 'June to November 2024'), ('20250819-2', 'December 2024 to May 2025'), ('20251222-3', 'June to November 2025'), ('20260627-4', 'December 2025 to May 2026')]
CLIENTS = [('Azerbaijan', 'Azerbaijan'), ('Turkey', 'Turkey'), ("Taiwan's office in Washington", 'TECRO'), ('Rwanda', 'Rwanda')]
norm = lambda t: re.sub(r'[\W_]+', '', t).lower()


@lru_cache(None)
def text(p, *a):
    return subprocess.run(['pdftotext', *a, str(p), '-'], capture_output=True, check=True).stdout.decode('utf-8', 'replace')


@lru_cache(None)
def page2(p):
    """the upper part of page 2, with items 12 to 14, at 300 dots an inch"""
    r = subprocess.run(['pdftoppm', '-r', '300', '-gray', '-f', '2', '-l', '2', '-x', '0', '-y', '0', '-W', '2550', '-H', '1500', '-png', str(p)], capture_output=True, check=True)
    return Image.open(BytesIO(r.stdout)).convert('L')


def web(p):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', p.read_text(encoding='utf-8', errors='replace')))).replace('\u200b', '')


def ticked(im, places):
    """the one box of a question that has a cross in it"""
    dark = {}
    for k, (x, y) in places.items():
        x, y = x * 300 / 110, y * 300 / 110
        c = im.crop((round(x - 8), round(y - 8), round(x + 8), round(y + 8)))
        dark[k] = sum(v < 140 for v in c.tobytes()) / (c.size[0] * c.size[1])
    yes = [k for k, v in dark.items() if v > .2]
    if len(yes) != 1 or any(.05 < v <= .2 for v in dark.values()):
        raise ValueError(f'the boxes are not clear: {dark}')
    return yes[0]


def forms(P):
    def one_form(z):
        f, client, key, sign = z
        p = P / f'7404-Short-Form-{f}.pdf'
        one = text(p, '-layout', '-l', '1')
        if key not in norm(one.split('10. ')[-1]) or 'chrisstewart' not in norm(one):
            raise ValueError('another client or name: ' + f)
        stamp = re.search(r'Received by NSD/FARA Registration Unit\s+(\d\d)/(\d\d)/(\d{4})\s+([\d:]+ [AP]M)', one)
        im = page2(p)
        two = text(p, '-layout', '-f', '2', '-l', '2')
        said = re.sub(r'\s+', ' ', re.search(r'dissemination of informational materials\.(.*?)13\. ', two, re.S)[1]).strip()
        return [f'{stamp[3]}-{stamp[1]}-{stamp[2]}', stamp[4], client, ticked(im, BOX['13']), ticked(im, BOX['12']), said, ticked(im, BOX['14']), sign, FARA % p.stem, hashlib.sha256(p.read_bytes()).hexdigest()]
    with ThreadPoolExecutor(3) as ex:
        R = list(ex.map(one_form, FORMS))
    return ['day', 'time_of_the_stamp', 'client', 'item_13', 'item_12_political_activity', 'item_12_in_words', 'item_14_pay', 'signature_on_page_3', 'address', 'sha256'], R


# the firm's 20 forms: who, as printed on the form (small letters put right), and the client, as in the department's index
FIRM = [('20240507-2', 'Christian Whiton', 'consultant', "Taiwan's office in Washington"), ('20240517-4', 'Dain Hansen', 'consultant', "Taiwan's office in Washington"),
        ('20240610-6', 'Dain Hansen', 'consultant', 'Azerbaijan'), ('20240913-8', 'Clay White', 'employee', 'Turkey'), ('20240913-10', 'Liam Anderson', 'employee', 'Turkey'),
        ('20241004-14', 'Liam Anderson', 'employee', "Taiwan's office in Washington"), ('20241004-16', 'Clay White', 'employee', "Taiwan's office in Washington"),
        ('20241029-18', 'Clay White', 'employee', 'Azerbaijan'), ('20241029-20', 'Liam Anderson', 'employee', 'Azerbaijan'),
        ('20250228-22', 'Chris Stewart', 'partner', "Taiwan's office in Washington"), ('20250228-24', 'Chris Stewart', 'partner', 'Azerbaijan'), ('20250228-26', 'Chris Stewart', 'partner', 'Turkey'),
        ('20250508-28', 'Sean Stewart', 'employee', 'Azerbaijan'), ('20260402-1', 'Chris Stewart', 'partner', 'Rwanda'), ('20260402-2', 'Clay White', 'employee', 'Rwanda'),
        ('20260625-5', 'Chris Stewart', 'partner', 'Rwanda'), ('20260625-3', 'Clay White', 'employee', 'Rwanda'),
        ('20260709-6', 'Liam Anderson', 'employee', 'Uganda'), ('20260709-7', 'Chris Stewart', 'officer', 'Uganda'), ('20260709-8', 'Clay White', 'employee', 'Uganda')]
KEY = {"Taiwan's office in Washington": 'taipeieconomic', 'Azerbaijan': 'azerbaijan', 'Turkey': 'turkey', 'Rwanda': 'rwanda', 'Uganda': 'uganda'}
# one form for each former member: name, State, year of birth by the list of members, firm, client as the form prints it, a word of the firm and one of the client to look up
TWELVE = [('3492-Short-Form-20260303-5', 'Lamar Smith', 'Texas', '1947', 'Akin, Gump, Strauss, Hauer & Feld, LLP', 'Embassy of the Republic of Korea', 'akingump', 'republicofkorea'),
          ('3492-Short-Form-20260303-8', 'Ileana Ros-Lehtinen', 'Florida', '1952', 'Akin, Gump, Strauss, Hauer & Feld, LLP', 'Embassy of the Republic of Korea', 'akingump', 'republicofkorea'),
          ('7373-Short-Form-20260617-46', 'John Tanner', 'Tennessee', '1944', 'Valcour, LLC', 'Megapath Communications Ltd.', 'valcour', 'megapathcommunications'),
          ('5870-Short-Form-20260626-32', 'Edward Royce', 'California', '1951', 'Brownstein Hyatt Farber Schreck, LLP', 'Korea Nuclear Association for International Cooperation', 'brownsteinhyatt', 'koreanuclearassociation'),
          ('7404-Short-Form-20260709-7', 'Chris Stewart', 'Utah', '1960', 'Skyline Capitol LLC', 'Embassy of the Republic of Uganda', 'skylinecapitol', 'republicofuganda'),
          ('7255-Short-Form-20260710-48', 'James Moran', 'Virginia', '1945', 'Moran Global Strategies, Inc.', 'Government of the Republic of Uganda', 'moranglobal', 'republicofuganda'),
          ('6170-Short-Form-20260803-11', 'Anthony Moffett', 'Connecticut', '1944', 'Mercury Public Affairs, LLC', 'Croatian Democratic Union of Bosnia and Herzegovina', 'mercurypublic', 'croatiandemocraticunion'),
          ('7070-Short-Form-20260821-17', 'Robert Wexler', 'Florida', '1961', 'Ballard Partners', 'Republic of Turkiye Ministry of National Defense', 'partners', 'ministryofnationaldefense'),
          ('3718-Short-Form-20260916-3', 'Larry Bucshon', 'Indiana', '1962', 'Holland & Knight', 'Government of Gibraltar', 'knight', 'governmentofgibraltar'),
          ('3718-Short-Form-20260930-5', 'Thomas Reynolds', 'New York', '1950', 'Holland & Knight', 'Government of Gibraltar', 'knight', 'governmentofgibraltar'),
          ('6170-Short-Form-20261103-20', 'Vin Weber', 'Minnesota', '1952', 'Mercury Public Affairs, LLC', 'Okinawa Prefecture', '', ''),
          ('5870-Short-Form-20261215-46', 'Mark Pryor', 'Arkansas', '1963', 'Brownstein Hyatt Farber Schreck, LLP', 'Embassy of the Republic of Korea', 'brownsteinhyatt', 'republicofkorea')]
PICTURE = {'6170-Short-Form-20261103-20': '2026-11-03'}  # this form is a picture without text: its day, name, firm and client are typed; only its boxes are read by program


def ticks(p):
    """the ticked answer to item 13, read from page 2"""
    return ticked(page2(p), BOX['13'])


def first_page(p):
    """day of the stamp and the text of page 1, letters and digits only"""
    one = text(p, '-layout', '-l', '1')
    if not one.strip() and p.stem in PICTURE:
        return PICTURE[p.stem], None
    s = re.search(r'Received by NSD/FARA Registration Unit\s+(\d\d)/(\d\d)/(\d{4})', one)
    return f'{s[3]}-{s[1]}-{s[2]}', one


def firm(P):
    index = [l for l in (P / 'FARA_docs_7404_20261227.csv').read_text(encoding='utf-8', errors='replace').split('\n') if ',"Short-Form",' in l]
    if len(index) != len(FIRM) or any(sum(f'7404-Short-Form-{f}.pdf' in l and '"' + ', '.join(n.split()[::-1]) + '"' in l for l in index) != 1 for f, n, *_ in FIRM):
        raise ValueError("not the forms of the department's list")

    def one_form(z):
        f, who, role, client = z
        p = P / f'7404-Short-Form-{f}.pdf'
        day, one = first_page(p)
        if norm(who) not in norm(one.split('3. ')[0]) or KEY[client] not in norm(one.split('10. ')[-1]):
            raise ValueError('another name or client: ' + f)
        return [day, who, role, client, ticks(p), FARA % p.stem, hashlib.sha256(p.read_bytes()).hexdigest()]
    with ThreadPoolExecutor(3) as ex:
        R = list(ex.map(one_form, FIRM))
    return ['day', 'who', 'item_9_connection_with_the_firm', 'client', 'item_13', 'address', 'sha256'], R


def twelve(P):
    def one_form(z):
        f, who, state, born, company, client, k1, k2 = z
        p = P / f'{f}.pdf'
        day, one = first_page(p)
        if one and (norm(who.split()[-1]) not in norm(one.split('3. ')[0]) or not re.search(r'Year of Birth\s+' + born, one) and not (f.startswith('7404') and re.search(r'Year of Birth\s+[1i]960', one))
                    or k1 not in norm(one.split('8. ')[-1]) or k2 not in norm(one.split('10. ')[-1])):
            raise ValueError('another name, year of birth, firm or client: ' + f)
        return [day, who, state, company, client, ticks(p), FARA % p.stem, hashlib.sha256(p.read_bytes()).hexdigest()]
    with ThreadPoolExecutor(3) as ex:
        R = list(ex.map(one_form, TWELVE))
    if len({r[1] for r in R}) != 12 or any(r[0][:4] != '2026' for r in R):
        raise ValueError('not twelve people of 2026')
    return ['day', 'name', 'state', 'firm', 'client_as_on_the_form', 'item_13', 'address', 'sha256'], R


def money(P):
    R = []
    for f, period in REPORTS:
        t = text(P / f'7404-Supplemental-Statement-{f}.pdf', '-layout')
        t = t.replace('Azerbaij an', 'Azerbaijan')
        total = int(re.search(r'\$\s+([\d,]+)\.00\s+Total', t)[1].replace(',', ''))
        fees = re.findall(r'\d\d/\d\d/\d{4}-?\s+\|?(TECRO|Turkey|Azerbaijan|Rwanda)\s+\D*?\$([\d,]+)\.00', t.split('Item 14(a)-Detail')[1].split('Item 15(a)')[0])
        s = [sum(int(a.replace(',', '')) for w, a in fees if w == k) for _, k in CLIENTS]
        if sum(s) != total:
            raise ValueError(f'the fees do not add up to the printed total: {f} {s} {total}')
        R.append([period] + [str(x) for x in s] + [str(total), FARA % f'7404-Supplemental-Statement-{f}'])
    return ['months'] + [c for c, _ in CLIENTS] + ['total_as_printed', 'address'], R


CONTRACTS = [  # typed from the contracts, each looked at by eye
    ("Taiwan's office in Washington", '2024-05-07', 'Nov. 10, 2026', '$20,000 a month', '12 months', '7404-Exhibit-AB-20261119-3'),
    ('Azerbaijan', '2024-06-10', 'Jan. 1, 2025', '$50,000 a month', 'to Dec. 31, 2025; fees reported through May 2026', '7404-Exhibit-AB-20250415-5'),
    ('Turkey', '2024-09-13', 'July 2026', '$300,000 in six installments of $50,000', 'to Dec. 31, 2026', '7404-Exhibit-AB-20260711-2'),
    ('Rwanda', '2026-04-02', 'Oct. 1, 2026', '$25,000 a month', 'to Dec. 31, 2026, then month to month', '7404-Exhibit-AB-20261119-4'),
    ('Uganda', '2026-07-09', 'July 6, 2026', '$20,000 a month, paid by Moran Global Strategies', 'until one side ends it', '7404-Exhibit-AB-20260709-3')]


def contracts(P):
    index = (P / 'FARA_docs_7404_20261227.csv').read_text(encoding='utf-8', errors='replace')
    list_ = (P / 'FARA_All_ForeignPrincipals.csv').read_text(encoding='utf-8', errors='replace')
    mine = [l for l in list_.split('\n') if ',"7404",' in l]
    if len(mine) != 5 or any(not l.startswith('"",') for l in mine):
        raise ValueError('not five clients without an end date')
    for c, day, *_, f in CONTRACTS:
        y, m, d = day.split('-')
        if not any(f'"{m}/{d}/{y}"' in l and c.split("'")[0].upper() in l for l in mine) or f not in index:
            raise ValueError('not in the register: ' + c)
    return ['client', 'registered', 'newest_contract', 'fee', 'term', 'address'], [[*r[:5], FARA % r[5]] for r in CONTRACTS]


def ai(P):
    R = []
    for p in P.glob('LDA_*.html'):
        t = web(p)
        inc = re.search(r'\$5,000 or more \$ ([\d,]+)\.00', t)
        if not inc:
            continue  # the two registrations
        m, d, y = map(int, re.search(r'Digitally Signed By: .*? Date (\d+)/(\d+)/(\d{4})', t).groups())
        q = {1: ('October to December', y - 1), 4: ('January to March', y), 7: ('April to June', y), 10: ('July to September', y)}[m]
        if re.search(r'8\. Year (\d{4})', t)[1] != str(q[1]) or 'Chris Stewart' not in t:
            raise ValueError('another year or lobbyist: ' + p.name)
        end = re.search(r'Termination Date (\d+/\d+/\d{4})', t)
        client = 'AI Policy Network' if 'AI Policy Network' in t else 'The Alliance for Secure AI Action'
        R.append([f'{y}-{m:02d}-{d:02d}', client, f'{q[0]} {q[1]}', inc[1].replace(',', ''), 'the last one: the work ended on Sept. 30, 2026' if end and end[1] == '9/30/2026' else '', LDA % p.stem[4:]])
    return ['filed', 'client', 'months', 'income_reported', 'note', 'address'], sorted(R, key=lambda r: (r[1], r[0]))


def officers(P):
    t = (P / 'PFA_return_2025.xml').read_text(encoding='utf-8-sig')
    R = []
    for n, title, h, pay in re.findall(r'<OfficerDirectorTrusteeEmplGrp>\s*<PersonNm>(.*?)</PersonNm>\s*<TitleTxt>(.*?)</TitleTxt>\s*<AverageHrsPerWkDevotedToPosRt>(.*?)</Ave.*?<CompensationAmt>(\d+)<', t, re.S):
        R.append([n.title() if title != 'SECRETARY' else '(not named here)', title.capitalize(), str(int(float(h))), pay])
    return ['name', 'office', 'average_hours_a_week_devoted_to_position', 'compensation'], R


UGANDA = [  # typed, each row held by a quotation or by the stamp on the paper
    ('2026-06-29', "Moran Global Strategies, the firm of former Rep. Jim Moran, receives $72,000 from Uganda. The report calls it \"Contract initiation\".", '7255-Supplemental-Statement-20261130-6'),
    ('2026-07-06', "Moran's firm writes to Stewart: $20,000 a month for the firm's work for the Embassy of Uganda, from July 1.", '7404-Exhibit-AB-20260709-3'),
    ('2026-07-09', 'Skyline Capitol registers for the Embassy of Uganda. The form that Stewart files that day ticks "full time basis".', '7404-Short-Form-20260709-7'),
    ('2026-07-10', "Moran's firm registers its own contract with Uganda.", '7255-Exhibit-AB-20260710-16'),
    ('2026-07-13', "Moran's firm pays Skyline Capitol $20,000 for July.", '7255-Supplemental-Statement-20261130-6'),
    ('2026-08-10', 'Roll Call publishes an article by Stewart and Moran on Uganda.', 'https://rollcall.com/2026/08/10/american-foreign-policy-should-reward-transparency-not-silence'),
    ('2026-09-18', "Moran's firm receives $24,000 from Uganda's embassy. The same day it pays Skyline Capitol twice $20,000, for August and September.", '7255-Supplemental-Statement-20261130-6'),
    ('2026-11-30', "Moran's firm files its report for the six months to Oct. 31. It shows $96,000 from Uganda in all. On the work for Uganda it says \"No Activities\" and \"No Political Activity\".", '7255-Supplemental-Statement-20261130-6')]


def uganda(P):
    t = text(P / '7255-Supplemental-Statement-20261130-6.pdf', '-layout')
    if len(re.findall(r'(07/13|09/18)/2026\s+Skyline Capitol,\s+monthly retainer\s+\$20,000\.00', t)) != 3 or not re.search(r'Republic of Uganda\s+No Activities', t) or not re.search(r'Uganda:\s+No Political Activity', t):
        raise ValueError('the report of the other firm')
    if [re.search(z, t) is None for z in (r'06/29/2026\s+Republic of Uganda\s+Contract initiation\s+\$72,000\.00', r'09/18/2026-?\s+Embassy of\s+the\s+Monthly retainer\s+\(July\)\s+\$24,000\.00', r'\$96,000\.00\s+Republic of Uganda')] != [False] * 3:
        raise ValueError('the money from Uganda')
    if '07/10/2026' not in text(P / '7255-Exhibit-AB-20260710-16.pdf') or 'datePublished": "2026-08-10' not in (P / 'rollcall_aug.html').read_text(encoding='utf-8', errors='replace'):
        raise ValueError('a day')
    return ['day', 'what', 'address'], [[a, b, c if c.startswith('http') else FARA % c] for a, b, c in UGANDA]


def tables(P):
    P = Path(P)
    with ThreadPoolExecutor(4) as ex:  # each page and each text once, side by side
        list(ex.map(page2, sorted(P.glob('*-Short-Form-*.pdf'))))
    return {'the_six_forms.tsv': forms(P), 'the_firms_20_forms.tsv': firm(P), 'twelve_former_members.tsv': twelve(P), 'money_by_half_year.tsv': money(P), 'contracts.tsv': contracts(P), 'two_ai_groups.tsv': ai(P), 'officers_2025.tsv': officers(P), 'uganda_day_by_day.tsv': uganda(P)}


if __name__ == '__main__':
    P, out = sys.argv[1:]
    for n, (H, R) in tables(P).items():
        (Path(out) / n).write_text('\n'.join('\t'.join(r) for r in [H] + R) + '\n', encoding='utf-8')
        print(n, len(R))
