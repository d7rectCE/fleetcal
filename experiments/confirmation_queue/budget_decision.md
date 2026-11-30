# E01P: решение об условии длительности,16.11.2026

Пользователь: **«Лимит не обязательно 8 часов, можно и больше»**.
Цитата передана координатором в task `task_ebeb10a5dd8a`, dispatch `ctx_c42a0ceb4a22`.
Это явное изменение условий после замечания независимого reviewer об отсутствии исполнимого
deadline. Прежний прогнозный gate≤8ч не обеспечивал фактического завершения за8ч. Мы отменяем
это условие; не заявляем, что исправили runtime deadline, и не добавляем terminate по8часам.

## Действующие условия

- Длительность — инженерный прогноз, без hard deadline, pass/fail или научной приёмки по8ч.
- План3 workers, предел3; BLAS/OpenMP/Numba thread1, atomic checkpoint/resume сохраняются.
- R=24000, B=4000, n2000/H720, seed plan, DGP и H_P1/H_P2 не меняются. В частности CP97.5%
  upper≤.005 для каждого null DGP и lower≥.5 для каждого power×1.5 DGP остаются прежними.
- Завершённость пилота и совпадение compute hashes остаются техническими условиями допуска.
  Исторический `budget_pass` и прогноз>8ч допуска больше не определяют; число workers1..3 допустимо,
  но оценка5.718ч относится именно к3workers. При меньшем параллелизме время возрастёт.
- Отдельные технические timeouts preflight/tests/smoke и pilot≤20мин сохраняются.
- Полный запуск запрещён до отдельного независимого prelaunch review реализации и последующего
  разрешения координатора на точный новый manifest. Ни approval file, ни evaluation raw не создаются.

## Прежний пилот и границы оценки

[pilot.json](preflight/pilot.json) и [pilot_execution.json](preflight/pilot_execution.json) сохраняются
побайтно. Шесть full-size повторов,3на DGP,3процесса одновременно, thread1; exit0,7.50с с запуском
и прогретым JIT-кэшем. Центральный прогноз **4.642600962974097ч**, инженерный прогноз с запасом
**5.717988933390006ч**: `1.20*sum_DGP(12000*max_of_three_repeat_seconds)/3+180 seconds`.
Это малая выборка времени, не upper confidence bound и не гарантия: фактический прогон может
продлиться дольше, включая более8ч. Центральная оценка работы — около13.928 worker-hours.
Сохранённое `budget_pass=true` относится только к прежнему правилу и теперь не действует.

Новых симуляций или повторного пилота для этого изменения нет. `confirmation_engine.py`, frozen
kernel/dependencies и `confirmation_summary.py` не изменяются; tasks/acceptance/seed plan сверяются
с предшествующим manifest. Изменения runner касаются источников pinning и допуска, preflight —
метаданных политики и кода выхода по времени, tests — синтетических файлов допуска без вычислений.
Поэтому численная работа и измеренные времена прежнего пилота применимы к новому плану.

Предыдущие manifest/source snapshot/preparation/report сохранены в
[before-budget-amendment-2026-11-16](preflight/revisions/before-budget-amendment-2026-11-16/).
Предыдущий canonical manifest digest:
`24d5acd5742ea2349bbcc49712b04d0c823e461d8da952ca55fec7215f994e61`;
SHA256 архива `3fe96e074ead55ff0350ac64c75b1cb1789763fe4354d587effd369c32e1a32e`.
Текущий digest/архив и машинная проверка неизменности — в
[budget_revision_checks.json](preflight/budget_revision_checks.json), итоговый
[PREFLIGHT_REPORT.md](preflight/PREFLIGHT_REPORT.md). Старый E–H review не редактируется:
его бюджетное замечание разрешено изменением условий пользователя, а не переписыванием истории.
