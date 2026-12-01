# Команды инженерного замера

01.12.2026, PowerShell из `code/`, существующее `.venv`, Ruff в офлайн-режиме. [Протокол](README.md) зафиксирован до замера; его SHA-256 `c814f52ed81518d4a20f02272d61ecb490cfe32219605e7d0baf339500105c24`. Один запуск с измерениями; `--verify` не повторяет замер.

```powershell
$cost='experiments/E147-native-library-benchmark/utility-cost'
uvx --offline ruff format --check "$cost/benchmark_cost.py" "$cost/test_benchmark_cost.py"
uvx --offline ruff check "$cost/benchmark_cost.py" "$cost/test_benchmark_cost.py"
& '.venv/Scripts/python.exe' -B -X utf8 -m pytest "$cost/test_benchmark_cost.py" -q -p no:cacheprovider
& '.venv/Scripts/python.exe' -B -X utf8 "$cost/benchmark_cost.py"
& '.venv/Scripts/python.exe' -B -X utf8 "$cost/benchmark_cost.py" --verify
```

```text
2 files already formatted
All checks passed!
...                                                                      [100%]
3 passed in 0.55s
passed score gate on 512 paths; recorded 9 rounds
saved results.json and REPORT.md
verified fixture, saved timing summaries and report without retiming
```

Итоговые команды завершились с кодом 0. Нули CPU у простых онлайн-правил — зарегистрированные нулевые приращения процессного таймера на коротких образцах, **не** нулевой расход процессора. Их ненулевые wall-замеры приведены отдельно; отношение по CPU не вычисляется.
