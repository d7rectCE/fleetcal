# E01P — итоговая подготовка после изменения условия бюджета

16.11.2026. Подготовка: task `task_ebeb10a5dd8a`, dispatch `ctx_c42a0ceb4a22`.
Документальное восстановление UTF-8: task `task_7de867c4fa1c`, dispatch `ctx_3fc2cb08a67a`.

**Подготовка завершена; FULL RUN НЕ ЗАПУЩЕН.** Следующие условия запуска — отдельное независимое
prelaunch review реализации и последующее разрешение координатора на точный manifest.
Собственные проверки не являются независимой приёмкой. Внешний reviewer принял E–H только
как диагностику, не как универсальный калибратор или закрытый этап 1.

## Происхождение восстановленного документа

Предыдущая запись этого отчёта через PowerShell pipe повредила кириллицу, заменив её ASCII
вопросительными знаками; параметр Python `-X utf8` не исправлял уже повреждённый входной поток.
Это ошибка записи автора отчёта, не отображения терминала. Повреждённый оригинал сохранён
побайтно в [revisions/encoding-repair-2026-11-16/PREFLIGHT_REPORT.md](revisions/encoding-repair-2026-11-16/PREFLIGHT_REPORT.md):
SHA256 `8e51b7290bec194baa81dd2ab9ad294cfd106882a8d265bc02abeffcded03cd5`, 3796 ASCII question marks.
Это восстановление содержания по исходному тексту подготовки и сохранившимся артефактам,
а не обратимое декодирование утраченных символов. Документ записан Unicode-aware `apply_patch`.
Архив исходного состояния и SHA — [before.json](revisions/encoding-repair-2026-11-16/before.json),
результат проверки — [validation.json](revisions/encoding-repair-2026-11-16/validation.json).
Числа, код, протокол, manifest, source snapshot и пилот этой правкой не изменяются.

## 1. Изменение условий и научные критерии

Пользователь: **«Лимит не обязательно 8 часов, можно и больше»**.
Датированные дополнения находятся в [brief](../../../docs/project/briefs/2026-11-16-E01P-preparation.md)
и [протоколе](../../E01P-latent-calibration/README.md); решение —
[budget_decision.md](../budget_decision.md). Снят pass/fail по прогнозу ≤8ч из допуска runner
и будущего кода выхода пилота. Реального 8h deadline раньше не было; он не объявляется
исправленным, terminate по 8ч не добавляется. Бюджетное замечание разрешено изменением условий
пользователя. Исторический brief сохраняет прежний текст с явным датированным дополнением.

H_P1/H_P2 неизменны: CUSUM .25, latent_margin2, q=.005; для КАЖДОГО из t3 AR1(.6) и
ARMA(.6,.4) null N10000 требует CP97.5% upper≤.005 (count≤36), power×1.5 при tau72 и N1000
требует CP97.5% lower≥.5 (count≥532). Успех мощности — первая тревога ≥72 и <720; ранняя
тревога не успех. Оба семейства должны пройти. Покрытие 95% относится к двум ячейкам внутри
каждого семейства, не ко всем четырём интервалам одновременно.
q=.05, scale1.25 и mean168 вторичны; q=.0005 не проверяется. Нет заявлений об all-CDF,
общем mixed-null парке или универсальной гарантии. Signed ref даёт дополнительную информацию
относительно только absolute ref. Сравнения мощности при разных фактических уровнях описательные.
Основная мера — E[V]; для однородного null-парка K10 следствие равно 10×falseRate, не FWER.

## 2. Сохранившийся план и стоимость

R24000, n2000/H720/B4000, 2 DGP, 2 когорты, 2400 chunks по 10, 24000 уникальных bootstrap seeds.
План — 3 worker-процесса, предел — 3; численные thread pools — 1; atomic checkpoint и валидация
resume сохранены. Engine, summary, frozen kernels и все поля manifest кроме файлов и политики
времени совпали побайтно либо структурно. Diff изменения pinned sources при бюджетной ревизии —
[budget_revision_sources.diff](budget_revision_sources.diff).

Пилот **не повторялся**. Для изменения бюджета и восстановления документа smoke/симуляции
**не запускались**. [pilot.json](pilot.json) и [pilot_execution.json](pilot_execution.json)
сохранены побайтно: 6 full-size повторов, 3 на DGP, 3 процесса одновременно, exit0, 7.50с
с запуском процессов и прогретым JIT-кэшем. Это не cold-cache benchmark. На наблюдение —
два fit/bootstrap; margin2 повторно использует latent p.

| DGP | Время полного повтора, с, для scale1 /1.25 /1.5 |
|---|---|
| AR1 | 2.041741 /2.087742 /2.099936 |
| ARMA | 2.151056 /2.103724 /2.050824 |

Прогноз при 3 workers: **4.642600962974097ч** центрально, около 13.928 worker-hours;
**5.717988933390006ч** с инженерным запасом. Формула:
`1.20*sum_DGP(12000*max(three full-size repeat times))/3+180 seconds`.
Это прогнозный ориентир из малой выборки, не гарантированная верхняя граница: возможен
более долгий прогон, в том числе более 8ч. При меньшем числе workers время возрастёт.
Научный вердикт от времени не зависит. Историческое `pilot.json.budget_pass=true` сохранено,
но больше не действует; runner проверяет завершённость пилота и совпадение compute hashes.
SHA256 неизменного pilot.json:
`30c82dace1ebf38ec54c8840ec19bf798a1a8528573f9f0c910f71902bfe2d37`.

## 3. Проверки и их объём

