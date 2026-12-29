"""Extract just the additional text needed for the field and subtitle from the saved originals."""
import csv, hashlib, io, re, subprocess, sys
from pathlib import Path
from html.parser import HTMLParser

class Words(HTMLParser):
    def __init__(self):
        super().__init__()
        self.words=[]
        self.hidden=False
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'):self.hidden=True
    def handle_endtag(self,tag):
        if tag in ('script','style'):self.hidden=False
    def handle_data(self,data):
        if not self.hidden:self.words.append(data)

root=Path(__file__).resolve().parents[1]
def get(folder):
    result=io.StringIO()
    w=csv.writer(result,delimiter='\t',lineterminator='\n')
    w.writerow(['source_id','excerpt'])
    patterns={'S6':r'of16 (frontier AI companies or their employees)\.',
              'S8':r'(Industry-related funders include: Anthropic) OpenAI Foundation',
              'S11':r'able to test a series of (\w+) and Claude models'}
    with (root/'sources.tsv').open(encoding='utf8') as f:
        for r in csv.DictReader(f,delimiter='\t'):
            k=r['source_id']
            if k not in patterns:continue
            p=Path(folder)/r['file']
            b=p.read_bytes()
            if hashlib.sha256(b).hexdigest()!=r['sha256_of_the_saved_file']:raise ValueError(k)
            if p.suffix=='.pdf':
                text=subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode()
            else:
                parser=Words()
                parser.feed(b.decode('utf8'))
                text=' '.join(parser.words)
            match=re.search(patterns[k],' '.join(text.split()))
            if not match:raise ValueError('Missing excerpt in '+k)
            w.writerow([k,match.group(1)])
    return result.getvalue().encode()

if __name__=='__main__':
    path=root/'tables'/'excerpts.tsv'
    output=get(sys.argv[1])
    if '--write' in sys.argv:path.write_bytes(output)
    elif path.read_bytes()!=output:sys.exit('Changed excerpts')
