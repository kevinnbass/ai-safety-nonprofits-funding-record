"""Makes the tables of this page out of the saved papers.
python3 -IB build/make_tables.py PAPERS OUT_FOLDER   (needs pdftotext)
Where a form is a picture without text, its answers were read by eye, twice, and are typed below."""
import hashlib
import html
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
CUST, LEAD = 'Custodian of Records: Jorge Badillo', 'Brad Carson (President); Chris Stewart (Treasurer)'
NAB, OWN = "the trade group's form PB-19", "KSHB's own form"
TVP, DCM, STA = 'Total Video Placements, an ad buyer', 'Del Cielo Media, an ad buyer', 'KSHB, the station'
HAW, MOR, MAS, AI = 'names Senator Josh Hawley', 'names Rep. Nathaniel Moran', 'names Rep. Brian Mast', 'artificial intelligence'
PRES = 'names the president and the treasurer'
ONLY = 'only a custodian of records'
# file, page of the form, station, number of the file at the FCC
FORMS = '''37ade815-6491-4351-a36e-121ce63ba79d	3	Spectrum Reach (cable)
125508de-f366-44e3-a376-af60c32fbc51	1	WFLA
12b0c1c1-d923-4bd5-8773-883bccab5a44	1	WFLA
340f5349-5e3b-4876-843c-0209f63b76b9	1	WTTA
4016fb9e-eae3-40a0-a007-45a3e472b2ef	1	WFLA
66fc54dd-8c83-4d71-ba5c-3d3c99e1c5cf	1	WTTA
8ad54409-cb2b-4e3e-a6a2-e95991e37080	1	WPLG
8f1d6fab-e3d5-47ae-ad3a-8f520214206c	1	WFLA
e61cf9d8-ceb1-4192-915e-cf2281f0e62a	1	WPLG
1b89a564-c965-4bd4-b97f-f603f79d745b	1	KFXK
2ee24879-80b2-40fc-a5b7-bd25fc831e6b	1	KETK
7c0cf0f3-8099-4d68-82ac-be34918a6afb	1	KTAL
fcb92f2c-b43d-47e5-b970-506bb702cbd5	1	KETK
fcc-doc-kctv-01-04	1	KCTV	d51cf649-5348-45a2-9512-eb7b5c2868fd
fcc-doc-kcwe-01-04	1	KCWE	9759be77-929d-41f0-bc4b-23d59c7d9577
fcc-doc-kdnl-tv-01-03	1	KDNL	68cbc3d4-8a92-459b-b787-08fda33a4603
fcc-doc-kmbc-tv-01-04	1	KMBC	43dbc7f8-1c93-4832-8164-2e0468979b8a
fcc-doc-kmiz-01-sub-02-02	1	KMIZ and KQFX	791d9937-7a05-4e5c-a159-1d3b5d72a7f4
fcc-doc-kmov-01-04	1	KMOV	5431ba01-55af-4566-8f18-ec8825e76450
fcc-doc-kolr-01-sub-01-02	7	KOLR	77423514-5a6e-42b6-92d5-4ca7f6b6cbb5
fcc-doc-komu-tv-01-sub-02-02	1	KOMU	0f724acf-3d98-4e35-8128-a171528e291a
fcc-doc-kozltv-01-sub-01-02	6	KOZL	36ba8bdd-debc-44bf-a059-5413a1ad7376
fcc-doc-kplr-tv-01-sub-02-02	1	KPLR	da408b35-1916-4c36-abee-f0c48d49aaf1
fcc-doc-krbk-01-sub-01-02	7	KRBK	9b6d60d5-1efd-4aaa-9f34-ba3d022fc3ac
fcc-doc-krcg-01-05	1	KRCG	929c12de-ba60-4a0a-b496-491782284dc0
fcc-doc-ksdk-01-sub-02-02	1	KSDK	ccf88753-9820-4b27-a109-47531788dcde
fcc-doc-kshb-tv-01-02	1	KSHB	90b8fd5e-ef61-4c9a-83e9-67e61840c276
fcc-doc-ktvi-01-sub-02-02	1	KTVI	bb0a3599-48de-41e1-8517-b81495765018
fcc-doc-kytv-01-02	1	KYTV	3df06d99-03a2-43d2-907e-171a77e0d6dd
fcc-doc-wdaf-tv-01-03	1	WDAF	bafb03cc-ac95-42d6-b2be-72a954c0101c
fcc-doc-kshb-tv-01-04	1	KSHB	cb8f4edf-7326-4f75-8cf0-68ba8172a0d2
fcc-doc-kshb-tv-01-05	2	KSHB	9fe979f1-56dd-41c6-bb23-077ee6b26108
199a0b7e-f2b8-42b3-8037-11eb1f16bf30	4	WPBF
684dd802-f675-4169-9d3d-d0d5e4e422a0	1	Comcast Advertising (cable)
70ac30b0-3a66-4c71-966e-ea586b0094ac	4	WPBF
9823c680-d223-4019-bf35-ebe65e3447d8	1	WZZM
99abbf6f-cc50-4938-bace-bf8f66a63521	1	WABC
a580d694-d011-4ce1-b1bf-5975d536a2b5	1	WRBL
24f5ff36-620e-44ab-85a9-2e0d12a85b39	1	WRDQ
71ae0fab-24ba-42e6-8d1e-5fa9c157860b	1	WRDQ
8095c81f-0051-455e-b05d-747d2233b305	1	WPLG'''
# read by eye: day of the request, answer in the box, who filled it in, subject, spelled "Artificial Intelligience"
EYE = {'37ade815-6491-4351-a36e-121ce63ba79d': ('2026-02-11', LEAD, DCM, AI, 'no'),
       '7c0cf0f3-8099-4d68-82ac-be34918a6afb': ('2026-07-02', CUST, TVP, MOR, 'yes')}
