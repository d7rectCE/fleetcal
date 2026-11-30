# E01P: восстановление просмотра progress.log, 16.11.2026

**PASS для append-only viewer; расчёт НЕ ВОЗОБНОВЛЁН (NOT RESUMED).**
Task `task_65e6def8884f`, dispatch `ctx_9021bdcba5ba`.
Основание изменения варианта — сообщение координатора `msg_9908119a4832`: читать только
progress.log и статический receipt, не менять frozen runner. Независимая научная приёмка не заявляется.

## Что установлено и что остаётся предположением

Сохранённый status сообщает `failed`,458/2400,19:16:10+0500, PID68036: WinError5 в
`os.replace(status.68036.tmp,status.json)` после записи очередного checkpoint.
Старый viewer использовал Get-Content для status каждые2сек. Конфликт открытого reader с заменой
файла воспроизведён на scratch; исторически именно этот viewer причиной traceback не доказан.
Из этого сбоя не следует необходимость повышать права, менять ACL или отключать AV.

**Первоначальная попытка FileShare.ReadWrite|Delete не прошла обязательный положительный контроль.**
При удерживаемом handle отдельный Python os.replace дал WinError5 и с Read-only share, и с
ReadWrite|Delete. Отказ сохранён в [failed-sharedelete-attempt/FAILED.json](failed-sharedelete-attempt/FAILED.json)
вместе с кодом той попытки. Это FAILED, не успешный тест и не скрытая повторная попытка.
Дополнительный [native_api_probe.json](native_api_probe.json): на этой машине closed MoveFileExW
проходит; held-share7 MoveFileExW с заменой отказывает; ReplaceFileW и DeleteFileW с тем же share7
проходят. Последние API не подменяют проверку frozen os.replace и не были внесены в runner.

После этого координатор выбрал внешний reader append-only лога. Production viewer **не открывает
atomic status**, не содержит обращения/fallback к нему и не запускает вычисления. Frozen runner
дописывает JSON-line в progress.log после успешной записи status; viewer показывает последнюю
полную запись при старте, затем новые полные записи. Незавершённые bytes, включая половину
UTF-8 символа, сохраняются до newline и до этого не декодируются/не разбираются как JSON.
Файлы открываются с явным ReadWrite|Delete sharing и закрываются в finally.

Viewer показывает время обновления, счётчик, процент, workers, elapsed с предупреждением о downtime.
ETA приблизительная, по новым частям за текущий сеанс viewer; прежний downtime в скорость не входит.
Failed/summary_failed/complete завершают только viewer. CMD не управляет независимым runner:
в нём только вызов PowerShell viewer, без запуска/остановки расчёта. Реальное окно журнала не открывалось.

## Checkpoints и неизменность

[checkpoint_validation.json](checkpoint_validation.json): **458/458 valid,4580 повторов**,10на часть;
план2400, оставшиеся1942 ожидают расчёта. Незарегистрированных файлов и ошибок payload нет.
Все2400 задач сопоставлены точным путям в [task_map.json](task_map.json); SHA всех458 файлов —
[checkpoint_hashes.json](checkpoint_hashes.json). Использован frozen `valid_result`:
metadata/shapes/finite/ranges/p-grid/counts/hits/cutoffs/margin/tau/fits/seeds/timings.
Численные функции не вызывались; полный payload-аудит выполнен один раз.

Начальные хэши и архивирование — [before.json](before.json). В `evidence/` побайтно сохранены
failed status, progress.log, оба launch receipt с stdout/stderr (включая первый неудачный запуск),
старые watch.ps1/watch.cmd; для каждого записаны SHA/bytes/исходный mtime UTC.
[process_snapshot.json](process_snapshot.json): runner68036 и его дети отсутствуют; прежние
cmd78532/conhost45156 только наблюдались, не останавливались.

[final_integrity.json](final_integrity.json), проверка19:29:13+05:00: **все458 raw неизменны**, новых0;
18 pinned sources, source archive, manifest, approval, live status и progress.log совпадают с началом.
Это состояние на время проверки, не обещание отсутствия будущих изменений после разрешённого resume.

