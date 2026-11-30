# E141. Аудит whole-panel ARM maxT при AR(1)

Дата протокола: 29.11.2026, **до любого audit-расчёта**. E138 точно воспроизвёл published ARM S3 Gaussian F1/power, но не проверял FWER при временной зависимости. E140 зафиксировал тот же научный вопрос и завершился единственным timeout `>180 s` без raw и без результата по уровню. E141 меняет только реализацию вычисления, сохраняя DGP, ARM score, размеры, пороги и научные gates E140.

## Что уже проверено → открытый вопрос → отличие → решение

- Проверено: E138 воспроизвёл published S3 F1/power; E140 прошёл smoke, но не породил научных метрик.
- Не закрыто: удерживает ли whole-panel fresh-bank maxT strong coordinate FWER при Gaussian AR(1) и subset-preserving mixed alternative.
- Отличие E141: отдельный ID и RNG tree, канонические целочисленные Wilcoxon/Mood contributions, Numba JIT без cache/fastmath, streaming cumulative sums и перенос рангов индексами вместо материализации переставленных float-массивов.
- Решение: GO только по заранее зафиксированному совместному 95%-му gate двух условных fixed-bank FWER-ячеек. NO-GO означает, что этот конкретный банк/ARM-путь не принят. Timeout/иная ошибка не является результатом по уровню.

## DGP, единица повторения и pairing

Единица — целая iid-панель `N=120`, `d=20`:

`X[t,j] = 0,8 X[t-1,j] + sqrt(1-0,8^2)(sqrt(0,4)G[t] + sqrt(0,6)U[t,j])`.

Начальное состояние стационарно. В mixed-сценарии только координаты `0..2` получают `+1,8` на строках `60..119`; координаты `3..19` побитово совпадают с парной global-null панелью. Банк содержит 3999 полных нулевых панелей, audit — 3000 независимых пар. Банк, audit, четыре перестановочные ветви и development используют непересекающиеся `SeedSequence`-ветви нового root seed `141291106`.

## Неизменный ARM score и каноническая арифметика

Ранги `r=1..120` считаются внутри координаты. Для split `k=10..110` используются математически те же ARM-каналы, что в E138/E140:

- Wilcoxon contribution `c=2r-N-1`, знаменатель `sqrt(k(N-k)(N+1)/3)`;
- Mood contribution `q=3c^2-(N^2-1)`, знаменатель `sqrt(k(N-k) Var(q)/N)`.

Оба contribution целочисленны и имеют нулевую сумму. Одна JIT-функция считает observed, bank и permutations streaming cumulative sums. Симметрия знаменателя для `k` и `N-k`, включая `10/110`, проверяется development-тестом. Канонический score устраняет order-dependent floating noise равных путей; верхний ранг везде использует точное `>=`, ties не удаляются, epsilon не добавляется. Допустимые roundoff-отличия от независимой float-reference E140 фиксируются до audit отдельно для обоих каналов, row и block10.

## Калибровка и сохраняемые величины

Для bank score `M[b,j]`, `D[b]=max_j M[b,j]`:

- raw marginal `p_j=(1+#{b:M[b,j]>=M_j})/4000`;
- maxT adjusted `p_adj_j=(1+#{b:D[b]>=M_j})/4000`;
- fleet `p_fleet=(1+#{b:D[b]>=max_j M_j})/4000`.

Отдельно на каждой audit-панели считаются `B=199` совместных row permutations и 12×10 contiguous block permutations, для global и mixed по независимым ветвям. Row нарушает обменность AR(1), block10 лишь приближённо сохраняет локальную зависимость; это диагностические базы, не часть primary gate.

`raw.npz` сохраняет channel maxima, combined M, raw/maxT/fleet p, все четыре массива permutation maxima и тем самым позволяет независимо восстановить ties и счётчики. Summary хранит SHA-256 bank/audit данных, всех raw-массивов, seed recipe, параметры, timings и gates.

## Пороги и gates

Working alpha `0,04`, nominal `0,05`. Для банка 3999 plus-one whole-panel p допускает соответственно не более 159 и 199 превышений. Bonferroni raw thresholds `0,04/20=0,002` и `0,05/20=0,0025` допускают не более 7 и 9 превышений (верхние ранги 8 и 10).

Primary GO требует одновременно:

1. пререгистрацию с protocol/source/dev SHA-256 до audit;
2. побитовое pairing healthy paths и точное равенство их canonical M;
3. raw/maxT/fleet ранги и `p_adj>=p_raw`, включая ties, восстанавливаются из raw;
4. при `alpha=0,04` 97,5%-я one-sided Clopper–Pearson upper bound global FWER `<=0,05`;
5. такая же bound для healthy-coordinate FWER mixed-сценария `<=0,05`;
6. есть хотя бы одна global false family и хотя бы одно обнаружение altered coordinate;
7. единственный full-run уложился в 180 s, а read-only `--verify` восстановил хеши, p, счётчики и gate.

Две 97,5%-е клеточные границы дают совместную 95%-ю одностороннюю уверенность по union bound. Никаких post-hoc более строгих или мягких ворот нет.

