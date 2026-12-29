"""Additional checks on the inherited README. See README for the four inputs."""
from pathlib import Path
import hashlib, html, re, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import serialize, T

def context(folder):
    def extract(name,pattern,url):
        data=(folder/name).read_bytes()
        raw=data.decode('utf-8')
        if name.endswith('.html'):
            raw=re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ',raw)
            raw=html.unescape(re.sub('<[^>]+>',' ',raw))
        sentence=re.search(pattern,' '.join(raw.split()))[0]
        return name,hashlib.sha256(data).hexdigest(),url,sentence
    return serialize(['file','sha256','address','excerpt'],[
        extract('bsky_20260330_stake.txt',r'Our Anthropic shares .*?benefit\.',
                'https://bsky.app/profile/moskov.goodventures.org/post/3miawblqk7224'),
        extract('semafor_20260903.html',r'was launched in .*?Cari Tuna',
                'https://www.semafor.com/article/09/03/2026/coefficient-givings-ceo-on-silicon-valley-40-billion-philanthropy-boom'),
        extract('words.tsv',r'Fellows are placed .*?months\.', 'https://www.tarbellcenter.org/fellowship'),
        extract('epoch.html',r'Coefficient Giving General Support \w+ \d+ \$[\d,]+ USD',
                'https://epoch.ai/about/transparency')])

if __name__=='__main__':
    data=context(Path(sys.argv[1]))
    path=T/'context.tsv'
    if '--write' in sys.argv:path.write_text(data)
    if path.read_text()!=data:raise ValueError(path.name)
    print('Additional excerpts and hashes match.')
