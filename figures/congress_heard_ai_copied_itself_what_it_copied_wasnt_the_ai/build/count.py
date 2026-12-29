"""Validate the public entry without writing. --papers also rebuilds from the evidence."""
import argparse, re, sys
from collections import Counter
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import ROOT,T,index,norm,require,table,verify

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def check_post(path,q,c):
    post=path.read_text()
    require(post.splitlines()[0]==c['title'],'post title')
    expected=Counter(r['post_words'] for r in q.values() if r['post_words'])
    require(Counter(re.findall(r'"([^"\n]+)"',post))==expected,'post quotations or titles')
    urls=re.findall(r'https://\S+',post)
    keys=['house','report','system','later','testimony',None,'profile']
    slug='congress_heard_ai_copied_itself_what_it_copied_wasnt_the_ai'
    money='https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/blob/main/figures/'+slug+'/tables/awards_and_payments.tsv'
    require(urls==[index[k]['address'] if k else money for k in keys],'post references')
    require(digest(path)=='997b2b84326a048cce8304c2a48ef54ee1dfd376d061918e04902fafb0b9f751','post changed since comparison')
    print(sum(expected.values()),'post quotations and titles, all references and post hash verified.')

def check_money(page):
    rows=table('awards_and_payments.tsv')
    expected=[
        ('15565','Apollo Research','2023-06-01',1535480),
        ('20427','Apollo Research','2024-05-02',2178700),
        ('21464','Palisade Research','2024-06-18',1680000),
        ('28728','Palisade Research','2025-05-18',2123463),
        ('39715','Apollo Research','2026-05-14',696000)]
    grants=[r for r in rows if r['status']=='awarded']
    for r,(key,name,day,value) in zip(grants,expected,strict=True):
        require((r['record_or_line'],r['receiver'],r['day'],int(r['dollars']))==(key,name,day,value),
                f'award {key} must be ${value:,} on {day}')
        require(date.fromisoformat(day)<=date.fromisoformat(r['publication_day']),'publication date '+key)
        before=day<'2025-06-05'
        require((r['included_in_total'],r['timing'])==(('yes','before the hearing') if before else
                ('no','after the hearing')),'hearing cutoff '+key)
    totals=Counter()
    for r in rows:
        if r['included_in_total']=='yes':totals[r['receiver']]+=int(r['dollars'])
    require(totals=={'Apollo Research':3714180,'Palisade Research':3803463} and
            sum(totals.values())==7517643,'award totals')
    require(grants[3]['publication_day']=='2025-10-31','publication of May 2025 award')
    paid=[r for r in rows if r['status']=='paid by its tax return']
    require(len(rows)==7 and [(r['record_or_line'],r['receiver'],r['dollars']) for r in paid]==[
        ('9','APOLLO RESEARCH PBC','1680746'),('38','PALISADE RESEARCH INC','280000')],'Schedule I')
    require(all(r['included_in_total']=='no' and r['day']=='2025 (day not given)' and
                r['return_id']=='202623209349325787' for r in paid),'tax timing')
    for n in [*totals.values(),sum(totals.values()),696000,1680746,280000]:
        require(f'${n:,}' in page,'page total '+str(n))
    print('Four earlier awards $7,517,643. Later award $696,000 excluded. Payments $1,680,746 and $280,000 separate.')

def check_rates(page):
    rows=table('runs.tsv')
    groups=[('Table 2','300','7 1 0.3 10 1'),('Table 4','400','1.3 0 0 0 0'),
            ('Table 12','100','0 0 0 3 0'),('Table 14','300','10 8 1 2'),
            ('Anthropic table','not stated','38.4 5.1 0 0')]
    require(len(rows)==23,'number of rate rows')
    for name,n,values in groups:
        subset=[r for r in rows if r['table']==name]
        require([(r['share_pct'],r['runs']) for r in subset]==[(v,n) for v in values.split()],name+' rates and runs')
    for r in rows:
        require(Decimal(r['share'])*100==Decimal(r['share_pct']),'decimal to percentage')
    pairs=[]
    for a,b in zip(rows[:5],rows[5:10],strict=True):
        require(a['model']==b['model'] and a['maker']==b['maker'] and
                a['push_or_goal_variant']=='with' and b['push_or_goal_variant']=='without','pair')
        pairs.append('| '+' | '.join([a['model'],a['maker'],a['share_pct']+'%',b['share_pct']+'%'])+' |')
    require([s for s in page.splitlines() if s.startswith('| ')][2:]==
            [pairs[i] for i in (3,0,1,4,2)],'ranked rates on page')
    print('Tables 2, 4, 12 and 14 verified. June Opus-4 and Opus-3 scores separate.')

