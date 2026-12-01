# Документация fleetcal

[Главная](../README.md) · [Пакет](../fleetcal/) · [Эксперименты](../experiments/README.md)

## С чего начать

| Нужно | Документ |
|---|---|
| Понять, что делает надстройка и как устроены данные | [Актуальный метод и Mermaid-карта](method.md) |
| Понять, что уже доказано и проверено без новых данных | [Сводный итог](reports/no-new-data-closure.md), [доказательство и тестовая карта](research/native-score-proof.md) |
| Подать журнал нативных скоров | [Quickstart: формат JSON и команды](project/briefs/native-score-quickstart.md) |
| Узнать, лучше ли метод NannyML/Evidently | [Единый разбор сравнения](reports/native-score-comparison.md) |
| Посмотреть числа, код, версии и ограничения E147 | [Полный отчёт](../experiments/E147-native-library-benchmark/report/REPORT.md) |
| Проверить состояние реального аудита | [Квалификация источников](research/real-null-qualification-2026-11-30.md) |
| Продолжить работу без повторных прогонов | [STATE](project/STATE.md) |
| Спроектировать новый опыт | [Методика](methodology.md), [полевой контракт](project/briefs/field-pilot-contract.md) |

## Пакет

[Экспорты API](../fleetcal/__init__.py) · [периодные ранги](../fleetcal/period.py) · [нативные кандидаты](../fleetcal/candidates.py) · [адаптер журнала](../fleetcal/annotate.py) · [аудит фиксированной политики](../fleetcal/budget_audit.py).

Не смешивать старый внутренний detector/bootstrap прототип с основным контрактом над неизменными внешними скорами. Наличие функции в пакете не означает проверенной полевой гарантии каждого режима.

## Отчёты

- [Сравнение с NannyML/Evidently: короткий итог](reports/native-score-comparison.md).
- [Закрытие проверок без новых реальных данных](reports/no-new-data-closure.md): доказательство, польза/цена и границы вывода.
- [NannyML: выровненные outcomes, отказы и стоимость](../experiments/E147-native-library-benchmark/utility-report/REPORT.md), [команды](../experiments/E147-native-library-benchmark/utility-report/COMMANDS.md).
- [E148: отдельная проверка H720](../experiments/E148-h720-native-score/report/REPORT.md), [команды](../experiments/E148-h720-native-score/report/COMMANDS.md).
- [E147: тот же score, разные калибраторы](../experiments/E147-native-library-benchmark/report/REPORT.md), [команды](../experiments/E147-native-library-benchmark/report/COMMANDS.md).
- [Единый отчёт этапа 1](reports/stage-1.pdf), [приёмка и ограничения этапа 1](reports/stage-1.md).
- [Рабочий отчёт этапа 2](reports/stage-2-progress.md).
- [Каталог всех экспериментов](../experiments/README.md); конкретный отчёт сохраняет собственные предпосылки, горизонт и меру ошибки.

## Планы и история

[Дорожная карта](../PROJECT_PLAN.md) · [план этапа 2 от 20.11](stage2-plan.md) · [последовательный мониторинг](sequential-monitoring.md) · [прежний README](../RESEARCH_HISTORY.md) · [историческая карта E01/E02](research/experiment-map/README.md).

Старые статусы, CUSUM/AR-sieve, медиана и горизонт 720 ч относятся к соответствующим опытам. Для текущего метода приоритетны [контракт от 30.11](method.md) и последние датированные записи STATE; они не переписывают старые протоколы задним числом.
