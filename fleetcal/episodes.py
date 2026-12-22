"""One fixed budget for repeated, disjoint episodes of excess loss.

A paired release rejects the intersection of the average conditional-loss
nulls on the contributing suffixes. It does not localize a change point.
In historical mode each charged start is used by at most one release.
See the proof in the EpisodeMonitor docstring.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

import numpy as np

from fleetcal.live import _make, _vector
from fleetcal.paired import FRACTIONS, WEIGHTS
from fleetcal.risk import RiskMonitor, _count, _unit

# Each tuple gives the extra mass on the first *global* start, positive
# fractions of the maximum stake, and weights of those fractions.
PROFILES = {
    "sum": (0.50, FRACTIONS, WEIGHTS),
    "flat": (0.0, FRACTIONS, WEIGHTS),
    "sparse": (0.0, (0.80,), (1.0,)),
    "blend": (0.0, (0.55, 0.80, 0.96), (0.15, 0.65, 0.20)),
    "early": (0.10, (0.55, 0.80, 0.96), (0.15, 0.65, 0.20)),
}


@dataclass(frozen=True, slots=True)
class EpisodeReading:
    address: str
    tick: int
    flags: tuple[str, ...]
    last_flag: int | None
    status: str
    first_start: int | None
    last_start: int | None
    p_value: float
    fleet_p_value: float
    level: float
    eligible: bool
    alert: bool
    releases: int
    recovered: bool
    evidence: str


@dataclass
class _Channel:
    tick: int = 0
    count: int = 0
    blocked: bool = False
    recovery: list = field(default_factory=list)
    first: int | None = None
    last_flag: int | None = None
    detectors: dict = field(default_factory=dict)
    log_total: np.ndarray | None = None
    frozen: np.ndarray | None = None
    history: RiskMonitor | None = None


class EpisodeMonitor:
    """Watch either matched losses (default) or one fixed historical reference.

    Predeclare every possible start 1+j*stride, horizon, addresses, settings,
    reference policy and loss before observation. The grid and its masses
    never renew. A release discards every active start. Rearm only after a
    full post-alert recovery block, on the next global grid point. A block
    whose observed mean gap <= delta is an operational convention only.
    All subsequent blocks and all issued alerts must remain in the audit.

    Why E[number of false releases] <= alpha across the fleet:
    For every deterministic start and stake, normalize each positive factor
    1+lambda*(D-delta) by its predictable conditional mean. The product is
    a mean-one martingale. Under a true suffix null, AM-GM bounds the product
    of the denominators by one. Stop this process at the first algorithm
    release at or after the start, or at horizon. Each start contributes
    to at most one release, even if the restart time depends on observations.
    A false release therefore costs at least K/alpha of the weighted stopped
    martingales. Sum expectations over starts, stakes and addresses. The
    historical branch uses RiskMonitor's reference-plus-window normalized
    martingales with the original horizon, stakes and number of possible
    starts throughout, even after rearming. The original reference stays
    random in the bound. An alarm cannot be charged twice to any start.

    Since FDP <= V, this expected-count budget also bounds expected maximum
    FDP over prefixes of this single plan. No automatic budget extension.
    """

    def __init__(
        self,
        addresses: Sequence[str],
        *,
        references: Mapping | None = None,
        horizon=720,
        stride=24,
        recovery=96,
        delta=0.0,
        alpha=0.05,
        mode="flags",
        followup=0,
        detectors=(),
        profile="sum",
    ):
        if (
            not isinstance(addresses, Sequence)
            or isinstance(addresses, (str, bytes))
            or not addresses
            or any(not isinstance(a, str) or not a.strip() for a in addresses)
            or len(set(addresses)) != len(addresses)
        ):
            raise ValueError("use unique nonempty addresses")
        self.horizon = _count("horizon", horizon)
        self.stride = _count("stride", stride)
        self.recovery = _count("recovery", recovery)
        self.followup = _count("followup", followup, 0)
        if mode not in ("standalone", "flags") or (self.followup and mode != "flags"):
            raise ValueError("followup needs flags mode")
        self.mode = mode
        self.delta = _unit("delta", delta)
        self.alpha = _unit("alpha", alpha)
        self.level = self.alpha / len(addresses)
        if self.delta >= 1 or not 0 < self.alpha < 1 or self.level < np.finfo(float).tiny:
            raise ValueError("invalid alpha or delta")
        if (
            not isinstance(detectors, Sequence)
            or isinstance(detectors, (str, bytes))
            or any(d not in ("ph", "adwin", "ddm") for d in detectors)
            or len(set(detectors)) != len(detectors)
        ):
            raise ValueError("use distinct detector names")
        if profile not in PROFILES:
            raise ValueError("unknown profile")
        if references is not None:
            if not isinstance(references, Mapping) or set(references) != set(addresses) or profile != "sum":
                raise ValueError("one historical reference per address, no paired profile")
            self._refs = {a: _vector(v, "reference") for a, v in references.items()}
            if len({len(v) for v in self._refs.values()}) != 1:
                raise ValueError("reference lengths differ")
        else:
            self._refs = None
        self._states = {a: _Channel(detectors={d: _make(d) for d in detectors}) for a in addresses}
        self._n = 1 + (self.horizon - 1) // self.stride
        self._extra, fractions, weights = PROFILES[profile]
        self._rates = np.asarray(fractions) / (1 + self.delta)
        self._log_weights = np.log(weights)
        self._log_k = math.log(len(addresses))

    @property
    def complete(self):
        return all(s.tick == self.horizon for s in self._states.values())

    def _paired(self, state, gap, flag, active):
        t = state.tick
        with np.errstate(under="ignore"):
            if (t - 1) % self.stride == 0:
                mass = (1 - self._extra) / self._n + (self._extra if t == 1 else 0)
                new = math.log(mass) + self._log_weights
                state.log_total = new if state.log_total is None else np.logaddexp(state.log_total, new)
            step = np.log1p(self._rates * (gap - self.delta))
            state.log_total += step
            if flag:
                state.frozen = state.log_total.copy()
            elif active:
                state.frozen += step
            scores = state.frozen if active else state.log_total
            log_e = float(np.logaddexp.reduce(scores))
        floor = math.nextafter(0.0, 1.0)
        p = max(floor, math.exp(-max(0.0, log_e)))
        adjusted = max(floor, math.exp(-max(0.0, log_e - self._log_k)))
        last = state.last_flag if active else t
        return p, adjusted, state.first, 1 + (last - 1) // self.stride * self.stride

    def update(self, address, loss, control_loss=None, *, tick, flag=False):
        if not isinstance(address, str) or address not in self._states:
            raise ValueError("unknown address")
        s = self._states[address]
        t = _count("tick", tick)
        if t != s.tick + 1 or t > self.horizon:
            raise ValueError("expected next tick within the fixed horizon")
        if not isinstance(flag, (bool, np.bool_)):
            raise TypeError("flag must be boolean")
        y = _unit("loss", loss)
        if self._refs is None:
            control = _unit("control_loss", control_loss)
        else:
            if control_loss is not None:
                raise ValueError("historical comparison takes one current loss")
            ref = self._refs[address]
            control = sum(ref) / len(ref)
        if any(name == "ddm" for name in s.detectors) and loss not in (0, 1):
            raise ValueError("DDM requires binary loss")
        s.tick = t
        flags = ["external"] if flag else []
        for name, obj in s.detectors.items():
            obj.update(int(y) if name == "ddm" else y)
            if obj.drift_detected:
                flags.append(name)
        gap = y - control
        eligible = alert = recovered = False
        p = adj = 1.0
        lo = hi = None
        if s.blocked:
            status = "recovering"
            s.recovery.append(gap)
            if len(s.recovery) == self.recovery:
                recovered = math.fsum(s.recovery) <= self.delta * self.recovery
                s.recovery.clear()
                if recovered:
                    status = "recovered"
                    s.blocked = False
                    s.detectors = {name: _make(name) for name in s.detectors}
        elif s.first is None and (t - 1) % self.stride:
            status = "waiting_grid"
        else:
            status = "monitoring"
            if s.first is None:
                s.first = t
                if self._refs is not None:
                    s.history = RiskMonitor(
                        {address: self._refs[address]},
                        horizon=self.horizon,
                        stride=self.stride,
                        delta=self.delta,
                        mode=self.mode,
                        followup=self.followup,
                    )
            if flags:
                s.last_flag = t
            active = self.mode == "flags" and s.last_flag is not None and t - s.last_flag <= self.followup
            eligible = self.mode == "standalone" or active
            if s.history is None:
                p, adj, lo, hi = self._paired(s, gap, bool(flags), active)
            else:
                with np.errstate(under="ignore"):
                    reading = s.history.update(address, y, tick=t - s.first + 1, flag=bool(flags))
                lo = hi = s.first + reading.start - 1
                p = reading.p_value
                adj = min(1.0, p * len(self._states))
            alert = eligible and p <= self.level
        last_flag = s.last_flag
        if alert:
            status = "released"
            s.count += 1
            s.blocked = True
            s.first = s.last_flag = None
            s.history = s.frozen = s.log_total = None
        return EpisodeReading(
            address,
            t,
            tuple(flags),
            last_flag,
            status,
            lo,
            hi,
            p,
            adj,
            self.level,
            eligible,
            alert,
            s.count,
            recovered,
            "suffix_family" if self._refs is None else "risk_window",
        )
