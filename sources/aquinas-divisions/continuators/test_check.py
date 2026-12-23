"""python3 -I test_check.py : a good outline passes, and each fault is refused for its own reason."""
import copy
import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location('c', Path(__file__).resolve().parent / 'check.py')
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
A = {'author': 'Cajetan', 'lectio': '2.10'}
GOOD = [
    {'id': 'T:1', 'parent': 'W', 'en': 'Consequences of modal enunciations', 'la': 'hic determinare intendit de consequentiis earum', 'said': '2.10.1', 'first': '2.10.1', 'ibi': None, 'broad': True, **A},
    {'id': 'T:1.1', 'parent': 'T:1', 'en': 'The consequences according to the opinion of others', 'la': 'primo, ponit consequentias earum secundum opinionem aliorum', 'said': '2.10.1', 'first': '2.10.2', 'ibi': None, 'broad': False, **A},
    {'id': 'T:1.2', 'parent': 'T:1', 'en': 'The truth on the consequences, from a correction of that opinion', 'la': 'secundo, examinando et corrigendo dictam opinionem', 'said': '2.10.1', 'first': '2.10.5', 'ibi': 'ergo impossibile et non impossibile', 'broad': False, **A},
]
FAULTS = [   # (node, field, value, words the report must have)
    (1, 'la', 'tertio, nihil dicit', 'la not found'), (2, 'ibi', 'quod non est hic', 'ibi found neither'),
    (1, 'author', 'Aquinas', 'author'), (1, 'author', None, 'author'), (2, 'en', 'The argument stated', 'rejected kind'),
    (2, 'en', 'The doubt', 'rejected kind'), (1, 'arg', True, 'headed only by its place'), (2, 'first', '2.11.1', 'outside'),
    (2, 'en', GOOD[1]['en'], 'same heading'), (1, 'parent', 'T:9', 'missing or later'), (2, 'first', '2.10.1', 'before its elder'),
]
bad = [f'the good outline: {x}' for x in c.problems('Int', GOOD, ['2.10'])]
for i, f, v, want in FAULTS:
    o = copy.deepcopy(GOOD)
    o[i][f] = v
    got = c.problems('Int', o, ['2.10'])
    if not any(want in x for x in got):
        bad.append(f'{f}={v!r} not caught as {want!r}: {got}')
for args, want in (([], ['2.10']), 'empty'), ((GOOD, ['2.99']), 'no such'), ((GOOD, ['2.10', '2.11']), 'no part begins'), ((GOOD, []), 'no lectures'):
    if not any(want in x for x in c.problems('Int', *args)):
        bad.append(f'{want!r} not caught')
print('\n'.join(bad) or f'OK: 1 good outline, {len(FAULTS) + 4} faults')
sys.exit(bool(bad))
