# E145. Нативный rank replay на Stacking Box I

Дата протокола: 29.11.2026. Source gate выполнен до любого ZIP/CSV GET, preview сигнала, smoke и случайного выбора роли. Папка E145 и receipt роли до этой проверки отсутствовали.

## Вопрос и отличие

После fail-closed E144 этот отдельный опыт должен был проверить непрерывный родной scalar score River Half-Space Trees на физических injection-molding cycles. В отличие от E143, речь шла не о Page–Hinkley flag, а о p-value на каждом такте нативного `score_one`; в отличие от E144, источник имеет явную data license.

Планировались только Stacking Box Data Set I cycles 90…187: development 90…119, затем фиксированный конечный пул 120…187 из 68 физических деталей/циклов. Гарантия могла относиться только к одной заранее случайно назначенной роли в этом пуле, не к независимым или будущим производственным циклам.

## Metadata gate

Проверены только первичная статья, README и GitHub API metadata; архивы и signal preview не запрашивались.

- Первичная статья: Bogedale et al., *Online Prediction of Molded Part Quality in the Injection Molding Process Using High-Resolution Time Series*, DOI `10.3390/polym15040978`, <https://pmc.ncbi.nlm.nih.gov/articles/PMC9959070/>. Data Availability Statement указывает авторский репозиторий <https://github.com/sc4t1m/scatimdata>.
- Статья документирует отдельный machine cycle counter, однозначную связь process data с физической molded part, два канала machine control — injection-pressure curve и injection-flow curve — по 2049 значений с шагом 6 ms на цикл.
- Table 2 для Stacking Box Data Set I фиксирует один operating block: cycles 90…187, day 1, machine state `running`, average moisture `0.097%`, mold temperature `90 °C`.
- README авторского репозитория, Git blob `8e7e09c51c5d24d998a7ba98a96aaee86e71ddb5`, размер 816 bytes, прямо говорит: “This data set is licensed under a Creative Commons Attribution 4.0 International License”. Это лицензия набора, а не только статьи или кода; локальное исследовательское использование с атрибуцией допустимо.
- GitHub Contents API публично и без аккаунта документирует `dataset2.zip`, размер `8,708,313` bytes, Git blob `f271b73093612d21d153dbbe3f7f7b2457206941`, anonymous download URL <https://raw.githubusercontent.com/sc4t1m/scatimdata/main/dataset2.zip>. Размер меньше лимита 25 MB.

Gate всё же не пройден. README и API называют только `dataset1.zip`, `dataset2.zip`, `dataset3.zip`; они не дают авторского соответствия `dataset2.zip ↔ Stacking Box Data Set I`, manifest внутренних members или column schema. Статья нумерует три набора и описывает канал, но не называет ZIP path или колонку. Считать второй ZIP вторым разделом и угадывать member/column по содержимому означало бы открыть сигнал до точной заморозки source path/schema и заменить доказанную metadata выводом исследователя.

Поэтому E145 имеет статус `STOP_BEFORE_SIGNAL`: ZIP GET 0, signal bytes 0, cycles opened 0, role draws 0, measured replays 0. Источник, архив, channel или pool не заменяются.

## Замороженный, но не активированный дизайн

- Unit: одна физическая molded part / machine cycle. Development `90…119`; pool `120…187`, `N=68`.
- Единственным допустимым кандидатом channel была документированная injection-pressure curve, ожидаемо 2049 тактов по 6 ms. Без авторского archive/member/column manifest этот выбор не активирован; интерполяция, padding, row-order inference и post-hoc alignment запрещены.
- Intended detector: `river==0.26.1`, dev-only `MinMaxScaler`; после fit scaler фиксируется. `HalfSpaceTrees(n_trees=10,height=8,window_size=250,seed=42)` обучается на scaled development, строго `score_one` до `learn_one`. Каждый pool cycle стартует из независимой deep copy одного warm development HST state; scaler в pool не обновляется.
- Planned role: один `secrets.randbelow(68)` через `O_CREAT|O_EXCL`, flush/fsync после preregistration и synthetic smoke, до signal GET; reroll запрещён. Роль не выбиралась.
- Для complete-path maxima `M_k=max_{1<=u<=2049}s_ku` и query score `s_jt`: `p_jt=(1 + #{k != j: M_k >= s_jt})/68`. Равенства входят через `>=`; period p — `min_t p_jt`, равный рангу query maximum. Это exact finite-pool random-role boundary, не conditional p после выбора флага/такта.
- Первичный результат должен был фиксироваться до enumeration. Полный перебор 68 ролей выполнялся бы только по сохранённым derived scores, без нового draw и measured replay, с grid/tie/super-uniform checks. Raw sensor data не сохранялись бы в repo.
- Никаких claims о performance, anomaly/degradation, timeliness, production future, independence, HVAC, FWER или 720 h.

## Воспроизведение STOP

Из `code`:

```powershell
& '.venv/Scripts/python.exe' -X utf8 'experiments/E145-molding-native-rank/source_gate.py' --stop
& '.venv/Scripts/python.exe' -X utf8 'experiments/E145-molding-native-rank/source_gate.py' --verify
& '.venv/Scripts/python.exe' -X utf8 -m pytest -q 'experiments/E145-molding-native-rank/test_source_gate.py'
```

Возобновлять E145 нельзя. Нужен новый отдельный протокол после появления авторского manifest, который явно связывает Stacking Box I с архивом, member и injection-pressure columns; угадывать по сигналу или менять набор запрещено.

## Отклонения

Нет: source gate завершился STOP до signal access и draw.
