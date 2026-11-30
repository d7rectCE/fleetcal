# Проверяемые срезы завершённой очереди I–L

Post-hoc descriptive examples; not a confirmatory selection or equal-attained-level ranking. Full matrices remain in source CSVs; cohorts share oracle train thresholds.

Числа извлечены из сохранённых CSV. Нулевые строки: E[V] и частота; альтернативы: E[V] только по исправным моделям, found — отдельно. Интервалы вероятности любой тревоги нельзя выдавать за интервалы found или E[V] парка.

## Поисковые флаги нулевого уровня

Точечные CI без поправки на весь поиск; числа флагов не являются глобальными тестами. Отсутствие флага не подтверждает точный номинал.

| Блок | Ветка | Номинал | Ячеек | Диапазон E[V] | Нижняя CI > 1,5 номинала |
|---|---|---:|---:|---|---:|
| I | raw | 0.05 | 96 | 0.04025–0.06275 | 0 |
| I | raw | 0.005 | 96 | 0.0015–0.0085 | 0 |
| J | context | 0.05 | 168 | 0.036–0.066667 | 0 |
| J | fourier_covered | 0.05 | 168 | 0.037–0.065667 | 0 |
| J | fourier_short | 0.05 | 168 | 0.037–0.065667 | 0 |
| J | hour | 0.05 | 168 | 0.039–0.064 | 0 |
| J | oracle_profile | 0.05 | 168 | 0.035333–0.065667 | 0 |
| J | raw | 0.05 | 168 | 0.038667–0.065333 | 0 |
| J | context | 0.005 | 168 | 0.0013333–0.0096667 | 0 |
| J | fourier_covered | 0.005 | 168 | 0.0013333–0.010333 | 0 |
| J | fourier_short | 0.005 | 168 | 0.0016667–0.010333 | 0 |
| J | hour | 0.005 | 168 | 0.0016667–0.0093333 | 0 |
| J | oracle_profile | 0.005 | 168 | 0.0013333–0.0096667 | 0 |
| J | raw | 0.005 | 168 | 0.0016667–0.009 | 0 |
| K | leave_one_out | 0.05 | 96 | 0.03–0.065 | 0 |
| K | median | 0.05 | 96 | 0.031–0.064 | 0 |
| K | pca_fixed | 0.05 | 96 | 0.032–0.0685 | 0 |
| K | raw | 0.05 | 96 | 0.015–0.1015 | 0 |
| L | ar1_gaussian | 0.05 | 96 | 0.024167–0.91667 | 67 |
| L | arp_gaussian | 0.05 | 96 | 0.0375–0.88833 | 71 |
| L | arp_t | 0.05 | 96 | 0.036667–0.65917 | 71 |
| L | oracle_unconditional | 0.05 | 96 | 0.034167–0.065833 | 0 |
| L | stationary_block24 | 0.05 | 96 | 0.051667–0.22667 | 72 |
| L | ar1_gaussian | 0.005 | 96 | 0.00083333–0.69333 | 70 |
| L | arp_gaussian | 0.005 | 96 | 0.00083333–0.64667 | 75 |
| L | arp_t | 0.005 | 96 | 0.0016667–0.39417 | 75 |
| L | oracle_unconditional | 0.005 | 96 | 0–0.013333 | 1 |
| L | stationary_block24 | 0.005 | 96 | 0.005–0.1575 | 80 |

## I_t3_scores

