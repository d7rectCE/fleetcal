# Динамика терминов ML и статистического контроля в OpenAlex

Снимок получен 20.11.2026 с 18:38:33 до 18:38:38 по Екатеринбургу (UTC+05:00). [Годовые числа и нормировка](search_spc_dynamics.csv) · [Ответы API, ссылки и OQL](search_spc_dynamics.json)

## Что именно подсчитано

В одной базе OpenAlex подсчитаны индексированные записи всех типов, включая препринты, по дате публикации от 01.01.2009 до 20.11.2026 включительно. Один агрегированный запрос даёт годовые группы по ключу `publication_year`. Для тематических рядов используется `search.title_and_abstract`, поиск по названиям и аннотациям. Кавычки задают фразу с учётом стемминга OpenAlex. Boolean-выражения сверены с выполненным запросом в `meta.x_query.oql`. Для «concept drift» получен одинаковый ответ через новый параметр и через старый эквивалентный фильтр `title_and_abstract.search`. Отсутствующие годовые группы имеют нулевое число. Суммы возвращённых годовых значений совпадают с общими числами запросов. [Поиск OpenAlex](https://help.openalex.org/api/searching/) · [Группировка OpenAlex](https://help.openalex.org/api/grouping/)

В CSV столбцы `*_per100k_all` показывают число совпадений с запросом на сто тысяч всех записей OpenAlex того же года и того же календарного отсечения. Числитель и знаменатель относятся к одному снимку. Ряд `machine_learning` оставлен как общий ориентир для оценки роста интереса к ML. Для исторического графика используйте 2009–2025 и показывайте 2026 отдельно как неполный год. Большие изменения ежегодного знаменателя, доля записей без аннотаций и пересмотр метаданных влияют на сопоставимость. Например, число всех записей в снимке равно 11 000 598 за 2024, 14 557 294 за 2025 и 18 953 661 за неполный 2026 год. Основную динамику лучше показывать сырыми числами. Панель нормированных значений до 2024 можно использовать как проверку чувствительности.

## Точные запросы

| Ряд | Поисковое выражение, область названия и аннотации | Запрос |
|---|---|---|
| Все записи | без текстового фильтра | [OpenAlex](https://api.openalex.org/works?filter=from_publication_date%3A2009-01-01%2Cto_publication_date%3A2026-11-20&group_by=publication_year&per_page=200) |
| Concept drift | `"concept drift"` | [OpenAlex](https://api.openalex.org/works?filter=from_publication_date%3A2009-01-01%2Cto_publication_date%3A2026-11-20&group_by=publication_year&per_page=200&search.title_and_abstract=%22concept+drift%22) |
| Drift detection | `"drift detection"` | [OpenAlex](https://api.openalex.org/works?filter=from_publication_date%3A2009-01-01%2Cto_publication_date%3A2026-11-20&group_by=publication_year&per_page=200&search.title_and_abstract=%22drift+detection%22) |
| Quickest change detection | `"quickest change detection"` | [OpenAlex](https://api.openalex.org/works?filter=from_publication_date%3A2009-01-01%2Cto_publication_date%3A2026-11-20&group_by=publication_year&per_page=200&search.title_and_abstract=%22quickest+change+detection%22) |
| Statistical process control | `"statistical process control"` | [OpenAlex](https://api.openalex.org/works?filter=from_publication_date%3A2009-01-01%2Cto_publication_date%3A2026-11-20&group_by=publication_year&per_page=200&search.title_and_abstract=%22statistical+process+control%22) |
| Residual control chart(s) или control chart(s) и bootstrap | `"residual control chart" OR "residual control charts" OR (("control chart" OR "control charts") AND bootstrap)` | [OpenAlex](https://api.openalex.org/works?filter=from_publication_date%3A2009-01-01%2Cto_publication_date%3A2026-11-20&group_by=publication_year&per_page=200&search.title_and_abstract=%22residual+control+chart%22+OR+%22residual+control+charts%22+OR+%28%28%22control+chart%22+OR+%22control+charts%22%29+AND+bootstrap%29) |
| Run length и control chart(s) | `"run length" AND ("control chart" OR "control charts")` | [OpenAlex](https://api.openalex.org/works?filter=from_publication_date%3A2009-01-01%2Cto_publication_date%3A2026-11-20&group_by=publication_year&per_page=200&search.title_and_abstract=%22run+length%22+AND+%28%22control+chart%22+OR+%22control+charts%22%29) |
| False discovery rate и control chart(s) | `"false discovery rate" AND ("control chart" OR "control charts")` | [OpenAlex](https://api.openalex.org/works?filter=from_publication_date%3A2009-01-01%2Cto_publication_date%3A2026-11-20&group_by=publication_year&per_page=200&search.title_and_abstract=%22false+discovery+rate%22+AND+%28%22control+chart%22+OR+%22control+charts%22%29) |
| Run length без тематического ограничения | `"run length"` | [OpenAlex](https://api.openalex.org/works?filter=from_publication_date%3A2009-01-01%2Cto_publication_date%3A2026-11-20&group_by=publication_year&per_page=200&search.title_and_abstract=%22run+length%22) |
| Machine learning | `"machine learning"` | [OpenAlex](https://api.openalex.org/works?filter=from_publication_date%3A2009-01-01%2Cto_publication_date%3A2026-11-20&group_by=publication_year&per_page=200&search.title_and_abstract=%22machine+learning%22) |

## Числовые ориентиры

| Ряд | 2009 | 2010 | 2020 | 2024 | 2025 | 2026 до 20.11 |
|---|---:|---:|---:|---:|---:|---:|
| Все записи | 6973848 | 7434851 | 10694066 | 11000598 | 14557294 | 18953661 |
| Concept drift | 74 | 108 | 400 | 657 | 1045 | 1970 |
| Drift detection | 13 | 16 | 144 | 301 | 609 | 1394 |
| Quickest change detection | 7 | 4 | 23 | 25 | 31 | 38 |
| Statistical process control | 341 | 365 | 569 | 541 | 739 | 1008 |
| Residual control chart(s) или control chart(s) и bootstrap | 11 | 8 | 24 | 22 | 22 | 32 |
| Run length и control chart(s) | 67 | 69 | 202 | 207 | 214 | 217 |
| False discovery rate и control chart(s) | 0 | 0 | 1 | 0 | 1 | 4 |

У «concept drift» и «drift detection» сильный прирост числа записей до 2025 года. Слова «statistical process control» и совместная встречаемость «run length» с «control chart(s)» заметны уже в 2009 году. Число записей узкого запроса по остаточным картам и бутстрепу меняется умеренно и с колебаниями. Объединять значения строк сложением нельзя, поскольку одна запись может удовлетворять нескольким запросам. Нулевые годовые значения пересечения FDR и control chart говорят о точности данного текстового совпадения. Они не устанавливают отсутствие работ о множественности в статистическом контроле.

Предлагаемые панели рисунка: три исходные фразы слева и широкая SPC-фраза рядом для масштаба, узкие SPC-запросы по бутстрепу и run length на отдельной шкале, пересечение FDR и chart как отдельные отметки или короткая таблица. Значения на полной логарифмической шкале непригодны для нулей. Подпись к рисунку должна называть базу, снимок, поля поиска, диапазон и ограничение по полноте.

## Почему прежние индикаторы пропускали близкие работы

Проведена адресная проверка девяти известных технических аналогов. Все девять находятся по DOI, а по объединению шести старых фраз в тех же текстовых полях не находится ни один. Объединение четырёх новых SPC-запросов возвращает восемь. Это проверка терминологического покрытия на девяти заранее известных примерах, и её результаты относятся к этому набору и текущему снимку индекса.

Старое объединение использует фразы из журнала 30.10: «concept drift», «drift detection», «online multiple testing», «anytime-valid», «sequential change detection», «quickest change detection». Новые запросы в таблице различают широкую область SPC, технический словарь карт с бутстрепом, время до сигнала и узкое пересечение с FDR. Ни один из девяти аналогов не возвращается по одной широкой фразе «statistical process control», хотя они тематически относятся к этому направлению. Запросы по названиям/DOI и прямые и обратные ссылки дополняют поиск по словам.

[9 DOI](https://api.openalex.org/works?filter=doi%3Ahttps%3A%2F%2Fdoi.org%2F10.1080%2F07408170802120059%7Chttps%3A%2F%2Fdoi.org%2F10.1002%2Fqre.1253%7Chttps%3A%2F%2Fdoi.org%2F10.1002%2Fsjos.12006%7Chttps%3A%2F%2Fdoi.org%2F10.32614%2Frj-2017-014%7Chttps%3A%2F%2Fdoi.org%2F10.1016%2Fj.csda.2018.07.013%7Chttps%3A%2F%2Fdoi.org%2F10.48550%2Farxiv.2010.11826%7Chttps%3A%2F%2Fdoi.org%2F10.1002%2Fasmb.2613%7Chttps%3A%2F%2Fdoi.org%2F10.18637%2Fjss.v113.i07%7Chttps%3A%2F%2Fdoi.org%2F10.3390%2Fbuildings16214440&per_page=50&select=doi%2Cid%2Ctitle%2Cpublication_year%2Cabstract_inverted_index) · [6 исходных фраз](https://api.openalex.org/works?filter=doi%3Ahttps%3A%2F%2Fdoi.org%2F10.1080%2F07408170802120059%7Chttps%3A%2F%2Fdoi.org%2F10.1002%2Fqre.1253%7Chttps%3A%2F%2Fdoi.org%2F10.1002%2Fsjos.12006%7Chttps%3A%2F%2Fdoi.org%2F10.32614%2Frj-2017-014%7Chttps%3A%2F%2Fdoi.org%2F10.1016%2Fj.csda.2018.07.013%7Chttps%3A%2F%2Fdoi.org%2F10.48550%2Farxiv.2010.11826%7Chttps%3A%2F%2Fdoi.org%2F10.1002%2Fasmb.2613%7Chttps%3A%2F%2Fdoi.org%2F10.18637%2Fjss.v113.i07%7Chttps%3A%2F%2Fdoi.org%2F10.3390%2Fbuildings16214440&per_page=50&select=doi%2Cid%2Ctitle%2Cpublication_year%2Cabstract_inverted_index&search.title_and_abstract=%22concept+drift%22+OR+%22drift+detection%22+OR+%22online+multiple+testing%22+OR+%22anytime-valid%22+OR+%22sequential+change+detection%22+OR+%22quickest+change+detection%22) · [4 SPC-запроса](https://api.openalex.org/works?filter=doi%3Ahttps%3A%2F%2Fdoi.org%2F10.1080%2F07408170802120059%7Chttps%3A%2F%2Fdoi.org%2F10.1002%2Fqre.1253%7Chttps%3A%2F%2Fdoi.org%2F10.1002%2Fsjos.12006%7Chttps%3A%2F%2Fdoi.org%2F10.32614%2Frj-2017-014%7Chttps%3A%2F%2Fdoi.org%2F10.1016%2Fj.csda.2018.07.013%7Chttps%3A%2F%2Fdoi.org%2F10.48550%2Farxiv.2010.11826%7Chttps%3A%2F%2Fdoi.org%2F10.1002%2Fasmb.2613%7Chttps%3A%2F%2Fdoi.org%2F10.18637%2Fjss.v113.i07%7Chttps%3A%2F%2Fdoi.org%2F10.3390%2Fbuildings16214440&per_page=50&select=doi%2Cid%2Ctitle%2Cpublication_year%2Cabstract_inverted_index&search.title_and_abstract=%28%22statistical+process+control%22%29+OR+%28%22residual+control+chart%22+OR+%22residual+control+charts%22+OR+%28%28%22control+chart%22+OR+%22control+charts%22%29+AND+bootstrap%29%29+OR+%28%22run+length%22+AND+%28%22control+chart%22+OR+%22control+charts%22%29%29+OR+%28%22false+discovery+rate%22+AND+%28%22control+chart%22+OR+%22control+charts%22%29%29)

| Проверенный аналог | Год в OpenAlex | Аннотация в индексе | Старое объединение | Найдено новыми запросами |
|---|---:|---|---|---|
| [Capizzi–Masarotto 2009](https://doi.org/10.1080/07408170802120059) | 2009 | да | нет | остаточные карты / бутстреп и run length / карты |
| [Mancenido–Barrios 2012](https://doi.org/10.1002/qre.1253) | 2011 | да | нет | остаточные карты / бутстреп и run length / карты |
| [Gandy–Kvaløy 2013](https://doi.org/10.1002/sjos.12006) | 2013 | да | нет | остаточные карты / бутстреп и run length / карты |
| [Gandy–Kvaløy 2017](https://doi.org/10.32614/rj-2017-014) | 2017 | да | нет | остаточные карты / бутстреп |
| [Weiß и др. 2018](https://doi.org/10.1016/j.csda.2018.07.013) | 2018 | нет | нет | остаточные карты / бутстреп и run length / карты |
| [Mathieu и др. 2020 (arXiv)](https://doi.org/10.48550/arxiv.2010.11826) | 2020 | да | нет | остаточные карты / бутстреп |
| [Knoth 2021](https://doi.org/10.1002/asmb.2613) | 2021 | да | нет | run length / карты |
| [Zago 2025 (JSS)](https://doi.org/10.18637/jss.v113.i07) | 2025 | да | нет | run length / карты |
| [Bustamante и др. 2026](https://doi.org/10.3390/buildings16214440) | 2026 | да | нет | нет |

Для Mancenido и Barrios OpenAlex использует год первой электронной публикации 2011. Журнальный выпуск относится к 2012 году. У Weiß и соавторов API не вернул индексированную аннотацию в соответствующей записи. Это свойство снимка индекса. При этом специализированные запросы нашли запись. Возможны альтернативные заглавия и особенности индексирования, поэтому по этому полю нельзя восстановить причину каждого отдельного совпадения. Bustamante и соавторы, опубликованные 06.11.2026, доступны по DOI и показывают ограничение обоих словарей. Ни старое, ни расширенное объединение не находит эту статью. Для самого раннего Capizzi–Masarotto подтверждено обнаружение по остаточным картам и run length.

Счётчики показывают употребление терминов в индексе. Сходство с методикой fleetcal устанавливается по содержанию работ. Старый снимок от 30.10 хранится отдельно в [dynamics.csv](dynamics.csv). Значения двух снимков не склеиваются.

## Воспроизведение

Открыть ссылки «OpenAlex» из таблицы. В ответе API поля {backtick('group_by[].key')} и {backtick('group_by[].count')} содержат год и число записей. Для машинного воспроизведения исторического снимка использовать локальный {backtick('search_spc_dynamics.json')}, поскольку обновлённый API может вернуть другие данные при том же фильтре даты. В снимке сохранены годовые группы, общие числа, URL и OQL для всех рядов, а также результаты адресной проверки DOI.
