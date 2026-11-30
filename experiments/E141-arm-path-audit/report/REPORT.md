# E141. Отчёт об аудите whole-panel ARM maxT при AR(1)

## Вердикт

**GO при заранее заданном working alpha `0,04`.** Единственный full-run завершён за `6,4186 s` в пределах 180-секундного бюджета. Обе заранее зарегистрированные 97,5%-е one-sided Clopper–Pearson границы ниже `0,05`, поэтому совместный 95%-й gate по union bound пройден.

| Primary fixed-bank maxT ячейка | События / 3000 | Оценка FWER | 97,5% upper | Предел |
|---|---:|---:|---:|---:|
| Global null | 123 | 0,0410 | 0,048724 | 0,05 |
| Mixed, только healthy 3..19 | 108 | 0,0360 | 0,043301 | 0,05 |

Условие ненулевых счётчиков выполнено: 123 global false families и 2198/3000 mixed-панелей с хотя бы одной обнаруженной altered coordinate. Healthy paths были побитово парными; их canonical M, raw p и maxT-adjusted p совпали точно между global и mixed. Все зарегистрированные invariants истинны.

## Что именно проверено

E138 воспроизвёл published ARM S3 Gaussian F1/power, но не валидировал FWER. E140 сохранил научный протокол переноса того же ARM score на AR(1), однако закончился timeout без raw и не дал результата по уровню. E141 изменил только вычислительную реализацию: целочисленные centered Wilcoxon/Mood contributions, одна Numba JIT-функция для observed/bank/permutations, streaming cumulative sums и перенос рангов permutation indices.

Научные параметры остались E140: `N=120`, `d=20`, `phi=0,8`, `rho=0,4`, shift `+1,8` в первых трёх координатах с row 60, bank 3999, audit 3000 paired panels, `B=199`, split grid 10..110, working `0,04`, nominal `0,05`. Новый root seed `141291106` назначен до audit; development, bank, audit и четыре permutation-ветви разделены.

## Pre-audit parity и производительность

Укрупнённый development profile использовал 256 bank и 192 paired audit panels, включал RNG и все четыре row/block10 × global/mixed ветви.

| Проверка | Результат |
|---|---:|
| JIT compile, без cache/fastmath | 0,7473 s |
| Development benchmark после compile | 0,4156 s |
| Linear full forecast | 7,2403 s |
| Conservative forecast `1,25× + 5 s` | 14,0503 s |
| Audit-opening limit | 120 s |

Максимальные абсолютные roundoff-отличия canonical score от независимой float-reference E140:

| Ветка | Wilcoxon | Mood |
|---|---:|---:|
| Observed | 8,88e-16 | 1,33e-14 |
| Row permutation | 8,88e-16 | 1,55e-14 |
| Block10 permutation | 8,88e-16 | 1,51e-14 |

Это математически эквивалентные roundoff-различия, а не смена score. Crafted tests подтвердили точные equal-score ties, верхний хвост `>=` без epsilon, пороги и симметрию знаменателей на splits 10/110. Audit был открыт только после PASS и создания пререгистрации:

- protocol SHA-256 `86f12e81800cbc78cde514db1c8e57cab8a79d8738a47cedd20b56dd29397b9d`;
- frozen `replay.py` SHA-256 `5660b6176f8e13cb0a96fe65e6104b655d40c05eb9c57394c30c75f5d152d84e`;
- development SHA-256 `0400462609f25ef278a4c1917eeb4cb23c39590e27359acab37285bd98b2ee6e`.

## Раздельные результаты p-value ветвей

### Fresh-panel maxT и fleet p

| Alpha | Сценарий | maxT FWER среди true null | Fleet release | Altered-any | Altered-coordinate power |
|---:|---|---:|---:|---:|---:|
| 0,04 | Global | 123/3000 = 0,0410 | 123/3000 | — | — |
| 0,04 | Mixed | 108/3000 = 0,0360 | 2240/3000 = 0,7467 | 2198/3000 = 0,7327 | 0,4416 |
| 0,05 | Global | 156/3000 = 0,0520 | 156/3000 | — | — |
| 0,05 | Mixed | 138/3000 = 0,0460 | 2324/3000 = 0,7747 | 2274/3000 = 0,7580 | 0,4709 |

Nominal `0,05` был только диагностикой и не подменяет working gate. Его global 95%-я one-sided upper равна `0,05917`; приёмка nominal уровня не заявляется.

### Raw marginal p без множественной поправки

Raw p сохранены отдельно и сами по себе не являются fleet-control процедурой.

