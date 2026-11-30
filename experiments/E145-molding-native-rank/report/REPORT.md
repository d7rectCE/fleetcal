# E145. STOP metadata gate Stacking Box I

## Результат

Статус: `STOP_BEFORE_SIGNAL`. Лицензия данных прошла: авторский README явно лицензирует data set под CC BY 4.0. Первичная статья документирует physical cycle/part binding, block 90…187 (`running`, day 1, 0.097%, 90 °C) и две curves по 2049 samples с шагом 6 ms.

GitHub API документирует candidate `dataset2.zip`: 8,708,313 bytes, Git blob `f271b73093612d21d153dbbe3f7f7b2457206941`; размер меньше 25 MB. Но ни README, ни API, ни статья не дают явного authored mapping `dataset2.zip ↔ Stacking Box I` и внутреннего member/column schema.

Причины STOP:

- dataset2.zip is not explicitly mapped by author metadata to Stacking Box Data Set I
- no public internal member/column schema identifies the cycle counter and injection-pressure samples
- opening the ZIP to infer that mapping would violate the metadata-first freeze gate

ZIP/CSV GET не выполнялся, preview сигналов не запрашивался, archive members/cycles не открывались, smoke и role draw не выполнялись. До начала работы E145 role receipt отсутствовал; повторной роли нет.

## Неактивированный дизайн

Development cycles 90…119; fixed finite pool 120…187, `N=68`. Intended channel — injection-pressure curve, 2049×6 ms, но он не активирован без точного manifest. River 0.26.1: dev-only fixed scaler и `HalfSpaceTrees(n_trees=10,height=8,window_size=250,seed=42)`, `score_one` до `learn_one`, одна common warm state с independent deep copies.

Плановый tick p: `(1 + # reference complete-cycle maxima >= s_t)/68`; closed p — минимум по 2049 тактам, равный рангу query maximum. Это только finite-pool uniform-role boundary, не conditional p после выбора такта, не independence/future-production/performance/HVAC claim.

## Счётчики и bindings

- ZIP GET: `0`;
- signal bytes: `0`;
- cycles opened: `0`;
- role draws: `0`;
- measured replays: `0`;
- source audit SHA-256 `391b7daec4dcd90a7dc89b0ae55b3579154067f0a6e746d580e4269a49449381`;
- preregistration SHA-256 `a32ee402ed1e78fc30b8a8f2b9946406680fe2b82dd23060324b994798a8d8a2`;
- protocol SHA-256 `dd35f9131126b9fc0965ebb9fb1abd3959bd8d216bde4d969eb79a36129f825c`;
- code SHA-256 `bc415eec10445475ad6c2e18feadd5a7df80b56420c622705d52bbdd76ef76fc`.

E145 нельзя возобновлять или угадывать schema по сигналу. Нужен новый протокол после публикации авторского mapping/manifest; источник и набор здесь не заменяются.