При бюджетной ревизии: **16 passed /23 deselected**, 1.57с, exit0; только функции допуска
с искусственными файлами approval/pilot. Проверены прогнозы 9/24ч для 1/2/3 workers с
устаревшим false либо отсутствующим budget_pass, отказ при отсутствии approval, workers4,
несовпадении approval digest, незавершённом пилоте и изменённых compute hashes.
Нет вызова `run`, вычисления траекторий или bootstrap. Логи:
[budget_gate_tests.stdout.log](budget_gate_tests.stdout.log),
[budget_gate_tests_execution.json](budget_gate_tests_execution.json).

Ruff format/check четырёх изменённых Python-файлов: exit0,
[budget_revision_lint.json](budget_revision_lint.json). Неиспользуемый noqa в техническом
верификаторе обнаружен и удалён до финальной проверки. Машинная сверка бюджетной ревизии:
exit0, [budget_revision_checks.json](budget_revision_checks.json); 186 защищённых файлов
неизменны, архив/manifest актуальны, численные исходники и план совпадают, evaluation
results/approval/status отсутствуют. Защищены прежние 181 файл, engine/summary P,
pilot/evidence и внешний SCIENTIFIC_REVIEW E–H. Старые raw не были целью записи;
E–H auditor повторно не запускался.

Предыдущая подготовка остаётся источником численных тестов: первый полный suite дал
55 passed /3 failed (все 34 старых теста прошли); после исправления Windows Numba cache
и теста недостижимого cutoff адресно 24 passed; после усиления payload-инвариантов —
25 passed; smoke12/12, повторная read-only валидация12/12. Ошибки не скрыты; логи и
объяснение сохранены в [предыдущем отчёте](revisions/before-budget-amendment-2026-11-16/PREFLIGHT_REPORT.md).
Численное ядро неизменно, поэтому эти проверки и пилот не повторялись при бюджетной ревизии.
При текущем документальном восстановлении тесты тоже не перезапускались.
Отдельное независимое prelaunch review всей реализации остаётся необходимым.

Команды бюджетной ревизии из `code/`, приведены для воспроизводимости, не запускались заново
при восстановлении этого документа:

```powershell
.venv/Scripts/python.exe -B -X utf8 -m pytest tests/test_confirmation_queue.py -q -p no:cacheprovider -k "launch_gate or no_full_launch_without_later_approval" --basetemp experiments/confirmation_queue/preflight/budget_gate_test_tmp
.venv/Scripts/python.exe -B -X utf8 experiments/confirmation_queue/confirmation_runner.py --prepare
.venv/Scripts/python.exe -B -X utf8 experiments/confirmation_queue/preflight/verify_budget_revision.py
uvx --offline ruff format --check --no-cache experiments/confirmation_queue/confirmation_runner.py experiments/confirmation_queue/preflight.py experiments/confirmation_queue/preflight/verify_budget_revision.py tests/test_confirmation_queue.py
uvx --offline ruff check --no-cache experiments/confirmation_queue/confirmation_runner.py experiments/confirmation_queue/preflight.py experiments/confirmation_queue/preflight/verify_budget_revision.py tests/test_confirmation_queue.py
```

## 4. Фиксация и изменённые файлы

Canonical manifest digest:
`01b5701ddc2b66c00016bd0691fda17370f5b95464ad228a86a92180294076eb`.
SHA256 source_snapshot.zip:
`8f7f63bf198a8945f8b3195c5a624250e1d1fd5854af0538032dd738d29cc2bd`.
[preparation.json](../preparation.json): `prepared_not_launched`, independent review pending.
До бюджетной замены старые manifest/zip/preparation/report сохранены в
[before-budget-amendment-2026-11-16](revisions/before-budget-amendment-2026-11-16/), архивные
хэши сверены. Новый snapshot связывает brief и budget_decision; старые E–H не меняются.

Pinned sources, изменённые при бюджетной ревизии: brief с дополнением; E01P/README;
confirmation_queue/README, budget_decision.md, confirmation_runner.py, preflight.py;
tests/test_confirmation_queue.py. В preflight добавлены gate-логи, верификатор,
hash-checks/diff и архив прежней подготовки; обновлены отчёт и дополнение SELF_REVIEW.
Тогда же заменены manifest/source_snapshot/preparation только новой очереди.
Текущая правка касается исключительно документов в preflight: этот отчёт,
повреждённое дополнение SELF_REVIEW, архив повреждений и свидетельства восстановления.
Код, manifest, архив исходников, пилот, протокол, числа и окружение сейчас не изменяются.
Коммитов/push нет.

[stage1-gap-audit-2026-11-16.md](../../../docs/project/stage1-gap-audit-2026-11-16.md)
создан при предыдущей подготовке и здесь не переписывается. Вывод о незакрытом этапе1
сохраняется; внешний E–H review принимает лишь диагностику. Для этапа1 остаются
reconciliation E01A/исторических утверждений, согласованные методика/обзор/отчёт и
подтверждение ментора. E01P не становится обязательным условием закрытия этапа1.

## 5. Остаточные блокеры и будущая команда

Технического бюджетного блокера по новым условиям нет. Полный запуск **запрещён** до
отдельного независимого prelaunch review реализации и последующего разрешения координатора
на точный digest. Неопределённость фактической длительности и научного исхода остаётся;
результатов E01P нет. Параллельное read-only review не объявляется завершённым этим отчётом;
дальнейшая техническая работа ожидает его результата.

Будущая команда из `code/`, **НЕ ИСПОЛНЯЛАСЬ**:

```powershell
.venv/Scripts/python.exe -B -X utf8 experiments/confirmation_queue/confirmation_runner.py --run --workers 3 --approval-file experiments/confirmation_queue/full_launch_approval.json
```

Approval file не создан. Он потребует `authorized=true`, ссылку на последующее разрешение
координатора и точный manifest. Изменение закреплённых исходников после review потребует
новой проверки snapshot/допуска; документальное восстановление не даёт разрешения на full run.
