# Архивы массивов · E290

В [выпуске данных](https://github.com/d7rectCE/fleetcal/releases/tag/experiments-e290) — 17 независимых ZIP, 4.99 ГиБ. В них 21 846 файлов `.npy` и `.npz` из 36 серий. В [каталоге](../CATALOG.md) они отмечены номерами архивов. Номер ZIP не является номером опыта: например, для E157 нужны несколько частей. Все файлы самой E290 уже в Git.

## Восстановление

Из корня репозитория, Python 3.12. Скрипт проверяет SHA-256 по манифестам из Git, извлекает только запрошенные файлы и не заменяет существующие. При расхождении остановится. Если нужный файл уже есть и проверен, повторно он не загружается. Для одного ZIP нужно до 431 МиБ временного места дополнительно к восстановленным данным.

```bash
python tools/restore_results.py E155B E157
python tools/restore_results.py E157 --check
python tools/restore_results.py --all
python tools/restore_results.py --all --check
```

Если ZIP скачаны заранее, укажите папку с ними: `python tools/restore_results.py E157 --local /path/to/archives`. Для ручной распаковки сверьте [SHA256SUMS](SHA256SUMS), затем распакуйте в корень **чистой копии** проекта. Внутренние пути начинаются с `experiments/`. [Манифест массивов](arrays.tsv) содержит имя ZIP, SHA-256 и путь каждого файла. Загрузка внешних датасетов, локальных кэшей и создание исключённых авторами протоколов промежуточных панелей в эту процедуру не входят.

| Архив | Серии | Файлов | МиБ |
|---|---|---:|---:|
| [fleetcal-01-E149-E153.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-01-E149-E153.zip) | E149, E151, E153 | 2436 | 182.7 |
| [fleetcal-02-E154.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-02-E154.zip) | E154 | 1936 | 430.0 |
| [fleetcal-03-E154-E155.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-03-E154-E155.zip) | E154, E155 | 3184 | 377.0 |
| [fleetcal-04-E155B-E156.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-04-E155B-E156.zip) | E155B, E156 | 6220 | 129.2 |
| [fleetcal-05-E157.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-05-E157.zip) | E157 | 272 | 426.3 |
| [fleetcal-06-E157.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-06-E157.zip) | E157 | 272 | 427.1 |
| [fleetcal-07-E157.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-07-E157.zip) | E157 | 264 | 426.6 |
| [fleetcal-08-E157.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-08-E157.zip) | E157 | 259 | 427.3 |
| [fleetcal-09-E157.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-09-E157.zip) | E157 | 274 | 425.9 |
| [fleetcal-10-E157-E158.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-10-E157-E158.zip) | E157, E158 | 477 | 387.1 |
| [fleetcal-11-E159B-E169.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-11-E159B-E169.zip) | E159B, E160, E161, E165, E166, E168, E169 | 4956 | 322.4 |
| [fleetcal-12-E196-E214.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-12-E196-E214.zip) | E196, E198, E211, E214 | 62 | 283.6 |
| [fleetcal-13-E216-E234.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-13-E216-E234.zip) | E216, E231, E234 | 407 | 206.3 |
| [fleetcal-14-E235-E236.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-14-E235-E236.zip) | E235, E236 | 36 | 162.3 |
| [fleetcal-15-E237-E260.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-15-E237-E260.zip) | E237, E250, E260 | 16 | 215.2 |
| [fleetcal-16-E261-E282.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-16-E261-E282.zip) | E261, E262, E266, E270, E276, E282 | 59 | 146.5 |
| [fleetcal-17-E288-E289.zip](https://github.com/d7rectCE/fleetcal/releases/download/experiments-e290/fleetcal-17-E288-E289.zip) | E288, E289 | 716 | 138.2 |
