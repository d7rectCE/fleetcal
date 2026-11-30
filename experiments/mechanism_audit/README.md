# Технический аудит E01E–H, 16.11.2026

**Техническая проверка данных и числового экспорта пройдена, exit 0.**
9000/9000 NPZ, 69000 повторов, 18 конфигураций; 16/16 исходных CSV/JSON/Markdown воспроизведены побайтово.
Это не независимая научная приёмка выводов и не закрытие этапа 1.
Исходный статус `summary_failed` сохранён: график H не восстановлен, причина доказана численно.
Новые симуляции не запускались.

- [TECHNICAL_REPORT.md](TECHNICAL_REPORT.md) — восемь основных фактов, границы проверки и точные ключи.
- [validation.json](validation.json) — проверенные версии, SHA256 всех raw и защищённых файлов, совпадение сводок.
- [evidence.csv](evidence.csv) — 364 строки: конфигурация, смысл условий, null/power по конкретному плечу, N, q, count/rate/CI.
- [paired_evidence.csv](paired_evidence.csv) — 212 парных строк, в том числе потери H и числа тревог обоих плеч.
- [g_discreteness.csv](g_discreteness.csv) — ties, решётки, минимальные p и длительность G.
- [timing.json](timing.json), [timing_by_config.csv](timing_by_config.csv) — длительность из журналов и raw, без новых запусков.
- [plot_roundoff.json](plot_roundoff.json) — доказательство причины сбоя графика и безопасной длины errorbar.
- [staging/](staging/) — восстановленные числовые отчёты всех E–H.
- [export_numeric.diff](export_numeric.diff) — полный diff относительно закреплённого экспортёра: исключён только блок графиков.
- [process_snapshot.json](process_snapshot.json), [original_status.json](original_status.json) — свидетельства завершения расчёта.
- [REVIEW.md](REVIEW.md) — замечания по skill project-reviewer и предел независимости проверки.

Из корня `code/`, существующее окружение, без установки зависимостей:

```powershell
# Только аудит. Вызовы run_task/worker/main очереди отсутствуют.
powershell -NoProfile -File experiments/mechanism_audit/run_audit.ps1
# 0 сохраняется в exit_code.txt; любой ненулевой код — неуспешная техническая приёмка.
.venv/Scripts/python.exe -B -X utf8 experiments/mechanism_audit/test_audit.py
uvx --offline ruff format --no-cache experiments/mechanism_audit/validate_completed.py experiments/mechanism_audit/test_audit.py experiments/mechanism_audit/export_numeric.py
uvx --offline ruff check --no-cache experiments/mechanism_audit/validate_completed.py experiments/mechanism_audit/test_audit.py experiments/mechanism_audit/export_numeric.py
```

Для фоновой проверки запускать `run_audit.ps1` через PowerShell `Start-Process -WindowStyle Hidden`
с перенаправлением stdout/stderr внутрь этой папки. Скрипт завершится сам и сохранит код выхода;
это аудитор, не очередной расчёт. Скрипт требует отсутствия других Python-процессов, чтобы не
выдать неподтверждённое заключение об остановке workers. Собственная пара Windows venv launcher /
base interpreter распознаётся по PID родителя и команде аудитора.

Числовой экспорт сохраняет исходные Markdown без правок, включая ссылки на `rates.png`.
Графиков в staging нет намеренно; эти ссылки не означают наличие восстановленного PNG.
`export_numeric.py` создаётся воспроизводимо из закреплённого `mechanism_summary.py`, затем
вызывается с `HERE`, перенаправленным в staging; raw читаются по исходным путям.

Первая попытка остановилась до чтения raw из-за ошибочного распознавания собственного venv launcher
как чужого Python: [attempt1_failed.json](attempt1_failed.json), [attempt1_processes.json](attempt1_processes.json).
После исправления только аудиторской проверки финальный полный запуск завершился с кодом 0.
Начальный вызов Ruff создал один собственный cache-файл вне аудиторской папки; проверено, что он
содержит только пути двух новых аудиторских файлов, и он перемещён сюда как `ruff_initial_cache.bin`.
Последующие вызовы используют `--no-cache`. Пользовательские исходники, raw, окружение и закреплённые
отчёты не менялись; хэши защищённых артефактов повторно проверены в конце.
