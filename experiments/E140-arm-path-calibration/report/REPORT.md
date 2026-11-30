# E140. Отчёт о калибровке ARM rank path

## Вердикт

**Операционный NO-GO по заранее заданному бюджету; научная гипотеза не определена.** Единственный полный запуск с замороженными `bank=3999`, `audit=3000`, `B=199`, `N=120`, `d=20` завершился `TimeoutError` при зарегистрированной проверке `elapsed > 180 s`. Ни raw-массивы, ни научные счётчики до отказа не публиковались. Размеры, пороги и B после этого не уменьшались, а повторного full-run не было.

Поэтому E140 не установил ни strong FWER fresh-panel ветви, ни FWER строчной/block10 перестановки, ни E[V] Bonferroni-ветви, ни power. Любое числовое утверждение об этих метриках было бы подменой отсутствующего результа.

## Заранее заданная проверка

E138 точно воспроизвёл ARM S3 Gaussian, но не дал отдельной приёмки strong FWER при serial dependence. E140 до стимулов зафиксировал:

- неизменный ARM max-over-splits score на сетке `10..110`;
- Gaussian stationary AR(1) `phi=0,8` и contemporaneous equicorrelation `rho=0,4`;
- global null и парный partial null с `+1,8` для первых трёх координат после split 60;
- отдельный банк 3999 полных нулевых панелей и 3000 независимых audit-пар;
- raw marginal p, fresh-panel maxT p и p глобального максимума;
- отдельную Bonferroni-ветвь для E[V], без приписывания её maxT;
- строчную и приближённую 12×10 block permutation, обе с `B=199` и plus-one;
- primary working alpha `0,04`, nominal `0,05` только как отдельную диагностику;
- совместную 95%-ю one-sided приёмку двух FWER-ячеек через две 97,5%-е Clopper–Pearson границы;
- root seed `81400` и раздельные `SeedSequence` для банка, audit и перестановок.

Полное математическое обоснование subset preservation и доминирования global max записано в `README.md`. Оно обосновывает маргинальную по случайному банку гарантию, но не подменяет неполученную независимую оценку условного риска одного банка.

## Smoke

Smoke завершился с кодом 0 до full-run:

- общая дисперсия `1,0050`;
- эмпирическая lag-1 корреляция `0,8011`;
- эмпирическая contemporaneous correlation первых двух координат `0,3892`;
- healthy paths и ARM score в paired global/mixed совпали побитово;
- fresh-panel, row и block10 ветви прошли проверку форм и ранговых инвариантов на малом.

Эти числа — только тест генератора, а не научный FWER/power результат.

## Фактический full-run

Команда из `code`:

```powershell
& '.venv/Scripts/python.exe' -X utf8 'experiments/E140-arm-path-calibration/replay.py'
```

завершилась с кодом 1 и traceback:

```text
TimeoutError: E140 exceeded the registered 180 second deadline
```

Исключение возникло в зарегистрированной проверке wallclock до публикации `results/raw.npz` и `results/summary.json`. Промежуточные массивы жили только в памяти завершившегося процесса и не используются в выводах. Единственный мутирующий шаг после отказа создал `results/failure.json`, который фиксирует одну попытку, точные параметры, отсутствие raw и `scientific_gate=not_evaluated`.

## Что точно не установлено

- Нельзя сказать, что fresh-panel maxT прошёл или не прошёл FWER gate.
- Нельзя сравнивать power банка, row и block10, в том числе при разном достигнутом FWER.
- Нельзя приписывать Bonferroni E[V] ветви strong FWER maxT.
- Нельзя переносить результат на ready flag, online monitoring, PS1 или полевые данные.
- Нельзя считать таймаут статистическим опровержением: это провал вычислительного gate данной реализации.

## Проверки и воспроизводимость

После таймаута научные параметры и код счёта не менялись. Добавлены только запись failure receipt и read-only ветвь verify. Команды из `code`:

```powershell
& '.venv/Scripts/python.exe' -X utf8 'experiments/E140-arm-path-calibration/replay.py' --smoke
& '.venv/Scripts/python.exe' -X utf8 'experiments/E140-arm-path-calibration/replay.py'
& '.venv/Scripts/python.exe' -X utf8 'experiments/E140-arm-path-calibration/replay.py' --record-timeout
& '.venv/Scripts/python.exe' -X utf8 'experiments/E140-arm-path-calibration/replay.py' --verify
uvx --offline ruff format --check 'experiments/E140-arm-path-calibration/replay.py'
uvx --offline ruff check 'experiments/E140-arm-path-calibration/replay.py'
python -X utf8 '..\.workflow-setup\codex\check_project.py' --code
```

`--verify` завершился с кодом 0: параметры receipt совпали с пререгистрацией, `raw.npz` и `summary.json` отсутствуют. Это проверка честного failure outcome, а не научных метрик.

## Что дальше

Новый расчёт в E140 не запускать: его единственный полный bounded run уже завершён отказом. Если позже будет разрешён отдельный эксперимент, можно профилировать и оптимизировать тот же алгоритм на отдельных development-данных, не читая E140 audit, а затем пререгистрировать новый ID. Это будет новая работа, а не «досчёт» E140.

Для отдельного будущего вопроса при риске `r=0,05` и причинном p-value над готовым флагом нужно заморозить полный генератор флагов и правило наблюдения, считать скор только в моменты нативных флагов и калибровать максимум за весь период по свежим целым нулевым панелям. E140 не проверил этот причинный ready-flag scope; его offline DGP не создаёт полевого вывода для PS1 или других данных.

## Отклонения

Научных отклонений нет. Операционное отклонение: исходная версия full-run не записывала failure receipt до выхода; после единственного таймаута добавлены `--record-timeout` и failure-aware `--verify`, затем receipt создан без повтора расчёта. Это не изменило DGP, сиды, скор, банк, audit, B, пороги или научный исход.
