"""Makes the tables of this page out of the saved pages.
python3 -IB build/make_tables.py PAPERS OUT_FOLDER   (PAPERS holds list2023_page.html and the folder pages2024)"""
import hashlib
import html
import re
import sys
from collections import Counter
from pathlib import Path
SITE = 'https://time.com'
FELLOWS = ('Harry Booth', 'Tharin Pillay')  # on Tarbell fellowships at Time, by Tarbell's own pages
OPENAI, OWNER, ELEVEN = "Time's deal with OpenAI", "companies tied to Time's owner", "Time's deal with ElevenLabs"


def words(t):
    """what a reader sees of a page, without its programs"""
    s = re.sub(r'(?is)<(script|style|noscript).*?</\1>', ' ', t)
    s = re.sub(r'(?i)</(p|div|li|h\d|section)>', '\n', s)
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    return '\n'.join(x for x in (re.sub(r'\s+', ' ', l).strip() for l in s.split('\n')) if x)


def items(t):
    """[address, name, writers] of every page of the list, out of the list that Time puts into each page"""
    t, out = t.replace('\\\\\\"', "'").replace('\\"', '"'), {}
    B = t.split('"__typename":"CollectionItem","title":"')[1:]
    for b in (x.split('"__typename":"CollectionCategoryCategorySponsorship')[0].split('"__typename":"Article')[0] for x in B):
        name = html.unescape(b.split('"')[0]).replace('\\u0026', '&')
        u = re.search(r'"url":"(/collections/time100-ai(?:-2024)?/\d+/[^"]+)"', b)
        if not u:
            continue
        w = re.findall(r'"__typename":"Author","title":"([^"]+)"', b)
        g = re.search(r'"guest_author":"([^"]*)"', b)
        w = list(dict.fromkeys(w)) or ([g[1].strip("'\\ ")] if g and g[1] else [])
        if u[1] in out and w and out[u[1]][1] and out[u[1]][1] != w:
            raise ValueError('two writers for ' + u[1])
        if u[1] not in out or w:
            out[u[1]] = (name, w)
    return [[SITE + u, n, ' and '.join(w)] for u, (n, w) in out.items()]


def kinds(note):
    k = []
    if 'OpenAI and TIME have a licensing' in note:
        k.append(OPENAI)
    if 'Marc Benioff' in note:
        k.append(OWNER)
    if 'ElevenLabs' in note:
        k.append(ELEVEN)
    if not k:
        raise ValueError('a note of another kind: ' + note)
    return ' and '.join(k)


def company(note):
    m = re.search(r'Investors in (.+?) (?:also )?include Salesforce', note)
    return m[1] if m else ('Salesforce' if 'Benioff is CEO of Salesforce' in note else '')


def second(P):
    L, R = items((P / 'tuna_time_20240905.html').read_text(encoding='utf-8')), []
    files = {p.stem: p for p in (P / 'pages2024').glob('*.html')}
    if len(L) != 99 or len(files) != 99:
        raise ValueError(f'not 99 pages: {len(L)} {len(files)}')
    for u, name, w in L:
        p = files[u.rstrip('/').split('/')[-1]]
        t = p.read_text(encoding='utf-8')
        v = words(t)
        by = re.search(r'(?m)^by (.+)$', v)[1].split('/')[0].strip()
        meta = html.unescape(re.search(r'<meta name="creator" content="([^"]*)"', t)[1])
        if not by == meta == w or '"datePublished":"2024-09-05' not in t:
            raise ValueError(f'the writer or the day: {name} {by} {meta} {w}')
        note = [x for x in dict.fromkeys(re.findall(r'Disclosure: [^\n]+', v))]
        if len(note) > 1:
            raise ValueError('two notes: ' + name)
        note = note[0].replace('\u2019', "'").replace(' ,', ',') if note else ''
        if 'Tarbell' in v or (w != 'TIME Staff') == bool(re.search('Open Philanthropy|Moskovitz|Good Ventures', v)) or re.search('Bajekal|Henshall', v):
            raise ValueError('a page that names the group or the fellowship: ' + name)
        R.append([name, w, 'yes' if note else 'no', kinds(note) if note else '', company(note), 'yes' if w in FELLOWS else 'no', u, hashlib.sha256(p.read_bytes()).hexdigest()])
    return ['page_on', 'writer_as_printed', 'disclosure', 'about', 'company_of_the_owner_note', 'by_a_reporter_on_a_tarbell_fellowship', 'address', 'sha256'], R


def first(P):
    L = items((P / 'list2023_page.html').read_text(encoding='utf-8'))
    if len(L) != 97 or any(not w for *_, w in L):
        raise ValueError(f'not 97 pages with a writer: {len(L)}')
    if any(re.search('Tuna|Moskovitz', n) for _, n, _ in L):
        raise ValueError('Tuna or Moskovitz on the first list')
    return ['page_on', 'writer_as_printed', 'address'], [[n, w, u] for u, n, w in L]


def writers(A, B):
    a, b = Counter(r[1] for r in B), Counter(r[1] for r in A)
    names = sorted(set(a) | set(b), key=lambda n: (-b[n], -a[n], n))
    return ['writer_as_printed', 'pages_on_the_first_list', 'pages_on_the_second_list'], [[n, str(a[n]), str(b[n])] for n in names]


def notes(A):
    """what the notes are about; a page with a note on two things counts in both rows"""
    C = Counter(k for r in A for k in (OPENAI, OWNER, ELEVEN) if k in r[3])
    return ['about', 'pages'], [[k, str(C[k])] for k in (OPENAI, OWNER, ELEVEN)]


def tables(P):
    P = Path(P)
    A, B = second(P), first(P)
    return {'the_99_pages_of_2024.tsv': A, 'the_97_pages_of_2023.tsv': B, 'writers.tsv': writers(A[1], B[1]), 'disclosure_notes.tsv': notes(A[1])}


if __name__ == '__main__':
    P, out = sys.argv[1:]
    for n, (H, R) in tables(P).items():
        (Path(out) / n).write_text('\n'.join('\t'.join(r) for r in [H] + R) + '\n', encoding='utf-8')
        print(n, len(R))
