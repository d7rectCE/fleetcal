"""Build the portable robust binary monitor, then run its examples in isolated Python."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from tools.build_markov_cli import MODULES, ROOT, archive

APP = "fleetcal-robust.pyz"
EXTRA = ("_markov_transfer.py", "robust_markov.py", "annotate_robust.py")


def encode(value):
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def body():
    parts = {"fleetcal/" + name: (ROOT / "fleetcal" / name).read_bytes() for name in (*MODULES, *EXTRA)}
    parts["fleetcal/__init__.py"] = b""
    parts["__main__.py"] = b"from fleetcal.annotate_robust import main\nraise SystemExit(main())\n"
    parts["LICENSE"] = (ROOT / "LICENSE").read_bytes()
    return archive(parts)


def demo():
    """Deterministic interface checks only. These are not samples from the Markov null."""
    control = [0] * 17 + [1] * 3
    plan = {
        "references": {"Север": control * 36, "Юг": control * 36},
        "alpha": "1/1000",
        "h": "1/500",
        "horizon": 720,
        "internal": ["cusum", "zmax"],
        "require_flag": True,
        "assume_bound": False,
    }
    rows = []
    for t in range(1, 721):
        for addr in plan["references"]:
            bit = control[(t - 1) % 20] if addr == "Юг" or t < 145 else int((t - 145) % 9 >= 5)
            rows.append({"address": addr, "tick": t, "fact_id": f"{addr}-{t}", "error": bit})
    return plan, rows


def invoke(folder, mode, data=None, status=0, compact=True):
    cmd = [sys.executable, "-I", "-S", "-B", "-X", "utf8", APP]
    if compact:
        cmd.append("--compact")
    cmd += [mode + ".json", "-" if data is not None else "facts.jsonl"]
    result = subprocess.run(cmd, cwd=folder, input=data, capture_output=True, timeout=90, check=False)
    if result.returncode != status or (not status and result.stderr):
        raise RuntimeError(result.stderr.decode("utf8", errors="replace"))
    return result.stdout.replace(b"\r\n", b"\n")


def build(destination):
    if destination.exists() or destination.suffix != ".zip":
        raise FileExistsError("choose a new .zip file")
    spec, rows = demo()
    files = {APP: body(), "LICENSE": (ROOT / "LICENSE").read_bytes(), "facts.jsonl": b"".join(map(encode, rows))}
    for relative in (
        "robust-markov-log.md",
        "research/markov-selective/robust-results.md",
        "research/markov-selective/robust-plan.md",
    ):
        text = (ROOT / "docs" / relative).read_text(encoding="utf-8")
        files[Path(relative).name] = re.sub(r"\[([^\]]+)\]\((?!https?://)[^)]+\)", r"\1", text).encode()
    files["README.md"] = """# Fleetcal · проверка журнала ошибок

Распакуйте ZIP и перейдите в каталог с fleetcal-robust.pyz. Требуется Python 3.12.
Встроенные CUSUM и Zmax работают без установки пакетов. Для своей системы можно
добавлять внешние флаги, включая ADWIN, DDM и Page–Hinkley. Входом служат все
факты, в том числе такты без флага. На каждый факт возвращается строка JSON.

## Быстрый запуск

~~~powershell
python -B -X utf8 fleetcal-robust.pyz --compact planned.json facts.jsonl
python -B -X utf8 fleetcal-robust.pyz --compact continuous.json facts.jsonl
~~~

Проверить только условные заявки в PowerShell можно так

~~~powershell
python -B -X utf8 fleetcal-robust.pyz --compact planned.json facts.jsonl |
  ForEach-Object { $_ | ConvertFrom-Json } |
  Where-Object { $_.would_alert } |
  Format-Table address,tick,p_now,p_fixed,threshold,status
if ($LASTEXITCODE -ne 0) { throw 'Журнал не прошёл проверку' }
~~~

Для stdin замените последний аргумент на минус. Уберите --compact для получения
точных дробей. Сравнение с порогом всегда выполняется до округления.

