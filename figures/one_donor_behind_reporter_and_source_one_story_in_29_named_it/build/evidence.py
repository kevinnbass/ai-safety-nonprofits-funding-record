"""Reconstruct the public tables offline. Only headline metadata and two short
story extracts pass through from news pages. No author fields are exported."""
from pathlib import Path
from hashlib import sha256
from datetime import date
from collections import defaultdict
import argparse, csv, io, re

ROOT = Path(__file__).resolve().parents[1]
T = ROOT/'tables'


def require(test, msg):
    if not test:
        raise ValueError(msg)


def parse(text):
    return list(csv.DictReader(io.StringIO(text), delimiter='\t'))


def table(name):
    return parse((T/name).read_text(encoding='utf8'))


def tsv(keys, rows):
    out = io.StringIO()
    w = csv.writer(out, delimiter='\t', lineterminator='\n')
    w.writerow(keys.split())
    w.writerows(rows)
    return out.getvalue()


index = {r['source']: r for r in table('../sources.tsv')}


def sources(papers, facts=None):
    raw = {}
    for key, r in index.items():
        external = key in ('S46','S47','S48')
        if external and not facts:
            continue
        data = ((facts if external else papers)/r['file']).read_bytes()
        require(sha256(data).hexdigest() == r['sha256'], 'source hash '+key)
        raw[key] = data.decode()
    return raw


def straight(text):
    return text.translate(str.maketrans('“”‘’', '""\'\''))


def words(text):
    return re.sub(r'\W+', ' ', straight(text)).strip()


def yes(test):
    return 'yes' if test else 'no'


def gap(a, b):
    return abs((date.fromisoformat(a) - date.fromisoformat(b)).days)


def counts(pairs, days=None):
    rows = [r for r in pairs if days is None or int(r['days_between']) <= days]
    return (len(rows), sum(r['fellow_used_group']=='yes' for r in rows),
            sum(r['other_used_group']=='yes' for r in rows))


def group_stories(rows):
    groups = defaultdict(dict)
    for r in rows:
        items = groups[r['address']]
        require(r['group'] not in items, 'repeated group in '+r['source'])
        items[r['group']] = r
    return list(groups.values())


ABBR={'Center for Security and Emerging Technology':'CSET',
      'Machine Intelligence Research Institute':'MIRI',
      'UC Berkeley Center for Human-Compatible AI':'UC Berkeley CHAI',
      'Centre for the Governance of AI':'GovAI',
      'Institute for AI Policy and Strategy':'IAPS'}

def group_label(group):
    def short(g):
        t=ABBR.get(g,g)
        if len(group)>1:
            return t.removesuffix(' Research').replace('Center for AI Safety','CAIS').replace('UC Berkeley ','')
        return t
    if len(group)==3:
        return ', '.join(map(short,group))
    return ' + '.join(map(short,group))

