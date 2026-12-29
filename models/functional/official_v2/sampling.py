"""Schedule is generated from training roles only. No measurements required."""

import random
from collections import Counter

from ._checks import need

BANDS = {"S": (6, 20), "M": (21, 60), "L": (61, 120), "F": (121, 189)}


def targets(row, legal):
    return [j for j in legal if row[2] < j <= row[3]]


def overlap(pair, legal):
    return [j for j in legal if max(r[2] for r in pair) < j <= min(r[3] for r in pair)]


def band(row):
    return next(k for k, (l, u) in BANDS.items() if l <= row[3] - row[2] <= u)


def schedule(rows, legal):
    H = sorted({tuple(v[:3]) for v in rows})
    need(tuple(sorted({j for v in rows for j in v})) == legal, "training manifest")
    rng = random.Random(61206)
    pools = {}
    for k, (lo, hi) in BANDS.items():
        pools[k] = []
        for h in H:
            ends = [
                e
                for e in legal
                if lo <= e - h[-1] <= hi and len(targets((*h, e), legal)) >= 3
            ]
            if ends:
                pools[k].append((h, ends))

    def draw(k, terminal):
        h, ends = rng.choice(pools[k])
        return [*h, 189 if terminal else rng.choice(ends)]

    batches = []
    for block in range(100):
        types = (
            ["SM"] * 20
            if block < 20
            else ["SM"] * 8 + ["ML"] * 2 + ["LF"] * 10
            if block < 60
            else ["SF"] * 2 + ["MF"] * 5 + ["LF"] * 9 + ["LL"] * 2 + ["FF"] * 2
        )
        rng.shuffle(types)
        flags = [True, False] * (sum(x.count("F") for x in types) // 2)
        rng.shuffle(flags)
        for x, y in types:
            fx = x == "F" and flags.pop()
            fy = y == "F" and flags.pop()
            for trial in range(10000):
                pair = [draw(x, fx), draw(y, fy)]
                if (
                    pair[0][0] != pair[1][0]
                    and pair[0][2] != pair[1][2]
                    and len(overlap(pair, legal)) >= 3
                ):
                    break
            else:
                raise RuntimeError("no overlapping draw")
            batches.append(pair)
        need(not flags, "terminal flags")
    flat = [row for pair in batches for row in pair]
    need(
        Counter(map(band, flat)) == {"S": 800, "M": 1000, "L": 1000, "F": 1200},
        "horizon counts",
    )
    need(
        all(
            r[3] in legal and len(targets(r, legal)) >= 3 and r[:3] == sorted(r[:3])
            for r in flat
        ),
        "coverage",
    )
    first = min(h[2] for h in H)
    need(
        {j for r in flat for j in targets(r, legal)} == {j for j in legal if j > first},
        "path support",
    )
    need(
        all(r[2] < 69 and r[3] == 189 for r in flat if band(r) == "F" and r[3] == 189),
        "full histories",
    )
    return batches


def evaluation_paths(rows, legal):
    """One reproducible draw of up to three endpoints per band per history."""
    histories = sorted({tuple(x[:3]) for x in rows})
    rng = random.Random(61208)
    rng.shuffle(histories)
    for h in histories:
        draws = {}
        for k, (lo, hi) in BANDS.items():
            ok = [
                e
                for e in legal
                if lo <= e - h[2] <= hi and len(targets((*h, e), legal)) >= 3
            ]
            if ok:
                draws[k] = sorted(rng.sample(ok, min(3, len(ok))))
        yield h, draws
