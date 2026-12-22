"""Exact Neyman–Pearson limits for two Bernoulli change experiments."""

import argparse
import csv
import hashlib
import json
import platform
from bisect import bisect_left
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from io import BytesIO, StringIO
from itertools import product
from math import floor, log
from pathlib import Path

import matplotlib
import numpy as np
import scipy
from matplotlib.figure import Figure
from scipy.stats import binom

ROOT = Path(__file__).resolve().parent
P0 = Fraction(3, 20)
ALTERNATIVES = tuple(Fraction(value, 20) for value in (4, 5, 6, 9))
DEADLINES = (24, 96, 192, 336, 576)
FLEET_SIZES = (1, 5, 100)
TARGET = Fraction(4, 5)
DECIMAL_PLACES = 15


def budget(fleet_size):
    return Fraction(1, 20 * fleet_size)


def pooled_risk(m, n, p0, p1):
    return (m * p0 + n * p1) / (m + n)


@dataclass(frozen=True)
class Binomial:
    denominator: int
    tails: tuple[int, ...]  # numerator for P(X >= index), including the empty tail

    def weight(self, x):
        return self.tails[x] - self.tails[x + 1]


@lru_cache(maxsize=24)
def exact_binomial(n, p):
    a, b = p.numerator, p.denominator
    weight = (b - a) ** n
    cumulative = [weight]
    for x in range(1, n + 1):
        weight, residual = divmod(weight * (n - x + 1) * a, x * (b - a))
        if residual:
            raise ArithmeticError("Noninteger binomial weight")
        cumulative.append(cumulative[-1] + weight)
    denominator = b**n
    if cumulative[-1] != denominator:
        raise ArithmeticError("Binomial mass does not sum to one")
    return Binomial(denominator, (denominator, *(denominator - x for x in cumulative)))


@dataclass(frozen=True)
class Result:
    reference_at_cutoff: int | None
    changed_at_cutoff: int
    tied_count_pairs: int
    above0: Fraction
    tied0: Fraction
    above1: Fraction
    tied1: Fraction
    gamma: Fraction
    power: Fraction


def at_cutoff(ref, changed, pairs, above0, tied0, above1, tied1, q):
    if not (0 <= above0 <= q <= above0 + tied0 <= 1 and tied0 > 0):
        raise ArithmeticError("Candidate does not contain the exact size in its LR jump")
    gamma = (q - above0) / tied0
    power = above1 + gamma * tied1
    if not (0 <= above1 <= power <= above1 + tied1 <= 1 and tied1 > 0):
        raise ArithmeticError("Invalid alternative probability")
    if above0 + gamma * tied0 != q:
        raise ArithmeticError("Randomization does not give the requested size")
    return Result(ref, changed, pairs, above0, tied0, above1, tied1, gamma, power)


def oracle(n, p0, p1, q):
    null = exact_binomial(n, p0)
    alternative = exact_binomial(n, p1)
    # Tail numerators decrease strictly. Find the first tail no larger than q.
    allowed = q.numerator * null.denominator // q.denominator
    cutoff = bisect_left(null.tails, -allowed, key=lambda tail: -tail) - 1
    return at_cutoff(
        None,
        cutoff,
        1,
        Fraction(null.tails[cutoff + 1], null.denominator),
        Fraction(null.weight(cutoff), null.denominator),
        Fraction(alternative.tails[cutoff + 1], alternative.denominator),
        Fraction(alternative.weight(cutoff), alternative.denominator),
        q,
    )


def integer_powers(base, length):
    powers = [1]
    for _ in range(length):
        powers.append(powers[-1] * base)
    return powers


def odds(p):
    return p / (1 - p)


