"""Bekker reference utilities.

A *column* is a Bekker page+side string like "1094a". A *ref* adds a line
number, e.g. "1094a1". Columns order by (page number, side); refs add the
line as a third key.
"""

from __future__ import annotations

import re

_REF_RE = re.compile(r"^(\d+)([ab])(\d+)?$")


def column_key(column: str) -> tuple[int, str]:
    m = _REF_RE.match(column)
    if not m or m.group(3) is not None:
        raise ValueError(f"not a Bekker column: {column!r}")
    return (int(m.group(1)), m.group(2))


def ref_key(ref: str) -> tuple[int, str, int]:
    """Sort key for a full Bekker ref like '1103a14'."""
    m = _REF_RE.match(ref)
    if not m or m.group(3) is None:
        raise ValueError(f"not a Bekker ref: {ref!r}")
    return (int(m.group(1)), m.group(2), int(m.group(3)))


def line_key(column: str, line: int) -> tuple[int, str, int]:
    page, side = column_key(column)
    return (page, side, line)


def column_range(first: str, last: str) -> list[str]:
    """All columns from `first` to `last` inclusive (sides a and b)."""
    fp, fs = column_key(first)
    lp, ls = column_key(last)
    out = []
    for page in range(fp, lp + 1):
        for side in ("a", "b"):
            if (page, side) < (fp, fs) or (page, side) > (lp, ls):
                continue
            out.append(f"{page}{side}")
    return out


def line_place(lines: list[dict], n: int) -> int:
    """Where line `n` stands in a column's Greek: its first place, or that of
    the first line past it when the edition has no line of that number."""
    for i, line in enumerate(lines):
        if line["n"] == n:
            return i
    return next((i for i, line in enumerate(lines) if line["n"] > n), len(lines))


# Added to the number of a line printed in another column's English, to keep it
# apart from that column's own lines (FOREIGN in shared/lib/moved-lines.ts).
FOREIGN = 1000


def tick_key(tick: dict) -> int:
    """A tick's line as printed_order writes it."""
    return tick["n"] + (FOREIGN if tick.get("column") else 0)


def printed_order(line_ns: list[int], runs: list[dict], away: list[dict] = ()) -> list[int]:
    """A column's line numbers in the order a translation prints them.

    `runs` are the moves into the column, each {from, to, before}: the lines
    from..to stand directly before the line `before` (Ross's Metaphysics prints
    1029b3-12 before 1029b1), or at the column's end without one. A run with a `column` brings that column's lines,
    written FOREIGN + n. `away` holds the column's own lines printed elsewhere,
    {from, to, column}. The rest keep the order of their numbers. A run that
    names a line the column lacks, or that moves nothing, raises."""
    order = sorted(set(line_ns))
    for r in away:
        if not {r["from"], r["to"]} <= set(order):
            raise ValueError(f"moved lines {r}: a line is not in the column")
        order = [n for n in order if not r["from"] <= n <= r["to"]]
    for r in runs:
        lo, hi, before = r["from"], r["to"], r.get("before")
        if r.get("column"):
            run, rest = [FOREIGN + n for n in range(lo, hi + 1)], order
        else:
            run = [n for n in order if lo <= n <= hi]
            rest = [n for n in order if not lo <= n <= hi]
        if not run or run[0] % FOREIGN != lo or run[-1] % FOREIGN != hi or before not in (*rest, None):
            raise ValueError(f"moved lines {r}: a line is not in the column")
        at = len(rest) if before is None else rest.index(before)
        moved = rest[:at] + run + rest[at:]
        if moved == order:
            raise ValueError(f"moved lines {r}: they already stand there")
        order = moved
    return order


def runs_back(ticks: list[dict], line_ns: list[int], runs: list[dict],
              away: list[dict] = ()) -> list[tuple[int, int]]:
    """The (line, next line) pairs at which the numbers down a translation run
    back, read in its declared order (printed_order)."""
    rank = {n: i for i, n in enumerate(printed_order(line_ns, runs, away))} if runs or away else {}
    ks = [tick_key(t) for t in sorted(ticks, key=lambda t: t["offset"])]
    return [(a % FOREIGN, b % FOREIGN) for a, b in zip(ks, ks[1:])
            if rank.get(b, b) < rank.get(a, a)]
