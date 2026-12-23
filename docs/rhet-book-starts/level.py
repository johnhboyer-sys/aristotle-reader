"""The level columns' anchors for Rhetoric II.1 and III.1, after the two books were
begun where they begin (1377b16 and 1403b6, not 1378a16 and 1404a6).

pipeline/data/level/Rhet ties a Greek word to an English one by its place in the
chapter. Freese's chapters now start earlier, so every place in his II.1 and III.1
moves by a fixed number of words; Roberts's do not move. Neither translation had an
anchor for the reopened lines: the rows below, read by hand, supply about one a line.
Safe to run twice. Writes nothing unless every row names the word that stands there.

usage (repo root, after a build of Rhet): python3 docs/rhet-book-starts/level.py"""
import json, re, sys
from pathlib import Path

fold = lambda w: w.lower().replace('’', "'")
words = lambda t: re.findall(r"[A-Za-z’'-]+", t)          # the reader's resolveWords
OLD_START = {2: ('1378a', 16), 3: ('1404a', 6)}

# line.token word@place, for the reopened lines only
ROWS = {
    (2, 'english'): """1377b16.4 must@7 1377b16.6 exhorting@10 1377b17.0 praising@13 1377b17.4 accusing@16 1377b18.1 opinions@23
1377b18.4 useful@28 1377b19.2 for@35 1377b19.9 enthymemes@43 1377b20.2 each@49 1377b20.8 speeches@55 1377b21.0 judgement@63
1377b21.7 deliberative@69 1377b22.2 judicial@72 1377b22.5 necessary@81 1377b22.10 speech@88 1377b23.2 demonstrative@90
1377b23.5 convincing@92 1377b24.0 certain@106 1377b24.4 judge@114 1377b24.8 difference@126 1377b25.1 conviction@131
1377b25.2 especially@132 1377b26.1 forensic@140 1377b26.6 show@146 1377b27.2 think@159 1377b27.4 disposed@163
1377b28.4 disposed@177 1377b29.6 useful@190 1377b30.4 disposed@209 1377b31.2 for@214 1377b31.5 love@220
1377b32.0 wrathful@224 1377b32.7 altogether@231 1378a1.1 degree@236 1378a1.6 favorably@243 1378a2.1 judgement@251
1378a2.6 trifling@269 1378a2.11 hates@273 1378a3.0 reverse@276 1378a3.4 desires@284 1378a3.6 hopes@289 1378a4.2 pleasant@299
1378a4.7 good@313 1378a5.1 unemotional@319 1378a5.5 reverse@327 1378a6.5 conviction@333 1378a6.8 three@334
1378a7.7 belief@346 1378a8.3 sense@354 1378a8.7 goodwill@357 1378a9.0 wrong@361 1378a9.6 advice@372 1378a10.1 all@378
1378a10.9 want@387 1378a11.0 opinions@393 1378a11.5 viciousness@401 1378a12.0 say@406 1378a12.2 sensible@413
1378a12.9 goodwill@418 1378a13.1 may@421 1378a13.4 best@429 1378a13.6 know@434 1378a14.4 necessary@443
1378a14.8 appears@449 1378a15.4 hearers@458""",
    (2, 'secondary'): """1377b16.6 supporting@10 1377b17.0 eulogies@18 1377b17.4 prosecution@23 1377b18.1 opinions@34 1377b18.8 convince@47
1377b19.9 enthymemes@53 1377b20.2 each@63 1377b20.6 kinds@67 1377b20.9 since@83 1377b22.3 verdict@103 1377b22.6 not@109 1377b22.10 speech@118 1377b23.2 demonstrative@119 1377b23.5 belief@123
1377b24.0 character@130 1377b24.4 hearers@135 1377b25.2 Particularly@147 1377b25.6 political@149
1377b26.1 lawsuits@154 1377b26.4 character@167 1377b27.2 thought@174 1377b28.0 also@183 1377b28.4 frame@195
1377b29.3 look@204 1377b29.6 important@208 1377b30.0 political@210 1377b30.4 frame@220 1377b31.0 lawsuits@224
1377b31.5 friendly@229 1377b32.0 angry@242 1377b32.7 totally@249 1378a1.1 intensity@258 1378a1.6 friendly@262
1378a2.1 judgement@271 1378a2.6 little@278 1378a2.11 hostile@285 1378a3.0 opposite@289 1378a3.4 eager@295
1378a3.6 hopes@300 1378a4.2 pleasant@308 1378a4.7 good@320 1378a5.1 indifferent@327 1378a5.5 not@333
1378a6.5 confidence@342 1378a6.8 three@348 1378a7.7 believe@353 1378a7.10 proof@359 1378a8.3 sense@363
1378a8.7 goodwill@368 1378a9.0 False@369 1378a9.6 advice@373 1378a10.5 one@376 1378a10.9 want@392 1378a11.0 form@398
1378a11.5 badness@407 1378a12.0 say@411 1378a12.2 sensible@420 1378a12.9 disposed@426 1378a13.1 may@431
1378a13.4 recommend@436 1378a13.6 know@439 1378a14.4 follows@452 1378a14.8 thought@458 1378a15.5 trust@469""",
    (3, 'english'): """1403b6.1 three@2 1403b6.5 attention@7 1403b7.0 first@12 1403b7.5 proofs@16 1403b7.7 secondly@17 1403b8.1 style@18
1403b8.6 arrangement@22 1403b9.3 proofs@34 1403b9.10 three@40 1403b10.3 nature@46 1403b10.6 why@48 1403b11.2 affected@67
1403b11.4 judges@63 1403b12.1 speakers@77 1403b12.4 demonstrated@89 1403b13.4 enthymemes@98 1403b13.7 derived@101
1403b14.4 special@106 1403b14.9 commonplaces@111 1403b15.2 style@118 1403b15.8 sufficient@123 1403b16.3 say@130
1403b16.5 must@133 1403b16.10 say@138 1403b17.1 contributes@143 1403b17.5 appear@148 1403b18.4 first@153 1403b18.7 natural@159 1403b19.0 first@165 1403b19.3 things@170 1403b19.8 persuasiveness@173
1403b20.0 second@176 1403b20.5 style@181 1403b20.7 third@185 1403b21.4 greatest@191 1403b21.7 treated@199
1403b22.7 tragedy@212 1403b22.9 rhapsody@214 1403b23.4 themselves@220 1403b24.3 clear@226 1403b24.9 rhetoric@237 1403b25.7 poetry@242 1403b26.3 dealt@247 1403b26.5 Glaucon@249 1403b27.1 delivery@255
1403b27.5 voice@260 1403b27.9 used@270 1403b28.1 emotion@274 1403b28.4 loud@279 1403b28.7 low@282 1403b28.9 intermediate@284
1403b29.3 tones@288 1403b29.9 intermediate@294 1403b30.0 rhythms@299 1403b30.4 three@307
1403b31.3 volume@313 1403b31.5 rhythm@315 1403b32.0 prizes@326 1403b32.4 contests@329 1403b33.1 greater@338
1403b33.5 poets@345 1403b34.4 contests@352 1403b34.7 corruptness@356 1403b35.0 government@361 1403b35.4 treatise@364
1403b36.3 style@375 1403b36.4 lately@378 1403b36.8 vulgar@388 1404a1.3 whole@392 1404a1.6 opinion@399
1404a2.7 right@409 1404a3.2 necessary@411 1404a3.9 right@417
1404a4.2 more@423 1404a5.0 pain@431 1404a5.3 justice@436 1404a5.6 fighting@440""",
    (3, 'secondary'): """1403b6.1 three@7 1403b7.0 first@9 1403b7.5 persuasion@14 1403b7.7 second@15 1403b8.1 style@17
1403b8.6 arrangement@26 1403b9.3 persuasion@41 1403b9.10 three@48 1403b10.3 what@51 1403b10.6 why@55 1403b11.2 emotions@78
1403b11.4 judges@81 1403b12.1 speakers'@91 1403b12.4 proving@95 1403b13.4 Enthymemes@102 1403b13.7 derived@115
1403b14.4 special@119 1403b14.9 lines@122 1403b15.2 style@133 1403b15.8 enough@140 1403b16.3 say@146
1403b16.5 must@149 1403b16.10 say@151 1403b17.1 help@157 1403b17.5 impression@165 1403b18.0 speech@168
1403b18.4 first@170 1403b18.7 naturally@177 1403b19.0 first@181 1403b19.3 facts@189 1403b20.0 second@192
1403b20.3 facts@198 1403b20.5 language@201 1403b20.7 third@203 1403b21.1 affects@216 1403b21.4 greatly@221
1403b21.7 neglected@229 1403b22.7 tragic@243 1403b22.9 recitation@247 1403b23.4 themselves@254 1403b24.3 plain@257
1403b24.9 oratory@268 1403b25.7 poetry@273 1403b26.3 studied@278 1403b26.5 Glaucon@280 1403b27.5 voice@296
1403b27.9 express@298 1403b28.1 emotions-of@301 1403b28.4 loudly@303 1403b28.7 softly@304 1403b28.9 between@306
1403b29.5 high@310 1403b29.7 low@311 1403b29.9 intermediate@313 1403b30.0 rhythms@318 1403b30.4 three@325
1403b31.5 rhythm-that@333 1403b32.0 prizes@352 1403b32.4 contests@356 1403b33.1 more@367
1403b33.5 poets@370 1403b34.4 contests@376 1403b34.7 defects@383 1403b35.0 institutions@387 1403b35.4 treatise@390
1403b36.3 language@406 1403b36.4 late@410 1404a1.3 whole@426 1404a1.6 appearances@434
1404a3.4 attention@438 1404a3.2 cannot@450 1404a3.9 right@454 1404a4.2 satisfied@464 1404a5.0 annoy@467
1404a5.1 delight@473 1404a5.3 fairness@479 1404a5.6 fight@481""",
}


