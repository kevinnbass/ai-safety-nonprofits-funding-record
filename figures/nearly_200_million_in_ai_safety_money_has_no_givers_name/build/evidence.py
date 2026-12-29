"""Recreate the card evidence from hash-checked files named in sources.tsv.
--extract DIR requires the original files and beautifulsoup4. Otherwise offline.
The files in papers contain selections only, with no additional donor names.
"""
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
O = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(O / 'build'))
import compute

P = O / 'papers'
with (O/'sources.tsv').open(encoding='utf8') as f:
    sources = {s['source_id']: s for s in csv.DictReader(f, delimiter='\t')}


def raw(root, key):
    s = sources[key]
    data = (root / s['file']).read_bytes()
    if hashlib.sha256(data).hexdigest() != s['sha256_of_the_saved_file']:
        raise ValueError('File hash mismatch ' + key)
    return data


def extract(root):
    from bs4 import BeautifulSoup
    # Header fields and the complete, unaltered RecipientTable fragment.
    xml = raw(root, 'S250').decode()
    ein, = {r['ein'] for r in compute.table('returns.tsv') if r['group'].startswith('Horizon ')}
    pos = xml.index('<RecipientEIN>' + ein + '</RecipientEIN>')
    a = xml.rindex('<RecipientTable>', 0, pos)
    b = xml.index('</RecipientTable>', pos) + len('</RecipientTable>')
    assert xml.rindex('<IRS990ScheduleI ', 0, a) < a < b < xml.index('</IRS990ScheduleI>')
    assert xml.count('<RecipientEIN>' + ein + '</RecipientEIN>') == 1
    print('XML lines', xml.count('\n', 0, a)+1, xml.count('\n', 0, b)+1)
    (P/'S250.xml').write_bytes(xml[a:b].encode())
    def save(key, lines):
        (P/(key+'.txt')).write_text('\n'.join(lines)+'\n', encoding='utf8')
    def tags(xml, fields):
        return [re.search(f'<{k}>[^<]+</{k}>', xml)[0] for k in fields.split()]
    save('S250', tags(xml, 'ReturnTs TaxPeriodBeginDt TaxPeriodEndDt ReturnTypeCd') + tags(xml.split('<Filer>')[1],'BusinessNameLine1Txt')
         + [re.search('<IRS990ScheduleI [^>]+>', xml)[0]])
    for key in ['S129','S345']:
        save(key, tags(raw(root,key).decode(), 'ReturnTs EIN TaxPeriodEndDt CYContributionsGrantsAmt'
                       + (' AmendedReturnInd' if key=='S345' else '')))
    for key in ['S343','S344','S339','S340']:
        soup = BeautifulSoup(raw(root,key),'html.parser')
        text = ' '.join(soup.stripped_strings)
        if key.startswith('S34') and key!='S340':
            lines = [soup.h1.get_text(),soup.time.get_text()]
            if key=='S343':
                lines.append(re.search('Both of our donations .*?local office[.]',text)[0])
        elif key=='S339':
            lines = [re.search('our largest donor by far[^.]+[.]',text)[0]]
        else:
            lines = [re.search('A tax-exempt organization is generally .*?annual return',text)[0],
                     re.search('This general exclusion .*?Internal Revenue Code[.]',text)[0]]
        save(key,lines)


def lines(key):
    return (P/(key+'.txt')).read_text(encoding='utf8').splitlines()


def fields(key):
    return {ET.fromstring(x).tag: ET.fromstring(x).text for x in lines(key) if '</' in x}


def evidence():
    h = fields('S250')
    row = ET.parse(P/'S250.xml').getroot()
    recipient = row.findtext('RecipientBusinessName/BusinessNameLine1Txt')
    grant, = [r for r in compute.table('payments.tsv') if r['paper']==sources['S250']['address']
              and r['group'].upper()==recipient]
    assert grant['payer']==h['BusinessNameLine1Txt'] and grant['kind'].startswith('fund of ')
    assert grant['dollars']==row.findtext('CashGrantAmt') and grant['purpose']==row.findtext('PurposeOfGrantTxt')
    assert grant['payer_period_begin']==h['TaxPeriodBeginDt'] and grant['payer_period_end']==h['TaxPeriodEndDt']
    assert {r['ein'] for r in compute.table('returns.tsv') if r['group']==grant['group']}=={row.findtext('RecipientEIN')}
    result = []
    def add(key, **data):
        result.extend([[key,k,v] for k,v in data.items()])
    add('S250',payer=grant['payer'].title(),recipient=recipient,group=grant['group'],
        cash=grant['dollars'],purpose=grant['purpose'],date=h['ReturnTs'][:10],
        form=h['ReturnTypeCd'],schedule=lines('S250')[-1].split()[0].split('Schedule')[1],
        start=grant['payer_period_begin'],end=grant['payer_period_end'])
    for key in ['S344','S343']:
        title,date,*note=lines(key)
        company,recipient=title.split(' is donating ')[0],title.split(' to ')[1]
        assert recipient in {r['group'] for r in compute.table('groups.tsv')}
        add(key,company=company,beneficiary=recipient,amount=re.search(r'\$[\d,]+ million',title)[0],
            date=datetime.strptime(date,'%b %d, %Y').date().isoformat())
        if note:
            assert 'cannot be used to influence the election' in note[0]
            add(key,restriction=note[0])
    assert 'largest donor by far' in lines('S339')[0]
    add('S339',excluded=sources['S339']['what'].split(',')[0],statement=lines('S339')[0])
    add('S340',disclosure=lines('S340')[0],exceptions=lines('S340')[1])
    for key in ['S129','S345']:
        v=fields(key)
        org, = [r for r in compute.table('returns.tsv') if r['ein']==v['EIN'] and r['period_end']==v['TaxPeriodEndDt']]
        assert (v['CYContributionsGrantsAmt']==org['contributions'] if key=='S129' else v['AmendedReturnInd']=='X')
        add(key,group=org['group'],date=v['ReturnTs'][:10],contributions=v['CYContributionsGrantsAmt'])
    return result


if __name__=='__main__':
    if '--extract' in sys.argv:
        extract(Path(sys.argv[sys.argv.index('--extract')+1]))
    rows = evidence()
    if '--write' in sys.argv:
        with (O/'tables/evidence.tsv').open('w', encoding='utf8', newline='') as f:
            csv.writer(f,delimiter='\t',lineterminator='\n').writerows([['source','field','value']]+rows)
    assert [list(x.values()) for x in compute.table('evidence.tsv')]==rows
    print('evidence: PASS')