| Артефакт | Неизменный SHA256/digest |
|---|---|
| Canonical manifest | `01b5701ddc2b66c00016bd0691fda17370f5b95464ad228a86a92180294076eb` |
| manifest.json, bytes | `89c21d1ec83b9032dcf9a44ae4b24b4c594a7df879e50d2590e757c7f6d4bebd` |
| source_snapshot.zip | `8f7f63bf198a8945f8b3195c5a624250e1d1fd5854af0538032dd738d29cc2bd` |
| approval.json | `059da37fb5fa4feac0730ec5df1bd60e04ba71b55e666c4d2846a025371c2981` |

## Проверки нового варианта

[log_viewer_validation.json](log_viewer_validation.json): отдельный writer выполнил **221** замену
scratch status точным write/os.replace способом runner и221 append JSON-lines, writer exit0,
WinError0. Параллельно работал настоящий новый watch.ps1 в скрытом тестовом процессе с путями
только к scratch. Viewer exit0,222 показанные записи: исходная0 и все обновления1–221;
финальные status/log/display counts=221. Ошибок JSON/Unicode нет.

Ввод первой записи был остановлен дважды: внутри двухбайтового UTF-8 символа и после полного JSON
без newline. Viewer не выводил её преждевременно и не выдавал warning; после newline текст
восстановился точно. Старая история не печаталась. Проверены `-Once` на computing/failed/complete,
завершение на complete, грубая ETA; после Dispose scratch-файл удалён без блокировки.
Выводы: `log_viewer.*.log`, `log_writer.*.log`, `once_*.stdout.log`.

[viewer_syntax.json](viewer_syntax.json): PowerShell AST без синтаксических ошибок и команд
процессного управления/legacy Get-Content. CMD остался побайтно прежним ASCII, путь
`"%~dp0watch.ps1"` правильно заключён в кавычки. Static checks подтверждают отсутствие
production atomic-status read и вычислительного autorun. Они не заменяют статистическую приёмку.
[lint_execution.json](lint_execution.json): Ruff format/check exit0 после исправления локальных
замечаний к новым техническим скриптам.

Выполненные команды из `code/` (первичные evidence/scratch намеренно защищены от перезаписи):

```powershell
.venv/Scripts/python.exe -B -X utf8 experiments/confirmation_recovery/2026-11-16-status-sharing/audit_checkpoints.py begin
powershell.exe -NoProfile -ExecutionPolicy Bypass -File experiments/confirmation_recovery/2026-11-16-status-sharing/test_sharing.ps1
# Предыдущая команда exit1: FAILED held-status ShareDelete control, сохранён отдельно.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File experiments/confirmation_recovery/2026-11-16-status-sharing/viewer_syntax.ps1
.venv/Scripts/python.exe -B -X utf8 experiments/confirmation_recovery/2026-11-16-status-sharing/test_log_viewer.py
.venv/Scripts/python.exe -B -X utf8 experiments/confirmation_recovery/2026-11-16-status-sharing/audit_checkpoints.py end
```

Остальные команды exit0. Сводный машиночитаемый результат — [validation.json](validation.json).

## Изменённые файлы и следующий шаг

В confirmation_viewer изменён `watch.ps1`, добавлены `shared_read.ps1` и `progress_reader.ps1`;
watch.cmd неизменен. [viewer.diff](viewer.diff) содержит полный diff. Все helpers, тесты,
scratch и свидетельства находятся только в этой новой recovery-папке. Frozen runner/engine/
summary/protocol/manifest/approval/package/venv/raw и права доступа не менялись; repinning нет.

После проверки отчёта требуется разрешение координатора на **одно** продолжение, команда из code/:

```powershell
.venv/Scripts/python.exe -B -X utf8 experiments/confirmation_queue/confirmation_runner.py --run --workers 3 --approval-file experiments/confirmation_queue/approval.json
```

**Команда не исполнялась.** Frozen runner повторно проверит существующие части и пропустит валидные458.
Реальный viewer следует открыть только после подтверждения новой полной `computing` записи:
до resume последняя запись остаётся failed, поэтому viewer корректно её покажет и завершится.
Оставшаяся историческая неопределённость — какой handle вызвал исходный отказ; новый PASS относится
только к варианту без чтения atomic status. Автоматического resume или автоматической приёмки нет.