class LikelihoodOrder:
    """The LR is proportional to ref_multiplier**x * test_multiplier**y."""

    def __init__(self, m, n, ref_multiplier, test_multiplier):
        self.ref_log = log(float(ref_multiplier))
        self.test_log = log(float(test_multiplier))
        self.ref_num = integer_powers(ref_multiplier.numerator, m)
        self.ref_den = integer_powers(ref_multiplier.denominator, m)
        self.test_num = integer_powers(test_multiplier.numerator, n)
        self.test_den = integer_powers(test_multiplier.denominator, n)

    def compare(self, dx, dy):
        """Compare a cell to the cutoff using the signed count differences."""
        if dx >= 0 and dy <= 0:
            return -int(dx != 0 or dy != 0)
        if dx <= 0 and dy >= 0:
            return 1
        if dx < 0:  # Both differences are negative. Invert the ratio.
            return -self.compare(-dx, -dy)
        left = self.ref_num[dx] * self.test_num[dy]
        right = self.ref_den[dx] * self.test_den[dy]
        return (left > right) - (left < right)

    def first_above_and_tie(self, n, dx, pivot_y):
        # Nominate y from the log ratio, then enforce the strict cut exactly.
        first = floor(pivot_y - dx * self.ref_log / self.test_log) + 1
        first = min(n + 1, max(0, first))
        while first <= n and self.compare(dx, first - pivot_y) <= 0:
            first += 1
        while first > 0:
            relation = self.compare(dx, first - 1 - pivot_y)
            if relation <= 0:
                return first, relation == 0
            first -= 1
        return first, False


def candidate_positions(m, n, r, order, quotas):
    # Floating point only proposes a cutoff. No float mass enters the result.
    refs = np.arange(m + 1)
    changed = np.arange(n + 1)
    scores = refs[:, None] * order.ref_log + changed * order.test_log
    ranked = np.argsort(-scores.ravel(), kind="stable")
    probability = binom.pmf(refs, m, float(r))[:, None] * binom.pmf(changed, n, float(r))
    cumulative = np.cumsum(probability.ravel()[ranked])
    return [divmod(int(ranked[np.searchsorted(cumulative, float(q))]), n + 1) for q in quotas]


def certify_pair(m, n, pivot, order, null, alternative, q):
    pivot_x, pivot_y = pivot
    ref0, test0 = null
    ref1, test1 = alternative
    above0 = above1 = tied0 = tied1 = pairs = 0
    previous_first = 0
    for x in range(m + 1):
        first, ties = order.first_above_and_tie(n, x - pivot_x, pivot_y)
        if first < previous_first:
            raise ArithmeticError("The LR rejection frontier must be monotone")
        previous_first = first
        weight0, weight1 = ref0.weight(x), ref1.weight(x)
        above0 += weight0 * test0.tails[first]
        above1 += weight1 * test1.tails[first]
        if ties:
            pairs += 1
            tied0 += weight0 * test0.weight(first - 1)
            tied1 += weight1 * test1.weight(first - 1)
    denominator0 = ref0.denominator * test0.denominator
    denominator1 = ref1.denominator * test1.denominator
    return at_cutoff(
        pivot_x,
        pivot_y,
        pairs,
        Fraction(above0, denominator0),
        Fraction(tied0, denominator0),
        Fraction(above1, denominator1),
        Fraction(tied1, denominator1),
        q,
    )


def paired(m, n, p0, p1, quotas):
    r = pooled_risk(m, n, p0, p1)
    order = LikelihoodOrder(m, n, odds(p0) / odds(r), odds(p1) / odds(r))
    positions = candidate_positions(m, n, r, order, quotas)
    null = exact_binomial(m, r), exact_binomial(n, r)
    alternative = exact_binomial(m, p0), exact_binomial(n, p1)
    return [certify_pair(m, n, pivot, order, null, alternative, q) for pivot, q in zip(positions, quotas, strict=True)]


def first_oracle_deadline(p1, q):
    lower, upper = 0, 1
    while oracle(upper, P0, p1, q).power < TARGET:
        lower, upper = upper, 2 * upper
    while upper - lower > 1:
        mid = (lower + upper) // 2
        if oracle(mid, P0, p1, q).power < TARGET:
            lower = mid
        else:
            upper = mid
    before = oracle(upper - 1, P0, p1, q).power
    at = oracle(upper, P0, p1, q).power
    if not before < TARGET <= at:
        raise ArithmeticError("The adjacent deadlines do not straddle 80%")
    return upper, before, at