for k in ('kmiz-01-sub-02-02', 'kmov-01-04', 'kolr-01-sub-01-02', 'kozltv-01-sub-01-02', 'kplr-tv-01-sub-02-02', 'krbk-01-sub-01-02', 'krcg-01-05', 'ksdk-01-sub-02-02', 'ktvi-01-sub-02-02', 'kytv-01-02'):
    EYE['fcc-doc-' + k] = ('2026-07-02', CUST, TVP, HAW, 'yes')
# the two super PACs and the other group: file, station, day, what stands in the box; t = the words are in the text of the PDF, too
PACS = '''DOV	4824dbfa-5efc-4637-be42-f7fb35429335	KABB	2026-02-12
DOV	8ca59aef-8e22-4c1b-a66b-03f90aa77300	WOAI	2026-02-12
DOV	b54942ad-c1e1-41ac-96e7-132898df33f7	WOAI	2026-02-12
DOV	c58c7dba-f48c-495d-b2bb-c2d8e44e3638	KENS	2026-02-12
DOV	f3db8bd0-78c2-45bd-82c0-8d4718b341fc	KENS	2026-02-12
DOV	50eeaa61-f02f-453a-bac6-05ea4982370a	KTUL	2026-05-11
DOV	8d55a688-e5b3-4bdb-8b34-445828c39bc5	KWTV	2026-05-11
DOV	acd0e6ba-fa33-415e-b62d-d3406f9cf733	KTUL	2026-05-11
DOV	b8a0d37e-6094-4316-976f-499b1fc6a3cc	KTUL	2026-05-11
DOV	d4ffc8a8-79bd-42b0-a5b0-62f6e34d2271	KOTV	2026-05-11
DOV	dc83b1a5-df4b-4180-97fe-36a126d9a21a	KWTV	2026-05-11
DOV	e76f6e8c-f838-4f55-9e71-53b2b1a75c69	KWTV	2026-05-11
DOV	f112e0e0-221d-4bef-9f76-e30e563ebba5	KSAT	2026-05-12
DOV	634631f7-7551-4a09-bc18-39a8fa093aa1	WPBF	2026-07-28
JD	082d2c1c-a6ce-4153-9c37-186277c5869d	WNCN	2026-02-20
JD	115457fd-6938-49a6-9186-46c746fa38b6	WTVD	2026-02-20
JD	1a984f2f-ea3f-4a04-a54b-6fa891e4203c	WPIX	2026-02-20
JD	2c7762f6-7149-4d2c-b6f9-4ccb5a1c49ce	WABC	2026-02-20
JD	3cf244c9-6ccf-4d04-88f5-3af4c2476acb	WNCN	2026-02-20
JD	50598ed9-c4ef-4547-a021-cefba14e092d	WTVD	2026-02-20
JD	6ed17d10-6b8d-40be-bc83-06e4b6810698	WCBS	2026-02-20
JD	7b2c5ece-82dd-454e-a1ee-52e173e6df69	WTVD	2026-02-20
JD	926e84f0-e268-4dd1-8d4c-2103b2a37cca	WTVD	2026-02-20
JD	9abd362a-fa27-45cf-8974-22a8b9c3d893	WPIX	2026-02-20
JD	bbb1ae73-fe95-4007-b7d3-88cd680ad700	WTVD	2026-02-20
JD	ef9ac2d1-2c96-48b1-88dd-33e82ca088ef	WTVD	2026-02-20
JD	f8bc86bb-f4e3-4df3-93eb-43fa5096ae5c	WNCN	2026-02-20
JD	d27e306b-0964-49a1-a555-f2e7b245dfad	WKYC	2026-04-22'''
OTHER = ('62f81d5d-da10-4629-af97-6557db9ee48f', 'KOAT', '2026-10-20')
PAC = {'DOV': 'Defending Our Values PAC', 'JD': 'Jobs and Democracy PAC'}
SHEETS = ('115457fd', '7b2c5ece', '926e84f0')
FCC = 'https://files.fcc.gov/download/%s.pdf'
FIX = str.maketrans({'\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"'})


