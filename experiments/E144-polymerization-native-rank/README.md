# E144. Нативный rank replay на DuPont polymerization

Дата протокола: 29.11.2026. Протокол записан до получения CSV, выбора случайной роли и измеренного replay. Эксперимент остановлен на source/reuse gate; траектории из CSV не получались и роль `J` не выбиралась.

## Что уже проверено и какой вопрос остался

E142 проверил полезность изменённого прогнозного входа ZeMA, а E143 дал точный конечнопулевый ранг только нативным флагам Page–Hinkley. Открытый вопрос E144 был другим: можно ли дать на каждом из 100 издательских тактов p-value непрерывному родному `HalfSpaceTrees.score_one`, не меняя score, состояние или настройки, для измеренных физических промышленных партий DuPont.

Отличие планировавшегося E144 — один заранее случайно назначенный целый путь среди 20 документированно нормальных физических партий 17…36, development только на партиях 1…16 и точная рандомизация роли условно на фиксированном архиве. Это не iid-перенос на будущие партии, не причинный replay сырой эксплуатации, не FWER и не приёмка парка или 720 часов.

## Source proof и обязательный STOP

До любого CSV GET проверены только публичные документы и индексированная карточка источника.

- Nomikos & MacGregor, *Multivariate SPC Charts for Monitoring Batch Processes*, Technometrics 37(1), 41–59, DOI `10.1080/00401706.1995.10485888`, публичная копия: <https://www.stat.cmu.edu/technometrics/90-00/vol-37-01/v3701041.pdf>. Статья документирует данные DuPont от промышленного batch-polymerization reactor, 55 физических партий, 100 временных интервалов и 10 process variables. Раздел 3 выбирает 36 normal reference batches; Figure 6 первичного документа нумерует in-control reference как партии 1…36.
- Camacho et al., *Confidence limits for contribution plots in multivariate statistical process control using bootstrap estimates*, Analytica Chimica Acta, PII `S0003267016300198`: <https://www.sciencedirect.com/science/article/pii/S0003267016300198>. Раздел Data явно называет batches 1 through 36 NOC и оставшиеся 19 AOC.
- Публичная карточка OpenMV: <https://www.openmv.net/info/polymerization>; заявленный GET endpoint: <https://www.openmv.net/file/polymerization.csv>. Карточка документирует отдельные столбцы `batch_id`, `time`, 10 признаков, 55×100 строк, нормализованные значения и происхождение от DuPont, но одновременно указывает `Usage restrictions: Unknown`.
- Первичная статья на p. 57 уточняет, что использованные industrial data на момент публикации не были доступны и по запросу авторы могли предоставить лишь similar batch data. Карточка OpenMV не даёт лицензии или цепочки разрешения DuPont/авторов на размещение именно этого CSV.
- Поисковая карточка OpenMV до фиксации протокола непреднамеренно отобразила preview первых 10 строк batch 1. CSV GET не выполнялся, тестовый пул 17…36 не раскрыт и значения не сохранялись, но строгая последовательность «никаких сигналов до preregistration» уже нарушена.

Поэтому выполнен fail-closed `STOP_BEFORE_SIGNAL`: локальное использование и повторное использование не подтверждены, авторизация публичного зеркала не доказана, а preregistration gate загрязнён preview development-партии. Источник не заменяется, роль не выбирается, CSV не получается, detector smoke и measured replay не запускаются.

## Замороженный, но не запущенный дизайн

- Физическая единица: целая партия. Development: batches 1…16 в документированном порядке. Фиксированный пул: batches 17…36, `N=20`. `J` должен был быть единственным `secrets.randbelow(20)` через `O_CREAT|O_EXCL`, flush и fsync после preregistration и smoke; reroll запрещён.
- Горизонт `H=100`, издательские aligned normalized ticks. Признаки в порядке схемы: `TempR-1`, `TempR-2`, `TempR-3`, `Press-1`, `Flow-1`, `TempH-1`, `TempC-1`, `Press-2`, `Press-3`, `Flow-2`. `batch_id` и `time` никогда не признаки; label/quality columns запрещены.
- `river==0.26.1`: `MinMaxScaler() | HalfSpaceTrees(n_trees=10, height=8, window_size=250, seed=42)`. На каждом такте строго `score_one(x)` до `learn_one(x)`. Проверка локального исходника River показала, что `Pipeline.score_one` только вызывает `transform_one`, а не `learn_one`; текущий sample не обновляет scaler до своего score. Development обучает один warm state; каждый путь пула должен был начинаться из независимой `deepcopy` этого обученного состояния с тем же clock/model.
- Для роли `j` и такта `t` планировалось `p_jt=(1 + #{k != j: M_k >= s_jt})/20`, где `M_k=max_{1<=u<=100}s_ku` — максимум каждого полного 100-тактового reference-пути. Равенства входят через `>=`. Отдельно сохранялись бы current rank, running minimum p и running maximum score; нерезервный current rank не является последовательным условным p после выбора такта. Минимум по 100 тактам совпадает с рангом полного максимума query-пути и защищён одной uniform-role randomization целых путей.
- Первичный результат одной роли должен был сохраняться до гипотетического перебора. Затем без повторного draw и без повторного measured replay перечислялись бы все 20 ролей, проверялись сетка `1/20`, ties и super-uniformity конечнопулевой рандомизации для `min_{t<=100} p_jt`. Это гарантия только по одной uniform роли среди 20 целых фиксированных путей.
- Никаких claims об anomaly, degradation, detection utility, timeliness, iid future batches, 720 h, FWER или парковой приёмке.

## Воспроизведение STOP

Из `code`:

```powershell
& '.venv/Scripts/python.exe' -X utf8 'experiments/E144-polymerization-native-rank/replay.py' --stop
& '.venv/Scripts/python.exe' -X utf8 'experiments/E144-polymerization-native-rank/replay.py' --verify
& '.venv/Scripts/python.exe' -X utf8 -m pytest -q 'experiments/E144-polymerization-native-rank/test_replay.py'
```

Команда не имеет стадии draw/download/run. Любая попытка продолжить требует нового отдельного протокола с явным разрешением правообладателя/публикатора и новым незагрязнённым preregistration gate; E144 не ослабляется и не переигрывается.

## Отклонения от протокола

До фиксации протокола поисковый индекс показал 10 preview-строк development batch 1. Это записано как самостоятельная причина STOP; тестовые batches 17…36 не открывались.
