"""make_tables.py PAPERS [OUT] : takes every row of the tables out of the tax returns and the reports themselves. PAPERS is a folder with the files of sources.tsv."""
import csv, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path

YEARS = range(2020, 2026)
FUND = {2020: '202123169349311342', 2021: '202213199349311656', 2022: '202303199349323610', 2023: '202403209349313635', 2024: '202513209349301211', 2025: '202623209349325787'}
AT = 'https://gt990datalake-rawdata.s3.amazonaws.com/EfileData/XmlFiles/{}_public.xml'
AJAF, ARI = '823247136', '933248564'
OTHER_THREE = {'943153687': 'Tides Advocacy', '204496889': 'ColorOfChange.org', '461465650': "The People's Lobby"}
STATES = {'PENNSYLVANIA': 'Pennsylvania', 'ALABAMA': 'Alabama', 'VIRGINIA': 'Virginia', 'MISSOURI': 'Missouri', 'FLORIDA': 'Florida', "CIRCUIT 9": 'Florida', 'MICHIGAN': 'Michigan', 'OHIO': 'Ohio', 'ARIZONA': 'Arizona', 'LOUISIANA': 'Louisiana', 'COOK COUNTY': 'Illinois', 'CHICAGO': 'Illinois', ' IN NY': 'New York', ' IN TX': 'Texas', ' IN NC': 'North Carolina'}
WFP = 'C00606962'


def tag(e):
    return e.tag.split('}')[1]


def get(e, *names):
    for n in names:
        for x in e.iter():
            if tag(x) == n and x.text and x.text.strip():
                return x.text.strip()
    return ''


def grants(path):
    """every line of Schedule I, Part II"""
    root = ET.parse(path).getroot()
    out = []
    for r in root.iter():
        if tag(r) == 'RecipientTable':
            name = ' '.join(x for x in (get(r, 'BusinessNameLine1Txt'), get(r, 'BusinessNameLine2Txt')) if x)
            out.append({'to': name, 'ein': get(r, 'RecipientEIN'), 'dollars': int(get(r, 'CashGrantAmt') or 0), 'purpose_as_printed': get(r, 'PurposeOfGrantTxt')})
    return root, out


def kind(ein):
    return {AJAF: 'criminal justice group', ARI: 'AI group'}.get(ein) or ('one of three more criminal justice receivers' if ein in OTHER_THREE else '')


def reports(folder, committee):
    """the lines of the reports to the Federal Election Commission, by the committee's number"""
    for p in sorted(folder.glob('*.fec')):
        ls = p.read_text(encoding='latin-1').replace('\r', '').split('\n')
        if ls[1].split('\x1c')[1] == committee:
            for l in ls[2:]:
                yield p, l.split('\x1c')