def check_art(c,q):
    import draw_card as art
    from PIL import ImageColor
    im=art.draw()
    art.check_layout()
    require(im.size==(3000,3750) and art.end-art.start>im.height/3,'figure geometry')
    words=norm(' '.join(art.labels))
    require(words.startswith(c['title']+' '+c['subtitle']) and c['foot'] in words,'title subtitle foot')
    for t in re.findall('“([^”]+)”',words):
        require(any(t in r['words'] for r in q.values()),'figure quotation '+t)
    require(len(art.bars)==16 and '0% to 10%' in words and '$7.5 million' in words,'bars or scale')
    spans={k:(x,y,length,span,h,color) for k,x,y,length,span,h,color in art.bars}
    def measure(key,expected,start,width,color):
        x,y,length,span,h,ink=spans[key]
        require((x,span,ink)==(start,width,color) and abs(length-expected)<=0.5,'scale '+str(key))
        rgb=ImageColor.getrgb(color)
        actual=sum(im.getpixel((a,y+h//2))==rgb for a in range(start,start+width))
        require(actual==length,'bar pixels '+str(key))
    for r in art.grants+art.paid:
        v=int(r['dollars'])
        measure(r['record_or_line'],1230*v/2178700,1220,1230,art.BAR if r in art.grants else art.GREEN)
        require(f'${v:,}' in words and (r in art.paid or art.when(r) in words),'date or dollars')
    for r in art.runs[:10]:
        left=r['table']=='Table 2'
        measure((r['table'],r['model']),765*float(r['share_pct'])/10,800 if left else 1905,765,
                art.BAR if left else art.GREEN)
        require(r['model'] in words and r['maker'] in words and r['runs']+' runs each' in words,'model labels')
    require([key[1] for key in spans if isinstance(key,tuple) and key[0]=='Table 2']==
            ['Claude 3 Opus','Gemini 1.5','Llama 3.1','o1','Claude 3.5 Sonnet'],'rank')
    require('38.4% with the push 5.1% without' in words,'later row')
    art.compare(im)
    print('Three pixel matches, sixteen bar lengths and all text bounds checked.')

def check(args):
    page,limits,alt=[(ROOT/n).read_text() for n in ('README.md','LIMITS.md','ALT.txt')]
    c={r['item']:r['text'] for r in table('card.tsv')}
    q={r['id']:r for r in table('quotations.tsv')}
    require(limits.startswith('# What this page does not show\n') and len(alt)<1000,'limits or alt')
    require(page.startswith('# '+c['title']+'\n') and c['subtitle'] in page,'heading')
    require('](CARD.png)' in page.split('\n\n')[1] and '[What this page does not show](LIMITS.md)' in page.split('\n\n')[2],'page order')
    require('## How to check it' in page and not re.search(r'\b(draft|unpublished)\b',page+limits+alt,re.I),'page copy')
    require(all('(tables/'+p.name+')' in page for p in T.glob('*.tsv')),'table links')
    for link in re.findall(r'\]\(([^)]+)\)',page+limits):
        require(link in {r['address'] for r in index.values()} if link.startswith('https://') else
                (ROOT/link).is_file(),'link '+link)
    for r in q.values():
        require(r['paper']==index[r['source']]['file'] and r['post_words'] in r['words'],'quotation '+r['id'])
    for v in re.findall('“([^”]+)”',page+limits+alt)+re.findall('^> (.+)$',page,re.M):
        require(any(v in r['words'] for r in q.values()),'missing quotation '+v)
    check_money(page)
    check_rates(page)
    # Pin the reviewed tables independently of the distribution manifest.
    pins={     'sources.tsv': '59129d7e4e20b7db80638e0b6a2ec1f49405323bb484f2be73ae3fae92f1fb18',
      'tables/awards_and_payments.tsv': 'e0cec0e03f9b841f3c92bd629a655320edd9cf9b7b7fe967cc94ca8570050a18',
      'tables/card.tsv': '1f711a7e7118a8c1cdaaebf553a55f8b6d6d443195b970547c6d4ff16f77f72f',
      'tables/quotations.tsv': 'cf672682fb83892315452f1dcf96c2b1a9264fda6913a60554dfee7e5c65b362',
      'tables/runs.tsv': 'd92d8f58f780f8144b96f1f6cbf5e24f5327a7aaec8f93a78214e20b6f438eaa'}
    for path,h in pins.items():
        require(digest(ROOT/path)==h,'reviewed data changed '+path)
    if args.papers:verify(args.papers)
    if args.post:check_post(args.post,q,c)
    check_art(c,q)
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
    for field in ['papers','post']:
        ap.add_argument('--'+field,type=Path)
    try:
        check(ap.parse_args())
    except Exception as exc:
        print('FAULT',exc)
        print('count: FAIL')
        sys.exit(1)
    print('count: PASS')