| CSV строка | Условия | Сценарий | Ветка | Скор | q | E[V] | Found | Delay |
|---:|---|---|---|---|---:|---:|---:|---:|
| 1731 | {"k": 1, "n": 2000, "noise": "t3"} | null | raw | cusum025 | 0.005 | 0.007 | — | — |
| 1743 | {"k": 1, "n": 2000, "noise": "t3"} | null | raw | mean672 | 0.005 | 0.00575 | — | — |
| 1745 | {"k": 1, "n": 2000, "noise": "t3"} | null | raw | scan_multiscale | 0.005 | 0.00575 | — | — |
| 1753 | {"k": 1, "n": 2000, "noise": "t3"} | null | raw | clipped_cusum | 0.005 | 0.00575 | — | — |
| 1803 | {"k": 1, "n": 2000, "noise": "t3"} | step_mid | raw | cusum025 | 0.005 | 0 | 0.685 | 398.0 |
| 1815 | {"k": 1, "n": 2000, "noise": "t3"} | step_mid | raw | mean672 | 0.005 | 0 | 0.983 | 491.0 |
| 1817 | {"k": 1, "n": 2000, "noise": "t3"} | step_mid | raw | scan_multiscale | 0.005 | 0 | 0.011 | 291.0 |
| 1825 | {"k": 1, "n": 2000, "noise": "t3"} | step_mid | raw | clipped_cusum | 0.005 | 0 | 0.994 | 172.0 |
| 2163 | {"k": 1, "n": 2000, "noise": "t3"} | step_late | raw | cusum025 | 0.005 | 0 | 0.004 | 90.0 |
| 2175 | {"k": 1, "n": 2000, "noise": "t3"} | step_late | raw | mean672 | 0.005 | 0 | 0.028 | 92.0 |
| 2177 | {"k": 1, "n": 2000, "noise": "t3"} | step_late | raw | scan_multiscale | 0.005 | 0 | 0.001 | 18.0 |
| 2185 | {"k": 1, "n": 2000, "noise": "t3"} | step_late | raw | clipped_cusum | 0.005 | 0 | 0.219 | 94.0 |
| 2235 | {"k": 1, "n": 2000, "noise": "t3"} | pulse | raw | cusum025 | 0.005 | 0 | 0.022 | 110.5 |
| 2247 | {"k": 1, "n": 2000, "noise": "t3"} | pulse | raw | mean672 | 0.005 | 0 | 0.04 | 491.0 |
| 2249 | {"k": 1, "n": 2000, "noise": "t3"} | pulse | raw | scan_multiscale | 0.005 | 0 | 0.002 | 167.5 |
| 2257 | {"k": 1, "n": 2000, "noise": "t3"} | pulse | raw | clipped_cusum | 0.005 | 0 | 0.903 | 52.0 |

## J_profiles

