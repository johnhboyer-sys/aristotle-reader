"""Breaks a good placement in each way validate should catch, and wants each to be caught. python3 -I test_place.py B L"""
import copy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import place as P
b, l = int(sys.argv[1]), int(sys.argv[2]); g = P.placement(b, l); bad = 0
if P.validate(b, l, g): sys.exit('the good file does not pass')
def case(name, f, want):
    global bad
    d = copy.deepcopy(g); f(d); e = P.validate(b, l, d); ok = any(want in x for x in e); bad += not ok; print('ok  ' if ok else 'MISS', name, '|', (e or ['passed'])[0][:110])
mid = len(g['ross']) // 2
case('a line of Ross dropped', lambda d: d['ross'].pop(mid), 'the lines are not')
case('Ross words invented', lambda d: d['ross'][mid].__setitem__(1, 'words that are not there'), 'not found after')
case('Greek evidence from another line', lambda d: d['ross'][mid].__setitem__(2, 'Κλεοπάτρα'), 'not on the line')
case('two lines of Ross swapped', lambda d: (lambda r: (r[mid].__setitem__(1, g['ross'][mid + 1][1]), r[mid + 1].__setitem__(1, g['ross'][mid][1])))(d['ross']), 'not found after')
case('medium with no reason', lambda d: d['ross'][mid].__setitem__(slice(3, 5), ['medium', '']), 'no reason')
case('a part of the draft left out', lambda d: next(s for s in d['starts'] if s['ids'])['ids'].pop(), 'ids missing')
case('a start at words not in its line', lambda d: d['starts'][-1].__setitem__('gr', 'Κλεοπάτρα'), 'is not in')
case('starts out of order', lambda d: d['starts'].reverse(), 'order of the Greek')
case('a pointer Aquinas does not have', lambda d: d['starts'][-1].__setitem__('pointer', [g['paras'][0]['n'], 'arma virumque']), 'pointer')
case('a paragraph lost', lambda d: d['paras'].pop(3), 'each once')
case('a paragraph before the one before it', lambda d: next(p for p in reversed(d['paras']) if p.get('from') and not p.get('back') and not p.get('sets_out')).update({'from': g['ross'][0][0], 'to': g['ross'][1][0]}), 'goes back')
case('a paragraph outside the lecture', lambda d: d['paras'][-1].update({'from': '1003a21', 'to': '1003a22'} if b != 4 else {'from': '980a21', 'to': '980a22'}), 'outside the lecture')
def gap(d):
    for p in d['paras']:
        if p.get('from') and not p.get('sets_out'): p.update({'from': g['ross'][0][0], 'to': g['ross'][0][0]})
case('lines nobody covers', gap, 'no paragraph covers')
case('a mark whose Latin is wrong', lambda d: d['marks'][0].__setitem__('la', 'arma virumque'), 'not in the Latin')
case('a mark whose Greek is wrong', lambda d: d['marks'][0].__setitem__('greek', [[g['ross'][0][0], 'Κλεοπάτρα']]), 'is not in')
case('ross_end wrong', lambda d: d.__setitem__('ross_end', 'words that are not there'), 'ross_end') if g.get('ross_end') else None
sys.exit(f'{bad} missed' if bad else 0)
