"""Read-only checks. Add --papers PAPERS --extra EXTRA to verify the saved inputs."""
import argparse
from collections import Counter
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import re,sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import ROOT,T,table,require,sources,extract

def norm(t):
    return ' '.join(t.replace('’',"'").replace('‘',"'").split())

def check(args):
    source={r['source']:r for r in table('../sources.tsv')}
    require(len(source)==24 and all(re.fullmatch('[0-9a-f]{64}',r['sha256']) for r in source.values()),'source index')
    require(source['S10']['address']==source['S11']['address'] and
            source['S10']['note']=="opens from the writer's name under the story",'profile locator')
    page=(ROOT/'README.md').read_text()
    alt=norm((ROOT/'ALT.txt').read_text())
    limits=(ROOT/'LIMITS.md').read_text()
    require(limits.startswith('# What this page does not show\n'),'limits heading')
    require('](CARD.png)' in page.split('\n\n')[1] and '(ALT.txt)' in page,'card under the title')
    require('## How to check it' in page and '[What this page does not show](LIMITS.md)' in page,'instructions')
    q={r['id']:r for r in table('quotations.tsv')}
    require(all(r['source'] in source and r['highlight'] in r['words'] and r['post_words'] in r['words'] for r in q.values()),'quotation provenance')
    for v in re.findall('“([^”]+)”',page+'\n'+limits):
        require(any(norm(v) in norm(r['words']) for r in q.values()),'unlisted quotation '+v)
    for ref in re.findall(r'\]\(([^)]+)\)',page+'\n'+limits):
        if ref.startswith('https://'):
            require(ref in {r['address'] for r in source.values()} or ref=='https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/ai_safetys_biggest_donors_gave_politics_159_million_republicans_got_0','unlisted address '+ref)
        else:require((ROOT/ref).is_file(),'missing link '+ref)
    timeline=table('timeline.tsv')
    events={r['event']:r for r in timeline}
    awards=table('awards.tsv')
    require(len(awards)==len({r['record'] for r in awards})==11,'award IDs')
    require(len(events)==len(timeline)==len(awards)+7,'timeline entries')
    require([v['day'] for v in timeline]==sorted(v['day'] for v in timeline),'chronology')
    for a in awards:
        r=events[a['record']]
        for k,t in [('day','day'),('grantee','who'),('title','detail'),('dollars','dollars'),('source','source')]:
            require(a[k]==r[t],f"record {a['record']} {k} differs from timeline")
        require(date.fromisoformat(a['day'])<=date.fromisoformat(a['day_published']),'publication order')
        require(all(k in source for k in a['source'].split()),'award source')
        require(f"${int(a['dollars']):,}" in alt,'missing amount in alternative text')
    counts=Counter(a['grantee'] for a in awards)
    require(counts=={'Training for Good':2,'Tarbell Center for AI Journalism':4,'Sage':4,'AI Village':1},'grantees')
    story=events['story']['day']
    center=[r for r in awards if r['grantee'].startswith('Tarbell')]
    def subtotal(field):
        return sum(int(r['dollars']) for r in center if r[field]<story)
    before,visible=subtotal('day'),subtotal('day_published')
    overall=sum(int(r['dollars']) for r in center)
    after=overall-before
    require((before,visible,after,overall)==(5291930,3704000,16810000,22101930),'center totals')
    for r in center:
        require('| {} | {} | {} | ${:,} |'.format(r['day'],r['day_published'],r['title'],int(r['dollars'])) in page,'center row')
    require(all(f'${n:,}' in page for n in (before,visible,after,overall,before-visible)),'page totals')
    tax,=table('paid_to_sage.tsv')
    earlier=[int(a['dollars']) for a in awards if a['grantee']=='Sage' and a['day']<=tax['year_to']]
    split=[int(v)*1000 for v in re.findall(r'\$(\d+)k',q['split']['words'])]
    require(earlier==split and sum(earlier)==int(tax['dollars'])==1100000 and tax['status']=='PF-paid','return versus May pair')
    require(tax['year_to']==events['return']['day']<events['start']['day']<story and tax['dollars']==events['return']['dollars'],'tax year')
    av,=[r for r in awards if r['grantee']=='AI Village']
    amount=Decimal(re.search(r'\$([\d.]+)M',q['publisher']['words'])[1])*1000000
    require(int(av['dollars'])==amount and av['day']<=av['day_published']<=q['work']['date_or_copy'],'Village announcement')
    cam=events['campaign']
    require(story<cam['day']<=cam['end']<events['borrow']['day']<events['refuse']['day']<av['day']<events['memory']['day'],'event dates')
    require(cam['dollars']=='510' and int(av['day'][5:7])-int(cam['end'][5:7])==4 and av['day'][:4]==cam['end'][:4],'campaign')
    print(f"{len(awards)} rows. Tarbell Center before story by award date ${before:,}, by publication ${visible:,}, later awards ${after:,}.")
    sums=table('the_loan.tsv')
    for r in sums:
        require(re.search(r'Ṁ([\d,.]+)',r['words'])[1].replace(',','')==r['mana'],'loan '+r['item'])
    principal,bet,lost,gift,debt,back,profit,sale,stake=[Decimal(r['mana']) for r in sums]
    interest=Decimal(re.search(r'(\d+)%',sums[0]['words'])[1])/100
    require(principal*(1+interest)==debt and bet-sale==lost and debt-back==5050,'play money arithmetic')
    require(gift==5010 and stake==80 and profit==Decimal('78.25') and back==100,'gift, wager, profit, repayment')
    require('Ṁ'+format(debt,',') in q['refusal']['words'] and sums[2]['precision']=='about','refusal or precision')
    require([r['use'] for r in sums]==['bar']*7+['context']*2,'seven bars')
    print('Play money verified. Tennis loss about',lost,'and outstanding',debt-back)
    if args.papers:
        raw=sources(args.papers,args.extra)
        for name,want in extract(raw).items():
            require((T/name).read_bytes()==want.encode(),name+' differs from source reconstruction')
        for r in q.values():
            require(r['words'] in raw[r['source']],'quotation '+r['id'])
        require(all(r['words'] in raw['S19'] for r in sums),'loan wording')
        print(len(raw),'saved hashes, all tables and',len(q),'passages verified.')
    if args.post:
        post=norm(args.post.read_text())
        found=Counter(norm(s) for s in re.findall('"([^"]+)"',post))
        wanted=Counter(norm(r['post_words']) for r in q.values() if r['post_words'])
        require(found==wanted,'post quotation mismatch')
        require(post.startswith(norm(page.splitlines()[0][2:])),'post title')
        print(sum(found.values()),'post quotations and titles checked.')
    import draw_card as art
    im=art.draw()
    art.check_layout()
    words=norm(' '.join(art.labels))
    require(im.size==(3000,3744) and art.H<=art.W*1.25,'shape')
    require(page.startswith('# '+art.C['title']+'\n') and words.startswith(art.C['title']),'title')
    require('PLAY MONEY' in words and all('“'+norm(q[k]['words'])+'”' in words for k in ('refusal','profile','loops')),'marked passages')
    require(alt.split('No paper found')[-1] in words,'foot')
    require(len(art.bars)==len(awards) and {z[0] for z in art.bars}=={a['record'] for a in awards},'every row drawn')
    for key,x,y0,y1 in art.bars:
        row=events[key]
        require(abs(abs(y1-y0)-45*int(row['dollars'])/1e6)<1e-6,'dollar scale '+key)
        require(art.when(row) in words and art.usd(row) in words,'day or value '+key)
        require((y1<y0)==(row['who'] in ('AI Village','Sage')),'recipient side')
    for r in sums[:7]:
        require(format(Decimal(r['mana']),',') in words and r['item'] in words,'loan label')
    art.compare(im)
    print('Card and both previews match pixel for pixel. Minimum type',min(s for _,_,s in art.boxes),'px.')
    manifest=(ROOT/'MANIFEST.sha256').read_text().splitlines()
    listed={name:h for h,name in (r.split('  ',1) for r in manifest)}
    files={f.relative_to(ROOT).as_posix() for f in ROOT.rglob('*') if f.is_file() and '__pycache__' not in f.parts and f.name!='MANIFEST.sha256'}
    require(len(listed)==len(manifest) and set(listed)==files,'manifest file list')
    for name,h in listed.items():
        f=ROOT/name
        require(sha256(f.read_bytes()).hexdigest()==h,'manifest mismatch '+name)
        if f.suffix in ('.md','.txt','.tsv','.py'):
            require(all('/'+part+'/' not in f.read_text() for part in ('home','mnt','tmp')),'local path '+name)
    print(len(files),'files match the manifest.')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--check',action='store_true')
    for k in ['papers','extra','post']:ap.add_argument('--'+k,type=Path)
    try:check(ap.parse_args())
    except Exception as exc:
        print('FAULT',exc)
        print('count: FAIL')
        sys.exit(1)
    print('count: PASS')
