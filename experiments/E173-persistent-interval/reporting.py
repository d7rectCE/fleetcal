"""One-based timing and paired estimands used in E170 and E171."""

import io

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def first(values):
    idx = np.flatnonzero(values)
    return int(idx[0]) + 1 if len(idx) else 0


def summarize(panel, case, start, length, times, names, matrix, reference, flags, mean):
    key = {"panel": panel, "case": case, "start": start, "minimum": length}
    work = dict(**key, total=int(np.count_nonzero(matrix)), PH=int(flags.sum()), mean64=int(mean.sum()))
    if case == "A":
        return None, [], work
    targets = 1 if case == "B" else len(names)
    details = []
    np.testing.assert_array_equal(matrix[: start - 1], reference[: start - 1])
    for episode in range(len(times) // 1536):
        s = 1536 * episode + start - 1
        for i in range(targets):
            w = matrix[s : s + 640, i]
            a = reference[s : s + 640, i]
            assert len(w) == 640
            delay = first(w)
            lag = int((times[s + delay - 1] - times[s]) / np.timedelta64(1, "h")) + 1 if delay else 0
            details.append(
                dict(
                    **key,
                    episode=episode + 1,
                    address=names[i],
                    start_tick=s + 1,
                    start_time=str(times[s]),
                    end_time=str(times[s + 639]),
                    delay=delay,
                    hours=lag,
                    flag_time=int(w[delay - 1]) if delay else 0,
                    fresh=first(w > s),
                    base=first(a),
                    base_fresh=first(a > s),
                    raw=first(flags[s : s + 640, i]),
                    mean=first(mean[s : s + 640, i]),
                    count=int(np.count_nonzero(w)),
                    base_count=int(np.count_nonzero(a)),
                )
            )

    def hit(r, field="delay", deadline=576):
        return 0 < r[field] <= deadline

    def count(field, deadline=576):
        return sum(hit(r, field, deadline) for r in details)

    def pair(field, deadline):
        return sum(
            hit(r, field, deadline) and not hit(r, "base" if field == "delay" else "delay", deadline) for r in details
        )

    rec = dict(
        **key,
        targets=len(details),
        hit192=count("delay", 192),
        hit=count("delay"),
        fresh=count("fresh"),
        base=count("base"),
        gain=pair("delay", 576),
        lost=pair("base", 576),
        wait=sum(r["delay"] if hit(r) else 576 for r in details) / len(details),
        repeats=sum(max(0, r["count"] - 1) for r in details),
        alarmsA=int(np.count_nonzero(reference)),
        alarms=work["total"],
        raw=count("raw"),
        mean=count("mean"),
        base192=count("base", 192),
        gain192=pair("delay", 192),
        lost192=pair("base", 192),
        fresh192=count("fresh", 192),
        base_fresh=count("base_fresh"),
        raw192=count("raw", 192),
        mean192=count("mean", 192),
    )
    assert rec["hit"] - rec["base"] == rec["gain"] - rec["lost"]
    return rec, details, work


def plot(rows):
    focus = [r for r in rows if r["start"] == 513 and r["case"] == "B"]
    fig, axes = plt.subplots(1, 3, figsize=(11.6, 4.0), width_ratios=(1.1, 1, 1))
    colors = ("#95a5b6", "#d59137", "#00776e")
    names = ("Kelmarsh", "Penmanshiel", "Прокат · общий", "Прокат · календарь")
    for j, (ax, col, title, xmax) in enumerate(
        zip(
            axes,
            ("alarmsA", "hit192", "hit"),
            ("Заявки на исходном ряду", "Эпизоды к 192, %", "Эпизоды к 576, %"),
            (34, 124, 124),
        )
    ):
        y = np.arange(4)
        for i, (l, c) in enumerate(zip((1, 64, 128), colors)):
            selected = [r for r in focus if r["minimum"] == l]
            values = [r[col] if j == 0 else 100 * r[col] / r["targets"] for r in selected]
            labels = [str(r[col]) if j == 0 else f"{r[col]}/{r['targets']}" for r in selected]
            b = ax.barh(y + (i - 1) * 0.245, values, height=0.216, color=c, label=f"Минимум {l}")
            ax.bar_label(b, labels=labels, fontsize=8, padding=3)
        if j:
            ax.axvline(80, c="#8a3e34", ls="--", lw=1)
        ax.set(
            yticks=y,
            yticklabels=names if not j else [],
            xlim=(0, xmax),
            xticks=[0, 10, 20, 30] if not j else [0, 20, 40, 60, 80, 100],
        )
        ax.invert_yaxis()
        ax.set_title(title, fontsize=11, loc="left", weight="bold")
        ax.tick_params(length=0, pad=6, labelsize=9)
        ax.spines[:].set_visible(False)
    fig.suptitle("Один изменённый адрес  •  Старт с 513-го наблюдения в блоке", weight="bold", fontsize=14)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=3, frameon=False)
    fig.subplots_adjust(left=0.16, right=0.99, bottom=0.16, top=0.80, wspace=0.16)
    out = io.BytesIO()
    fig.savefig(out, format="png", dpi=150)
    plt.close(fig)
    return out.getvalue()
