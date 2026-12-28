"""The tables of this page, worked out of its papers.  tables(FOLDER) -> {file: (head, lines)}
FOLDER holds our_films.tsv, our_candidates.tsv, our_elections.tsv and the House's two roll calls, house_roll_145_20250522.xml and house_roll_190_20250703.xml"""
import xml.etree.ElementTree as E
from pathlib import Path
# topic, film, second of the picture, picture, the words quoted
PAIRS = (
    ('Tax cuts', ('CR10827260752444784641', 21.2, 'evans_tax_breaks.jpg', 'Billionaires and big corporations got tax breaks.'), ('CR17807781110478798849', 15.2, 'maloy_tax_cuts.jpg', 'She delivered tax cuts for working families.')),
    ('Taxes', ('CR15305169706516742145', 5.6, 'foushee_giveaways.jpg', "fighting Trump's giveaways to billionaires"), ('CR09857362269770350593', 18.6, 'delacruz_cut_taxes.jpg', 'cut taxes and regulations')),
    ("Trump's agenda", ('CR04269630983273185281', 16.0, 'allred_agenda.jpg', "one of the strongest voices against Trump's deportation agenda"), ('CR08874134029675266049', 13.3, 'mealer_agenda.jpg', "Alex will drive Trump's agenda")),
    ('ICE and the border', ('CR17552747395551330305', 5.0, 'foushee_ice.jpg', 'leading the fight to hold ICE accountable'), ('CR16451648622740635649', 5.3, 'mealer_border_patrol.jpg', 'border patrol backs Alex Mealer')),
    ('Whose word counts', ('CR04503131587604381697', 2.6, 'bores_sanders.jpg', 'Our Revolution, the movement founded by Bernie Sanders, says vote for Alex Bores'), ('CR14150858213053956097', 8.0, 'maloy_endorsed.jpg', 'President Trump gave Celeste his complete and total endorsement')),
)
PLACE = {'Gabe Evans': 'Colorado', 'Celeste Maloy': 'Utah', 'Valerie Foushee': 'North Carolina', 'Carlos De La Cruz': 'Texas', 'Colin Allred': 'Texas', 'Alex Mealer': 'Texas', 'Alex Bores': 'New York'}


def rows(p):
    x = [q.split('\t') for q in p.read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(x[0], q)) for q in x[1:]]


def tables(folder):
    folder = Path(folder)
    F = {r['film']: r for r in rows(folder / 'our_films.tsv')}
    C = {r['name']: r for r in rows(folder / 'our_candidates.tsv')}
    out = []
    for n, (topic, a, b) in enumerate(PAIRS, 1):
        for side, (film, sec, pic, words) in zip(('Jobs and Democracy PAC', 'Defending Our Values PAC'), (a, b)):
            r = F[film]
            if r['paid_for_by'] != side or words not in r['words_spoken'] or r['says_ai'] != 'no':
                raise ValueError(film)
            out.append((str(n), topic, side, r['for_or_against'], r['candidate'], PLACE[r['candidate']], r['first_day'], r['last_day'], words, pic, f'{sec:.1f}', r['youtube'], film))
    votes = []
    for f in ('house_roll_145_20250522.xml', 'house_roll_190_20250703.xml'):
        T = E.parse(folder / f).getroot()
        M = T.find('vote-metadata')
        V = {(v.find('legislator').get('unaccented-name'), v.find('legislator').get('state')): v.find('vote').text for v in T.iter('recorded-vote')}
        t = M.find('vote-totals/totals-by-vote')
        votes.append((M.find('legis-num').text, M.find('rollcall-num').text, M.find('action-date').text, M.find('vote-question').text, t.find('yea-total').text, t.find('nay-total').text, V['Evans (CO)', 'CO'], V['Maloy', 'UT']))
    money = [(n, PLACE[n], C[n]['pac'], C[n]['for_or_against'], f"${float(C[n]['dollars']):,.0f}", C[n]['the_election_of_the_ads'], C[n]['in_the_end']) for n in ('Gabe Evans', 'Celeste Maloy')]
    return {
        'the_ten_ads.tsv': (['pair', 'topic', 'paid_for_by', 'for_or_against', 'candidate', 'state', 'first_day_on_google', 'last_day_on_google', 'words_spoken', 'picture', 'second', 'film', 'google_ad'], out),
        'the_two_votes.tsv': (['bill', 'roll_call', 'day', 'question', 'yes', 'no', 'gabe_evans', 'celeste_maloy'], votes),
        'the_money.tsv': (['candidate', 'state', 'paid_for_by', 'for_or_against', 'dollars', 'the_election_of_the_ads', 'in_november'], money),
    }
