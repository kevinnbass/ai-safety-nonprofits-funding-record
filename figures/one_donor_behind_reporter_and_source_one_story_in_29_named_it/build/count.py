"""Check this entry without writing files. All optional evidence is local."""
from pathlib import Path
from datetime import date
from collections import Counter
from math import comb
from hashlib import sha256
import argparse, re, sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import ROOT,T,index,require,table,gap,counts,straight,group_stories,sources,extract

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def total(rows):
    return sum(int(r['dollars']) for r in rows)

def check_post(path,c,q,articles):
    post=path.read_text()
    require(post.splitlines()[0]==c['title'],'post heading')
    base='https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/blob/main/figures/one_donor_behind_reporter_and_source_one_story_in_29_named_it/tables/'
    destinations=['stories.tsv','S39','awards.tsv','S07','S14','S45','pairs.tsv','S40','S36']
    require(re.findall(r'https://\S+',post)==[index[t]['address'] if t in index else base+t
            for t in destinations],'post references')
    titles=[straight(r['headline']) for r in articles if r['source'] in ('S14','S36')]
    for phrase in re.findall('"([^"]+)"',post):
        require(any(phrase.startswith(t.rstrip('…')) for t in titles) or phrase in ['About','Ethics and Standards'] or
                any(phrase.lower() in straight(r['words']).lower() for r in q.values()),'post quotation')
    require(digest(path)=='fb90a15a50847dd6beb17228f8b1a568a89fa2ad2a11598a3f8ba157382da792','post changed since review')
    print('Post version, quoted words and nine destinations verified.')

