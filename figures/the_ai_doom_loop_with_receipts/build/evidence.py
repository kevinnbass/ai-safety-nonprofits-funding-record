"""Rebuild the ranking and the short source extracts. Supply the saved papers by filename."""
import csv, hashlib, html, io, json, re, sys
from collections import defaultdict
from pathlib import Path
from datetime import datetime
ROOT = Path(__file__).resolve().parents[1]
T = ROOT / 'tables'
RANK = 'recipients_2025_2026.tsv'
PROOF = 'card_evidence.tsv'
RING = 'ring.tsv'

def table(name):
    with (T/name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def serialize(header, rows):
    out = io.StringIO()
    w = csv.writer(out, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_NONE, quotechar=None)
    w.writerow(header)
    w.writerows(rows)
    return out.getvalue()

def ranking():
    pair = table('awards_by_year.tsv')[-2]['period'].split(' and ')
    epoch = table('biggest_ai_awards_2025_2026.tsv')[0]['who']
    records = defaultdict(list)
    for r in table('coefficient_ai_grants.tsv'):
        if r['day'][:4] in pair:
            k = r['grantee']
            records[epoch if k == epoch.split()[0] else k].append(r)
    sums = {k:sum(int(x['dollars']) for x in v) for k,v in records.items()}
    ordered = sorted(sums, key=lambda k:(-sums[k], k))
    return serialize(['rank','who','awards','dollars','records'],
                     [(i,k,len(records[k]),sums[k],', '.join(x['record_id'] for x in records[k]))
                      for i,k in enumerate(ordered,1)])

def papers(folder):
    out = {}
    for row in table('../sources.tsv'):
        b = (folder/row['file']).read_bytes()
        if hashlib.sha256(b).hexdigest()!=row['sha256_of_the_saved_file']:
            raise ValueError(row['file'])
        out[row['source_id']]=b.decode('utf-8')
    return out

def excerpt(raw):
    def plain(s):
        t = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', raw[s])
        return ' '.join(html.unescape(re.sub('<[^>]+>', ' ', t)).split())
    law = plain('S10')
    sec = re.search(r'Section (\d+)\. Frontier AI framework\.',law)[1]
    section, sentence = re.search(r'(\(d\)) (Beginning on .*?requirements of this Section\.)',law).groups()
    act = re.match(r'Public Act [\d-]+',law)[0]
    q = {r['id']:r for r in table('quotations.tsv')}
    assert q['Q11']['words'] in sentence
    post = next(x for x in json.loads(raw['S5']) if x['text']==q['Q6']['words'])
    assert raw['S17'].strip().endswith(post['text'])
    assert datetime.fromisoformat(post['createdAt'].replace('Z','+00:00')).strftime('%B %d, %Y')==q['Q6']['day']
    senate = plain('S19')
    day = datetime.strptime(re.search(r'Published: \w+, (\w+ \d+, \d+)',senate)[1],'%B %d, %Y')
    credit = re.search(r"We've received API credits .*?\.",plain('S15'))[0]
    assert q['Q28']['words'] in senate
    list_date = re.search(r'read on (\w+ \d+, \d+)',table('../sources.tsv')[3]['what'])[1]
    ann = list(csv.DictReader(io.StringIO(raw['S18']),delimiter='\t'))
    return serialize(['item','source','text'],[
        ('title','README.md',(ROOT/'README.md').read_text().splitlines()[0].removeprefix('# ')),
        ('statute','S10',act+' §'+sec+section),
        ('audit','S10',sentence),('signed','S19',day.strftime('%B %-d, %Y')),
        ('release','S19',table('../sources.tsv')[18]['what'].split(',')[0]),
        ('credits','S15',credit),('list_read','S4',list_date),
        ('partner','S18',next(x['words_on_the_page'] for x in ann if x['row']=='A14')),
        ('platform','S17',raw['S17'].split(',')[0]),
        ('scope','S4',table('coefficient_ai_grants.tsv')[0]['label'])])

def ring():
    """Four stops, unrounded amounts and the source of each link."""
    y = [r for r in table('awards_by_year.tsv') if r['period'].isdigit()]
    stock = table('anthropic_stock.tsv')
    late = y[-2]['period']
    ai = table('coefficient_ai_grants.tsv')
    recent = [r for r in ai if r['day'][:4]>=late]
    tb = table('coefficient_to_tarbell.tsv')
    q = {r['id']:r for r in table('quotations.tsv')}
    ev = {r['item']:r['text'] for r in table(PROOF)}
    scope = q['Q25']['who']
    journal = q['Q8']['who']
    def sum_rows(rows):
        return sum(int(r['dollars']) for r in rows)
    def ids(rows):
        return ', '.join(r['record_id'] for r in rows)
    def period(rows):
        return rows[0]['day'] if len(rows)==1 else min(x['day'] for x in rows)[:4]+'–'+max(x['day'] for x in rows)[:4]
    result = []
    for item,r,paper in zip(('financing','offering'),stock[1:],('S14 Q17','S1 Q16 and p. 20')):
        result.append(('stock',item,q['Q5']['who'],r['day'],r['dollars'],paper,r['how']))
    def quote(stop,item,k):
        r = q[k]
        result.append((stop,item,r['who'],r['day'],'',r['source_id']+' '+k,r['words']))
    quote('stock','investor','Q5')
    quote('fund','partner','Q24')
    quote('fund','answer','Q6')
    for key,rows in [('earlier',[r for r in ai if r['day'][:4]<late]),('recent',recent)]:
        result.append(('fund',key,scope,period(rows),sum_rows(rows),'S4',str(len(rows))+' '+ev['scope']+' awards'))
    for row in csv.DictReader(io.StringIO(ranking()),delimiter='\t'):
        if int(row['rank'])>2:break
        result.append(('groups','rank'+row['rank'],row['who'],period(recent),row['dollars'],'S4',row['records']))
    for key,title in [('advocacy','Third-Party AI Auditing & Advocacy'),('testing','AI Evaluation and Testing'),('risks','Global Catastrophic Risks Advocacy')]:
        r=next(x for x in recent if x['title']==title)
        result.append(('groups',key,r['grantee'],r['day'],r['dollars'],'S4',r['record_id']+' '+title))
    overlap = [r for r in tb if r['record_id'] in {x['record_id'] for x in recent}]
    for key,rows in [('reporters',tb),('overlap',overlap)]:
        result.append(('groups',key,journal,period(rows),sum_rows(rows),'S4 and S6',ids(rows)))
    quote('groups','independence','Q8')
    quote('law','endorsement','Q18')
    result.append(('law','audit',q['Q11']['who'],ev['signed'],'','S10 '+ev['statute'],ev['audit']))
    quote('law','lab','Q28')
    quote('law','other_lab','Q29')
    final=table('the_circle.tsv')[-1]
    result.append(('return','unproved',final['from']+' to '+final['to'],'','',final['paper'],final['on_the_card']))
    return serialize(['stop','item','name','when','dollars','source','detail'],result)

if __name__=='__main__':
    contents = {RANK: ranking(), RING:ring(), PROOF: excerpt(papers(Path(sys.argv[1])))}
    for filename, body in contents.items():
        if '--write' in sys.argv:
            (T/filename).write_text(body, encoding='utf-8')
        elif (T/filename).read_text(encoding='utf-8')!=body:
            raise ValueError(filename)
        print(filename, len(body.splitlines())-1, 'rows')
