"""Reconstruct the tables offline from the files indexed in sources.tsv."""
from pathlib import Path
from hashlib import sha256
from datetime import date
from decimal import Decimal
import csv, io, re, argparse, html

ROOT=Path(__file__).resolve().parents[1]
T=ROOT/'tables'

def require(test,msg):
    if not test:
        raise ValueError(msg)

def norm(s):
    return ' '.join(s.split())

def parse(s):
    return list(csv.DictReader(io.StringIO(s),delimiter='\t'))

def table(name):
    return parse((T/name).read_text())

def tsv(keys, rows):
    out=io.StringIO()
    w=csv.writer(out,delimiter='\t',lineterminator='\n')
    w.writerow(keys.split())
    w.writerows(rows)
    return out.getvalue()

index={r['source']:r for r in table('../sources.tsv')}

def sources(papers,extra):
    raw={}
    for k,r in index.items():
        b=((papers if k<='S11' or k>='S20' else extra)/r['file']).read_bytes()
        require(sha256(b).hexdigest()==r['sha256'],'source hash '+r['file'])
        raw[k]=b.decode()
    return raw

def get(pattern,s):
    m=re.search(pattern,s)
    require(m,'missing passage '+pattern)
    return m[1] if m.lastindex else m[0]

def extract(raw):
    doc={k:norm(s) for k,s in raw.items()}
    paper,journal,form=map(doc.get,('S11','S03','S10'))
    out={}
    awards=sorted(parse(raw['S01']),key=lambda r:(r['grantee'],r['dated']))
    all_rows=parse(raw['S13'])
    names=sorted({r['grantee'] for r in awards})
    require(awards==sorted((r for r in all_rows if r['grantee'] in names),
                           key=lambda r:(r['grantee'],r['dated'])),'extract versus full awards list')
    require(not any(re.search(r'(center for ai safety|cais).*action',r['grantee'],re.I)
                    for r in all_rows),'check Action Fund matches')
    area=awards[0]['areas']
    total=sum(Decimal(r['dollars']) for r in all_rows if r['areas']==area)
    out['awards.tsv']=tsv('record grantee title dollars day day_published',
        [[r[k] for k in 'record grantee title dollars dated published'.split()] for r in awards])
    out['payments.tsv']=raw['S02']
    grant,=[r for r in awards if 'Expert Survey' in r['title']]
    require(grant['title'] in form,'survey name')
    lines=[norm(re.sub(r'<[^>]+>',' ',g)) for g in re.findall(r'(?s)<GrantOrContributionPdDurYrGrp>.*?</GrantOrContributionPdDurYrGrp>',raw['S24'])]
    lines=[re.search(r'^(MACHINE INTELLIGENCE RESEARCH INSTITUTE INC) .* (SURVEY ON PROGRESS IN AI) (\d+)$',s) for s in lines]
    out['survey_payments.tsv']=tsv('source year_end recipient purpose dollars',[['S24','2024-06-30',m[1],m[2],m[3]] for m in lines if m])
    quotes=[]
    def quote(key,src,place,words,post='',mark=''):
        require(words in doc[src] and mark in words,'quotation '+key)
        quotes.append([key,src,place,words,post,mark])
        return words

    import xml.etree.ElementTree as ET
    officers,identities=[],[]
    for key,title in [('S21','Executive Dir.'),('S22','President')]:
        filing=ET.fromstring(raw[key])
        for node in filing.iter():
            node.tag=node.tag.split('}')[-1]
        officer,=[r for r in filing.findall('.//Form990PartVIISectionAGrp') if r.findtext('TitleTxt')==title]
        parts=officer.findtext('PersonNm').split()
        identities.append((parts[0],parts[-1]))
        officers.append([key,filing.findtext('.//Filer/BusinessName/BusinessNameLine1Txt'),
            filing.findtext('.//Filer/EIN'),filing.findtext('.//TaxPeriodEndDt'),title,
            officer.findtext('AverageHoursPerWeekRt'),
            filing.findtext('.//RelatedEntityInd'),len(parts)>2])
    require(identities[0]==identities[1],'first and last names in Part VII')
    first=raw['S23']   # the fund's return for 2023: the president among three officers, the year of formation, the first tax year
    line=get('<ExplanationTxt>([^<]+work at the Center for AI Safety, Inc[.])',first)
    last=identities[1][1]
    require(line.count(',')==3 and last in line and re.search('<PersonNm>[A-Za-z]+ '+last+'</PersonNm>\\s*<TitleTxt>President<',first) and '<EIN>932442608<' in first and '<FormationYr>2023<' in first
            and '<TaxPeriodBeginDt>2023-07-04<' in first,'the Action Fund in 2023')
    quote('pledge','S25','Grants paid','GENERAL SUPPORT OF AI IMPACTS')
    require('MACHINE INTELLIGENCE RESEARCH INSTITUTE' in raw['S25'] and '>546000<' in raw['S25'],'Founders Pledge')
    quote('paid_survey','S24','Grants paid','SURVEY ON PROGRESS IN AI')
    quote('works','S23','Part VI, line 2','work at the Center for AI Safety, Inc.')
    out['officers.tsv']=tsv('source filer ein year_end role hours_per_week related_entity middle_name_present',officers)
    title=get('<title>([^<]+)</title>',raw['S20'])
    quote('news','S20','HTML title',title,title)
    quote('election','S20','opening','Congressman-elect Scott Wiener')
    require(index['S20']['address'] in raw['S20'] and 'won the race' in raw['S20'],'election story')
    quote('speed','S11','§4.5',get('What rate of global AI progress.*?humanity’s future[?]',paper))
    pace=quote('speed_values','S11','Table 3',get('Much slower [0-9.]+% Somewhat slower .*?Much faster [0-9.]+%',paper))
    out['pace.tsv']=tsv('answer share_pct',re.findall(r'((?:Much|Somewhat) (?:faster|slower)|Current speed) ([\d.]+)%',pace))
    releases=[]
    for k,r in index.items():
        if not r['file'].startswith('release_'): continue
        day=r['date']
        text=doc[k]
        title=raw[k].split('Press Release\n')[1].splitlines()[0]
        require(title in raw[k].splitlines()[0] and date.fromisoformat(day).strftime('%B %d, %Y') in text,day)
        sentence=get('A recent survey found .*?dangerous groups[.]',text)
        require(text.count(sentence)==1 and 'SB 1047' in text,'release '+day)
        web,=[key for key,v in index.items() if v['address']==r['address'] and v['file'].endswith('.html')]
        h=raw[web]
        target=index['S11']['address']
        links=re.findall(r'<a href="([^"]+)">(?:<u>)?A recent survey(?:</u>)?</a>',h)
        require(links==[target] and 'rel="canonical" href="'+r['address']+'"' in h,'link '+day)
        require(sentence in norm(html.unescape(re.sub('<[^>]*>','',h))),'HTML sentence '+day)
        named=bool(re.search('philanthropy|coefficient giving|survival and flourishing|funded by',text,re.I))
        sponsor=get('sponsored by the .*?Encode Justice',text)
        quote('title_'+day,k,'headline',title)
        quote('release_'+day,k,'SB 1047',sentence,sentence if not releases else '')
        releases.append([day,title,r['address'],sentence,'yes' if named else 'no','yes',target,k,web])
    out['press_releases.tsv']=tsv('day title address sentence funder_named links_to_the_paper target source html',releases)
    quote('sponsors','S05','sponsors',sponsor)
    quote('veto','S09','opening',get('Governor Newsom vetoed .*?SB 1047',doc['S09']))
    quote('name','S14','announcement','Open Philanthropy announced it is becoming Coefficient Giving')
    quote('launch','S12','Advocacy',get('In [0-9]+, we launched the CAIS Action Fund.*?AI safety[.]',doc['S12']))
    quote('team','S04','description','main funders','main funders')
    quote('study','S11','running title','Thousands of AI Authors on the Future of AI','Thousands of AI Authors on the Future of AI')
    fund=get('This research project was funded by [^,]+',paper)
    old=fund.split(' by ')[1]
    donor=get('becoming (Coefficient Giving)',doc['S14'])
    quote('funding','S11','§8',fund,fund,'funded by '+old)
    quote('second','S03','Funding, p. 9:17',get('and by the Survival and Flourishing Fund',journal))
    quote('years','S03','§2',get(r'This paper reports on two surveys.*?2022[.]',journal))
    quote('size','S11','§1','to our knowledge constitutes the largest survey of AI researchers to date')
    field=quote('field','S11','§6.4',get('We received [0-9,]+ responses, for a response rate of [0-9]+%',paper))
    n=get('[0-9,]+',field)
    prompt=quote('question','S10','Scenarios',get('How would you rate the level of concern .*?[?]',form))
    quote('priority','S10','Safety resources',get('How much should society prioritize AI safety research.*?[?]',form))
    quote('value','S10','Value',get('How positive or negative do you expect.*?[?]',form))
    cap=quote('safety','S11','Figure 14',get('Figure [0-9]+: [0-9]+% of respondents thought AI safety research.*?[.]',paper))
    optimistic=quote('outlook','S11','abstract',get(r'[\d.]+% thought good outcomes from superhuman AI.*?such as human extinction',paper))
    risk=quote('risk','S11','abstract',get('Between .*?% and .*?% of respondents gave at least a .*?as bad as human extinction[.]',paper.split('net pessimists gave',1)[1]))
    quote('other','S03','§4.1',get('An “other” option was added.*?of them[.]',journal))
    quote('anchor','S05','link text','A recent survey')
    quote('concern','S11','§4.1','“substantial” or “extreme”')
    quote('survey','S01',grant['record'],grant['title'])
    quote('exit','S01',awards[-1]['record'],awards[-1]['title'])
    quote('program','S13','areas',area)

    # Keep the published prose and questionnaire separate. The extraction
    # repeats one line across the page break in the bias question.
    grid=form.split(prompt)[1].split(' Other ')[0]
    grid=norm(grid.replace('No A little Substantial Extreme concern concern concern concern','')
              .replace('AI systems learn to AI systems learn to','AI systems learn to'))
    starts=['A powerful AI','AI makes it easy','AI systems manipulate','AI systems worsen',
            'AI systems with','AI lets dangerous','Bias in AI','Near-full automation of labor makes',
            'Near-full automation of labor leaves','People interact','Authoritarian rulers']
    cuts=[grid.index(s) for s in starts]+[len(grid)]
    questions=[grid[i:j].strip() for i,j in zip(cuts,cuts[1:])]
    segment=paper.split('the scenarios worthy of most concern were: ')[1].split('There is some ambiguity')[0]
    found=re.findall(r'(.*?) \((\d+)%\)(?:, (?:and )?|[.])',segment)
    require(len(found)==5,'exact scenario shares')
    numbered={}
    for (words,pct),i in zip(found,[1,2,5,10,3],strict=True):
        require(words+' ('+pct+'%)' in journal,'journal comparison '+words)
        quote('scenario_'+str(i),'S11','§4.1',words,words if i==1 else '')
        numbered[i]=(words,pct)
    quote('tools','S10','Scenarios',questions[5])
    # The discussion supplies one more printed percentage, under a different label.
    jobs=quote('jobs','S03','p. 9:15',get('AI causing unemployment was rated.*?of our respondents[.]',journal))
    jobs_label=quote('jobs_label','S03','p. 9:15',questions[8].lower())
    numbered[8]=(jobs_label,get(r'(\d+)% of our respondents',jobs))
    brief={0:'An AI system with the wrong goals causes disaster',
           4:'AI with the wrong goals limits human decision-making',
           8:'Automation leaves most people economically powerless',
           6:'Bias in AI makes injustice worse',
           7:'Automation makes it harder to find meaning in life',
           9:'Time with AI reduces human contact'}
    rows=[]
    for i in list(numbered)+[k for k in brief if k not in numbered]:
        if i in numbered:
            words,pct=numbered[i]
        else:
            # Fig. 3 cuts off the example in the first item. Keep the words
            # visible in the extract, with the complete item in scenario.
            words=next(norm(line) for line in raw['S03'].splitlines()
                       if norm(line).startswith(questions[i][:45]) and questions[i].startswith(norm(line)))
            if i==0: words=words.split(' (e.g.')[0]
            pct=''
        rows.append([i+1,questions[i],pct,words,brief.get(i,words),'yes' if i==5 else 'no',
                     ('important concern' if i==8 else 'substantial or extreme concern' if pct else ''),
                     'S10 Scenarios'+(' / S03 p. 9:15' if i==8 else ' / S11 and S03 §4.1' if pct else ' / S03 Fig. 3')])
    out['worries.tsv']=tsv('item scenario share_pct paper_words card_label in_releases measure source',rows)
    out['quotations.tsv']=tsv('id source place words post_words highlight',quotes)
    priority=get(r'(\d+)%',cap)
    opt,subset,threshold=re.findall(r'([\d.]+)%',optimistic)
    lo,hi,cutoff=re.findall(r'([\d.]+)%',risk)
    bill=get('SB [0-9]+',doc['S05'])
    action=sponsor.split('the ')[1].split(',')[0]
    year=releases[0][0][:4]
    other=get('and by the (Survival and Flourishing Fund)',journal)
    size=get(r'participants \(n=([\d,]+)\) about eleven',paper)
    labels=dict(title="AI safety's biggest donor funded the survey used for California's AI bill.",
        subtitle=f"${int(grant['dollars']):,} from {donor}, then called {old}, for a survey of {n} AI researchers. Five press releases for {bill} used it.",
        survey_record=grant['record'],year=year,bill=bill,donor=donor,old=old,second=other,
        senator=get('Senator Scott Wiener',doc['S05']),paper_date=index['S11']['date'],
        section=get(r'(\d+) Funding This research',paper),journal_date=index['S03']['date'],
        number=n,response=get(r'rate of (\d+%)',field),scenario_n=size,
        safety_n=get(r'results were combined \(n=(\d+)',paper),priority=priority,
        optimistic=opt,subset=subset,threshold=threshold,low=lo,high=hi,cutoff=cutoff,
        journal=get('Journal of Artificial Intelligence Research',journal),group=action,area_total=str(int(total)),list_date=index['S13']['date'],
        first='What the survey found, and what the press releases took',
        middle='The same sentence, five times',last='Where the funder stands',
        foot=f"The press releases link to the paper, and the paper names its funder. The version of {index['S03']['date']}, on this survey and an older one, names a second funder, the {other}. No paper found says that the senator's office knew who had paid. Nobody was asked about a law. The governor vetoed the bill. Awarded isn't paid.")
    out['card.tsv']=tsv('item text',labels.items())
    return out

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('papers',type=Path)
    ap.add_argument('--extra',type=Path,required=True)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    for name,value in extract(sources(args.papers,args.extra)).items():
        if args.write:
            (T/name).write_text(value)
        require((T/name).read_text()==value,name)
        print(name)
