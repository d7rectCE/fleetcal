# E148 — выполненные команды

Команды от корня проекта. Подтверждающий расчёт выполнен один раз; режим `--verify` не генерирует новые данные.

```powershell
code/experiments/E05-fleet-policies/.venv/Scripts/python.exe -B -X utf8 code/experiments/E148-h720-native-score/parity.py
code/.venv/Scripts/python.exe -B -X utf8 code/experiments/E148-h720-native-score/run.py --smoke
code/.venv/Scripts/python.exe -B -X utf8 code/experiments/E148-h720-native-score/run.py --freeze
code/.venv/Scripts/python.exe -B -X utf8 code/experiments/E148-h720-native-score/run.py --confirm
code/.venv/Scripts/python.exe -B -X utf8 code/experiments/E148-h720-native-score/run.py --verify
```

- [Parity stdout](../api-parity.log): совпали MAE, верхняя граница и флаги; 86 fit-чанков и 30 тестовых.
- [Smoke](../technical-smoke.json): 32 повтора, 0,1131 с, прогноз 60,09 с; частоты не выводились и не сохранялись. [Freeze](../freeze.json): зафиксировано допустимое число ≤65/16000.
- [Confirm](../confirm.log), [stdout аудита](../results/stdout.log), [status](../results/status.json): код 0, обе когорты завершены, 62,07 с под watchdog. [Verify](../verify.log): код 0, хеши совпали, решения и сводки пересчитаны из сохранённых скоров.

## Тесты и исправление запуска Numba

Первый пакетный запуск (`code/.venv/Scripts/python.exe -B -X utf8 -m pytest -p no:cacheprovider --basetemp code/experiments/E148-h720-native-score/tmp/package-tests code/tests`) без заранее выставленного `NUMBA_NUM_THREADS` завершился с `201 passed, 13 failed, 8 errors`. Исторические тесты пытались менять число потоков после инициализации Numba: `RuntimeError: Cannot set NUMBA_NUM_THREADS to a different value once the threads have been launched (currently have 1, trying to set 32)`. Исправление — выставить `NUMBA_NUM_THREADS=1` до запуска Python в текущем сеансе; пакет и окружение не менялись.

```powershell
$env:NUMBA_NUM_THREADS = '1'
$env:NUMBA_CACHE_DIR = Join-Path (Resolve-Path -LiteralPath 'code/experiments/E148-h720-native-score') 'tmp/numba'
code/.venv/Scripts/python.exe -B -X utf8 -m pytest -p no:cacheprovider code/experiments/E148-h720-native-score
code/.venv/Scripts/python.exe -B -X utf8 -m pytest -p no:cacheprovider --tb=short --basetemp code/experiments/E148-h720-native-score/tmp/package-tests-thread1 code/tests
```

[Журнал](../tests.log): отдельные процессы, **4** и **222** теста прошли. Для четырёх файлов E148 (`kernel.py`, `parity.py`, `run.py`, `test_e148.py`) локальный кешированный Ruff 0.17.6 выполнил `format --check --no-cache` и `check --no-cache`: `4 files already formatted`, `All checks passed!`.