| Alpha | Сценарий/координаты | Families с ≥1 release | Среднее число releases | Всего releases | Altered-any / coordinate power |
|---:|---|---:|---:|---:|---:|
| 0,04 | Global, все true null | 1248/3000 | 0,7667 | 2300 | — |
| 0,04 | Mixed, healthy | 1117/3000 | 0,6437 | 1931 | 2888/3000 / 0,7921 |
| 0,05 | Global, все true null | 1451/3000 | 0,9543 | 2863 | — |
| 0,05 | Mixed, healthy | 1300/3000 | 0,7993 | 2398 | 2918/3000 / 0,8218 |

### Bonferroni raw p и descriptive fixed-bank E[V]

| Alpha | Local threshold | Global E[V] | Global any | Mixed healthy E[V] | Mixed any | Altered-coordinate power |
|---:|---:|---:|---:|---:|---:|---:|
| 0,04 | 0,0020 | 122/3000 = 0,04067 | 107/3000 | 108/3000 = 0,03600 | 96/3000 | 0,3760 |
| 0,05 | 0,0025 | 153/3000 = 0,05100 | 131/3000 | 135/3000 = 0,04500 | 117/3000 | 0,4156 |

Теоретическое `E[V] <= alpha` следует для валидных marginal p после усреднения по случайному банку. Числа таблицы условны на одном frozen bank и потому описательны; небольшое превышение global fixed-bank оценки над `0,04`/`0,05` не переопределяет maxT gate и не опровергает маргинальную теорию.

## Перестановочные диагностики

| Метод | Alpha | Global FWER | Mixed healthy FWER | Altered-any | Altered-coordinate power |
|---|---:|---:|---:|---:|---:|
| Row | 0,04 | 1,0000 | 1,0000 | 0,9997 | 0,9933 |
| Row | 0,05 | 1,0000 | 1,0000 | 1,0000 | 0,9942 |
| Block10 | 0,04 | 0,2747 | 0,1267 | 0,8967 | 0,6347 |
| Block10 | 0,05 | 0,3123 | 0,1483 | 0,9137 | 0,6638 |

Row permutation уничтожает AR(1)-порядок и полностью проваливает уровень. Даже 12×10 block permutation сильно превышает nominal риск. Поэтому их более высокая power не является научным превосходством: уровни несопоставимы. Сохранённые permutation maxima содержат 415 exact fleet-score ties для block10/global и 497 для block10/mixed; они включены через `>=`. Для row exact ties не встретились.

## Время, артефакты и read-only проверка

Full-run breakdown: bank `1,1011 s`, audit generation/ranking `0,3392 s`, row full/mixed `1,7561/1,3614 s`, block10 full/mixed `0,7556/0,9037 s`. Итог `6,4186 s`.

`results/raw.npz` SHA-256: `6084d550a7fd40da157b282fca6e9de6440598a38c01d6e4584e16d6665adbde`. Data digests: bank `0662be8e72e64e99a2ceb33d3852c8d7e769133763ccbdc24b1b77f3cc6f1f50`, audit global `a95a9222b83583b9e94538cb59131c3bf1fb9dea4d45ccd976e2ed1ba4887e89`, audit mixed `7cf2ee57360228236c1a4105129d7f13406a459e46c1a7143cefff4db82e9a93`.

Read-only `--verify` завершился с кодом 0 и заново проверил пререгистрацию, SHA-256 каждого массива, exact ties, fresh/permutation p-values, maxT/fleet identity, счётчики, метрики и gates. Ruff format/check также прошли. Независимый project-reviewer пересчитал все числа и SHA, воспроизвёл данные по seed recipe и подтвердил корректность реализации.

## Что научно изменилось и что не изменилось

E141 закрывает ровно вычислительно неоценённую эмпирическую часть E140: в заранее заданном Gaussian AR(1) DGP один fixed-bank audit неизменного whole-panel ARM score прошёл две заранее заданные условные FWER-ячейки при пороге `0,04` относительно предела `0,05` — global null и конкретный mixed healthy subset. Это не условное доказательство strong FWER; отдельное теоретическое утверждение о strong coordinate FWER маргинально по случайному банку и новой панели при subset preservation. Одновременно диагностика показывает, что row и фиксированная block10 permutation здесь не заменяют whole-panel calibration.

Результат не доказывает nominal `0,05`, универсальность ARM, превосходство power, online validity, причинный p-value готового флага, промышленный/control эффект или перенос на PS1/измеренные данные. Это offline known-DGP граница применимости. После E141 новый follow-up эксперимент не предлагается.

## Отклонения от протокола

Научных и вычислительных отклонений нет. DGP, score, grid, bank/audit sizes, `B`, уровни, seeds и gates после просмотра audit не менялись. Full-run был один.
