# E01C-fleet-correction: автоматическая числовая сводка

Все предусмотренные части проверены по манифесту. Научный вердикт ещё не вынесен.

Полная таблица: [summary.csv](summary.csv). Единица повторения — независимый период/парк.
Для долей: 95% Wilson. Для E[V]: процентильный бутстреп 10 000 независимых парков;
при редких пачках такой интервал ненадёжен, особенно если нет событий. Дополнительно указан
консервативный односторонний 95% Hoeffding upper (0 ≤ V ≤ K). Нулевой эмпирический
интервал не доказывает нулевой риск. Для парного эффекта ресэмплируются пары парков.

Задержка условна на обнаружении после изменения; ранние тревоги и пропуски отдельны.
Одинаковый номинал не означает одинаковый фактический уровень. Превосходство не установлено.

| config | вариант | детектор | q | оценка | 95% интервал |
|---|---|---|---:|---:|---|
| 26101670a796a6ff | population/raw | cusum_0.25 | 0.0005 | 0.273 | [0.101, 0.503] |
| 26101670a796a6ff | population/raw | winmean_168 | 0.0005 | 0.314 | [0.111, 0.571025] |
| 26101670a796a6ff | population/median | cusum_0.25 | 0.0005 | 0.365 | [0.328, 0.402] |
| 26101670a796a6ff | population/median | winmean_168 | 0.0005 | 0.177 | [0.151975, 0.204] |
| 4626ff0544034c44 | population/raw | cusum_0.25 | 0.005 | 0.229 | [0.2, 0.259] |
| 4626ff0544034c44 | population/raw | winmean_168 | 0.005 | 0.107 | [0.087, 0.128] |
| 4626ff0544034c44 | population/median | cusum_0.25 | 0.005 | 0.236 | [0.207, 0.266] |
| 4626ff0544034c44 | population/median | winmean_168 | 0.005 | 0.111 | [0.091, 0.132] |
| 75eac500961611e0 | population/raw | cusum_0.25 | 0.0005 | 0.29 | [0.19, 0.4] |
| 75eac500961611e0 | population/raw | winmean_168 | 0.0005 | 0.12 | [0.05, 0.2] |
| 75eac500961611e0 | population/median | cusum_0.25 | 0.0005 | 0.34 | [0.22, 0.47] |
| 75eac500961611e0 | population/median | winmean_168 | 0.0005 | 0.12 | [0.06, 0.19] |
| 75eac500961611e0 | sample_full/raw | cusum_0.25 | 0.0005 | 0.29 | [0.19, 0.4] |
| 75eac500961611e0 | sample_full/raw | winmean_168 | 0.0005 | 0.12 | [0.05, 0.2] |
| 75eac500961611e0 | sample_full/median | cusum_0.25 | 0.0005 | 0.33 | [0.21, 0.46] |
| 75eac500961611e0 | sample_full/median | winmean_168 | 0.0005 | 0.13 | [0.06, 0.21] |
| 75eac500961611e0 | sample_full_minus_population/raw | cusum_0.25 | 0.0005 | 0 | [0, 0] |
| 75eac500961611e0 | sample_full_minus_population/raw | winmean_168 | 0.0005 | 0 | [0, 0] |
| 75eac500961611e0 | sample_full_minus_population/median | cusum_0.25 | 0.0005 | -0.01 | [-0.05, 0.02] |
| 75eac500961611e0 | sample_full_minus_population/median | winmean_168 | 0.0005 | 0.01 | [0, 0.03] |
| af14c03f282ad530 | population/raw | cusum_0.25 | 0.0005 | 0.393 | [0.354, 0.433] |
| af14c03f282ad530 | population/raw | winmean_168 | 0.0005 | 0.169 | [0.144, 0.195] |
| af14c03f282ad530 | population/median | cusum_0.25 | 0.0005 | 0.377 | [0.339, 0.417] |
| af14c03f282ad530 | population/median | winmean_168 | 0.0005 | 0.159 | [0.135, 0.184] |
| b3cc94f11ae2945d | population/raw | cusum_0.25 | 0.0005 | 0.3 | [0, 0.9] |
| b3cc94f11ae2945d | population/raw | winmean_168 | 0.0005 | 0.68 | [0, 2.03] |
| b3cc94f11ae2945d | population/median | cusum_0.25 | 0.0005 | 0.35 | [0.23, 0.48] |
| b3cc94f11ae2945d | population/median | winmean_168 | 0.0005 | 0.11 | [0.05, 0.18] |
| b3cc94f11ae2945d | sample_full/raw | cusum_0.25 | 0.0005 | 0.3 | [0, 0.9] |
| b3cc94f11ae2945d | sample_full/raw | winmean_168 | 0.0005 | 0.7 | [0, 2.09] |
| b3cc94f11ae2945d | sample_full/median | cusum_0.25 | 0.0005 | 0.35 | [0.23, 0.48] |
| b3cc94f11ae2945d | sample_full/median | winmean_168 | 0.0005 | 0.11 | [0.05, 0.18] |
| b3cc94f11ae2945d | sample_full_minus_population/raw | cusum_0.25 | 0.0005 | 0 | [0, 0] |
| b3cc94f11ae2945d | sample_full_minus_population/raw | winmean_168 | 0.0005 | 0.02 | [0, 0.06] |
| b3cc94f11ae2945d | sample_full_minus_population/median | cusum_0.25 | 0.0005 | 0 | [-0.03, 0.03] |
| b3cc94f11ae2945d | sample_full_minus_population/median | winmean_168 | 0.0005 | 0 | [0, 0] |
| fdd3f2848def39ac | population/raw | cusum_0.25 | 0.005 | 0.086 | [0.046, 0.134] |
| fdd3f2848def39ac | population/raw | winmean_168 | 0.005 | 0.087 | [0.049, 0.132] |
| fdd3f2848def39ac | population/median | cusum_0.25 | 0.005 | 0.226 | [0.198, 0.255] |
| fdd3f2848def39ac | population/median | winmean_168 | 0.005 | 0.102 | [0.084, 0.121] |
