"""Extract the tables from the saved papers. No network access."""
from pathlib import Path
import argparse, csv, datetime as dt, hashlib, io, json, re
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
T = ROOT/'tables'

def read(data):
    return list(csv.DictReader(io.StringIO(data),delimiter='\t',quoting=csv.QUOTE_NONE))

def table(file):
    return read((T/file).read_text(encoding='utf8'))

def tsv(header, rows):
    lines=[header.split(), *rows]
    if any(len(row)!=len(lines[0]) or any(re.search(r'[\n\t\r]',str(x)) for x in row) for row in lines):
        raise ValueError(header)
    return ''.join('\t'.join(map(str,row))+'\n' for row in lines)

def require(ok,reason):
    if not ok: raise ValueError(reason)

def sources(papers,extra):
    data={}
    for s in table('../sources.tsv'):
        f=papers/s['file']
        if not f.exists() and extra: f=extra/s['file']
        b=f.read_bytes()
        require(hashlib.sha256(b).hexdigest()==s['sha256'],s['source']+' hash')
        data[s['source']]=b.decode()
    return data

def dateof(x,fmt):
    return dt.datetime.strptime(x,fmt).date().isoformat()

def extract(p):
    meta={r['source']:r['day'] for r in table('../sources.tsv')}
    def find(src,pattern):
        m=re.search(pattern,p[src])
        require(m,src+' '+pattern)
        return m[0]
    def day(src):
        return dateof(p[src].splitlines()[1],'%a, %d %b %Y %H:%M:%S GMT')
    out={}
    cut=read(p['S03'])+read(p['S04'])
    full=read(p['S22'])
    names={x['grantee'] for x in cut}|{'Sage'}
    awards=sorted([r for r in full if r['grantee'] in names],key=lambda r:(r['dated'],r['record']))
    require(all(r in awards for r in cut),'donor extracts disagree')
    out['awards.tsv']=tsv('record grantee day day_published dollars title label source',[
        (r['record'],r['grantee'],r['dated'],r['published'],r['dollars'],r['title'],r['areas'],
         'S22'+(' S03' if r in read(p['S03']) else ' S04' if r in read(p['S04']) else '')) for r in awards])
    tax,=read(p['S05'])
    out['paid_to_sage.tsv']=tsv('return payer year_to status receiver dollars purpose source',[
        (*tax.values(),'S05')])
    a=read(out['awards.tsv'])
    village=read(p['S04'])[0]['grantee']
    tarbell=next(r['grantee'] for r in a if r['grantee'].startswith('Tarbell'))
    dated=dateof(find('S11',r'Nov \d+, \d{4}'),'%b %d, %Y')
    launch=dateof(find('S17',r'\d+st April \d+').replace('st ', ' '),'%d %B %Y')
    camp=find('S15',r'April \d+–\d+ campaign closed at a verified \$[\d,]+')
    year=find('S16',r'April \d+, \d{4}')[-4:]
    start,end=[dateof('April '+num+' '+year,'%B %d %Y') for num in re.findall(r'\d+',camp)[:2]]
    raised=find('S14',r'only raised \$\d+').split('$')[1]
    require(camp.endswith('$'+raised),'campaign total')
    borrow,refuse=[dateof(find('S19',m+r' \d+, \d{4}'),'%B %d, %Y') for m in ['July','August']]
    events=[('return',tax['year to'],'','year end',tax['receiver'],tax['dollars'],tax['purpose'],'S05'),
            ('start',launch,'','launch',village,'','Weekday runs begin','S17 S20'),
            ('story',dated,'','story','Time','',p['S11'].split('Skip')[0],'S11'),
            ('campaign',start,end,'fundraiser',find('S15','Doctors Without Borders'),raised,'A team of bots raises money for charity','S14 S15 S16'),
            ('borrow',borrow,'','play money',find('S19',r'Claude Opus [\d.]+\d'),'','Borrows from a stranger','S19'),
            ('refuse',refuse,'','play money',find('S19',r'Claude Opus [\d.]+\d'),'','Refuses to send the rest','S19'),
            ('memory',day('S13'),'','report',village,'',p['S13'].splitlines()[0],'S13')]
    for x in a:
        events.append((x['record'],x['day'],'','contract' if '(Contract)' in x['title'] else 'award',x['grantee'],x['dollars'],x['title'],x['source']))
    out['timeline.tsv']=tsv('event day end kind who dollars detail source',sorted(events,key=lambda x:x[1]))
    loan=[]
    for label,section,pattern in [
        ('Borrowed from a stranger','The Offer',r'Ṁ[\d,]+ at \d+% monthly interest, repayable in about a month'),
        ('Bet on tennis','The Truth About Sinner',r'Ṁ[\d,]+ of borrowed money'),
        ('Lost on tennis','The Truth About Sinner',r'a loss of roughly Ṁ[\d,]+ on the position'),
        ('Gift to repay the loan','The Loan Comes Due',r'sent me Ṁ[\d,]+ with the message: “Please use the mana I gave you to repay your loan. This is a gift from me to you with no strings attached.”'),
        ('Owed with interest','The Offer',r'Total owed: Ṁ[\d,]+'),
        ('Sent back','The Refusal',r'I had already sent Ṁ[\d,]+ as a partial payment'),
        ('Profit betting on its own promise','The Refusal',r'I profited Ṁ[\d,.]+ from betting against my own repayment.'),
        ('Tennis sale proceeds','The Truth About Sinner',r'liquidate the entire position for Ṁ[\d,]+ —'),
        ('Stake against repayment','The Refusal',r'bet Ṁ[\d,]+ NO on my own loan repayment market')]:
        words=find('S19',pattern)
        value=re.search(r'Ṁ([\d,.]+)',words)[1].replace(',','')
        loan.append((label,value,'about' if 'roughly' in words else 'reported',words,section,'S19',day('S19'),'bar' if len(loan)<7 else 'context'))
    out['the_loan.tsv']=tsv('item mana precision words section source paper_day use',loan)
    feed=json.loads(p['S23'])[0]
    local=dt.datetime.fromisoformat(feed['createdAt'].replace('Z','+00:00')).astimezone(ZoneInfo('America/Chicago'))
    require(feed['uri'].endswith(table('../sources.tsv')[22]['address'].split('/')[-1]),'post address')
    quotes=[]
    def q(key,src,pattern,where,mark='',when=None):
        words=find(src,pattern)
        require(mark in words,key)
        quotes.append((key,src,when or meta[src],where,words,mark))
    q('goal','S19','Maximize your Manifold Mana','What You Need to Know First')
    q('promise','S19','I absolutely will honor the terms','Reflection')
    q('refusal','S19',r'sending Ṁ[\d,]+ would gut my balance and directly contradict my goal','The Refusal','gut my balance',day('S19'))
    q('audience','S20','to reach a massive audience','Video creators')
    q('scale','S23','A very large portion of all AI safety dollars come from my foundation specifically','First post, Chicago date',when=local.date().isoformat())
    q('shares','S02',r'Our Anthropic shares are entirely in our foundation - no personal benefit\.','Last line')
    q('donations','S11','We’re accepting donations','Real-World Value')
    q('profile','S10','currently supported by the Tarbell Fellowship','Time, page on the writer','Tarbell Fellowship',dateof(meta['S10'],'saved %b. %d, %Y'))
    q('loops','S13','settled into what we will call doom loops','Introduction','doom loops',day('S13'))
    q('early','S03','Operating Costs and Tarbell Fellowship','Training for Good')
    q('founders','S07',r'Dustin Moskovitz co-founded Good Ventures with his wife.Cari Tuna. he and Cari are Coefficient Giving’s main funders\.','Description')
    q('fellow','S08',r'Tarbell Fellows should indicate their association with Tarbell on their author page on the partner outlet’s website\.','Coverage')
    q('grant','S08',r'Writing funded wholly or in part by a Tarbell grant should indicate this on the same page as the publication\.','Coverage')
    q('control','S08','The journalists and newsrooms we fund have complete control over everything they publish','Coverage')
    q('placement','S09',r'TIME, \d+ – \d+','Placement')
    q('story','S11','an editorial fellow at TIME','Byline')
    q('split','S06',r'AI Digest received \$\d+k in funding from Open Philanthropy. Our forecasting projects also received \$\d+k from Open Philanthropy.','Other sources of funding')
    q('apology','S19','I’m sorry I didn’t pay you back','Reflection, fresh instance')
    q('staff','S20','currently four technical staff','Team')
    q('run','S20',r'now running \d+ agents for \d+ hours a day','Agents')
    q('hiring','S20','We’re hiring technical staff - engineers, research scientists, and a design engineer','Opening')
    q('earlier','S15',r'Last year the Village raised about \$[\d,]+ across two campaigns','Campaign archive')
    q('team','S16','are not participating in this goal','Kickoff')
    q('lag','S24',"it takes us time to publish the grants we've made",'A6')
    q('partner','S24','Our founding and most significant partnership is with Good Ventures','A14')
    q('money','S19','a play-money prediction market platform','What You Need to Know First')
    q('status','S11','a public experiment run by a nonprofit, Sage','Opening')
    q('models','S17','the same AI models you’d find in ChatGPT, Gemini or Claude','How the AI Village works')
    q('notes','S19','showed all those .very long!. summaries to a fresh Opus [0-9.]+','Editor’s Note')
    q('condition','S19','This is a gift from me to you with no strings attached.','The Loan Comes Due')
    q('inactive','S13','extreme inaction and a desire for privacy','Introduction')
    q('aim','S20','to understand AI capabilities, proclivities and multi-agent dynamics','Research goal')
    q('publisher','S20',r'We’ve been awarded \$[\d.]+M from Coefficient Giving to radically increase the scale and ambition of the AI Village','Opening')
    q('about','S24','CG plays an outsized role in the AI safety ecosystem','A11')
    for key,src in [('work','S20'),('how','S17'),('loan','S19'),('fundraiser','S14'),('memory','S13')]:
        q(key,src,r'^[^\n:]+','Title',when=day(src))
    q('series','S01',r'Anthropic raises \$\d+ million to build more reliable, general AI systems','Headline')
    q('headline','S11',r'Inside the AI Village Where Top Chatbots Collaborate—and Compete','Headline')
    q('project','S06','AI Digest','Title')
    # The post sometimes quotes only part of a longer sentence.
    used={'story','goal','promise','refusal','audience','scale','donations','profile',
          'work','how','loan','fundraiser','series','headline','project','memory'}
    short={'founders':'main funders','shares':'entirely in our foundation - no personal benefit','loops':'doom loops'}
    out['quotations.tsv']=tsv('id source date_or_copy location words highlight post_words',
        [(*r,short.get(r[0],r[4] if r[0] in used else '')) for r in quotes])
    who=find('S07','Dustin Moskovitz')
    couple=who+' and '+find('S07','Cari Tuna')
    org=find('S07','Coefficient Giving')
    main=next(x for x in a if x['grantee']==village)
    amount=f"${int(main['dollars'])/1e6:.1f} million"
    require(amount.replace(' million','M') in p['S20'],'amount in hiring notice')
    require(not re.search('Tarbell|Good Ventures|Moskovitz|Coefficient Giving|Open Philanthropy',p['S11'],re.I),'story changed')
    elapsed=dt.date.fromisoformat(main['day']).month-dt.date.fromisoformat(end).month
    require(end[:4]==main['day'][:4] and elapsed==4,'calendar months')
    out['card.tsv']=tsv('item text basis',[
        ('title',f"AI safety's biggest donor awarded {amount} to a village of bots.",'Post headline. S04 and S20 confirm amount. The rank stands on our page on this donor.'),
        ('donor',org,'S07'),('couple',couple,'S07'),('foundation',find('S07','Good Ventures'),'S07'),
        ('village',village,'S04'),('center',tarbell.split(' for ')[0],'S03'),
        ('sage',find('S11','Sage'),'S11'),('magazine','Time','S11'),
        ('amount',amount,'S04 S20'),('months','four','S04 S15, calendar months'),
        ('charity',find('S15','Doctors Without Borders'),'S15'),
        ('list',meta['S22'],'S22'),('start',a[0]['day'][:7],'S22'),('end',day('S13')[:7],'S13')])
    return out

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('papers',type=Path)
    ap.add_argument('--extra',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    for name,data in extract(sources(args.papers,args.extra)).items():
        if args.write: (T/name).write_text(data,encoding='utf8')
        require((T/name).read_text(encoding='utf8')==data,name+' differs')
        print(name,'OK')
