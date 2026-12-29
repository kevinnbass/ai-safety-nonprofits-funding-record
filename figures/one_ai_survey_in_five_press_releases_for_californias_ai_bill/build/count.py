"""Check the published files without writing. Optional checks use local evidence only."""
import argparse, re, sys
from pathlib import Path
from collections import Counter
from datetime import date
from decimal import Decimal
from hashlib import sha256
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import ROOT,T,extract,index,norm,require,sources,table

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def check_post(path,q,title):
    s=path.read_text()
    require(s.splitlines()[0]==title,'post title')
    # The post uses straight quotation marks both inside the sentence and around it.
    passages=[r['post_words'] for r in q.values() if r['post_words']]
    for passage in sorted(passages,key=len,reverse=True):
        v='"'+passage.replace('“','"').replace('”','"')+'"'
        require(s.count(v)==1,'post quotation '+v)
        s=s.replace(v,'')
    require('"' not in s,'unlisted post quotation')
    urls=re.findall(r'https://\S+',s)
    ids=['S20','S05','S06','S07','S08','S09','S11','S04',None,'S21','S22','S10']
    for u,k in zip(urls,ids,strict=True):
        if k:
            require(u==index[k]['address'],'post URL '+k)
        else:
            require(u.endswith('/figures/one_ai_survey_in_five_press_releases_for_californias_ai_bill/tables/awards.tsv'),'post award URL')
    require(digest(path)=='f2ea825297518b80835c83456d5a60d77041ee150ee9b81f53145490db210e5a','post changed since comparison')
    print(len(passages),'post quotations and titles, all references and post hash verified.')

