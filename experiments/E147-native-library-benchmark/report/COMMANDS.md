# Команды и фактический вывод E147

Все пути относительно университетского корня; внутри Git-репозитория префикс code/ не нужен. Старые файлы результатов не перезаписывались.

## Исходный расчёт, сохранённый вывод; не повторялся

```text
"code/.venv/Scripts/python.exe" -B -X utf8 code/experiments/E147-native-library-benchmark/benchmark.py --all
```

```text
0 iid_gaussian 23094 elapsed=11.40s
0 ar_gaussian 23094 elapsed=22.48s
0 ar_t3 23094 elapsed=34.27s
0 garch 23094 elapsed=45.48s
1 iid_gaussian 23094 elapsed=73.19s
1 ar_gaussian 23094 elapsed=84.49s
1 ar_t3 23094 elapsed=96.97s
1 garch 23094 elapsed=110.26s
Verified source/artifact hashes and deterministically recomputed 184752 result rows.

[exited with code 0]
```

## Исправленный технический supplement 12 окон

```text
uvx --offline ruff check --fix code/experiments/E147-native-library-benchmark/test_development_eligible.py code/experiments/E147-native-library-benchmark/development_eligible.py && "code/.venv/Scripts/python.exe" -B -X utf8 -m pytest -p no:cacheprovider code/experiments/E147-native-library-benchmark/test_development_eligible.py && "code/experiments/E05-fleet-policies/.venv/Scripts/python.exe" -B -X utf8 code/experiments/E147-native-library-benchmark/development_eligible.py
```

```text
Found 1 error (1 fixed, 0 remaining).
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code
configfile: pyproject.toml
collected 8 items

code\experiments\E147-native-library-benchmark\test_development_eligible.py . [ 12%]
.......                                                                  [100%]

============================== 8 passed in 1.75s ==============================
C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.

C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E05-fleet-policies\.venv\Lib\site-packages\nannyml\chunk.py:181: UserWarning:

The resulting number of chunks is too low. Please consider splitting your data in a different way or continue at your own risk.


[exited with code 0]
```

## Ошибка пути тестов (не научный результат); исправленный запуск записан ниже

```text
"code/.venv/Scripts/python.exe" -B -X utf8 -m pytest tests -p no:cacheprovider # ошибочно из университетского корня
```

```text
Updated plans, next steps and canonical links; frozen experiment files unchanged.
All checks passed!
ERROR: file or directory not found: tests

============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект
collected 0 items

============================ no tests ran in 0.00s ============================

[exited with code 4]
```

## Исправленный запуск пакета, E147 и неизменяемой проверки

```text
"code/.venv/Scripts/python.exe" -B -X utf8 -m pytest code/tests -p no:cacheprovider && "code/.venv/Scripts/python.exe" -B -X utf8 -m pytest code/experiments/E147-native-library-benchmark -p no:cacheprovider && "code/.venv/Scripts/python.exe" -B -X utf8 code/experiments/E147-native-library-benchmark/benchmark.py --verify
```

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code
configfile: pyproject.toml
collected 219 items

code\tests\test_annotate.py ..........................................   [ 19%]
code\tests\test_budget_audit.py .......                                  [ 22%]
code\tests\test_candidates.py ....                                       [ 24%]
code\tests\test_capped_fleet.py ...............                          [ 31%]
code\tests\test_confirmation_queue.py .................................. [ 46%]
.....                                                                    [ 48%]
code\tests\test_core.py ......                                           [ 51%]
code\tests\test_docs_links.py ...                                        [ 52%]
code\tests\test_joint.py ...                                             [ 54%]
code\tests\test_period.py ..........................                     [ 66%]
code\tests\test_quality.py ..............                                [ 72%]
code\tests\test_regime.py ..                                             [ 73%]
code\tests\test_river_parity.py ...................                      [ 82%]
code\tests\test_scheduled_fleet.py ...............                       [ 89%]
code\tests\test_stage1_queue.py .........                                [ 93%]
code\tests\test_validation.py ...............                            [100%]

============================ 219 passed in 13.35s =============================
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code
configfile: pyproject.toml
collected 41 items