def chapter_words(book, slot, chapter='1'):
    segs = json.loads(Path(f'build/dist/Rhet/book-0{book}.json').read_text(encoding='utf-8'))['segments']
    if slot == 'secondary':
        return [w for s in segs for p in s.get('ross') or [] if p['chapter'] == chapter for w in words(p['text'])]
    out, inside = [], False
    for s in segs:
        text, at = s['english']['text'], 0
        for c in s.get('chapterStarts') or []:
            if inside:
                out += words(text[at:c['engOffset']])
            at, inside = c['engOffset'], c['chapter'] == chapter
        if inside:
            out += words(text[at:])
    return out


def key(row):
    return int(row[0][:-1]), row[0][-1], int(row[1]), row[2]


def tokens(book):
    segs = json.loads(Path(f'build/dist/Rhet/book-0{book}.json').read_text(encoding='utf-8'))['segments']
    return {(s['column'], str(l['n'])): len(l['tokens']) for s in segs for l in s['greek']}


def new_rows(book, slot, have):
    """The hand rows, each at the standing of its word nearest the place given (the
    places were read off a numbered list), less those that would turn back in the English."""
    size, rows, missing = tokens(book), [], []
    items = ROWS[(book, slot)].split()
    for ref, target in zip(items[::2], items[1::2]):
        col, n, tok = re.fullmatch(r'(\d+[ab])(\d+)\.(\d+)', ref).groups()
        assert int(tok) < size[(col, n)], ref
        word, at = target.split('@')
        near = [i for i in range(max(0, int(at) - 4), int(at) + 5) if i < len(have) and fold(have[i]) == fold(word)]
        if near:
            rows.append([col, n, int(tok), '1', min(near, key=lambda i: abs(i - int(at))), word])
        else:
            missing.append(f'{ref} {target}: {have[int(at) - 4:int(at) + 5]}')
    if missing:
        sys.exit(f'{book} {slot}, nothing written:\n' + '\n'.join(missing))
    rows.sort(key=key)
    best = []                                              # the longest run that only goes forward
    for r in rows:
        before = max((b for b in best if b[-1][4] < r[4]), key=len, default=[])
        best.append(before + [r])
    return max(best, key=len), len(rows)


