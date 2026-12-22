"""Build a self-contained Markov CLI and exercise it without site packages."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
MODULES = ("_markov_exact.py", "markov.py", "annotate_markov.py")


def archive(files):
    stream = BytesIO()
    with ZipFile(stream, "w") as out:
        for name, body in sorted(files.items()):
            info = ZipInfo(name)
            info.compress_type = ZIP_DEFLATED
            out.writestr(info, body)
    return stream.getvalue()


def app():
    files = {"fleetcal/" + name: (ROOT / "fleetcal" / name).read_bytes() for name in MODULES}
    files["fleetcal/__init__.py"] = b""
    files["__main__.py"] = b"from fleetcal.annotate_markov import main\nraise SystemExit(main())\n"
    files["LICENSE"] = (ROOT / "LICENSE").read_bytes()
    return archive(files)


def run(directory, args, data=None, code=0):
    command = [sys.executable, "-I", "-S", "-B", "-X", "utf8", "fleetcal-markov.pyz", *args]
    proc = subprocess.run(command, cwd=directory, input=data, capture_output=True, timeout=60, check=False)
    if proc.returncode != code or (not code and proc.stderr):
        raise RuntimeError(proc.stderr.decode("utf-8", errors="replace"))
    return proc.stdout.replace(b"\r\n", b"\n")


def build(destination):
    destination = destination.resolve()
    target = destination.with_name(destination.name + ".zip")
    if target.exists() or destination.exists():
        raise FileExistsError("choose a new destination")
    doc = (ROOT / "docs" / "markov-log.md").read_text(encoding="utf-8")
    plan, facts = re.findall(r"~~~jsonl?\n(.*?)~~~", doc, re.DOTALL)
    quick = """# Fleetcal · проверка журнала ошибок

Распакуйте ZIP и перейдите в каталог с файлом fleetcal-markov.pyz.
Нужен Python 3.12. Внешние библиотеки для этой команды не требуются.

~~~powershell
python -X utf8 fleetcal-markov.pyz --compact plan.json facts.jsonl
~~~

Пример воспроизводит четыре факта и одну заявку на четвёртом такте.
Сверить строки можно с expected.jsonl. Уберите --compact для точных дробей.
Последний аргумент можно заменить на минус для ввода через stdin.
Успешное завершение имеет код 0. При ошибке код 2, предыдущие строки уже выданы.

Для собственного потока замените план, адреса, опору и факты.
Названия детекторов и их флаги приходят от источника данных.
При неизвестной дате используйте continuous без c и T.
В planned событие и срок должны быть назначены заранее.
Два режима используют разные правила. Одновременный выпуск по ним не оплачен.
Один процесс ведёт один период. Состояние после перезапуска не сохраняется.
Не отправляйте повторную заявку за тот же период и адрес при повторном чтении.
Пример показывает работу интерфейса. Числа мощности для этого журнала не заявлены.

В markov-log.md описаны поля и ограничения. Команда через модуль в этой инструкции
относится к полной установке пакета. Для переносного варианта заменяйте
фрагмент -m fleetcal.annotate_markov на fleetcal-markov.pyz.
"""
    files = {
        "fleetcal-markov.pyz": app(),
        "README.md": quick.encode(),
        "plan.json": plan.encode(),
        "facts.jsonl": facts.encode(),
        "LICENSE": (ROOT / "LICENSE").read_bytes(),
        "markov-log.md": doc.replace("research/markov-selective/stream-design.md", "stream-design.md").encode(),
        "stream-design.md": re.sub(
            r"\[([^\]]+)\]\((?!https?://)[^)]+\)",
            r"\1",
            (ROOT / "docs/research/markov-selective/stream-design.md").read_text(encoding="utf-8"),
        ).encode(),
    }
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for key, body in files.items():
            (folder / key).write_bytes(body)
        for opts in ([], ["--compact"]):
            result = run(folder, [*opts, "plan.json", "facts.jsonl"])
            if result != run(folder, [*opts, "plan.json", "-"], facts.encode()):
                raise ValueError("file and stdin disagree")
            rows = list(map(json.loads, result.splitlines()))
            expected = "0.0454545454546" if opts else "1/22"
            if len(rows) != 4 or [r["tick"] for r in rows if r["alert"]] != [4] or rows[-1]["p_fixed"] != expected:
                raise ValueError("unexpected planned result")
        files["expected.jsonl"] = result
        partial = facts.splitlines(keepends=True)[0].encode()
        if len(run(folder, ["plan.json"], partial * 2, code=2).splitlines()) != 1:
            raise ValueError("duplicate was not rejected")
        live = json.loads(plan)
        del live["c"], live["T"]
        live.update(mode="continuous", require_flag=True)
        (folder / "test.json").write_text(json.dumps(live), encoding="utf-8")
        rows = list(map(json.loads, run(folder, ["test.json"], facts.encode()).splitlines()))
        if len(rows) != 4 or any(r["p_fixed"] is not None or r["eligible"] != (r["tick"] == 3) for r in rows):
            raise ValueError("flag gate was not respected")
    hashes = {name: hashlib.sha256(body).hexdigest() for name, body in files.items()}
    files["sha256.json"] = (json.dumps(hashes, indent=2, sort_keys=True) + "\n").encode()
    destination.mkdir(parents=True)
    for name, body in files.items():
        (destination / name).write_bytes(body)
    with target.open("xb") as out:
        out.write(archive(files))
    return {"files": hashes, "zip": str(target), "sha256": hashlib.sha256(target.read_bytes()).hexdigest()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    print(json.dumps(build(cli.parse_args().destination), ensure_ascii=False, indent=2))