| CSV строка | Условия | Сценарий | Ветка | Скор | q | E[V] | Found | Delay |
|---:|---|---|---|---|---:|---:|---:|---:|
| 6482 | {"k": 1, "n": 8000, "noise": "ar03", "season": "multi"} | null | raw | cusum025 | 0.05 | 0.0513333 | — | — |
| 6506 | {"k": 1, "n": 8000, "noise": "ar03", "season": "multi"} | null | hour | cusum025 | 0.05 | 0.0496667 | — | — |
| 6554 | {"k": 1, "n": 8000, "noise": "ar03", "season": "multi"} | null | fourier_covered | cusum025 | 0.05 | 0.0493333 | — | — |
| 6578 | {"k": 1, "n": 8000, "noise": "ar03", "season": "multi"} | null | context | cusum025 | 0.05 | 0.0523333 | — | — |
| 6914 | {"k": 1, "n": 8000, "noise": "ar03", "season": "multi"} | step_mid | raw | cusum025 | 0.05 | 0 | 0.36875 | 333.0 |
| 6938 | {"k": 1, "n": 8000, "noise": "ar03", "season": "multi"} | step_mid | hour | cusum025 | 0.05 | 0 | 0.37 | 343.0 |
| 6986 | {"k": 1, "n": 8000, "noise": "ar03", "season": "multi"} | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 0.3525 | 303.0 |
| 7010 | {"k": 1, "n": 8000, "noise": "ar03", "season": "multi"} | step_mid | context | cusum025 | 0.05 | 0 | 0.99375 | 28.0 |
| 7346 | {"k": 1, "n": 8000, "noise": "ar03", "season": "multi"} | ramp | raw | cusum025 | 0.05 | 0 | 0.3925 | 403.5 |
| 7370 | {"k": 1, "n": 8000, "noise": "ar03", "season": "multi"} | ramp | hour | cusum025 | 0.05 | 0 | 0.3875 | 402.0 |
| 7418 | {"k": 1, "n": 8000, "noise": "ar03", "season": "multi"} | ramp | fourier_covered | cusum025 | 0.05 | 0 | 0.35 | 371.0 |
| 7442 | {"k": 1, "n": 8000, "noise": "ar03", "season": "multi"} | ramp | context | cusum025 | 0.05 | 0 | 0.99375 | 172.0 |
| 7778 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | step_mid | raw | cusum025 | 0.05 | 0 | 0.2975 | 373.5 |
| 7802 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | step_mid | hour | cusum025 | 0.05 | 0 | 0.2975 | 373.5 |
| 7850 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 0.2975 | 374.0 |
| 7874 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | step_mid | context | cusum025 | 0.05 | 0 | 0.99125 | 61.0 |
| 8210 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | ramp | raw | cusum025 | 0.05 | 0 | 0.3225 | 402.5 |
| 8234 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | ramp | hour | cusum025 | 0.05 | 0 | 0.3225 | 402.5 |
| 8282 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | ramp | fourier_covered | cusum025 | 0.05 | 0 | 0.3225 | 402.0 |
| 8306 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | ramp | context | cusum025 | 0.05 | 0 | 0.99375 | 234.0 |
| 8642 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | null | raw | cusum025 | 0.05 | 0.0463333 | — | — |
| 8666 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | null | hour | cusum025 | 0.05 | 0.0473333 | — | — |
| 8714 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | null | fourier_covered | cusum025 | 0.05 | 0.047 | — | — |
| 8738 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | null | context | cusum025 | 0.05 | 0.0463333 | — | — |
| 15554 | {"k": 1, "n": 8000, "noise": "ar03", "season": "month"} | null | raw | cusum025 | 0.05 | 0.0553333 | — | — |
| 15578 | {"k": 1, "n": 8000, "noise": "ar03", "season": "month"} | null | hour | cusum025 | 0.05 | 0.0563333 | — | — |
| 15626 | {"k": 1, "n": 8000, "noise": "ar03", "season": "month"} | null | fourier_covered | cusum025 | 0.05 | 0.0476667 | — | — |
| 15650 | {"k": 1, "n": 8000, "noise": "ar03", "season": "month"} | null | context | cusum025 | 0.05 | 0.0463333 | — | — |
| 15986 | {"k": 1, "n": 8000, "noise": "ar03", "season": "month"} | step_mid | raw | cusum025 | 0.05 | 0 | 0.9175 | 213.0 |
| 16010 | {"k": 1, "n": 8000, "noise": "ar03", "season": "month"} | step_mid | hour | cusum025 | 0.05 | 0 | 0.9175 | 213.0 |
| 16058 | {"k": 1, "n": 8000, "noise": "ar03", "season": "month"} | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 0.9925 | 45.0 |
| 16082 | {"k": 1, "n": 8000, "noise": "ar03", "season": "month"} | step_mid | context | cusum025 | 0.05 | 0 | 0.9925 | 44.0 |
| 16418 | {"k": 1, "n": 8000, "noise": "ar03", "season": "month"} | ramp | raw | cusum025 | 0.05 | 0 | 0.86 | 305.0 |
| 16442 | {"k": 1, "n": 8000, "noise": "ar03", "season": "month"} | ramp | hour | cusum025 | 0.05 | 0 | 0.86125 | 304.0 |
| 16490 | {"k": 1, "n": 8000, "noise": "ar03", "season": "month"} | ramp | fourier_covered | cusum025 | 0.05 | 0 | 0.99375 | 205.0 |
| 16514 | {"k": 1, "n": 8000, "noise": "ar03", "season": "month"} | ramp | context | cusum025 | 0.05 | 0 | 0.99125 | 203.0 |

## J_year_rare

| CSV строка | Условия | Сценарий | Ветка | Скор | q | E[V] | Found | Delay |
|---:|---|---|---|---|---:|---:|---:|---:|
| 7779 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | step_mid | raw | cusum025 | 0.005 | 0 | 0.26125 | 414.0 |
| 7875 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | step_mid | context | cusum025 | 0.005 | 0 | 1 | 96.0 |
| 8211 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | ramp | raw | cusum025 | 0.005 | 0 | 0.2975 | 438.0 |
| 8307 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | ramp | context | cusum025 | 0.005 | 0 | 1 | 277.0 |
| 8643 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | null | raw | cusum025 | 0.005 | 0.00566667 | — | — |
| 8739 | {"k": 1, "n": 2000, "noise": "ar03", "season": "year"} | null | context | cusum025 | 0.005 | 0.006 | — | — |