if __name__ == '__main__':
    for book, start in OLD_START.items():
        path = Path(f'pipeline/data/level/Rhet/book-0{book}.json')
        raw = path.read_text(encoding='utf-8')
        doc = json.loads(raw)
        for slot in ('english', 'secondary'):
            have = chapter_words(book, slot)
            rows = doc['t'][slot]['a']
            opened = [r for r in rows if r[3] == '1' and (int(r[0][:-1]), r[0][-1], int(r[1])) < (int(start[0][:-1]), start[0][-1], start[1])]
            if opened:
                print(path.name, slot, 'already done')
                continue
            old = [r for r in rows if r[3] == '1']
            rest = [r for r in rows if r[3] != '1']
            fits = [k for k in range(len(have)) if all(r[4] + k < len(have) and fold(have[r[4] + k]) == fold(r[5]) for r in old)]
            if len(fits) != 1:
                sys.exit(f'{path.name} {slot}: {len(fits)} shifts fit; nothing written')
            hand, offered = new_rows(book, slot, have)
            moved = [r[:4] + [r[4] + fits[0], r[5]] for r in old]
            if hand[-1][4] >= moved[0][4]:
                sys.exit(f'{path.name} {slot}: hand rows run past the old ones')
            doc['t'][slot]['a'] = hand + moved + rest
            print(path.name, slot, f'old rows moved by {fits[0]} words; {len(hand)} hand rows (of {offered} read)')
        for style in (dict(ensure_ascii=False, separators=(',', ':')), dict(separators=(',', ':')), dict(ensure_ascii=False), {}):
            if json.dumps(json.loads(raw), **style) == raw.rstrip('\n'):
                break
        else:
            sys.exit(f'layout of {path}')
        path.write_text(json.dumps(doc, **style) + raw[len(raw.rstrip('\n')):], encoding='utf-8')