def enumerate_bits(null, alternative, quota):
    """Independent pilot: sort full paths by their rational LR and group ties."""
    groups = {}
    for path in product((0, 1), repeat=len(null)):
        probability0 = probability1 = Fraction(1)
        for bit, p_null, p_alt in zip(path, null, alternative, strict=True):
            probability0 *= p_null if bit else 1 - p_null
            probability1 *= p_alt if bit else 1 - p_alt
        ratio = probability1 / probability0
        mass0, mass1 = groups.get(ratio, (Fraction(0), Fraction(0)))
        groups[ratio] = mass0 + probability0, mass1 + probability1
    if sum(pair[0] for pair in groups.values()) != 1 or sum(pair[1] for pair in groups.values()) != 1:
        raise ArithmeticError("Pilot did not enumerate the full law")
    above0 = above1 = Fraction(0)
    for ratio in sorted(groups, reverse=True):
        mass0, mass1 = groups[ratio]
        if above0 + mass0 >= quota:
            return above0, mass0, above1, mass1
        above0 += mass0
        above1 += mass1
    raise ArithmeticError("Pilot could not fill the size")


def verify_pilot(result, null, alternative, quota):
    expected = enumerate_bits(null, alternative, quota)
    if expected != (result.above0, result.tied0, result.above1, result.tied1):
        raise ArithmeticError("Pilot LR masses do not match exact bit path enumeration")
    for value in (*expected, result.gamma, result.power):
        lo, hi = map(Fraction, decimal_enclosure(value))
        if not lo <= value <= hi or hi - lo > Fraction(1, 10**DECIMAL_PLACES):
            raise ArithmeticError("Invalid outward rounding")


def pilot():
    cases = (
        (3, 4, Fraction(1, 5), budget(1)),
        (4, 5, Fraction(1, 4), budget(5)),
        (3, 3, Fraction(17, 20), budget(100)),
    )
    for m, n, p1, q in cases:
        prefix = (P0,) * 2
        alt = (P0,) * m + prefix + (p1,) * n
        r = pooled_risk(m, n, P0, p1)
        verify_pilot(oracle(n, P0, p1, q), (P0,) * (m + len(prefix) + n), alt, q)
        verify_pilot(paired(m, n, P0, p1, (q,))[0], (r,) * m + prefix + (r,) * n, alt, q)
    # Reciprocal multipliers give a cutoff shared by more than one count pair.
    m, n, p1, _ = cases[-1]
    multi_tie = paired(m, n, P0, p1, (budget(1),))[0]
    if multi_tie.tied_count_pairs < 2:
        raise ArithmeticError("Pilot did not exercise a multiple-cell tie")
    r = pooled_risk(m, n, P0, p1)
    verify_pilot(multi_tie, (r,) * (m + n), (P0,) * m + (p1,) * n, budget(1))


def decimal_enclosure(probability):
    scale = 10**DECIMAL_PLACES
    units, remainder = divmod(probability.numerator * scale, probability.denominator)
    ends = units, units + int(remainder != 0)
    return tuple(f"{end // scale}.{end % scale:0{DECIMAL_PLACES}d}" for end in ends)


def probability_columns(name, probability):
    lower, upper = decimal_enclosure(probability)
    return {f"{name}_lo": lower, f"{name}_hi": upper}


def record(m, n, p1, k, null_risk, result):
    row = {
        "m": m,
        "n": n,
        "deadline_hour": 144 + n,
        "p1": float(p1),
        "K": k,
        "q": float(budget(k)),
        "null_risk_exact": str(null_risk),
        "x_cutoff": result.reference_at_cutoff,
        "y_cutoff": result.changed_at_cutoff,
        "tied_count_pairs": result.tied_count_pairs,
        "at_least_80_pct": result.power >= TARGET,
    }
    for key in ("above0", "tied0", "above1", "tied1", "gamma", "power"):
        row.update(probability_columns(key, getattr(result, key)))
    return row