## K_partial_null

| CSV строка | Условия | Сценарий | Ветка | Скор | q | E[V] | Found | Delay |
|---:|---|---|---|---|---:|---:|---:|---:|
| 8943 | {"hetero": false, "k": 10, "n": 2000, "noise": "ar03", "rho": 0.0} | null | raw | mean672 | 0.005 | 0.0435 | — | — |
| 9015 | {"hetero": false, "k": 10, "n": 2000, "noise": "ar03", "rho": 0.0} | null | pca_fixed | mean672 | 0.005 | 0.048 | — | — |
| 9231 | {"hetero": false, "k": 10, "n": 2000, "noise": "ar03", "rho": 0.0} | mass60 | raw | mean672 | 0.005 | 0.0175 | 1 | 491.0 |
| 9303 | {"hetero": false, "k": 10, "n": 2000, "noise": "ar03", "rho": 0.0} | mass60 | pca_fixed | mean672 | 0.005 | 0.3475 | 0.97375 | 491.0 |
| 9519 | {"hetero": false, "k": 10, "n": 2000, "noise": "ar03", "rho": 0.0} | local10 | raw | mean672 | 0.005 | 0.055 | 1 | 491.0 |
| 9591 | {"hetero": false, "k": 10, "n": 2000, "noise": "ar03", "rho": 0.0} | local10 | pca_fixed | mean672 | 0.005 | 0.2025 | 1 | 491.0 |

## K_heterogeneous

| CSV строка | Условия | Сценарий | Ветка | Скор | q | E[V] | Found | Delay |
|---:|---|---|---|---|---:|---:|---:|---:|
| 1443 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | mass100 | raw | cusum025 | 0.0016666666666666668 | 0 | 0.559917 | 361.0 |
| 1467 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | mass100 | median | cusum025 | 0.0016666666666666668 | 0 | 0.00625 | 387.0 |
| 1491 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | mass100 | leave_one_out | cusum025 | 0.0016666666666666668 | 0 | 0.00691667 | 384.0 |
| 1515 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | mass100 | pca_fixed | cusum025 | 0.0016666666666666668 | 0 | 0.05875 | 299.0 |
| 2019 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | mass60 | raw | cusum025 | 0.0016666666666666668 | 0.0025 | 0.547778 | 371.0 |
| 2043 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | mass60 | median | cusum025 | 0.0016666666666666668 | 0 | 0.396528 | 333.0 |
| 2067 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | mass60 | leave_one_out | cusum025 | 0.0016666666666666668 | 0 | 0.403333 | 328.0 |
| 2091 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | mass60 | pca_fixed | cusum025 | 0.0016666666666666668 | 0.0025 | 0.692917 | 255.0 |
| 2307 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | local10 | raw | cusum025 | 0.0016666666666666668 | 0.025 | 0.54 | 353.5 |
| 2331 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | local10 | median | cusum025 | 0.0016666666666666668 | 0.01 | 0.980833 | 133.0 |
| 2355 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | local10 | leave_one_out | cusum025 | 0.0016666666666666668 | 0.0075 | 0.98 | 132.0 |
| 2379 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | local10 | pca_fixed | cusum025 | 0.0016666666666666668 | 0.01 | 1 | 99.0 |
| 2595 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | null | raw | cusum025 | 0.0016666666666666668 | 0.0335 | — | — |
| 2619 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | null | median | cusum025 | 0.0016666666666666668 | 0.0605 | — | — |
| 2643 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | null | leave_one_out | cusum025 | 0.0016666666666666668 | 0.06 | — | — |
| 2667 | {"hetero": true, "k": 30, "n": 2000, "noise": "ar03", "rho": 0.6} | null | pca_fixed | cusum025 | 0.0016666666666666668 | 0.049 | — | — |

## L_null_cusum