def tables(P):
    T = {}
    every, itself, seats = [], [], []
    for y in YEARS:
        root, g = grants(P/f'fund_990_{y}.xml')
        for i, r in enumerate(g, 1):
            every.append({'year': y, 'line': i, **r, 'what_it_is_here': kind(r['ein']), 'tax_return': FUND[y], 'address': AT.format(FUND[y])})
        said = next((x.text.strip() for x in root.iter() if x.text and 'ELECTION OF PUBLIC OFFICIALS' in x.text), '')
        itself.append({'year': y, 'dollars_for_political_activity': int(get(root, 'PoliticalExpendituresAmt') or 0), 'words': said, 'tax_return': FUND[y], 'address': AT.format(FUND[y])})
        for r in root.iter():
            if tag(r) == 'Form990PartVIISectionAGrp' and 'MOSKOVITZ' in get(r, 'PersonNm').upper():
                seats.append({'year': y, 'person': get(r, 'PersonNm'), 'title': get(r, 'TitleTxt'), 'tax_return': FUND[y], 'address': AT.format(FUND[y])})
    T['every_grant_2020_to_2025'] = every
    T['grants_to_the_two_groups'] = [{k: r[k] for k in ('year', 'to', 'what_it_is_here', 'dollars', 'purpose_as_printed', 'tax_return', 'address')} for r in every if r['ein'] in (AJAF, ARI)]
    T['the_fund_on_elections'] = itself
    T['moskovitz_on_the_board'] = seats
    rows = []
    for y in (2024, 2025):
        root = ET.parse(P/f'ari_990_{y}.xml').getroot()
        gifts, fund = int(get(root, 'CYContributionsGrantsAmt')), sum(r['dollars'] for r in every if r['year'] == y and r['ein'] == ARI)
        rows.append({'year': y, 'president_on_the_return': next((get(r, 'PersonNm') for r in root.iter() if tag(r) == 'Form990PartVIISectionAGrp' and get(r, 'TitleTxt') == 'PRESIDENT'), ''), 'gifts_on_the_groups_return': gifts, 'from_the_fund': fund, 'from_all_others': gifts-fund, 'tax_return_of_the_group': {2024: '202503209349302380', 2025: '202633179349310548'}[y], 'address': f'https://apps.irs.gov/pub/epostcard/990/xml/{y+1}/{y+1}_TEOS_XML_11A.zip'})
    T['gifts_to_the_ai_group'] = rows
    da = []
    number = {2019: '202011969349305136', 2020: '202111669349301341', 2021: '202241619349300934', 2022: '202320469349302572', 2023: '202411979349300986', 2024: '202511969349300901', 2025: '202641969349301124'}
    for y in number:
        for r in grants(P/f'ajaf_990_to_aug_{y}.xml')[1]:
            s = r['purpose_as_printed'].upper()
            if re.search(r"\bDA ELECTION|PROSECUTOR|STATE'S ATTORNEY", s):
                st = [v for k, v in STATES.items() if k in s]
                da.append({'year_to_august': y, 'to': r['to'], 'dollars': r['dollars'], 'purpose_as_printed': r['purpose_as_printed'], 'state_named': st[0] if st else '', 'tax_return': number[y]})
    T['gifts_for_prosecutor_elections'] = da
    wfp = [{'day': f'{r[19][:4]}-{r[19][4:6]}-{r[19][6:]}', 'from': 'Accountable Justice Action Fund', 'to': 'Working Families Party PAC', 'dollars': int(float(r[20])), 'address': f'https://docquery.fec.gov/dcdev/posted/{p.stem}.fec'} for p, r in reports(P, WFP) if r[0].startswith('SA') and r[6].lower().startswith('accountable justice')]
    T['gifts_to_the_party_pac'] = sorted(wfp, key=lambda r: r['day'])
    seen, ads = set(), []
    with (P/'wfp_pac_lines_of_the_fec_ad_files.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            k = tuple(r[c] for c in ('fec_election_yr', 'cand_name', 'sup_opp', 'exp_amo', 'exp_date', 'pay'))
            ads.append({'election_year': r['fec_election_yr'], 'candidate': r['cand_name'], 'party_as_printed': r['cand_pty_aff'], 'office': r['can_office'], 'state': r['can_office_state'], 'for_or_against': {'S': 'for', 'O': 'against'}[r['sup_opp']], 'usd': r['exp_amo'], 'purpose_as_printed': r['pur'], 'day_as_printed': r['exp_date'], 'same_line_again': 'yes' if k in seen else '', 'report': r['file_num'], 'line': r['tran_id']})
            seen.add(k)
    T['the_party_pacs_ads'] = ads
    return T


def as_tsv(rows):
    out = ['\t'.join(rows[0])]
    return '\n'.join(out+['\t'.join(str(v) for v in r.values()) for r in rows])+'\n'


if __name__ == '__main__':
    made = tables(Path(sys.argv[1]))
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent/'tables'
    for n, rs in made.items():
        (out/f'{n}.tsv').write_text(as_tsv(rs), encoding='utf-8')
        print(n, len(rs), sum(r.get('dollars', 0) for r in rs))
