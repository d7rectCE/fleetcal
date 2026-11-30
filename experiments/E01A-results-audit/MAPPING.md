# E01A: генерируемый реестр ключевых тезисов

Источник — claims.csv; это самопроверенный реестр, не независимая приёмка.


## A01 — Пользовательская цель

**план; действующий контракт**. `PLAN.md`: line 7.

> Пользовательский результат — надстройка со статистической значимостью изменений отдельных моделей и парка; привычный порог значимости0,05. Цель не сводится к спасению AR-sieve/CUSUM/медианы. Выбор скор/генератор/предобработка свободен, но меняющийся смысл проверяемой гипотезы должен быть явным.

Следует: Значимость модели и парка; alpha=.05. Не следует: p не вероятность дрейфа и не размер эффекта.

Правка: Разделить p, adjusted p, общий сигнал и действие. Новый опыт: Нет: согласовать смысл выходов.

Затронутые документы: `code/docs/methodology.md`; `code/README.md`; `Этап 1/review/chapter.md`; `code/docs/review/chapter.md`.

- `PLAN.md` (line 9): **Предоставленная пользователем спецификация этапа 1 сохраняется:** fixed-reference детектор как непрерывный скор, bootstrap распределения максимума за период без изменений, поправка по парку и заданное среднее число ложных тревог E[V] за период; synthetic feasibility, метрики и каркас пакета. Обсуждение p-value/FWER не заменяет этой основной меры молча. Ровно одна учитываемая тревога на модель за период для основной процедуры. Общий тест «есть изменение хотя бы где-нибудь» не равен выявлению массового изменения и не устанавливает общую причину.


## A02 — Fixed-reference score и период

**план/реализация; сохранить**. `Этап 1/review/chapter.md`: line 341.

> В оконном варианте детектор с фиксированной референсной выборкой работает непрерывно и сохраняет память внутри периода, на границе периода его статистика обнуляется. Распределение максимума его статистики на периоде без изменений оценивается бутстрепом референсной выборки со сдвигом (3). В каждый момент p-значение равно доле бутстреп-траекторий, максимум которых не меньше текущего значения статистики, и решение по парку принимает поправка Бонферрони. Вариант подключается к существующим детекторам этого класса, но гарантия у него приближённая и ограничена периодом.

Следует: Память внутри H; максимум пути. Не следует: Одношаговый порог не заменяет максимум.

Правка: Явно закрепить H720 и одну тревогу. Новый опыт: Нет: правка вывода.

Затронутые документы: `отчеты/Обзор_литературы_испр.pdf`; `code/docs/reports/review.pdf`; `Этап 1/review/chapter.md`; `code/docs/review/chapter.md`; `code/docs/methodology.md`.

- `PLAN.md` (line 9): **Предоставленная пользователем спецификация этапа 1 сохраняется:** fixed-reference детектор как непрерывный скор, bootstrap распределения максимума за период без изменений, поправка по парку и заданное среднее число ложных тревог E[V] за период; synthetic feasibility, метрики и каркас пакета. Обсуждение p-value/FWER не заменяет этой основной меры молча. Ровно одна учитываемая тревога на модель за период для основной процедуры. Общий тест «есть изменение хотя бы где-нибудь» не равен выявлению массового изменения и не устанавливает общую причину.

- `code/fleetcal/detectors.py` (line 15): KIND_NAMES = {CUSUM: "cusum", EWMA: "ewma", WINMEAN: "winmean", SLIDEMEAN: "slidemean", PH_RUN: "ph_run"}

- `code/fleetcal/calib.py` (line 283): def pvalues_from_max(boot_max: np.ndarray, obs_max: np.ndarray) -> np.ndarray:


## A03 — Среднее не задаёт весь null

**методика; требует уточнения**. `Этап 1/review/chapter.md`: line 331.

> где $\delta_k$ – допуск. Это вариант гипотезы (6), записанный для уровня ошибки и не условный на истории. Гипотеза касается только среднего уровня ошибки: изменение её дисперсии или автокорреляции без роста среднего под гипотезу не подпадает, но может сдвинуть уровень калибровки, и это проверяется отдельно. Допуск задаётся как рост средней ошибки, при котором ожидаемая польза переобучения превышает его стоимость.

Следует: Зависимость и хвосты влияют на калибровку. Не следует: Гарантия для всех процессов с тем же средним.

Правка: Определить класс процессов и смысл нулевого риска. Новый опыт: Нет для ограничений; расширение класса требует отдельного протокола.

Затронутые документы: `отчеты/Обзор_литературы_испр.pdf`; `code/docs/reports/review.pdf`; `Этап 1/review/chapter.md`; `code/docs/review/chapter.md`; `code/docs/methodology.md`.

- `code/experiments/E01D-slow-null-diagnostic/report/summary.csv:4`: `{"config": "60ae579f9ab614c2", "kind": "slow", "configuration": "{\"amplitude\":0.5,\"b\":4000,\"h\":720,\"kind\":\"slow\",\"n\":2000,\"phi\":0.6,\"phi_slow\":0.99,\"seed\":2026111301}", "n": "5000", "variant": "sieve_t", "detector": "cusum_0.25", "q": "0.005", "count": "913", "rate": "0.1826", "ci_low": "0.17213645384060963", "ci_high": "0.19355088335411272", "ratio": "36.52"}`

- `code/experiments/E01D-slow-null-diagnostic/report/summary.csv:8`: `{"config": "60ae579f9ab614c2", "kind": "slow", "configuration": "{\"amplitude\":0.5,\"b\":4000,\"h\":720,\"kind\":\"slow\",\"n\":2000,\"phi\":0.6,\"phi_slow\":0.99,\"seed\":2026111301}", "n": "5000", "variant": "oracle", "detector": "cusum_0.25", "q": "0.005", "count": "22", "rate": "0.0044", "ci_low": "0.002907564752999219", "ci_high": "0.006653381414941403", "ratio": "0.88"}`

- `code/experiments/mechanism_audit/evidence.csv:141`: `{"group": "F", "condition": "AR1 phi=0.6; absolute loss; finite burn=300; multiply signed monitor by scale_change around physical zero then abs; noise=t3; n=2000; H=720; B=4000", "role": "null", "config": "ffecb261243a7a68", "configuration": "{\"b\":4000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"scale_change\":1.0,\"seed\":2026111401}", "variant": "direct_abs_t", "detector": "cusum_0.25", "n": "10000", "q": "0.005", "count": "877", "rate": "0.0877", "ci_low": "0.08231320933706052", "ci_high": "0.09340343571939941", "ratio": "17.54", "tail_exploratory": "0", "kind": "null", "noise": "t3", "delta": "", "scale_change": "1.0", "tol": "0", "null_ci_above_1_5q": "1"}`

- `code/experiments/mechanism_audit/evidence.csv:147`: `{"group": "F", "condition": "AR1 phi=0.6; absolute loss; finite burn=300; multiply signed monitor by scale_change around physical zero then abs; noise=t3; n=2000; H=720; B=4000", "role": "null", "config": "ffecb261243a7a68", "configuration": "{\"b\":4000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"scale_change\":1.0,\"seed\":2026111401}", "variant": "latent_t_then_abs", "detector": "cusum_0.25", "n": "10000", "q": "0.005", "count": "67", "rate": "0.0067", "ci_low": "0.00527963331754198", "ci_high": "0.00849921947496755", "ratio": "1.34", "tail_exploratory": "0", "kind": "null", "noise": "t3", "delta": "", "scale_change": "1.0", "tol": "0", "null_ci_above_1_5q": "0"}`

- `code/experiments/mechanism_audit/evidence.csv:153`: `{"group": "F", "condition": "AR1 phi=0.6; absolute loss; finite burn=300; multiply signed monitor by scale_change around physical zero then abs; noise=t3; n=2000; H=720; B=4000", "role": "null", "config": "ffecb261243a7a68", "configuration": "{\"b\":4000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"scale_change\":1.0,\"seed\":2026111401}", "variant": "oracle_abs", "detector": "cusum_0.25", "n": "10000", "q": "0.005", "count": "43", "rate": "0.0043", "ci_low": "0.003194074401536842", "ci_high": "0.005786621583151935", "ratio": "0.86", "tail_exploratory": "0", "kind": "null", "noise": "t3", "delta": "", "scale_change": "1.0", "tol": "0", "null_ci_above_1_5q": "0"}`


## A04 — Поправка +1 и валидность

**реализация; формула верна; гарантия условна**. `code/experiments/E01-feasibility/README.md`: line 21.

