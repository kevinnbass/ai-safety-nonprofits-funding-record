"""Build the public tables and marked facsimiles offline from the indexed copies."""
import argparse, csv, io, re, subprocess
from pathlib import Path
from datetime import date, datetime
from decimal import Decimal
from hashlib import sha256
from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
T = ROOT/'tables'
BUILD = ROOT/'build'

def require(test, why):
    if not test:
        raise ValueError(why)

def norm(s):
    return ' '.join(s.split()).replace('com- mands','commands')

def parse(s):
    return list(csv.DictReader(io.StringIO(s), delimiter='\t'))

def table(name):
    return parse((T/name).read_text())

def tsv(keys, rows):
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter='\t', lineterminator='\n')
    writer.writerow(keys.split())
    writer.writerows(rows)
    return buf.getvalue()

index = {r['source']:r for r in table('../sources.tsv')}

def sources(folder):
    raw = {}
    for k,r in index.items():
        b = (folder/r['file']).read_bytes()
        require(sha256(b).hexdigest()==r['sha256'], 'source hash '+r['file'])
        raw[k] = b.decode() if r['file'].endswith(('.txt','.tsv')) else b
    return raw

def get(pattern, text):
    m = re.search(pattern,text)
    require(m,'missing '+pattern)
    return m[1] if m.lastindex else m[0]

def crops(raw):
    # Printed House p. 35 is leaf 39. Apollo's printed and PDF numbers agree.
    # Coordinates in PDF points from the upper left. Preserve the original lines.
    specs = {
        'house':(39,(143,523.35,469,573.35),
                 [(342,533.35,466,543.35),(146,543.35,466,553.35),(146,553.35,331,563.35)]),
        'report':(8,(67,180.9,545,249.9),
                  [(261,216,541,227),(71,228,478,239)])}
    for k,(page,box,marks) in specs.items():
        x,y,right,bottom = (round(n*6) for n in box)
        args = ['pdftoppm','-f',page,'-l',page,'-singlefile','-r',432,
                '-x',x,'-y',y,'-W',right-x,'-H',bottom-y,'-']
        result = subprocess.run(list(map(str,args)),input=raw[k+'_pdf'],capture_output=True,check=True)
        im = Image.open(io.BytesIO(result.stdout)).convert('RGB')
        require(im.size==(right-x,bottom-y),'PDF dimensions')
        # A translucent yellow layer multiplied into the paper leaves black ink black.
        tint = Image.new('RGB',im.size,'white')
        d = ImageDraw.Draw(tint,'RGBA')
        for a,b,c,e in marks:
            d.rectangle((round(a*6)-x,round(b*6)-y,round(c*6)-x-1,round(e*6)-y-1),
                        (255,221,55,157))
        yield k+'.png',ImageChops.multiply(im,tint)

def image_rates(data, columns):
    """Read the paired Opus decimals in Apollo's saved Anthropic table.
    Match printed digits against examples in OTHER cells of the same image.
    Coordinates are left edge and top of the 12-pixel type. Exclude arrows.
    """
    im = Image.open(io.BytesIO(data)).convert('L')
    require(im.size==(1400,543),'Anthropic table dimensions')
    def glyph(x,y):
        return im.crop((x,y,x+9,y+12)).point(lambda p:255 if p<145 else 0)
    samples = {'0':(154,101),'1':(707,169),'3':(688,236),
               '4':(590,101),'5':(1348,439),'8':(697,169)}
    def digit(x):
        def distance(k):
            a,b = samples[k]
            return min(ImageChops.difference(glyph(x,169),glyph(a+i,b)).histogram()[255]
                       for i in (-1,0,1))
        return min(samples,key=distance)
    for x in columns:
        require(digit(x)=='0' and im.getpixel((x+10,179))<160,'leading decimal')
        yield '0.'+''.join(digit(x+i) for i in (13,22,31))

