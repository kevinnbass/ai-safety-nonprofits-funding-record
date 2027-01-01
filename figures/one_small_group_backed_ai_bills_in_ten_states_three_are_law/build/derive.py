"""Run with the folder containing the papers in sources.tsv. Only --write changes files."""
import csv, hashlib, html, io, re, subprocess, sys
from pathlib import Path
from datetime import datetime
from xml.etree import ElementTree
from PIL import Image, ImageDraw, ImageChops
ROOT=Path(__file__).resolve().parents[1]

def rows(n):
    with (ROOT/n).open(encoding='utf8') as f: return list(csv.DictReader(f,delimiter='\t'))

def assemble(folder, write=False):
    refs={r['source_id']:r for r in rows('sources.tsv')}
    def save(name,data):
        p=ROOT/name
        if write: p.write_bytes(data)
        elif p.read_bytes()!=data: raise ValueError(name+' differs from sources')
    def tab(name,records):
        f=io.StringIO()
        w=csv.DictWriter(f,fieldnames=list(records[0]),delimiter='\t',lineterminator='\n')
        w.writeheader()
        w.writerows(records)
        save('tables/'+name+'.tsv',f.getvalue().encode())
    def path(i): return folder/refs[i]['file']
    def text(i):
        p=path(i)
        raw=p.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=refs[i]['sha256_of_the_saved_file']: raise ValueError('Changed source '+i)
        if raw.startswith(b'%PDF'):
            s=subprocess.check_output(['pdftotext']+([] if i=='S38' else ['-layout'])+[str(p),'-']).decode()
            return re.sub(r'(?m)^ *\d+  +','',s)
        s=raw.decode('utf8','replace')
        if p.suffix in ('.html','.htm'):
            s=html.unescape(re.sub('<[^>]*>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',s)))
        return s
    src={i:' '.join(text(i).split()) for i in refs if i!='S29'}
    def grab(i,expr):
        m=re.search(expr,src[i],re.I)
        if not m: raise ValueError(i+' missing '+expr)
        return m[0]
    bills=[r for r in rows('tables/bills.tsv') if r['about']=='AI']
    byid={r['bill'].split(',')[0].split(' (')[0]:r for r in bills}
    # Cross-check the twelve entries against the project's own list, which
    # lists the New York companions under the act name.
    for key,r in byid.items():
        grab('S1',re.escape(r['state'])+r' (?:Section 164 of )?'+re.escape(key))
    # Michigan: the last stage, and both chambers away until the next session opens
    grab('S34',r're-referred to Committee on Communications and Technology')
    grab('S43',r'Senate adjourned until Wednesday, January 13, 2027')
    grab('S43',r'House adjourned until Wednesday, January 13, 2027')
    grab('S44',r'House NON-concurred in the Senate amendment')
    grab('S45',r'general court shall be dissolved on the next day preceding the first Wednesday of January')
    grab('S35',r'RAISE Act .S6953B/A6453B.')
    grab('S20',r'SECTION 164\.')
    grab('S10',r'Parentheses indicate a Speculation Grant awarded')
    grab('S9',r'<BusinessNameLine1>RESTRICTED</BusinessNameLine1>')
    grab('S9',r'SHARED STAFF AND OPERATING COSTS WITH FOUNDATION FOR SECURE AI')
    grab('S2',r'We do not accept corporate funding')
    grab('S23',r'LB1083 .{1,65}?Secure AI Project support')
    # Date of the indicated record, never an inferred filing date. Short editorial
    # descriptions sit next to their supporting passages in chronology.tsv.
    specs=[
    ('HB25-1212','CO','S33','02/11/2025','Filed','Protect whistleblowers','Lost','S33','retaliating against a worker for, disclosing','S33','Status Lost'),
    ('HB 4668','MI','S34','6/24/2025','Filed','Hire an auditor yearly','Died in committee','S21','not less than once per year, a large developer shall retain a reputable third-party auditor','S43','Any business, bill or joint resolution pending at the final adjournment of a regular session held in an odd numbered year shall carry over with the same status to the next regular session'),
    ('SB 53','CA','S11','September 29, 2025','Signed','Publish plans, report incidents','Law','S11','publicly disclose their safety and security protocols, report the most critical safety incidents','S11','signed Senator Scott Wiener.*?into law'),
    ('RAISE Act','NY','S35','December 19, 2025','Signed','Publish plans, report incidents','Law','S35','create and publish information about their safety protocols, and report incidents to the State','S35','today signed legislation to require AI frameworks'),
    ('LB 1083','NE','S36','January 15, 2026','Filed','Publish a child safety plan','Postponed','S37','publish on its website a public safety and child protection plan','S36','Apr 17, 2026 Indefinitely postponed'),
    ('HB 286','UT','S22','Jan 27, 2026','Press','Publish plans, report incidents',"Didn't pass*",'S22','publish safety plans, report incidents','S1','Favorably recommended by the House Committee on Economic Development by unanimous vote'),
    ('HB 1898','TN','S24','April 16, 2026','Press','Publish safety plans',"Didn't pass*",'S24','developing and publishing general safety plans','S1','referred to the Senate Commerce and Labor Committee'),
    ('SB 315','IL','S13','July 6, 2026','Signed','Hire an auditor yearly','Law','S14','shall annually retain a third party to perform an independent audit of compliance','S13','signed the Artificial Intelligence Safety Measures Act into law'),
    ('S.3228','MA','S20','July 24, 2026','Senate','Hire an auditor yearly','Passed Senate','S20','shall annually retain a third party to perform an independent audit of compliance','S1','Passed by MA Senate'),
    ('A5864','NJ','S19','DECEMBER 3, 2026','Filed','Hire an outside examiner','Introduced','S19','retain a frontier examiner to perform ongoing, continuous assessment','S19','INTRODUCED DECEMBER 3, 2026'),
    ('AB 1','CA','S15','December 7, 2026','Filed','Pay state-assigned evaluators','Introduced','S16','shall compensate its assigned embedded evaluators at a reasonable market rate','S15','Introduces AB 1'),
    ('SB 27','CA','S17','December 7, 2026','Filed','File monthly AI reports','Introduced','S18','monthly frontier visibility reports','S17','announced the introduction')]
    data=[]
    for key,abbr,ref,day,event,duty,outcome,dref,quote,sref,record in specs:
        r=byid[key]
        date=grab(ref,day)
        fmt='%m/%d/%Y' if '/' in date else '%b %d, %Y' if date.startswith('Jan ') else '%B %d, %Y'
        iso=datetime.strptime(date,fmt).date().isoformat()
        short=r['bill'].split('(')[1].strip(')').replace(', ',' / ') if key=='RAISE Act' else r['bill'].replace(', section ',' §')
        data.append(dict(date=iso,event=event,date_source=ref,state=r['state'],abbr=abbr,bill=r['bill'],display=short,
                         outcome=outcome,status_source=sref,status_passage=grab(sref,record),original_status=r['status'],
                         duty=duty,duty_source=dref,duty_passage=grab(dref,quote),outside=r['checkers'],law=r['law']))
    tab('chronology',sorted(data,key=lambda r:r['date']))
    sys.path.insert(0,str(ROOT/'build'))
    from draw_card import make_register
    tab('register',make_register(data))
    # Match literal full sentences after removal of line numbers and layout whitespace.
    matches=[]
    for line in text('S14').splitlines():
        ident,words,url=line.split('\t')
        words=' '.join(words.split())
        if words.endswith('.') and len(words.split())>=15 and words in src['S20']:
            matches.append(dict(il_row=ident,ma_source='S20',words=words,count=len(words.split()),il_source='S14'))
    matches.sort(key=lambda x:-x['count'])
    top=matches[0]
    pages=subprocess.check_output(['pdftotext','-layout',str(path('S20')),'-']).decode().split('\f')
    for n,page in enumerate(pages,1):
        lines=[(m[1],m[2]) for m in re.finditer(r'(?m)^ *(\d+)  +(.+)$',page)]
        if top['words'] in ' '.join(' '.join(t for _,t in lines).split()):
            a=next(i for i,t in lines if top['words'][:30] in t)
            b=next(i for i,t in lines if top['words'][-25:] in t)
            break
    else: raise ValueError('No PDF match')
    tab('matches',matches)
    # Original page, at 4 pixels per point. Highlight matched words only, retaining adjacent context.
    pix=subprocess.check_output(['pdftoppm','-f',str(n),'-l',str(n),'-singlefile','-r','288',
                                 '-x','272','-y','1678','-W','1892','-H','420','-png',str(path('S20'))])
    im=Image.open(io.BytesIO(pix)).convert('RGB')
    overlay=Image.new('RGB',im.size,'white')
    d=ImageDraw.Draw(overlay)
    for j,(x,x2) in enumerate([(156,538),(71,540),(71,534),(71,224)]):
        y=round((422.8+j*27.598)*4)-1678
        d.rectangle((x*4-272,y,x2*4-272,y+59),fill='#ffe582')
    buf=io.BytesIO()
    ImageChops.multiply(im,overlay).save(buf,'PNG')
    save('build/audit.png',buf.getvalue())
    m=rows('tables/money.tsv')
    def amt(i,tag):
        return int(ElementTree.parse(path(i)).find('.//{*}'+tag).text)
    gifts=amt('S8','ContributionsGiftsGrantsEtcAmt')+amt('S9','CYContributionsGrantsAmt')
    revenue=amt('S8','TotalRevenueAmt')+amt('S9','CYTotalRevenueAmt')
    if gifts!=sum(int(r['value']) for r in m[:2]) or revenue-gifts!=amt('S9','CYOtherRevenueAmt'):raise ValueError('receipts')
    if (amt('S9','CYTotalExpensesAmt')!=int(m[7]['value']) or
        int(ElementTree.parse(path('S9')).find('.//{*}FeesForServicesLobbyingGrp/{*}TotalAmt').text)!=int(m[6]['value']) or
        src['S2'].count('Read full bio')!=int(m[5]['value'])):
        raise ValueError('expenses, fees or team listing')
    fund=grab('S10','Survival and Flourishing Fund')
    award=grab('S10',r'Secure AI Project Main:.{1,140}?Speculation: \(\$[\d,]+\)')
    amount=int(award.split('$')[-1].strip(')').replace(',',''))
    if amount!=max(int(r['value']) for r in m[2:4]):raise ValueError('fund')
    grab('S10','only the Speculation Grant amount is meant to be granted')
    org=rows('tables/quotations.tsv')[0]['who']
    person=grab('S7',r'\w+ \w+ Co-Founder & Chief Executive Officer').split(' Co-Founder')[0]
    before=next(r['exact_words'].split('worked at the ')[1].split(' as')[0] for r in rows('tables/people.tsv') if 'chief executive' in r['job_today'])
    grab('S9','PRESIDENT &amp; CHIEF EXECUTIVE OFFICER')
    grab('S7',before)
    grab('S16','assign one or more embedded evaluators to the large frontier developer')
    grab('S19','Frontier examiner. means a third party')
    grab('S7','as Policy Lead')
    if 'organization501cTypeTxt="4"' not in src['S9']: raise ValueError('organization type')
    grab('S38','shall not require the disclosure of the name or address of any contributor')
    grab('S39','advising the sponsors of California.s AB 1 and SB 27 on drafting')
    tab('context',[dict(group=org,list_day=grab('S1',r'\d+ December \d{4}'),fund=fund,
        first_year=amt('S8','TaxYr'),last_year=amt('S9','TaxYr'),gifts=gifts,other=revenue-gifts,revenue=revenue,
        award=amount,unmatched_if_included=gifts-amount,chief=person,former=before,employees=amt('S9','TotalEmployeeCnt'),
        ma_page=n,ma_lines=a+'–'+b,ma_section=grab('S20',r'Section 3A\. \(a\)'),il_section=grab('S14',r'subsection \(d\) of Section 10'),
        sources='S1 S7 S8 S9 S10 S14 S20')])

if __name__=='__main__': assemble(Path(sys.argv[1]),'--write' in sys.argv)