def grid():
    oracle_rows, paired_rows, sensitivity_rows = [], [], []
    quotas = tuple(map(budget, FLEET_SIZES))
    for p1, n in product(ALTERNATIVES, DEADLINES):
        tests = paired(720, n, P0, p1, quotas)
        for k, q, test in zip(FLEET_SIZES, quotas, tests, strict=True):
            known = oracle(n, P0, p1, q)
            if test.power > known.power:
                raise ArithmeticError("This alternative null did not tighten the bound on the grid")
            oracle_rows.append(record(None, n, p1, k, P0, known))
            paired_rows.append(record(720, n, p1, k, pooled_risk(720, n, P0, p1), test))
    for n in (192, 576):
        m, p1, k = 2880, Fraction(1, 4), 100
        test = paired(m, n, P0, p1, (budget(k),))[0]
        sensitivity_rows.append(record(m, n, p1, k, pooled_risk(m, n, P0, p1), test))
    return oracle_rows, paired_rows, sensitivity_rows


def minimum_rows():
    rows = []
    for p1, k in product(ALTERNATIVES, FLEET_SIZES):
        q = budget(k)
        n, before, at = first_oracle_deadline(p1, q)
        rows.append(
            {
                "p1": float(p1),
                "K": k,
                "q": float(q),
                "minimum_n": n,
                "deadline_hour": 144 + n,
                "beyond_720_hours": n > 576,
                **probability_columns("power_before", before),
                **probability_columns("power_at", at),
            }
        )
    return rows


def csv_bytes(rows):
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def midpoint(row, name="power"):
    return (Fraction(row[f"{name}_lo"]) + Fraction(row[f"{name}_hi"])) / 2


def pct(row, name="power", places=2):
    scale = 10**places
    units = round(midpoint(row, name) * 100 * scale)
    if units == 100 * scale:
        return ">99,99%"
    return f"{units // scale},{units % scale:0{places}d}%"


def lookup(rows):
    return {(row["p1"], row["n"], row["K"]): row for row in rows}


def chart(known, pooled):
    figure = Figure(figsize=(10.5, 7.3), layout="constrained")
    axes = figure.subplots(2, 2, sharex=True, sharey=True)
    colors = ("#1b6e61", "#2459a3", "#a13465")
    for axis, p1 in zip(axes.flat, ALTERNATIVES, strict=True):
        risk_label = f"{float(p1):.2f}".replace(".", ",")
        axis.set_title(f"Рост риска с 0,15 до {risk_label}")
        axis.axhline(80, color="#555a60", linewidth=1, linestyle=":")
        for k, color in zip(FLEET_SIZES, colors, strict=True):
            for values, style, marker in ((known, "--", "o"), (pooled, "-", "s")):
                y = [float(midpoint(values[float(p1), n, k]) * 100) for n in DEADLINES]
                axis.plot(DEADLINES, y, style, marker=marker, markersize=4, color=color)
        axis.set_xticks(DEADLINES)
        axis.set_yticks((0, 20, 40, 60, 80, 100))
        axis.set_ylim(-2, 102)
        axis.grid(axis="y", alpha=0.25)
    figure.supylabel("Верхняя граница мощности, %")
    figure.supxlabel("Часы после начала изменения")
    legend_axis = axes[1, 1]
    handles = [
        legend_axis.plot([], [], color=color, label=f"K = {k}")[0] for k, color in zip(FLEET_SIZES, colors, strict=True)
    ]
    handles.append(legend_axis.plot([], [], "--o", color="#3d4146", label="Известный риск")[0])
    handles.append(legend_axis.plot([], [], "-s", color="#3d4146", label="Опора 720 ч")[0])
    figure.legend(handles=handles, loc="outside upper center", ncols=5, frameon=False)
    image = BytesIO()
    figure.savefig(image, format="png", dpi=160, metadata={"Software": "E203"})
    return image.getvalue()


