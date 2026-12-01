# E147 utility: команды и вывод

Финальная проверка версии с парными задержками из `code/`, Windows PowerShell, существующее окружение. Только чтение сохранённых синтетических скоров и производных артефактов; без генерации траекторий, обращения к API, записей в `results/` или чтения сырого сигнала. Рендер сопоставленных исходов не является замером runtime fleetcal. Независимая проверка этим журналом не заявляется.

```powershell
$report='experiments/E147-native-library-benchmark/utility_report.py'
$tests='experiments/E147-native-library-benchmark/test_utility_report.py'
uvx --offline ruff check --fix --select I $report $tests
uvx --offline ruff format $report $tests
uvx --offline ruff check $report $tests
& '.venv/Scripts/python.exe' -B -X utf8 -m pytest $tests -q -p no:cacheprovider
& '.venv/Scripts/python.exe' -B -X utf8 $report
& '.venv/Scripts/python.exe' -B -X utf8 $report --verify
```

```text
Found 1 error (1 fixed, 0 remaining).
1 file reformatted, 1 file left unchanged
All checks passed!
...........                                                              [100%]
11 passed in 0.19s
wrote 4 files; 18432 aligned groups; 36 panel rows
identical rank/threshold decisions at 552960000 stored looks
verified 4 files; 18432 aligned groups; 36 panel rows
identical rank/threshold decisions at 552960000 stored looks
```

Все финальные команды завершились с кодом 0. Тест регрессии читает сохранённые скоры одной зарегистрированной ячейки и проверяет 214 совместных первых обнаружений после изменения: 13 позже на 24 такта, 201 одновременно. `--verify` повторно проверяет хеши использованных артефактов и замороженных исходников, сверяет решения на сохранённых скорах и сравнивает четыре производных файла побайтно; этот журнал не входит в эти четыре файла.

## 01.12.2026 — ссылка на инженерный замер

Обновлены только пояснение об исторических таймерах и ссылка на [измерение аннотации](../utility-cost/REPORT.md). Из `code/`:

```powershell
$e='experiments/E147-native-library-benchmark'
uvx --offline ruff format --check "$e/utility_report.py" "$e/test_utility_report.py"
uvx --offline ruff check "$e/utility_report.py" "$e/test_utility_report.py"
& '.venv/Scripts/python.exe' -B -X utf8 -m pytest "$e/test_utility_report.py" "$e/utility-cost/test_benchmark_cost.py" -q -p no:cacheprovider
& '.venv/Scripts/python.exe' -B -X utf8 "$e/utility_report.py"
& '.venv/Scripts/python.exe' -B -X utf8 "$e/utility_report.py" --verify
git diff --check
```

```text
2 files already formatted
All checks passed!
..............                                                           [100%]
14 passed in 0.56s
wrote 4 files; 18432 aligned groups; 36 panel rows
identical rank/threshold decisions at 552960000 stored looks
verified 4 files; 18432 aligned groups; 36 panel rows
identical rank/threshold decisions at 552960000 stored looks
```

Код выхода 0; `git diff --check` без вывода. Эти команды не повторяют инженерный замер или расчёт скоров.