def check(args):
    page,limits,alt=[(ROOT/f).read_text() for f in ('README.md','LIMITS.md','ALT.txt')]
    require(limits.startswith('# What this page does not show\n') and len(alt)<1000,'limits or alt')
    require('](CARD.png)' in page.split('\n\n')[1] and '[What this page does not show](LIMITS.md)' in page.split('\n\n')[2],'page order')
    require('## How to check it' in page and not re.search(r'\b(draft|unpublished)\b',page+limits+alt,re.I),'page copy')
    require(len(index)==25 and digest(ROOT/'sources.tsv')=='ee3a228095ff39e8c7f7d6f2bf37c2f60e0143d10be5feb99ae0d3a50ce838b8','source index')
    for u in re.findall(r'\]\(([^)]+)\)',page+limits):
        if u.startswith('https://'):
            require(u in {r['address'] for r in index.values()} or u=='https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/ai_safetys_biggest_donors_gave_politics_159_million_republicans_got_0','URL '+u)
        else:
            require((ROOT/u).is_file(),'link '+u)
    require(all('(tables/'+f.name+')' in page for f in T.glob('*.tsv')),'table links')
    c={r['item']:r['text'] for r in table('card.tsv')}
    require(page.startswith('# '+c['title']+'\n') and c['subtitle'] in page,'page heading')
    q={r['id']:r for r in table('quotations.tsv')}
    for k,v in q.items():
        require(v['source'] in index and v['highlight'] in v['words'] and v['post_words'].lower() in v['words'].lower(),'quotation '+k)
    for passage in re.findall('“([^”]+)”',page+limits+alt)+re.findall('^> (.+)$',page,re.M):
        require(any(passage in r['words'] for r in q.values()),'missing quotation '+passage)
    a=table('awards.tsv')
    require(len(a)==len({r['record'] for r in a})==10,'unique awards')
    grant,=[r for r in a if r['record']=='15548']
    require(grant==dict(record='15548',grantee='AI Impacts',title=q['survey']['words'],dollars='345000',
                        day='2023-08-02',day_published='2023-09-08') and c['survey_record']=='15548','survey award 15548 must be $345,000 on 2023-08-02')
    require(all(date.fromisoformat(r['day'])<=date.fromisoformat(r['day_published']) for r in a),'award dates')
    require(a==sorted(a,key=lambda r:(r['grantee'],r['day'])),'award order')
    def total(rows):
        return sum(int(r['dollars']) for r in rows)
    ai=[r for r in a if r['grantee']=='AI Impacts']
    center=[r for r in a if r['grantee']=='Center for AI Safety']
    require((len(ai),total(ai),len(center),total(center))==(6,1511893,4,12485288),'award totals')
    require(center[-1]['title']==q['exit']['words'] and center[-1]['day_published']=='2025-01-24','exit grant')
    paid=table('payments.tsv')
    require(len(paid)==3 and all(r['status']=='PF-paid' for r in paid) and total(paid)==11052288,'tax payments')
    require(Counter(t['dollars'] for t in paid)==Counter(r['dollars'] for r in center if r['title'].startswith('General Support')),'general support match')
    survey=table('survey_payments.tsv')
    require([(r['dollars'],r['purpose']) for r in survey]==[('195000','SURVEY ON PROGRESS IN AI'),('75000','SURVEY ON PROGRESS IN AI')] and '$195,000 and $75,000' in page and total(survey)==270000,'survey payments')
    officers=table('officers.tsv')
    require([(r['role'],int(Decimal(r['hours_per_week'])),r['related_entity']) for r in officers]==
            [('Executive Dir.',40,'false'),('President',5,'false')],'Part VII')
    require(c['area_total']=='1169904275' and f"${int(c['area_total']):,}" in limits,'program sum')
    print('AI Impacts $1,511,893. Center $12,485,288 in awards. Returns $11,052,288 paid.')
    releases=table('press_releases.tsv')
    require([r['day'] for r in releases]==['2024-'+s for s in ('05-21','06-19','08-15','08-29','09-29')],'release dates')
    visible=total([r for r in center if r['day_published']<releases[0]['day']])
    require(visible==10618729 and f'${visible:,}' in limits and max(r['day'] for r in a)<releases[0]['day'] and
            releases[-1]['day']<center[-1]['day_published'],'publication order')
    for r in releases:
        require(r['address']==index[r['source']]['address']==index[r['html']]['address'] and
                r['day']==index[r['source']]['date']==index[r['html']]['date'],'release source')
        require(r['title']==q['title_'+r['day']]['words'] and r['sentence']==q['release_'+r['day']]['words']==releases[0]['sentence'],'release text')
        require((r['funder_named'],r['links_to_the_paper'],r['target'])==('no','yes',index['S11']['address']),'funding or link')
    require('> '+releases[0]['sentence'] in page,'release block quote')
    worries=table('worries.tsv')
    expected=['86','79','73','73','71','47']+['']*5
    require([r['share_pct'] for r in worries]==expected and sorted(int(r['item']) for r in worries)==list(range(1,12)),'scenario shares')
    require([r['scenario'] for r in worries if r['in_releases']=='yes']==[q['tools']['words']],'quoted scenario')
    for r in worries:
        if r['share_pct']:
            require((r['paper_words']==r['card_label'] or r['measure']=='important concern') and any(r['paper_words']==v['words'] for v in q.values()),'bar wording')
        else:
            require(r['scenario'].startswith(r['paper_words']),'scenario wording')
    require(worries[5]['measure']=='important concern' and '47% of our respondents' in q['jobs']['words'],'journal qualification')
    require([c[k] for k in 'number response scenario_n safety_n priority optimistic subset threshold low high cutoff'.split()]
            ==['2,778','15%','1,345','1329','70','68.3','48','5','37.8','51.4','10'],'abstract and sample sizes')
    pace=table('pace.tsv')
    require(all(r['answer']+' '+r['share_pct']+'%' in q['speed_values']['words'] for r in pace),'pace labels')
    rates=[Decimal(r['share_pct']) for r in pace]
    require((sum(rates[:2]),rates[2],sum(rates[3:]),sum(rates))==tuple(map(Decimal,['34.7','26.9','38.4','100'])),'speed table')
    print('Five identical sentences, five links, zero named funders. Eleven scenarios, five bars with one measure.')
    if args.papers or args.extra:
        require(args.papers and args.extra,'supply both --papers and --extra')
        raw=sources(args.papers,args.extra)
        for name,s in extract(raw).items():
            require((T/name).read_bytes()==s.encode(),name+' differs from reconstruction')
        pages=raw['S11'].rstrip().split('\f')
        require(len(pages)==39 and q['funding']['words'] in pages[24],'funding page')
        require('co-founded Facebook' in raw['S04'] and 'Cari Tuna' in raw['S04'],'donor profile')
        print(len(raw),'source hashes, HTML destinations, officer match, quotations and reconstructed tables verified.')
    if args.post:
        check_post(args.post,q,c['title'])
    import draw_card as art
    im=art.draw()
    art.check_layout()
    require(im.size==(3000,3744) and art.end-art.start>im.height/2,'figure geometry')
    words=norm(' '.join(art.labels))
    require(words.startswith(c['title']+' '+c['subtitle']) and c['foot'] in words,'title and foot')
    for v in [q[k]['words'] for k in ['risk','question','funding']]+[releases[0]['sentence']]:
        require('“'+v+'”' in words,'figure quote '+v)
    for r in releases:
        require(art.when(r,True)+' '+r['title'] in words,'release on figure')
    require(all(r['card_label'] in words for r in worries),'all scenarios shown')
    spans={k:(x,y) for k,x,y in art.bars}
    require(len(spans)==len(art.bars)==18,'number of bars')
    for r in a:
        x,y=spans[r['record']]
        require(abs((y-x)/int(r['dollars'])-660/5160000)<1e-10 and art.when(r) in words and
                f"${int(r['dollars']):,}" in words,'dollar scale or label '+r['record'])
    values={'worry'+r['item']:(0,int(r['share_pct'])) for r in worries if r['share_pct'] and r['measure']!='important concern'}
    values.update(safety=(0,70),optimists=(0,68.3),risk=(37.8,51.4))
    for k,(lo,hi) in values.items():
        for point,pct in zip(spans[k],(lo,hi)):
            require(abs((point-art.L)*100/(art.R-art.L)-pct)<1e-7,'percentage scale '+k)
    art.compare(im)
    print('Three pixel matches. Minimum type',min(s for _,_,s in art.boxes),'px. ALT',len(alt),'characters.')
    lines=(ROOT/'MANIFEST.sha256').read_text().splitlines()
    hashes={path:h for h,path in (line.split('  ',1) for line in lines)}
    files={f.relative_to(ROOT).as_posix() for f in ROOT.rglob('*') if f.is_file() and '__pycache__' not in f.parts and f.name!='MANIFEST.sha256'}
    require(len(lines)==len(hashes) and files==set(hashes),'manifest contents')
    for name in sorted(files):
        path=ROOT/name
        require(digest(path)==hashes[name],'manifest mismatch '+name)
        if path.suffix in ('.txt','.md','.tsv','.py'):
            require(not any('/'+k+'/' in path.read_text() for k in ('home','mnt','tmp')),'local path '+name)
    print(len(files),'manifest entries verified.')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--check',action='store_true')
    for field in ['papers','extra','post']:
        ap.add_argument('--'+field,type=Path)
    try:
        check(ap.parse_args())
    except Exception as exc:
        print('FAULT',exc)
        print('count: FAIL')
        sys.exit(1)
    print('count: PASS')
