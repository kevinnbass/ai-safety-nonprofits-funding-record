"""python3 -I build/search_the_post.py   asks LessWrong for Holden Karnofsky's post of February 24, 2026 and counts the words of tables/the_search.tsv in it again.
With a file name behind it, it reads a saved answer of the site and asks nobody."""
import csv, html, json, re, sys, urllib.request
from pathlib import Path
Q = '{post(input:{selector:{_id:"HzKuzrKfaDJvQqmjh"}}){result{title postedAt user{displayName} contents{html}}}}'
def answer():
    if len(sys.argv) > 1: return json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    r = urllib.request.Request('https://www.lesswrong.com/graphql', json.dumps({'query': Q}).encode(), {'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'})
    return json.loads(urllib.request.urlopen(r, timeout=60).read())
def text(p): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'</(p|li|h\d|blockquote|div|tr|td)>', ' ', p['contents']['html'])))).replace('\u2019', "'")
def count(t, w): return len(re.findall(r'\b' + re.escape(w) + r'\b', t, re.I))
if __name__ == '__main__':
    p = answer()['data']['post']['result']; t = text(p); print(p['title'], '|', p['postedAt'][:10], '|', p['user']['displayName'], '|', len(t.split()), 'words')
    T = list(csv.DictReader(open(Path(__file__).resolve().parents[1] / 'tables/the_search.tsv', encoding='utf-8'), delimiter='\t')); bad = 0
    for r in T: n = count(t, r['word']); bad += n != int(r['in_the_post']); print(r['word'], n, '' if n == int(r['in_the_post']) else 'the table has ' + r['in_the_post'])
    print('search: ' + ('PASS' if not bad else 'the post has changed'))
