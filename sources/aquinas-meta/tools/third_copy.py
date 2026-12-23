"""The third copy of Rowan: the text layer of the two PDFs in archive.org's open item AquinasCommentaryOnTheMetaphysics
(Aquinas.CommentaryOnTheMetaphysicsOfAristotleI.pdf and …Ii.pdf). Its title pages are Regnery's of 1961, and each paragraph
carries the print's page number ("Bk 7 Lsn 4 Sct 1351 p 517 |"), but it is a transcription typed out afresh, not a photograph
of the printed page. It is not kept in the repository. Set AQM_PRINT to a folder holding vI.txt and vIi.txt (`pdftotext` of each).

    third() -> {n: (page, text)}   the commentary only; blank lines are its paragraph breaks
    aristotle() -> {(section, book): (page, text)}   Rowan's English of the Latin Aristotle, by his section number"""
import os, re, sys
NUM = r'(\d+[a-f]?)'
def pages():
    P = os.environ.get('AQM_PRINT') or sys.exit('set AQM_PRINT')
    for v in ('vI.txt', 'vIi.txt'):
        t = open(f'{P}/{v}', encoding='utf-8').read()
        t = re.sub(r'\n\s*\d+\s*\n+\f', '\n', t).replace('\f', '\n')
        yield v, t.split('\n')
ALONE = ('1161', '1188', '1405', '1485', '1618')   # first paragraphs of a lesson with neither tag nor heading before them
def chunks():
    """(kind, book, lesson, section, page, text): kind 'c' commentary, 'a' Aristotle"""
    out = []
    for v, ls in pages():
        i = next(k for k, l in enumerate(ls) if re.match(r'^PROLOGUE\s*$|^BOOK VI\s*$', l) and k > 60); cur = None; mode = None; last = 0 if v == 'vI.txt' else 1143
        for l in ls[i:]:
            if re.match(r'^\s*(FOOTNOTES|Footnotes)\s*$', l) or re.match(r'^(Ari )?Bk \d+ Lsn \d+ Sct \d+\w? Fn ', l): break
            if re.match(r'^LESSON \d+\b', l): mode = 'h'; cur = None; continue
            if re.match(r"^ARISTOTLE.S TEXT", l): mode = 'a'; cur = None; continue
            m = re.match(r'^' + NUM + r'\.\s+(.*)$', l)     # the first paragraph of a lesson has no tag, and no heading stands before it
            if m and m[1] == str(last + 1) and (mode != 'c' or m[1] in ALONE): mode = 'c'; last += 1; cur = ['c', None, None, m[1], None, [m[2]]]; out.append(cur); continue
            m = re.match(r'^(Ari )?Bk (\d+) Lsn (\d+) Sct (\d+\w?) p (\d+) \|\s*(.*)$', l)
            if m:
                k = 'a' if m[1] else 'c'; body = m[6]; q = re.match(NUM + r'\.\s*(.*)', body)
                if q and q[1] == m[4]: body = q[2]
                mode = k; last = int(m[4].rstrip('abcdef')) if k == 'c' else last; cur = [k, int(m[2]), int(m[3]), m[4], int(m[5]), [body]]; out.append(cur); continue
            if mode in ('a', 'c'):
                m = re.match(r'^' + NUM + r'\.\s+(.*)$', l)
                if cur is None and m and mode == 'a': cur = [mode, None, None, m[1], None, [m[2]]]; out.append(cur); continue
                if re.match(r'^Chapter \d+\s*$', l): continue
                if cur is not None and l.strip(): cur[5].append(l.strip())
    return out
def join(ls):
    s = ' '.join(ls); s = re.sub(r'\s*†\d+', '', s); return re.sub(r'\s+', ' ', s).strip()
def third(kind='c'):
    T, last = {}, None
    for k, b, l, n, p, ls in chunks():
        if k != kind: continue
        key = n if kind == 'c' else (n, b)
        if key in T: T[key] = (T[key][0] or p, T[key][1] + '\n\n' + join(ls))
        else: T[key] = (p, join(ls))
    return T
if __name__ == '__main__':
    T = third(); print(len(T), 'paragraphs;', [n for n in map(str, range(1, 2664)) if n not in T]); print(T['750'][1][:300]); print(T['1442c'][1][-200:]); print(T['2663']); print(len(third('a')))