| CSV строка | Условия | Сценарий | Ветка | Скор | q | E[V] | Found | Delay |
|---:|---|---|---|---|---:|---:|---:|---:|
| 722 | {"k": 1, "n": 2000, "noise": "t3"} | null | ar1_gaussian | cusum025 | 0.05 | 0.26 | — | — |
| 723 | {"k": 1, "n": 2000, "noise": "t3"} | null | ar1_gaussian | cusum025 | 0.005 | 0.11 | — | — |
| 746 | {"k": 1, "n": 2000, "noise": "t3"} | null | arp_gaussian | cusum025 | 0.05 | 0.2725 | — | — |
| 747 | {"k": 1, "n": 2000, "noise": "t3"} | null | arp_gaussian | cusum025 | 0.005 | 0.1125 | — | — |
| 770 | {"k": 1, "n": 2000, "noise": "t3"} | null | arp_t | cusum025 | 0.05 | 0.235 | — | — |
| 771 | {"k": 1, "n": 2000, "noise": "t3"} | null | arp_t | cusum025 | 0.005 | 0.0816667 | — | — |
| 794 | {"k": 1, "n": 2000, "noise": "t3"} | null | stationary_block24 | cusum025 | 0.05 | 0.133333 | — | — |
| 795 | {"k": 1, "n": 2000, "noise": "t3"} | null | stationary_block24 | cusum025 | 0.005 | 0.0508333 | — | — |
| 818 | {"k": 1, "n": 2000, "noise": "t3"} | null | oracle_unconditional | cusum025 | 0.05 | 0.0458333 | — | — |
| 819 | {"k": 1, "n": 2000, "noise": "t3"} | null | oracle_unconditional | cusum025 | 0.005 | 0.00583333 | — | — |
| 1442 | {"k": 1, "n": 2000, "noise": "slow"} | null | ar1_gaussian | cusum025 | 0.05 | 0.414167 | — | — |
| 1443 | {"k": 1, "n": 2000, "noise": "slow"} | null | ar1_gaussian | cusum025 | 0.005 | 0.224167 | — | — |
| 1466 | {"k": 1, "n": 2000, "noise": "slow"} | null | arp_gaussian | cusum025 | 0.05 | 0.364167 | — | — |
| 1467 | {"k": 1, "n": 2000, "noise": "slow"} | null | arp_gaussian | cusum025 | 0.005 | 0.1875 | — | — |
| 1490 | {"k": 1, "n": 2000, "noise": "slow"} | null | arp_t | cusum025 | 0.05 | 0.356667 | — | — |
| 1491 | {"k": 1, "n": 2000, "noise": "slow"} | null | arp_t | cusum025 | 0.005 | 0.1975 | — | — |
| 1514 | {"k": 1, "n": 2000, "noise": "slow"} | null | stationary_block24 | cusum025 | 0.05 | 0.223333 | — | — |
| 1515 | {"k": 1, "n": 2000, "noise": "slow"} | null | stationary_block24 | cusum025 | 0.005 | 0.100833 | — | — |
| 1538 | {"k": 1, "n": 2000, "noise": "slow"} | null | oracle_unconditional | cusum025 | 0.05 | 0.0566667 | — | — |
| 1539 | {"k": 1, "n": 2000, "noise": "slow"} | null | oracle_unconditional | cusum025 | 0.005 | 0.000833333 | — | — |
| 2162 | {"k": 1, "n": 2000, "noise": "arma"} | null | ar1_gaussian | cusum025 | 0.05 | 0.0725 | — | — |
| 2163 | {"k": 1, "n": 2000, "noise": "arma"} | null | ar1_gaussian | cusum025 | 0.005 | 0.00666667 | — | — |
| 2186 | {"k": 1, "n": 2000, "noise": "arma"} | null | arp_gaussian | cusum025 | 0.05 | 0.165 | — | — |
| 2187 | {"k": 1, "n": 2000, "noise": "arma"} | null | arp_gaussian | cusum025 | 0.005 | 0.0308333 | — | — |
| 2210 | {"k": 1, "n": 2000, "noise": "arma"} | null | arp_t | cusum025 | 0.05 | 0.164167 | — | — |
| 2211 | {"k": 1, "n": 2000, "noise": "arma"} | null | arp_t | cusum025 | 0.005 | 0.03 | — | — |
| 2234 | {"k": 1, "n": 2000, "noise": "arma"} | null | stationary_block24 | cusum025 | 0.05 | 0.0925 | — | — |
| 2235 | {"k": 1, "n": 2000, "noise": "arma"} | null | stationary_block24 | cusum025 | 0.005 | 0.0133333 | — | — |
| 2258 | {"k": 1, "n": 2000, "noise": "arma"} | null | oracle_unconditional | cusum025 | 0.05 | 0.0466667 | — | — |
| 2259 | {"k": 1, "n": 2000, "noise": "arma"} | null | oracle_unconditional | cusum025 | 0.005 | 0.005 | — | — |
| 3602 | {"k": 1, "n": 2000, "noise": "ar09"} | null | ar1_gaussian | cusum025 | 0.05 | 0.169167 | — | — |
| 3603 | {"k": 1, "n": 2000, "noise": "ar09"} | null | ar1_gaussian | cusum025 | 0.005 | 0.035 | — | — |
| 3626 | {"k": 1, "n": 2000, "noise": "ar09"} | null | arp_gaussian | cusum025 | 0.05 | 0.145 | — | — |
| 3627 | {"k": 1, "n": 2000, "noise": "ar09"} | null | arp_gaussian | cusum025 | 0.005 | 0.0308333 | — | — |
| 3650 | {"k": 1, "n": 2000, "noise": "ar09"} | null | arp_t | cusum025 | 0.05 | 0.151667 | — | — |
| 3651 | {"k": 1, "n": 2000, "noise": "ar09"} | null | arp_t | cusum025 | 0.005 | 0.0358333 | — | — |
| 3674 | {"k": 1, "n": 2000, "noise": "ar09"} | null | stationary_block24 | cusum025 | 0.05 | 0.119167 | — | — |
| 3675 | {"k": 1, "n": 2000, "noise": "ar09"} | null | stationary_block24 | cusum025 | 0.005 | 0.0241667 | — | — |
| 3698 | {"k": 1, "n": 2000, "noise": "ar09"} | null | oracle_unconditional | cusum025 | 0.05 | 0.0466667 | — | — |
| 3699 | {"k": 1, "n": 2000, "noise": "ar09"} | null | oracle_unconditional | cusum025 | 0.005 | 0.00416667 | — | — |
| 4682 | {"k": 1, "n": 2000, "noise": "iid"} | null | ar1_gaussian | cusum025 | 0.05 | 0.125 | — | — |
| 4683 | {"k": 1, "n": 2000, "noise": "iid"} | null | ar1_gaussian | cusum025 | 0.005 | 0.0108333 | — | — |
| 4706 | {"k": 1, "n": 2000, "noise": "iid"} | null | arp_gaussian | cusum025 | 0.05 | 0.1175 | — | — |
| 4707 | {"k": 1, "n": 2000, "noise": "iid"} | null | arp_gaussian | cusum025 | 0.005 | 0.015 | — | — |
| 4730 | {"k": 1, "n": 2000, "noise": "iid"} | null | arp_t | cusum025 | 0.05 | 0.113333 | — | — |
| 4731 | {"k": 1, "n": 2000, "noise": "iid"} | null | arp_t | cusum025 | 0.005 | 0.0141667 | — | — |
| 4754 | {"k": 1, "n": 2000, "noise": "iid"} | null | stationary_block24 | cusum025 | 0.05 | 0.0933333 | — | — |
| 4755 | {"k": 1, "n": 2000, "noise": "iid"} | null | stationary_block24 | cusum025 | 0.005 | 0.0158333 | — | — |
| 4778 | {"k": 1, "n": 2000, "noise": "iid"} | null | oracle_unconditional | cusum025 | 0.05 | 0.0458333 | — | — |
| 4779 | {"k": 1, "n": 2000, "noise": "iid"} | null | oracle_unconditional | cusum025 | 0.005 | 0.0025 | — | — |
| 5402 | {"k": 1, "n": 2000, "noise": "outliers"} | null | ar1_gaussian | cusum025 | 0.05 | 0.268333 | — | — |
| 5403 | {"k": 1, "n": 2000, "noise": "outliers"} | null | ar1_gaussian | cusum025 | 0.005 | 0.0716667 | — | — |
| 5426 | {"k": 1, "n": 2000, "noise": "outliers"} | null | arp_gaussian | cusum025 | 0.05 | 0.229167 | — | — |
| 5427 | {"k": 1, "n": 2000, "noise": "outliers"} | null | arp_gaussian | cusum025 | 0.005 | 0.0491667 | — | — |
| 5450 | {"k": 1, "n": 2000, "noise": "outliers"} | null | arp_t | cusum025 | 0.05 | 0.195833 | — | — |
| 5451 | {"k": 1, "n": 2000, "noise": "outliers"} | null | arp_t | cusum025 | 0.005 | 0.0308333 | — | — |
| 5474 | {"k": 1, "n": 2000, "noise": "outliers"} | null | stationary_block24 | cusum025 | 0.05 | 0.0975 | — | — |
| 5475 | {"k": 1, "n": 2000, "noise": "outliers"} | null | stationary_block24 | cusum025 | 0.005 | 0.0125 | — | — |
| 5498 | {"k": 1, "n": 2000, "noise": "outliers"} | null | oracle_unconditional | cusum025 | 0.05 | 0.0516667 | — | — |
| 5499 | {"k": 1, "n": 2000, "noise": "outliers"} | null | oracle_unconditional | cusum025 | 0.005 | 0.00666667 | — | — |
| 6842 | {"k": 1, "n": 2000, "noise": "ar03"} | null | ar1_gaussian | cusum025 | 0.05 | 0.145 | — | — |
| 6843 | {"k": 1, "n": 2000, "noise": "ar03"} | null | ar1_gaussian | cusum025 | 0.005 | 0.0233333 | — | — |
| 6866 | {"k": 1, "n": 2000, "noise": "ar03"} | null | arp_gaussian | cusum025 | 0.05 | 0.145833 | — | — |
| 6867 | {"k": 1, "n": 2000, "noise": "ar03"} | null | arp_gaussian | cusum025 | 0.005 | 0.0233333 | — | — |
| 6890 | {"k": 1, "n": 2000, "noise": "ar03"} | null | arp_t | cusum025 | 0.05 | 0.139167 | — | — |
| 6891 | {"k": 1, "n": 2000, "noise": "ar03"} | null | arp_t | cusum025 | 0.005 | 0.0191667 | — | — |
| 6914 | {"k": 1, "n": 2000, "noise": "ar03"} | null | stationary_block24 | cusum025 | 0.05 | 0.095 | — | — |
| 6915 | {"k": 1, "n": 2000, "noise": "ar03"} | null | stationary_block24 | cusum025 | 0.005 | 0.0208333 | — | — |
| 6938 | {"k": 1, "n": 2000, "noise": "ar03"} | null | oracle_unconditional | cusum025 | 0.05 | 0.0633333 | — | — |
| 6939 | {"k": 1, "n": 2000, "noise": "ar03"} | null | oracle_unconditional | cusum025 | 0.005 | 0.00166667 | — | — |
| 7562 | {"k": 1, "n": 2000, "noise": "garch"} | null | ar1_gaussian | cusum025 | 0.05 | 0.585 | — | — |
| 7563 | {"k": 1, "n": 2000, "noise": "garch"} | null | ar1_gaussian | cusum025 | 0.005 | 0.359167 | — | — |
| 7586 | {"k": 1, "n": 2000, "noise": "garch"} | null | arp_gaussian | cusum025 | 0.05 | 0.343333 | — | — |
| 7587 | {"k": 1, "n": 2000, "noise": "garch"} | null | arp_gaussian | cusum025 | 0.005 | 0.160833 | — | — |
| 7610 | {"k": 1, "n": 2000, "noise": "garch"} | null | arp_t | cusum025 | 0.05 | 0.340833 | — | — |
| 7611 | {"k": 1, "n": 2000, "noise": "garch"} | null | arp_t | cusum025 | 0.005 | 0.156667 | — | — |
| 7634 | {"k": 1, "n": 2000, "noise": "garch"} | null | stationary_block24 | cusum025 | 0.05 | 0.205 | — | — |
| 7635 | {"k": 1, "n": 2000, "noise": "garch"} | null | stationary_block24 | cusum025 | 0.005 | 0.0766667 | — | — |
| 7658 | {"k": 1, "n": 2000, "noise": "garch"} | null | oracle_unconditional | cusum025 | 0.05 | 0.0483333 | — | — |
| 7659 | {"k": 1, "n": 2000, "noise": "garch"} | null | oracle_unconditional | cusum025 | 0.005 | 0.00333333 | — | — |

