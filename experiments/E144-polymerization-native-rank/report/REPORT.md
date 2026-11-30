# E144. STOP до сигнала DuPont polymerization

## Результат source gate

Статус: `STOP_BEFORE_SIGNAL`. Измеренный replay не запускался, случайная роль не выбиралась, CSV GET не выполнялся.

Первичное документирование подтвердило физическое происхождение (DuPont industrial batch polymerization reactor), размерность 55 партий × 100 тактов × 10 переменных, отдельные оси batch/time и normal reference IDs 1…36. OpenMV публично рекламирует CSV endpoint, но указывает `Usage restrictions: Unknown`; лицензия и цепочка разрешения правообладателя не найдены.

Причины STOP:

- OpenMV declares usage restrictions Unknown and provides no explicit license
- authorization chain from DuPont/authors to the OpenMV mirror is not documented
- strict no-signal-before-preregistration order was contaminated by a 10-row search-index preview of development batch 1

Поисковый индекс показал только 10 preview-строк development batch 1; ни одна партия пула 17…36 не открывалась, значения не сохранялись и не анализировались. Это всё равно нарушает строгий preregistration gate и записано, а не скрыто.

## Замороженный дизайн, который не активирован

План: development 1…16, одна uniform роль из batches 17…36, `N=20`, `H=100`, 10 process features без `batch_id/time`, River 0.26.1 `MinMaxScaler | HalfSpaceTrees(n_trees=10,height=8,window_size=250,seed=42)`, `score_one` до `learn_one`, независимые deep copies warm development state. Разрешение ранга было бы `1/20=0.05`; равенства должны были входить через `>=`.

Не заявляются anomaly/degradation, полезность, задержка, iid future validity, причинность сырой эксплуатации, FWER, парк или 720 часов. Возобновление E144 запрещено: требуется новый отдельный протокол с явным reuse permission и чистым preregistration gate; источник или параметры здесь не заменяются.

## Проверяемые границы

- `csv_get_requests = 0`;
- `csv_body_bytes_received = 0`;
- `uniform_role_draws = 0`;
- `measured_detector_replays = 0`;
- source-audit SHA-256 `583982acdc7434d760d35c2f99ccca4addf06fdcd8d1e570e26af8d1b2fc4051`;
- preregistration SHA-256 `890e0c4a0d6e3d49f53960f070aacdbc9c4ede5e3654ea5fde4d2bc3556b63d5`;
- protocol SHA-256 `b57cdc450ab310bead80bce5c5c8057d7c775242c0080a29cb6b11265b156643`;
- code SHA-256 `1a8b7ed74936ce1091b8f70dd06b13e134d4fdf8d7d5e8697633ed04c8143273`.