def text(p):
    return subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, check=True).stdout.decode('utf-8', 'replace').split('\f')


def plain(p):
    t = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', p.read_text(encoding='utf-8', errors='replace'))
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)).translate(FIX))


def iso(s):
    m = re.match(r'(\d+)/(\d+)/(\d+)', s)
    return f'{int(m[3]) % 100 + 2000}-{int(m[1]):02d}-{int(m[2]):02d}'


def one(P, line):
    c = line.split('\t')
    f, pg, st, num = c[0], int(c[1]), c[2], c[3] if len(c) > 3 else c[0]
    path = P / (f + '.pdf')
    t = text(path)
    here, nxt = t[pg - 1], (t[pg] if pg < len(t) else '')
    form, follow, how = NAB, 'empty', 'in the text of the PDF'
    if f in EYE:
        if CUST in here or 'Total Video' in here:
            raise ValueError(f + ': the form has text after all')
        day, ans, who, sub, sic = EYE[f]
        how = 'by eye, from the picture'
    elif 'Board of Directors*' in here:
        form, who, follow, sic = OWN, STA, 'not on this form', 'no'
        ans = re.search(r'Board of Directors\*\s*(\S.*)', here)[1].strip()
        d = re.search(r'\bDate +\w+, July (\d+), 2026', t[0])
        day = f'2026-07-{int(d[1]):02d}'
        sub = HAW if 'Josh Hawley' in t[0] else 'not yet known: "[TBD]"'
    else:
        ans = CUST if re.search(r'^\s*Custodian of Records: Jorge Badillo\s*$', here, re.M) else '?'
        who = TVP if 'Total Video Placements' in nxt else '?'
        day = iso(re.search(r'\b\d{1,2}/\d{1,2}/(?:20)?26\b', nxt)[0])
        sub = HAW if 'Josh Hawley' in here else MOR if 'Nathaniel Moran' in here else MAS if 'Brian Mast' in here else AI
        sic = 'yes' if 'Artificial Intelligience' in here else 'no'
    # the group's own row, contact, phone, e-mail: a number in it, or an empty box
    phone = 'not on this form' if form == OWN else 'filled in' if who == DCM else 'empty'
    row = [x for x in here.split('\n') if 'Jorge Badillo' in x and '@' in x]
    if form == NAB and f not in EYE and (len(row) != 1 or re.search(r'\d', row[0])):
        raise ValueError(f + ': the box for the phone number')
    if ans not in (CUST, LEAD) or who == '?':
        raise ValueError(f + ': another answer')
    if ans == CUST and re.search(r'Brad Carson|Chris Stewart|Julie Carson', ' '.join(t)):
        raise ValueError(f + ': an officer is named after all')
    return [day, st, form, ans, PRES if ans == LEAD else ONLY, who, sub, sic, follow, phone, how, num, FCC % num, hashlib.sha256(path.read_bytes()).hexdigest()]


