"""One external flag opens one MAE check until the fixed period ends."""

from fractions import Fraction
from statistics import median

from fleetcal.mae_tolerance import MAETolerance, _number


class OpenMAE:
    """Preserve the T5 p-value. Only the eligibility of the first release changes."""

    def __init__(self, banks, *, horizon, minimum, quota, tolerance):
        self.test = MAETolerance(banks, horizon=horizon, minimum=minimum, quota=quota, tolerance=tolerance)
        self.h = horizon
        self.first_flag = None
        self.first_evidence = None
        self.issued_at = None

    def update(self, loss, *, flag):
        if type(flag) is not bool:
            raise ValueError("flag must be boolean")
        # Passing True requests evidence even before a flag. Keep the actual release state here.
        out = self.test.update(loss, flag=True)
        pos = out["position"]
        if flag and self.first_flag is None:
            self.first_flag = pos
        if out["confirmed"] and self.first_evidence is None:
            self.first_evidence = pos
        eligible = self.first_flag is not None
        alert = eligible and out["confirmed"] and self.issued_at is None
        if alert:
            self.issued_at = pos
        closed = pos == self.h
        if self.issued_at is not None:
            status = "issued" if alert else "already_issued"
        elif not eligible:
            status = "no_flag"
        elif closed:
            status = "expired"
        else:
            status = "pending"
        coverage = (
            "insufficient_reference"
            if self.test.insufficient
            else "insufficient_observations"
            if self.test.count < self.test.minimum
            else "ready"
        )
        out.update(
            status=status,
            flag=flag,
            coverage=coverage,
            closed=closed,
            first_flag=self.first_flag,
            first_evidence=self.first_evidence,
            issued_at=self.issued_at,
            alert=alert,
            confirmed=bool(eligible and out["confirmed"]),
        )
        return out


class OpenFleet:
    """Aligned complete losses, normalized by frozen scales, plus one common median test."""

    def __init__(self, scales, banks, *, horizon, minimum, budget, tolerance):
        if (
            not isinstance(scales, dict)
            or len(scales) < 3
            or "common" in scales
            or not all(isinstance(k, str) and k for k in scales)
        ):
            raise ValueError("need at least three named addresses, excluding common")
        self.scales = {k: _number(v) for k, v in scales.items()}
        if not all(self.scales.values()):
            raise ValueError("scales must be positive")
        if not isinstance(banks, dict) or set(banks) != set(scales) | {"common"}:
            raise ValueError("bank keys must match all hypotheses")
        budget = _number(budget)
        if not 0 < budget < 1:
            raise ValueError("invalid fleet budget")
        self.quota = budget / len(banks)
        self.h = horizon
        self.rules = {
            k: OpenMAE(banks[k], horizon=horizon, minimum=minimum, quota=self.quota, tolerance=tolerance) for k in banks
        }

    def update(self, losses, *, flags):
        if not isinstance(losses, dict) or set(losses) != set(self.scales):
            raise ValueError("need an aligned complete row")
        if (
            not isinstance(flags, dict)
            or set(flags) != set(self.rules)
            or any(type(f) is not bool for f in flags.values())
        ):
            raise ValueError("need all external flags including common")
        z = {k: _number(losses[k]) / v for k, v in self.scales.items()}
        z["common"] = median(z.values())
        out = {k: test.update(z[k], flag=flags[k]) for k, test in self.rules.items()}
        for k in self.scales:
            out[k]["excess_over_median"] = str(max(Fraction(), z[k] - z["common"]))
        return out
