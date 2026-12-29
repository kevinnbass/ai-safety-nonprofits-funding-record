"""Check every mention, the five donors, the quotations, the page, the papers and all image pixels."""
import argparse
import csv
import hashlib
import html
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent


def equal(a, b, what):
    if a != b:
        raise ValueError(f'{what}: {str(a)[:160]} / {str(b)[:160]}')


def rows(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(args):
    M, N, F = rows('every_mention'), rows('names_in_both_texts'), rows('lawzeros_first_donors')
    U, B = 'in the UN brief, 20 pages', 'in the paper by Lu and Bengio, 6 pages'
    equal([(r['word'], int(r[U]), int(r[B])) for r in N][:3], [('OpenAI', 27, 12), ('Anthropic', 0, 5), ('Claude', 0, 3)], 'the counts')
    for r in N[:3]:
        equal([sum(1 for m in M if m['text'] == t and m['name'] == r['word']) for t in ('UN brief', 'paper by Lu and Bengio')], [int(r[U]), int(r[B])], 'the dots')
    equal((len(F), sum(1 for r in F if list(r.values())[2] != 'not among the named investors')), (5, 3), 'the donors')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# A United Nations panel kept OpenAI\u2019s case and left out Claude\u2019s three.', 'headline')
    C = rows('the_four_cases')
    equal([(r['whose AI'].split()[0], r['in the warning']) for r in C], [('OpenAI\u2019s', 'kept'), ('Claude', 'left out'), ('Claude', 'left out'), ('An', 'left out')], 'the cases')
    G = rows('the_two_failure_tables')
    o, c = 'words on OpenAI\u2019s case', 'cases with Claude'
    equal([(sum(1 for r in G if r['text'] == t), sum(1 for r in G if r['text'] == t and r[o]), sum(1 for r in G if r['text'] == t and r[c]), sum(1 for r in G if r['text'] == t and r[c].replace('Britain', '').strip('; '))) for t in ('paper by Lu and Bengio', 'UN brief')], [(10, 8, 9, 8), (7, 7, 0, 0)], 'the failure tables')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000), (True, True), 'limits, alt')
    if args.papers:
        import subprocess
        T = {}
        for f, k in (('un_brief.pdf', U), ('lu_bengio.pdf', B)):
            t = subprocess.run(['pdftotext', str(args.papers/f), '-'], capture_output=True, text=True).stdout
            T[k] = ' '.join(t.replace('\u2019', "'").split())
            t = re.sub(r'https?://\S+', '', t)
            equal([len(re.findall(r['word'].replace(' ', r'\s+'), t)) for r in N], [int(r[k]) for r in N], 'the names in '+f)
        for k, w in ((U, 'Parts of this report have been adapted from Lu, Q., & Bengio, Y. (2026).'), (U, 'METR is an independent nonprofit commissioned to audit the incident'), (U, 'Risk of Losing Human Control'),
                     (B, 'Anthropic later disclosed three incidents involving AI agents using different Claude models'), (B, 'gained unauthorised access to three organisations'), (B, 'LawZero, Canada'),
                     (U, 'The report does not represent the views of the United Nations'), (U, 'Agentic misalignment: How LLMs could be insider threats'), (B, 'an Australian user asked an OpenClaw agent using Claude'), (B, 'removing the person at the front of the queue'), (B, "the UK's AI Security Institute (AISI)")):
            equal(w in T[k], True, w)
        V = {'UN brief': subprocess.run(['pdftotext', '-layout', '-f', '11', '-l', '12', str(args.papers/'un_brief.pdf'), '-'], capture_output=True, text=True).stdout,
             'paper by Lu and Bengio': subprocess.run(['pdftotext', '-layout', str(args.papers/'lu_bengio.pdf'), '-'], capture_output=True, text=True).stdout.split('Table 1. Failure modes revealed by the incidents.')[1].split('What These Incidents Reveal')[0]}
        equal('Table 2. Failure modes revealed by the OAI-HF incident' in V['UN brief'], True, 'the title of the panel\u2019s table')
        # In the paper's table every cell of the first column starts with one of two words, so this counts its rows a second way.
        equal(len(re.findall(r'(?m)^\s*(?:Model-level|System-level)\s{2,}\S|^BOTH', re.sub(r'(?m)^\s*Model-level and.*\n\s*[Ss]ystem-level', 'BOTH', V['paper by Lu and Bengio']))), 10, 'the rows of the paper\u2019s table')
        equal(len(re.findall(r'(?m)\s{3,}(?:Goals|Environment|Capabilities)(?: and (?:environment|capabilities))?\s{3,}\S', V['UN brief'])), 7, 'the rows of the panel\u2019s table')
        for r in G:
            v = ' '.join(V[r['text']].replace('\u2019', "'").split())
            for w in (r[o], r['words on such a case']):
                equal(w in v, True, r['failure mode']+': '+w)
        equal([len(re.findall('Anthropic|Claude|AISI|gym', V['UN brief']))], [0], 'the panel\u2019s table')
        for r in C:
            if r['paper'] == 'lu_bengio.pdf':
                equal(r['words'] in T[B], True, r['case'])
        equal([len(re.findall(w, T[U])) for w in ('AISI|Security Institute', 'waitlist|gym-|gym class', 'Mythos')], [0, 0, 0], 'the three cases in the brief')
        equal('there is no reported evidence of this behaviour in real-world' in T[U] or 'no reported evidence of this behaviour' in T[U], True, 'the line behind the blackmail sentence')
        r = subprocess.run(['pdftotext', str(args.papers/'un_press_release.pdf'), '-'], capture_output=True, text=True).stdout
        equal((r.count('OpenAI'), r.count('Anthropic'), r.count('Claude'), 'is not an isolated observation of misaligned goals' in ' '.join(r.split())), (2, 0, 0, True), 'the press release')
    if args.papers:
        equal([len(re.findall(w, T[U], re.I)) for w in ('AISI', 'AI Security Institute', r'\bgym\b', 'OpenClaw', 'waitlist')], [0]*5, 'the other cases in the brief')
        t = subprocess.run(['pdftotext', '-f', '10', '-l', '10', '-x', '0', '-y', '0', '-W', '300', '-H', '900', str(args.papers/'un_brief.pdf'), '-'], capture_output=True, text=True).stdout
        equal('used blackmail or leaked information' in ' '.join(t.split()), True, 'the study on page 10')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        def read(f):
            s = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(script|style).*?</\1>', '', (args.papers/f).read_text(encoding='utf-8', errors='replace'))))
            return re.sub(r' ,', ',', ' '.join(s.replace('*', '').replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"').split()))
        for f, w in [('un_members.html', 'Qinghua Lu Australia'), ('un_members.html', "served as the Panel's inaugural Co-Chairs, elected by its members on 3 March 2026"), ('un_faq.html', 'reviewed by the full panel and agreed by the Panel before publication'),
                ('un_faq.html', 'required to disclose all financial, professional, or personal interests that could create a conflict of interest'), ('un_faq.html', 'global early-warning system'),
                ('anthropic_three_incidents.html', 'then gained unauthorized access to the real systems of three different organizations'), ('anthropic_three_incidents.html', 'Jul 30, 2026'),
                ('lawzero_launch.html', 'Jaan Tallinn, Open Philanthropy'), ('lawzero_launch.html', 'have made donations to the project as part of its incubation phase'), ('lawzero_300m.html', 'NVIDIA, and Jaan Tallinn'),
                ('anthropic_20210528.txt', 'The Series A round was led by Jaan Tallinn'), ('anthropic_20210528.txt', 'Dustin Moskovitz, the Center for Emerging Risk Research, Eric Schmidt, and others'), ('schmidt_about.html', 'created and funded by Eric and Wendy Schmidt'),
                ('moskovitz_team_page.txt', 'main funders'), ('metr_bengio.html', 'Yoshua Bengio Advisor'), ('aisi_incident_report.html', C[2]['words']), ('aisi_incident_report.html', 'with 2 actions involving OpenAI\'s GPT-5.6-Sol'), ('aisi_incident_report.html', 'by one agent (Mythos 5)'), ('aisi_incident_report.html', 'with access to the open internet, and with some safety filters disabled'),
                ('anthropic_sept_9.html', 'at no point did Claude attempt to coordinate with other agents. Claude also never attempted to conceal evidence of its actions.'), ('anthropic_on_the_uk_case.html', 'this incident is of a very different nature to the OpenAI'),
                ('anthropic_on_the_uk_case.html', 'a severe form of dishonesty'), ('anthropic_on_the_uk_case.html', 'The model then created fake user identities'), ('metr_about_20250107.html', 'Yoshua Bengio Advisor'), ('lawzero_300m.html', 'Jaan Tallinn via the Silicon Valley Community Foundation'),
                ('anthropic_misalignment.html', 'Claude Opus 4 blackmailed the user 96% of the time'), ('anthropic_misalignment.html', 'models from all developers'), ('anthropic_misalignment.html', 'This research was a collaboration between Anthropic, Aengus Lynch'), ('arxiv_2510.html', 'Aengus Lynch')]:
            equal(w in read(f), True, f+': '+w)
        print('Papers match.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        equal((ROOT/link).is_file(), True, 'local link '+link)
    import draw_card
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            equal(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, True, 'image '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, f = line.split('  ', 1)
        equal(digest(ROOT/f), h, f)
    print('Every dot matches; Anthropic 0 times in the brief, 5 times in the paper.')
    print('Card, previews and manifest match.')
    print('count: PASS')


def rows_of(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, AttributeError) as exc:
        sys.exit('count: FAIL — '+str(exc))