def make_report(known, pooled, sensitivity, minima):
    grid_lines = []
    for p1, n in product(ALTERNATIVES, DEADLINES):
        p = float(p1)
        cells = [f"{pct(known[p, n, k])} / {pct(pooled[p, n, k])}" for k in FLEET_SIZES]
        grid_lines.append(f"| {p:.2f} | {n} | {' | '.join(cells)} |".replace(".", ","))
    minimum_lines = []
    for row in minima:
        n = str(row["minimum_n"]) + ("*" if row["beyond_720_hours"] else "")
        minimum_lines.append(
            f"| {row['p1']:.2f} | {row['K']} | {n} | {row['deadline_hour']} | "
            f"{pct(row, 'power_before')} | {pct(row, 'power_at')} |".replace(".", ",")
        )
    sensitivity_lines = []
    for row in sensitivity:
        n = row["n"]
        sensitivity_lines.append(f"| {n} | {pct(known[0.25, n, 100])} | {pct(pooled[0.25, n, 100])} | {pct(row)} |")
    insertions = {
        "grid": "\n".join(grid_lines),
        "minima": "\n".join(minimum_lines),
        "sensitivity": "\n".join(sensitivity_lines),
        "known_025_192": pct(known[0.25, 192, 100]),
        "pooled_025_192": pct(pooled[0.25, 192, 100]),
        "pooled_025_576": pct(pooled[0.25, 576, 100]),
        "known_020_576": pct(known[0.20, 576, 100]),
        "pooled_020_576": pct(pooled[0.20, 576, 100]),
        "pooled_045_192": pct(pooled[0.45, 192, 100], places=5),
    }
    report = (ROOT / "report_template.md").read_text(encoding="utf-8")
    for name, value in insertions.items():
        token = "{{" + name + "}}"
        report = report.replace(token, value)
    if "{{" in report:
        raise ValueError("An unresolved report placeholder remains")
    return report.encode("utf-8")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def build_outputs():
    known, pooled, sensitivity = grid()
    minima = minimum_rows()
    known_lookup, pooled_lookup = lookup(known), lookup(pooled)
    outputs = {
        "results/oracle.csv": csv_bytes(known),
        "results/paired.csv": csv_bytes(pooled),
        "results/sensitivity.csv": csv_bytes(sensitivity),
        "results/oracle_minima.csv": csv_bytes(minima),
        "report/REPORT.md": make_report(known_lookup, pooled_lookup, sensitivity, minima),
        "report/power.png": chart(known_lookup, pooled_lookup),
    }
    protocol = (ROOT / "README.md").read_text(encoding="utf-8").split("\n## Итог", 1)[0].rstrip()
    status = {
        "state": "complete",
        "versions": {
            "Python": platform.python_version(),
            "NumPy": np.__version__,
            "SciPy": scipy.__version__,
            "Matplotlib": matplotlib.__version__,
        },
        "method": "exact rational Neyman-Pearson with outward decimal rounding",
        "decimal_places": DECIMAL_PLACES,
        "pilot": "3 small configurations, full rational bit-path enumeration, including LR ties",
        "rows": {"oracle": len(known), "paired": len(pooled), "sensitivity": len(sensitivity), "minima": len(minima)},
        "inputs_sha256": {
            "README.md (protocol, normalized LF, stripped at end)": sha256(protocol.encode("utf-8")),
            "reproduce.py": sha256(Path(__file__).read_bytes()),
            "report_template.md": sha256((ROOT / "report_template.md").read_bytes()),
        },
        "outputs_sha256": {name: sha256(data) for name, data in outputs.items()},
    }
    outputs["results/status.json"] = (json.dumps(status, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--smoke", action="store_true", help="Only run the small exact pilot")
    modes.add_argument("--verify", action="store_true", help="Recompute and verify without writing")
    args = parser.parse_args()
    pilot()
    print("Pilot: exact full-path enumeration passed in three configurations, including LR ties.")
    if args.smoke:
        return
    outputs = build_outputs()
    for name, data in outputs.items():
        path = ROOT / name
        if args.verify:
            if path.read_bytes() != data:
                raise SystemExit(f"Reproduction mismatch: {name}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    verb = "Verified byte-for-byte, including SHA-256 manifest" if args.verify else "Wrote"
    print(f"{verb}: {len(outputs)} files.")


if __name__ == "__main__":
    main()
