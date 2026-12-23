"""The two pictures. Toward one: four different lines to one red disc. Proportion: one shape, drawn twice, nothing in red."""
from math import cos, sin, radians
STYLES = ['', ' stroke-dasharray="11 6"', ' stroke-dasharray="0.1 8.4" stroke-linecap="round" style="stroke-width:4.6px"', 'double']

def toward(centre, size, rows, claim, uid):
    cx, cy, r = 296, 150, 60; o = ''
    for (word, verb), y, a, st in zip(rows, (44, 115, 185, 256), (-50, -17, 17, 50), STYLES):
        c, s = cos(radians(a)), sin(radians(a)); x1, y1 = cx-(r+15)*c, cy+(r+15)*s
        d = f'M126 {y}H188C{214} {y} {x1-30*c:.1f} {y1+30*s:.1f} {x1:.1f} {y1:.1f}'
        o += f'<path class="ln" d="{d}"{"" if st == "double" else st}{' style="stroke-width:7.5px"' if st == "double" else ""}/>'
        if st == 'double': o += f'<path class="gap" d="{d}"/>'
        px, py = -s, -c   # across the arrow
        tip, bx, by = (cx-(r+3)*c, cy+(r+3)*s), x1-1*c, y1+1*s
        o += f'<path class="hd" d="M{tip[0]:.1f} {tip[1]:.1f}L{bx+7*px:.1f} {by+7*py:.1f}L{bx-7*px:.1f} {by-7*py:.1f}Z"/>'
        o += f'<text class="w" x="2" y="{y+8}">{word}</text><text class="v" x="159" y="{y-9}">{verb}</text>'
    return f'<svg viewBox="0 0 360 300" role="img" aria-label="{claim}">{o}<circle class="one" cx="{cx}" cy="{cy}" r="{r}"/><text class="w onet" x="{cx}" y="{cy+size*.36:.1f}" style="font-size:{size}px">{centre}</text></svg>'

def proportion(pairs, claim):
    o = ''
    for (inner, outer, line), cx in zip(pairs, (88, 272)):
        o += f'<circle class="out" cx="{cx}" cy="118" r="78"/><circle class="in" cx="{cx}" cy="93" r="42"/><text class="w int" x="{cx}" y="100">{inner}</text><text class="w outt" x="{cx}" y="171">{outer}</text><text class="v" x="{cx}" y="226">{line}</text>'
    return f'<svg viewBox="0 0 360 240" role="img" aria-label="{claim}">{o}<path class="eq" d="M172.5 113h15M172.5 123h15"/></svg>'

FIGS = dict(
 FIG_HEALTH=toward('HEALTH', 27, [('DIET', 'keeps'), ('MEDICINE', 'makes'), ('COMPLEXION', 'shows'), ('BODY', 'can have')], 'A diet keeps health, a medicine makes it, a complexion shows it, a body can have it: four different relations to one thing', 'h'),
 FIG_SUBSTANCE=toward('SUBSTANCE', 22, [('QUALITY', 'of'), ('PROCESS', 'toward'), ('PRIVATION', 'lack of'), ('PRODUCER', 'makes')], 'A quality is of a substance, a process is toward it, a privation is a lack of it, a producer makes it: four different relations to substance', 's'),
 FIG_SIGHT=proportion([('SIGHT', 'BODY', 'as sight is in the body'), ('REASON', 'SOUL', 'so reason is in the soul')], 'As sight is in the body, so reason is in the soul: the same relation twice'),
 FIG_STRAIGHT=proportion([('STRAIGHT', 'LENGTH', 'as straight is in length'), ('WHITE', 'COLOUR', 'so white is in colour')], 'As the straight is in length, so the white is in colour: the same relation in two categories'),
)
