"""One E264 rule per period. Never select partitions after seeing observations."""

import math
from collections.abc import Mapping
from dataclasses import dataclass
from importlib.metadata import version
from itertools import pairwise

from .deadline import _FlagStream
from .markov import _bit, _integer, _labels, _text


def _ll(x, n, r):
    return (x * math.log(r) if x else 0.0) + ((n - x) * math.log1p(-r) if n > x else 0.0)


def _cost(x, n, y, m, b, a, g):
    """Own and own-plus-peer profile costs in one row, relative to A."""
    p = x / n if n else 0.0
    raw = _ll(x, n, p) - _ll(x, n, a)
    if not m:
        return raw, raw
    cut = g * b / (1 + (g - 1) * b)
    s = x + y
    d = n * g + m + (g - 1) * s
    if s == n + m:
        r = 1.0
    else:
        r = min(1.0, max(cut, 2 * g * s / (d + math.sqrt(max(0.0, d * d - 4 * n * (g - 1) * g * s)))))
    f = min(1.0, r / (g - (g - 1) * r))
    if r == cut:
        f = b
    left = _ll(x, n, min(cut, p))
    right = _ll(x, n, r) + _ll(y, m, f) - _ll(y, m, b)
    return raw, max(left, right) - _ll(x, n, a)


def _add(x, y):
    if x == -math.inf:
        return y
    if y == -math.inf:
        return x
    return max(x, y) + math.log1p(math.exp(-abs(x - y)))


def _center(pre, other):
    a = (43.2 + pre[1] + other[1]) / (720 + pre[0] + pre[1] + other[0] + other[1])
    b = (475.2 + pre[3] + other[3]) / (720 + pre[2] + pre[3] + other[2] + other[3])
    return a, b


def _initial(post, a, b):
    return (
        post[0] * math.log((1 - a) / 0.94)
        + post[1] * math.log(a / 0.06)
        + post[2] * math.log((1 - b) / 0.34)
        + post[3] * math.log(b / 0.66)
    )


def _advance(t, edge, a, b, before, active, independent):
    if t <= 529:
        active = _add(active, before)
        independent = _add(independent, before)
    base = 0.06 if edge < 2 else 0.66
    forecast = a if edge < 2 else b
    alt = 0.18 if edge < 2 else 0.78
    iid = 0.45
    if edge % 2 == 0:
        base = 1 - base
        forecast = 1 - forecast
        alt = 1 - alt
        iid = 1 - iid
    return before + math.log(forecast / base), active + math.log(alt / base), independent + math.log(iid / base)


def _evidence(t, own, peer, a, b, g, before, active, independent):
    v = _add(active + math.log(0.9), independent + math.log(0.1))
    if t < 529:
        v = _add(v, before + math.log(529 - t))
    x0, y0 = _cost(own[1], own[0] + own[1], peer[1], peer[0] + peer[1], a, 0.06, g)
    x1, y1 = _cost(own[3], own[2] + own[3], peer[3], peer[2] + peer[3], b, 0.66, g)
    return v - math.log(529) + _add(math.log(0.25) - x0 - x1, math.log(0.75) - y0 - y1) - 1e-8


def _count(path):
    counts = [0] * 4
    for a, b in pairwise(path):
        counts[2 * a + b] += 1
    return counts


@dataclass(frozen=True)
class BlockDecision:
    address: str
    tick: int
    flags: tuple[str, ...]
    p: float
    alert: bool
    independent_blocks: int


class _State:
    def __init__(self, path, pre, post, peers):
        other, tail = [0.0] * 4, [0.0] * 4
        for group in peers:
            for j in range(4):
                other[j] += sum(z[0][j] for z in group) / len(group)
                tail[j] += sum(z[1][j] for z in group) / len(group)
        self.nblocks = 1 + len(peers)
        self.a, self.b = _center(pre, other)
        self.mix = (_initial(post, self.a, self.b), -math.inf, -math.inf)
        self.own = [x + y for x, y in zip(pre, post, strict=True)]
        self.peer = tail
        self.last = path[-1]
        self.flags = _FlagStream()
        self.tick = 0
        self.sent = False


class BlockMonitor:
    """Five groups of twenty. Blocks are consecutive chunks in each given group.

    local is the default. Use independent modes only under their stated contract
    in docs/research/hidden-onset/blocks.md. One alert at most per address.
    """

    def __init__(self, histories, groups, mode="local"):
        layouts = {"local": (20, 1.0), "protected": (1, 1.25), "homogeneous": (1, 1.0), "blocks": (4, 1.25)}
        if mode not in layouts:
            raise ValueError("unknown mode")
        if not isinstance(histories, Mapping):
            raise TypeError("expected histories by address")
        pool = [_labels(tuple(g), "address") for g in groups]
        names = _labels(tuple(k for g in pool for k in g), "address")
        if len(pool) != 5 or any(len(g) != 20 for g in pool) or set(histories) != set(names):
            raise ValueError("expected a partition into five groups of twenty")
        if version("river") != "0.26.1":
            raise ValueError("requires River 0.26.1")
        size, self.gamma = layouts[mode]
        self.state = {}
        for g in pool:
            paths = {k: bytes(_bit(x) for x in histories[k]) for k in g}
            if any(len(x) != 720 for x in paths.values()):
                raise ValueError("expected 720 history bits")
            rows = {k: (_count(p[:121]), _count(p[120:])) for k, p in paths.items()}
            clusters = [[rows[k] for k in g[i : i + size]] for i in range(0, 20, size)]
            for j, k in enumerate(g):
                self.state[k] = _State(paths[k], *rows[k], [z for i, z in enumerate(clusters) if i != j // size])

    def update(self, address, tick, error):
        name = _text(address, "address")
        if name not in self.state:
            raise ValueError("unknown address")
        z = self.state[name]
        t = _integer(tick, "tick")
        if t != z.tick + 1 or t > 720:
            raise ValueError("expected next tick in 1..720")
        bit = _bit(error)
        edge = 2 * z.last + bit
        z.mix = _advance(t, edge, z.a, z.b, *z.mix)
        z.own[edge] += 1
        z.tick, z.last = t, bit
        flags = z.flags.flags(bit)
        score = _evidence(t, z.own, z.peer, z.a, z.b, self.gamma, *z.mix)
        p = math.exp(max(-700.0, min(0.0, -score)))
        alert = not z.sent and bool(flags) and p <= 0.0005
        z.sent |= alert
        return BlockDecision(name, t, flags, p, alert, z.nblocks)
