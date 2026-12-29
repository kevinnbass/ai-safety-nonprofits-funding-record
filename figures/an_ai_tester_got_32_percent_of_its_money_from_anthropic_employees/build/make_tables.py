"""Derive the card tables. Optional --papers checks the saved originals by name and hash."""
from pathlib import Path
from datetime import datetime
import argparse, csv, hashlib, io, re, sys

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT/'tables'

def read(name):
    p = ROOT/'sources.tsv' if name=='sources' else TABLE/(name+'.tsv')
    with p.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE))

def short(day):
    t=datetime.strptime(day,'%B %d, %Y')
    return t.strftime('%b. ')+str(t.day)+t.strftime(', %Y')

def derive():
    sources={z['source_id']:z for z in read('sources')}
    quotes={z['id']:z['words'] for z in read('quotations')}
    extra={z['source_id']:z['excerpt'] for z in read('excerpts')}
    revenue=read('revenue_2025')
    returns=read('return_2025')
    testers=read('testers')
    reports=read('reports_on_claude')
    total=int(returns[-1]['dollars'])
    items=[]
    for z in revenue:
        p=int(z['percent'])
        items.append([z['whose'],p,(total*p+50)//100,format(total*p/100_000_000,'.2f'),f'about ${total*p/100_000_000:.2f} million','S1 + S3'])
    assert sum(r[2] for r in items)==total and sum(round(float(r[3])*100) for r in items)==round(total/10000)
    yield 'split', ['whose','percent','estimated_dollars','millions','label','source_ids'],items

    # One finding per page. Keep the page and supporting text for the README and audit.
    field=[]
    lab,other=(r[0].split()[0] for r in items[:-1])
    for t in testers:
        k=t['source_id']
        page={'S1':'Independence and Transparency Policy','S6':'Conflict of interest policy',
              'S7':'About','S8':'Youth AI Safety Institute · About','S15':'About',
              'S16':'Transparency','S17':'Transparency','S18':'Funders and Partners',
              'S19':'Apollo Research is becoming a PBC','S21':'Donate','S22':'About'}.get(k,'Front page')
        name=t['tester'].split(', ')[0]
        w=t['its_words']
        if k=='S1':
            note=f'{items[0][1]}% from {lab} staff, {items[1][1]}% from {other} staff'
        elif k=='S6':
            note='Refuses gifts from frontier labs and their staff'
        elif k=='S7':
            note='Lists lab employees and alumni as donors'
        elif k=='S8':
            note=f'Youth institute lists {extra[k].split()[-1]} as a funder'
        elif k=='S15':
            note='Takes no money from frontier AI companies'
        elif k=='S16':
            cap=re.search(r'\d+%',w)[0]
            note=f'Caps revenue from for-profit AI labs at {cap}'
        elif k=='S17':
            note='Names gifts of '+re.search(r'\$[0-9,]+',w)[0]+' and more, gives no share'
        else:
            note='no number found'
        detail={'S1':'Takes unrestricted gifts from lab employees',
                'S18':'Relies on charitable donations',
                'S19':'Names investors in its seed round',
                'S22':'Reports backing from investors'}.get(k,note if note!='no number found' else 'No mention of staff gifts found')
        if k=='S17':
            detail='Lists donations of '+re.search(r'\$[0-9,]+',w)[0]+' or more'
        field.append([name,page,note,detail,k])
    yield 'field',['tester','page','finding','funding_note','source_id'],field
    tests=[]
    for r in reports:
        k=r['source_id']
        finding=r['what_it_found']
        pct=re.findall(r'\d+%',finding)
        if k=='S9':
            model=finding.split('from Claude ')[1].split(' in')[0]
            a,b='Harmful answers',f'Attacks drew harmful answers from {model} on {pct[0]} of tasks.'
        elif k=='S10':
            a,b='User identity','Answers changed when a user seemed to be a known AI researcher.'
        elif k=='S11':
            model=finding.split(', ')[1].split(' and ')[0]
            a,b='Mental health',f'{model} reinforced delusions and mania in simulated conversations.'
        elif k=='S12':
            model=finding.split('Claude ')[1].split(' helped')[0]
            a,b='Manipulation',f'{model} helped identify, locate or monitor someone in {pct[0]} of cases.'
            k+=' + S13'
        elif k=='S14':
            a,b='Automated testing',f'{lab} allowed testing but flagged test accounts.'
        tests.append([short(r['day']),a,b,k])
    yield 'tests',['published','topic','finding','source_ids'],tests
    name=testers[0]['tester']
    staff=items[0][0]
    year=quotes['Q2'].split(', ')[1]
    day=short(sources['S1']['what'].split('last updated ')[1])
    tax=sources['S3']['what'].split(', ')[1].split(' for')[0]
    claude=reports[0]['what_it_found'].split('from ')[1].split()[0]
    # Product name as printed in S11. Its occurrence is checked in count.py.
    chat=extra['S11']
    office=sources['S12']['what'].split(', ')[1].split(' Collaboration')[0]
    cents=sum(r[1] for r in items[:-1])
    words={1:'one',2:'two'}
    labs=words[len(items)-1]
    disclosed=words[sum(t['prints_their_share'].startswith('yes') for t in testers)]
    titles=[
        ('headline',f'An AI tester got {items[0][1]}% of its money from {staff}','S1'),
        ('deck',f'{name} tests {claude} and {chat}. Its {year} revenue was ${total:,}.','S3 + S11'),
        ('funds',f'Employees of {labs} labs gave {cents} cents of every dollar','S1'),
        ('compare',f'Only {disclosed} of {len(field)} testers prints the number','testers.tsv'),
        ('measure','Revenue share from lab staff on pages checked','testers.tsv'),
        ('refusal',f'{testers[1]["tester"]} allows gifts from public grantmakers if employee donors stay out of grant decisions.','S6 note 16'),
        ('proof','In its own words','S1'),
        ('credit',name+'  ·  '+sources['S1']['what'].split(', ')[1]+'  ·  '+day,'S1'),
        ('reports',f'What it found in {claude}','reports_on_claude.tsv'),
        ('report_credit',f'{len(tests)} reports by date','reports_on_claude.tsv'),
        ('caution','Estimates assume the same revenue base. A missing figure needn’t mean zero.','S1 + S3 + testers.tsv'),
        ('sources',f'{name} policy and reports, {tax}, {office} report and testers’ pages checked '+short(datetime.fromisoformat(sources['S1']['saved']).strftime('%B %d, %Y'))+'.','sources.tsv'),
        ('effect','No evidence here that gifts changed findings.','LIMITS.md')]
    yield 'captions',['part','text','support'],titles

def generated():
    for n,head,data in derive():
        f=io.StringIO()
        writer=csv.writer(f,delimiter='\t',lineterminator='\n',quoting=csv.QUOTE_NONE,quotechar=None)
        writer.writerows([head]+data)
        yield TABLE/(n+'.tsv'),f.getvalue().encode()

def check_papers(folder):
    for z in read('sources'):
        b=(Path(folder)/z['file']).read_bytes()
        if hashlib.sha256(b).hexdigest()!=z['sha256_of_the_saved_file']:
            raise ValueError(z['source_id']+' differs from saved paper')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--papers',type=Path)
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    if args.papers:check_papers(args.papers)
    for path,data in generated():
        if args.write:path.write_bytes(data)
        elif path.read_bytes()!=data:sys.exit('Changed table '+path.name)
        print(path.name)
