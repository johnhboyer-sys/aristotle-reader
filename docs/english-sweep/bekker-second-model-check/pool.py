"""How many settled numbers of each audit had been in dispute, and how many of those are R7: python3 -I pool.py RESULTS (as in draw.py). Column starts apart; open and hand-set numbers left out."""
import json, os, re, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'draw.py'), encoding='utf-8').read(); exec(src[src.index('def disputed'):src.index('for nm, (wk')])      # its own test and its OUT
T = [0] * 4
print('| | settled | in dispute | of these R7 | agreed |\n|---|---|---|---|---|')
for w in ('Meta', 'Phys', 'Cael', 'DA', 'GC', 'Mete', 'Rhet', 'Pol'):
    R = [r for r in json.load(open(f'{sys.argv[1]}/{w}.json')) if r['how'] not in OUT and not r.get('card') and not r.get('top') and not re.search(r'[ab]1$', r['n'])]; d = [r for r in R if disputed(r)]; q = [len(R), len(d), sum(r['rule'] == 'R7' for r in d), len(R) - len(d)]; T = [a + b for a, b in zip(T, q)]; print(f'| {w} | ' + ' | '.join(map(str, q)) + ' |')
print('| all | ' + ' | '.join(map(str, T)) + ' |')