def check(args):
    page,limits,alt=[(ROOT/f).read_text() for f in ('README.md','LIMITS.md','ALT.txt')]
    c={r['item']:r['text'] for r in table('card.tsv')}
    require(limits.startswith('# What this page does not show\n') and len(alt)<1000,'limits or ALT')
    require(page.startswith('# '+c['title']+'\n') and c['subtitle'] in page and
            '](CARD.png)' in page.split('\n\n')[1] and '[What this page does not show](LIMITS.md)' in page.split('\n\n')[2],'heading or order')
    require('## How to check it' in page and not re.search(r'\b(draft|unpublished)\b',page+limits+alt,re.I),'page copy')
    require(digest(ROOT/'sources.tsv')=='cde61ece627e7114a9aa65af46c6c67f2ce8cb3cb08bb3ae2dbe5f770317993b','source index')
    for u in re.findall(r'\]\(([^)]+)\)',page+limits):
        require(u in {r['address'] for r in index.values()} if u.startswith('https://') else (ROOT/u).is_file(),'link '+u)
    require(all('(tables/'+p.name+')' in page for p in T.glob('*.tsv')),'table links')
    q={r['id']:r for r in table('quotations.tsv')}
    require(all(index[r['source']]['address']==r['address'] for r in q.values()),'quotation sources')
    for quote in re.findall('“([^”]+)”',page+limits+alt):
        require(any(quote in r['words'] for r in q.values()),'unlisted quotation')
    require(len(q['epoch']['words'].split())==7 and len(q['shared']['words'].split())==3,'story extracts')
    a=table('awards.tsv')
    require([r['record'] for r in a]==['16424','28264','28351','37845','40838'],'award records')
    require([int(r['dollars']) for r in a[1:4]]==[816000,2888000,1587930],'center awards')
    require([r['day'] for r in a[1:]]==['2024-11-17','2025-03-06','2025-07-15','2026-02-11'],'center dates')
    require(a[-1]['dollars']=='16810000','award 40838 must be $16,810,000')
    require([r['in_center_total'] for r in a]==['no']+['yes']*4 and
            a[0]['grantee']=='Training for Good' and a[0]['dollars']=='999000' and
            all(r['grantee']==c['center'] for r in a[1:]) and total(a[1:])==22101930,'center total')
    require(all(date.fromisoformat(r['day'])<=date.fromisoformat(r['day_published']) for r in a),'award dates')
    m=table('institute_awards.tsv')
    require(len(m)==5 and total(m)==14756250 and [int(r['day'][:4]) for r in m]==list(range(2016,2021)),'institute awards')
    paid=table('payments.tsv')
    require([int(r['dollars']) for r in paid]==[195000,75000,1100000,1680746,280000] and
            all(r['purpose']==q['survey']['words'] for r in paid[:2]) and paid[-1]['purpose']==q['advocacy']['words'],'filings')
    require([r['used_in_stories'] for r in paid]==['no','no','yes','yes','yes'],'survey exclusion')
    require(all(r['source']=='S44' and r['payer']=='GOOD VENTURES FOUNDATION' and
                r['year_end']=='2024-06-30' for r in paid[:3]),'foundation')
    require(all(r['source']=='S45' and r['payer']=='COEFFICIENT GIVING ACTION FUND' and
                r['year_end']=='2025-12-31' for r in paid[3:]),'action fund')
    sage,=table('sage.tsv')
    require(sage['return']==paid[2]['filing'] and sage['dollars']==paid[2]['dollars'] and
            sage['receiver']==paid[2]['recipient'] and sage['status']=='PF-paid','Sage payment')
    print('Four center awards $22,101,930. Training for Good excluded. Institute awards $14,756,250.')
    rows=table('stories.tsv')
    groups=group_stories(rows)
    articles=[next(iter(g.values())) for g in groups]
    for r in articles:
        quoted=sum(len(x['words'].split()) for x in q.values() if x['source']==r['source'])
        require(len(r['headline'].split())+quoted<=15,'excerpt length')
    require(len(rows)==37 and len(articles)==len({r['story_id'] for r in articles})==29 and
            len({r['group'] for r in rows})==12 and len({r['newsroom'] for r in rows})==11,'story counts')
    require([r['day'] for r in rows]==sorted(r['day'] for r in rows) and
            (rows[0]['day'],rows[-1]['day'])==('2025-09-18','2026-11-19'),'story dates')
    for g in groups:
        for k in 'day newsroom headline address tarbell_on_author_page tarbell_on_story_page group_funder_named source profile_id story_id other_writers_on_byline card_groups card_newsroom'.split():
            require(len({r[k] for r in g.values()})==1,'inconsistent '+k)
    for r in rows:
        src=index[r['source']]
        require((r['address'],r['day'])==(src['address'],src['date']) and
                int(r['dollars_before_day'])>0,'address, day or amount')
        require(r['tarbell_on_author_page']=='yes' and all(r[k] in ('yes','no') for k in
                ['tarbell_on_story_page','group_funder_named','other_writers_on_byline']),'credit flags')
        if r['group']==m[0]['grantee']:
            require(r['basis']=='awarded, 2016 to 2020' and r['funding_source']=='S04'
                    and not r['last_return_year_ended'] and not r['purpose_in_filing']
                    and all(a['day']<r['day'] for a in m),'institute basis')
            require(int(r['dollars_before_day'])==total(m),'institute amount must equal five awards')
            continue
        require(r['basis']=='paid, by tax returns' and
                date.fromisoformat(r['last_return_year_ended'])<date.fromisoformat(r['day']),'payment basis')
        items=[t for t in paid if t['used_in_stories']=='yes' and t['recipient'].startswith(r['group'].upper()+' ')]
        if items:
            require(total(items)==int(r['dollars_before_day']) and all(
                (p['year_end'],p['purpose'],p['source'])==(r['last_return_year_ended'],r['purpose_in_filing'],r['funding_source'])
                for p in items),'filing match')
        else:
            require(r['funding_source']=='S41' and not r['purpose_in_filing'],'compiled amount')
    require([r['source'] for r in rows if r['funding_source']=='S04']==['S17','S16','S14'],'award stories')
    require([r['funding_source'] for r in rows if r['group']=='Palisade Research']==['S45']*4,'Palisade return')
    require([(r['newsroom'],r['day']) for r in articles if r['other_writers_on_byline']=='yes']==[
        ('The San Francisco Standard','2026-09-21'),('Fortune','2026-10-16')],'joint bylines')
    profiles=Counter(r['profile_id'] for r in articles)
    require(len(profiles)==12 and profiles['P01']==9 and all(r['newsroom']=='TIME' for r in articles if r['profile_id']=='P01') and sum(r['tarbell_on_story_page']=='yes' for r in articles)==11,'profile totals')
    require([r['source'] for r in articles if r['group_funder_named']=='yes']==['S36'] and c['read']=='235','disclosure and sample')
    require([r['dollars_before_day'] for r in rows if r['source']=='S14']==['280000','14756250'],'Standard')
    print('235 readable stories, 29 qualifying, 37 group rows, 12 profiles, 11 story credits, one disclosure.')
    pairs=table('pairs.tsv')
    lookup={r['story_id']:r for r in articles}
    require(len({r[k] for k in ('fellow_address','other_address') for r in pairs})==198,'pair reuse')
    for p in pairs:
        require(gap(p['fellow_day'],p['other_day'])==int(p['days_between']),'day gap')
        r=lookup.get(p['fellow_id'])
        require(p['fellow_used_group']==('yes' if r else 'no') and
                p['other_used_group']==('yes' if p['other_group'] else 'no'),'pair status')
        if r:
            require((p['newsroom'],p['fellow_day'],p['fellow_address'])==(r['newsroom'],r['day'],r['address']),'pair join')
    require([p['fellow_id'] for p in pairs if p['omitted_address_sha256']]==['6262'],'address omission')
    require([counts(pairs,d) for d in (None,30,0)]==[(99,15,7),(83,13,6),(30,4,3)],'pair cuts')
    require(max(int(p['days_between']) for p in pairs)==236 and
            sum(p['fellow_used_group']==p['other_used_group']=='yes' for p in pairs)==2,'pair overlap or span')
    require(sum(p['other_group'] in {r['group'] for r in rows} for p in pairs)==6,'exact group overlap')
    for name,expected in [('The San Francisco Standard',(10,4,0)),('TechCrunch',(23,3,0))]:
        require(counts([p for p in pairs if p['newsroom']==name])==expected,'newsroom split')
    n,f,o=counts(pairs)
    # Fisher's two-sided exact test for equal-sized samples, ignoring pairing.
    hits=f+o
    chance=2*sum(comb(n,i)*comb(n,hits-i) for i in range(min(f,o)+1))/comb(2*n,hits)
    discordant=[p for p in pairs if p['fellow_used_group']!=p['other_used_group']]
    k=len(discordant)
    low=sum(p['other_used_group']=='yes' for p in discordant)
    paired_chance=2*sum(comb(k,i) for i in range(low+1))/2**k
    require(round(100*chance,2)==11.18 and round(100*paired_chance,2)==9.63,'chance comparisons')
    print(f'Two-sided exact tests, unpaired {chance:.2%}, paired {paired_chance:.2%}.')
    print('99 pairs 15/7. Within 30 days 83 pairs 13/6. Same day 30 pairs 4/3.')
    require(all(s in page for s in ('$22,101,930','$14,756,250','$67,302,288','| 99 | 15 | 7 |','| 83 | 13 | 6 |','| 30 | 4 | 3 |')),'page totals')
    require(all(t in page for t in ('## What speaks against it','one time in nine','650','2016 to 2020',
            '11.18%','$15,036,250','Americans for Responsible Innovation')),'qualifications')
    for t in (page,limits):
        require(all(part in t for part in ('12 fellows','nine','October 16, 2026','September 21, 2026','TIME')),'writer coverage')
    if args.papers:
        raw=sources(args.papers,args.facts)
        for name,content in extract(raw).items():
            require((T/name).read_bytes()==content.encode(),'reconstruction '+name)
        if args.facts:
            require('650 more' in raw['S46'],'missing stories')
        print(len(raw),'evidence hashes verified. All tables reconstructed.')
    if args.post:
        check_post(args.post,c,q,articles)
    import draw_card as art
    im=art.draw()
    art.check_layout()
    require(im.size==(3000,3744) and art.end-art.start>im.height/2,'card size')
    text=' '.join(' '.join(art.labels).split())
    require(text.startswith(c['title']+' '+c['subtitle']) and c['foot'] in text,'card heading and foot')
    require('“'+straight(q['epoch']['words'])+'”' in text and "'"+q['shared']['words']+"'" in text,'card quotations')
    require(all(c[k] in text for k in ('comparison','middle','last','legend')),'card headings and notes')
    require(all(part in art.labels for k in ('key1','key2') for item in c[k].split('   ·   ')
                for part in item.split(' = ')),'abbreviation key')
    require("Two sources: Palisade Research, $280,000 from the donor's action fund in 2025, and the Machine Intelligence Research Institute, awarded $14.8 million from 2016 to 2020." in text and
            'It names no funder.' in text and 'Its reporter is a Tarbell fellow.' in text,'example')
    for award,(key,left,right) in zip(a[1:],art.awards,strict=True):
        require(key==award['record'] and left==453 and abs(right-left-512*int(award['dollars'])/16810000)<1e-6,'award scale')
        require(art.when(award) in art.labels and f"${int(award['dollars']):,}" in art.labels,'award labels')
    require('$22.1 million' in art.labels and "It stands first on Tarbell's own list of supporters." in text,'supporter')
    require(all(r['card_newsroom'] in art.labels and date.fromisoformat(r['day']).strftime('%b %-d ’%y') in art.labels for r in rows),'newsroom and date labels')
    require(straight(next(r['headline'] for r in rows if r['source']=='S14')) in text,'headline')
    require(len(art.dots)==29 and [k for k,hot in art.dots if hot]==['S36'],'circles')
    for g,(key,left,split,right) in zip(groups,art.bars,strict=True):
        r=next(iter(g.values()))
        amount=sum(int(x['dollars_before_day']) for x in g.values())
        awards=sum(int(x['dollars_before_day']) for x in g.values() if x['funding_source']=='S04')
        require(abs(right-split-325*awards/67302288)<1e-6,'hatched amount')
        if awards:
            require(amount=={'S17':14756250,'S16':41514705,'S14':15036250}[key],'mixed total')
        require(key==r['source'] and left==2130 and abs(right-left-325*amount/67302288)<1e-6,'dollar scale')
        require(f'${amount:,}' in art.labels and art.group_label(g) in art.labels and
                art.headline(r['headline'],745) in art.labels,'row labels')
    art.compare(im)
    print('All three images match. Minimum type',min(s for _,_,s in art.boxes),'px. ALT',len(alt),'characters.')
    lines=(ROOT/'MANIFEST.sha256').read_text().splitlines()
    files={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and
           '__pycache__' not in p.parts and p.name!='MANIFEST.sha256'}
    require(sorted(lines)==sorted(digest(ROOT/n)+'  '+n for n in files),'manifest mismatch')
    for name in files:
        if Path(name).suffix in ('.md','.txt','.py','.tsv'):
            require(not any('/'+s+'/' in (ROOT/name).read_text() for s in ('home','mnt','tmp')),'local path')
    print(len(files),'manifest entries verified.')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--check',action='store_true')
    for field in ('papers','facts','post'):
        ap.add_argument('--'+field,type=Path)
    args=ap.parse_args()
    try:
        require(not args.facts or args.papers,'--facts needs --papers')
        check(args)
    except Exception as error:
        print('FAULT',error)
        print('count: FAIL')
        sys.exit(1)
    print('count: PASS')
