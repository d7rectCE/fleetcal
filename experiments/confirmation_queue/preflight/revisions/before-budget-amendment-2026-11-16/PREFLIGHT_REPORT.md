# E01P: подготовка завершена, FULL RUN NOT STARTED

16.11.2026. Код/протокол, адресные тесты, smoke, пилот стоимости и новый gap-аудит готовы для
независимого prelaunch review. Научный вердикт E–H или E01P не объявляется. Работники-агенты не
создавались; пилот использовал три вычислительных процесса в пределах задания. Изменялись только
разрешённые новые файлы; старые исходники, результаты, протоколы, audits и документы не редактировались.

## 1. Протокол и реализация

[E01P README](../../E01P-latent-calibration/README.md) задаёт H_P1/H_P2 без изменения brief:
absolute loss, n2000/H720/B4000, t3 AR1(.6) и t3 ARMA(.6,.4), null10000/DGP,
power1000/DGP/scale1.25 или1.5, onset72, две когорты. Всего24000 независимых периодов,
12 seed-конфигураций и2400 частей по10.

H_P1: margin2 CUSUM q=.005, upper CP97.5≤.005 в каждом DGP — count≤36/10000.
H_P2: тот же arm/detector/q, FIRST alarm≥72 при ×1.5, lower CP97.5≥.5 в каждом DGP —
count≥532/1000. Две ячейки дают joint95 внутри каждого семейства; все четыре CI не объявляются
одновременно95-процентными. q=.05, baseline mean168, plain latent/direct и ×1.25 — secondary.
Выбор margin2 основан на истории F; held-out seeds новые. Пилотные outcomes не сохранялись/не
использовались для выбора коэффициента, B, seed или статистического критерия.

Реализация: [confirmation_engine.py](../confirmation_engine.py), [confirmation_runner.py](../confirmation_runner.py),
[confirmation_summary.py](../confirmation_summary.py), [preflight.py](../preflight.py).
Direct/latent проходят ровно два fit/bootstrap, margin выводится из того же latent p.
Unit test подтвердил побайтовое равенство малых bootstrap maxima с frozen calibrate/boot E01F
при одинаковых данных/seeds. ARMA нормируется известной population variance2.5625, а не выборкой
ref+monitor; состояние непрерывно через границу. Fit/нормировка не видят monitor.

Сохраняются maxima, p/exceedance counts, cutoffs и first hits, fit diagnostics, seeds и времена;
проверяется их внутренняя согласованность. Raw trajectories/полные bootstrap maxima не сохраняются.
Задержки — условно среди обнаруженных, ранние тревоги отдельно, повторных тревог в периоде нет.
Параметры алгоритма не дают гарантии валидности p; это предмет будущего опыта, не технического теста.

## 2. Проверки с точными исходами

| Проверка | Исход | Свидетельство |
|---|---|---|
| Полный текущий suite, один запуск | 55 passed / 3 failed; все34 старых tests прошли | tests.stdout.log, tests_execution.json: exit1, 16.66с pytest |
| Исправление новых тестов/Windows cache | Extended-length Numba cache path; конечные observed scores для недостижимого cutoff; критерии не менялись | tests.stdout.log содержит исходные traceback; протокол unchanged по гипотезам |
| Адресные после исправления | 24 passed | targeted_tests_initial.stdout.log, 6.22с |
| Дополнительная валидация maximum/cutoff/hit и wall-time записи | 25 passed, финальный адресный набор | targeted_tests.stdout.log, targeted_tests_execution.json: exit0, 2.59с |
| Smoke всех seed-конфигураций | 12/12, export summary/paired/diagnostics/REPORT | smoke.json, smoke_execution.json: exit0, 3.20с |
| Повторное чтение smoke усиленным валидатором | 12/12 без новых симуляций | final_checks.json |
| Ruff по пяти новым Python-файлам | format без остаточных изменений, check без замечаний | lint.log |

Адресные проверки охватывают уникальность24000 seeds, disjoint purpose/cohort/chunk/rep,
совпадение AR1 с frozen DGP, ARMA recurrence/variance/continuous boundary, отсутствие monitor leakage,
два frozen fit/bootstrap, margin/ties/решётку/невозможные уровни, first alarm против p,
отделение ранних тревог, точные CP endpoints/решения, перезапуск и повреждённые metadata,
labels/seeds/p/hits/thresholds/tau/NaN, неполную сводку и gate отсутствия approval/превышения бюджета.
Проверки — собственные Codex, не независимое review.

## 3. Полноразмерный пилот стоимости