Raw marginal p, maxT adjusted p, fleet p и Bonferroni `E[V]` при 0,04/0,05 отчитываются раздельно. Теория `E[V]` относится к маргинализации по случайному банку; `E[V]` для одного frozen bank — описательная audit-оценка. Primary audit — maxT FWER. Power разных ветвей с разным фактическим FWER только описательна и не доказывает превосходство.

## Development gate, пререгистрация и единственный run

`--prepare` использует только development RNG-ветвь. Он сверяет canonical scorer с независимой E140 float-reference для observed, row и block10 по обоим каналам; проверяет crafted ties, пороги и splits 10/110; затем профилирует укрупнённые 256 bank и 192 paired audit панелей с RNG и всеми четырьмя permutation-ветвями. Audit открывается только при conservative forecast `<=120 s`; иначе создаётся только development STOP и научный audit не запускается.

После успешного профиля `--prepare` создаёт immutable-by-check `preregistration.json` с SHA-256 canonical protocol, `replay.py` и development record. Любое изменение кода или протокола блокирует full-run. Разрешён ровно один bounded full-run; он записывает raw/summary либо failure receipt без уменьшения размеров, смены DGP, уровня или seeds.

Фактический pre-audit development gate прошёл. На 256 bank и 192 paired audit панелях полный профиль с RNG и четырьмя ветвями занял `0,4156 s` после JIT-компиляции `0,7473 s`; linearly extrapolated full-run `7,2403 s`, conservative forecast `1,25× + 5 s = 14,0503 s <= 120 s`. Максимальные абсолютные roundoff-отличия от E140 reference: Wilcoxon `8,88e-16` для observed/row/block10, Mood `1,33e-14` observed, `1,55e-14` row и `1,51e-14` block10. Crafted exact ties, `>=`-счёт, отсутствие epsilon и симметрия splits 10/110 прошли.

Пререгистрация создана до audit: protocol SHA-256 `86f12e81800cbc78cde514db1c8e57cab8a79d8738a47cedd20b56dd29397b9d`, frozen `replay.py` SHA-256 `5660b6176f8e13cb0a96fe65e6104b655d40c05eb9c57394c30c75f5d152d84e`, development SHA-256 `0400462609f25ef278a4c1917eeb4cb23c39590e27359acab37285bd98b2ee6e`.

Команды из `code`:

```powershell
& '.venv/Scripts/python.exe' -X utf8 'experiments/E141-arm-path-audit/replay.py' --prepare
& '.venv/Scripts/python.exe' -X utf8 'experiments/E141-arm-path-audit/replay.py'
& '.venv/Scripts/python.exe' -X utf8 'experiments/E141-arm-path-audit/replay.py' --verify
uvx --offline ruff format --check 'experiments/E141-arm-path-audit/replay.py'
uvx --offline ruff check 'experiments/E141-arm-path-audit/replay.py'
```

## Граница вывода

Это offline synthetic known-DGP проверка whole-panel ARM calibration. Она не является industrial/control claim, online p-value, проверкой готового флага, полевым допуском или результатом по PS1. После GO научно меняется только статус двух заранее заданных эмпирических ячеек этого ARM maxT для заданного AR(1): global null и конкретного mixed healthy subset. Теоретическое strong-FWER утверждение остаётся отдельным и маргинальным по случайному банку и новой панели при subset preservation. После NO-GO эти две ячейки не принимаются в данной постановке. После E141 дальнейший follow-up эксперимент не предлагается.

## Результат

Единственный full-run завершён за `6,4186 s`, read-only `--verify` прошёл. Primary verdict — **GO при working alpha 0,04**:

- global maxT FWER `123/3000 = 0,0410`, 97,5%-я one-sided CP upper `0,048724 <= 0,05`;
- mixed healthy-coordinate maxT FWER `108/3000 = 0,0360`, upper `0,043301 <= 0,05`;
- altered-any обнаружение fresh-bank maxT `2198/3000 = 0,7327`; ненулевые global false families и altered detections есть;
- healthy canonical M, raw p и adjusted p совпали в paired global/mixed точно, `p_adj>=p_raw` выполнено.

Независимый project-reviewer пересчитал все числа и SHA, воспроизвёл данные по seed recipe и подтвердил корректность реализации.

Nominal `0,05` не входил в gate: global FWER `0,0520`, mixed `0,0460`. Row permutation дала FWER `1,0`, block10 — `0,2747` global и `0,1267` mixed при `0,04`; их большая описательная power не является преимуществом при несопоставимом уровне. Полные числа, raw marginal и Bonferroni-ветви приведены в `report/REPORT.md`.

Научное изменение после GO узкое: для заранее заданного Gaussian AR(1) DGP один fixed-bank audit того же whole-panel ARM score эмпирически прошёл две заранее заданные условные FWER-ячейки при пороге `0,04` относительно предела `0,05` — global null и конкретный mixed healthy subset. Это не условное доказательство strong FWER: отдельное теоретическое утверждение о strong coordinate FWER маргинально по случайному банку и новой панели при subset preservation. Результат закрывает вычислительно неоценённый вопрос E140 только для этих двух audit-ячеек и не переносится на иные DGP, поле, готовые флаги или online monitoring. Нового follow-up опыта не предлагается.