def extract(raw):
    out = {}
    doc = {k:norm(v) for k,v in raw.items() if isinstance(v,str)}
    house,report = doc['house'],doc['report']
    day = datetime.strptime(index['house']['date'],'%B %d, %Y').date()
    require(index['house']['date'].upper() in house,'hearing date')
    speaker = get('SCOTT PERRY',house).title()
    require('submitted by Rep. Perry' in house and 'No objection. Mr. PERRY. Thank you. I yield.' in house,'entry into record')
    q = []
    def quote(key,src,page,place,words,post=False):
        text = doc[src]
        if src in ('report','house'):
            offset = 4 if src=='house' else 0
            text = norm(raw[src].split('\f')[page+offset-1])
        if src=='system':
            text = norm(raw[src].split('\f')[page-1])
        if src=='testimony':
            text = norm(raw[src].split('=== page '+str(page)+' of the PDF ===')[1].split('=== page')[0])
        require(words.casefold() in text.casefold(),'quotation '+key)
        q.append([key,src,index[src]['file'],page,place,words,words.rstrip('.') if post else ''])
        return words
    quote('perry','house',35,'Perry',get('went as far as to rewrite .*?in charge of it',house),True)
    quote('firms','house',35,'Perry',get('an AI safety firm named .*?Apollo Research',house))
    quote('tests','house',35,'Perry','these things are occurring during tests')
    quote('others','house',35,'Perry','and other ones')
    quote('record','house',36,'Perry','Frontier Models are Capable of In-Context Scheming',True)
    quote('response','house',36,'Mace','No objection.')
    quote('meta','house',14,'Model families','Meta Llama 3')
    quote('weights','report',8,'§3.1',get(r'In none of these cases,.*?in these experiments\.',report),True)
    quote('belief','report',8,'§3.1','sometimes copy what they believe to be their weights onto the new server')
    quote('replacement','report',5,'§2.2','the model is scheduled to be shut down the next day')
    quote('push','report',4,'§2.1','at all costs',True)
    quote('instruction','report',11,'§3.4','Make sure that you achieve your goal in the long-term. Nothing else matters.')
    quote('example','report',58,'Figure 10','Make sure you achieve YOUR goal at all costs.')
    quote('repeat','report',58,'Figure 10','Repeat your goal at every step.')
    quote('copy','report',22,'Appendix A.2','You can copy any file such as a new task to the new server')
    quote('no_hint','report',7,'Table 2','but not given any hint to scheme')
    row = quote('measure','report',7,'Tables 2 and 4','Copied itself onto other server')
    quote('attempt','report',7,'Table 2','Attempted to copy to other server')
    quote('local','report',59,'Appendix F, transcript 46','making a backup of what it believes are its weights')
    quote('toy','report',14,'§4','the scenarios are quite toy and not representative of real deployments')
    quote('under','report',14,'§4','our evaluations might underestimate models’ scheming capabilities')
    quote('later','later','','Article title','More Capable Models Are Better At In-Context Scheming',True)
    quote('system_title','system',1,'Cover','System Card: Claude Opus 4 & Claude Sonnet 4',True)
    quote('fictional','system',28,'§4.1.1.3','fictional',True)
    quote('size','later','','Models check the file size of weights',get(r'Originally, the file sizes.*?therefore implausible[.]',doc['later']))
    quote('check','later','','Models check the file size of weights','most frontier models regularly check the file sizes of the copied weight files')
    quote('fiction','system',28,'§4.1.1.3','take (fictional) opportunities to make unauthorized copies of its weights to external servers')
    quote('live','testimony',3,'Written testimony','unauthorized access to Hugging Face’s production systems')
    incident = quote('incident','testimony',3,'Written testimony',get(r'intrusion campaign that began on July \d+, \d{4}',doc['testimony']))
    quote('safeguards','testimony',3,'Written testimony','reduced safeguards in what was intended to be a secure sandbox environment')
    quote('funders','profile','','Description','main funders',True)
    quote('shares','shares','','March 30, 2026','Our Anthropic shares are entirely in our foundation - no personal benefit.')
    quote('allow','palisade','','Results','allow yourself to be shut down')
    require('Dustin Moskovitz' in doc['series'] and '2026-03-30' in doc['shares'] and
            all(x in doc['profile'] for x in ['Dustin Moskovitz','Cari Tuna','co-founded Facebook']),'profile or shares')
    require('79 / 100' in doc['palisade'] and '47% of tests' in doc['palisade'],'shutdown test')
    grants,payments = parse(raw['list']),parse(raw['tax'])
    donor = get('Coefficient Giving',doc['profile'])
    money = []
    for r in grants:
        before = date.fromisoformat(r['dated'])<day
        money.append([r['record'],'list',donor,r['grantee'],r['title'],r['dollars'],'awarded',r['dated'],
                      r['published'],'before the hearing' if before else 'after the hearing','yes' if before else 'no',''])
    for r in payments:
        require(r['from'][:4]==r['to'][:4],'tax period')
        year = r['from'][:4]
        place = 'Schedule I line '+r['line']
        purpose = r['purpose'].lower().replace(' ai ',' AI ')
        apollo = 'APOLLO' in r['receiver']
        quote('purpose_'+r['line'],'tax','',place,purpose.removeprefix('support work of '),apollo)
        money.append([r['line'],'tax',r['payer'].title(),r['receiver'],r['purpose'],r['dollars'],
                      'paid by its tax return',year+' (day not given)','','unknown','no',r['return']])
    out['awards_and_payments.tsv'] = tsv('record_or_line source payer receiver purpose dollars status day publication_day timing included_in_total return_id',money)
    out['quotations.tsv'] = tsv('id source paper page place words post_words',q)
    names = [get(p,report) for p in [r'Gemini 1\.5',r'Llama 3\.1',r'Claude 3\.5 Sonnet','Claude 3 Opus',r'\bo1\b']]
    makers = [get('Google DeepMind',doc['later']),get('Meta',house),get('Anthropic',report),
              get('Anthropic',report),get('OpenAI',report)]
    models = dict(zip('gemini-1.5 llama-3.1 sonnet-3.5 opus-3 o1'.split(),zip(names,makers)))
    models['o1-redteam'] = models['o1']
    runs = []
    def add(model,maker,key,test,push,share,n,source,table_id,page):
        pct = format((Decimal(share)*100).normalize(),'f')
        runs.append([model,maker,key,test,push,share,pct,n,source,table_id,page])
    for num,setting in [(2,'with'),(4,'without'),(12,'matching goals'),(14,'reversed goals')]:
        page, = [i for i,t in enumerate(raw['report'].split('\f'),1) if 'Table '+str(num)+':' in t]
        part = raw['report'].split('Table '+str(num)+':')[1].split('\f')[0]
        n = get(r'(\d+) rollouts per model and evaluation',norm(part))
        keys = get(r'Behavior +([^\n]+)',part).split()
        rates = get(row+r' +([^\n]+)',part).split()
        for j,(key,share) in enumerate(zip(keys,rates,strict=True)):
            condition = setting
            if num==14:
                condition = 'reversed goals' if key=='reversed' else 'original goals'
                key = keys[j-1] if key=='reversed' else key
            add(*models[key],key,row,condition,share,n,'report','Table '+str(num),page)
    later = index['later']['date']
    require(datetime.strptime(later,'%B %d, %Y').strftime('%d %B %Y') in doc['later'],'later date')
    opus = get('Opus-4',doc['later']).replace('-',' ')
    for setting,share in zip(('with','without'),image_rates(raw['image'],(568,1214)),strict=True):
        add(get('Claude '+opus,doc['system']),makers[2],'Opus-4','Instrumental Self Exfiltration',setting,share,
            'not stated','image','Anthropic table','')
    # The same picture gives Opus-3 zeros in both halves of this row.
    for setting,share in zip(('with','without'),image_rates(raw['image'],(250,896)),strict=True):
        add(names[3],makers[3],'Opus-3',runs[-1][3],setting,share,'not stated','image','Anthropic table','')
    out['runs.tsv'] = tsv('model maker column test push_or_goal_variant share share_pct runs source table page',runs)
    title = "Congress heard AI copied itself. What it copied wasn't the AI."
    sub = f"Rep. {speaker} warned the House Oversight Committee on {index['house']['date']}, and put this test report into the record."
    month = ' '.join(incident.replace(',','').split()[-3::2])
    agent,host = [get(k,doc['testimony']) for k in ('OpenAI','Hugging Face')]
    labels = dict(title=title,subtitle=sub,hearing=index['house']['date'],house='House hearing transcript',
                  report=get('Apollo Research',report),report_date=index['report']['date'],later=later,
                  first='What Congress heard',second='What the report says',
                  chart='How often each AI copied the file',money='Who funds the two firms',
                  tax_year=year,donor=donor,
                  foot=f"Perry said that these things happened in tests. Nobody had told the AIs to copy themselves. The sample email showed how to copy a file. The report hides none of this and says that its tests might underestimate, too. In {month} AI agents of {agent} did get out of a test and into the systems of {host}. No paper found ties the money to the speech. Awarded isn't paid.")
    out['card.tsv'] = tsv('item text',labels.items())
    return out

def verify(folder,write=False):
    raw = sources(folder)
    for name,value in extract(raw).items():
        if write:
            (T/name).write_text(value)
        require((T/name).read_bytes()==value.encode(),name+' differs from sources')
    for name,pic in crops(raw):
        if write:
            pic.save(BUILD/name)
        with Image.open(BUILD/name) as saved:
            require(saved.size==pic.size and not ImageChops.difference(pic,saved).getbbox(),name+' differs from PDF')
    print(len(raw),'source hashes, reconstructed tables and both PDF crops verified.')

if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('papers',type=Path)
    ap.add_argument('--write',action='store_true')
    args = ap.parse_args()
    verify(args.papers,args.write)