[pilot.json](pilot.json), [pilot_execution.json](pilot_execution.json): **exit0**, завершён за
**7.50с** с запуском процессов и warmup/загрузкой JIT-кэша, лимит1180с. Холодная компиляция
проверялась ранее в адресных тестах; пилот не выдаётся за cold-cache benchmark.
Шесть полных повторов при n2000/H720/B4000: ровно3 на DGP, по одному заранее заданному null/×1.25/×1.5.
Три процесса одновременно, BLAS/OpenMP/Numba threads=1; дополнительных resamples для margin нет.
Timings ниже включают fit и bootstrap соответствующей схемы.

| DGP / scale | direct, с | latent, с | полный repeat, с |
|---|---:|---:|---:|
| AR1 /1 | .995899 | 1.044409 | 2.041741 |
| AR1 /1.25 | 1.022003 | 1.064519 | 2.087742 |
| AR1 /1.5 | 1.011758 | 1.086353 | 2.099936 |
| ARMA /1 | 1.026225 | 1.122911 | 2.151056 |
| ARMA /1.25 | .983050 | 1.118767 | 2.103724 |
| ARMA /1.5 | .997189 | 1.052303 | 2.050824 |

Центральная экстраполяция: **4.6426ч** при3 workers, около13.928 worker-hours.
Предзаданный консервативный прогноз: **5.7180ч** при3 workers = worst-of-three/DGP,
запас20% и180с на запуск/checkpoint. Gate≤8ч пройден; при2 workers этот консервативный прогноз
уже превысил бы8ч, поэтому будущий runner отклонит такую конфигурацию бюджета.
Это инженерная оценка малого timing sample, не гарантированный upper confidence bound времени.
Код вычислений не менялся после пилота: `final_checks.json.pilot_compute_hashes_current=true`.

## 4. Заморозка и будущая команда

[manifest.json](../manifest.json):
`24d5acd5742ea2349bbcc49712b04d0c823e461d8da952ca55fec7215f994e61` — canonical digest.
[source_snapshot.zip](../source_snapshot.zip):
SHA256 `3fe96e074ead55ff0350ac64c75b1cb1789763fe4354d587effd369c32e1a32e`.
Подготовка проверила текущие файлы, версии, CRC/содержимое архива; `preparation.json` имеет
`prepared_not_launched`, independent review pending. Python3.12.10; numpy2.3.5, scipy1.18.1,
numba0.68.1, river0.26.1, pytest9.2.0. Все24000 bootstrap scalar seeds уникальны в полном плане.

Из корня `code/`, **только после следующего разрешения координатора**:

```powershell
.venv/Scripts/python.exe -B -X utf8 experiments/confirmation_queue/confirmation_runner.py --run --workers 3 --approval-file experiments/confirmation_queue/full_launch_approval.json
```

Approval file сейчас отсутствует и не создавался. Он требует `authorized=true`, ссылку на более
позднее сообщение координатора и этот точный manifest digest. Runner проверяет его, бюджет,
текущие источники и архив; resume принимает только валидные полные части и не создаёт retry loop.
Команда запуска в рамках подготовки не выполнялась. Папка evaluation `E01P.../results` отсутствует;
есть только технические smoke файлы в confirmation_queue/preflight/smoke.

## 5. Сохранность и gap-аудит

`protected_before.json` и `final_checks.json`: **181 ранее существовавший файл без изменений**,
включая старые очереди/протоколы/audits и основные документы; старые raw вообще не были целью записи.
Зависимости/окружение не менялись, коммитов/push нет. Разрешённый новый
`tests/test_confirmation_queue.py` естественно расширяет `tests/*.py`: старые runners, которые
строят manifest динамическим перечислением ВСЕХ tests, при повторном запуске увидят дополнительный
файл. Это не изменение их закреплённых исходников и не отмена прежнего аудита; старый E–H auditor
здесь не запускался повторно и не исправлялся.

Новый [stage1-gap-audit-2026-11-16.md](../../../docs/project/stage1-gap-audit-2026-11-16.md)
связывает четыре шага пользователя с существующими артефактами и минимальными оставшимися действиями.
ADWIN integration уже есть и прошла; точный PageHinkley parity и PH_RUN alpha1 разграничены.
Сведение официальных документов, полный E01A/reconciliation и согласование ментора остаются;
наличие новых поисковых опытов не заменяет эти действия. E01P необязателен для бесконечного
расширения требований этапа1 и не объявлен условием принять всю feasibility только положительно.

## 6. Блокеры следующего шага

Технических ошибок в финальных проверках/бюджете не обнаружено. **Полный запуск заблокирован
текущим заданием до независимого prelaunch review и отдельного сообщения координатора.**
Самопроверка нового кода не заменяет этот review; E–H научно не принят в этой задаче.
Графики не создавались, научных результатов E01P нет, критерии не ослаблялись.
