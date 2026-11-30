"""Audit a frozen false-address budget on independent validation periods."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import ROUND_CEILING, Decimal, localcontext
from fractions import Fraction
from math import expm1, fsum, log, log1p
from operator import index
from typing import Literal

from scipy.special import betainccinv, betaincinv

AuditBasis = Literal["descriptive", "iid_fixed_policy"]
AuditStatus = Literal["descriptive", "insufficient_periods", "not_confirmed", "confirmed"]


@dataclass(frozen=True, slots=True)
class AlertCohort:
    """Count at most one false release per healthy address per period.

    Use None for addresses that are not healthy in this fixed scenario. A
    count of zero means the address is healthy and no false release occurred.
    """

    periods: int
    false_counts: tuple[int | None, ...]


@dataclass(frozen=True, slots=True)
class AlertCohortAudit:
    name: str
    periods: int
    false_counts: tuple[int | None, ...]
    mean_false_addresses: float | None
    address_upper: tuple[float | None, ...]
    park_upper: float | None
    minimum_periods_with_no_alerts: int


@dataclass(frozen=True, slots=True)
class AlertBudgetAudit:
    """Simultaneous bounds for the predeclared fixed-policy audit family."""

    basis: AuditBasis
    status: AuditStatus
    confidence: float
    cell_error: float
    fleet_budget: float
    address_budgets: tuple[float, ...]
    cohorts: tuple[AlertCohortAudit, ...]


def _required_periods(level: float, error: Fraction) -> int:
    base = 1 - Fraction(level)
    # At exact equality the reduced denominator identifies the only exponent.
    divisor = base.denominator.bit_length() - 1
    exponent, remainder = divmod(error.denominator.bit_length() - 1, divisor)
    if (
        exponent > 0
        and not remainder
        and error.denominator == 1 << (exponent * divisor)
        and error.numerator == pow(base.numerator, exponent)
    ):
        return exponent
    q = Decimal.from_float(level)
    # Preserve the significant digits in 1-q even when q is very small.
    with localcontext() as context:
        context.prec = max(96, 96 - q.adjusted())
        delta = Decimal(error.numerator) / error.denominator
        ratio = delta.ln() / (1 - q).ln()
        return max(1, int(ratio.to_integral_value(rounding=ROUND_CEILING)))


def _within_budget(count: int, periods: int, level: float, error: Fraction) -> bool:
    """Compare the one-sided binomial tail to its confidence allocation exactly."""
    if count == periods:
        return False
    p = Fraction(level)
    positive, denominator = p.numerator, p.denominator
    negative = denominator - positive
    limit = error.numerator * pow(denominator, periods) // error.denominator
    term = total = pow(negative, periods)
    for k in range(count):
        if total > limit:
            return False
        term = term * (periods - k) * positive // ((k + 1) * negative)
        total += term
    return total <= limit


def _address_upper(count: int, periods: int, error: float, coverage: float | None = None) -> float:
    if count == periods:
        return 1.0
    probability = 1 - error if coverage is None else coverage
    if count == 0:
        logarithm = log1p(-probability) if error > 0.5 else log(error)
        return -expm1(float(Fraction(logarithm) / periods))
    if error > 0.5:
        return float(betaincinv(count + 1, periods - count, probability))
    return float(betainccinv(count + 1, periods - count, error))


def audit_alert_budget(
    cohorts: Mapping[str, AlertCohort],
    address_budgets: Sequence[float],
    *,
    fleet_budget: float = 0.05,
    confidence: float = 0.95,
    basis: AuditBasis = "descriptive",
) -> AlertBudgetAudit:
    """Audit expected false addresses over complete validation periods.

    In formal mode, fix all cohorts, budgets and the policy before using any
    count here. Within each cohort, periods must be i.i.d. under the deployment
    law to which the claim applies. Dependence among addresses or among the
    estimates for different cohorts does not invalidate the joint union bound.
    Use descriptive mode when that sampling assumption is unavailable. The
    audit does not select a threshold, establish representativeness or evaluate
    detection. A confidence statement holds over repeated validation samples.
    The reported upper endpoints and cell error are numeric approximations.
    Formal status uses an exact CDF comparison and can differ at rounding boundaries.
    """
    if basis not in ("descriptive", "iid_fixed_policy"):
        raise ValueError("unknown audit basis")
    fleet_budget, confidence = float(fleet_budget), float(confidence)
    if not 0 < fleet_budget < 1 or not 0 < confidence < 1:
        raise ValueError("fleet_budget and confidence must be between zero and one")
    budgets = tuple(map(float, address_budgets))
    if (
        not budgets
        or any(not 0 < level < 1 for level in budgets)
        or sum(map(Fraction, budgets)) > Fraction(fleet_budget)
    ):
        raise ValueError("provide positive address budgets with sum at most fleet_budget")
    validated = []
    cells = 0
    for name, cohort in cohorts.items():
        periods = index(cohort.periods)
        counts = tuple(index(count) if count is not None else None for count in cohort.false_counts)
        healthy_counts = tuple(count for count in counts if count is not None)
        if not isinstance(name, str) or not name or len(counts) != len(budgets) or not healthy_counts:
            raise ValueError("every named cohort must specify all addresses and include a healthy address")
        if periods < 0 or any(not 0 <= count <= periods for count in healthy_counts):
            raise ValueError("false counts must be between zero and the cohort size")
        validated.append((name, periods, counts, healthy_counts))
        cells += len(healthy_counts)
    if not cells:
        raise ValueError("provide at least one validation cohort")

    exact_error = (1 - Fraction(confidence)) / cells
    error = float(exact_error)
    coverage = float(1 - exact_error)
    results = []
    insufficient = False
    exceeds = False
    for name, periods, counts, healthy_counts in validated:
        minimum = max(
            _required_periods(level, exact_error)
            for count, level in zip(counts, budgets, strict=True)
            if count is not None
        )
        observed = sum(healthy_counts) / periods if periods else None
        upper = tuple(
            _address_upper(count, periods, error, coverage)
            if basis == "iid_fixed_policy" and count is not None
            else None
            for count in counts
        )
        present = tuple(bound for bound in upper if bound is not None)
        park_upper = fsum(present) if present else None
        if basis == "iid_fixed_policy":
            paired = tuple((count, level) for count, level in zip(counts, budgets, strict=True) if count is not None)
            insufficient |= any(not _within_budget(0, periods, level, exact_error) for _, level in paired)
            exceeds |= any(not _within_budget(count, periods, level, exact_error) for count, level in paired)
        results.append(AlertCohortAudit(name, periods, counts, observed, upper, park_upper, minimum))

    if basis == "descriptive":
        status = "descriptive"
    elif insufficient:
        status = "insufficient_periods"
    elif exceeds:
        status = "not_confirmed"
    else:
        status = "confirmed"
    return AlertBudgetAudit(basis, status, confidence, error, fleet_budget, budgets, tuple(results))
