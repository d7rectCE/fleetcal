# Финальная проверка закрытия без новых данных

01.12.2026. Координатор выполнил команды ниже из корня университетского рабочего пространства. Это итоговая регрессия после независимой приёмки, не новая симуляция и не повтор измерения времени. Все команды завершились с кодом 0. [Общий итог](no-new-data-closure.md) · [Независимая приёмка](no-new-data-review.md).

## 1. Регрессия в отдельных процессах

Git Bash, существующее окружение. `NUMBA_NUM_THREADS=1` передаётся только процессам тестов; зависимости и окружение не синхронизировались. Наборы запускаются отдельно из-за исторической конфигурации Numba.

```bash
NUMBA_NUM_THREADS=1 code/.venv/Scripts/python.exe -B -X utf8 -m pytest code/tests -p no:cacheprovider -q
NUMBA_NUM_THREADS=1 code/.venv/Scripts/python.exe -B -X utf8 -m pytest code/experiments/E147-native-library-benchmark -p no:cacheprovider -q
NUMBA_NUM_THREADS=1 code/.venv/Scripts/python.exe -B -X utf8 -m pytest code/experiments/E148-h720-native-score -p no:cacheprovider -q
```

```text
222 passed in 14.89s
56 passed in 2.88s
4 passed in 1.18s
```

В 56 тестов E147 сейчас входят 42 прежних, 11 utility и 3 вложенных cost-теста. Это текущая коллекция, не исправление исторических фактических запусков 42/51/53. Новые 3 теста контракта входят в 222 пакетных.

## 2. Проверка сохранённых артефактов без новых запусков

```bash
code/.venv/Scripts/python.exe -B -X utf8 code/experiments/E147-native-library-benchmark/benchmark.py --verify
code/.venv/Scripts/python.exe -B -X utf8 code/experiments/E147-native-library-benchmark/utility_report.py --verify
code/.venv/Scripts/python.exe -B -X utf8 code/experiments/E147-native-library-benchmark/utility-cost/benchmark_cost.py --verify
code/.venv/Scripts/python.exe -B -X utf8 code/experiments/E148-h720-native-score/run.py --verify
```

```text
Verified source/artifact hashes and deterministically recomputed 184752 result rows.
verified 4 files; 18432 aligned groups; 36 panel rows
identical rank/threshold decisions at 552960000 stored looks
verified fixture, saved timing summaries and report without retiming
Verified frozen sources, artifact digests and all same-score decisions from stored scores; no simulation.
```

552 960 000 — число проверенных сохранённых позиций просмотра, не число независимых статистических повторов. Повторные банки и альтернативы используют общие пути; их нельзя объединять как независимый audit.

## 3. Статический анализ и формат

```bash
uvx --offline ruff check code/tests/test_native_score_contract.py code/experiments/E147-native-library-benchmark/utility_report.py code/experiments/E147-native-library-benchmark/test_utility_report.py code/experiments/E147-native-library-benchmark/utility-cost/benchmark_cost.py code/experiments/E147-native-library-benchmark/utility-cost/test_benchmark_cost.py code/experiments/E148-h720-native-score/*.py
uvx --offline ruff format --check code/tests/test_native_score_contract.py code/experiments/E147-native-library-benchmark/utility_report.py code/experiments/E147-native-library-benchmark/test_utility_report.py code/experiments/E147-native-library-benchmark/utility-cost/benchmark_cost.py code/experiments/E147-native-library-benchmark/utility-cost/test_benchmark_cost.py code/experiments/E148-h720-native-score/*.py
```

```text
All checks passed!
9 files already formatted
```

`git -C code diff --check` — код 0, вывода нет. В `fleetcal/`, `pyproject.toml`, `uv.lock` и `.gitignore` нет правок этого поручения.

## 4. Документация

Финальная активная навигация проверяется локальным `code/tools/check_docs.py`: README, оба PROJECT_PLAN, docs/README, method/methodology, STATE, сравнительный и сводный отчёты, приёмка/команды, доказательство/команды, experiments/README, utility/cost/E148 отчёты и их журналы. HTTP-запросы не выполняются. Визуальный MathJax/Mermaid-рендер в эту проверку не входит.

История неуспешной технической попытки E148 с Numba и её устранение сохранены в журнале E148; она не скрывается итоговыми успешными тестами. Основной статистический confirm и инженерный timing не повторялись.

Коммит и push по этому поручению не выполнялись.

Фактический итог проверки перечисленной активной навигации после добавления этого журнала:

```text
Checked 1007 local inline links; 0 errors. No HTTP requests.
```

## 5. Подготовка публикации по последующему запросу

При подготовке commit/push обнаружено, что прежнее `* text=auto` нормализует CRLF и делает часть SHA-256 в Git отличной от проверенной рабочей копии. Добавлены точечные `-text` атрибуты для E147/E148, пакета и файлов зависимостей, входящих в заморозку. Повторное индексирование сохранило исходные байты; 63 ранее отслеживаемых файла отличаются от прошлого Git-снимка только переводами строк, без изменения текста, кода или чисел. Замороженные хеши не переписывались.

Проверено: все замороженные source-хеши E147 и E148 совпадают с индексом Git; все 130 индексированных файлов E147/E148 побайтово совпадают с проверенной рабочей копией. Проверка staged diff с `cr-at-eol` прошла: сохранённый CRLF не трактуется как новый пробельный дефект. Обычный `diff --check` без этой опции сообщал о CR в концах сохранённых строк. Это изменение упаковки для воспроизводимости, не повтор экспериментов и не правка алгоритма.