## Как читать пример

В обоих файлах плана два адреса и 720 наблюдений на каждом после 720 битов опоры.
На «Севере» с такта 145 меняется периодический рисунок ошибок. На «Юге» рисунок
продолжается. Внешних флагов в примере нет. Это проверка подключения на искусственных
последовательностях. Оба режима для сравнения используют отдельный бюджет 0,001
при двух адресах, то есть 0,0005 на адрес. Не суммируйте права выпуска двух режимов.

| План | Что даёт право на заявку | Условная заявка |
|---|---|---|
| planned | Указаны c=145 и T=336. Нужен флаг на [145,336] и подходящее p_fixed на T | Север, 336 |
| continuous | Начало заранее неизвестно. Нужен флаг и подходящее p_now на том же такте | Север, 341 |

В planned поле p_now остаётся диагностикой. У каждого флага есть текущее p адреса.
Оно не измеряет редкость самого сигнала детектора. Несколько флагов на одном такте
получают общее свидетельство. Первая условная заявка отмечена would_alert=true.
Фактические заявки отключены в примерах. Они требуют обоснованного до наблюдений
ограничения относительной ошибки переходов и явного assume_bound=true.
Файл checks.json содержит выбранные строки для быстрой сверки, expected-*.jsonl
содержат полный компактный вывод.

Для своих данных задайте один режим и фиксированный парк. Не выбирайте c по
уже замеченному флагу. В поле h укажите обоснованный относительный радиус для
обоих исходов и каждой допустимой истории. Значение примера не является оценкой
по данным. Без обоснования используйте только диагностику. Для нового периода
потребуется новая политика бюджета. Текущий запуск держит состояние в памяти.
При ошибке входа уже напечатанный префикс не означает полного успеха.
Повторный запуск с начала создаёт повторный журнал, не подключайте его напрямую
к внешним действиям без устранения дублей.

См. robust-markov-log.md для формата данных, robust-plan.md и robust-results.md для
математических условий. В примерах из документации замените -m fleetcal.annotate_robust
на fleetcal-robust.pyz. Сертификат для известной даты не распространяется на continuous.
""".encode()
    checks = []
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for key in (APP, "facts.jsonl"):
            (folder / key).write_bytes(files[key])
        for mode, expected in (("planned", 336), ("continuous", 341)):
            plan = dict(spec, mode=mode)
            if mode == "planned":
                plan.update(c=145, T=336)
            files[mode + ".json"] = encode(plan)
            (folder / (mode + ".json")).write_bytes(files[mode + ".json"])
            response = invoke(folder, mode)
            if response != invoke(folder, mode, files["facts.jsonl"]):
                raise ValueError("stdin changed the result")
            output = [json.loads(line) for line in response.splitlines()]
            if len(output) != len(rows) or any(row["alert"] for row in output):
                raise ValueError("unexpected delivery")
            hits = [row for row in output if row["would_alert"]]
            if [(row["address"], row["tick"]) for row in hits] != [("Север", expected)]:
                raise ValueError(mode)
            if len(invoke(folder, mode, encode(rows[0]) * 2, status=2, compact=False).splitlines()) != 1:
                raise ValueError("duplicate")
            if len(invoke(folder, mode, b"".join(map(encode, rows[:10])), status=2).splitlines()) != 10:
                raise ValueError("prefix")
            files["expected-" + mode + ".jsonl"] = response
            checks.extend(hits)
    files["checks.json"] = encode(checks)
    files["sha256.json"] = encode({k: hashlib.sha256(v).hexdigest() for k, v in sorted(files.items())})
    result = archive(files)
    destination.parent.mkdir(exist_ok=True, parents=True)
    with destination.open("xb") as f:
        f.write(result)
    return {"size": len(result), "sha256": hashlib.sha256(result).hexdigest(), "ticks": [v["tick"] for v in checks]}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("target", type=Path)
    print(json.dumps(build(cli.parse_args().target)))
