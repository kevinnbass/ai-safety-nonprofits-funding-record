"""Generate card copy and source pointers from the original rows and the checked excerpts."""
import csv,io,sys
from datetime import date
from pathlib import Path
O=Path(__file__).resolve().parents[1]
T=O/'tables'
def rows(filename):
    with (T/filename).open(encoding='utf8') as f:
        return list(csv.DictReader(f,delimiter='\t'))
def tables():
    people=rows('where_the_36_are.tsv')
    counts={x['where_today']:int(x['people']) for x in rows('counts.tsv')}
    pages=rows('team_pages.tsv')
    source={r['source_id']:r for r in rows('../sources.tsv')}
    dates={next(i for i,s in source.items() if s['address']==r['address']):date.fromisoformat(r['day'])
           for r in rows('days.tsv') if len(r['day'])==10}
    dates['S1']=date.fromisoformat(pages[0]['day'])
    e={r['id']:r['words'] for r in rows('excerpts.tsv')}
    q={r['id']:r['words'] for r in rows('quotations.tsv')}
    assert q['Q4']==e['policy'] and q['Q1'] in e['trust']
    f=q['Q1'].split(':')[0]
    long=q['Q1'].split('of the ')[-1]
    arc=pages[0]['whose_page']
    metr,_,an,gov,bills,donors,other,unknown=counts
    oa=e['board'].split(' to the ')[-1].removesuffix(' Board')
    org=oa.split()[0]
    institute=next(r['what'].split('at the ')[-1] for r in rows('days.tsv') if r['address']==source['S25']['address'])
    team=e['split'].split(' is ')[0]
    secure=source['S33']['what'].split(',')[0]
    report_date=date.fromisoformat(source['S18']['saved']).strftime('%b. %d, %Y')
    trust=source['S22']['what'].split(', ')[1]
    policy=source['S23']['what'].split(', ')[1]
    model=q['Q5'].split()[0]
    people_at=lambda key:[r for r in people if r['where_today']==key]
    n=len(people)
    tech,ops=[sum(k in r['as'] for r in people_at(metr)) for k in ['technical','operations']]
    leaders=counts[metr]-tech-ops
    researchers=sum(r['as'].startswith('researcher') for r in people_at(arc))
    extra=[r for r in people if r['where_today']!=arc and
           ('still '+arc in r['as'] or 'still on '+arc in r['as'])]
    eng=sum('engineer' in r['as'] for r in people_at(other))
    career=next(r['paper'].split(', Meet')[0] for r in people_at(other) if 'Meet the team' in r['paper'])
    career_n=sum(career in r['as'] for r in people_at(other))
    assert all('technical staff' in r['as'] for r in people_at(an))
    flow=[]
    def branch(key,label,detail,refs):
        flow.append((key,counts[key],label,detail,','.join(r['row'] for r in people_at(key)),refs))
    branch(metr,metr+', which tests AI',f'{leaders} leaders, {tech} technical staff, {ops} in operations','S4 S7–S13 S18')
    branch(an,an,'Technical staff','S10 S20 S36 and desk rows')
    branch(gov,gov,'Work on AI for a government office','desk rows')
    branch(bills,secure+', which backs AI bills',f'Policy director and {arc} treasurer','S17 S33 S35')
    branch(donors,'Adviser to AI donors','“'+q['Q19']+'”','S15 S34')
    branch(arc,'At '+arc,f'{f}, {researchers} researchers and a board member','S17 S27')
    branch(other,'Other jobs',f'{eng} engineers, {career_n} at {career} and {counts[other]-eng-career_n} others','S17 S19 S32 and desk rows')
    branch(unknown,'Employer unknown',f'As of {report_date}','unresolved, S18 review date')
    def month(i):return dates[i].strftime('%b. %Y').replace('Sep.', 'Sept.')
    def full(i):return dates[i].strftime('%B %d, %Y')
    steps=[
        ('S1',arc+' lists '+f.split()[-1]+' as a researcher.'),
        ('S22',an+' lists '+f.split()[-1]+' as a trustee.'),
        ('S25 S22','Leaves the trust. Named head of AI safety at the '+institute+'.'),
        ('S27','Back leading '+arc+'. One day a week in government.'),
        ('S28',oa+' board. Nonvoting observer at '+org+'.')]
    timeline=[(month(k.split()[0]),label,k) for k,label in steps]
    page=rows('strips.tsv')[0]['page']
    proof=[
        (an+'’s trust',trust,e['trust'],f,'It can choose some board members.','S22'),
        (an+'’s first scaling policy',policy.replace('Policy ','Policy v')+', p. '+page,e['policy'],'','It also cites government proposals.','S23'),
        (team+' announces a split',metr+' • Spin-off announcement',e['split']+' | '+e['stay'],'spinning out from '+arc,'It had already tested '+model+'.','S24 S21')]
    years=pages[0]['day'][:4]+'–'+pages[-1]['day'][:4]
    cut=dates['S26']
    names=counts[arc]+len(extra)
    copy=[
        ('title_left','One nonprofit’s people now sit at','S28'),
        ('title_right',f'{metr}, {an}, {org} and in government.','flow S28'),
        ('subtitle',f'{n} people on {len(pages)} team pages of the {long} ({arc}) and its test team, {years}','S1–S16'),
        ('flow',f'{counts[metr]} at {metr} were on {arc}’s test team','S4 S7–S13 S18'),
        ('total',str(n),'where_the_36_are'),
        ('origin',arc+' + '+team,'S1 S4'),
        ('who','Staff, advisers and directors','S1–S16'),
        ('overlap',f'{arc} still lists {names}','S17'),
        ('note_refs',','.join(r['row'] for r in extra),'where_the_36_are'),
        ('note',f'{counts[arc]} at {arc}, plus its treasurer and a director listed elsewhere.','rows '+','.join(r['row'] for r in extra)+' S17 S32 S33'),
        ('day','One day, '+full('S22'),'S22 S23 S24'),
        ('timeline',f'{arc} founder {f} joined the {oa} board','S1 S17 S22 S28'),
        ('recusal',f'The Foundation says {f.split()[-1]} will sit out all {org} matters and model evaluations in government.','S28 Q11'),
        ('limit',f'{metr}, {arc}’s test team until {cut.year}, reports no AI company funding but uses free tokens.','S18 S24 S26'),
        ('limit2',f'{arc} transferred assets on {full("S26")}. Some job records are from {min(r["day_of_the_paper"][:4] for r in people if r["day_of_the_paper"])}.','S26 where_the_36_are'),
        ('sources',f'Sources   {arc}, {metr}, {an}, {source["S25"]["what"].split(",")[0]}, {f}, {oa}, job records.','S1–S36')]
    return {'flow.tsv':('key people label detail rows sources',flow),
            'passages.tsv':('heading paper text mark context sources',proof),
            'timeline.tsv':('month event sources',timeline),
            'card.tsv':('key text sources',copy)}
def generate(write=False):
    for name,(header,items) in tables().items():
        buf=io.StringIO()
        w=csv.writer(buf,delimiter='\t',lineterminator='\n')
        w.writerow(header.split());w.writerows(items)
        if write: (T/name).write_text(buf.getvalue(),encoding='utf8')
        elif (T/name).read_text(encoding='utf8')!=buf.getvalue(): raise ValueError('changed table '+name)
if __name__=='__main__':
    generate(sys.argv[1:]==['--write'])
