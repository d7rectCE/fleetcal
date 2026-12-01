# Проверки периодного p-value нативного скора

Команды выполнены в PowerShell из `code/` с установленным окружением `.venv`. [Доказательство и соответствие API тестам](native-score-proof.md)

## Тесты контракта

Запуск 30.11.2026 до уточнения условной гарантии.

```powershell
& '.venv/Scripts/python.exe' -B -X utf8 -m pytest -p no:cacheprovider tests/test_native_score_contract.py tests/test_annotate.py tests/test_period.py tests/test_candidates.py tests/test_scheduled_fleet.py tests/test_budget_audit.py
```

```text
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0
collected 97 items
97 passed in 7.78s
```

Повтор той же команды после уточнения условной гарантии Bates–Simes.

```text
collected 97 items
============================= 97 passed in 6.65s ==============================
```

Все 3 новых случая прошли. Два случая перебирают каждую проверочную роль в мультимножествах размером от 2 до 4 из заданных двухтактовых путей, отдельно в `flags` и `all_ticks`. Сравниваются числитель ранга, число выпусков на каждой точке сетки и строгий порог на сетке и непосредственно ниже неё. В `flags` есть наблюдавшиеся периоды без кандидатов. Третий случай перебирает 64 равновероятные комбинации для двух адресов. Он воспроизводит локальную условную валидность при провале общего вывода после фиксации обоих банков. В автотестах используются заданные короткие пути.

Повтор после форматирования нового файла.

```powershell
& '.venv/Scripts/python.exe' -B -X utf8 -m pytest -p no:cacheprovider tests/test_native_score_contract.py
```

```text
3 passed in 0.59s
```

## Тесты E147

Оба запуска выполнены отдельным процессом Python, чтобы конфигурация Numba тестов E147 не смешивалась с конфигурацией пакетных.

Одна и та же команда для обоих запусков.

```powershell
& '.venv/Scripts/python.exe' -B -X utf8 -m pytest -p no:cacheprovider 'experiments/E147-native-library-benchmark'
```

Исторический запуск 30.11.2026, до добавления `test_utility_report.py`.

```text
collected 42 items
42 passed in 3.66s
```

Пять собранных модулей проверяли аннотации, эквивалентность порогов, вычислительные ядра, допустимость технического replay и отчётный код.

Повторный запуск после добавления `test_utility_report.py`.

```text
collected 51 items
experiments\E147-native-library-benchmark\test_utility_report.py ....... [ 96%]
..                                                                       [100%]
============================= 51 passed in 2.73s ==============================
```

Новый модуль добавил девять тестов. Основной расчёт E147 не повторялся.

## Формат, статический анализ и ссылки

```powershell
uvx --offline ruff --version
uvx --offline ruff format --check tests/test_native_score_contract.py
uvx --offline ruff format tests/test_native_score_contract.py
uvx --offline ruff format --check tests/test_native_score_contract.py
uvx --offline ruff check tests/test_native_score_contract.py
```

```text
ruff 0.17.6
1 file would be reformatted
1 file reformatted
1 file already formatted
All checks passed!
```

Проверка формата расширенного контрпримера вернула код 1 из-за переноса строки в цикле. После форматирования обе проверки Ruff завершились с кодом 0.

```powershell
& '.venv/Scripts/python.exe' -B -X utf8 tools/check_docs.py 'docs/research/native-score-proof.md' 'docs/research/native-score-proof-commands.md'
```

```text
Checked 26 local inline links; 0 errors. No HTTP requests.
```

Статистическая валидность опирается на предпосылки доказательства. Эти команды проверяют реализацию и локальные ссылки. Обменность производственных путей, независимость нового парка от вектора банков и риск за 720 ч требуют отдельного аудита.
