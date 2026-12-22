"""Build the portable E275 CLI and verify the examples outside the repository."""

import argparse
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
from archive import ZONES, read_month

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from field import NAMES, cusum, features


def build():
    base = HERE / "results"
    summary = json.loads((base / "summary.json").read_text("utf8"))
    fs = summary["field"]
    files = {"fleetcal/__init__.py": b""}
    for name in ("open_mae", "mae_tolerance", "annotate_mae", "annotate_open"):
        key = f"fleetcal/{name}.py"
        files[key] = (ROOT / key).read_bytes()
        assert hashlib.sha256(files[key]).hexdigest() == summary["inputs"][key]
    files["demo.py"] = (HERE / "demo.py").read_bytes()
    for name in ("open-mae.md", "research/architecture-720/t5.md"):
        files["docs/" + name] = (ROOT / "docs" / name).read_bytes()
    prev = HERE.parent / "E274-november-mae/example"
    files["examples/zema/plan.json"] = (prev / "plan.json").read_bytes()
    files["examples/zema/events.jsonl"] = (prev / "facts.jsonl").read_bytes()
    for month in ("01", "12"):
        key = "2025" + month
        x = read_month(key)
        bits = cusum(features(x, np.array(fs["scales"])), np.array(fs["center"]), np.array(fs["sd"]))
        d = f"examples/nyiso-{month}/"
        files[d + "plan.json"] = (base / "plan.json").read_bytes()
        files[d + "events.jsonl"] = "".join(
            json.dumps(
                {
                    "position": i,
                    "losses": dict(zip(ZONES, abs(row).tolist())),
                    "flags": dict(zip(NAMES, flags.tolist())),
                }
            )
            + "\n"
            for i, (row, flags) in enumerate(zip(x, bits), 1)
        ).encode()
        if month == "01":
            assert files[d + "events.jsonl"] == (base / "events.jsonl").read_bytes()
    files["README.txt"] = (
        """Fleetcal E275 · диагностическая проверка Т5 после внешнего флага
Распакуйте ZIP и откройте его каталог. Требуется Python 3.12. Дополнительных библиотек нет.

Краткий JSON для трёх примеров
python -B -S -X utf8 demo.py

По строке JSON на каждую позицию
python -B -S -X utf8 -m fleetcal.annotate_open examples/nyiso-12/plan.json examples/nyiso-12/events.jsonl

Примеры zema, nyiso-01 и nyiso-12 содержат готовые потери и флаги. В demo.py значение p_period показано на закрытии.
Декабрьская заявка CENTRL на часе 658 не размечена как отказ. В январе заявок нет. ZeMA даёт одну заявку на 10-й секунде.
Вход, ограничения и статусы описаны в docs/open-mae.md. В инструкции пути experiments и ссылки на отчёты относятся к полному проекту.
После перезапуска воспроизведение повторяет выдачу. Внешнюю доставку и подавление дублей обеспечивает потребитель.
Оценка полевого бюджета не подтверждена. Использовать для диагностики, не запускать автоматическое переобучение.

Данные примеров переработаны. NYISO, P-7 и P-58C, зональные прогнозы и нагрузка за первые 30 дней января и декабря 2025.
https://oasis.nyiso.com/ISO_LF и https://oasis.nyiso.com/INT_RT_ACT_LOAD
TS1, ошибки и флаги по измерениям ZeMA, N. Helwig, E. Pignanelli, A. Schütze (2015).
Condition monitoring of hydraulic systems, UCI, https://doi.org/10.24432/C5CW21
Данные ZeMA по лицензии CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
"""
    ).encode()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for key, data in sorted(files.items()):
            z.writestr(zipfile.ZipInfo(key, (2026, 12, 17, 0, 0, 0)), data, compress_type=zipfile.ZIP_DEFLATED)
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(buf) as z:
            z.extractall(tmp)

        def run(*args):
            r = subprocess.run(
                [sys.executable, "-B", "-S", "-X", "utf8", *args], cwd=tmp, capture_output=True, check=True
            )
            return [json.loads(v) for v in r.stdout.splitlines()]

        demo = run("demo.py")
        for item in demo:
            name = item["example"]
            d = "examples/" + name + "/"
            logs = run("-m", "fleetcal.annotate_open", d + "plan.json", d + "events.jsonl")
            if name == "zema":
                assert len(logs) == 60 and [r["position"] for r in logs if r["alert"]] == [10]
            else:
                assert len(logs) == 720
                for row in fs["paths"]:
                    if row["bank"] == "rank" and row["scenario"] == "actual" and row["month"] == "2025" + name[-2:]:
                        k = row["name"]
                        assert [i for i, r in enumerate(logs, 1) if r[k]["alert"]] == (
                            [row["issued"]] if row["issued"] else []
                        )
                        assert logs[-1][k]["p_period"] == row["p"] and logs[-1][k]["first_flag"] == row["first_flag"]
            print(item)
    return buf.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    target = ROOT.parent / "releases/fleetcal-e275.zip"
    payload = build()
    if args.verify:
        assert target.read_bytes() == payload
    else:
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(payload)
    print(target.name, len(payload), hashlib.sha256(payload).hexdigest())