code\experiments\E147-native-library-benchmark\test_annotations.py ...   [  7%]
code\experiments\E147-native-library-benchmark\test_benchmark.py ....... [ 24%]
........                                                                 [ 43%]
code\experiments\E147-native-library-benchmark\test_development_eligible.py . [ 46%]
.......                                                                  [ 63%]
code\experiments\E147-native-library-benchmark\test_kernels.py ......... [ 85%]
.                                                                        [ 87%]
code\experiments\E147-native-library-benchmark\test_report.py .....      [100%]

============================= 41 passed in 3.30s ==============================
Verified source/artifact hashes and deterministically recomputed 184752 result rows.

[exited with code 0]
```

## Финальные проверки после замечания Wilks

```text
"code/.venv/Scripts/python.exe" -B -X utf8 code/experiments/E147-native-library-benchmark/report.py
"code/.venv/Scripts/python.exe" -B -X utf8 -m pytest code/experiments/E147-native-library-benchmark -p no:cacheprovider
"code/.venv/Scripts/python.exe" -B -X utf8 code/tools/check_docs.py README.md docs/README.md docs/method.md docs/methodology.md docs/reports/native-score-comparison.md docs/research/real-null-qualification-2026-11-30.md docs/project/STATE.md PROJECT_PLAN.md docs/research/stage2-benchmark-plan.md experiments/README.md
uvx --offline ruff check code/tools/check_docs.py code/tests/test_docs_links.py code/experiments/E147-native-library-benchmark/development_eligible.py code/experiments/E147-native-library-benchmark/test_development_eligible.py code/experiments/E147-native-library-benchmark/report.py code/experiments/E147-native-library-benchmark/test_report.py
uvx --offline ruff format --check code/tools/check_docs.py code/tests/test_docs_links.py code/experiments/E147-native-library-benchmark/development_eligible.py code/experiments/E147-native-library-benchmark/test_development_eligible.py code/experiments/E147-native-library-benchmark/report.py code/experiments/E147-native-library-benchmark/test_report.py
```

```text
Wrote deterministic E147 report: C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code\experiments\E147-native-library-benchmark\report\REPORT.md
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Артём\Desktop\WorkSpace\University\Магистратура\1 семестр\Исследование проект\code
configfile: pyproject.toml
collected 42 items

code\experiments\E147-native-library-benchmark\test_annotations.py ...   [  7%]
code\experiments\E147-native-library-benchmark\test_benchmark.py ....... [ 23%]
........                                                                 [ 42%]
code\experiments\E147-native-library-benchmark\test_development_eligible.py . [ 45%]
.......                                                                  [ 61%]
code\experiments\E147-native-library-benchmark\test_kernels.py ......... [ 83%]
.                                                                        [ 85%]
code\experiments\E147-native-library-benchmark\test_report.py ......     [100%]

============================= 42 passed in 2.85s ==============================
Checked 721 local inline links; 0 errors. No HTTP requests.
All checks passed!
6 files already formatted

[exited with code 0]
```

## Дополнительная приёмка

- Проверка `preflight-sources.json == freeze.sources == benchmark.source_hashes()` прошла после правок. Внешний acceptance-gate компенсирует отсутствие in-code сравнения preflight/freeze в замороженной версии; computational sources не менялись.
- SHA-256 supplement-v2 JSON совпал с receipt, статус complete, coverage12/12.
- Независимый read-only reviewer выявил пустой статус Wilks; исправлен только renderer и добавлен regression test. Повторное ревью подтвердило m59/K1 reachable, m1999/K100 unreachable, одинаковые GARCH all_chunks значения в двух отчётах и корректное разделение гарантий.
- Запросы к официальным metadata Figshare заблокированы WebFetch (`Unable to verify if domain api.figshare.com is safe to fetch`); обход не выполнялся. Полевой аудит BLOCKED_BEFORE_AUDIT.
- `node` доступен, `mermaid`/`mmdc` локально не найдены. Схемы Mermaid не рендерились; инструмент не устанавливался.
- Промежуточный report-test выявил обработку пустого STOP config (`KeyError: banks`); исправлено до генерации отчёта. Ruff format сначала нашёл один неформатированный новый test_report.py; финальная проверка чистая.
- Ранее объединённая коллекция пакетных/экспериментальных тестов выявляла изменение NUMBA_NUM_THREADS историческими тестами; финальные suites запускаются в отдельных процессах.
- Никаких commit/push, изменений окружений, основного пакета, старых исходных результатов и новых больших прогонов.
