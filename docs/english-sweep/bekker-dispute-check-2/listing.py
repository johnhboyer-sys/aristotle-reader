"""moves/README.md from moves/*.json, and the totals: python3 -I listing.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); WS = ['GA', 'HA', 'Prob', 'RhetAl', 'Oec', 'Mech', 'Phgn', 'Mirab', 'VV', 'MXG', 'Col', 'Aud', 'Lin', 'Spir']; T = [0] * 6
md = ['# What the second readings change, work by work', '', '`move`: the number is on the new word now. `both words`: R4 or R5 decides one of them, so nothing moves until John’s answers. `stay`: both later readers were elsewhere, but the readings together keep the file’s word.', '']; tab = ['| Work | read again | at least one later reader keeps the word | move, by the count | move, by all the readings | both words | stay |', '|---|---|---|---|---|---|---|']
for w in WS:
    o = json.load(open(f'{H}/moves/{w}.json')); v = [o['read'], o['holds'], sum(m['by'] == 'count' for m in o['move']), sum(m['by'] != 'count' for m in o['move']), len(o['record']), len(o['stay'])]; assert v[0] == sum(v[1:]), w; T = [a + b for a, b in zip(T, v)]; tab.append(f'| {w} | ' + ' | '.join(map(str, v)) + ' |')
    for k, t in (('move', 'Move'), ('record', 'Both words'), ('stay', 'Stay')):
        if o[k]: md += [f'## {w}: {t.lower()}', '', '| | before | ' + ('now' if k == 'move' else 'the other word') + ' | why |', '|---|---|---|---|'] + [f"| {m['n']} | {m['file_words']} ({m['file_rule']}) | {m['new_words']} ({m['rule']}) | {m['why']} |" for m in o[k]] + ['']
tab.append('| **all** | ' + ' | '.join(f'**{x}**' for x in T) + ' |'); open(f'{H}/moves/README.md', 'w').write('\n'.join(md)); print('\n'.join(tab))
