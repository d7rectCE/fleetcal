"""Direct checks on pilot banks, including ties and both sides of each lattice cutoff."""

import importlib.util
import sys
from fractions import Fraction
from math import ceil, inf, isclose, nextafter

from risk import EPS, HERE, Q, point_p, require

ORACLE = HERE.parent / "E229-record-tail" / "record.py"


def load_bank():
    spec = importlib.util.spec_from_file_location("e229_record_oracle", ORACLE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.Bank


def audit_sample(sample, model, mode, both, bank_class):
    binned = mode == "bins"
    step = 1 if binned else None
    checked = {
        "queries": 0,
        "no_flag": 0,
        "p_pairs": 0,
        "monotone_banks": 0,
        "lattice_neighbors": 0,
        "continuous_neighbors": 0,
    }
    active_probes = 0
    for i, query in enumerate(sample.query):
        bank = sample.unpack(i)
        native = bank_class(bank, mode=mode, u=0, width=step)
        for guard in (False, True):
            hit, risk, edge = both[guard]
            if query == -inf:
                require(not hit[i], "flagless release")
                checked["no_flag"] += 1
            else:
                _, p = point_p(bank, query, binned, guard)
                require(hit[i] == (p <= Q), "query decision mismatch")
                if not guard:
                    require(native.evaluate(query).p == p, "E229 query mismatch")
                checked["queries"] += 1
            if native.k == 0:
                require(risk[i] == 0 and not hit[i], "empty bank")
            elif model in ("geometric", "quantized"):
                x = int(edge[i]) + (1 if model == "geometric" else EPS)
                require(point_p(bank, x - 1, binned, guard)[1] > Q, "lower neighbor")
                require(point_p(bank, x, binned, guard)[1] <= Q, "upper neighbor")
                checked["lattice_neighbors"] += 2
            elif active_probes < 3:
                x = edge[i]
                require(point_p(bank, x * (1 - 1e-8), False, guard)[1] > Q, "continuous left")
                require(point_p(bank, x * (1 + 1e-8), False, guard)[1] <= Q, "continuous right")
                checked["continuous_neighbors"] += 2
        if not (i == 0 or (native.k and active_probes < 3)):
            continue
        active_probes += int(native.k > 0)
        high = max(0.0, max(bank))
        probes = {EPS, 0.5, 1, 1 + EPS, 2, 3, 5, 10, 100, ceil(high) + 1}
        if high:
            probes.update([high, nextafter(high, inf), nextafter(high, 0.0), ceil(high), nextafter(ceil(high), inf)])
        if query != -inf:
            probes.add(query)
        previous = [Fraction(1), Fraction(1)]
        for x in sorted(probes):
            e = native.evaluate(x)
            rank, p = point_p(bank, x, binned, False)
            rank2, pg = point_p(bank, x, binned, True)
            require((e.rank, e.p) == (rank, p) and rank == rank2, "p oracle mismatch")
            require(p <= pg <= rank, "guard order")
            for j, current in enumerate([p, pg]):
                require(current <= previous[j] or isclose(current, previous[j], rel_tol=1e-14), "non-monotone p")
                previous[j] = current
            checked["p_pairs"] += 1
        checked["monotone_banks"] += 1
    return checked