> - p-значение: $p = (1 + \#\{b: M^*_b \ge M\})/(B+1)$, $M$ – максимум статистики за период, $B$ = 4000.

Следует: Конечная p-решётка. Не следует: Обменность fitted-bootstrap из одной формулы.

Правка: Дополнить эмпирическими нарушениями номинала. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/docs/methodology.md`; `code/README.md`; `отчеты/Отчет_проверка_методики.pdf`; `code/docs/reports/feasibility.pdf`; `code/experiments/E01-feasibility/paper/Отчет_проверка_методики.pdf`.

- `code/fleetcal/calib.py` (line 283): def pvalues_from_max(boot_max: np.ndarray, obs_max: np.ndarray) -> np.ndarray:

- `code/experiments/E01B-level-confirmation/report/summary.csv:157`: `{"config": "9e151a1fd49ccc87", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.005", "rate": "0.00715", "count": "286", "ci_low": "0.006370329132908129", "ci_high": "0.008024324925839103", "ratio": "1.43", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:162`: `{"config": "9e151a1fd49ccc87", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.0005", "rate": "0.000825", "count": "33", "ci_low": "0.0005875314790792301", "ci_high": "0.0011583373243602543", "ratio": "1.65", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:202`: `{"config": "f1d0cd731224ba49", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.005", "rate": "0.0073", "count": "292", "ci_low": "0.006511776805731328", "ci_high": "0.008182848444841385", "ratio": "1.46", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:207`: `{"config": "f1d0cd731224ba49", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.0005", "rate": "0.001", "count": "40", "ci_low": "0.0007345052212407261", "ci_high": "0.0013613299726618188", "ratio": "2.0", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`


## A05 — E[V] и внутреннее q

**методика; сохранить условие**. `code/docs/methodology.md`: line 22.

> моделями, если p-значения валидны. $\alpha$ = 0,05 на парк за период.

Следует: q=.05/K; сумма null-вероятностей ограничивает E[V]. Не следует: q=.005 или .0005 заменяет пользовательский alpha.

Правка: Сохранить валидность p как предпосылку. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/docs/methodology.md`; `code/README.md`; `отчеты/Обзор_литературы_испр.pdf`; `code/docs/reports/review.pdf`; `Этап 1/review/chapter.md`; `code/docs/review/chapter.md`.

- `code/docs/methodology.md` (line 22): моделями, если p-значения валидны. $\alpha$ = 0,05 на парк за период.

- `code/experiments/E01B-level-confirmation/report/summary.csv:157`: `{"config": "9e151a1fd49ccc87", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.005", "rate": "0.00715", "count": "286", "ci_low": "0.006370329132908129", "ci_high": "0.008024324925839103", "ratio": "1.43", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:162`: `{"config": "9e151a1fd49ccc87", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.0005", "rate": "0.000825", "count": "33", "ci_low": "0.0005875314790792301", "ci_high": "0.0011583373243602543", "ratio": "1.65", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:202`: `{"config": "f1d0cd731224ba49", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.005", "rate": "0.0073", "count": "292", "ci_low": "0.006511776805731328", "ci_high": "0.008182848444841385", "ratio": "1.46", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:207`: `{"config": "f1d0cd731224ba49", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.0005", "rate": "0.001", "count": "40", "ci_low": "0.0007345052212407261", "ci_high": "0.0013613299726618188", "ratio": "2.0", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`


## A06 — Надстройка и фактический API

**реализация; цель шире реализации**. `отчеты/Обзор_литературы_испр.pdf`: PDF page 7.

> Детекторы остаются прежними, меняется правило

Следует: Есть перечисленные DetectorSpec kinds. Не следует: Готовый адаптер любого стороннего детектора.

Правка: Назвать поддерживаемые скоры и границы API. Новый опыт: Нет: правка вывода.

Затронутые документы: `отчеты/Обзор_литературы_испр.pdf`; `code/docs/reports/review.pdf`; `Этап 1/review/chapter.md`; `code/docs/review/chapter.md`; `code/README.md`.

- `code/fleetcal/detectors.py` (line 15): KIND_NAMES = {CUSUM: "cusum", EWMA: "ewma", WINMEAN: "winmean", SLIDEMEAN: "slidemean", PH_RUN: "ph_run"}


## A07 — Штатные тревоги и разные единицы

**собственный эксперимент; числа верны; сравнение ограничено**. `code/README.md`: line 139.

>   из 100 моделей за 30 суток при номинале 0,05; ADWIN из river по умолчанию – 61, Page-Hinkley – 175.

Следует: Library counts включают повторные тревоги. Не следует: Единый номинал defaults и period-maximum.

Правка: Развести повторные counts и одну тревогу. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/README.md`; `отчеты/Отчет_проверка_методики.pdf`; `code/docs/reports/feasibility.pdf`; `code/experiments/E01-feasibility/paper/Отчет_проверка_методики.pdf`; `code/experiments/E01-feasibility/README.md`.

- `evidence.json#old_counts`: `[{"key": "alarms[:,2,1]", "detector": "cusum_0.5", "N": 2000, "count": 1330, "q": 0.0005, "measure": "one period alarm per model", "per_model_mean": 0.665, "K100_expected_count": 66.5}, {"key": "river_counts[:,0]", "detector": "ADWIN", "N": 2000, "count": 1223, "q": "library defaults", "measure": "repeated alarms per monitored period", "per_model_mean": 0.6115, "K100_expected_count": 61.150000000000006}, {"key": "river_counts[:,1]", "detector": "PageHinkley", "N": 2000, "count": 3506, "q": "library defaults", "measure": "repeated alarms per monitored period", "per_model_mean": 1.753, "K100_expected_count": 175.29999999999998}]`; полные NPZ-пути в evidence.json.

- `code/experiments/E01-feasibility/exps.py` (line 99):         "river_counts": counts,

- `code/tests/test_stage1_queue.py` (line 90): def test_adwin_e01_integration_matches_direct_river(monkeypatch):


## A08 — Г2: широкий положительный статус

**собственный эксперимент; исторический; сузить**. `отчеты/Отчет_проверка_методики.pdf`: PDF page 29.

> подтверждается для AR-sieve

Следует: B выявил завышение даже CUSUM .25; E диагностирует оценивание. Не следует: Точный номинал либо глобальное опровержение всей сетки.

Правка: Заменить подтверждение ограниченной осуществимостью. Новый опыт: Нет: правка вывода.

Затронутые документы: `отчеты/Отчет_проверка_методики.pdf`; `code/docs/reports/feasibility.pdf`; `code/experiments/E01-feasibility/paper/Отчет_проверка_методики.pdf`; `code/docs/methodology.md`; `code/README.md`; `code/experiments/E02-calibration-robustness/README.md`.

- `evidence.json#old_level`: `[{"key": "p[:,1,1]<=0.0005", "variant": "mbb", "detector": "cusum_0.5", "q": 0.0005, "N": 20000, "count": 90, "rate": 0.0045, "CI95_Wilson": [0.0036627763775949032, 0.005527531354004781]}, {"key": "p[:,2,1]<=0.0005", "variant": "sb", "detector": "cusum_0.5", "q": 0.0005, "N": 20000, "count": 133, "rate": 0.00665, "CI95_Wilson": [0.005614465219510906, 0.007875016757047527]}, {"key": "p[:,3,1]<=0.0005", "variant": "sieve", "detector": "cusum_0.5", "q": 0.0005, "N": 20000, "count": 23, "rate": 0.00115, "CI95_Wilson": [0.0007664595208507284, 0.0017251348523248564]}]`; полные NPZ-пути в evidence.json.

- `code/experiments/E01B-level-confirmation/report/summary.csv:157`: `{"config": "9e151a1fd49ccc87", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.005", "rate": "0.00715", "count": "286", "ci_low": "0.006370329132908129", "ci_high": "0.008024324925839103", "ratio": "1.43", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:162`: `{"config": "9e151a1fd49ccc87", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.0005", "rate": "0.000825", "count": "33", "ci_low": "0.0005875314790792301", "ci_high": "0.0011583373243602543", "ratio": "1.65", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:202`: `{"config": "f1d0cd731224ba49", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.005", "rate": "0.0073", "count": "292", "ci_low": "0.006511776805731328", "ci_high": "0.008182848444841385", "ratio": "1.46", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:207`: `{"config": "f1d0cd731224ba49", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.0005", "rate": "0.001", "count": "40", "ci_low": "0.0007345052212407261", "ci_high": "0.0013613299726618188", "ratio": "2.0", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/mechanism_audit/paired_evidence.csv:15`: `{"group": "E", "condition": "AR1 phi=0.6; signed; finite burn=300; no shift; noise=gauss; n=8000; H=720; B=4000", "configuration": "{\"b\":4000,\"h\":720,\"kind\":\"null\",\"n\":8000,\"noise\":\"gauss\",\"seed\":2026111401}", "noise": "gauss", "delta": "", "n": "10000", "role_a": "null", "role_b": "null", "count_a": "49", "count_b": "47", "config": "41275a52a625e164", "variant_a": "arp_t", "variant_b": "oracle", "detector": "cusum_0.25", "q": "0.005", "difference": "0.0002", "ci_low": "-0.0004789740740465241", "ci_high": "0.000878974074046524", "added": "7", "removed": "5", "loss": "", "loss_ci_low": "", "loss_ci_high": ""}`

- `code/experiments/mechanism_audit/paired_evidence.csv:33`: `{"group": "E", "condition": "AR1 phi=0.6; signed; finite burn=300; no shift; noise=gauss; n=2000; H=720; B=4000", "configuration": "{\"b\":4000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"seed\":2026111401}", "noise": "gauss", "delta": "", "n": "10000", "role_a": "null", "role_b": "null", "count_a": "70", "count_b": "57", "config": "a7965e2e4c2daf92", "variant_a": "arp_t", "variant_b": "oracle", "detector": "cusum_0.25", "q": "0.005", "difference": "0.0013", "ci_low": "0.0002447819182839039", "ci_high": "0.0023552180817160958", "added": "21", "removed": "8", "loss": "", "loss_ci_low": "", "loss_ci_high": ""}`


## A09 — B и повторности не взаимозаменяемы

**собственный эксперимент; уточнить конфигурацию**. `code/experiments/E01-feasibility/README.md`: line 21.

> - p-значение: $p = (1 + \#\{b: M^*_b \ge M\})/(B+1)$, $M$ – максимум статистики за период, $B$ = 4000.

Следует: E01 B4000; B-level B10000. Не следует: Все различия вызваны только размером выборки.

Правка: Указывать B,N,seed,score у каждого сравнения. Новый опыт: Нет: правка вывода.

Затронутые документы: `отчеты/Отчет_проверка_методики.pdf`; `code/docs/reports/feasibility.pdf`; `code/experiments/E01-feasibility/paper/Отчет_проверка_методики.pdf`; `code/experiments/E01-feasibility/README.md`; `code/docs/methodology.md`.

- `code/experiments/E01-feasibility/exps.py` (line 26): B = 4000

- `evidence.json#old_level`: `[{"key": "p[:,1,1]<=0.0005", "variant": "mbb", "detector": "cusum_0.5", "q": 0.0005, "N": 20000, "count": 90, "rate": 0.0045, "CI95_Wilson": [0.0036627763775949032, 0.005527531354004781]}, {"key": "p[:,2,1]<=0.0005", "variant": "sb", "detector": "cusum_0.5", "q": 0.0005, "N": 20000, "count": 133, "rate": 0.00665, "CI95_Wilson": [0.005614465219510906, 0.007875016757047527]}, {"key": "p[:,3,1]<=0.0005", "variant": "sieve", "detector": "cusum_0.5", "q": 0.0005, "N": 20000, "count": 23, "rate": 0.00115, "CI95_Wilson": [0.0007664595208507284, 0.0017251348523248564]}]`; полные NPZ-пути в evidence.json.

- `code/experiments/E01B-level-confirmation/report/summary.csv:157`: `{"config": "9e151a1fd49ccc87", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.005", "rate": "0.00715", "count": "286", "ci_low": "0.006370329132908129", "ci_high": "0.008024324925839103", "ratio": "1.43", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:162`: `{"config": "9e151a1fd49ccc87", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.0005", "rate": "0.000825", "count": "33", "ci_low": "0.0005875314790792301", "ci_high": "0.0011583373243602543", "ratio": "1.65", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:202`: `{"config": "f1d0cd731224ba49", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.005", "rate": "0.0073", "count": "292", "ci_low": "0.006511776805731328", "ci_high": "0.008182848444841385", "ratio": "1.46", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:207`: `{"config": "f1d0cd731224ba49", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.0005", "rate": "0.001", "count": "40", "ci_low": "0.0007345052212407261", "ci_high": "0.0013613299726618188", "ratio": "2.0", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`


## A10 — E02 и редкий уровень

**собственный эксперимент; не приёмка E04**. `code/experiments/E02-calibration-robustness/README.md`: line 24.

> | lvl | Точность на уровне 0,0005 | AR(1), гаусс, φ = 0,3/0,6/0,9, схема sieve; $t_3$, φ = 0,6, схемы sieve и sieve_t | 20 000 (гаусс), 8000 ($t_3$) |

Следует: Редкие оценки имеют ограниченную точность. Не следует: GO заменяет требование N40000 при .0005.

Правка: Развести исторический GO и приёмку номинала. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/README.md`; `code/docs/methodology.md`; `code/experiments/E02-calibration-robustness/README.md`.

- `code/experiments/E02-calibration-robustness/README.md` (line 24): | lvl | Точность на уровне 0,0005 | AR(1), гаусс, φ = 0,3/0,6/0,9, схема sieve; $t_3$, φ = 0,6, схемы sieve и sieve_t | 20 000 (гаусс), 8000 ($t_3$) |

- `code/experiments/E01B-level-confirmation/report/summary.csv:157`: `{"config": "9e151a1fd49ccc87", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.005", "rate": "0.00715", "count": "286", "ci_low": "0.006370329132908129", "ci_high": "0.008024324925839103", "ratio": "1.43", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:162`: `{"config": "9e151a1fd49ccc87", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.0005", "rate": "0.000825", "count": "33", "ci_low": "0.0005875314790792301", "ci_high": "0.0011583373243602543", "ratio": "1.65", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:202`: `{"config": "f1d0cd731224ba49", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.005", "rate": "0.0073", "count": "292", "ci_low": "0.006511776805731328", "ci_high": "0.008182848444841385", "ratio": "1.46", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:207`: `{"config": "f1d0cd731224ba49", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.0005", "rate": "0.001", "count": "40", "ci_low": "0.0007345052212407261", "ci_high": "0.0013613299726618188", "ratio": "2.0", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`


## A11 — CUSUM .25 не прятать за .5

**собственный эксперимент; обязательный основной срез**. `code/README.md`: line 113.

> - 13.11.2026: по \[E02](experiments/E02-calibration-robustness/README.md) основной детектор этапа 2 – CUSUM с $k$ = 0,25; референсная выборка не

Следует: Рабочий .25 также имеет превышения. Не следует: Провал относится исключительно к .5.

Правка: Давать .25 рядом с историческим .5. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/README.md`; `code/docs/methodology.md`; `отчеты/Отчет_проверка_методики.pdf`; `code/docs/reports/feasibility.pdf`; `code/experiments/E01-feasibility/paper/Отчет_проверка_методики.pdf`.

- `code/experiments/E01B-level-confirmation/report/summary.csv:157`: `{"config": "9e151a1fd49ccc87", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.005", "rate": "0.00715", "count": "286", "ci_low": "0.006370329132908129", "ci_high": "0.008024324925839103", "ratio": "1.43", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:162`: `{"config": "9e151a1fd49ccc87", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.0005", "rate": "0.000825", "count": "33", "ci_low": "0.0005875314790792301", "ci_high": "0.0011583373243602543", "ratio": "1.65", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:202`: `{"config": "f1d0cd731224ba49", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.005", "rate": "0.0073", "count": "292", "ci_low": "0.006511776805731328", "ci_high": "0.008182848444841385", "ratio": "1.46", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:207`: `{"config": "f1d0cd731224ba49", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.0005", "rate": "0.001", "count": "40", "ci_low": "0.0007345052212407261", "ci_high": "0.0013613299726618188", "ratio": "2.0", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/mechanism_audit/evidence.csv:141`: `{"group": "F", "condition": "AR1 phi=0.6; absolute loss; finite burn=300; multiply signed monitor by scale_change around physical zero then abs; noise=t3; n=2000; H=720; B=4000", "role": "null", "config": "ffecb261243a7a68", "configuration": "{\"b\":4000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"scale_change\":1.0,\"seed\":2026111401}", "variant": "direct_abs_t", "detector": "cusum_0.25", "n": "10000", "q": "0.005", "count": "877", "rate": "0.0877", "ci_low": "0.08231320933706052", "ci_high": "0.09340343571939941", "ratio": "17.54", "tail_exploratory": "0", "kind": "null", "noise": "t3", "delta": "", "scale_change": "1.0", "tol": "0", "null_ci_above_1_5q": "1"}`

- `code/experiments/mechanism_audit/evidence.csv:147`: `{"group": "F", "condition": "AR1 phi=0.6; absolute loss; finite burn=300; multiply signed monitor by scale_change around physical zero then abs; noise=t3; n=2000; H=720; B=4000", "role": "null", "config": "ffecb261243a7a68", "configuration": "{\"b\":4000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"scale_change\":1.0,\"seed\":2026111401}", "variant": "latent_t_then_abs", "detector": "cusum_0.25", "n": "10000", "q": "0.005", "count": "67", "rate": "0.0067", "ci_low": "0.00527963331754198", "ci_high": "0.00849921947496755", "ratio": "1.34", "tail_exploratory": "0", "kind": "null", "noise": "t3", "delta": "", "scale_change": "1.0", "tol": "0", "null_ci_above_1_5q": "0"}`

- `code/experiments/mechanism_audit/evidence.csv:153`: `{"group": "F", "condition": "AR1 phi=0.6; absolute loss; finite burn=300; multiply signed monitor by scale_change around physical zero then abs; noise=t3; n=2000; H=720; B=4000", "role": "null", "config": "ffecb261243a7a68", "configuration": "{\"b\":4000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"scale_change\":1.0,\"seed\":2026111401}", "variant": "oracle_abs", "detector": "cusum_0.25", "n": "10000", "q": "0.005", "count": "43", "rate": "0.0043", "ci_low": "0.003194074401536842", "ci_high": "0.005786621583151935", "ratio": "0.86", "tail_exploratory": "0", "kind": "null", "noise": "t3", "delta": "", "scale_change": "1.0", "tol": "0", "null_ci_above_1_5q": "0"}`


## A12 — Одинаковый bootstrap не равный уровень

**собственный эксперимент; обоснование неверно**. `отчеты/Отчет_проверка_методики.pdf`: PDF page 22.

> 000 траекторий, то есть сравнение идёт при одинаковом фактическом уровне.

Следует: Общая процедура калибровки. Не следует: Равенство attained levels и рейтинг условных задержек.

Правка: Сделать сравнение описательным. Новый опыт: Нет для правки; рейтинг требует выравнивания уровня.

Затронутые документы: `отчеты/Отчет_проверка_методики.pdf`; `code/docs/reports/feasibility.pdf`; `code/experiments/E01-feasibility/paper/Отчет_проверка_методики.pdf`; `отчеты/Обзор_литературы_испр.pdf`; `code/docs/reports/review.pdf`; `Этап 1/review/chapter.md`; `code/docs/review/chapter.md`; `code/README.md`.

- `code/experiments/E01B-level-confirmation/report/summary.csv:157`: `{"config": "9e151a1fd49ccc87", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.005", "rate": "0.00715", "count": "286", "ci_low": "0.006370329132908129", "ci_high": "0.008024324925839103", "ratio": "1.43", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:162`: `{"config": "9e151a1fd49ccc87", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.0005", "rate": "0.000825", "count": "33", "ci_low": "0.0005875314790792301", "ci_high": "0.0011583373243602543", "ratio": "1.65", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:202`: `{"config": "f1d0cd731224ba49", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.005", "rate": "0.0073", "count": "292", "ci_low": "0.006511776805731328", "ci_high": "0.008182848444841385", "ratio": "1.46", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `code/experiments/E01B-level-confirmation/report/summary.csv:207`: `{"config": "f1d0cd731224ba49", "kind": "null", "configuration": "{\"b\":10000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"phi\":0.6,\"seed\":2026111301}", "n": "40000", "variant": "p", "detector": "cusum_0.25", "q": "0.0005", "rate": "0.001", "count": "40", "ci_low": "0.0007345052212407261", "ci_high": "0.0013613299726618188", "ratio": "2.0", "early": "", "detected": "", "detection_rate": "", "detection_ci_low": "", "detection_ci_high": "", "missed": "", "median_delay": ""}`

- `evidence.json#old_level`: `[{"key": "p[:,1,1]<=0.0005", "variant": "mbb", "detector": "cusum_0.5", "q": 0.0005, "N": 20000, "count": 90, "rate": 0.0045, "CI95_Wilson": [0.0036627763775949032, 0.005527531354004781]}, {"key": "p[:,2,1]<=0.0005", "variant": "sb", "detector": "cusum_0.5", "q": 0.0005, "N": 20000, "count": 133, "rate": 0.00665, "CI95_Wilson": [0.005614465219510906, 0.007875016757047527]}, {"key": "p[:,3,1]<=0.0005", "variant": "sieve", "detector": "cusum_0.5", "q": 0.0005, "N": 20000, "count": 23, "rate": 0.00115, "CI95_Wilson": [0.0007664595208507284, 0.0017251348523248564]}]`; полные NPZ-пути в evidence.json.


## A13 — Исходная цена допуска

**собственный эксперимент; положительный вывод чрезмерен**. `отчеты/Отчет_проверка_методики.pdf`: PDF page 29.

> 4. Допуск подтверждается

Следует: При delta.5 заметно теряется мощность. Не следует: Сохранение мощности из подавления безвредных тревог.

Правка: Сохранить пользу и явно указать потерю. Новый опыт: Нет: правка вывода.

Затронутые документы: `отчеты/Отчет_проверка_методики.pdf`; `code/docs/reports/feasibility.pdf`; `code/experiments/E01-feasibility/paper/Отчет_проверка_методики.pdf`; `code/experiments/E01-feasibility/README.md`.

- `evidence.json#old_tolerance`: `[{"key": "p[:,0,1]<=0.0005", "variant": "tol0.25", "detector": "cusum_0.5", "q": 0.0005, "N": 1000, "count": 198, "rate": 0.198, "CI95_Wilson": [0.1744775624311303, 0.22383379969414505]}, {"key": "p[:,1,1]<=0.0005", "variant": "tol0", "detector": "cusum_0.5", "q": 0.0005, "N": 1000, "count": 663, "rate": 0.663, "CI95_Wilson": [0.6331289213315938, 0.6916235554021153]}]`; полные NPZ-пути в evidence.json.


## A14 — Г4 и oracle H

**собственный эксперимент; критерий нарушен в проверенных условиях**. `code/docs/methodology.md`: line 36.

> | Г4. Допуск | Допуск снижает тревоги на безвредных изменениях | доля тревог при δ ≤ допуска снижается меньше чем вдвое по сравнению с нулевым допуском, или мощность при δ ≥ 2·допуска падает больше чем на 10 п. п. | подтверждена на синтетике |

Следует: Oracle paired loss .398; CI выше .10. Не следует: Невозможность любого метода или тест всей сетки.

Правка: Снять общий положительный статус Г4. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/docs/methodology.md`; `code/README.md`; `отчеты/Отчет_проверка_методики.pdf`; `code/docs/reports/feasibility.pdf`; `code/experiments/E01-feasibility/paper/Отчет_проверка_методики.pdf`.

- `code/experiments/mechanism_audit/paired_evidence.csv:149`: `{"group": "H", "condition": "AR1 phi=0.6; signed; finite burn=300; shift delta*observed sd_ref from first monitor hour; bootstrap tol*own sd_ref; noise=gauss; n=2000; H=720; B=4000", "configuration": "{\"b\":4000,\"delta\":0.5,\"h\":720,\"kind\":\"tolerance\",\"n\":2000,\"noise\":\"gauss\",\"seed\":2026111401,\"tol\":0.25}", "noise": "gauss", "delta": "0.5", "n": "1000", "role_a": "power", "role_b": "power", "count_a": "596", "count_b": "994", "config": "7df56c3fb0b1b783", "variant_a": "oracle_tol", "variant_b": "oracle_zero", "detector": "cusum_0.25", "q": "0.005", "difference": "-0.398", "ci_low": "-0.4283532450833535", "ci_high": "-0.36764675491664656", "added": "0", "removed": "398", "loss": "0.398", "loss_ci_low": "0.36810785286312253", "loss_ci_high": "0.4286728058679308"}`


## A15 — Г5 после исправления нормировки

**собственный эксперимент; уровень не удержан**. `code/docs/methodology.md`: line 37.

> | Г5. Медиана по парку | Вычитание медианы убирает ложные тревоги от общего фактора и событий | E\[V] после вычитания > 2α при любом ρ или мощность ниже, чем без вычитания, больше чем на 10 п. п. при ρ ≥ 0,3 | подтверждена на синтетике |

Следует: CUSUM E[V] выше .1 в четырёх ячейках. Не следует: Всё объясняется старой нормировкой; проверена мощность.

Правка: Указать отрицательный C и непроверенную мощность. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/docs/methodology.md`; `code/README.md`; `отчеты/Отчет_проверка_методики.pdf`; `code/docs/reports/feasibility.pdf`; `code/experiments/E01-feasibility/paper/Отчет_проверка_методики.pdf`.

- `code/experiments/E01C-fleet-correction/report/summary.csv:4`: `{"config": "26101670a796a6ff", "kind": "fleet", "configuration": "{\"b\":4000,\"h\":720,\"k\":100,\"kind\":\"fleet\",\"n\":2000,\"normalization\":\"population\",\"rho\":0.6,\"seed\":2026111301}", "n": "1000", "variant": "population", "preprocessing": "median", "detector": "cusum_0.25", "q": "0.0005", "mean_V": "0.365", "bootstrap_low": "0.328", "bootstrap_high": "0.402", "nonzero_parks": "308", "max_V": "4", "p_V_ge_3": "0.006", "hoeffding_upper": "4.235227560204949"}`

- `code/experiments/E01C-fleet-correction/report/summary.csv:8`: `{"config": "4626ff0544034c44", "kind": "fleet", "configuration": "{\"b\":4000,\"h\":720,\"k\":10,\"kind\":\"fleet\",\"n\":2000,\"normalization\":\"population\",\"rho\":0.0,\"seed\":2026111301}", "n": "1000", "variant": "population", "preprocessing": "median", "detector": "cusum_0.25", "q": "0.005", "mean_V": "0.236", "bootstrap_low": "0.207", "bootstrap_high": "0.266", "nonzero_parks": "215", "max_V": "2", "p_V_ge_3": "0.0", "hoeffding_upper": "0.623022756020495"}`

- `code/experiments/E01C-fleet-correction/report/summary.csv:24`: `{"config": "af14c03f282ad530", "kind": "fleet", "configuration": "{\"b\":4000,\"h\":720,\"k\":100,\"kind\":\"fleet\",\"n\":2000,\"normalization\":\"population\",\"rho\":0.0,\"seed\":2026111301}", "n": "1000", "variant": "population", "preprocessing": "median", "detector": "cusum_0.25", "q": "0.0005", "mean_V": "0.377", "bootstrap_low": "0.339", "bootstrap_high": "0.417", "nonzero_parks": "305", "max_V": "3", "p_V_ge_3": "0.005", "hoeffding_upper": "4.24722756020495"}`

- `code/experiments/E01C-fleet-correction/report/summary.csv:40`: `{"config": "fdd3f2848def39ac", "kind": "fleet", "configuration": "{\"b\":4000,\"h\":720,\"k\":10,\"kind\":\"fleet\",\"n\":2000,\"normalization\":\"population\",\"rho\":0.6,\"seed\":2026111301}", "n": "1000", "variant": "population", "preprocessing": "median", "detector": "cusum_0.25", "q": "0.005", "mean_V": "0.226", "bootstrap_low": "0.198", "bootstrap_high": "0.255", "nonzero_parks": "209", "max_V": "2", "p_V_ge_3": "0.0", "hoeffding_upper": "0.6130227560204949"}`


## A16 — Блоки и накопительный максимум

**собственный эксперимент; причина не доказана**. `code/experiments/E01-feasibility/README.md`: line 77.

> истина 44,1, MBB 36,2, AR-sieve 49,1. Блоки опоры нельзя собрать во всплеск сильнее наблюдённого, а

Следует: Испытанные MBB/SB завысили хвост. Не следует: Невозможность любого block-bootstrap из длины всплесков.

Правка: Оставить наблюдение; механизм назвать гипотезой. Новый опыт: Нет: правка вывода.

Затронутые документы: `отчеты/Отчет_проверка_методики.pdf`; `code/docs/reports/feasibility.pdf`; `code/experiments/E01-feasibility/paper/Отчет_проверка_методики.pdf`; `code/README.md`; `code/experiments/E01-feasibility/README.md`.

- `evidence.json#old_level`: `[{"key": "p[:,1,1]<=0.0005", "variant": "mbb", "detector": "cusum_0.5", "q": 0.0005, "N": 20000, "count": 90, "rate": 0.0045, "CI95_Wilson": [0.0036627763775949032, 0.005527531354004781]}, {"key": "p[:,2,1]<=0.0005", "variant": "sb", "detector": "cusum_0.5", "q": 0.0005, "N": 20000, "count": 133, "rate": 0.00665, "CI95_Wilson": [0.005614465219510906, 0.007875016757047527]}, {"key": "p[:,3,1]<=0.0005", "variant": "sieve", "detector": "cusum_0.5", "q": 0.0005, "N": 20000, "count": 23, "rate": 0.00115, "CI95_Wilson": [0.0007664595208507284, 0.0017251348523248564]}]`; полные NPZ-пути в evidence.json.


## A17 — Slow не доказанная неотличимость

**собственный эксперимент; прежнее объяснение снять**. `code/README.md`: line 153.

>   неотличимо от дрейфа. Абсолютную ошибку напрямую калибровать нельзя – это главный вопрос к E03.

Следует: Стационарный null; fitted913/5000 против oracle22/5000. Не следует: Принципиальная невозможность отличить дрейф.

Правка: Назвать недостаточность данной fitted-калибровки. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/README.md`; `code/experiments/E02-calibration-robustness/README.md`.

- `code/experiments/E01D-slow-null-diagnostic/report/summary.csv:4`: `{"config": "60ae579f9ab614c2", "kind": "slow", "configuration": "{\"amplitude\":0.5,\"b\":4000,\"h\":720,\"kind\":\"slow\",\"n\":2000,\"phi\":0.6,\"phi_slow\":0.99,\"seed\":2026111301}", "n": "5000", "variant": "sieve_t", "detector": "cusum_0.25", "q": "0.005", "count": "913", "rate": "0.1826", "ci_low": "0.17213645384060963", "ci_high": "0.19355088335411272", "ratio": "36.52"}`

- `code/experiments/E01D-slow-null-diagnostic/report/summary.csv:8`: `{"config": "60ae579f9ab614c2", "kind": "slow", "configuration": "{\"amplitude\":0.5,\"b\":4000,\"h\":720,\"kind\":\"slow\",\"n\":2000,\"phi\":0.6,\"phi_slow\":0.99,\"seed\":2026111301}", "n": "5000", "variant": "oracle", "detector": "cusum_0.25", "q": "0.005", "count": "22", "rate": "0.0044", "ci_low": "0.002907564752999219", "ci_high": "0.006653381414941403", "ratio": "0.88"}`


## A18 — F: улучшение absolute-loss

**собственный эксперимент; диагностически принят**. `code/experiments/mechanism_audit/SCIENTIFIC_REVIEW.md`: line 11.

> 3. F корректно сохраняет absolute-loss score, добавляя signed-reference информацию генератору. Восстановление среднего до abs согласовано с центрированным fit; скрытого mismatch reviewer не нашёл. t3 latent при q=.005: 67/10000, CI \[.00527963;.00849922], direct877/10000. Улучшение подтверждено, точный уровень не принят. Различие fitted burn200 и DGP/oracle300 раскрыто; сравнение мощности при разных уровнях описательное.

Следует: Latent t3:67/10000 при .005. Не следует: Точный уровень или только absolute-reference алгоритм.

Правка: Раскрыть дополнительную signed ref информацию. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/docs/methodology.md`; `code/README.md`.

- `code/experiments/mechanism_audit/evidence.csv:141`: `{"group": "F", "condition": "AR1 phi=0.6; absolute loss; finite burn=300; multiply signed monitor by scale_change around physical zero then abs; noise=t3; n=2000; H=720; B=4000", "role": "null", "config": "ffecb261243a7a68", "configuration": "{\"b\":4000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"scale_change\":1.0,\"seed\":2026111401}", "variant": "direct_abs_t", "detector": "cusum_0.25", "n": "10000", "q": "0.005", "count": "877", "rate": "0.0877", "ci_low": "0.08231320933706052", "ci_high": "0.09340343571939941", "ratio": "17.54", "tail_exploratory": "0", "kind": "null", "noise": "t3", "delta": "", "scale_change": "1.0", "tol": "0", "null_ci_above_1_5q": "1"}`

- `code/experiments/mechanism_audit/evidence.csv:147`: `{"group": "F", "condition": "AR1 phi=0.6; absolute loss; finite burn=300; multiply signed monitor by scale_change around physical zero then abs; noise=t3; n=2000; H=720; B=4000", "role": "null", "config": "ffecb261243a7a68", "configuration": "{\"b\":4000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"scale_change\":1.0,\"seed\":2026111401}", "variant": "latent_t_then_abs", "detector": "cusum_0.25", "n": "10000", "q": "0.005", "count": "67", "rate": "0.0067", "ci_low": "0.00527963331754198", "ci_high": "0.00849921947496755", "ratio": "1.34", "tail_exploratory": "0", "kind": "null", "noise": "t3", "delta": "", "scale_change": "1.0", "tol": "0", "null_ci_above_1_5q": "0"}`

- `code/experiments/mechanism_audit/evidence.csv:153`: `{"group": "F", "condition": "AR1 phi=0.6; absolute loss; finite burn=300; multiply signed monitor by scale_change around physical zero then abs; noise=t3; n=2000; H=720; B=4000", "role": "null", "config": "ffecb261243a7a68", "configuration": "{\"b\":4000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"scale_change\":1.0,\"seed\":2026111401}", "variant": "oracle_abs", "detector": "cusum_0.25", "n": "10000", "q": "0.005", "count": "43", "rate": "0.0043", "ci_low": "0.003194074401536842", "ci_high": "0.005786621583151935", "ratio": "0.86", "tail_exploratory": "0", "kind": "null", "noise": "t3", "delta": "", "scale_change": "1.0", "tol": "0", "null_ci_above_1_5q": "0"}`


## A19 — G: double bootstrap

**собственный эксперимент; узкая диагностика**. `code/experiments/mechanism_audit/SCIENTIFIC_REVIEW.md`: line 12.

> 4. G: power991→990/1000 и null26→20/4000 при q=.005 подтверждены. Парный CI null-разности включает0. Это Gaussian AR1 nested refit, не Gandy и не полная ARp+t-коррекция. Минимальное adjusted p=.001 исключает q=.0005; ties/grid и около244 task-hours обязательны в интерпретации. Превосходство и точность калибровки не доказаны.

Следует: Gaussian AR1; min adjusted p=.001; около244 task-hours. Не следует: Репликация Gandy, исправленный ARp+t, приёмка .0005.

Правка: Сохранить ties, дискретность и парную неопределённость. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/README.md`; `code/docs/methodology.md`.

- `code/experiments/mechanism_audit/evidence.csv:159`: `{"group": "G", "condition": "AR1 phi=0.6; signed; exact stationary Gaussian initial state; shift delta in true sd from first monitor hour; noise=gauss; n=2000; H=720; B=1999", "role": "power", "config": "2e8b49666474ef23", "configuration": "{\"b\":1999,\"delta\":0.5,\"h\":720,\"kind\":\"power\",\"n\":2000,\"noise\":\"gauss\",\"outer\":999,\"seed\":2026111401}", "variant": "base_same_inner", "detector": "cusum_0.25", "n": "1000", "q": "0.005", "count": "991", "rate": "0.991", "ci_low": "0.982984183834662", "ci_high": "0.9952579393325229", "ratio": "198.2", "tail_exploratory": "0", "kind": "power", "noise": "gauss", "delta": "0.5", "scale_change": "", "tol": "0", "null_ci_above_1_5q": "0"}`

- `code/experiments/mechanism_audit/evidence.csv:163`: `{"group": "G", "condition": "AR1 phi=0.6; signed; exact stationary Gaussian initial state; shift delta in true sd from first monitor hour; noise=gauss; n=2000; H=720; B=1999", "role": "power", "config": "2e8b49666474ef23", "configuration": "{\"b\":1999,\"delta\":0.5,\"h\":720,\"kind\":\"power\",\"n\":2000,\"noise\":\"gauss\",\"outer\":999,\"seed\":2026111401}", "variant": "double_conservative", "detector": "cusum_0.25", "n": "1000", "q": "0.005", "count": "990", "rate": "0.99", "ci_low": "0.9816905311296853", "ci_high": "0.9945592455544707", "ratio": "198.0", "tail_exploratory": "0", "kind": "power", "noise": "gauss", "delta": "0.5", "scale_change": "", "tol": "0", "null_ci_above_1_5q": "0"}`

- `code/experiments/mechanism_audit/evidence.csv:167`: `{"group": "G", "condition": "AR1 phi=0.6; signed; exact stationary Gaussian initial state; shift delta in true sd from first monitor hour; noise=gauss; n=2000; H=720; B=1999", "role": "null", "config": "a01eedf3c2ad22ca", "configuration": "{\"b\":1999,\"delta\":0.0,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"outer\":999,\"seed\":2026111401}", "variant": "base_same_inner", "detector": "cusum_0.25", "n": "4000", "q": "0.005", "count": "26", "rate": "0.0065", "ci_low": "0.0044397068203533615", "ci_high": "0.009507263706582005", "ratio": "1.2999999999999998", "tail_exploratory": "0", "kind": "null", "noise": "gauss", "delta": "0.0", "scale_change": "", "tol": "0", "null_ci_above_1_5q": "0"}`

- `code/experiments/mechanism_audit/evidence.csv:171`: `{"group": "G", "condition": "AR1 phi=0.6; signed; exact stationary Gaussian initial state; shift delta in true sd from first monitor hour; noise=gauss; n=2000; H=720; B=1999", "role": "null", "config": "a01eedf3c2ad22ca", "configuration": "{\"b\":1999,\"delta\":0.0,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"outer\":999,\"seed\":2026111401}", "variant": "double_conservative", "detector": "cusum_0.25", "n": "4000", "q": "0.005", "count": "20", "rate": "0.005", "ci_low": "0.0032391284674616835", "ci_high": "0.007710720389342788", "ratio": "1.0", "tail_exploratory": "0", "kind": "null", "noise": "gauss", "delta": "0.0", "scale_change": "", "tol": "0", "null_ci_above_1_5q": "0"}`

- `code/experiments/mechanism_audit/paired_evidence.csv:111`: `{"group": "G", "condition": "AR1 phi=0.6; signed; exact stationary Gaussian initial state; shift delta in true sd from first monitor hour; noise=gauss; n=2000; H=720; B=1999", "configuration": "{\"b\":1999,\"delta\":0.5,\"h\":720,\"kind\":\"power\",\"n\":2000,\"noise\":\"gauss\",\"outer\":999,\"seed\":2026111401}", "noise": "gauss", "delta": "0.5", "n": "1000", "role_a": "power", "role_b": "power", "count_a": "990", "count_b": "991", "config": "2e8b49666474ef23", "variant_a": "double_conservative", "variant_b": "base_same_inner", "detector": "cusum_0.25", "q": "0.005", "difference": "-0.001", "ci_low": "-0.002959963984540054", "ci_high": "0.000959963984540054", "added": "0", "removed": "1", "loss": "", "loss_ci_low": "", "loss_ci_high": ""}`

- `code/experiments/mechanism_audit/paired_evidence.csv:115`: `{"group": "G", "condition": "AR1 phi=0.6; signed; exact stationary Gaussian initial state; shift delta in true sd from first monitor hour; noise=gauss; n=2000; H=720; B=1999", "configuration": "{\"b\":1999,\"delta\":0.0,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"gauss\",\"outer\":999,\"seed\":2026111401}", "noise": "gauss", "delta": "0.0", "n": "4000", "role_a": "null", "role_b": "null", "count_a": "20", "count_b": "26", "config": "a01eedf3c2ad22ca", "variant_a": "double_conservative", "variant_b": "base_same_inner", "detector": "cusum_0.25", "q": "0.005", "difference": "-0.0015", "ci_low": "-0.003048983789470438", "ci_high": "4.898378947043808e-05", "added": "2", "removed": "8", "loss": "", "loss_ci_low": "", "loss_ci_high": ""}`

- `code/experiments/mechanism_audit/SCIENTIFIC_REVIEW.md` (line 12): 4. G: power991→990/1000 и null26→20/4000 при q=.005 подтверждены. Парный CI null-разности включает0. Это Gaussian AR1 nested refit, не Gandy и не полная ARp+t-коррекция. Минимальное adjusted p=.001 исключает q=.0005; ties/grid и около244 task-hours обязательны в интерпретации. Превосходство и точность калибровки не доказаны.


## A20 — Signed mean и качество прогноза

**методика; смена сигнала меняет гипотезу**. `code/docs/methodology.md`: line 10.

> Парк из $K$ моделей, для модели $k$ в момент $t$ наблюдается ошибка $e_{k,t}$ (абсолютная ошибка

Следует: Рост разброса повышает MAE при нулевом signed mean. Не следует: Замена absolute-loss мониторингом только знакового среднего.

Правка: Согласовать сигнал до переноса методики. Новый опыт: Нет: сначала решение о смысле риска.

Затронутые документы: `code/docs/methodology.md`; `code/README.md`; `отчеты/Обзор_литературы_испр.pdf`; `code/docs/reports/review.pdf`; `Этап 1/review/chapter.md`; `code/docs/review/chapter.md`.

- `code/experiments/mechanism_audit/evidence.csv:141`: `{"group": "F", "condition": "AR1 phi=0.6; absolute loss; finite burn=300; multiply signed monitor by scale_change around physical zero then abs; noise=t3; n=2000; H=720; B=4000", "role": "null", "config": "ffecb261243a7a68", "configuration": "{\"b\":4000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"scale_change\":1.0,\"seed\":2026111401}", "variant": "direct_abs_t", "detector": "cusum_0.25", "n": "10000", "q": "0.005", "count": "877", "rate": "0.0877", "ci_low": "0.08231320933706052", "ci_high": "0.09340343571939941", "ratio": "17.54", "tail_exploratory": "0", "kind": "null", "noise": "t3", "delta": "", "scale_change": "1.0", "tol": "0", "null_ci_above_1_5q": "1"}`

- `code/experiments/mechanism_audit/evidence.csv:147`: `{"group": "F", "condition": "AR1 phi=0.6; absolute loss; finite burn=300; multiply signed monitor by scale_change around physical zero then abs; noise=t3; n=2000; H=720; B=4000", "role": "null", "config": "ffecb261243a7a68", "configuration": "{\"b\":4000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"scale_change\":1.0,\"seed\":2026111401}", "variant": "latent_t_then_abs", "detector": "cusum_0.25", "n": "10000", "q": "0.005", "count": "67", "rate": "0.0067", "ci_low": "0.00527963331754198", "ci_high": "0.00849921947496755", "ratio": "1.34", "tail_exploratory": "0", "kind": "null", "noise": "t3", "delta": "", "scale_change": "1.0", "tol": "0", "null_ci_above_1_5q": "0"}`

- `code/experiments/mechanism_audit/evidence.csv:153`: `{"group": "F", "condition": "AR1 phi=0.6; absolute loss; finite burn=300; multiply signed monitor by scale_change around physical zero then abs; noise=t3; n=2000; H=720; B=4000", "role": "null", "config": "ffecb261243a7a68", "configuration": "{\"b\":4000,\"h\":720,\"kind\":\"null\",\"n\":2000,\"noise\":\"t3\",\"scale_change\":1.0,\"seed\":2026111401}", "variant": "oracle_abs", "detector": "cusum_0.25", "n": "10000", "q": "0.005", "count": "43", "rate": "0.0043", "ci_low": "0.003194074401536842", "ci_high": "0.005786621583151935", "ratio": "0.86", "tail_exploratory": "0", "kind": "null", "noise": "t3", "delta": "", "scale_change": "1.0", "tol": "0", "null_ci_above_1_5q": "0"}`

- `code/experiments/E01M-robust-loss/report/metrics.csv:493`: `{"base": "cbbda7cd6e58293e", "scene": "null", "cohort": "all", "method": "raw/clip3", "nominal_budget": "0.005", "repeats": "20000", "k": "1", "configuration": "{\"base\":\"cbbda7cd6e58293e\",\"group\":\"M\",\"k\":1,\"n\":2000,\"noise\":\"t3\",\"scene\":\"null\"}", "mean_V": "0.00555", "EV_se": "0.0005253319652216912", "EV_normal_low": "0.004520349348165486", "EV_normal_high": "0.006579650651834515", "mean_V_local": "0.00555", "mean_V_global": "0.0", "any_alarm_rate": "0.00555", "any_ci_low": "0.004611075617143757", "any_ci_high": "0.006678828838738108", "found_fraction": "", "detected_count": "0", "premature_local_count": "0", "premature_global_count": "0", "mean_V_with_premature": "0.00555", "conditional_delay_median": "", "global_found_rate": "", "global_conditional_delay_median": "", "mean_injected_loss": "0.0", "mean_loss_through_first_alarm": "0.0", "mean_baseline_context_delta": "0.0", "paired_found_difference_vs_cusum": "", "paired_difference_se": ""}`

- `code/experiments/E01M-robust-loss/report/metrics.csv:601`: `{"base": "cbbda7cd6e58293e", "scene": "dense_025", "cohort": "all", "method": "raw/clip3", "nominal_budget": "0.005", "repeats": "3000", "k": "1", "configuration": "{\"base\":\"cbbda7cd6e58293e\",\"group\":\"M\",\"k\":1,\"n\":2000,\"noise\":\"t3\",\"scene\":\"dense_025\"}", "mean_V": "0.0", "EV_se": "0.0", "EV_normal_low": "0", "EV_normal_high": "0.0", "mean_V_local": "0.0", "mean_V_global": "0.0", "any_alarm_rate": "0.6833333333333333", "any_ci_low": "0.6664620624086811", "any_ci_high": "0.6997356930586994", "found_fraction": "0.6826666666666666", "detected_count": "2048", "premature_local_count": "2", "premature_global_count": "0", "mean_V_with_premature": "0.0006666666666666666", "conditional_delay_median": "260.0", "global_found_rate": "", "global_conditional_delay_median": "", "mean_injected_loss": "135.0", "mean_loss_through_first_alarm": "89.25825", "mean_baseline_context_delta": "0.0", "paired_found_difference_vs_cusum": "0.5006666666666667", "paired_difference_se": "0.00916667121363574"}`

- `code/experiments/E01M-robust-loss/report/metrics.csv:817`: `{"base": "cbbda7cd6e58293e", "scene": "sparse5_025", "cohort": "all", "method": "raw/clip3", "nominal_budget": "0.005", "repeats": "3000", "k": "1", "configuration": "{\"base\":\"cbbda7cd6e58293e\",\"group\":\"M\",\"k\":1,\"n\":2000,\"noise\":\"t3\",\"scene\":\"sparse5_025\"}", "mean_V": "0.0", "EV_se": "0.0", "EV_normal_low": "0", "EV_normal_high": "0.0", "mean_V_local": "0.0", "mean_V_global": "0.0", "any_alarm_rate": "0.008333333333333333", "any_ci_low": "0.005650966062941269", "any_ci_high": "0.012273235183629263", "found_fraction": "0.008", "detected_count": "24", "premature_local_count": "1", "premature_global_count": "0", "mean_V_with_premature": "0.0003333333333333333", "conditional_delay_median": "185.0", "global_found_rate": "", "global_conditional_delay_median": "", "mean_injected_loss": "135.0", "mean_loss_through_first_alarm": "134.316", "mean_baseline_context_delta": "0.0", "paired_found_difference_vs_cusum": "-0.5316666666666666", "paired_difference_se": "0.009111901539047333"}`


## A21 — Медиана скрывает массовое ухудшение

**собственный эксперимент; ограничение выявлено**. `отчеты/Обзор_литературы_испр.pdf`: PDF page 25.

> Вычитание опасно, если деградирует весь парк

Следует: Равный общий фактор устраняется алгебраически. Не следует: Общий сигнал всегда помеха.

Правка: Развести абсолютный и относительный риск. Новый опыт: Нет: правка вывода.

Затронутые документы: `отчеты/Обзор_литературы_испр.pdf`; `code/docs/reports/review.pdf`; `Этап 1/review/chapter.md`; `code/docs/review/chapter.md`; `code/docs/methodology.md`; `code/README.md`.

- `code/experiments/E01K-panel-options/report/metrics.csv:1443`: `{"base": "5d8d1a9efe536431", "scene": "mass100", "cohort": "all", "configuration": "{\"base\":\"5d8d1a9efe536431\",\"group\":\"K\",\"hetero\":true,\"k\":30,\"n\":2000,\"noise\":\"ar03\",\"rho\":0.6,\"scene\":\"mass100\",\"stage\":\"eval\"}", "variant": "raw", "detector": "cusum025", "periods": "400", "k": "30", "q": "0.0016666666666666668", "nominal_fleet_budget": "0.05", "mean_V": "0.0", "EV_se": "0.0", "EV_normal_low": "0.0", "EV_normal_high": "0.0", "any_alarm_rate": "0.9975", "any_ci_low": "0.9859767149241766", "any_ci_high": "0.9995585522131983", "found_fraction": "0.5599166666666666", "premature_count": "0", "detected_count": "6719", "conditional_delay_median": "361.0"}`

- `code/experiments/E01K-panel-options/report/metrics.csv:1467`: `{"base": "5d8d1a9efe536431", "scene": "mass100", "cohort": "all", "configuration": "{\"base\":\"5d8d1a9efe536431\",\"group\":\"K\",\"hetero\":true,\"k\":30,\"n\":2000,\"noise\":\"ar03\",\"rho\":0.6,\"scene\":\"mass100\",\"stage\":\"eval\"}", "variant": "median", "detector": "cusum025", "periods": "400", "k": "30", "q": "0.0016666666666666668", "nominal_fleet_budget": "0.05", "mean_V": "0.0", "EV_se": "0.0", "EV_normal_low": "0.0", "EV_normal_high": "0.0", "any_alarm_rate": "0.1575", "any_ci_low": "0.1250811291822658", "any_ci_high": "0.19643479243672732", "found_fraction": "0.00625", "premature_count": "2", "detected_count": "75", "conditional_delay_median": "387.0"}`

- `code/experiments/E01K-panel-options/report/metrics.csv:2595`: `{"base": "5d8d1a9efe536431", "scene": "null", "cohort": "all", "configuration": "{\"base\":\"5d8d1a9efe536431\",\"group\":\"K\",\"hetero\":true,\"k\":30,\"n\":2000,\"noise\":\"ar03\",\"rho\":0.6,\"scene\":\"null\",\"stage\":\"eval\"}", "variant": "raw", "detector": "cusum025", "periods": "2000", "k": "30", "q": "0.0016666666666666668", "nominal_fleet_budget": "0.05", "mean_V": "0.0335", "EV_se": "0.015566310738739847", "EV_normal_low": "0.0029900309520699032", "EV_normal_high": "0.0640099690479301", "any_alarm_rate": "0.005", "any_ci_low": "0.0027181808584985597", "any_ci_high": "0.009179695949941846", "found_fraction": "", "premature_count": "0", "detected_count": "0", "conditional_delay_median": ""}`

- `code/experiments/E01K-panel-options/report/metrics.csv:2619`: `{"base": "5d8d1a9efe536431", "scene": "null", "cohort": "all", "configuration": "{\"base\":\"5d8d1a9efe536431\",\"group\":\"K\",\"hetero\":true,\"k\":30,\"n\":2000,\"noise\":\"ar03\",\"rho\":0.6,\"scene\":\"null\",\"stage\":\"eval\"}", "variant": "median", "detector": "cusum025", "periods": "2000", "k": "30", "q": "0.0016666666666666668", "nominal_fleet_budget": "0.05", "mean_V": "0.0605", "EV_se": "0.005739019356265128", "EV_normal_low": "0.04925152206172034", "EV_normal_high": "0.07174847793827965", "any_alarm_rate": "0.0575", "any_ci_low": "0.04812031303342549", "any_ci_high": "0.06857627381048334", "found_fraction": "", "premature_count": "0", "detected_count": "0", "conditional_delay_median": ""}`

- `code/experiments/E01C-fleet-correction/report/summary.csv:4`: `{"config": "26101670a796a6ff", "kind": "fleet", "configuration": "{\"b\":4000,\"h\":720,\"k\":100,\"kind\":\"fleet\",\"n\":2000,\"normalization\":\"population\",\"rho\":0.6,\"seed\":2026111301}", "n": "1000", "variant": "population", "preprocessing": "median", "detector": "cusum_0.25", "q": "0.0005", "mean_V": "0.365", "bootstrap_low": "0.328", "bootstrap_high": "0.402", "nonzero_parks": "308", "max_V": "4", "p_V_ge_3": "0.006", "hoeffding_upper": "4.235227560204949"}`

- `code/experiments/E01C-fleet-correction/report/summary.csv:8`: `{"config": "4626ff0544034c44", "kind": "fleet", "configuration": "{\"b\":4000,\"h\":720,\"k\":10,\"kind\":\"fleet\",\"n\":2000,\"normalization\":\"population\",\"rho\":0.0,\"seed\":2026111301}", "n": "1000", "variant": "population", "preprocessing": "median", "detector": "cusum_0.25", "q": "0.005", "mean_V": "0.236", "bootstrap_low": "0.207", "bootstrap_high": "0.266", "nonzero_parks": "215", "max_V": "2", "p_V_ge_3": "0.0", "hoeffding_upper": "0.623022756020495"}`

- `code/experiments/E01C-fleet-correction/report/summary.csv:24`: `{"config": "af14c03f282ad530", "kind": "fleet", "configuration": "{\"b\":4000,\"h\":720,\"k\":100,\"kind\":\"fleet\",\"n\":2000,\"normalization\":\"population\",\"rho\":0.0,\"seed\":2026111301}", "n": "1000", "variant": "population", "preprocessing": "median", "detector": "cusum_0.25", "q": "0.0005", "mean_V": "0.377", "bootstrap_low": "0.339", "bootstrap_high": "0.417", "nonzero_parks": "305", "max_V": "3", "p_V_ge_3": "0.005", "hoeffding_upper": "4.24722756020495"}`

- `code/experiments/E01C-fleet-correction/report/summary.csv:40`: `{"config": "fdd3f2848def39ac", "kind": "fleet", "configuration": "{\"b\":4000,\"h\":720,\"k\":10,\"kind\":\"fleet\",\"n\":2000,\"normalization\":\"population\",\"rho\":0.6,\"seed\":2026111301}", "n": "1000", "variant": "population", "preprocessing": "median", "detector": "cusum_0.25", "q": "0.005", "mean_V": "0.226", "bootstrap_low": "0.198", "bootstrap_high": "0.255", "nonzero_parks": "209", "max_V": "2", "p_V_ge_3": "0.0", "hoeffding_upper": "0.6130227560204949"}`


## A22 — Global null не mixed null

**собственный эксперимент; ограничение выявлено**. `code/experiments/E01K-panel-options/RESULTS.md`: line 5.

> ## Глобальный null не гарантирует контроль при частичном ухудшении

Следует: PCA local10/mass60 повышает ложные локальные тревоги. Не следует: Приёмка всего парка по здоровой панели.

Правка: Добавить границу переноса preprocessing. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/docs/methodology.md`; `code/README.md`; `отчеты/Обзор_литературы_испр.pdf`; `code/docs/reports/review.pdf`; `Этап 1/review/chapter.md`; `code/docs/review/chapter.md`.

- `code/experiments/E01K-panel-options/report/metrics.csv:8943`: `{"base": "d8e77e7286619d40", "scene": "null", "cohort": "all", "configuration": "{\"base\":\"d8e77e7286619d40\",\"group\":\"K\",\"hetero\":false,\"k\":10,\"n\":2000,\"noise\":\"ar03\",\"rho\":0.0,\"scene\":\"null\",\"stage\":\"eval\"}", "variant": "raw", "detector": "mean672", "periods": "2000", "k": "10", "q": "0.005", "nominal_fleet_budget": "0.05", "mean_V": "0.0435", "EV_se": "0.0045622672150007326", "EV_normal_low": "0.03455795625859856", "EV_normal_high": "0.052442043741401434", "any_alarm_rate": "0.0435", "any_ci_low": "0.03540128785854411", "any_ci_high": "0.0533489763092398", "found_fraction": "", "premature_count": "0", "detected_count": "0", "conditional_delay_median": ""}`

- `code/experiments/E01K-panel-options/report/metrics.csv:9015`: `{"base": "d8e77e7286619d40", "scene": "null", "cohort": "all", "configuration": "{\"base\":\"d8e77e7286619d40\",\"group\":\"K\",\"hetero\":false,\"k\":10,\"n\":2000,\"noise\":\"ar03\",\"rho\":0.0,\"scene\":\"null\",\"stage\":\"eval\"}", "variant": "pca_fixed", "detector": "mean672", "periods": "2000", "k": "10", "q": "0.005", "nominal_fleet_budget": "0.05", "mean_V": "0.048", "EV_se": "0.004833185268528401", "EV_normal_low": "0.038526956873684334", "EV_normal_high": "0.05747304312631567", "any_alarm_rate": "0.0475", "any_ci_low": "0.03901402059617837", "any_ci_high": "0.05772090719335553", "found_fraction": "", "premature_count": "0", "detected_count": "0", "conditional_delay_median": ""}`

- `code/experiments/E01K-panel-options/report/metrics.csv:9231`: `{"base": "d8e77e7286619d40", "scene": "mass60", "cohort": "all", "configuration": "{\"base\":\"d8e77e7286619d40\",\"group\":\"K\",\"hetero\":false,\"k\":10,\"n\":2000,\"noise\":\"ar03\",\"rho\":0.0,\"scene\":\"mass60\",\"stage\":\"eval\"}", "variant": "raw", "detector": "mean672", "periods": "400", "k": "10", "q": "0.005", "nominal_fleet_budget": "0.05", "mean_V": "0.0175", "EV_se": "0.006564457728034957", "EV_normal_low": "0.0046336628530514856", "EV_normal_high": "0.030366337146948516", "any_alarm_rate": "1.0", "any_ci_low": "0.9904877056657034", "any_ci_high": "0.9999999999999999", "found_fraction": "1.0", "premature_count": "0", "detected_count": "2400", "conditional_delay_median": "491.0"}`

- `code/experiments/E01K-panel-options/report/metrics.csv:9303`: `{"base": "d8e77e7286619d40", "scene": "mass60", "cohort": "all", "configuration": "{\"base\":\"d8e77e7286619d40\",\"group\":\"K\",\"hetero\":false,\"k\":10,\"n\":2000,\"noise\":\"ar03\",\"rho\":0.0,\"scene\":\"mass60\",\"stage\":\"eval\"}", "variant": "pca_fixed", "detector": "mean672", "periods": "400", "k": "10", "q": "0.005", "nominal_fleet_budget": "0.05", "mean_V": "0.3475", "EV_se": "0.030317606570612173", "EV_normal_low": "0.28807749112160014", "EV_normal_high": "0.4069225088783998", "any_alarm_rate": "1.0", "any_ci_low": "0.9904877056657034", "any_ci_high": "0.9999999999999999", "found_fraction": "0.97375", "premature_count": "0", "detected_count": "2337", "conditional_delay_median": "491.0"}`

- `code/experiments/E01K-panel-options/report/metrics.csv:9519`: `{"base": "d8e77e7286619d40", "scene": "local10", "cohort": "all", "configuration": "{\"base\":\"d8e77e7286619d40\",\"group\":\"K\",\"hetero\":false,\"k\":10,\"n\":2000,\"noise\":\"ar03\",\"rho\":0.0,\"scene\":\"local10\",\"stage\":\"eval\"}", "variant": "raw", "detector": "mean672", "periods": "400", "k": "10", "q": "0.005", "nominal_fleet_budget": "0.05", "mean_V": "0.055", "EV_se": "0.011413288653790234", "EV_normal_low": "0.03262995423857114", "EV_normal_high": "0.07737004576142886", "any_alarm_rate": "1.0", "any_ci_low": "0.9904877056657034", "any_ci_high": "0.9999999999999999", "found_fraction": "1.0", "premature_count": "0", "detected_count": "400", "conditional_delay_median": "491.0"}`

- `code/experiments/E01K-panel-options/report/metrics.csv:9591`: `{"base": "d8e77e7286619d40", "scene": "local10", "cohort": "all", "configuration": "{\"base\":\"d8e77e7286619d40\",\"group\":\"K\",\"hetero\":false,\"k\":10,\"n\":2000,\"noise\":\"ar03\",\"rho\":0.0,\"scene\":\"local10\",\"stage\":\"eval\"}", "variant": "pca_fixed", "detector": "mean672", "periods": "400", "k": "10", "q": "0.005", "nominal_fleet_budget": "0.05", "mean_V": "0.2025", "EV_se": "0.02302302160467917", "EV_normal_low": "0.15737487765482883", "EV_normal_high": "0.2476251223451712", "any_alarm_rate": "1.0", "any_ci_low": "0.9904877056657034", "any_ci_high": "0.9999999999999999", "found_fraction": "1.0", "premature_count": "0", "detected_count": "400", "conditional_delay_median": "491.0"}`


## A23 — BH не контролирует E[V]

**методика; различать меры**. `отчеты/Обзор_литературы_испр.pdf`: PDF page 22.

> Процедура Бенджамини–Хохберга (BH) контролирует долю ложных обнаружений

Следует: BH относится к FDR при предпосылках. Не следует: Гарантия бюджета числа ложных тревог.

Правка: Основной E[V] оставить за Bonferroni с валидными p. Новый опыт: Нет: правка вывода.

Затронутые документы: `отчеты/Обзор_литературы_испр.pdf`; `code/docs/reports/review.pdf`; `Этап 1/review/chapter.md`; `code/docs/review/chapter.md`; `code/docs/methodology.md`; `code/README.md`.

- `code/docs/methodology.md` (line 22): моделями, если p-значения валидны. $\alpha$ = 0,05 на парк за период.


## A24 — I и L: oracle не fitted

**собственный эксперимент; поисковый контраст**. `code/experiments/E01I-detector-portfolio/RESULTS.md`: line 3.

> Завершено: 2400 частей, 120000 периодов, включая32000 train. Протокол README не изменён. \[Полная сводка](report/REPORT.md), \[все строки](report/metrics.csv), \[техническая проверка](../breadth_audit/validation.json). Пороги обучены на независимой выборке известного DGP; это диагностическая unconditional-калибровка, а не эксплуатационная оценка порога по одной опоре.

Следует: Различия скоров при known-DGP обучении. Не следует: Reference-only калибратор из успешного oracle.

Правка: Разделить экспериментальные режимы I/J/K и L. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/README.md`; `code/docs/methodology.md`.

- `code/experiments/E01I-detector-portfolio/report/metrics.csv:1731`: `{"base": "02b7ff05f2975dd8", "scene": "null", "cohort": "all", "configuration": "{\"base\":\"02b7ff05f2975dd8\",\"group\":\"I\",\"k\":1,\"n\":2000,\"noise\":\"t3\",\"scene\":\"null\",\"stage\":\"eval\"}", "variant": "raw", "detector": "cusum025", "periods": "4000", "k": "1", "q": "0.005", "nominal_fleet_budget": "0.005", "mean_V": "0.007", "EV_se": "0.0013184022702257964", "EV_normal_low": "0.00441593155035744", "EV_normal_high": "0.00958406844964256", "any_alarm_rate": "0.007", "any_ci_low": "0.004847586613478226", "any_ci_high": "0.01009842447016744", "found_fraction": "", "premature_count": "0", "detected_count": "0", "conditional_delay_median": ""}`

- `code/experiments/E01I-detector-portfolio/report/metrics.csv:1753`: `{"base": "02b7ff05f2975dd8", "scene": "null", "cohort": "all", "configuration": "{\"base\":\"02b7ff05f2975dd8\",\"group\":\"I\",\"k\":1,\"n\":2000,\"noise\":\"t3\",\"scene\":\"null\",\"stage\":\"eval\"}", "variant": "raw", "detector": "clipped_cusum", "periods": "4000", "k": "1", "q": "0.005", "nominal_fleet_budget": "0.005", "mean_V": "0.00575", "EV_se": "0.001195655373819411", "EV_normal_low": "0.003406515467313954", "EV_normal_high": "0.008093484532686046", "any_alarm_rate": "0.00575", "any_ci_low": "0.0038346551900529167", "any_ci_high": "0.008613754501817002", "found_fraction": "", "premature_count": "0", "detected_count": "0", "conditional_delay_median": ""}`

- `code/experiments/E01I-detector-portfolio/report/metrics.csv:1803`: `{"base": "02b7ff05f2975dd8", "scene": "step_mid", "cohort": "all", "configuration": "{\"base\":\"02b7ff05f2975dd8\",\"group\":\"I\",\"k\":1,\"n\":2000,\"noise\":\"t3\",\"scene\":\"step_mid\",\"stage\":\"eval\"}", "variant": "raw", "detector": "cusum025", "periods": "1000", "k": "1", "q": "0.005", "nominal_fleet_budget": "0.005", "mean_V": "0.0", "EV_se": "0.0", "EV_normal_low": "0.0", "EV_normal_high": "0.0", "any_alarm_rate": "0.688", "any_ci_low": "0.6586108249018996", "any_ci_high": "0.7159503139075316", "found_fraction": "0.685", "premature_count": "3", "detected_count": "685", "conditional_delay_median": "398.0"}`

- `code/experiments/E01I-detector-portfolio/report/metrics.csv:1825`: `{"base": "02b7ff05f2975dd8", "scene": "step_mid", "cohort": "all", "configuration": "{\"base\":\"02b7ff05f2975dd8\",\"group\":\"I\",\"k\":1,\"n\":2000,\"noise\":\"t3\",\"scene\":\"step_mid\",\"stage\":\"eval\"}", "variant": "raw", "detector": "clipped_cusum", "periods": "1000", "k": "1", "q": "0.005", "nominal_fleet_budget": "0.005", "mean_V": "0.0", "EV_se": "0.0", "EV_normal_low": "0.0", "EV_normal_high": "0.0", "any_alarm_rate": "0.995", "any_ci_low": "0.9883490446266249", "any_ci_high": "0.9978624644726756", "found_fraction": "0.994", "premature_count": "1", "detected_count": "994", "conditional_delay_median": "172.0"}`

- `code/experiments/E01L-calibrator-screen/report/metrics.csv:771`: `{"base": "3a907b4307d70a48", "scene": "null", "cohort": "all", "configuration": "{\"b\":399,\"base\":\"3a907b4307d70a48\",\"group\":\"L\",\"k\":1,\"n\":2000,\"noise\":\"t3\",\"scene\":\"null\",\"stage\":\"fitted\"}", "variant": "arp_t", "detector": "cusum025", "periods": "1200", "k": "1", "q": "0.005", "nominal_fleet_budget": "0.005", "mean_V": "0.08166666666666667", "EV_se": "0.007908843785716988", "EV_normal_low": "0.06616533284666137", "EV_normal_high": "0.09716800048667196", "any_alarm_rate": "0.08166666666666667", "any_ci_low": "0.06747423319116715", "any_ci_high": "0.09852890397978771", "found_fraction": "", "premature_count": "0", "detected_count": "0", "conditional_delay_median": ""}`


## A25 — M: ограниченный скор и редкие потери

**собственный эксперимент; ограничение подтверждено в сценариях**. `code/experiments/E01M-robust-loss/RESULTS.md`: line 18.

> **Падение clip3 с 68.27% до 0.80% относится к одному и тому же методу с одним и тем же обученным нулевым порогом внутри каждой когорты.** Для этого вывода не нужно предполагать равенство фактического уровня разных методов. В независимых когортах: dense .70067/.66467, sparse5 .010/.006; комбинация на sparse5 .93467/.92067. На Gaussian AR(.3) clip3 также меняется с .99567 до .009; на slow с .14433 до .005, на GARCH с .277 до .008.

Следует: При равной сумме потерь clip3 теряет обнаружение. Не следует: Универсальный контроль роста MAE; разнообразие опытов ошибочно.

Правка: Сохранить полезность и цену clipping. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/README.md`; `code/docs/methodology.md`.

- `code/experiments/E01M-robust-loss/report/metrics.csv:493`: `{"base": "cbbda7cd6e58293e", "scene": "null", "cohort": "all", "method": "raw/clip3", "nominal_budget": "0.005", "repeats": "20000", "k": "1", "configuration": "{\"base\":\"cbbda7cd6e58293e\",\"group\":\"M\",\"k\":1,\"n\":2000,\"noise\":\"t3\",\"scene\":\"null\"}", "mean_V": "0.00555", "EV_se": "0.0005253319652216912", "EV_normal_low": "0.004520349348165486", "EV_normal_high": "0.006579650651834515", "mean_V_local": "0.00555", "mean_V_global": "0.0", "any_alarm_rate": "0.00555", "any_ci_low": "0.004611075617143757", "any_ci_high": "0.006678828838738108", "found_fraction": "", "detected_count": "0", "premature_local_count": "0", "premature_global_count": "0", "mean_V_with_premature": "0.00555", "conditional_delay_median": "", "global_found_rate": "", "global_conditional_delay_median": "", "mean_injected_loss": "0.0", "mean_loss_through_first_alarm": "0.0", "mean_baseline_context_delta": "0.0", "paired_found_difference_vs_cusum": "", "paired_difference_se": ""}`

- `code/experiments/E01M-robust-loss/report/metrics.csv:601`: `{"base": "cbbda7cd6e58293e", "scene": "dense_025", "cohort": "all", "method": "raw/clip3", "nominal_budget": "0.005", "repeats": "3000", "k": "1", "configuration": "{\"base\":\"cbbda7cd6e58293e\",\"group\":\"M\",\"k\":1,\"n\":2000,\"noise\":\"t3\",\"scene\":\"dense_025\"}", "mean_V": "0.0", "EV_se": "0.0", "EV_normal_low": "0", "EV_normal_high": "0.0", "mean_V_local": "0.0", "mean_V_global": "0.0", "any_alarm_rate": "0.6833333333333333", "any_ci_low": "0.6664620624086811", "any_ci_high": "0.6997356930586994", "found_fraction": "0.6826666666666666", "detected_count": "2048", "premature_local_count": "2", "premature_global_count": "0", "mean_V_with_premature": "0.0006666666666666666", "conditional_delay_median": "260.0", "global_found_rate": "", "global_conditional_delay_median": "", "mean_injected_loss": "135.0", "mean_loss_through_first_alarm": "89.25825", "mean_baseline_context_delta": "0.0", "paired_found_difference_vs_cusum": "0.5006666666666667", "paired_difference_se": "0.00916667121363574"}`

- `code/experiments/E01M-robust-loss/report/metrics.csv:817`: `{"base": "cbbda7cd6e58293e", "scene": "sparse5_025", "cohort": "all", "method": "raw/clip3", "nominal_budget": "0.005", "repeats": "3000", "k": "1", "configuration": "{\"base\":\"cbbda7cd6e58293e\",\"group\":\"M\",\"k\":1,\"n\":2000,\"noise\":\"t3\",\"scene\":\"sparse5_025\"}", "mean_V": "0.0", "EV_se": "0.0", "EV_normal_low": "0", "EV_normal_high": "0.0", "mean_V_local": "0.0", "mean_V_global": "0.0", "any_alarm_rate": "0.008333333333333333", "any_ci_low": "0.005650966062941269", "any_ci_high": "0.012273235183629263", "found_fraction": "0.008", "detected_count": "24", "premature_local_count": "1", "premature_global_count": "0", "mean_V_with_premature": "0.0003333333333333333", "conditional_delay_median": "185.0", "global_found_rate": "", "global_conditional_delay_median": "", "mean_injected_loss": "135.0", "mean_loss_through_first_alarm": "134.316", "mean_baseline_context_delta": "0.0", "paired_found_difference_vs_cusum": "-0.5316666666666666", "paired_difference_se": "0.009111901539047333"}`


## A26 — J: короткая опора и год

**собственный эксперимент; контекст не восстановленный год**. `code/experiments/E01J-seasonal-options/RESULTS.md`: line 21.

> Годовой профиль **не восстановлен из2000ч**. Fourier-ветка допускает период только при n≥3P; ни2000, ни8000ч не покрывают даже один полный год8760ч. Успех контекста получен за счёт другого источника информации — измеряемой переменной, правильно описывающей нормальную вариацию. Он не переносится автоматически на неизвестный будущий контекст, нелинейный эффект, смену фазы/амплитуды, реальные режимы или ошибку измерения другой природы.

Следует: Наблюдаемый контекст даёт отдельную информацию. Не следует: Годовая сезонность оценена из2000ч.

Правка: Указывать покрытие циклов и доступность контекста. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/docs/methodology.md`; `code/README.md`.

- `code/experiments/E01J-seasonal-options/report/metrics.csv:7779`: `{"base": "55508c78f6ce637e", "scene": "step_mid", "cohort": "all", "configuration": "{\"base\":\"55508c78f6ce637e\",\"group\":\"J\",\"k\":1,\"n\":2000,\"noise\":\"ar03\",\"scene\":\"step_mid\",\"season\":\"year\",\"stage\":\"eval\"}", "variant": "raw", "detector": "cusum025", "periods": "800", "k": "1", "q": "0.005", "nominal_fleet_budget": "0.005", "mean_V": "0.0", "EV_se": "0.0", "EV_normal_low": "0.0", "EV_normal_high": "0.0", "any_alarm_rate": "0.26125", "any_ci_low": "0.2319998819701138", "any_ci_high": "0.29278203141809656", "found_fraction": "0.26125", "premature_count": "0", "detected_count": "209", "conditional_delay_median": "414.0"}`

- `code/experiments/E01J-seasonal-options/report/metrics.csv:7875`: `{"base": "55508c78f6ce637e", "scene": "step_mid", "cohort": "all", "configuration": "{\"base\":\"55508c78f6ce637e\",\"group\":\"J\",\"k\":1,\"n\":2000,\"noise\":\"ar03\",\"scene\":\"step_mid\",\"season\":\"year\",\"stage\":\"eval\"}", "variant": "context", "detector": "cusum025", "periods": "800", "k": "1", "q": "0.005", "nominal_fleet_budget": "0.005", "mean_V": "0.0", "EV_se": "0.0", "EV_normal_low": "0.0", "EV_normal_high": "0.0", "any_alarm_rate": "1.0", "any_ci_low": "0.995221123794324", "any_ci_high": "1.0", "found_fraction": "1.0", "premature_count": "0", "detected_count": "800", "conditional_delay_median": "96.0"}`

- `code/experiments/E01J-seasonal-options/report/metrics.csv:8643`: `{"base": "55508c78f6ce637e", "scene": "null", "cohort": "all", "configuration": "{\"base\":\"55508c78f6ce637e\",\"group\":\"J\",\"k\":1,\"n\":2000,\"noise\":\"ar03\",\"scene\":\"null\",\"season\":\"year\",\"stage\":\"eval\"}", "variant": "raw", "detector": "cusum025", "periods": "3000", "k": "1", "q": "0.005", "nominal_fleet_budget": "0.005", "mean_V": "0.005666666666666667", "EV_se": "0.0013706974340351003", "EV_normal_low": "0.0029800996959578703", "EV_normal_high": "0.008353233637375463", "any_alarm_rate": "0.005666666666666667", "any_ci_low": "0.0035410565832478284", "any_ci_high": "0.00905663185652444", "found_fraction": "", "premature_count": "0", "detected_count": "0", "conditional_delay_median": ""}`

- `code/experiments/E01J-seasonal-options/report/metrics.csv:8739`: `{"base": "55508c78f6ce637e", "scene": "null", "cohort": "all", "configuration": "{\"base\":\"55508c78f6ce637e\",\"group\":\"J\",\"k\":1,\"n\":2000,\"noise\":\"ar03\",\"scene\":\"null\",\"season\":\"year\",\"stage\":\"eval\"}", "variant": "context", "detector": "cusum025", "periods": "3000", "k": "1", "q": "0.005", "nominal_fleet_budget": "0.005", "mean_V": "0.006", "EV_se": "0.001410199591415772", "EV_normal_low": "0.003236008800825087", "EV_normal_high": "0.008763991199174913", "any_alarm_rate": "0.006", "any_ci_low": "0.003798702829958543", "any_ci_high": "0.00946479971066351", "found_fraction": "", "premature_count": "0", "detected_count": "0", "conditional_delay_median": ""}`


## A27 — O: иной null и перенос

**собственный эксперимент; уточнить смысл тревог**. `code/experiments/E01O-context-misspecification/RESULTS.md`: line 23.

> Сдвиг x оставляет здоровый механизм f прежним, но может увеличить безусловный MAE. Например, в линейном сценарии сдвиг x на .6 увеличивает здоровый f на .36 после tau. Поэтому .301125 тревог raw в этой строке **нельзя автоматически назвать нарушением исходной гипотезы неизменного MAE**. Стресс-строки оцениваются относительно контекстного null: «прежний здоровый механизм при новых условиях».

Следует: Прежний механизм при новых условиях. Не следует: Любая raw тревога нарушает неизменный MAE-null.

Правка: Не заменять методику v1 контекстной гипотезой молча. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/docs/methodology.md`; `code/README.md`.

- `code/experiments/E01O-context-misspecification/report/metrics.csv:3`: `{"base": "06b03e28142787b7", "scene": "null", "cohort": "all", "method": "raw/cusum025", "nominal_budget": "0.005", "repeats": "20000", "k": "1", "configuration": "{\"base\":\"06b03e28142787b7\",\"group\":\"O\",\"k\":1,\"link\":\"linear\",\"n\":2000,\"noise\":\"ar03\",\"scene\":\"null\"}", "mean_V": "0.00545", "EV_se": "0.0005206039054994892", "EV_normal_low": "0.004429616345221001", "EV_normal_high": "0.006470383654778999", "mean_V_local": "0.00545", "mean_V_global": "0.0", "any_alarm_rate": "0.00545", "any_ci_low": "0.00452031923317689", "any_ci_high": "0.006569623629916195", "found_fraction": "", "detected_count": "0", "premature_local_count": "0", "premature_global_count": "0", "mean_V_with_premature": "0.00545", "conditional_delay_median": "", "global_found_rate": "", "global_conditional_delay_median": "", "mean_injected_loss": "0.0", "mean_loss_through_first_alarm": "0.0", "mean_baseline_context_delta": "0.0", "paired_found_difference_vs_cusum": "", "paired_difference_se": ""}`

- `code/experiments/E01O-context-misspecification/report/metrics.csv:15`: `{"base": "06b03e28142787b7", "scene": "null", "cohort": "all", "method": "linear_xw/cusum025", "nominal_budget": "0.005", "repeats": "20000", "k": "1", "configuration": "{\"base\":\"06b03e28142787b7\",\"group\":\"O\",\"k\":1,\"link\":\"linear\",\"n\":2000,\"noise\":\"ar03\",\"scene\":\"null\"}", "mean_V": "0.0049", "EV_se": "0.000493772913984282", "EV_normal_low": "0.003932205088590807", "EV_normal_high": "0.005867794911409193", "mean_V_local": "0.0049", "mean_V_global": "0.0", "any_alarm_rate": "0.0049", "any_ci_low": "0.004022757384341803", "any_ci_high": "0.005967396718412997", "found_fraction": "", "detected_count": "0", "premature_local_count": "0", "premature_global_count": "0", "mean_V_with_premature": "0.0049", "conditional_delay_median": "", "global_found_rate": "", "global_conditional_delay_median": "", "mean_injected_loss": "0.0", "mean_loss_through_first_alarm": "0.0", "mean_baseline_context_delta": "0.0", "paired_found_difference_vs_cusum": "", "paired_difference_se": ""}`

- `code/experiments/E01O-context-misspecification/report/metrics.csv:93`: `{"base": "06b03e28142787b7", "scene": "covariate_shift", "cohort": "all", "method": "raw/cusum025", "nominal_budget": "0.005", "repeats": "8000", "k": "1", "configuration": "{\"base\":\"06b03e28142787b7\",\"group\":\"O\",\"k\":1,\"link\":\"linear\",\"n\":2000,\"noise\":\"ar03\",\"scene\":\"covariate_shift\"}", "mean_V": "0.301125", "EV_se": "0.005129267049923768", "EV_normal_low": "0.2910716365821494", "EV_normal_high": "0.31117836341785055", "mean_V_local": "0.301125", "mean_V_global": "0.0", "any_alarm_rate": "0.301125", "any_ci_low": "0.2911698594934556", "any_ci_high": "0.31127104137005995", "found_fraction": "", "detected_count": "0", "premature_local_count": "0", "premature_global_count": "0", "mean_V_with_premature": "0.301125", "conditional_delay_median": "", "global_found_rate": "", "global_conditional_delay_median": "", "mean_injected_loss": "0.0", "mean_loss_through_first_alarm": "0.0", "mean_baseline_context_delta": "0.36", "paired_found_difference_vs_cusum": "", "paired_difference_se": ""}`

- `code/experiments/E01O-context-misspecification/report/metrics.csv:105`: `{"base": "06b03e28142787b7", "scene": "covariate_shift", "cohort": "all", "method": "linear_xw/cusum025", "nominal_budget": "0.005", "repeats": "8000", "k": "1", "configuration": "{\"base\":\"06b03e28142787b7\",\"group\":\"O\",\"k\":1,\"link\":\"linear\",\"n\":2000,\"noise\":\"ar03\",\"scene\":\"covariate_shift\"}", "mean_V": "0.014375", "EV_se": "0.001330889300492821", "EV_normal_low": "0.01176645697103407", "EV_normal_high": "0.01698354302896593", "mean_V_local": "0.014375", "mean_V_global": "0.0", "any_alarm_rate": "0.014375", "any_ci_low": "0.011989975118888942", "any_ci_high": "0.017226178152486435", "found_fraction": "", "detected_count": "0", "premature_local_count": "0", "premature_global_count": "0", "mean_V_with_premature": "0.014375", "conditional_delay_median": "", "global_found_rate": "", "global_conditional_delay_median": "", "mean_injected_loss": "0.0", "mean_loss_through_first_alarm": "0.0", "mean_baseline_context_delta": "0.36", "paired_found_difference_vs_cusum": "", "paired_difference_se": ""}`

- `code/experiments/E01O-context-misspecification/report/metrics.csv:183`: `{"base": "06b03e28142787b7", "scene": "measurement_error", "cohort": "all", "method": "raw/cusum025", "nominal_budget": "0.005", "repeats": "8000", "k": "1", "configuration": "{\"base\":\"06b03e28142787b7\",\"group\":\"O\",\"k\":1,\"link\":\"linear\",\"n\":2000,\"noise\":\"ar03\",\"scene\":\"measurement_error\"}", "mean_V": "0.00625", "EV_se": "0.0008811720862185155", "EV_normal_low": "0.00452290271101171", "EV_normal_high": "0.00797709728898829", "mean_V_local": "0.00625", "mean_V_global": "0.0", "any_alarm_rate": "0.00625", "any_ci_low": "0.004744245938346529", "any_ci_high": "0.008229706551211451", "found_fraction": "", "detected_count": "0", "premature_local_count": "0", "premature_global_count": "0", "mean_V_with_premature": "0.00625", "conditional_delay_median": "", "global_found_rate": "", "global_conditional_delay_median": "", "mean_injected_loss": "0.0", "mean_loss_through_first_alarm": "0.0", "mean_baseline_context_delta": "0.0", "paired_found_difference_vs_cusum": "", "paired_difference_se": ""}`

- `code/experiments/E01O-context-misspecification/report/metrics.csv:195`: `{"base": "06b03e28142787b7", "scene": "measurement_error", "cohort": "all", "method": "linear_xw/cusum025", "nominal_budget": "0.005", "repeats": "8000", "k": "1", "configuration": "{\"base\":\"06b03e28142787b7\",\"group\":\"O\",\"k\":1,\"link\":\"linear\",\"n\":2000,\"noise\":\"ar03\",\"scene\":\"measurement_error\"}", "mean_V": "0.02425", "EV_se": "0.0017199162629308255", "EV_normal_low": "0.020878964124655584", "EV_normal_high": "0.027621035875344417", "mean_V_local": "0.02425", "mean_V_global": "0.0", "any_alarm_rate": "0.02425", "any_ci_low": "0.02110065603987773", "any_ci_high": "0.027856018181706493", "found_fraction": "", "detected_count": "0", "premature_local_count": "0", "premature_global_count": "0", "mean_V_with_premature": "0.02425", "conditional_delay_median": "", "global_found_rate": "", "global_conditional_delay_median": "", "mean_injected_loss": "0.0", "mean_loss_through_first_alarm": "0.0", "mean_baseline_context_delta": "0.0", "paired_found_difference_vs_cusum": "", "paired_difference_se": ""}`


## A28 — N: общий сигнал не локализация

**собственный эксперимент; архитектурная диагностика**. `code/experiments/E01N-two-channel/RESULTS.md`: line 20.

> Общий канал возвращает видимость устойчивого массового роста ошибки, но **не восстанавливает локализацию по моделям**. Короткий общий импульс остаётся трудным; задержка 88 ч превышает его длительность, часть обнаружений возникает уже после импульса. Небольшое увеличение local-found при более строгом пороге возможно из-за уменьшения преждевременных тревог; это не доказательство улучшения мощности при меньшем бюджете.

Следует: Общий канал видит устойчивое массовое ухудшение. Не следует: K обнаруженных моделей либо установленная общая причина.

Правка: Различить global-any, общую заявку и локальные решения. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/docs/methodology.md`; `code/README.md`; `отчеты/Обзор_литературы_испр.pdf`; `code/docs/reports/review.pdf`; `Этап 1/review/chapter.md`; `code/docs/review/chapter.md`.

- `code/experiments/E01N-two-channel/report/metrics.csv:818`: `{"base": "eb7774150c8e2b96", "scene": "null", "cohort": "all", "method": "median/cusum025/local_only", "nominal_budget": "0.05", "repeats": "20000", "k": "30", "configuration": "{\"base\":\"eb7774150c8e2b96\",\"group\":\"N\",\"k\":30,\"n\":2000,\"noise\":\"ar03\",\"rho\":0.6,\"scene\":\"null\"}", "mean_V": "0.04935", "EV_se": "0.001692888705322482", "EV_normal_low": "0.04603193813756793", "EV_normal_high": "0.052668061862432065", "mean_V_local": "0.04935", "mean_V_global": "0.0", "any_alarm_rate": "0.04545", "any_ci_low": "0.0426495626941787", "any_ci_high": "0.04842501728442601", "found_fraction": "", "detected_count": "0", "premature_local_count": "0", "premature_global_count": "0", "mean_V_with_premature": "0.04935", "conditional_delay_median": "", "global_found_rate": "", "global_conditional_delay_median": "", "mean_injected_loss": "0.0", "mean_loss_through_first_alarm": "0.0", "mean_baseline_context_delta": "0.0", "paired_found_difference_vs_cusum": "", "paired_difference_se": ""}`

- `code/experiments/E01N-two-channel/report/metrics.csv:819`: `{"base": "eb7774150c8e2b96", "scene": "null", "cohort": "all", "method": "median/cusum025/dual", "nominal_budget": "0.05", "repeats": "20000", "k": "30", "configuration": "{\"base\":\"eb7774150c8e2b96\",\"group\":\"N\",\"k\":30,\"n\":2000,\"noise\":\"ar03\",\"rho\":0.6,\"scene\":\"null\"}", "mean_V": "0.0501", "EV_se": "0.0016940020608455903", "EV_normal_low": "0.046779755960742644", "EV_normal_high": "0.05342024403925735", "mean_V_local": "0.02435", "mean_V_global": "0.02575", "any_alarm_rate": "0.04585", "any_ci_low": "0.04303742752895447", "any_ci_high": "0.048836998820805375", "found_fraction": "", "detected_count": "0", "premature_local_count": "0", "premature_global_count": "0", "mean_V_with_premature": "0.0501", "conditional_delay_median": "", "global_found_rate": "", "global_conditional_delay_median": "", "mean_injected_loss": "0.0", "mean_loss_through_first_alarm": "0.0", "mean_baseline_context_delta": "0.0", "paired_found_difference_vs_cusum": "", "paired_difference_se": ""}`

- `code/experiments/E01N-two-channel/report/metrics.csv:980`: `{"base": "eb7774150c8e2b96", "scene": "mass100", "cohort": "all", "method": "median/cusum025/local_only", "nominal_budget": "0.05", "repeats": "3000", "k": "30", "configuration": "{\"base\":\"eb7774150c8e2b96\",\"group\":\"N\",\"k\":30,\"n\":2000,\"noise\":\"ar03\",\"rho\":0.6,\"scene\":\"mass100\"}", "mean_V": "0.0", "EV_se": "0.0", "EV_normal_low": "0", "EV_normal_high": "0.0", "mean_V_local": "0.0", "mean_V_global": "0.0", "any_alarm_rate": "0.04533333333333334", "any_ci_low": "0.038452586272197074", "any_ci_high": "0.053376980168699344", "found_fraction": "0.0017777777777777776", "detected_count": "160", "premature_local_count": "4", "premature_global_count": "0", "mean_V_with_premature": "0.0013333333333333333", "conditional_delay_median": "295.5", "global_found_rate": "", "global_conditional_delay_median": "", "mean_injected_loss": "270.0", "mean_loss_through_first_alarm": "269.7594722222222", "mean_baseline_context_delta": "0.0", "paired_found_difference_vs_cusum": "", "paired_difference_se": ""}`

- `code/experiments/E01N-two-channel/report/metrics.csv:981`: `{"base": "eb7774150c8e2b96", "scene": "mass100", "cohort": "all", "method": "median/cusum025/dual", "nominal_budget": "0.05", "repeats": "3000", "k": "30", "configuration": "{\"base\":\"eb7774150c8e2b96\",\"group\":\"N\",\"k\":30,\"n\":2000,\"noise\":\"ar03\",\"rho\":0.6,\"scene\":\"mass100\"}", "mean_V": "0.0", "EV_se": "0.0", "EV_normal_low": "0", "EV_normal_high": "0.0", "mean_V_local": "0.0", "mean_V_global": "0.0", "any_alarm_rate": "1.0", "any_ci_low": "0.9987211512746742", "any_ci_high": "1", "found_fraction": "0.0008666666666666667", "detected_count": "78", "premature_local_count": "2", "premature_global_count": "4", "mean_V_with_premature": "0.002", "conditional_delay_median": "301.0", "global_found_rate": "0.998", "global_conditional_delay_median": "143.0", "mean_injected_loss": "270.0", "mean_loss_through_first_alarm": "269.88584444444444", "mean_baseline_context_delta": "0.0", "paired_found_difference_vs_cusum": "", "paired_difference_se": ""}`


## A29 — Точный PH и PH_RUN

**реализация; подтверждены разные контракты**. `code/fleetcal/detectors.py`: line 6.

> постоянный сдвиг он не видит; min_instances = 30, alpha = 1.

Следует: Python PH parity; kernel PH_RUN alpha1 отдельно. Не следует: PH_RUN тождественен defaults river alpha.9999.

Правка: Назвать параметры обоих вариантов. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/README.md`; `code/experiments/E02-calibration-robustness/README.md`.

- `code/tests/test_river_parity.py` (line 20): def test_page_hinkley_matches_river(mode, seed):

- `code/tests/test_river_parity.py` (line 59): def test_kernel_matches_python_running_mean_variant():


## A30 — ADWIN integration

**реализация; покрытие ограничено тестом**. `code/tests/test_stage1_queue.py`: line 90.

> def test_adwin_e01_integration_matches_direct_river(monkeypatch):

Следует: Использован river ADWIN; сверена интеграция. Не следует: Самостоятельная репликация ADWIN и весь wrapper принят.

Правка: Сослаться на тест и библиотечную реализацию. Новый опыт: Нет: правка вывода.

Затронутые документы: `code/README.md`; `отчеты/Отчет_проверка_методики.pdf`; `code/docs/reports/feasibility.pdf`; `code/experiments/E01-feasibility/paper/Отчет_проверка_методики.pdf`.

- `code/tests/test_stage1_queue.py` (line 90): def test_adwin_e01_integration_matches_direct_river(monkeypatch):

- `code/docs/project/stage1-gap-audit-2026-11-16.md` (line 21): | 4. Методика и согласование, 21–24.11 | Согласованный комплект, методика этапов2–3, подтверждение прототипа и замечания ментора | Методика v1 и план; Timans указан как кандидат прототипа | Подтверждение ментора локально отсутствует; обзор/методика/README/PDF не сведены в один принятый комплект | Передать согласованный минимальный комплект, получить и сохранить решение/замечания ментора и внесённые правки до24.11; не подменять это self-review или отметкой в status.json |


## A31 — AR-sieve предшественники

**литература; глубина чтения ограничена**. `code/docs/research/calibration-literature-2026-11-14/README.md`: line 360.

> Приоритет полного чтения: Capizzi2009, Weiß2018, Mancenido2012; затем сопоставление Gandy/spcadjust, Mathieu и Zago с точными экспериментальными условиями. Особое внимание: finite-horizon вероятность, переоценка всех параметров, класс нулевых процессов, составной допуск, смысл обработки общего фактора.

Следует: Capizzi/Mancenido abstract; Gandy sections в старом каталоге. Не следует: Отсутствие признака в abstract доказывает отличие.

Правка: Отметить непроверенный полный алгоритм. Новый опыт: Не симуляция: адресное чтение первоисточников.

Затронутые документы: `отчеты/Обзор_литературы_испр.pdf`; `code/docs/reports/review.pdf`; `Этап 1/review/chapter.md`; `code/docs/review/chapter.md`.

- `code/docs/research/calibration-literature-2026-11-14/METHOD_COMPARISON.md` (line 49): | [Capizzi–Masarotto 2009](https://www.research.unipd.it/handle/11577/2450625) | Зависимые данные, AR-sieve, оценённые параметры, калибровка карт | Парк ошибок прогнозных моделей, E[V] за календарный период, допуск на риск и действие по модели | Общая bootstrap-калибровка не новая. Полный алгоритм 2009 ещё не прочитан; отсутствие признака в аннотации не означает его отсутствия в статье |

- `code/docs/research/calibration-literature-2026-11-14/README.md` (line 360): Приоритет полного чтения: Capizzi2009, Weiß2018, Mancenido2012; затем сопоставление Gandy/spcadjust, Mathieu и Zago с точными экспериментальными условиями. Особое внимание: finite-horizon вероятность, переоценка всех параметров, класс нулевых процессов, составной допуск, смысл обработки общего фактора.


## A32 — Медиана, bootstrap и допуски имеют предшественников

**литература; новизна не установлена**. `code/docs/research/calibration-literature-2026-11-14/METHOD_COMPARISON.md`: line 51.

> | \[Mathieu et al. 2020](https://arxiv.org/pdf/2010.11826) | Панель зависимых рядов, удаление общего сигнала медианой, выбор IC-pool, блочный bootstrap, CUSUM | Риск прогнозной модели, несущественное ухудшение и конкретный бюджет числа тревог на парк | «Парк + медиана + bootstrap» уже имеет предшественника. Исключение из аналогов только потому, что данные не ML, не устраняет техническое пересечение |

Следует: Mathieu пересекается; допуск есть у Podkopaev/Ramdas. Не следует: ML-контекст сам устраняет техническое пересечение.

Правка: Добавить сравнение методов и смыслов допуска. Новый опыт: Не симуляция: первичные разделы и решение ментора.

Затронутые документы: `отчеты/Обзор_литературы_испр.pdf`; `code/docs/reports/review.pdf`; `Этап 1/review/chapter.md`; `code/docs/review/chapter.md`.

- `code/docs/research/calibration-literature-2026-11-14/README.md` (line 297): **Проверенное место и ограничения:** PDF pp.7–10: общая компонента; Appendix A / Algorithm 1: калибровка под ARL. Прямой технический предшественник панели, не исключать из сравнения из-за иной предметной области.

- `отчеты/Обзор_литературы_испр.pdf` (PDF page 25): Podkopaev и Ramdas (ICLR 2022)

- `code/docs/research/calibration-literature-2026-11-14/README.md` (line 360): Приоритет полного чтения: Capizzi2009, Weiß2018, Mancenido2012; затем сопоставление Gandy/spcadjust, Mathieu и Zago с точными экспериментальными условиями. Особое внимание: finite-horizon вероятность, переоценка всех параметров, класс нулевых процессов, составной допуск, смысл обработки общего фактора.


## A33 — Успех эксперимента не доказывает новизну

**литература/план; логическое обоснование исправить**. `Этап 1/review/chapter.md`: line 347.

> Ожидаемая новизна совпадает с отличиями от прототипа из раздела 1.9 и будет подтверждена только при положительном исходе экспериментов.

Следует: Эксперименты проверяют свойства кандидата. Не следует: Положительный результат сам устанавливает новизну.

Правка: Отделить вклад от проверок осуществимости. Новый опыт: Нет: литературная аргументация.

Затронутые документы: `отчеты/Обзор_литературы_испр.pdf`; `code/docs/reports/review.pdf`; `Этап 1/review/chapter.md`; `code/docs/review/chapter.md`.

- `code/docs/research/calibration-literature-2026-11-14/METHOD_COMPARISON.md` (line 49): | [Capizzi–Masarotto 2009](https://www.research.unipd.it/handle/11577/2450625) | Зависимые данные, AR-sieve, оценённые параметры, калибровка карт | Парк ошибок прогнозных моделей, E[V] за календарный период, допуск на риск и действие по модели | Общая bootstrap-калибровка не новая. Полный алгоритм 2009 ещё не прочитан; отсутствие признака в аннотации не означает его отсутствия в статье |

- `code/docs/research/calibration-literature-2026-11-14/README.md` (line 360): Приоритет полного чтения: Capizzi2009, Weiß2018, Mancenido2012; затем сопоставление Gandy/spcadjust, Mathieu и Zago с точными экспериментальными условиями. Особое внимание: finite-horizon вероятность, переоценка всех параметров, класс нулевых процессов, составной допуск, смысл обработки общего фактора.


## A34 — Четыре шага и ментор

**план; этап не закрыт автоматически**. `code/docs/project/stage1-gap-audit-2026-11-16.md`: line 21.

> | 4. Методика и согласование, 21–24.11 | Согласованный комплект, методика этапов2–3, подтверждение прототипа и замечания ментора | Методика v1 и план; Timans указан как кандидат прототипа | Подтверждение ментора локально отсутствует; обзор/методика/README/PDF не сведены в один принятый комплект | Передать согласованный минимальный комплект, получить и сохранить решение/замечания ментора и внесённые правки до24.11; не подменять это self-review или отметкой в status.json |

Следует: Артефакты существуют; нужно согласование комплекта. Не следует: Self-review или status заменяет ментора.

Правка: Свести комплект и получить решение до24.11. Новый опыт: Нет: документальная работа и согласование.

Затронутые документы: `code/docs/methodology.md`; `code/README.md`; `отчеты/Обзор_литературы_испр.pdf`; `code/docs/reports/review.pdf`; `Этап 1/review/chapter.md`; `code/docs/review/chapter.md`; `отчеты/Отчет_проверка_методики.pdf`; `code/docs/reports/feasibility.pdf`; `code/experiments/E01-feasibility/paper/Отчет_проверка_методики.pdf`.

- `code/docs/project/stage1-gap-audit-2026-11-16.md` (line 21): | 4. Методика и согласование, 21–24.11 | Согласованный комплект, методика этапов2–3, подтверждение прототипа и замечания ментора | Методика v1 и план; Timans указан как кандидат прототипа | Подтверждение ментора локально отсутствует; обзор/методика/README/PDF не сведены в один принятый комплект | Передать согласованный минимальный комплект, получить и сохранить решение/замечания ментора и внесённые правки до24.11; не подменять это self-review или отметкой в status.json |

- `PLAN.md` (line 9): **Предоставленная пользователем спецификация этапа 1 сохраняется:** fixed-reference детектор как непрерывный скор, bootstrap распределения максимума за период без изменений, поправка по парку и заданное среднее число ложных тревог E[V] за период; synthetic feasibility, метрики и каркас пакета. Обсуждение p-value/FWER не заменяет этой основной меры молча. Ровно одна учитываемая тревога на модель за период для основной процедуры. Общий тест «есть изменение хотя бы где-нибудь» не равен выявлению массового изменения и не устанавливает общую причину.

- `code/tests/test_river_parity.py` (line 20): def test_page_hinkley_matches_river(mode, seed):

- `code/tests/test_stage1_queue.py` (line 90): def test_adwin_e01_integration_matches_direct_river(monkeypatch):


## A35 — Исторический статус и optional P

**план; сверять дату и живой status**. `code/README.md`: line 3.

> 15.11.2026: **M–N–O завершены**, 14440/14440, ошибок 0. \[Разбор результатов](experiments/independent_audit/README.md): ограниченный скор пропускает редкие крупные потери; дополнительный хвостовой канал и общий канал парка перспективны, но имеют ограничения. Контекст помогает на прежних условиях, перенос и ошибки измерения остаются проблемой. Три RESULTS.md прошли независимое научное ревью; этап 1 остаётся в доработке, E–H ещё считается. Ниже сохранена история запуска.

Следует: E–H завершены технически и приняты диагностически. Не следует: Положительный P обязателен для отрицательного feasibility.

Правка: Датировать сводку; не ждать победителя. Новый опыт: Нет: исправить статус и завершить согласованный отчёт.

Затронутые документы: `code/README.md`.

- `PLAN.md` (line 11): Этап1 — аналитика и обоснованная осуществимость с установленными ограничениями. Не требуется исправить все отрицательные результаты или доказать универсальную гарантию. Неудача дополнительного E01P не запускает бесконечный поиск до успеха.

- `code/experiments/mechanism_audit/SCIENTIFIC_REVIEW.md` (line 12): 4. G: power991→990/1000 и null26→20/4000 при q=.005 подтверждены. Парный CI null-разности включает0. Это Gaussian AR1 nested refit, не Gandy и не полная ARp+t-коррекция. Минимальное adjusted p=.001 исключает q=.0005; ties/grid и около244 task-hours обязательны в интерпретации. Превосходство и точность калибровки не доказаны.
