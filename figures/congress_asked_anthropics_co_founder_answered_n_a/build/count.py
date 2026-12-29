"""Checks the returns, the awards, the days, the papers' words, the page and every pixel of the pictures."""
import argparse
import csv
import hashlib
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card

ROOT = Path(__file__).resolve().parent.parent


def need(ok, what):
    if not ok:
        raise ValueError(what)


def rows(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def check(a):
    board, days, src = rows(ROOT/'tables/seedai_board_by_returns.tsv'), rows(ROOT/'tables/the_days.tsv'), rows(ROOT/'sources.tsv')
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    clark = {r['year']: (r['title'].upper(), float(r['hours a week'])) for r in board if r['name'].upper() == 'JACK CLARK'}
    need(clark == {'2021': ('SECRETARY', 1), '2022': ('SECRETARY', 15), '2023': ('SECRETARY', 2), '2024': ('SECRETARY', 1)}, 'four returns')
    need({r['year'] for r in board} == {'2021', '2022', '2023', '2024', '2025'}, 'the return for 2025 is read, too')
    awards = {r['day']: int(r['dollars']) for r in days if r['dollars']}
    need(awards == {'2024-04-08': 1500000, '2025-03-24': 1610178, '2026-04-22': 1884282}, 'awards')
    need(all(f'${v:,}' in page and f'${v:,}' in alt for v in awards.values()), 'awards on the page')
    need([r['day'] for r in days] == sorted(r['day'] for r in days) and all(r['source'].startswith('https://') for r in days), 'days')
    need("doesn't say what counts as an interest" in page and "don't say what counts as an interest" in alt and 'unpaid' in alt, 'the limits stand on the page')
    need(page.startswith('# '+' '.join(draw_card.title).replace('’', "'").replace('“', '"').replace('”', '"')+'\n'), 'title')
    if a.papers:
        read = lambda n: ' '.join((a.papers/n).read_text(encoding='utf-8', errors='replace').split())
        for n, words in {'house_testimony_clark_20240206.txt': ['critical that the United States invests ambitiously in a National AI Research Resource', 'proud to have endorsed the CREATE AI Act'],
                         'house_form_clark_typed_words.txt': ['has an interest in the subject matter of the hearing?', 'N/A'], 'other_witness_form_20240206.txt': ['has an interest in the subject matter of the hearing? If so, please list the name of', 'None.'],
                         'house_charter_20240206.txt': ['the recommendations from the National AI Research Resource (NAIRR) Task Force'], 'house_bio_clark_20240206.txt': ['AI Index at Stanford University', 'OECD', 'National AI Advisory Committee'],
                         'seedai_about_20250611.txt': ['Board Members Jack Clark Jack is a co-founder at Anthropic, an AI safety and research company'], 'funder_words_seedai.csv': ['form a “policy shop” to work on policy development and handle inbound requests from policymakers'],
                         'anthropic_series_a_20210528.txt': ['Dustin Moskovitz'], 'moskovitz_team_page.txt': ['main funders'], 'gifts_to_seedai.tsv': ['1500000 WORK ON AI POLICY'],
                         'house_china_form_clark_typed_words.txt': ['has an interest in the subject matter of the hearing? YES NO.', '06/20/2025'], 'create_ai_act_20230728.txt': ['Anthropic, NewMexico.AI, and SeedAI'],
                         'seedai_about_20261227.txt': ['should grow from practice, not precede it', 'current and past funding partners', 'Anthropic PBC']}.items():
            for w in words:
                need(w in read(n), n+': '+w)
        need('SeedAI' not in read('house_bio_clark_20240206.txt') and 'Clark' not in read('funder_words_seedai.csv') and 'Clark' not in read('seedai_about_20260128.txt'), 'not there')
        for r in src:
            if (a.papers/r['file']).is_file():
                need(hashlib.sha256((a.papers/r['file']).read_bytes()).hexdigest() == r['sha256'], 'paper '+r['file'])
        print('Papers match.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)\)', page+limits):
        need((ROOT/link).is_file(), 'link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'picture '+name)
    for l in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = l.split('  ', 1)
        need(hashlib.sha256((ROOT/n).read_bytes()).hexdigest() == h, 'manifest '+n)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as e:
        sys.exit('count: FAIL: '+str(e))
