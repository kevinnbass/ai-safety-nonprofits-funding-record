"""The questions of Prometheus Science Bowl by subject, and the awards of Open Philanthropy, now Coefficient Giving, to programs for teenagers.
python3 -IB data/count_quiz.py FOLDER     FOLDER holds the saved papers of sources.tsv
The questions come out of the quiz's own 45 published packets, one row a question. The awards come out of the donor's own file: everything whose page speaks of high school, high-schoolers or students from 16 on, and the third award for the same essay contest.
Three pages have such words and stay out: two on prison reform, and a fellowship whose page only mentions such a program."""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

WORDS = re.compile(r'high[- ]school|high-schoolers|aged 16', re.I)
OTHER = ('We Got Us Now', 'JustLeadershipUSA', 'Century Fellowship')
NOT_ONLY = (('Rationality — General Support (2022)', 'no, ages 16 to 20'), ('European Summer', 'no, ages 16 to 19'), ('Contest (2021)', 'no, its page names no age'), ('Precipice', 'no, other ages, too'), ('Apollo', 'no, first-year college students, too'), ('Community Building', 'no, only in part'))
KIND = (('Atlas', 'scholarships and a summer program'), ('European Summer', 'summer program'), ('SPARC', 'summer program'), ('Bit by Bit', 'coding courses'), ('Precipice', 'essay contest'), ('Apollo', 'debate camp'), ('Science Bowl', 'the quiz'), ('Community Building', 'a new project'))
usd = lambda v: f'${v:,.0f}'


def questions(folder):
    return list(csv.DictReader(open(Path(folder) / 'quiz_questions.tsv', encoding='utf-8'), delimiter='\t'))


def subjects(folder):
    c = Counter(r['category'] for r in questions(folder))
    return sorted(c.items(), key=lambda x: (x[0] not in ('X-Risk', 'Longtermism'), -x[1], x[0]))


def packets(folder):
    return len({r['packet'] for r in questions(folder)})


def awards(folder):
    """month as printed, dollars, award, kind, whether its page names nobody older than high school students"""
    out = []
    for r in csv.DictReader(open(Path(folder) / 'cg_grants_archive.csv', encoding='utf-8-sig')):
        g = r['Grant']
        if WORDS.search(' '.join(map(str, r.values()))) and not g.startswith(OTHER) or g == 'Center for Applied Rationality — SPARC' or 'Precipice Essay' in g:
            name = 'Effective Altruism Community Building Projects' if 'Community Building' in g else ' '.join(g.split())
            out.append((r['Date'], float(re.sub(r'[^\d.]', '', r['Amount'])), name, next(k for w, k in KIND if w in g), next((n for w, n in NOT_ONLY if w in g), 'yes')))
    M = 'January February March April May June July August September October November December'.split()
    return sorted(out, key=lambda r: (r[0].split()[1], M.index(r[0].split()[0]), -r[1]))


def taxes(folder):
    """the two lines of the action fund's return for 2022"""
    return [(r['year'], usd(float(r['amount'])), r['purpose']) for r in csv.DictReader(open(Path(folder) / 'action_fund_2022_quiz.tsv', encoding='utf-8'), delimiter='\t')]


def tables(folder):
    S, A = subjects(folder), awards(folder)
    n = sum(v for _, v in S)
    return {
        'the_questions_by_subject.tsv': (['subject', 'questions', 'share'], [(k, v, f'{100 * v / n:.1f} percent') for k, v in S]),
        'the_awards.tsv': (['month', 'dollars', 'award', 'kind', 'nobody_older_than_high_school'], [(d, usd(v), g, k, h) for d, v, g, k, h in A]),
        'the_tax_return.tsv': (['year', 'dollars', 'purpose'], taxes(folder)),
    }


if __name__ == '__main__':
    F = sys.argv[1]
    print('packets', packets(F), 'questions', len(questions(F)), 'awards', len(awards(F)), usd(sum(a[1] for a in awards(F))), '| nobody older than high school', sum(a[4] == 'yes' for a in awards(F)), usd(sum(a[1] for a in awards(F) if a[4] == 'yes')))
    for n, (h, L) in tables(F).items():
        print(n, h)
        for r in L:
            print('  ', r)
