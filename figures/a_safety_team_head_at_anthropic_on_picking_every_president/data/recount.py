"""Adds up the gifts of this page again.  python3 -I data/recount.py"""
import csv
from pathlib import Path
T=Path(__file__).resolve().parent.parent/'tables'; rd=lambda n:list(csv.DictReader(open(T/n,encoding='utf-8'),delimiter='\t')); bad=[]
G=rd('hubinger_gifts.tsv'); D=[g for g in G if g['party']=='D']; S={r['key']:r for r in rd('the_sums.tsv')}; M=rd('moskovitz_gifts.tsv'); K=rd('hubinger_by_kind.tsv')
net=lambda L:sum(int(g['usd'])-int(g['came_back']) for g in L); fed=[g for g in D if g['register']=='FEC']; rest=[g for g in D if g['register']!='FEC']
if {g['party'] for g in G}!={'D','none'}: bad.append('a party that is not on the page')
if len({(g['day'],g['who_got_it'],g['where']) for g in G})!=len(G): bad.append('a gift stands there twice')
if any(int(g['came_back'])>int(g['usd']) for g in G): bad.append('more came back than was given')
for k,L in (('hubinger_congress',fed),('hubinger_states',rest)):
    if net(L)!=int(S[k]['usd']) or min(g['day'] for g in L)!=S[k]['from_day'] or max(g['day'] for g in L)!=S[k]['to_day']: bad.append(k)
if sum(int(m['usd']) for m in M)!=int(S['moskovitz']['usd']): bad.append('moskovitz')
if sum(int(k['left_usd']) for k in K)!=net(D) or sum(int(k['lines']) for k in K)!=len(D): bad.append('the table by kind')
print(len(D),'lines to Democrats and their groups,',f'${net(D):,}','after what came back;',len(G)-len(D),'other lines;',f"${sum(int(m['usd']) for m in M):,}",'from Moskovitz')
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
