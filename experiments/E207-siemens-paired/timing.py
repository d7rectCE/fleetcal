"""Separate post hoc timing audit for E207. Reads only frozen aggregates."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIMIT = 192
ORIGIN = 144


def read_times():
    checks = json.loads((HERE / "results/status.json").read_bytes())
    raw = (HERE / "results/summary.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != checks["artifacts"]["results/summary.json"]:
        raise ValueError("Check the original E207 aggregates before auditing timing")
    by_address = json.loads(raw)["scenarios"]["flip_025"]["by_address"]
    rows = []
    for key in sorted(by_address):
        record = by_address[key]
        first = record["native_ph"]["first"] - ORIGIN
        standalone = record["policies"]["standalone"]
        hist = standalone["risk"]["tick"] - ORIGIN
        pair = standalone["paired"]["tick"] - ORIGIN
        gated = record["policies"]["followup"]["paired"]["tick"] - ORIGIN
        if not (min(hist, pair, first) > 0 and gated >= max(first, pair)):
            raise ValueError("Timing assumptions for this figure have changed")
        rows.append((key, hist, pair, first, gated))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--plot", action="store_true", help="also create or byte-check the PNG in the reference environment"
    )
    args = parser.parse_args()
    rows = read_times()
    print("config historical paired first_PH paired_PH96")
    for row in rows:
        print(*row)
    timely = [sum(row[j] <= LIMIT for row in rows) for j in range(1, 5)]
    print("On time:", timely)
    if timely != [5, 5, 1, 1] or any(row[4] != max(row[2], row[3]) for row in rows):
        raise ValueError("The timing summary no longer agrees with the archived comparison")
    if args.plot:
        draw(rows)


def draw(rows):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    fig, ax = plt.subplots(figsize=(10.7, 4.4))
    fig.subplots_adjust(left=0.085, right=0.97, top=0.76, bottom=0.2)
    dark = "#19354e"
    colors = ("#4269ab", "#007e70", "#b14e28")
    names = ("Сравнение с опорой", "Сравнение версий", "Первый флаг Page–Hinkley")
    fig.text(
        0.045,
        0.908,
        "На четырёх из пяти конфигураций флаг пришёл после срока",
        fontsize=15.3,
        weight="bold",
        color=dark,
    )
    handles = [
        Line2D([], [], marker=m, ls="none", ms=7, color=c, label=s)
        for m, c, s in zip(("s", "o", "D"), colors, names, strict=True)
    ]
    fig.legend(
        handles=handles,
        ncols=3,
        loc="upper left",
        bbox_to_anchor=(0.034, 0.89),
        handletextpad=0.3,
        columnspacing=2,
        frameon=False,
    )
    ax.axvspan(0, LIMIT, color="#eaf4f1")
    ax.axvline(LIMIT, lw=1.1, color="#477f71", ls="--")
    for i, (_, hist, pair, flag, gated) in enumerate(rows):
        ax.plot([hist, max(pair, flag)], [i, i], color="#bdc8d1", lw=1.2, zorder=1)
        for t, marker, c in zip((hist, pair, flag), ("s", "o", "D"), colors, strict=True):
            ax.scatter([t], [i], marker=marker, s=51, color=c, zorder=3, ec="white", lw=0.8)
            ax.annotate(
                str(t),
                (t, i),
                xytext=(0, 8),
                ha="center",
                textcoords="offset points",
                fontsize=9.4,
                color=c,
                weight="bold",
            )
    ax.set(xlim=(0, 505), ylim=(4.4, -0.78))
    ax.set_yticks(range(len(rows)), [f"№ {r[0]}" for r in rows])
    ax.set_xticks(range(0, 481, 96))
    ax.tick_params(length=0, pad=7, labelcolor=dark)
    ax.spines[:].set_visible(False)
    ax.set_xlabel("Число фактов с начала вмешательства  ·  выделены первые 192", color=dark, labelpad=9)
    fig.text(
        0.045,
        0.022,
        "Siemens AOI  ·  E207  ·  r = 0,25  ·  обе проверки показаны в самостоятельном режиме",
        color="#526776",
        fontsize=9,
    )
    stream = io.BytesIO()
    fig.savefig(stream, format="png", dpi=155)
    plt.close(fig)
    path = HERE / "report/timing.png"
    data = stream.getvalue()
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError("Timing figure changed")
    else:
        path.write_bytes(data)
    print(hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