def tables(P):
    P = Path(P)
    T = {}
    R = sorted((one(P, x) for x in FORMS.split('\n')), key=lambda r: (r[0], r[2] == OWN, r[1], r[11]))
    H = ['day', 'station', 'form', 'answer_in_the_box', 'who_is_named', 'filled_in_by', 'subject_of_the_ad', 'spelled_intelligience', 'box_for_follow_ups', 'box_for_the_groups_phone', 'how_read', 'fcc_file', 'address', 'sha256']
    T['the_41_forms.tsv'] = (H, R)
    n = Counter((r[0][:7], r[4]) for r in R)
    T['by_month.tsv'] = (['month', 'forms', 'only_a_custodian_of_records', 'names_the_president_and_the_treasurer'], [[m, str(n[m, ONLY] + n[m, PRES]), str(n[m, ONLY]), str(n[m, PRES])] for m in sorted({r[0][:7] for r in R})])
    c = Counter((r[0], r[6]) for r in R if r[5] == TVP)
    T['the_38_by_day_and_subject.tsv'] = (['day', 'subject_of_the_ad', 'forms'], [[d, s, str(k)] for (d, s), k in sorted(c.items())])
    # ---- the station that asked
    rq = 'REQUEST FOR ADDITIONAL INFORMATION'
    p4, p5 = ' '.join(text(P / 'fcc-doc-kshb-tv-01-04.pdf')), ' '.join(text(P / 'fcc-doc-kshb-tv-01-05.pdf'))
    if rq not in p4 or rq not in p5 or 'Thank Josh Hawley for putting Americans first' not in p5 or 'Supplement to Form' not in p5.split('Date of Purchase')[0].split('Original Form or Supplement to Form')[1]:
        raise ValueError('the papers of KSHB')
    I = plain(P / 'fcc-sponsor-kshb-tv-01.html')
    up = re.findall(r'(?:KB) (07/\d\d/2026) (\d+:\d\d [AP]M)', I)
    if len(up) != 4 or iso(up[-1][0]) != '2026-07-13':
        raise ValueError('the folder of KSHB')
    K = [r for r in R if r[1] == 'KSHB']
    W = ["the ad buyer's form", "the station's own form, with its request for more names behind it", "the station's own form again, a supplement; the request of July 9 is printed on it a second time"]
    T['the_station_that_asked.tsv'] = (['day_on_the_paper', 'uploaded_as_the_fcc_page_prints_it', 'paper', 'who_is_named', 'fcc_file', 'address'], [[r[0], iso(u[0]) + ', ' + u[1], w, r[4], r[11], r[12]] for r, u, w in zip(K, (up[0], up[2], up[3]), W, strict=True)])
    # ---- who runs it
    x = (P / 'pfa_990ez_2025.xml').read_text(encoding='utf-8-sig')
    O = re.findall(r'<OfficerDirectorTrusteeEmplGrp>\s*<PersonNm>(.*?)</PersonNm>\s*<TitleTxt>(.*?)</TitleTxt>', x)
    if [o[1] for o in O] != ['PRESIDENT', 'SECRETARY', 'TREASURER'] or 'badillo' in x.lower() or '<PersonNm>THE MONEY WHEEL</PersonNm>' not in x.split('<BooksInCareOfDetail>')[1][:120]:
        raise ValueError('the tax return')
    F = [l.split('\x1c') for l in (P / 'C30003586_F9_1952561.fec').read_text(encoding='latin-1').split('\n')]
    f9, f91 = F[1], F[2]
    if (f9[25], f9[26]) != ('Badillo', 'Jorge') or 'Accountant' not in f9 or 'The Money Wheel' not in f9 or f91[3:5] != ['Carson', 'Brad'] or 'President' not in f91:
        raise ValueError('the paper at the FEC')
    V = [['tax return for 2025, signed November 17, 2026', a.title() if t != 'SECRETARY' else '(not named here)', t.title()] for a, t in O]
    V += [['tax return for 2025, signed November 17, 2026', 'The Money Wheel', 'has the books in its care'],
          ['paper at the Federal Election Commission, March 10, 2026', 'Brad Carson', 'President'],
          ['paper at the Federal Election Commission, March 10, 2026', 'Jorge Badillo', 'custodian of records; employer The Money Wheel, job Accountant'],
          ['form of February 11, 2026', 'Brad Carson', 'President'], ['form of February 11, 2026', 'Chris Stewart', 'Treasurer']]
    T['who_runs_it_by_its_own_papers.tsv'] = (['paper', 'name', 'title_or_role'], V)
    # ---- the super PACs and the other group
    S = []
    for l in PACS.split('\n'):
        g, f, st, day = l.split('\t')
        t = re.sub(r'\s+', ' ', ' '.join(text(P / (f + '.pdf'))))
        sheet = f[:8] in SHEETS
        if sheet and 'Additional leadership: Brad Carson' not in t or not sheet and 'Brad Carson' in t:
            raise ValueError(f)
        S.append([PAC[g], day, st, "the treasurer; under remarks: \"Additional leadership: Brad Carson\"" if sheet else 'only the treasurer', f, FCC % f])
    T['the_two_super_pacs.tsv'] = (['super_pac', 'day', 'station', 'who_is_named', 'fcc_file', 'address'], S)
    if not (P / (OTHER[0] + '.pdf')).exists():
        raise ValueError('the other group')
    T['the_other_group.tsv'] = (['group', 'day', 'station', 'who_is_named', 'filled_in_by', 'fcc_file', 'address'], [['Our Values PAC, New Mexico', OTHER[2], OTHER[1], 'a treasurer and a custodian of records', TVP, OTHER[0], FCC % OTHER[0]]])
    return T


if __name__ == '__main__':
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for n, (H, R) in tables(sys.argv[1]).items():
        (out / n).write_text('\n'.join('\t'.join(r) for r in [H] + R) + '\n', encoding='utf-8')
        print(n, len(R))
