"""Дополнительная инверсия E166. Для двоичной потери на выбранном интервале."""

import csv
import json
import math
from pathlib import Path


def binary_flag_p(errors: int, n: int) -> float:
    """p одного фиксированного флага E166 по следующим n исходам, до поправки."""
    if not 0 <= errors <= n or n <= 0:
        raise ValueError("Expected 0 <= errors <= n, n > 0")
    log_e = errors * math.log(0.40 / 0.15) + (n - errors) * math.log(0.60 / 0.85) - 0.30 * (0.40 - 0.15) / (0.15 * 0.85)
    return max(1e-300, math.exp(-max(0.0, log_e)))


def lower(errors: int, n: int, flag: int, k: int = 5, alpha: float = 0.05) -> float:
    """Одновременная нижняя граница среднего условного риска, на один детектор.

    Зафиксировать k, alpha и наклон 25/9 до просмотра. Задать время флага
    и интервал от следующего бита до текущего, без выбора начала внутри него.
    Покрытие по всем флагам и временам при одном плане, включая все k адресов.
    """
    if not (0 <= errors <= n and n > 0 and flag >= 1 and k >= 1 and 0 < alpha < 1):
        raise ValueError("Invalid trial counts, flag index, panel size or level")
    h = 25 / 9
    log_target = math.log(k * flag * (flag + 1) / alpha)
    return max(0.0, math.expm1((errors * math.log1p(h) - log_target) / n) / h)


def export(path: Path):
    archive = json.loads((path / "results/archive.json").read_bytes())
    rows = []
    for rule, claim in archive["claims"].items():
        for item in claim["local"]:
            if item is not None:
                p = binary_flag_p(item["errors"], item["n"])
                assert math.isclose(p, item["p_flag"], rel_tol=1e-11)
                low = lower(item["errors"], item["n"], item["j"])
                assert low >= 0.15 + 0.30 / item["n"] - 1e-12
                rows.append({"method": rule, **item, "mean_lower": low})
    with (path / "report/limits.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    export(Path(__file__).resolve().parent)
