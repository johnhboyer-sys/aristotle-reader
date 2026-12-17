"""Learn Reiser's type from the columns pick.py names; write scan/work/overlay/type.npz and a sheet of
every learned letter, to be looked at before the type is used.

    KRAKEN_PYTHON docs/jst/overlay/learn.py           the roman letters, then the styles (type-roman.npz, type.npz)
    KRAKEN_PYTHON docs/jst/overlay/learn.py styles    the italic letters and small capitals alone"""
import collections, json, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import columns as C, pick, type_fit as tf


def sheet(ty, path, per=14):
    """Each sort's picture over its name and the number of samples."""
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Times New Roman.ttf", 22)
    order = sorted(range(len(ty.sorts)), key=lambda k: (ty.sorts[k].lower(), ty.sorts[k]))
    w, h = 2 * tf.W, 2 * tf.H + 34
    im = Image.new("L", (per * w, -(-len(order) // per) * h), 255); d = ImageDraw.Draw(im)
    for n, k in enumerate(order):
        x, y = n % per * w, n // per * h
        im.paste(Image.fromarray(np.uint8(255 * (1 - ty.T[k]))).resize((2 * tf.W, 2 * tf.H)), (x, y))
        d.text((x + 8, y + 2 * tf.H + 4), f"{ty.sorts[k]}  {ty.count[k]}", font=font, fill=90)
        d.rectangle((x, y, x + w - 1, y + h - 1), outline=215)
    im.save(path)


def bold_run(l, w) -> frozenset:
    """To learn from: runs of heavy words, eight letters and more together, neither italic nor small capitals."""
    words, got, run = l["text"].split(), set(), []
    for n in range(len(words) + 1):
        if n < len(words) and w[n] > 1.17 and n not in l["it"] and n not in l["sc"]:
            run.append(n); continue
        if sum(c.isalpha() for m in run for c in words[m]) >= 8:
            got |= set(run)
        run = []
    return frozenset(got)


def learned(pages) -> None:
    """Keep which pages the type has seen, for measure.py to check its own against."""
    f = C.OUT / "learned.json"
    old = json.loads(f.read_text()) if f.exists() else []
    f.write_text(json.dumps(sorted(set(old) | set(map(int, pages)))))


def styles(log):
    """Italic letters and small capitals, from the read pages outside the pilot's and the test's that
    have most of them."""
    n, cols = collections.Counter(), []
    base = tf.Type.load(C.OUT / "type-joined.npz")
    ban = pick.PILOT | set(pick.test_pages())
    for p in sorted({int(i[4:8]) for i in C.places()} - ban):
        for side in "LR":
            lines, _ = C.column(p, side)
            weigh = [tf.weights(l, base) for l in lines]
            usual = np.nanmedian(np.concatenate(weigh)) if weigh else 1
            for l, w in zip(lines, weigh):
                l["held"], l["bd"] = True, bold_run(l, w / usual)
                if l["bd"]:
                    l["use"] = l["same"]
                    tf.set_text(l, l["text"])
            got = collections.Counter(c for l in lines if l["use"] for c in l["ch"] if c[-1] in tf.STYLES)
            if got and (sum(got.values()) >= 8 or any(n[c] < 6 for c in got)):
                n.update(got); cols.append(lines)
    log(len(cols), "columns with italics, small capitals or bold")
    ty = tf.restyle(base, cols, log=log)
    ty.save(C.OUT / "type.npz")
    sheet(ty, C.OUT / "type-sheet.png")
    log(len(ty.sorts), "sorts;", " ".join(f"{s}{int(c)}" for s, c in zip(ty.sorts, ty.count) if s[-1] in tf.STYLES))
    learned({int(c[0]["id"][4:8]) for c in cols})


def joins(log):
    """The joined œ, which the other learning pages hardly have."""
    cols = []
    for p, side in pick.JOINS:
        cols.append(C.column(p, side)[0])
    cols = [c for c in cols if any(l["use"] and "œ" in l["ch"] for l in c)]
    ty = tf.Type.load(C.OUT / "type-roman.npz")
    for c in cols:
        for l in c:
            l["use"] = l["use"] and "œ" in l["ch"] and not any(x not in ty.idx and x != "œ" for x in l["ch"])
    ty = tf.extend(ty, cols, log=log); ty.T = tf.tidy(ty.T)
    ty.save(C.OUT / "type-joined.npz"); learned(p for p, _ in pick.JOINS)


def main():
    t0 = time.time()
    log = lambda *a: print(*a, f"{time.time() - t0:.0f}s", flush=True)
    if sys.argv[1:] == ["styles"]:
        joins(log)
        return styles(log)
    if sys.argv[1:] == ["joins"]:
        return joins(log)
    cols, placed = [], 0
    for p, side in pick.LEARN:
        lines, off = C.column(p, side)
        placed += len(lines)
        if off:
            print(f"p. {p} {side}: not placed {off}")
        cols.append(lines)
    log(len(cols), "columns,", placed, "lines,", sum(l["use"] for c in cols for l in c), "to learn from")
    ty = tf.learn(cols, log=log)
    ty.T = tf.tidy(ty.T)
    cols += [C.column(p, side)[0] for p, side in pick.RARE]
    lack = {s for c in cols for l in c if l["use"] for s in l["ch"]} - set(ty.sorts)
    ty = tf.extend(ty, [c for c in cols if any(l["use"] and lack & set(l["ch"]) for l in c)], log=log)
    ty.T = tf.tidy(ty.T)
    ty.save(C.OUT / "type-roman.npz")
    log(len(ty.sorts), "sorts from", int(ty.count.sum()), "letters")
    learned(p for p, _ in pick.LEARN + pick.RARE)
    joins(log)
    styles(log)


if __name__ == "__main__":
    main()