def extract(raw):
    out = {}
    awards = parse(raw['S05'])
    center, = {r['grantee'] for r in awards if r['grantee'] in raw['S39']}
    total = sum(int(r['dollars']) for r in awards if r['grantee']==center)
    out['awards.tsv'] = tsv('record grantee title dollars day day_published in_center_total source',
        [[r[k] for k in 'record grantee title dollars dated published'.split()] +
         [yes(r['grantee']==center), 'S05'] for r in awards])
    miri = parse(raw['S04'])
    out['institute_awards.tsv'] = tsv('record grantee title dollars day day_published source',
        [[r[k] for k in 'record grantee title dollars dated published'.split()]+['S04']
         for r in sorted(miri, key=lambda r:r['dated'])])
    institute = miri[0]['grantee']
    years = sorted(a['dated'][:4] for a in miri)
    period = years[0]+' to '+years[-1]
    out['sage.tsv'] = raw['S06']
    import xml.etree.ElementTree as ET
    payments = []
    for src,tag,amount,purpose in [('S44','GrantOrContributionPdDurYrGrp','Amt','GrantOrContributionPurposeTxt'),
                                   ('S45','RecipientTable','CashGrantAmt','PurposeOfGrantTxt')]:
        root = ET.fromstring(raw[src])
        for field in root.iter():
            field.tag = field.tag.split('}')[-1]
        payer = root.findtext('.//Filer/BusinessName/BusinessNameLine1Txt')
        year = root.findtext('.//TaxPeriodEndDt')
        require(year==index[src]['date'],'return end '+src)
        if src=='S45':
            require(root.findtext('.//ReturnTs').startswith('2026-11-16') and
                    root.findtext('.//MethodOfAccountingAccrualInd')=='X','return timing and method')
            root=root.find('.//IRS990ScheduleI')
        for node in root.iter(tag):
            name = node.findtext('RecipientBusinessName/BusinessNameLine1Txt','')
            if name in {miri[0]['grantee'].upper()+' INC','SAGE FUTURE INC','PALISADE RESEARCH INC','APOLLO RESEARCH PBC'}:
                payments.append([src,index[src]['file'].split('_')[0],payer,year,name,
                                 node.findtext(amount),node.findtext(purpose),yes(not name.startswith(institute.upper()))])
    out['payments.tsv'] = tsv('source filing payer year_end recipient dollars purpose used_in_stories', payments)
    require(raw['S39'].split('Our Supporters')[1].strip().startswith('Coefficient Giving'), 'supporter order')
    quotes = []

    def quote(i, src, where, text):
        require(text in raw[src], 'passage '+i)
        quotes.append([i, src, where, text, index[src]['address']])
        return straight(text)

    quote('profile', 'S07', 'Description', 'main funders')
    require(all(t in raw['S07'] for t in ('Dustin Moskovitz','Cari Tuna','co-founded Facebook')), 'profile')
    donor = quote('supporter','S39','Our Supporters','Coefficient Giving (formerly Open Philanthropy)').split(' (')[0]
    quote('publisher','S39','About','Tarbell is the publisher of Transformer')
    quote('independence','S39','About','Transformer retains full editorial independence from Tarbell')
    quote('policy','S40','Coverage','Tarbell Fellows should indicate their association with Tarbell on their author page on the partner outlet’s website.')
    quote('grant','S40','Coverage','Writing funded wholly or in part by a Tarbell grant should indicate this on the same page as the publication.')
    quote('conflict','S40','Conflicts of interest','Any affiliation or association, financial or otherwise, with a subject of a story should be disclosed.')
    quote('donors','S40','Donor relations','Our website lists all of our donors, with the exception of those giving less than $10,000/year who wish to remain anonymous.')
    control = quote('control','S40','Coverage','complete control over everything they publish')
    quote('epoch','S36','Data centers','funded by Coefficient Giving, Transformer’s primary funder')
    quote('shared','S14','Labs and watchdogs','they share funders')
    require('senior fellow for '+center in raw['S14'], 'story credit')
    quote('advocacy','S45','Schedule I, Palisade Research','POLICY ADVOCACY RELATED TO AI SAFETY RISKS')
    quote('survey','S44','Paid grants, institute','SURVEY ON PROGRESS IN AI')
    out['quotations.tsv'] = tsv('id source place words address', quotes)

    read = {r['key']:r for r in parse(raw['S10'])}
    require(len(read)==len(parse(raw['S10']))==len({r['address'] for r in read.values()}), 'read list')
    for row in read.values():
        require(row['edition']=='publisher' and row['headline'] and row['address'].startswith('https://'), 'publisher row')
        date.fromisoformat(row['day'])
    profiles = {r['key']:r for r in parse(raw['S02'])}
    profiles['village'] = profiles.pop('TIME Village')
    require(profiles['village']['words'] in ' '.join(raw['S42'].split()), 'TIME profile')
    by_address = {v['address']:k for k,v in index.items() if v['address']}
    stories, keys, ids = [], set(), {}
    # Prefer the visible headline where it differs from the list or metadata.
    headlines = {'S14':raw['S14'].split('TITLE: ')[1].splitlines()[0],
                 'S37':'AI agents are going rogue—the labs’ own training choices are a big reason why',
                 'S11':'Anthropic’s third-quarter results mean IPO math and history are not on its side, analysts say'}
    # The corrected compilation differs in exactly two cells per institute row.
    original = parse(raw['S41'])
    if 'S47' in raw:
        for a,b in zip(original,parse(raw['S47']),strict=True):
            changes=[i for i,(x,y) in enumerate(zip(a.values(),b.values(),strict=True)) if x!=y]
            require(changes==([8,9] if a['group']==institute else []),'compilation comparison')
            if changes:
                require(list(b.values())[8:10]==[f"0 (awarded ${sum(int(t['dollars']) for t in miri):,}, {period})",''],'correction')
        require('survey of AI Impacts' in raw['S48'],'survey attribution')
    for r in original:
        k,day,news,title,url,group,use,excerpt,paid,end,credit,payer = r.values()
        src = by_address[url]
        text = raw[src]
        keys.add(k)
        if k!='village':
            require([read[k][field] for field in ('arm','day','outlet','address')]==
                    ['fellow',day,news,url], 'story join '+src)
        else:
            require(k not in read and url not in {a['address'] for a in read.values()},'extra TIME story')
        title = headlines.get(src,title)
        require(straight(title) in straight(text), 'headline '+src)
        d = date.fromisoformat(day)
        require(day==index[src]['date'] and ('PUBLISHED: '+day in text or
                any(d.strftime(fmt) in text for fmt in ('%b %-d, %Y','%b %d, %Y'))), 'date '+src)
        for part in excerpt.split('[…]'):
            require(words(part) in words(text), 'use '+src)
        alias = group.replace('UC Berkeley ','').replace('Centre for the Governance of AI','GovAI')
        require(alias in text,'group '+src)
        bio = profiles[k]
        require((bio['day'],bio['outlet'])==(day,news) and 'Tarbell' in bio['words']
                and bio['Tarbell on the page about the writer']=='yes', 'profile '+src)
        named = bool(re.search(r'coefficient giving|open philanthropy|good ventures|openphil|moskovitz',text,re.I))
        require(named==payer.startswith('yes') and ('Tarbell' in text)==('Tarbell' in credit), 'credit '+src)
        pid = ids.setdefault(bio['our file'],f'P{len(ids)+1:02}')
        # Review the visible joint credits in the full page, without exporting names.
        joint = src in ('S17','S37')
        if joint:
            full = text.splitlines()[-1].rsplit(title,1)[-1]
            credit_line = full.split('Published')[0] if src=='S17' else full.split('October 16')[0]
            require(' and ' in credit_line.split('By ',1)[1][:100], 'joint credit '+src)
        purpose = ''
        if group==institute:
            grants = [a for a in miri if a['grantee']==group and date.fromisoformat(a['dated'])<d]
            require(len(grants)==len(miri),'award dates '+src)
            value = sum(int(a['dollars']) for a in grants)
            basis, end, funding = 'awarded, '+period, '', 'S04'
        else:
            require(date.fromisoformat(end)<d and int(paid)>0,'payment date '+src)
            basis, value, funding = 'paid, by tax returns', int(paid), 'S41'
            filing = [a for a in payments if a[7]=='yes' and a[4].startswith(group.upper()+' ') and a[3]<day]
            if filing:
                value = sum(int(a[5]) for a in filing)
                require(value==int(paid) and {a[3] for a in filing}=={end} and
                        len({a[6] for a in filing})==1, 'payment '+src)
                funding, purpose = filing[0][0], filing[0][6]
        # Retain only enough headline words to stay within the excerpt limit,
        # including the body quotation when there is one.
        if src in ('S36','S23'):
            width = 7 if src=='S36' else 10
            title = ' '.join(title.split()[:width]).rstrip(':')+'…'
        stories.append([day,news,title,url,group,use,value,basis,end,'yes',yes('Tarbell' in text),
                        yes(named),src,k,pid,yes(joint),funding,purpose])
    require(keys==set(profiles), 'profiles')
    out['stories.tsv'] = tsv('day newsroom headline address group how_used dollars_before_day basis last_return_year_ended tarbell_on_author_page tarbell_on_story_page group_funder_named source story_id profile_id other_writers_on_byline funding_source purpose_in_filing',stories)
    groups = group_stories(parse(out['stories.tsv']))
    others = {r['key']:r for r in parse(raw['S08'])}
    pairs = []
    for p in parse(raw['S09']):
        a,b = p.values()
        f,o = read[a],read[b]
        require(f['outlet']==o['outlet'] and f['ai_title']==o['ai_title']=='yes' and
                f['arm']=='fellow' and o['arm']=='other byline','pair '+a)
        addr = f['address']
        digest = ''
        if f['outlet']=='Foreign Affairs':
            # The final slug contains byline surnames. Keep the source key and
            # an exact check on the original URL without publishing those names.
            digest = sha256(addr.encode()).hexdigest()
            addr = addr.rsplit('/',1)[0]+'/…'
        if b in others:
            require((o['day'],o['outlet'])==(others[b]['day'],others[b]['outlet']), 'other join '+b)
        pairs.append([f['outlet'],f['day'],addr,o['day'],o['address'],gap(f['day'],o['day']),
                      yes(a in keys),yes(b in others),others[b]['group'] if b in others else '',a,b,digest])
    out['pairs.tsv'] = tsv('newsroom fellow_day fellow_address other_day other_address days_between fellow_used_group other_used_group other_group fellow_id other_id omitted_address_sha256',pairs)
    labels = {url: group_label(g) for g in groups for url in [next(iter(g.values()))['address']]}
    keys_out = out['stories.tsv'].splitlines()[0]+' card_groups card_newsroom'
    out['stories.tsv'] = tsv(keys_out,[r+[labels[r[3]],r[1].replace('The San Francisco','SF')] for r in stories])
    n = len(groups)
    n_bio = sum(next(iter(g.values()))['tarbell_on_story_page']=='yes' for g in groups)
    n_read = sum(r['arm']=='fellow' for r in read.values()) + len(keys-set(read))
    last = max(r[8] for r in stories)[:4]
    by_code = {v:k for k,v in ABBR.items()}
    by_code['CHAI'] = by_code.pop('UC Berkeley CHAI')
    by_code['CAIS'], = {r[4] for r in stories if r[4]=='Center for AI Safety'}
    require(set(by_code.values()) <= {r[4] for r in stories}, 'abbreviations')
    def glossary(*codes):
        return '   ·   '.join(k+' = '+by_code[k] for k in codes)
    n_pairs,fc,oc=counts(parse(out['pairs.tsv']))
    same,sf,so=counts(parse(out['pairs.tsv']),0)
    label = dict(title=f'One donor behind reporter and source. One story in {n} named it.',
        subtitle=f'{donor} awarded the {center} ${total/1e6:.1f} million. {len(ids)} Tarbell fellows wrote or co-wrote these stories. The groups in them had money from the same donor.',
        first=f'The {n} stories',middle='Who gives Tarbell its money',
        last=f"One of the {n}: '"+next(q[3] for q in quotes if q[0]=='shared')+"'",
        donor=donor,center=center,program=center.split()[0],read=n_read,
        legend=f'Hatched: awarded, {period}. All else: paid, by tax returns.',
        key1=glossary('CSET','CAIS','MIRI'),key2=glossary('CHAI','GovAI','IAPS'),
        comparison=f'Other writers use these groups, too: {oc} of {n_pairs} stories beside {fc} of {n_pairs} by fellows in the same newsrooms, {so} beside {sf} of {same} on the same day.',
        foot=f"All {n} have Tarbell on a page about the writer, {n_bio} of them on the page of the story. {n_read} stories by fellows could be read whole. Tarbell lists its donors and says that newsrooms have {control}. No paper found says that a donor asked for a story. Paid: by the donor's foundation and action fund, tax returns to {last}.")
    out['card.tsv'] = tsv('item text',label.items())
    return out


if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('papers',type=Path)
    ap.add_argument('--facts',type=Path)
    ap.add_argument('--write',action='store_true')
    args = ap.parse_args()
    for name,value in extract(sources(args.papers,args.facts)).items():
        if args.write:
            (T/name).write_bytes(value.encode())
        require((T/name).read_bytes()==value.encode(),name)
        print(name)
