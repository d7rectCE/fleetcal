# Журнал поиска

Дата основного поиска: 30.10.2026.

## Подсчёт динамики

OpenAlex, `title_and_abstract.search`, точная фраза, все типы работ, 2010–2026. Запросы: concept drift, drift detection, online multiple testing, anytime-valid, sequential change detection, quickest change detection; контроль machine learning. Результат: `dynamics.csv`. 2026 г. неполный, знаменатель за 2025–2026 гг. не использовать.

Проверка точности: случайная выборка 25 работ 2015–2025 гг., seed 7. По теме: concept drift около 22, drift detection около 19. Запрос model monitoring отвергнут: по теме одна-две работы. Запрос online false discovery rate заменён на online multiple testing.

## Поиск работ

Шесть исследователей (веб, arXiv, OpenAlex, Crossref), затем пять читателей по кластерам и один дополнительный раунд по классике. Заметки: `.workflow-setup/drift-lit-review/research/`.

| Кластер | Вопросы | Строк свидетельств | Комментарий |
|---|---|---|---|
| fleet | В1, В6 | 70 | плюс аудит кода Alibi Detect, Evidently, NannyML, Frouros, River |
| detectors | В2 | 62 | |
| multitest | В3 | 98 | для arXiv 2501.04130 просмотрены цитирующие работы через OpenAlex: одна |
| calibration | В4 | 45 | классика закрыта издателями |
| risk | В5 | 56 | |
| classics | В4, К5 | 30 | открытые копии; Приказ № 107 прочитан |

## Поток отбора

| Этап | Записей |
|---|---|
| Записей после слияния файлов читателей | 151 |
| После удаления дублей и ошибочных ключей | 145 |
| Добавлено при написании (Gregor & Hevner) | 1 |
| Вошло в обзор | см. `refs.csv` |
| Исключено | см. `refs_excluded.csv` |

Причины исключения: текст не открылся и работа не нужна для аргумента; работа не понадобилась для ответа на вопросы.

## Ошибки, найденные при сверке

- arXiv 2211.13098: авторы Poenaru-Olaru et al., а не Pesaranghader.
- arXiv 2010.11826: авторы Mathieu et al., а не Ruiz.
- arXiv 1706.03412: Ishimtsev et al., а не Volkhonskiy; работа исключена.
- Lu & Reynolds 1999: указанный DOI принадлежит другой статье; работа исключена.
- Гибрид годов препринта и публикации исправлен по реестрам.
- CARE: 44 и 51 набор в статье о данных, 45 и 50 в версии v6; указано в обзоре.
- Barnabei et al.: аннотация и текст расходятся, в обзоре взято значение из основного текста.

## Пересчёт таблицы основных запросов, 04.11.2026

OpenAlex API, фильтр `title_and_abstract.search:"<фраза>"`, `publication_year:2024-2026`, точная фраза, все типы работ. Значения заменили в таблице 1.2 прежние (30.10.2026), которые не были записаны в журнал; различие объясняется пополнением индекса.

| Запрос | Найдено |
|---|---|
| concept drift | 3577 |
| alert fatigue | 1075 |
| drift detection | 2278 |
| drift detector | 610 |
| online multiple testing | 14 |
| sequential change detection | 44 |
| block bootstrap | 1438 |
| autocorrelated control chart | 2 |
| harmful shift | 19 |
| when to retrain | 16 |
| model retraining | 1915 |