## L_robust_t3

| CSV строка | Условия | Сценарий | Ветка | Скор | q | E[V] | Found | Delay |
|---:|---|---|---|---|---:|---:|---:|---:|
| 50 | {"k": 1, "n": 2000, "noise": "t3"} | ramp | arp_t | cusum025 | 0.05 | 0 | 0.926667 | 281.5 |
| 62 | {"k": 1, "n": 2000, "noise": "t3"} | ramp | arp_t | mean672 | 0.05 | 0 | 1 | 491.0 |
| 72 | {"k": 1, "n": 2000, "noise": "t3"} | ramp | arp_t | clipped_cusum | 0.05 | 0 | 0.976667 | 286.5 |
| 98 | {"k": 1, "n": 2000, "noise": "t3"} | ramp | oracle_unconditional | cusum025 | 0.05 | 0 | 0.981667 | 352.0 |
| 110 | {"k": 1, "n": 2000, "noise": "t3"} | ramp | oracle_unconditional | mean672 | 0.05 | 0 | 1 | 491.0 |
| 120 | {"k": 1, "n": 2000, "noise": "t3"} | ramp | oracle_unconditional | clipped_cusum | 0.05 | 0 | 0.985 | 284.0 |
| 410 | {"k": 1, "n": 2000, "noise": "t3"} | step_mid | arp_t | cusum025 | 0.05 | 0 | 0.928333 | 121.0 |
| 422 | {"k": 1, "n": 2000, "noise": "t3"} | step_mid | arp_t | mean672 | 0.05 | 0 | 1 | 491.0 |
| 432 | {"k": 1, "n": 2000, "noise": "t3"} | step_mid | arp_t | clipped_cusum | 0.05 | 0 | 0.983333 | 116.0 |
| 458 | {"k": 1, "n": 2000, "noise": "t3"} | step_mid | oracle_unconditional | cusum025 | 0.05 | 0 | 0.97 | 206.0 |
| 470 | {"k": 1, "n": 2000, "noise": "t3"} | step_mid | oracle_unconditional | mean672 | 0.05 | 0 | 1 | 491.0 |
| 480 | {"k": 1, "n": 2000, "noise": "t3"} | step_mid | oracle_unconditional | clipped_cusum | 0.05 | 0 | 0.988333 | 114.0 |
| 770 | {"k": 1, "n": 2000, "noise": "t3"} | null | arp_t | cusum025 | 0.05 | 0.235 | — | — |
| 782 | {"k": 1, "n": 2000, "noise": "t3"} | null | arp_t | mean672 | 0.05 | 0.0641667 | — | — |
| 792 | {"k": 1, "n": 2000, "noise": "t3"} | null | arp_t | clipped_cusum | 0.05 | 0.0625 | — | — |
| 818 | {"k": 1, "n": 2000, "noise": "t3"} | null | oracle_unconditional | cusum025 | 0.05 | 0.0458333 | — | — |
| 830 | {"k": 1, "n": 2000, "noise": "t3"} | null | oracle_unconditional | mean672 | 0.05 | 0.0458333 | — | — |
| 840 | {"k": 1, "n": 2000, "noise": "t3"} | null | oracle_unconditional | clipped_cusum | 0.05 | 0.05 | — | — |

## L_oracle_caveat

| CSV строка | Условия | Сценарий | Ветка | Скор | q | E[V] | Found | Delay |
|---:|---|---|---|---|---:|---:|---:|---:|
| 1545 | {"k": 1, "n": 2000, "noise": "slow"} | null | oracle_unconditional | ewma020 | 0.005 | 0.0133333 | — | — |
