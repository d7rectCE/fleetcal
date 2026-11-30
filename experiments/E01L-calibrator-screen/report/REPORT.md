# L: broad screening (complete numerical summary)

Exploratory. No acceptance of q=0.0005, no universal guarantees, no automatic ranking.
Evaluation seed cohorts are independent conditional on a SHARED threshold trained on pooled training cohorts; they are not independent replications of the entire calibration.
I/J/K use independent known-DGP threshold training and validation, not a deployable reference-only calibrator.
L is reference-only fitted calibration. Its unequal actual levels preclude unqualified power comparisons.
Intervals are pointwise, not corrected across this search. Fleet EV intervals are normal approximations over independent parks; zero events do NOT certify zero risk.
Wilson intervals refer to any-alarm probability. For K=1 nulls it equals per-period false alarm probability; for parks it is NOT E[V].
Power excludes alarms before change; conditional delay is reported alongside detection count/fraction. First alarm ends monitoring.
Panel truth denotes absolute loss deterioration; median/PCA may suppress common deterioration and alter the target.
The two seed cohorts and pooled results are retained in metrics.csv. No decision on superiority until independent attained-level review.

| base | scene | variant | detector | q | E[V] | any alarm | found | delay |
|---|---|---|---|---:|---:|---:|---:|---:|
| 3a907b4307d70a48 | ramp | ar1_gaussian | cusum025 | 0.05 | 0 | 1 | 0.92 | 270.5 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | cusum025 | 0.005 | 0 | 1 | 0.955 | 324.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | cusum050 | 0.05 | 0 | 1 | 0.7883333333333333 | 303.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | cusum050 | 0.005 | 0 | 0.99667 | 0.8983333333333333 | 363.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | ewma005 | 0.05 | 0 | 0.98833 | 0.8166666666666667 | 275.5 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | ewma005 | 0.005 | 0 | 0.89667 | 0.7966666666666666 | 330.5 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | ewma020 | 0.05 | 0 | 0.94333 | 0.5833333333333334 | 218.5 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | ewma020 | 0.005 | 0 | 0.85333 | 0.5933333333333334 | 251.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | mean24 | 0.05 | 0 | 0.92333 | 0.79 | 316.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | mean24 | 0.005 | 0 | 0.73667 | 0.6533333333333333 | 345.5 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | mean168 | 0.05 | 0 | 1 | 0.9733333333333334 | 270.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | mean168 | 0.005 | 0 | 1 | 0.9866666666666667 | 323.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.8766666666666667 | 279.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.9316666666666666 | 337.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | mosum24 | 0.05 | 0 | 0.25833 | 0.19833333333333333 | 272.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | mosum24 | 0.005 | 0 | 0.15833 | 0.125 | 297.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | mosum168 | 0.05 | 0 | 0.73 | 0.73 | 317.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | mosum168 | 0.005 | 0 | 0.32833 | 0.3283333333333333 | 360.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | ph_running | 0.05 | 0 | 1 | 0.9883333333333333 | 321.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | ph_running | 0.005 | 0 | 0.97333 | 0.9683333333333334 | 403.0 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.9866666666666667 | 297.5 |
| 3a907b4307d70a48 | ramp | ar1_gaussian | clipped_cusum | 0.005 | 0 | 1 | 0.9983333333333333 | 345.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | cusum025 | 0.05 | 0 | 1 | 0.9116666666666666 | 273.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | cusum025 | 0.005 | 0 | 1 | 0.9616666666666667 | 324.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | cusum050 | 0.05 | 0 | 1 | 0.7833333333333333 | 301.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | cusum050 | 0.005 | 0 | 0.99667 | 0.8933333333333333 | 361.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | ewma005 | 0.05 | 0 | 0.99 | 0.8133333333333334 | 271.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | ewma005 | 0.005 | 0 | 0.9 | 0.7983333333333333 | 335.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | ewma020 | 0.05 | 0 | 0.94333 | 0.575 | 218.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | ewma020 | 0.005 | 0 | 0.84333 | 0.5883333333333334 | 248.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | mean24 | 0.05 | 0 | 0.92667 | 0.7916666666666666 | 315.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | mean24 | 0.005 | 0 | 0.74833 | 0.6666666666666666 | 350.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | mean168 | 0.05 | 0 | 1 | 0.975 | 268.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | mean168 | 0.005 | 0 | 1 | 0.9816666666666667 | 324.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | mean672 | 0.005 | 0 | 0.99667 | 0.9966666666666667 | 491.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.8733333333333333 | 278.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.93 | 336.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | mosum24 | 0.05 | 0 | 0.26667 | 0.19833333333333333 | 272.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | mosum24 | 0.005 | 0 | 0.16667 | 0.135 | 297.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | mosum168 | 0.05 | 0 | 0.73667 | 0.7366666666666667 | 316.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | mosum168 | 0.005 | 0 | 0.31333 | 0.31333333333333335 | 349.5 |
| 3a907b4307d70a48 | ramp | arp_gaussian | ph_running | 0.05 | 0 | 1 | 0.9866666666666667 | 321.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | ph_running | 0.005 | 0 | 0.97667 | 0.9716666666666667 | 399.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.9816666666666667 | 293.0 |
| 3a907b4307d70a48 | ramp | arp_gaussian | clipped_cusum | 0.005 | 0 | 1 | 0.9966666666666667 | 346.5 |
| 3a907b4307d70a48 | ramp | arp_t | cusum025 | 0.05 | 0 | 1 | 0.9266666666666666 | 281.5 |
| 3a907b4307d70a48 | ramp | arp_t | cusum025 | 0.005 | 0 | 1 | 0.97 | 339.0 |
| 3a907b4307d70a48 | ramp | arp_t | cusum050 | 0.05 | 0 | 0.99833 | 0.8616666666666667 | 342.0 |
| 3a907b4307d70a48 | ramp | arp_t | cusum050 | 0.005 | 0 | 0.935 | 0.895 | 425.0 |
| 3a907b4307d70a48 | ramp | arp_t | ewma005 | 0.05 | 0 | 0.91333 | 0.8 | 322.5 |
| 3a907b4307d70a48 | ramp | arp_t | ewma005 | 0.005 | 0 | 0.35667 | 0.31833333333333336 | 385.0 |
| 3a907b4307d70a48 | ramp | arp_t | ewma020 | 0.05 | 0 | 0.58167 | 0.44333333333333336 | 301.0 |
| 3a907b4307d70a48 | ramp | arp_t | ewma020 | 0.005 | 0 | 0.16167 | 0.125 | 305.0 |
| 3a907b4307d70a48 | ramp | arp_t | mean24 | 0.05 | 0 | 0.82333 | 0.715 | 334.0 |
| 3a907b4307d70a48 | ramp | arp_t | mean24 | 0.005 | 0 | 0.32833 | 0.2916666666666667 | 351.0 |
| 3a907b4307d70a48 | ramp | arp_t | mean168 | 0.05 | 0 | 1 | 0.975 | 270.0 |
| 3a907b4307d70a48 | ramp | arp_t | mean168 | 0.005 | 0 | 1 | 0.985 | 333.0 |
| 3a907b4307d70a48 | ramp | arp_t | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 3a907b4307d70a48 | ramp | arp_t | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 3a907b4307d70a48 | ramp | arp_t | scan_multiscale | 0.05 | 0 | 1 | 0.895 | 310.0 |
| 3a907b4307d70a48 | ramp | arp_t | scan_multiscale | 0.005 | 0 | 0.90667 | 0.87 | 415.5 |
| 3a907b4307d70a48 | ramp | arp_t | mosum24 | 0.05 | 0 | 0.20833 | 0.165 | 272.0 |
| 3a907b4307d70a48 | ramp | arp_t | mosum24 | 0.005 | 0 | 0.086667 | 0.06666666666666667 | 333.0 |
| 3a907b4307d70a48 | ramp | arp_t | mosum168 | 0.05 | 0 | 0.71 | 0.71 | 313.5 |
| 3a907b4307d70a48 | ramp | arp_t | mosum168 | 0.005 | 0 | 0.285 | 0.285 | 350.0 |
| 3a907b4307d70a48 | ramp | arp_t | ph_running | 0.05 | 0 | 1 | 0.9883333333333333 | 324.0 |
| 3a907b4307d70a48 | ramp | arp_t | ph_running | 0.005 | 0 | 0.96167 | 0.9583333333333334 | 414.0 |
| 3a907b4307d70a48 | ramp | arp_t | clipped_cusum | 0.05 | 0 | 1 | 0.9766666666666667 | 286.5 |
| 3a907b4307d70a48 | ramp | arp_t | clipped_cusum | 0.005 | 0 | 1 | 0.9983333333333333 | 333.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | cusum025 | 0.05 | 0 | 0.995 | 0.9516666666666667 | 321.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | cusum025 | 0.005 | 0 | 0.96 | 0.9383333333333334 | 375.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | cusum050 | 0.05 | 0 | 0.91167 | 0.85 | 404.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | cusum050 | 0.005 | 0 | 0.80167 | 0.7683333333333333 | 435.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | ewma005 | 0.05 | 0 | 0.535 | 0.47833333333333333 | 345.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | ewma005 | 0.005 | 0 | 0.36333 | 0.325 | 377.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | ewma020 | 0.05 | 0 | 0.32167 | 0.24833333333333332 | 294.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | ewma020 | 0.005 | 0 | 0.23667 | 0.17833333333333334 | 310.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | mean24 | 0.05 | 0 | 0.48833 | 0.43 | 341.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | mean24 | 0.005 | 0 | 0.27167 | 0.23666666666666666 | 382.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | mean168 | 0.05 | 0 | 0.99167 | 0.9666666666666667 | 292.5 |
| 3a907b4307d70a48 | ramp | stationary_block24 | mean168 | 0.005 | 0 | 0.90833 | 0.8983333333333333 | 373.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | mean672 | 0.05 | 0 | 0.99833 | 0.9983333333333333 | 491.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | mean672 | 0.005 | 0 | 0.965 | 0.965 | 491.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | scan_multiscale | 0.05 | 0 | 0.88833 | 0.8333333333333334 | 371.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | scan_multiscale | 0.005 | 0 | 0.745 | 0.71 | 420.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | mosum24 | 0.05 | 0 | 0.18167 | 0.14333333333333334 | 289.5 |
| 3a907b4307d70a48 | ramp | stationary_block24 | mosum24 | 0.005 | 0 | 0.10167 | 0.07833333333333334 | 325.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | mosum168 | 0.05 | 0 | 0.71667 | 0.7166666666666667 | 303.5 |
| 3a907b4307d70a48 | ramp | stationary_block24 | mosum168 | 0.005 | 0 | 0.31 | 0.31 | 340.5 |
| 3a907b4307d70a48 | ramp | stationary_block24 | ph_running | 0.05 | 0 | 0.995 | 0.98 | 312.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | ph_running | 0.005 | 0 | 0.96333 | 0.9566666666666667 | 388.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | clipped_cusum | 0.05 | 0 | 1 | 0.97 | 274.0 |
| 3a907b4307d70a48 | ramp | stationary_block24 | clipped_cusum | 0.005 | 0 | 1 | 0.9966666666666667 | 320.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | cusum025 | 0.05 | 0 | 1 | 0.9816666666666667 | 352.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | cusum025 | 0.005 | 0 | 0.93 | 0.925 | 469.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | cusum050 | 0.05 | 0 | 0.9 | 0.8783333333333333 | 454.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | cusum050 | 0.005 | 0 | 0.16333 | 0.16 | 506.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | ewma005 | 0.05 | 0 | 0.14667 | 0.12166666666666667 | 368.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | ewma005 | 0.005 | 0 | 0.011667 | 0.008333333333333333 | 205.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | ewma020 | 0.05 | 0 | 0.09 | 0.06833333333333333 | 314.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | ewma020 | 0.005 | 0 | 0.01 | 0.006666666666666667 | 203.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | mean24 | 0.05 | 0 | 0.14833 | 0.12666666666666668 | 365.5 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | mean24 | 0.005 | 0 | 0.015 | 0.011666666666666667 | 206.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | mean168 | 0.05 | 0 | 1 | 0.985 | 317.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | mean168 | 0.005 | 0 | 0.62167 | 0.6166666666666667 | 477.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | mean672 | 0.005 | 0 | 0.985 | 0.985 | 491.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | scan_multiscale | 0.05 | 0 | 0.92167 | 0.9 | 468.5 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | scan_multiscale | 0.005 | 0 | 0.015 | 0.011666666666666667 | 206.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | mosum24 | 0.05 | 0 | 0.07 | 0.05 | 328.5 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | mosum24 | 0.005 | 0 | 0.013333 | 0.01 | 271.5 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | mosum168 | 0.05 | 0 | 0.63833 | 0.6383333333333333 | 329.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | mosum168 | 0.005 | 0 | 0.035 | 0.035 | 346.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | ph_running | 0.05 | 0 | 1 | 0.9933333333333333 | 331.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | ph_running | 0.005 | 0 | 0.93 | 0.9266666666666666 | 443.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | clipped_cusum | 0.05 | 0 | 1 | 0.985 | 284.0 |
| 3a907b4307d70a48 | ramp | oracle_unconditional | clipped_cusum | 0.005 | 0 | 1 | 0.9983333333333333 | 333.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | cusum025 | 0.05 | 0 | 1 | 0.9166666666666666 | 109.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | cusum025 | 0.005 | 0 | 0.99667 | 0.97 | 162.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | cusum050 | 0.05 | 0 | 0.92667 | 0.7266666666666667 | 152.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | cusum050 | 0.005 | 0 | 0.80167 | 0.6983333333333334 | 200.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | ewma005 | 0.05 | 0 | 0.93333 | 0.765 | 125.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | ewma005 | 0.005 | 0 | 0.77333 | 0.6666666666666666 | 183.5 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | ewma020 | 0.05 | 0 | 0.91 | 0.57 | 130.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | ewma020 | 0.005 | 0 | 0.81833 | 0.5783333333333334 | 162.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | mean24 | 0.05 | 0 | 0.83167 | 0.6883333333333334 | 161.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | mean24 | 0.005 | 0 | 0.645 | 0.5633333333333334 | 211.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | mean168 | 0.05 | 0 | 1 | 0.9816666666666667 | 124.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | mean168 | 0.005 | 0 | 0.965 | 0.9533333333333334 | 155.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | mean672 | 0.005 | 0 | 0.99667 | 0.9966666666666667 | 491.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.8666666666666667 | 139.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | scan_multiscale | 0.005 | 0 | 0.99167 | 0.92 | 175.5 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | mosum24 | 0.05 | 0 | 0.25167 | 0.18666666666666668 | 198.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | mosum24 | 0.005 | 0 | 0.14333 | 0.11333333333333333 | 203.5 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | mosum168 | 0.05 | 0 | 0.66667 | 0.6666666666666666 | 155.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | mosum168 | 0.005 | 0 | 0.30333 | 0.30333333333333334 | 156.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | ph_running | 0.05 | 0 | 0.93333 | 0.9266666666666666 | 195.5 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | ph_running | 0.005 | 0 | 0.66667 | 0.6633333333333333 | 323.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.995 | 127.0 |
| 3a907b4307d70a48 | step_mid | ar1_gaussian | clipped_cusum | 0.005 | 0 | 0.99667 | 0.9966666666666667 | 195.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | cusum025 | 0.05 | 0 | 1 | 0.915 | 110.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | cusum025 | 0.005 | 0 | 1 | 0.9733333333333334 | 165.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | cusum050 | 0.05 | 0 | 0.92667 | 0.7283333333333334 | 154.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | cusum050 | 0.005 | 0 | 0.78833 | 0.69 | 192.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | ewma005 | 0.05 | 0 | 0.93333 | 0.7716666666666666 | 124.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | ewma005 | 0.005 | 0 | 0.755 | 0.6466666666666666 | 177.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | ewma020 | 0.05 | 0 | 0.915 | 0.5766666666666667 | 131.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | ewma020 | 0.005 | 0 | 0.82833 | 0.5816666666666667 | 152.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | mean24 | 0.05 | 0 | 0.84167 | 0.7033333333333334 | 165.5 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | mean24 | 0.005 | 0 | 0.64 | 0.5516666666666666 | 201.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | mean168 | 0.05 | 0 | 1 | 0.9816666666666667 | 123.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | mean168 | 0.005 | 0 | 0.96 | 0.9466666666666667 | 154.5 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.8683333333333333 | 140.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | scan_multiscale | 0.005 | 0 | 0.99667 | 0.9216666666666666 | 183.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | mosum24 | 0.05 | 0 | 0.25 | 0.185 | 224.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | mosum24 | 0.005 | 0 | 0.145 | 0.11166666666666666 | 195.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | mosum168 | 0.05 | 0 | 0.655 | 0.655 | 155.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | mosum168 | 0.005 | 0 | 0.32333 | 0.3233333333333333 | 156.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | ph_running | 0.05 | 0 | 0.93167 | 0.925 | 192.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | ph_running | 0.005 | 0 | 0.67333 | 0.67 | 318.5 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.995 | 127.0 |
| 3a907b4307d70a48 | step_mid | arp_gaussian | clipped_cusum | 0.005 | 0 | 0.99667 | 0.9966666666666667 | 185.0 |
| 3a907b4307d70a48 | step_mid | arp_t | cusum025 | 0.05 | 0 | 1 | 0.9283333333333333 | 121.0 |
| 3a907b4307d70a48 | step_mid | arp_t | cusum025 | 0.005 | 0 | 0.98667 | 0.965 | 186.0 |
| 3a907b4307d70a48 | step_mid | arp_t | cusum050 | 0.05 | 0 | 0.83833 | 0.7083333333333334 | 187.0 |
| 3a907b4307d70a48 | step_mid | arp_t | cusum050 | 0.005 | 0 | 0.555 | 0.5116666666666667 | 242.0 |
| 3a907b4307d70a48 | step_mid | arp_t | ewma005 | 0.05 | 0 | 0.79667 | 0.6766666666666666 | 171.5 |
| 3a907b4307d70a48 | step_mid | arp_t | ewma005 | 0.005 | 0 | 0.29667 | 0.2633333333333333 | 214.5 |
| 3a907b4307d70a48 | step_mid | arp_t | ewma020 | 0.05 | 0 | 0.56667 | 0.43333333333333335 | 189.0 |
| 3a907b4307d70a48 | step_mid | arp_t | ewma020 | 0.005 | 0 | 0.14333 | 0.11166666666666666 | 288.0 |
| 3a907b4307d70a48 | step_mid | arp_t | mean24 | 0.05 | 0 | 0.71167 | 0.6033333333333334 | 188.0 |
| 3a907b4307d70a48 | step_mid | arp_t | mean24 | 0.005 | 0 | 0.26833 | 0.235 | 208.0 |
| 3a907b4307d70a48 | step_mid | arp_t | mean168 | 0.05 | 0 | 1 | 0.9816666666666667 | 125.0 |
| 3a907b4307d70a48 | step_mid | arp_t | mean168 | 0.005 | 0 | 0.92333 | 0.9166666666666666 | 160.0 |
| 3a907b4307d70a48 | step_mid | arp_t | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 3a907b4307d70a48 | step_mid | arp_t | mean672 | 0.005 | 0 | 0.99833 | 0.9983333333333333 | 491.0 |
| 3a907b4307d70a48 | step_mid | arp_t | scan_multiscale | 0.05 | 0 | 1 | 0.8983333333333333 | 157.0 |
| 3a907b4307d70a48 | step_mid | arp_t | scan_multiscale | 0.005 | 0 | 0.72833 | 0.695 | 288.0 |
| 3a907b4307d70a48 | step_mid | arp_t | mosum24 | 0.05 | 0 | 0.20333 | 0.15666666666666668 | 233.5 |
| 3a907b4307d70a48 | step_mid | arp_t | mosum24 | 0.005 | 0 | 0.071667 | 0.05333333333333334 | 265.5 |
| 3a907b4307d70a48 | step_mid | arp_t | mosum168 | 0.05 | 0 | 0.645 | 0.645 | 155.0 |
| 3a907b4307d70a48 | step_mid | arp_t | mosum168 | 0.005 | 0 | 0.26833 | 0.2683333333333333 | 156.0 |
| 3a907b4307d70a48 | step_mid | arp_t | ph_running | 0.05 | 0 | 0.91667 | 0.91 | 199.0 |
| 3a907b4307d70a48 | step_mid | arp_t | ph_running | 0.005 | 0 | 0.59 | 0.5866666666666667 | 332.5 |
| 3a907b4307d70a48 | step_mid | arp_t | clipped_cusum | 0.05 | 0 | 1 | 0.9833333333333333 | 116.0 |
| 3a907b4307d70a48 | step_mid | arp_t | clipped_cusum | 0.005 | 0 | 0.99833 | 0.9983333333333333 | 177.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | cusum025 | 0.05 | 0 | 0.98333 | 0.9516666666666667 | 164.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | cusum025 | 0.005 | 0 | 0.91333 | 0.8983333333333333 | 240.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | cusum050 | 0.05 | 0 | 0.59 | 0.5316666666666666 | 216.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | cusum050 | 0.005 | 0 | 0.43667 | 0.41 | 259.5 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | ewma005 | 0.05 | 0 | 0.43833 | 0.38166666666666665 | 200.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | ewma005 | 0.005 | 0 | 0.26 | 0.23 | 202.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | ewma020 | 0.05 | 0 | 0.28833 | 0.22166666666666668 | 202.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | ewma020 | 0.005 | 0 | 0.225 | 0.17666666666666667 | 185.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | mean24 | 0.05 | 0 | 0.39 | 0.33666666666666667 | 220.5 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | mean24 | 0.005 | 0 | 0.205 | 0.17333333333333334 | 217.5 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | mean168 | 0.05 | 0 | 0.94333 | 0.93 | 139.5 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | mean168 | 0.005 | 0 | 0.68333 | 0.6783333333333333 | 180.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | mean672 | 0.005 | 0 | 0.95833 | 0.9583333333333334 | 491.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | scan_multiscale | 0.05 | 0 | 0.78333 | 0.7366666666666667 | 234.5 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | scan_multiscale | 0.005 | 0 | 0.565 | 0.5383333333333333 | 298.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | mosum24 | 0.05 | 0 | 0.165 | 0.12833333333333333 | 228.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | mosum24 | 0.005 | 0 | 0.091667 | 0.07166666666666667 | 274.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | mosum168 | 0.05 | 0 | 0.66667 | 0.6666666666666666 | 155.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | mosum168 | 0.005 | 0 | 0.28667 | 0.2866666666666667 | 156.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | ph_running | 0.05 | 0 | 0.92167 | 0.915 | 179.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | ph_running | 0.005 | 0 | 0.71333 | 0.71 | 284.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | clipped_cusum | 0.05 | 0 | 1 | 0.975 | 104.0 |
| 3a907b4307d70a48 | step_mid | stationary_block24 | clipped_cusum | 0.005 | 0 | 0.99667 | 0.9933333333333333 | 157.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | cusum025 | 0.05 | 0 | 0.99 | 0.97 | 206.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | cusum025 | 0.005 | 0 | 0.71167 | 0.71 | 398.5 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | cusum050 | 0.05 | 0 | 0.37833 | 0.35833333333333334 | 295.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | cusum050 | 0.005 | 0 | 0.038333 | 0.03666666666666667 | 398.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | ewma005 | 0.05 | 0 | 0.11333 | 0.09333333333333334 | 291.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | ewma005 | 0.005 | 0 | 0.0083333 | 0.006666666666666667 | 343.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | ewma020 | 0.05 | 0 | 0.068333 | 0.05 | 291.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | ewma020 | 0.005 | 0 | 0.0066667 | 0.005 | 383.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | mean24 | 0.05 | 0 | 0.10833 | 0.08666666666666667 | 291.5 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | mean24 | 0.005 | 0 | 0.0083333 | 0.006666666666666667 | 344.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | mean168 | 0.05 | 0 | 0.98667 | 0.975 | 154.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | mean168 | 0.005 | 0 | 0.16167 | 0.16 | 286.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | mean672 | 0.005 | 0 | 0.97833 | 0.9783333333333334 | 491.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | scan_multiscale | 0.05 | 0 | 0.535 | 0.5133333333333333 | 351.5 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | scan_multiscale | 0.005 | 0 | 0.0083333 | 0.006666666666666667 | 344.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | mosum24 | 0.05 | 0 | 0.07 | 0.051666666666666666 | 314.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | mosum24 | 0.005 | 0 | 0.0066667 | 0.005 | 383.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | mosum168 | 0.05 | 0 | 0.59833 | 0.5983333333333334 | 155.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | mosum168 | 0.005 | 0 | 0.041667 | 0.041666666666666664 | 164.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | ph_running | 0.05 | 0 | 0.91333 | 0.9066666666666666 | 213.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | ph_running | 0.005 | 0 | 0.42167 | 0.42 | 410.5 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | clipped_cusum | 0.05 | 0 | 1 | 0.9883333333333333 | 114.0 |
| 3a907b4307d70a48 | step_mid | oracle_unconditional | clipped_cusum | 0.005 | 0 | 0.99833 | 0.9983333333333333 | 172.0 |
| 3a907b4307d70a48 | null | ar1_gaussian | cusum025 | 0.05 | 0.26 | 0.26 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | cusum025 | 0.005 | 0.11 | 0.11 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | cusum050 | 0.05 | 0.51583 | 0.51583 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | cusum050 | 0.005 | 0.28333 | 0.28333 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | ewma005 | 0.05 | 0.44667 | 0.44667 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | ewma005 | 0.005 | 0.29417 | 0.29417 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | ewma020 | 0.05 | 0.76833 | 0.76833 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | ewma020 | 0.005 | 0.62083 | 0.62083 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | mean24 | 0.05 | 0.3775 | 0.3775 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | mean24 | 0.005 | 0.24333 | 0.24333 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | mean168 | 0.05 | 0.12667 | 0.12667 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | mean168 | 0.005 | 0.053333 | 0.053333 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | mean672 | 0.05 | 0.064167 | 0.064167 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | mean672 | 0.005 | 0.02 | 0.02 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | scan_multiscale | 0.05 | 0.34917 | 0.34917 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | scan_multiscale | 0.005 | 0.21667 | 0.21667 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | mosum24 | 0.05 | 0.215 | 0.215 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | mosum24 | 0.005 | 0.12583 | 0.12583 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | mosum168 | 0.05 | 0.071667 | 0.071667 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | mosum168 | 0.005 | 0.015 | 0.015 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | ph_running | 0.05 | 0.065833 | 0.065833 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | ph_running | 0.005 | 0.015833 | 0.015833 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | clipped_cusum | 0.05 | 0.0375 | 0.0375 |  |  |
| 3a907b4307d70a48 | null | ar1_gaussian | clipped_cusum | 0.005 | 0.0041667 | 0.0041667 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | cusum025 | 0.05 | 0.2725 | 0.2725 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | cusum025 | 0.005 | 0.1125 | 0.1125 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | cusum050 | 0.05 | 0.51417 | 0.51417 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | cusum050 | 0.005 | 0.28583 | 0.28583 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | ewma005 | 0.05 | 0.45083 | 0.45083 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | ewma005 | 0.005 | 0.30417 | 0.30417 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | ewma020 | 0.05 | 0.76333 | 0.76333 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | ewma020 | 0.005 | 0.6225 | 0.6225 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | mean24 | 0.05 | 0.37917 | 0.37917 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | mean24 | 0.005 | 0.24583 | 0.24583 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | mean168 | 0.05 | 0.1225 | 0.1225 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | mean168 | 0.005 | 0.05 | 0.05 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | mean672 | 0.05 | 0.063333 | 0.063333 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | mean672 | 0.005 | 0.0175 | 0.0175 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | scan_multiscale | 0.05 | 0.3525 | 0.3525 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | scan_multiscale | 0.005 | 0.22333 | 0.22333 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | mosum24 | 0.05 | 0.22583 | 0.22583 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | mosum24 | 0.005 | 0.125 | 0.125 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | mosum168 | 0.05 | 0.0725 | 0.0725 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | mosum168 | 0.005 | 0.02 | 0.02 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | ph_running | 0.05 | 0.066667 | 0.066667 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | ph_running | 0.005 | 0.016667 | 0.016667 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | clipped_cusum | 0.05 | 0.0375 | 0.0375 |  |  |
| 3a907b4307d70a48 | null | arp_gaussian | clipped_cusum | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 3a907b4307d70a48 | null | arp_t | cusum025 | 0.05 | 0.235 | 0.235 |  |  |
| 3a907b4307d70a48 | null | arp_t | cusum025 | 0.005 | 0.081667 | 0.081667 |  |  |
| 3a907b4307d70a48 | null | arp_t | cusum050 | 0.05 | 0.35833 | 0.35833 |  |  |
| 3a907b4307d70a48 | null | arp_t | cusum050 | 0.005 | 0.11083 | 0.11083 |  |  |
| 3a907b4307d70a48 | null | arp_t | ewma005 | 0.05 | 0.32833 | 0.32833 |  |  |
| 3a907b4307d70a48 | null | arp_t | ewma005 | 0.005 | 0.10833 | 0.10833 |  |  |
| 3a907b4307d70a48 | null | arp_t | ewma020 | 0.05 | 0.385 | 0.385 |  |  |
| 3a907b4307d70a48 | null | arp_t | ewma020 | 0.005 | 0.094167 | 0.094167 |  |  |
| 3a907b4307d70a48 | null | arp_t | mean24 | 0.05 | 0.30083 | 0.30083 |  |  |
| 3a907b4307d70a48 | null | arp_t | mean24 | 0.005 | 0.1 | 0.1 |  |  |
| 3a907b4307d70a48 | null | arp_t | mean168 | 0.05 | 0.12667 | 0.12667 |  |  |
| 3a907b4307d70a48 | null | arp_t | mean168 | 0.005 | 0.043333 | 0.043333 |  |  |
| 3a907b4307d70a48 | null | arp_t | mean672 | 0.05 | 0.064167 | 0.064167 |  |  |
| 3a907b4307d70a48 | null | arp_t | mean672 | 0.005 | 0.019167 | 0.019167 |  |  |
| 3a907b4307d70a48 | null | arp_t | scan_multiscale | 0.05 | 0.28917 | 0.28917 |  |  |
| 3a907b4307d70a48 | null | arp_t | scan_multiscale | 0.005 | 0.1 | 0.1 |  |  |
| 3a907b4307d70a48 | null | arp_t | mosum24 | 0.05 | 0.17083 | 0.17083 |  |  |
| 3a907b4307d70a48 | null | arp_t | mosum24 | 0.005 | 0.053333 | 0.053333 |  |  |
| 3a907b4307d70a48 | null | arp_t | mosum168 | 0.05 | 0.0775 | 0.0775 |  |  |
| 3a907b4307d70a48 | null | arp_t | mosum168 | 0.005 | 0.015833 | 0.015833 |  |  |
| 3a907b4307d70a48 | null | arp_t | ph_running | 0.05 | 0.060833 | 0.060833 |  |  |
| 3a907b4307d70a48 | null | arp_t | ph_running | 0.005 | 0.015833 | 0.015833 |  |  |
| 3a907b4307d70a48 | null | arp_t | clipped_cusum | 0.05 | 0.0625 | 0.0625 |  |  |
| 3a907b4307d70a48 | null | arp_t | clipped_cusum | 0.005 | 0.0083333 | 0.0083333 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | cusum025 | 0.05 | 0.13333 | 0.13333 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | cusum025 | 0.005 | 0.050833 | 0.050833 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | cusum050 | 0.05 | 0.1775 | 0.1775 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | cusum050 | 0.005 | 0.0825 | 0.0825 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | ewma005 | 0.05 | 0.17833 | 0.17833 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | ewma005 | 0.005 | 0.10667 | 0.10667 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | ewma020 | 0.05 | 0.20417 | 0.20417 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | ewma020 | 0.005 | 0.15417 | 0.15417 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | mean24 | 0.05 | 0.1675 | 0.1675 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | mean24 | 0.005 | 0.086667 | 0.086667 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | mean168 | 0.05 | 0.093333 | 0.093333 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | mean168 | 0.005 | 0.028333 | 0.028333 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | mean672 | 0.05 | 0.07 | 0.07 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | mean672 | 0.005 | 0.015 | 0.015 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | scan_multiscale | 0.05 | 0.1625 | 0.1625 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | scan_multiscale | 0.005 | 0.085 | 0.085 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | mosum24 | 0.05 | 0.15167 | 0.15167 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | mosum24 | 0.005 | 0.0875 | 0.0875 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | mosum168 | 0.05 | 0.08 | 0.08 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | mosum168 | 0.005 | 0.018333 | 0.018333 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | ph_running | 0.05 | 0.084167 | 0.084167 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | ph_running | 0.005 | 0.025833 | 0.025833 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | clipped_cusum | 0.05 | 0.091667 | 0.091667 |  |  |
| 3a907b4307d70a48 | null | stationary_block24 | clipped_cusum | 0.005 | 0.019167 | 0.019167 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | cusum025 | 0.05 | 0.045833 | 0.045833 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | cusum025 | 0.005 | 0.0058333 | 0.0058333 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | cusum050 | 0.05 | 0.053333 | 0.053333 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | cusum050 | 0.005 | 0.0058333 | 0.0058333 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | ewma005 | 0.05 | 0.053333 | 0.053333 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | ewma005 | 0.005 | 0.0058333 | 0.0058333 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | ewma020 | 0.05 | 0.0525 | 0.0525 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | ewma020 | 0.005 | 0.005 | 0.005 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | mean24 | 0.05 | 0.053333 | 0.053333 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | mean24 | 0.005 | 0.0058333 | 0.0058333 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | mean168 | 0.05 | 0.046667 | 0.046667 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | mean168 | 0.005 | 0.0058333 | 0.0058333 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | mean672 | 0.05 | 0.045833 | 0.045833 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | mean672 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | scan_multiscale | 0.05 | 0.0525 | 0.0525 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | scan_multiscale | 0.005 | 0.0058333 | 0.0058333 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | mosum24 | 0.05 | 0.05 | 0.05 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | mosum24 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | mosum168 | 0.05 | 0.046667 | 0.046667 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | mosum168 | 0.005 | 0.005 | 0.005 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | ph_running | 0.05 | 0.045 | 0.045 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | ph_running | 0.005 | 0.0075 | 0.0075 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | clipped_cusum | 0.05 | 0.05 | 0.05 |  |  |
| 3a907b4307d70a48 | null | oracle_unconditional | clipped_cusum | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 501b26e0b369c897 | ramp | ar1_gaussian | cusum025 | 0.05 | 0 | 1 | 0.8316666666666667 | 263.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | cusum025 | 0.005 | 0 | 1 | 0.935 | 314.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | cusum050 | 0.05 | 0 | 0.99833 | 0.7733333333333333 | 278.5 |
| 501b26e0b369c897 | ramp | ar1_gaussian | cusum050 | 0.005 | 0 | 0.98333 | 0.8666666666666667 | 343.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | ewma005 | 0.05 | 0 | 0.99667 | 0.795 | 257.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | ewma005 | 0.005 | 0 | 0.94667 | 0.825 | 316.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | ewma020 | 0.05 | 0 | 0.97333 | 0.695 | 234.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | ewma020 | 0.005 | 0 | 0.83167 | 0.6666666666666666 | 321.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | mean24 | 0.05 | 0 | 0.96667 | 0.78 | 291.5 |
| 501b26e0b369c897 | ramp | ar1_gaussian | mean24 | 0.005 | 0 | 0.84333 | 0.7416666666666667 | 344.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | mean168 | 0.05 | 0 | 1 | 0.93 | 265.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | mean168 | 0.005 | 0 | 1 | 0.965 | 312.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | mean672 | 0.005 | 0 | 0.98 | 0.98 | 491.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.8083333333333333 | 274.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.9033333333333333 | 330.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | mosum24 | 0.05 | 0 | 0.25167 | 0.19833333333333333 | 291.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | mosum24 | 0.005 | 0 | 0.083333 | 0.07 | 297.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | mosum168 | 0.05 | 0 | 0.85167 | 0.8516666666666667 | 307.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | mosum168 | 0.005 | 0 | 0.49333 | 0.49333333333333335 | 336.5 |
| 501b26e0b369c897 | ramp | ar1_gaussian | ph_running | 0.05 | 0 | 0.99333 | 0.9866666666666667 | 308.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | ph_running | 0.005 | 0 | 0.945 | 0.945 | 380.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.8483333333333334 | 272.0 |
| 501b26e0b369c897 | ramp | ar1_gaussian | clipped_cusum | 0.005 | 0 | 1 | 0.9466666666666667 | 321.5 |
| 501b26e0b369c897 | ramp | arp_gaussian | cusum025 | 0.05 | 0 | 1 | 0.8633333333333333 | 281.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | cusum025 | 0.005 | 0 | 0.99333 | 0.9383333333333334 | 329.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | cusum050 | 0.05 | 0 | 0.99333 | 0.7933333333333333 | 295.5 |
| 501b26e0b369c897 | ramp | arp_gaussian | cusum050 | 0.005 | 0 | 0.965 | 0.8783333333333333 | 364.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | ewma005 | 0.05 | 0 | 0.98333 | 0.8 | 276.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | ewma005 | 0.005 | 0 | 0.89833 | 0.79 | 349.5 |
| 501b26e0b369c897 | ramp | arp_gaussian | ewma020 | 0.05 | 0 | 0.95 | 0.6933333333333334 | 252.5 |
| 501b26e0b369c897 | ramp | arp_gaussian | ewma020 | 0.005 | 0 | 0.78 | 0.6416666666666667 | 316.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | mean24 | 0.05 | 0 | 0.93 | 0.7666666666666667 | 299.5 |
| 501b26e0b369c897 | ramp | arp_gaussian | mean24 | 0.005 | 0 | 0.77 | 0.68 | 359.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | mean168 | 0.05 | 0 | 1 | 0.9433333333333334 | 277.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | mean168 | 0.005 | 0 | 0.98667 | 0.96 | 330.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | mean672 | 0.05 | 0 | 0.995 | 0.995 | 491.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | mean672 | 0.005 | 0 | 0.96 | 0.96 | 491.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.835 | 291.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | scan_multiscale | 0.005 | 0 | 0.99167 | 0.9066666666666666 | 344.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | mosum24 | 0.05 | 0 | 0.20667 | 0.16333333333333333 | 295.5 |
| 501b26e0b369c897 | ramp | arp_gaussian | mosum24 | 0.005 | 0 | 0.06 | 0.05333333333333334 | 273.5 |
| 501b26e0b369c897 | ramp | arp_gaussian | mosum168 | 0.05 | 0 | 0.74833 | 0.7483333333333333 | 309.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | mosum168 | 0.005 | 0 | 0.395 | 0.395 | 344.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | ph_running | 0.05 | 0 | 0.98833 | 0.985 | 321.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | ph_running | 0.005 | 0 | 0.91 | 0.91 | 397.0 |
| 501b26e0b369c897 | ramp | arp_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.88 | 285.5 |
| 501b26e0b369c897 | ramp | arp_gaussian | clipped_cusum | 0.005 | 0 | 0.99167 | 0.9466666666666667 | 335.0 |
| 501b26e0b369c897 | ramp | arp_t | cusum025 | 0.05 | 0 | 1 | 0.8616666666666667 | 281.0 |
| 501b26e0b369c897 | ramp | arp_t | cusum025 | 0.005 | 0 | 0.995 | 0.9483333333333334 | 335.0 |
| 501b26e0b369c897 | ramp | arp_t | cusum050 | 0.05 | 0 | 0.99333 | 0.7966666666666666 | 297.5 |
| 501b26e0b369c897 | ramp | arp_t | cusum050 | 0.005 | 0 | 0.97333 | 0.885 | 365.0 |
| 501b26e0b369c897 | ramp | arp_t | ewma005 | 0.05 | 0 | 0.98 | 0.8066666666666666 | 278.5 |
| 501b26e0b369c897 | ramp | arp_t | ewma005 | 0.005 | 0 | 0.90667 | 0.8033333333333333 | 355.0 |
| 501b26e0b369c897 | ramp | arp_t | ewma020 | 0.05 | 0 | 0.94167 | 0.7 | 261.5 |
| 501b26e0b369c897 | ramp | arp_t | ewma020 | 0.005 | 0 | 0.73667 | 0.6183333333333333 | 336.0 |
| 501b26e0b369c897 | ramp | arp_t | mean24 | 0.05 | 0 | 0.93 | 0.7666666666666667 | 300.0 |
| 501b26e0b369c897 | ramp | arp_t | mean24 | 0.005 | 0 | 0.78333 | 0.6983333333333334 | 362.0 |
| 501b26e0b369c897 | ramp | arp_t | mean168 | 0.05 | 0 | 1 | 0.94 | 275.0 |
| 501b26e0b369c897 | ramp | arp_t | mean168 | 0.005 | 0 | 0.99333 | 0.9683333333333334 | 337.0 |
| 501b26e0b369c897 | ramp | arp_t | mean672 | 0.05 | 0 | 0.995 | 0.995 | 491.0 |
| 501b26e0b369c897 | ramp | arp_t | mean672 | 0.005 | 0 | 0.965 | 0.965 | 491.0 |
| 501b26e0b369c897 | ramp | arp_t | scan_multiscale | 0.05 | 0 | 1 | 0.83 | 292.0 |
| 501b26e0b369c897 | ramp | arp_t | scan_multiscale | 0.005 | 0 | 0.99333 | 0.91 | 352.0 |
| 501b26e0b369c897 | ramp | arp_t | mosum24 | 0.05 | 0 | 0.20167 | 0.16 | 295.5 |
| 501b26e0b369c897 | ramp | arp_t | mosum24 | 0.005 | 0 | 0.055 | 0.04833333333333333 | 289.0 |
| 501b26e0b369c897 | ramp | arp_t | mosum168 | 0.05 | 0 | 0.765 | 0.765 | 306.0 |
| 501b26e0b369c897 | ramp | arp_t | mosum168 | 0.005 | 0 | 0.4 | 0.4 | 345.5 |
| 501b26e0b369c897 | ramp | arp_t | ph_running | 0.05 | 0 | 0.99167 | 0.9883333333333333 | 323.0 |
| 501b26e0b369c897 | ramp | arp_t | ph_running | 0.005 | 0 | 0.915 | 0.915 | 393.0 |
| 501b26e0b369c897 | ramp | arp_t | clipped_cusum | 0.05 | 0 | 1 | 0.8783333333333333 | 286.0 |
| 501b26e0b369c897 | ramp | arp_t | clipped_cusum | 0.005 | 0 | 0.995 | 0.9483333333333334 | 340.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | cusum025 | 0.05 | 0 | 0.995 | 0.9383333333333334 | 326.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | cusum025 | 0.005 | 0 | 0.95333 | 0.9266666666666666 | 378.5 |
| 501b26e0b369c897 | ramp | stationary_block24 | cusum050 | 0.05 | 0 | 0.92833 | 0.8533333333333334 | 382.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | cusum050 | 0.005 | 0 | 0.84667 | 0.815 | 416.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | ewma005 | 0.05 | 0 | 0.73333 | 0.66 | 366.5 |
| 501b26e0b369c897 | ramp | stationary_block24 | ewma005 | 0.005 | 0 | 0.55833 | 0.5183333333333333 | 397.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | ewma020 | 0.05 | 0 | 0.51 | 0.43833333333333335 | 353.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | ewma020 | 0.005 | 0 | 0.41667 | 0.36833333333333335 | 363.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | mean24 | 0.05 | 0 | 0.62 | 0.56 | 371.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | mean24 | 0.005 | 0 | 0.41833 | 0.39166666666666666 | 396.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | mean168 | 0.05 | 0 | 0.99167 | 0.9533333333333334 | 308.5 |
| 501b26e0b369c897 | ramp | stationary_block24 | mean168 | 0.005 | 0 | 0.89833 | 0.88 | 380.5 |
| 501b26e0b369c897 | ramp | stationary_block24 | mean672 | 0.05 | 0 | 0.99 | 0.99 | 491.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | mean672 | 0.005 | 0 | 0.91167 | 0.9116666666666666 | 491.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | scan_multiscale | 0.05 | 0 | 0.96167 | 0.8966666666666666 | 364.5 |
| 501b26e0b369c897 | ramp | stationary_block24 | scan_multiscale | 0.005 | 0 | 0.89667 | 0.8666666666666667 | 406.5 |
| 501b26e0b369c897 | ramp | stationary_block24 | mosum24 | 0.05 | 0 | 0.14 | 0.115 | 297.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | mosum24 | 0.005 | 0 | 0.055 | 0.05 | 281.5 |
| 501b26e0b369c897 | ramp | stationary_block24 | mosum168 | 0.05 | 0 | 0.69 | 0.69 | 316.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | mosum168 | 0.005 | 0 | 0.32667 | 0.32666666666666666 | 341.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | ph_running | 0.05 | 0 | 0.98667 | 0.9833333333333333 | 324.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | ph_running | 0.005 | 0 | 0.92 | 0.92 | 395.5 |
| 501b26e0b369c897 | ramp | stationary_block24 | clipped_cusum | 0.05 | 0 | 0.99667 | 0.9316666666666666 | 322.0 |
| 501b26e0b369c897 | ramp | stationary_block24 | clipped_cusum | 0.005 | 0 | 0.96333 | 0.9333333333333333 | 377.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | cusum025 | 0.05 | 0 | 0.99333 | 0.9833333333333333 | 399.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | cusum025 | 0.005 | 0 | 0.51333 | 0.5133333333333333 | 484.5 |
| 501b26e0b369c897 | ramp | oracle_unconditional | cusum050 | 0.05 | 0 | 0.84333 | 0.8333333333333334 | 442.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | cusum050 | 0.005 | 0 | 0.27 | 0.27 | 490.5 |
| 501b26e0b369c897 | ramp | oracle_unconditional | ewma005 | 0.05 | 0 | 0.40167 | 0.39 | 417.5 |
| 501b26e0b369c897 | ramp | oracle_unconditional | ewma005 | 0.005 | 0 | 0.081667 | 0.08166666666666667 | 470.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | ewma020 | 0.05 | 0 | 0.22333 | 0.20833333333333334 | 408.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | ewma020 | 0.005 | 0 | 0.058333 | 0.056666666666666664 | 418.5 |
| 501b26e0b369c897 | ramp | oracle_unconditional | mean24 | 0.05 | 0 | 0.26833 | 0.26 | 413.5 |
| 501b26e0b369c897 | ramp | oracle_unconditional | mean24 | 0.005 | 0 | 0.05 | 0.05 | 464.5 |
| 501b26e0b369c897 | ramp | oracle_unconditional | mean168 | 0.05 | 0 | 0.96333 | 0.955 | 408.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | mean168 | 0.005 | 0 | 0.185 | 0.185 | 482.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | mean672 | 0.05 | 0 | 0.98667 | 0.9866666666666667 | 491.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | mean672 | 0.005 | 0 | 0.63833 | 0.6383333333333333 | 491.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | scan_multiscale | 0.05 | 0 | 0.92167 | 0.9116666666666666 | 441.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | scan_multiscale | 0.005 | 0 | 0.23833 | 0.23833333333333334 | 495.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | mosum24 | 0.05 | 0 | 0.05 | 0.043333333333333335 | 295.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | mosum24 | 0.005 | 0 | 0.005 | 0.005 | 234.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | mosum168 | 0.05 | 0 | 0.31833 | 0.31833333333333336 | 339.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | mosum168 | 0.005 | 0 | 0.048333 | 0.04833333333333333 | 344.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | ph_running | 0.05 | 0 | 0.945 | 0.945 | 385.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | ph_running | 0.005 | 0 | 0.70833 | 0.7083333333333334 | 473.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | clipped_cusum | 0.05 | 0 | 0.99833 | 0.9866666666666667 | 395.0 |
| 501b26e0b369c897 | ramp | oracle_unconditional | clipped_cusum | 0.005 | 0 | 0.57333 | 0.5733333333333334 | 485.0 |
| 501b26e0b369c897 | null | ar1_gaussian | cusum025 | 0.05 | 0.41417 | 0.41417 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | cusum025 | 0.005 | 0.22417 | 0.22417 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | cusum050 | 0.05 | 0.55 | 0.55 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | cusum050 | 0.005 | 0.33167 | 0.33167 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | ewma005 | 0.05 | 0.52167 | 0.52167 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | ewma005 | 0.005 | 0.33083 | 0.33083 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | ewma020 | 0.05 | 0.65667 | 0.65667 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | ewma020 | 0.005 | 0.4125 | 0.4125 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | mean24 | 0.05 | 0.49167 | 0.49167 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | mean24 | 0.005 | 0.30417 | 0.30417 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | mean168 | 0.05 | 0.28167 | 0.28167 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | mean168 | 0.005 | 0.15917 | 0.15917 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | mean672 | 0.05 | 0.14917 | 0.14917 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | mean672 | 0.005 | 0.0575 | 0.0575 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | scan_multiscale | 0.05 | 0.4725 | 0.4725 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | scan_multiscale | 0.005 | 0.3 | 0.3 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | mosum24 | 0.05 | 0.20917 | 0.20917 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | mosum24 | 0.005 | 0.078333 | 0.078333 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | mosum168 | 0.05 | 0.195 | 0.195 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | mosum168 | 0.005 | 0.078333 | 0.078333 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | ph_running | 0.05 | 0.18833 | 0.18833 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | ph_running | 0.005 | 0.064167 | 0.064167 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | clipped_cusum | 0.05 | 0.3875 | 0.3875 |  |  |
| 501b26e0b369c897 | null | ar1_gaussian | clipped_cusum | 0.005 | 0.20083 | 0.20083 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | cusum025 | 0.05 | 0.36417 | 0.36417 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | cusum025 | 0.005 | 0.1875 | 0.1875 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | cusum050 | 0.05 | 0.48 | 0.48 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | cusum050 | 0.005 | 0.27917 | 0.27917 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | ewma005 | 0.05 | 0.46583 | 0.46583 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | ewma005 | 0.005 | 0.2825 | 0.2825 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | ewma020 | 0.05 | 0.61333 | 0.61333 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | ewma020 | 0.005 | 0.3725 | 0.3725 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | mean24 | 0.05 | 0.44583 | 0.44583 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | mean24 | 0.005 | 0.25167 | 0.25167 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | mean168 | 0.05 | 0.2675 | 0.2675 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | mean168 | 0.005 | 0.13583 | 0.13583 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | mean672 | 0.05 | 0.13667 | 0.13667 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | mean672 | 0.005 | 0.05 | 0.05 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | scan_multiscale | 0.05 | 0.42 | 0.42 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | scan_multiscale | 0.005 | 0.2475 | 0.2475 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | mosum24 | 0.05 | 0.17083 | 0.17083 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | mosum24 | 0.005 | 0.06 | 0.06 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | mosum168 | 0.05 | 0.16917 | 0.16917 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | mosum168 | 0.005 | 0.063333 | 0.063333 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | ph_running | 0.05 | 0.16167 | 0.16167 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | ph_running | 0.005 | 0.045833 | 0.045833 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | clipped_cusum | 0.05 | 0.33833 | 0.33833 |  |  |
| 501b26e0b369c897 | null | arp_gaussian | clipped_cusum | 0.005 | 0.17083 | 0.17083 |  |  |
| 501b26e0b369c897 | null | arp_t | cusum025 | 0.05 | 0.35667 | 0.35667 |  |  |
| 501b26e0b369c897 | null | arp_t | cusum025 | 0.005 | 0.1975 | 0.1975 |  |  |
| 501b26e0b369c897 | null | arp_t | cusum050 | 0.05 | 0.47583 | 0.47583 |  |  |
| 501b26e0b369c897 | null | arp_t | cusum050 | 0.005 | 0.28 | 0.28 |  |  |
| 501b26e0b369c897 | null | arp_t | ewma005 | 0.05 | 0.4575 | 0.4575 |  |  |
| 501b26e0b369c897 | null | arp_t | ewma005 | 0.005 | 0.27667 | 0.27667 |  |  |
| 501b26e0b369c897 | null | arp_t | ewma020 | 0.05 | 0.58083 | 0.58083 |  |  |
| 501b26e0b369c897 | null | arp_t | ewma020 | 0.005 | 0.32583 | 0.32583 |  |  |
| 501b26e0b369c897 | null | arp_t | mean24 | 0.05 | 0.435 | 0.435 |  |  |
| 501b26e0b369c897 | null | arp_t | mean24 | 0.005 | 0.25333 | 0.25333 |  |  |
| 501b26e0b369c897 | null | arp_t | mean168 | 0.05 | 0.2625 | 0.2625 |  |  |
| 501b26e0b369c897 | null | arp_t | mean168 | 0.005 | 0.14583 | 0.14583 |  |  |
| 501b26e0b369c897 | null | arp_t | mean672 | 0.05 | 0.14 | 0.14 |  |  |
| 501b26e0b369c897 | null | arp_t | mean672 | 0.005 | 0.049167 | 0.049167 |  |  |
| 501b26e0b369c897 | null | arp_t | scan_multiscale | 0.05 | 0.41833 | 0.41833 |  |  |
| 501b26e0b369c897 | null | arp_t | scan_multiscale | 0.005 | 0.25917 | 0.25917 |  |  |
| 501b26e0b369c897 | null | arp_t | mosum24 | 0.05 | 0.16667 | 0.16667 |  |  |
| 501b26e0b369c897 | null | arp_t | mosum24 | 0.005 | 0.060833 | 0.060833 |  |  |
| 501b26e0b369c897 | null | arp_t | mosum168 | 0.05 | 0.16417 | 0.16417 |  |  |
| 501b26e0b369c897 | null | arp_t | mosum168 | 0.005 | 0.065833 | 0.065833 |  |  |
| 501b26e0b369c897 | null | arp_t | ph_running | 0.05 | 0.16 | 0.16 |  |  |
| 501b26e0b369c897 | null | arp_t | ph_running | 0.005 | 0.046667 | 0.046667 |  |  |
| 501b26e0b369c897 | null | arp_t | clipped_cusum | 0.05 | 0.33167 | 0.33167 |  |  |
| 501b26e0b369c897 | null | arp_t | clipped_cusum | 0.005 | 0.17083 | 0.17083 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | cusum025 | 0.05 | 0.22333 | 0.22333 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | cusum025 | 0.005 | 0.10083 | 0.10083 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | cusum050 | 0.05 | 0.22667 | 0.22667 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | cusum050 | 0.005 | 0.12 | 0.12 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | ewma005 | 0.05 | 0.2075 | 0.2075 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | ewma005 | 0.005 | 0.12667 | 0.12667 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | ewma020 | 0.05 | 0.20167 | 0.20167 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | ewma020 | 0.005 | 0.13667 | 0.13667 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | mean24 | 0.05 | 0.20583 | 0.20583 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | mean24 | 0.005 | 0.115 | 0.115 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | mean168 | 0.05 | 0.19333 | 0.19333 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | mean168 | 0.005 | 0.079167 | 0.079167 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | mean672 | 0.05 | 0.1125 | 0.1125 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | mean672 | 0.005 | 0.035833 | 0.035833 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | scan_multiscale | 0.05 | 0.21667 | 0.21667 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | scan_multiscale | 0.005 | 0.11917 | 0.11917 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | mosum24 | 0.05 | 0.12667 | 0.12667 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | mosum24 | 0.005 | 0.050833 | 0.050833 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | mosum168 | 0.05 | 0.14417 | 0.14417 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | mosum168 | 0.005 | 0.0525 | 0.0525 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | ph_running | 0.05 | 0.15333 | 0.15333 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | ph_running | 0.005 | 0.053333 | 0.053333 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | clipped_cusum | 0.05 | 0.22333 | 0.22333 |  |  |
| 501b26e0b369c897 | null | stationary_block24 | clipped_cusum | 0.005 | 0.099167 | 0.099167 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | cusum025 | 0.05 | 0.056667 | 0.056667 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | cusum025 | 0.005 | 0.00083333 | 0.00083333 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | cusum050 | 0.05 | 0.055833 | 0.055833 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | cusum050 | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | ewma005 | 0.05 | 0.059167 | 0.059167 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | ewma005 | 0.005 | 0.005 | 0.005 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | ewma020 | 0.05 | 0.049167 | 0.049167 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | ewma020 | 0.005 | 0.013333 | 0.013333 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | mean24 | 0.05 | 0.055 | 0.055 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | mean24 | 0.005 | 0.0083333 | 0.0083333 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | mean168 | 0.05 | 0.049167 | 0.049167 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | mean168 | 0.005 | 0.0041667 | 0.0041667 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | mean672 | 0.05 | 0.053333 | 0.053333 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | mean672 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | scan_multiscale | 0.05 | 0.0575 | 0.0575 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | scan_multiscale | 0.005 | 0.0025 | 0.0025 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | mosum24 | 0.05 | 0.046667 | 0.046667 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | mosum24 | 0.005 | 0.011667 | 0.011667 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | mosum168 | 0.05 | 0.05 | 0.05 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | mosum168 | 0.005 | 0.005 | 0.005 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | ph_running | 0.05 | 0.054167 | 0.054167 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | ph_running | 0.005 | 0.0075 | 0.0075 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | clipped_cusum | 0.05 | 0.055 | 0.055 |  |  |
| 501b26e0b369c897 | null | oracle_unconditional | clipped_cusum | 0.005 | 0 | 0 |  |  |
| 501b26e0b369c897 | step_mid | ar1_gaussian | cusum025 | 0.05 | 0 | 1 | 0.8716666666666667 | 101.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | cusum025 | 0.005 | 0 | 0.98167 | 0.915 | 150.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | cusum050 | 0.05 | 0 | 0.95667 | 0.76 | 106.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | cusum050 | 0.005 | 0 | 0.84333 | 0.7466666666666667 | 147.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | ewma005 | 0.05 | 0 | 0.96 | 0.785 | 101.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | ewma005 | 0.005 | 0 | 0.83333 | 0.7333333333333333 | 146.5 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | ewma020 | 0.05 | 0 | 0.94333 | 0.6883333333333334 | 106.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | ewma020 | 0.005 | 0 | 0.755 | 0.6166666666666667 | 148.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | mean24 | 0.05 | 0 | 0.92667 | 0.775 | 115.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | mean24 | 0.005 | 0 | 0.72333 | 0.64 | 159.5 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | mean168 | 0.05 | 0 | 0.99667 | 0.9316666666666666 | 119.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | mean168 | 0.005 | 0 | 0.95167 | 0.9166666666666666 | 151.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | mean672 | 0.005 | 0 | 0.98833 | 0.9883333333333333 | 491.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.8583333333333333 | 110.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | scan_multiscale | 0.005 | 0 | 0.98167 | 0.8933333333333333 | 162.5 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | mosum24 | 0.05 | 0 | 0.24667 | 0.20833333333333334 | 239.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | mosum24 | 0.005 | 0 | 0.066667 | 0.051666666666666666 | 151.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | mosum168 | 0.05 | 0 | 0.745 | 0.745 | 155.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | mosum168 | 0.005 | 0 | 0.47 | 0.47 | 155.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | ph_running | 0.05 | 0 | 0.90333 | 0.895 | 163.0 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | ph_running | 0.005 | 0 | 0.73 | 0.73 | 256.5 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.8833333333333333 | 104.5 |
| 501b26e0b369c897 | step_mid | ar1_gaussian | clipped_cusum | 0.005 | 0 | 0.98 | 0.9216666666666666 | 155.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | cusum025 | 0.05 | 0 | 0.99 | 0.8883333333333333 | 115.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | cusum025 | 0.005 | 0 | 0.95833 | 0.905 | 166.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | cusum050 | 0.05 | 0 | 0.915 | 0.7683333333333333 | 112.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | cusum050 | 0.005 | 0 | 0.79167 | 0.7133333333333334 | 156.5 |
| 501b26e0b369c897 | step_mid | arp_gaussian | ewma005 | 0.05 | 0 | 0.93167 | 0.79 | 107.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | ewma005 | 0.005 | 0 | 0.75 | 0.6616666666666666 | 156.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | ewma020 | 0.05 | 0 | 0.91167 | 0.675 | 120.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | ewma020 | 0.005 | 0 | 0.68333 | 0.5633333333333334 | 166.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | mean24 | 0.05 | 0 | 0.86 | 0.7283333333333334 | 130.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | mean24 | 0.005 | 0 | 0.645 | 0.5733333333333334 | 179.5 |
| 501b26e0b369c897 | step_mid | arp_gaussian | mean168 | 0.05 | 0 | 0.98 | 0.9233333333333333 | 127.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | mean168 | 0.005 | 0 | 0.895 | 0.87 | 154.5 |
| 501b26e0b369c897 | step_mid | arp_gaussian | mean672 | 0.05 | 0 | 0.99833 | 0.9983333333333333 | 491.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | mean672 | 0.005 | 0 | 0.95167 | 0.9516666666666667 | 491.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | scan_multiscale | 0.05 | 0 | 0.985 | 0.875 | 123.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | scan_multiscale | 0.005 | 0 | 0.94333 | 0.8716666666666667 | 171.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | mosum24 | 0.05 | 0 | 0.17667 | 0.15 | 216.5 |
| 501b26e0b369c897 | step_mid | arp_gaussian | mosum24 | 0.005 | 0 | 0.046667 | 0.03833333333333333 | 135.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | mosum168 | 0.05 | 0 | 0.68 | 0.68 | 155.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | mosum168 | 0.005 | 0 | 0.39167 | 0.39166666666666666 | 156.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | ph_running | 0.05 | 0 | 0.875 | 0.8683333333333333 | 186.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | ph_running | 0.005 | 0 | 0.63333 | 0.6333333333333333 | 282.0 |
| 501b26e0b369c897 | step_mid | arp_gaussian | clipped_cusum | 0.05 | 0 | 0.98667 | 0.8933333333333333 | 117.5 |
| 501b26e0b369c897 | step_mid | arp_gaussian | clipped_cusum | 0.005 | 0 | 0.95667 | 0.915 | 171.0 |
| 501b26e0b369c897 | step_mid | arp_t | cusum025 | 0.05 | 0 | 0.99333 | 0.8883333333333333 | 112.0 |
| 501b26e0b369c897 | step_mid | arp_t | cusum025 | 0.005 | 0 | 0.96333 | 0.9166666666666666 | 160.5 |
| 501b26e0b369c897 | step_mid | arp_t | cusum050 | 0.05 | 0 | 0.915 | 0.7666666666666667 | 111.0 |
| 501b26e0b369c897 | step_mid | arp_t | cusum050 | 0.005 | 0 | 0.79167 | 0.7183333333333334 | 160.0 |
| 501b26e0b369c897 | step_mid | arp_t | ewma005 | 0.05 | 0 | 0.92667 | 0.7833333333333333 | 107.5 |
| 501b26e0b369c897 | step_mid | arp_t | ewma005 | 0.005 | 0 | 0.745 | 0.6616666666666666 | 165.0 |
| 501b26e0b369c897 | step_mid | arp_t | ewma020 | 0.05 | 0 | 0.88667 | 0.6716666666666666 | 124.0 |
| 501b26e0b369c897 | step_mid | arp_t | ewma020 | 0.005 | 0 | 0.645 | 0.5516666666666666 | 172.0 |
| 501b26e0b369c897 | step_mid | arp_t | mean24 | 0.05 | 0 | 0.84833 | 0.73 | 131.5 |
| 501b26e0b369c897 | step_mid | arp_t | mean24 | 0.005 | 0 | 0.61333 | 0.55 | 194.0 |
| 501b26e0b369c897 | step_mid | arp_t | mean168 | 0.05 | 0 | 0.985 | 0.93 | 127.0 |
| 501b26e0b369c897 | step_mid | arp_t | mean168 | 0.005 | 0 | 0.90333 | 0.88 | 153.0 |
| 501b26e0b369c897 | step_mid | arp_t | mean672 | 0.05 | 0 | 0.99667 | 0.9966666666666667 | 491.0 |
| 501b26e0b369c897 | step_mid | arp_t | mean672 | 0.005 | 0 | 0.96 | 0.96 | 491.0 |
| 501b26e0b369c897 | step_mid | arp_t | scan_multiscale | 0.05 | 0 | 0.98333 | 0.87 | 124.5 |
| 501b26e0b369c897 | step_mid | arp_t | scan_multiscale | 0.005 | 0 | 0.94667 | 0.8833333333333333 | 169.5 |
| 501b26e0b369c897 | step_mid | arp_t | mosum24 | 0.05 | 0 | 0.17667 | 0.15 | 262.0 |
| 501b26e0b369c897 | step_mid | arp_t | mosum24 | 0.005 | 0 | 0.048333 | 0.03666666666666667 | 140.0 |
| 501b26e0b369c897 | step_mid | arp_t | mosum168 | 0.05 | 0 | 0.67833 | 0.6783333333333333 | 155.0 |
| 501b26e0b369c897 | step_mid | arp_t | mosum168 | 0.005 | 0 | 0.39167 | 0.39166666666666666 | 155.0 |
| 501b26e0b369c897 | step_mid | arp_t | ph_running | 0.05 | 0 | 0.87 | 0.8633333333333333 | 186.0 |
| 501b26e0b369c897 | step_mid | arp_t | ph_running | 0.005 | 0 | 0.63667 | 0.6366666666666667 | 286.0 |
| 501b26e0b369c897 | step_mid | arp_t | clipped_cusum | 0.05 | 0 | 0.98833 | 0.8983333333333333 | 116.0 |
| 501b26e0b369c897 | step_mid | arp_t | clipped_cusum | 0.005 | 0 | 0.95667 | 0.9166666666666666 | 163.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | cusum025 | 0.05 | 0 | 0.95833 | 0.905 | 151.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | cusum025 | 0.005 | 0 | 0.86667 | 0.8416666666666667 | 217.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | cusum050 | 0.05 | 0 | 0.72333 | 0.66 | 167.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | cusum050 | 0.005 | 0 | 0.57167 | 0.535 | 223.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | ewma005 | 0.05 | 0 | 0.6 | 0.54 | 173.5 |
| 501b26e0b369c897 | step_mid | stationary_block24 | ewma005 | 0.005 | 0 | 0.40333 | 0.37 | 199.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | ewma020 | 0.05 | 0 | 0.45667 | 0.405 | 201.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | ewma020 | 0.005 | 0 | 0.35 | 0.315 | 203.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | mean24 | 0.05 | 0 | 0.53167 | 0.4716666666666667 | 176.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | mean24 | 0.005 | 0 | 0.33333 | 0.30666666666666664 | 207.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | mean168 | 0.05 | 0 | 0.915 | 0.875 | 141.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | mean168 | 0.005 | 0 | 0.705 | 0.6883333333333334 | 168.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | mean672 | 0.05 | 0 | 0.995 | 0.995 | 491.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | mean672 | 0.005 | 0 | 0.90333 | 0.9033333333333333 | 491.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | scan_multiscale | 0.05 | 0 | 0.86167 | 0.8033333333333333 | 175.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | scan_multiscale | 0.005 | 0 | 0.75333 | 0.725 | 258.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | mosum24 | 0.05 | 0 | 0.11833 | 0.1 | 181.5 |
| 501b26e0b369c897 | step_mid | stationary_block24 | mosum24 | 0.005 | 0 | 0.041667 | 0.03333333333333333 | 157.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | mosum168 | 0.05 | 0 | 0.62333 | 0.6233333333333333 | 155.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | mosum168 | 0.005 | 0 | 0.32 | 0.32 | 155.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | ph_running | 0.05 | 0 | 0.85667 | 0.85 | 190.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | ph_running | 0.005 | 0 | 0.64833 | 0.6483333333333333 | 271.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | clipped_cusum | 0.05 | 0 | 0.95667 | 0.8983333333333333 | 151.0 |
| 501b26e0b369c897 | step_mid | stationary_block24 | clipped_cusum | 0.005 | 0 | 0.875 | 0.8516666666666667 | 213.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | cusum025 | 0.05 | 0 | 0.90333 | 0.8933333333333333 | 258.5 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | cusum025 | 0.005 | 0 | 0.40333 | 0.4033333333333333 | 416.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | cusum050 | 0.05 | 0 | 0.47333 | 0.4583333333333333 | 253.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | cusum050 | 0.005 | 0 | 0.11833 | 0.11833333333333333 | 348.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | ewma005 | 0.05 | 0 | 0.26 | 0.24833333333333332 | 255.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | ewma005 | 0.005 | 0 | 0.036667 | 0.03666666666666667 | 304.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | ewma020 | 0.05 | 0 | 0.15 | 0.13666666666666666 | 262.5 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | ewma020 | 0.005 | 0 | 0.028333 | 0.02666666666666667 | 287.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | mean24 | 0.05 | 0 | 0.18667 | 0.17666666666666667 | 254.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | mean24 | 0.005 | 0 | 0.028333 | 0.028333333333333332 | 318.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | mean168 | 0.05 | 0 | 0.66833 | 0.66 | 208.5 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | mean168 | 0.005 | 0 | 0.08 | 0.08 | 298.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | mean672 | 0.05 | 0 | 0.99 | 0.99 | 491.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | mean672 | 0.005 | 0 | 0.67 | 0.67 | 491.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | scan_multiscale | 0.05 | 0 | 0.70333 | 0.69 | 308.5 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | scan_multiscale | 0.005 | 0 | 0.12667 | 0.12666666666666668 | 359.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | mosum24 | 0.05 | 0 | 0.033333 | 0.02666666666666667 | 205.5 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | mosum24 | 0.005 | 0 | 0.0033333 | 0.0033333333333333335 | 268.5 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | mosum168 | 0.05 | 0 | 0.33167 | 0.33166666666666667 | 157.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | mosum168 | 0.005 | 0 | 0.04 | 0.04 | 164.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | ph_running | 0.05 | 0 | 0.71167 | 0.7116666666666667 | 273.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | ph_running | 0.005 | 0 | 0.255 | 0.255 | 391.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | clipped_cusum | 0.05 | 0 | 0.91167 | 0.9 | 250.0 |
| 501b26e0b369c897 | step_mid | oracle_unconditional | clipped_cusum | 0.005 | 0 | 0.44167 | 0.44166666666666665 | 416.0 |
| 390de7a34f2a5039 | null | ar1_gaussian | cusum025 | 0.05 | 0.0725 | 0.0725 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | cusum025 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | cusum050 | 0.05 | 0.18583 | 0.18583 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | cusum050 | 0.005 | 0.0325 | 0.0325 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | ewma005 | 0.05 | 0.19917 | 0.19917 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | ewma005 | 0.005 | 0.0525 | 0.0525 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | ewma020 | 0.05 | 0.48333 | 0.48333 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | ewma020 | 0.005 | 0.20583 | 0.20583 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | mean24 | 0.05 | 0.16917 | 0.16917 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | mean24 | 0.005 | 0.045833 | 0.045833 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | mean168 | 0.05 | 0.055 | 0.055 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | mean168 | 0.005 | 0.0075 | 0.0075 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | mean672 | 0.05 | 0.039167 | 0.039167 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | mean672 | 0.005 | 0.0041667 | 0.0041667 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | scan_multiscale | 0.05 | 0.14417 | 0.14417 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | scan_multiscale | 0.005 | 0.038333 | 0.038333 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | mosum24 | 0.05 | 0.048333 | 0.048333 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | mosum24 | 0.005 | 0.0083333 | 0.0083333 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | mosum168 | 0.05 | 0.026667 | 0.026667 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | mosum168 | 0.005 | 0.00083333 | 0.00083333 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | ph_running | 0.05 | 0.024167 | 0.024167 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | ph_running | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | clipped_cusum | 0.05 | 0.046667 | 0.046667 |  |  |
| 390de7a34f2a5039 | null | ar1_gaussian | clipped_cusum | 0.005 | 0.005 | 0.005 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | cusum025 | 0.05 | 0.165 | 0.165 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | cusum025 | 0.005 | 0.030833 | 0.030833 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | cusum050 | 0.05 | 0.33417 | 0.33417 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | cusum050 | 0.005 | 0.10167 | 0.10167 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | ewma005 | 0.05 | 0.31 | 0.31 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | ewma005 | 0.005 | 0.1175 | 0.1175 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | ewma020 | 0.05 | 0.60667 | 0.60667 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | ewma020 | 0.005 | 0.30833 | 0.30833 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | mean24 | 0.05 | 0.27083 | 0.27083 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | mean24 | 0.005 | 0.10917 | 0.10917 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | mean168 | 0.05 | 0.091667 | 0.091667 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | mean168 | 0.005 | 0.023333 | 0.023333 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | mean672 | 0.05 | 0.055 | 0.055 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | mean672 | 0.005 | 0.0075 | 0.0075 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | scan_multiscale | 0.05 | 0.245 | 0.245 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | scan_multiscale | 0.005 | 0.086667 | 0.086667 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | mosum24 | 0.05 | 0.1125 | 0.1125 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | mosum24 | 0.005 | 0.020833 | 0.020833 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | mosum168 | 0.05 | 0.06 | 0.06 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | mosum168 | 0.005 | 0.0058333 | 0.0058333 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | ph_running | 0.05 | 0.054167 | 0.054167 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | ph_running | 0.005 | 0.0041667 | 0.0041667 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | clipped_cusum | 0.05 | 0.13083 | 0.13083 |  |  |
| 390de7a34f2a5039 | null | arp_gaussian | clipped_cusum | 0.005 | 0.020833 | 0.020833 |  |  |
| 390de7a34f2a5039 | null | arp_t | cusum025 | 0.05 | 0.16417 | 0.16417 |  |  |
| 390de7a34f2a5039 | null | arp_t | cusum025 | 0.005 | 0.03 | 0.03 |  |  |
| 390de7a34f2a5039 | null | arp_t | cusum050 | 0.05 | 0.32583 | 0.32583 |  |  |
| 390de7a34f2a5039 | null | arp_t | cusum050 | 0.005 | 0.099167 | 0.099167 |  |  |
| 390de7a34f2a5039 | null | arp_t | ewma005 | 0.05 | 0.29333 | 0.29333 |  |  |
| 390de7a34f2a5039 | null | arp_t | ewma005 | 0.005 | 0.1125 | 0.1125 |  |  |
| 390de7a34f2a5039 | null | arp_t | ewma020 | 0.05 | 0.56917 | 0.56917 |  |  |
| 390de7a34f2a5039 | null | arp_t | ewma020 | 0.005 | 0.27 | 0.27 |  |  |
| 390de7a34f2a5039 | null | arp_t | mean24 | 0.05 | 0.26833 | 0.26833 |  |  |
| 390de7a34f2a5039 | null | arp_t | mean24 | 0.005 | 0.1 | 0.1 |  |  |
| 390de7a34f2a5039 | null | arp_t | mean168 | 0.05 | 0.099167 | 0.099167 |  |  |
| 390de7a34f2a5039 | null | arp_t | mean168 | 0.005 | 0.020833 | 0.020833 |  |  |
| 390de7a34f2a5039 | null | arp_t | mean672 | 0.05 | 0.050833 | 0.050833 |  |  |
| 390de7a34f2a5039 | null | arp_t | mean672 | 0.005 | 0.010833 | 0.010833 |  |  |
| 390de7a34f2a5039 | null | arp_t | scan_multiscale | 0.05 | 0.23667 | 0.23667 |  |  |
| 390de7a34f2a5039 | null | arp_t | scan_multiscale | 0.005 | 0.083333 | 0.083333 |  |  |
| 390de7a34f2a5039 | null | arp_t | mosum24 | 0.05 | 0.11083 | 0.11083 |  |  |
| 390de7a34f2a5039 | null | arp_t | mosum24 | 0.005 | 0.02 | 0.02 |  |  |
| 390de7a34f2a5039 | null | arp_t | mosum168 | 0.05 | 0.061667 | 0.061667 |  |  |
| 390de7a34f2a5039 | null | arp_t | mosum168 | 0.005 | 0.0075 | 0.0075 |  |  |
| 390de7a34f2a5039 | null | arp_t | ph_running | 0.05 | 0.059167 | 0.059167 |  |  |
| 390de7a34f2a5039 | null | arp_t | ph_running | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 390de7a34f2a5039 | null | arp_t | clipped_cusum | 0.05 | 0.13333 | 0.13333 |  |  |
| 390de7a34f2a5039 | null | arp_t | clipped_cusum | 0.005 | 0.02 | 0.02 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | cusum025 | 0.05 | 0.0925 | 0.0925 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | cusum025 | 0.005 | 0.013333 | 0.013333 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | cusum050 | 0.05 | 0.14417 | 0.14417 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | cusum050 | 0.005 | 0.029167 | 0.029167 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | ewma005 | 0.05 | 0.1325 | 0.1325 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | ewma005 | 0.005 | 0.035833 | 0.035833 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | ewma020 | 0.05 | 0.20417 | 0.20417 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | ewma020 | 0.005 | 0.105 | 0.105 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | mean24 | 0.05 | 0.145 | 0.145 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | mean24 | 0.005 | 0.039167 | 0.039167 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | mean168 | 0.05 | 0.074167 | 0.074167 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | mean168 | 0.005 | 0.011667 | 0.011667 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | mean672 | 0.05 | 0.051667 | 0.051667 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | mean672 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | scan_multiscale | 0.05 | 0.13333 | 0.13333 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | scan_multiscale | 0.005 | 0.0325 | 0.0325 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | mosum24 | 0.05 | 0.1075 | 0.1075 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | mosum24 | 0.005 | 0.021667 | 0.021667 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | mosum168 | 0.05 | 0.07 | 0.07 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | mosum168 | 0.005 | 0.011667 | 0.011667 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | ph_running | 0.05 | 0.068333 | 0.068333 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | ph_running | 0.005 | 0.0091667 | 0.0091667 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | clipped_cusum | 0.05 | 0.095833 | 0.095833 |  |  |
| 390de7a34f2a5039 | null | stationary_block24 | clipped_cusum | 0.005 | 0.0125 | 0.0125 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | cusum025 | 0.05 | 0.046667 | 0.046667 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | cusum025 | 0.005 | 0.005 | 0.005 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | cusum050 | 0.05 | 0.049167 | 0.049167 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | cusum050 | 0.005 | 0.005 | 0.005 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | ewma005 | 0.05 | 0.049167 | 0.049167 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | ewma005 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | ewma020 | 0.05 | 0.044167 | 0.044167 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | ewma020 | 0.005 | 0 | 0 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | mean24 | 0.05 | 0.048333 | 0.048333 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | mean24 | 0.005 | 0.005 | 0.005 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | mean168 | 0.05 | 0.053333 | 0.053333 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | mean168 | 0.005 | 0.005 | 0.005 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | mean672 | 0.05 | 0.048333 | 0.048333 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | mean672 | 0.005 | 0.0041667 | 0.0041667 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | scan_multiscale | 0.05 | 0.044167 | 0.044167 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | scan_multiscale | 0.005 | 0.005 | 0.005 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | mosum24 | 0.05 | 0.055 | 0.055 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | mosum24 | 0.005 | 0.0041667 | 0.0041667 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | mosum168 | 0.05 | 0.06 | 0.06 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | mosum168 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | ph_running | 0.05 | 0.0625 | 0.0625 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | ph_running | 0.005 | 0.0083333 | 0.0083333 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | clipped_cusum | 0.05 | 0.043333 | 0.043333 |  |  |
| 390de7a34f2a5039 | null | oracle_unconditional | clipped_cusum | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 390de7a34f2a5039 | ramp | ar1_gaussian | cusum025 | 0.05 | 0 | 1 | 0.9916666666666667 | 292.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | cusum025 | 0.005 | 0 | 1 | 1.0 | 349.5 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | cusum050 | 0.05 | 0 | 0.99833 | 0.9616666666666667 | 330.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | cusum050 | 0.005 | 0 | 0.98833 | 0.9816666666666667 | 389.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | ewma005 | 0.05 | 0 | 0.98833 | 0.9383333333333334 | 313.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | ewma005 | 0.005 | 0 | 0.86 | 0.8433333333333334 | 400.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | ewma020 | 0.05 | 0 | 0.935 | 0.79 | 288.5 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | ewma020 | 0.005 | 0 | 0.64833 | 0.5883333333333334 | 370.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | mean24 | 0.05 | 0 | 0.91667 | 0.8866666666666667 | 357.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | mean24 | 0.005 | 0 | 0.61 | 0.6 | 415.5 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | mean168 | 0.05 | 0 | 1 | 0.9966666666666667 | 286.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | mean168 | 0.005 | 0 | 1 | 1.0 | 357.5 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | mean672 | 0.005 | 0 | 0.995 | 0.995 | 491.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.975 | 307.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.9916666666666667 | 367.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | mosum24 | 0.05 | 0 | 0.073333 | 0.05333333333333334 | 337.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | mosum24 | 0.005 | 0 | 0.013333 | 0.008333333333333333 | 235.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | mosum168 | 0.05 | 0 | 0.61333 | 0.6133333333333333 | 346.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | mosum168 | 0.005 | 0 | 0.165 | 0.165 | 377.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | ph_running | 0.05 | 0 | 0.995 | 0.995 | 346.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | ph_running | 0.005 | 0 | 0.94 | 0.94 | 424.5 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.9933333333333333 | 297.0 |
| 390de7a34f2a5039 | ramp | ar1_gaussian | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 355.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | cusum025 | 0.05 | 0 | 1 | 0.9733333333333334 | 265.5 |
| 390de7a34f2a5039 | ramp | arp_gaussian | cusum025 | 0.005 | 0 | 1 | 0.9983333333333333 | 320.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | cusum050 | 0.05 | 0 | 1 | 0.9 | 294.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | cusum050 | 0.005 | 0 | 0.99167 | 0.9733333333333334 | 359.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | ewma005 | 0.05 | 0 | 0.995 | 0.9183333333333333 | 270.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | ewma005 | 0.005 | 0 | 0.94667 | 0.915 | 359.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | ewma020 | 0.05 | 0 | 0.96833 | 0.75 | 244.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | ewma020 | 0.005 | 0 | 0.79 | 0.7116666666666667 | 344.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | mean24 | 0.05 | 0 | 0.97167 | 0.9016666666666666 | 311.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | mean24 | 0.005 | 0 | 0.77167 | 0.755 | 392.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | mean168 | 0.05 | 0 | 1 | 0.9966666666666667 | 265.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | mean168 | 0.005 | 0 | 1 | 1.0 | 325.5 |
| 390de7a34f2a5039 | ramp | arp_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | mean672 | 0.005 | 0 | 0.99833 | 0.9983333333333333 | 491.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.9383333333333334 | 279.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.9883333333333333 | 335.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | mosum24 | 0.05 | 0 | 0.12667 | 0.10166666666666667 | 329.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | mosum24 | 0.005 | 0 | 0.038333 | 0.028333333333333332 | 318.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | mosum168 | 0.05 | 0 | 0.77167 | 0.7716666666666666 | 327.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | mosum168 | 0.005 | 0 | 0.31667 | 0.31666666666666665 | 372.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | ph_running | 0.05 | 0 | 0.99833 | 0.9983333333333333 | 321.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | ph_running | 0.005 | 0 | 0.96833 | 0.9683333333333334 | 398.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.9866666666666667 | 275.0 |
| 390de7a34f2a5039 | ramp | arp_gaussian | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 327.0 |
| 390de7a34f2a5039 | ramp | arp_t | cusum025 | 0.05 | 0 | 1 | 0.9683333333333334 | 266.0 |
| 390de7a34f2a5039 | ramp | arp_t | cusum025 | 0.005 | 0 | 1 | 0.995 | 322.0 |
| 390de7a34f2a5039 | ramp | arp_t | cusum050 | 0.05 | 0 | 1 | 0.9033333333333333 | 293.0 |
| 390de7a34f2a5039 | ramp | arp_t | cusum050 | 0.005 | 0 | 0.99167 | 0.97 | 360.0 |
| 390de7a34f2a5039 | ramp | arp_t | ewma005 | 0.05 | 0 | 0.995 | 0.9183333333333333 | 270.0 |
| 390de7a34f2a5039 | ramp | arp_t | ewma005 | 0.005 | 0 | 0.94 | 0.9083333333333333 | 353.0 |
| 390de7a34f2a5039 | ramp | arp_t | ewma020 | 0.05 | 0 | 0.96 | 0.7683333333333333 | 249.0 |
| 390de7a34f2a5039 | ramp | arp_t | ewma020 | 0.005 | 0 | 0.75667 | 0.6883333333333334 | 353.0 |
| 390de7a34f2a5039 | ramp | arp_t | mean24 | 0.05 | 0 | 0.97167 | 0.89 | 308.5 |
| 390de7a34f2a5039 | ramp | arp_t | mean24 | 0.005 | 0 | 0.76167 | 0.7466666666666667 | 392.0 |
| 390de7a34f2a5039 | ramp | arp_t | mean168 | 0.05 | 0 | 1 | 0.9933333333333333 | 264.5 |
| 390de7a34f2a5039 | ramp | arp_t | mean168 | 0.005 | 0 | 1 | 1.0 | 325.5 |
| 390de7a34f2a5039 | ramp | arp_t | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 390de7a34f2a5039 | ramp | arp_t | mean672 | 0.005 | 0 | 0.99833 | 0.9983333333333333 | 491.0 |
| 390de7a34f2a5039 | ramp | arp_t | scan_multiscale | 0.05 | 0 | 1 | 0.9366666666666666 | 279.5 |
| 390de7a34f2a5039 | ramp | arp_t | scan_multiscale | 0.005 | 0 | 1 | 0.985 | 336.0 |
| 390de7a34f2a5039 | ramp | arp_t | mosum24 | 0.05 | 0 | 0.11667 | 0.09333333333333334 | 346.5 |
| 390de7a34f2a5039 | ramp | arp_t | mosum24 | 0.005 | 0 | 0.036667 | 0.023333333333333334 | 303.5 |
| 390de7a34f2a5039 | ramp | arp_t | mosum168 | 0.05 | 0 | 0.77333 | 0.7733333333333333 | 326.0 |
| 390de7a34f2a5039 | ramp | arp_t | mosum168 | 0.005 | 0 | 0.315 | 0.315 | 374.0 |
| 390de7a34f2a5039 | ramp | arp_t | ph_running | 0.05 | 0 | 0.99833 | 0.9983333333333333 | 321.0 |
| 390de7a34f2a5039 | ramp | arp_t | ph_running | 0.005 | 0 | 0.965 | 0.965 | 400.0 |
| 390de7a34f2a5039 | ramp | arp_t | clipped_cusum | 0.05 | 0 | 1 | 0.9816666666666667 | 274.0 |
| 390de7a34f2a5039 | ramp | arp_t | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 326.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | cusum025 | 0.05 | 0 | 1 | 0.9866666666666667 | 288.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | cusum025 | 0.005 | 0 | 1 | 1.0 | 342.5 |
| 390de7a34f2a5039 | ramp | stationary_block24 | cusum050 | 0.05 | 0 | 0.995 | 0.9683333333333334 | 348.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | cusum050 | 0.005 | 0 | 0.965 | 0.96 | 400.5 |
| 390de7a34f2a5039 | ramp | stationary_block24 | ewma005 | 0.05 | 0 | 0.92167 | 0.8916666666666667 | 344.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | ewma005 | 0.005 | 0 | 0.71 | 0.7016666666666667 | 409.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | ewma020 | 0.05 | 0 | 0.60167 | 0.545 | 364.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | ewma020 | 0.005 | 0 | 0.42167 | 0.3933333333333333 | 386.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | mean24 | 0.05 | 0 | 0.805 | 0.7833333333333333 | 379.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | mean24 | 0.005 | 0 | 0.475 | 0.4683333333333333 | 417.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | mean168 | 0.05 | 0 | 1 | 0.9933333333333333 | 271.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | mean168 | 0.005 | 0 | 0.99833 | 0.9983333333333333 | 346.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | mean672 | 0.005 | 0 | 0.99833 | 0.9983333333333333 | 491.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | scan_multiscale | 0.05 | 0 | 1 | 0.9833333333333333 | 320.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | scan_multiscale | 0.005 | 0 | 0.99167 | 0.9866666666666667 | 370.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | mosum24 | 0.05 | 0 | 0.12 | 0.095 | 294.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | mosum24 | 0.005 | 0 | 0.041667 | 0.03 | 297.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | mosum168 | 0.05 | 0 | 0.81333 | 0.8133333333333334 | 325.5 |
| 390de7a34f2a5039 | ramp | stationary_block24 | mosum168 | 0.005 | 0 | 0.35167 | 0.3516666666666667 | 371.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | ph_running | 0.05 | 0 | 0.99833 | 0.9983333333333333 | 307.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | ph_running | 0.005 | 0 | 0.98333 | 0.9833333333333333 | 378.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | clipped_cusum | 0.05 | 0 | 1 | 0.9866666666666667 | 285.0 |
| 390de7a34f2a5039 | ramp | stationary_block24 | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 335.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | cusum025 | 0.05 | 0 | 1 | 0.995 | 300.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | cusum025 | 0.005 | 0 | 1 | 1.0 | 354.5 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | cusum050 | 0.05 | 0 | 0.99 | 0.9816666666666667 | 373.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | cusum050 | 0.005 | 0 | 0.95833 | 0.9583333333333334 | 425.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | ewma005 | 0.05 | 0 | 0.86667 | 0.8533333333333334 | 407.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | ewma005 | 0.005 | 0 | 0.33667 | 0.33666666666666667 | 461.5 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | ewma020 | 0.05 | 0 | 0.28333 | 0.26666666666666666 | 399.5 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | ewma020 | 0.005 | 0 | 0.03 | 0.028333333333333332 | 401.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | mean24 | 0.05 | 0 | 0.665 | 0.655 | 415.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | mean24 | 0.005 | 0 | 0.15167 | 0.15 | 442.5 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | mean168 | 0.05 | 0 | 1 | 0.9966666666666667 | 280.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | mean168 | 0.005 | 0 | 1 | 1.0 | 364.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 350.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | scan_multiscale | 0.005 | 0 | 0.98833 | 0.9866666666666667 | 413.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | mosum24 | 0.05 | 0 | 0.076667 | 0.056666666666666664 | 337.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | mosum24 | 0.005 | 0 | 0.0066667 | 0.005 | 236.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | mosum168 | 0.05 | 0 | 0.78 | 0.78 | 338.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | mosum168 | 0.005 | 0 | 0.22667 | 0.22666666666666666 | 383.5 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | ph_running | 0.05 | 0 | 0.99833 | 0.9983333333333333 | 314.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | ph_running | 0.005 | 0 | 0.98 | 0.98 | 389.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | clipped_cusum | 0.05 | 0 | 1 | 0.9966666666666667 | 298.0 |
| 390de7a34f2a5039 | ramp | oracle_unconditional | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 342.5 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | cusum025 | 0.05 | 0 | 1 | 0.9933333333333333 | 117.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | cusum025 | 0.005 | 0 | 0.98833 | 0.9883333333333333 | 192.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | cusum050 | 0.05 | 0 | 0.92333 | 0.89 | 135.5 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | cusum050 | 0.005 | 0 | 0.74167 | 0.7383333333333333 | 213.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | ewma005 | 0.05 | 0 | 0.92 | 0.8783333333333333 | 132.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | ewma005 | 0.005 | 0 | 0.61 | 0.6033333333333334 | 199.5 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | ewma020 | 0.05 | 0 | 0.90167 | 0.7583333333333333 | 142.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | ewma020 | 0.005 | 0 | 0.58667 | 0.53 | 195.5 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | mean24 | 0.05 | 0 | 0.78333 | 0.7466666666666667 | 176.5 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | mean24 | 0.005 | 0 | 0.38667 | 0.38166666666666665 | 219.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | mean168 | 0.05 | 0 | 1 | 0.9983333333333333 | 130.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | mean168 | 0.005 | 0 | 0.92167 | 0.9216666666666666 | 168.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | mean672 | 0.005 | 0 | 0.99 | 0.99 | 491.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.9766666666666667 | 140.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | scan_multiscale | 0.005 | 0 | 0.97333 | 0.9733333333333334 | 220.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | mosum24 | 0.05 | 0 | 0.06 | 0.055 | 191.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | mosum24 | 0.005 | 0 | 0.013333 | 0.013333333333333334 | 112.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | mosum168 | 0.05 | 0 | 0.54167 | 0.5416666666666666 | 155.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | mosum168 | 0.005 | 0 | 0.2 | 0.2 | 158.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | ph_running | 0.05 | 0 | 0.87167 | 0.8716666666666667 | 228.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | ph_running | 0.005 | 0 | 0.51167 | 0.5116666666666667 | 341.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | clipped_cusum | 0.05 | 0 | 0.99833 | 0.995 | 122.0 |
| 390de7a34f2a5039 | step_mid | ar1_gaussian | clipped_cusum | 0.005 | 0 | 0.98333 | 0.9833333333333333 | 200.5 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | cusum025 | 0.05 | 0 | 1 | 0.9733333333333334 | 97.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | cusum025 | 0.005 | 0 | 0.99667 | 0.995 | 154.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | cusum050 | 0.05 | 0 | 0.96333 | 0.8733333333333333 | 112.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | cusum050 | 0.005 | 0 | 0.85 | 0.8333333333333334 | 173.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | ewma005 | 0.05 | 0 | 0.97167 | 0.8983333333333333 | 103.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | ewma005 | 0.005 | 0 | 0.80667 | 0.785 | 170.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | ewma020 | 0.05 | 0 | 0.95333 | 0.7466666666666667 | 107.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | ewma020 | 0.005 | 0 | 0.715 | 0.6283333333333333 | 179.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | mean24 | 0.05 | 0 | 0.905 | 0.8366666666666667 | 121.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | mean24 | 0.005 | 0 | 0.585 | 0.5683333333333334 | 211.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | mean168 | 0.05 | 0 | 1 | 0.995 | 116.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | mean168 | 0.005 | 0 | 0.96667 | 0.965 | 151.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.9466666666666667 | 109.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | scan_multiscale | 0.005 | 0 | 0.995 | 0.985 | 172.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | mosum24 | 0.05 | 0 | 0.155 | 0.13 | 143.5 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | mosum24 | 0.005 | 0 | 0.028333 | 0.028333333333333332 | 223.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | mosum168 | 0.05 | 0 | 0.66833 | 0.6683333333333333 | 155.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | mosum168 | 0.005 | 0 | 0.32833 | 0.3283333333333333 | 155.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | ph_running | 0.05 | 0 | 0.91833 | 0.9183333333333333 | 185.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | ph_running | 0.005 | 0 | 0.65667 | 0.6566666666666666 | 291.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.9783333333333334 | 101.0 |
| 390de7a34f2a5039 | step_mid | arp_gaussian | clipped_cusum | 0.005 | 0 | 0.99667 | 0.995 | 165.0 |
| 390de7a34f2a5039 | step_mid | arp_t | cusum025 | 0.05 | 0 | 1 | 0.97 | 98.0 |
| 390de7a34f2a5039 | step_mid | arp_t | cusum025 | 0.005 | 0 | 0.99667 | 0.9933333333333333 | 155.0 |
| 390de7a34f2a5039 | step_mid | arp_t | cusum050 | 0.05 | 0 | 0.96167 | 0.8633333333333333 | 112.5 |
| 390de7a34f2a5039 | step_mid | arp_t | cusum050 | 0.005 | 0 | 0.85 | 0.8366666666666667 | 167.5 |
| 390de7a34f2a5039 | step_mid | arp_t | ewma005 | 0.05 | 0 | 0.96833 | 0.9 | 104.5 |
| 390de7a34f2a5039 | step_mid | arp_t | ewma005 | 0.005 | 0 | 0.78 | 0.7666666666666667 | 168.0 |
| 390de7a34f2a5039 | step_mid | arp_t | ewma020 | 0.05 | 0 | 0.94333 | 0.7616666666666667 | 112.0 |
| 390de7a34f2a5039 | step_mid | arp_t | ewma020 | 0.005 | 0 | 0.66 | 0.6016666666666667 | 194.0 |
| 390de7a34f2a5039 | step_mid | arp_t | mean24 | 0.05 | 0 | 0.90333 | 0.8316666666666667 | 121.0 |
| 390de7a34f2a5039 | step_mid | arp_t | mean24 | 0.005 | 0 | 0.57 | 0.5583333333333333 | 186.0 |
| 390de7a34f2a5039 | step_mid | arp_t | mean168 | 0.05 | 0 | 1 | 0.995 | 117.0 |
| 390de7a34f2a5039 | step_mid | arp_t | mean168 | 0.005 | 0 | 0.96667 | 0.9666666666666667 | 151.0 |
| 390de7a34f2a5039 | step_mid | arp_t | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 390de7a34f2a5039 | step_mid | arp_t | mean672 | 0.005 | 0 | 0.99667 | 0.9966666666666667 | 491.0 |
| 390de7a34f2a5039 | step_mid | arp_t | scan_multiscale | 0.05 | 0 | 1 | 0.9416666666666667 | 112.0 |
| 390de7a34f2a5039 | step_mid | arp_t | scan_multiscale | 0.005 | 0 | 0.99167 | 0.9816666666666667 | 170.0 |
| 390de7a34f2a5039 | step_mid | arp_t | mosum24 | 0.05 | 0 | 0.13667 | 0.11833333333333333 | 151.0 |
| 390de7a34f2a5039 | step_mid | arp_t | mosum24 | 0.005 | 0 | 0.026667 | 0.02666666666666667 | 247.0 |
| 390de7a34f2a5039 | step_mid | arp_t | mosum168 | 0.05 | 0 | 0.655 | 0.655 | 155.0 |
| 390de7a34f2a5039 | step_mid | arp_t | mosum168 | 0.005 | 0 | 0.35 | 0.35 | 156.0 |
| 390de7a34f2a5039 | step_mid | arp_t | ph_running | 0.05 | 0 | 0.92 | 0.92 | 185.0 |
| 390de7a34f2a5039 | step_mid | arp_t | ph_running | 0.005 | 0 | 0.67 | 0.67 | 292.0 |
| 390de7a34f2a5039 | step_mid | arp_t | clipped_cusum | 0.05 | 0 | 1 | 0.9783333333333334 | 101.0 |
| 390de7a34f2a5039 | step_mid | arp_t | clipped_cusum | 0.005 | 0 | 0.995 | 0.9916666666666667 | 161.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | cusum025 | 0.05 | 0 | 0.99667 | 0.98 | 113.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | cusum025 | 0.005 | 0 | 0.99167 | 0.99 | 174.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | cusum050 | 0.05 | 0 | 0.88333 | 0.8516666666666667 | 147.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | cusum050 | 0.005 | 0 | 0.72333 | 0.7183333333333334 | 216.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | ewma005 | 0.05 | 0 | 0.78333 | 0.7533333333333333 | 160.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | ewma005 | 0.005 | 0 | 0.47833 | 0.47 | 199.5 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | ewma020 | 0.05 | 0 | 0.50667 | 0.455 | 178.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | ewma020 | 0.005 | 0 | 0.345 | 0.31666666666666665 | 216.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | mean24 | 0.05 | 0 | 0.63833 | 0.6066666666666667 | 168.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | mean24 | 0.005 | 0 | 0.33333 | 0.3283333333333333 | 242.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | mean168 | 0.05 | 0 | 0.995 | 0.9916666666666667 | 121.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | mean168 | 0.005 | 0 | 0.93 | 0.93 | 160.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | mean672 | 0.005 | 0 | 0.99167 | 0.9916666666666667 | 491.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | scan_multiscale | 0.05 | 0 | 0.99167 | 0.9666666666666667 | 151.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | scan_multiscale | 0.005 | 0 | 0.94167 | 0.9383333333333334 | 232.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | mosum24 | 0.05 | 0 | 0.13333 | 0.11666666666666667 | 190.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | mosum24 | 0.005 | 0 | 0.048333 | 0.045 | 195.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | mosum168 | 0.05 | 0 | 0.68833 | 0.6883333333333334 | 155.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | mosum168 | 0.005 | 0 | 0.36167 | 0.3616666666666667 | 156.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | ph_running | 0.05 | 0 | 0.925 | 0.925 | 170.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | ph_running | 0.005 | 0 | 0.76667 | 0.7666666666666667 | 266.5 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | clipped_cusum | 0.05 | 0 | 0.99667 | 0.9816666666666667 | 108.0 |
| 390de7a34f2a5039 | step_mid | stationary_block24 | clipped_cusum | 0.005 | 0 | 0.99333 | 0.9916666666666667 | 169.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | cusum025 | 0.05 | 0 | 1 | 0.9933333333333333 | 128.5 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | cusum025 | 0.005 | 0 | 0.99 | 0.99 | 197.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | cusum050 | 0.05 | 0 | 0.80833 | 0.8033333333333333 | 192.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | cusum050 | 0.005 | 0 | 0.52667 | 0.5266666666666666 | 273.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | ewma005 | 0.05 | 0 | 0.58833 | 0.5833333333333334 | 215.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | ewma005 | 0.005 | 0 | 0.13833 | 0.13833333333333334 | 275.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | ewma020 | 0.05 | 0 | 0.18833 | 0.185 | 247.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | ewma020 | 0.005 | 0 | 0.026667 | 0.02666666666666667 | 227.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | mean24 | 0.05 | 0 | 0.41167 | 0.4066666666666667 | 228.5 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | mean24 | 0.005 | 0 | 0.065 | 0.065 | 289.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | mean168 | 0.05 | 0 | 1 | 0.9983333333333333 | 126.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | mean168 | 0.005 | 0 | 0.91833 | 0.9183333333333333 | 182.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | mean672 | 0.005 | 0 | 0.99833 | 0.9983333333333333 | 491.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | scan_multiscale | 0.05 | 0 | 0.99833 | 0.9933333333333333 | 188.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | scan_multiscale | 0.005 | 0 | 0.86667 | 0.8666666666666667 | 310.5 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | mosum24 | 0.05 | 0 | 0.071667 | 0.06666666666666667 | 191.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | mosum24 | 0.005 | 0 | 0.0066667 | 0.006666666666666667 | 113.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | mosum168 | 0.05 | 0 | 0.65 | 0.65 | 155.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | mosum168 | 0.005 | 0 | 0.27333 | 0.2733333333333333 | 158.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | ph_running | 0.05 | 0 | 0.92333 | 0.9233333333333333 | 177.5 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | ph_running | 0.005 | 0 | 0.74667 | 0.7466666666666667 | 289.5 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | clipped_cusum | 0.05 | 0 | 1 | 0.995 | 121.0 |
| 390de7a34f2a5039 | step_mid | oracle_unconditional | clipped_cusum | 0.005 | 0 | 0.99667 | 0.9966666666666667 | 179.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | cusum025 | 0.05 | 0 | 0.87667 | 0.8483333333333334 | 213.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | cusum025 | 0.005 | 0 | 0.69333 | 0.69 | 315.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | cusum050 | 0.05 | 0 | 0.78 | 0.69 | 188.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | cusum050 | 0.005 | 0 | 0.52667 | 0.51 | 253.5 |
| 55671e5894780c5e | step_mid | ar1_gaussian | ewma005 | 0.05 | 0 | 0.80833 | 0.6666666666666666 | 179.5 |
| 55671e5894780c5e | step_mid | ar1_gaussian | ewma005 | 0.005 | 0 | 0.55667 | 0.5 | 217.5 |
| 55671e5894780c5e | step_mid | ar1_gaussian | ewma020 | 0.05 | 0 | 0.78 | 0.5866666666666667 | 168.5 |
| 55671e5894780c5e | step_mid | ar1_gaussian | ewma020 | 0.005 | 0 | 0.515 | 0.43166666666666664 | 220.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | mean24 | 0.05 | 0 | 0.78 | 0.6333333333333333 | 180.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | mean24 | 0.005 | 0 | 0.5 | 0.43166666666666664 | 233.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | mean168 | 0.05 | 0 | 0.79667 | 0.7816666666666666 | 181.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | mean168 | 0.005 | 0 | 0.48667 | 0.48333333333333334 | 256.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | mean672 | 0.05 | 0 | 0.90667 | 0.9066666666666666 | 491.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | mean672 | 0.005 | 0 | 0.65833 | 0.6583333333333333 | 491.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | scan_multiscale | 0.05 | 0 | 0.85167 | 0.7283333333333334 | 201.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | scan_multiscale | 0.005 | 0 | 0.61167 | 0.5666666666666667 | 277.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | mosum24 | 0.05 | 0 | 0.22167 | 0.16166666666666665 | 188.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | mosum24 | 0.005 | 0 | 0.083333 | 0.06333333333333334 | 211.5 |
| 55671e5894780c5e | step_mid | ar1_gaussian | mosum168 | 0.05 | 0 | 0.26167 | 0.26166666666666666 | 158.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | mosum168 | 0.005 | 0 | 0.066667 | 0.06666666666666667 | 171.5 |
| 55671e5894780c5e | step_mid | ar1_gaussian | ph_running | 0.05 | 0 | 0.52833 | 0.5283333333333333 | 311.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | ph_running | 0.005 | 0 | 0.20333 | 0.20333333333333334 | 414.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | clipped_cusum | 0.05 | 0 | 0.87333 | 0.8516666666666667 | 220.0 |
| 55671e5894780c5e | step_mid | ar1_gaussian | clipped_cusum | 0.005 | 0 | 0.675 | 0.6733333333333333 | 326.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | cusum025 | 0.05 | 0 | 0.865 | 0.84 | 217.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | cusum025 | 0.005 | 0 | 0.665 | 0.6616666666666666 | 320.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | cusum050 | 0.05 | 0 | 0.74 | 0.655 | 209.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | cusum050 | 0.005 | 0 | 0.47333 | 0.4633333333333333 | 247.5 |
| 55671e5894780c5e | step_mid | arp_gaussian | ewma005 | 0.05 | 0 | 0.77667 | 0.64 | 182.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | ewma005 | 0.005 | 0 | 0.515 | 0.45666666666666667 | 223.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | ewma020 | 0.05 | 0 | 0.77167 | 0.5966666666666667 | 169.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | ewma020 | 0.005 | 0 | 0.50833 | 0.425 | 228.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | mean24 | 0.05 | 0 | 0.74667 | 0.61 | 186.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | mean24 | 0.005 | 0 | 0.48 | 0.4083333333333333 | 226.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | mean168 | 0.05 | 0 | 0.76833 | 0.7566666666666667 | 186.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | mean168 | 0.005 | 0 | 0.46333 | 0.4633333333333333 | 254.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | mean672 | 0.05 | 0 | 0.89667 | 0.8966666666666666 | 491.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | mean672 | 0.005 | 0 | 0.63833 | 0.6383333333333333 | 491.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | scan_multiscale | 0.05 | 0 | 0.825 | 0.7083333333333334 | 201.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | scan_multiscale | 0.005 | 0 | 0.6 | 0.555 | 289.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | mosum24 | 0.05 | 0 | 0.20833 | 0.15 | 186.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | mosum24 | 0.005 | 0 | 0.078333 | 0.06 | 157.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | mosum168 | 0.05 | 0 | 0.24333 | 0.24333333333333335 | 161.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | mosum168 | 0.005 | 0 | 0.058333 | 0.058333333333333334 | 173.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | ph_running | 0.05 | 0 | 0.51 | 0.51 | 318.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | ph_running | 0.005 | 0 | 0.16667 | 0.16666666666666666 | 423.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | clipped_cusum | 0.05 | 0 | 0.85833 | 0.845 | 226.0 |
| 55671e5894780c5e | step_mid | arp_gaussian | clipped_cusum | 0.005 | 0 | 0.62833 | 0.6266666666666667 | 326.5 |
| 55671e5894780c5e | step_mid | arp_t | cusum025 | 0.05 | 0 | 0.86 | 0.83 | 215.0 |
| 55671e5894780c5e | step_mid | arp_t | cusum025 | 0.005 | 0 | 0.66667 | 0.665 | 316.0 |
| 55671e5894780c5e | step_mid | arp_t | cusum050 | 0.05 | 0 | 0.74167 | 0.65 | 202.0 |
| 55671e5894780c5e | step_mid | arp_t | cusum050 | 0.005 | 0 | 0.51167 | 0.495 | 261.0 |
| 55671e5894780c5e | step_mid | arp_t | ewma005 | 0.05 | 0 | 0.76667 | 0.6283333333333333 | 180.0 |
| 55671e5894780c5e | step_mid | arp_t | ewma005 | 0.005 | 0 | 0.54167 | 0.4716666666666667 | 243.0 |
| 55671e5894780c5e | step_mid | arp_t | ewma020 | 0.05 | 0 | 0.755 | 0.5766666666666667 | 169.0 |
| 55671e5894780c5e | step_mid | arp_t | ewma020 | 0.005 | 0 | 0.49 | 0.4066666666666667 | 240.5 |
| 55671e5894780c5e | step_mid | arp_t | mean24 | 0.05 | 0 | 0.745 | 0.6083333333333333 | 188.0 |
| 55671e5894780c5e | step_mid | arp_t | mean24 | 0.005 | 0 | 0.46833 | 0.39666666666666667 | 242.5 |
| 55671e5894780c5e | step_mid | arp_t | mean168 | 0.05 | 0 | 0.765 | 0.7516666666666667 | 185.0 |
| 55671e5894780c5e | step_mid | arp_t | mean168 | 0.005 | 0 | 0.47 | 0.4683333333333333 | 246.0 |
| 55671e5894780c5e | step_mid | arp_t | mean672 | 0.05 | 0 | 0.90167 | 0.9016666666666666 | 491.0 |
| 55671e5894780c5e | step_mid | arp_t | mean672 | 0.005 | 0 | 0.62 | 0.62 | 491.0 |
| 55671e5894780c5e | step_mid | arp_t | scan_multiscale | 0.05 | 0 | 0.83 | 0.7133333333333334 | 202.0 |
| 55671e5894780c5e | step_mid | arp_t | scan_multiscale | 0.005 | 0 | 0.59667 | 0.5566666666666666 | 287.0 |
| 55671e5894780c5e | step_mid | arp_t | mosum24 | 0.05 | 0 | 0.20333 | 0.14333333333333334 | 204.5 |
| 55671e5894780c5e | step_mid | arp_t | mosum24 | 0.005 | 0 | 0.071667 | 0.05333333333333334 | 194.5 |
| 55671e5894780c5e | step_mid | arp_t | mosum168 | 0.05 | 0 | 0.24167 | 0.24166666666666667 | 161.0 |
| 55671e5894780c5e | step_mid | arp_t | mosum168 | 0.005 | 0 | 0.055 | 0.055 | 167.0 |
| 55671e5894780c5e | step_mid | arp_t | ph_running | 0.05 | 0 | 0.50833 | 0.5083333333333333 | 316.0 |
| 55671e5894780c5e | step_mid | arp_t | ph_running | 0.005 | 0 | 0.17 | 0.17 | 416.5 |
| 55671e5894780c5e | step_mid | arp_t | clipped_cusum | 0.05 | 0 | 0.85167 | 0.8366666666666667 | 224.5 |
| 55671e5894780c5e | step_mid | arp_t | clipped_cusum | 0.005 | 0 | 0.635 | 0.6333333333333333 | 326.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | cusum025 | 0.05 | 0 | 0.835 | 0.8133333333333334 | 244.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | cusum025 | 0.005 | 0 | 0.57 | 0.57 | 327.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | cusum050 | 0.05 | 0 | 0.60833 | 0.565 | 246.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | cusum050 | 0.005 | 0 | 0.34667 | 0.33666666666666667 | 281.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | ewma005 | 0.05 | 0 | 0.47333 | 0.4066666666666667 | 226.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | ewma005 | 0.005 | 0 | 0.28667 | 0.25833333333333336 | 226.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | ewma020 | 0.05 | 0 | 0.36167 | 0.29833333333333334 | 206.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | ewma020 | 0.005 | 0 | 0.265 | 0.215 | 226.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | mean24 | 0.05 | 0 | 0.41667 | 0.355 | 210.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | mean24 | 0.005 | 0 | 0.27 | 0.22833333333333333 | 212.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | mean168 | 0.05 | 0 | 0.72167 | 0.7116666666666667 | 201.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | mean168 | 0.005 | 0 | 0.32667 | 0.32666666666666666 | 262.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | mean672 | 0.05 | 0 | 0.905 | 0.905 | 491.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | mean672 | 0.005 | 0 | 0.63167 | 0.6316666666666667 | 491.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | scan_multiscale | 0.05 | 0 | 0.59667 | 0.5366666666666666 | 256.5 |
| 55671e5894780c5e | step_mid | stationary_block24 | scan_multiscale | 0.005 | 0 | 0.375 | 0.345 | 308.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | mosum24 | 0.05 | 0 | 0.17 | 0.125 | 178.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | mosum24 | 0.005 | 0 | 0.078333 | 0.055 | 213.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | mosum168 | 0.05 | 0 | 0.29667 | 0.2966666666666667 | 161.5 |
| 55671e5894780c5e | step_mid | stationary_block24 | mosum168 | 0.005 | 0 | 0.075 | 0.075 | 172.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | ph_running | 0.05 | 0 | 0.62 | 0.62 | 277.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | ph_running | 0.005 | 0 | 0.315 | 0.315 | 368.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | clipped_cusum | 0.05 | 0 | 0.84333 | 0.825 | 240.0 |
| 55671e5894780c5e | step_mid | stationary_block24 | clipped_cusum | 0.005 | 0 | 0.59667 | 0.5966666666666667 | 331.5 |
| 55671e5894780c5e | step_mid | oracle_unconditional | cusum025 | 0.05 | 0 | 0.785 | 0.7783333333333333 | 289.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | cusum025 | 0.005 | 0 | 0.37667 | 0.37666666666666665 | 399.5 |
| 55671e5894780c5e | step_mid | oracle_unconditional | cusum050 | 0.05 | 0 | 0.445 | 0.44 | 285.5 |
| 55671e5894780c5e | step_mid | oracle_unconditional | cusum050 | 0.005 | 0 | 0.17333 | 0.17333333333333334 | 356.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | ewma005 | 0.05 | 0 | 0.22333 | 0.21166666666666667 | 239.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | ewma005 | 0.005 | 0 | 0.025 | 0.023333333333333334 | 178.5 |
| 55671e5894780c5e | step_mid | oracle_unconditional | ewma020 | 0.05 | 0 | 0.155 | 0.135 | 231.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | ewma020 | 0.005 | 0 | 0.02 | 0.02 | 246.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | mean24 | 0.05 | 0 | 0.16667 | 0.155 | 230.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | mean24 | 0.005 | 0 | 0.02 | 0.02 | 198.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | mean168 | 0.05 | 0 | 0.59333 | 0.5883333333333334 | 244.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | mean168 | 0.005 | 0 | 0.10833 | 0.10833333333333334 | 313.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | mean672 | 0.05 | 0 | 0.89167 | 0.8916666666666667 | 491.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | mean672 | 0.005 | 0 | 0.54 | 0.54 | 491.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | scan_multiscale | 0.05 | 0 | 0.33667 | 0.325 | 311.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | scan_multiscale | 0.005 | 0 | 0.04 | 0.04 | 389.5 |
| 55671e5894780c5e | step_mid | oracle_unconditional | mosum24 | 0.05 | 0 | 0.07 | 0.056666666666666664 | 174.5 |
| 55671e5894780c5e | step_mid | oracle_unconditional | mosum24 | 0.005 | 0 | 0.011667 | 0.011666666666666667 | 349.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | mosum168 | 0.05 | 0 | 0.19 | 0.19 | 161.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | mosum168 | 0.005 | 0 | 0.015 | 0.015 | 188.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | ph_running | 0.05 | 0 | 0.51667 | 0.5166666666666667 | 310.5 |
| 55671e5894780c5e | step_mid | oracle_unconditional | ph_running | 0.005 | 0 | 0.22167 | 0.22166666666666668 | 412.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | clipped_cusum | 0.05 | 0 | 0.79833 | 0.795 | 278.0 |
| 55671e5894780c5e | step_mid | oracle_unconditional | clipped_cusum | 0.005 | 0 | 0.49 | 0.49 | 380.0 |
| 55671e5894780c5e | null | ar1_gaussian | cusum025 | 0.05 | 0.16917 | 0.16917 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | cusum025 | 0.005 | 0.035 | 0.035 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | cusum050 | 0.05 | 0.30333 | 0.30333 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | cusum050 | 0.005 | 0.10333 | 0.10333 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | ewma005 | 0.05 | 0.4 | 0.4 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | ewma005 | 0.005 | 0.2025 | 0.2025 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | ewma020 | 0.05 | 0.53 | 0.53 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | ewma020 | 0.005 | 0.25333 | 0.25333 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | mean24 | 0.05 | 0.4275 | 0.4275 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | mean24 | 0.005 | 0.22417 | 0.22417 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | mean168 | 0.05 | 0.13333 | 0.13333 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | mean168 | 0.005 | 0.04 | 0.04 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | mean672 | 0.05 | 0.059167 | 0.059167 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | mean672 | 0.005 | 0.0175 | 0.0175 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | scan_multiscale | 0.05 | 0.37083 | 0.37083 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | scan_multiscale | 0.005 | 0.17583 | 0.17583 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | mosum24 | 0.05 | 0.20333 | 0.20333 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | mosum24 | 0.005 | 0.065 | 0.065 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | mosum168 | 0.05 | 0.0575 | 0.0575 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | mosum168 | 0.005 | 0.011667 | 0.011667 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | ph_running | 0.05 | 0.045 | 0.045 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | ph_running | 0.005 | 0.005 | 0.005 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | clipped_cusum | 0.05 | 0.13833 | 0.13833 |  |  |
| 55671e5894780c5e | null | ar1_gaussian | clipped_cusum | 0.005 | 0.025833 | 0.025833 |  |  |
| 55671e5894780c5e | null | arp_gaussian | cusum025 | 0.05 | 0.145 | 0.145 |  |  |
| 55671e5894780c5e | null | arp_gaussian | cusum025 | 0.005 | 0.030833 | 0.030833 |  |  |
| 55671e5894780c5e | null | arp_gaussian | cusum050 | 0.05 | 0.27417 | 0.27417 |  |  |
| 55671e5894780c5e | null | arp_gaussian | cusum050 | 0.005 | 0.090833 | 0.090833 |  |  |
| 55671e5894780c5e | null | arp_gaussian | ewma005 | 0.05 | 0.37667 | 0.37667 |  |  |
| 55671e5894780c5e | null | arp_gaussian | ewma005 | 0.005 | 0.195 | 0.195 |  |  |
| 55671e5894780c5e | null | arp_gaussian | ewma020 | 0.05 | 0.5225 | 0.5225 |  |  |
| 55671e5894780c5e | null | arp_gaussian | ewma020 | 0.005 | 0.24417 | 0.24417 |  |  |
| 55671e5894780c5e | null | arp_gaussian | mean24 | 0.05 | 0.41 | 0.41 |  |  |
| 55671e5894780c5e | null | arp_gaussian | mean24 | 0.005 | 0.21583 | 0.21583 |  |  |
| 55671e5894780c5e | null | arp_gaussian | mean168 | 0.05 | 0.12 | 0.12 |  |  |
| 55671e5894780c5e | null | arp_gaussian | mean168 | 0.005 | 0.0325 | 0.0325 |  |  |
| 55671e5894780c5e | null | arp_gaussian | mean672 | 0.05 | 0.055 | 0.055 |  |  |
| 55671e5894780c5e | null | arp_gaussian | mean672 | 0.005 | 0.0125 | 0.0125 |  |  |
| 55671e5894780c5e | null | arp_gaussian | scan_multiscale | 0.05 | 0.34667 | 0.34667 |  |  |
| 55671e5894780c5e | null | arp_gaussian | scan_multiscale | 0.005 | 0.1575 | 0.1575 |  |  |
| 55671e5894780c5e | null | arp_gaussian | mosum24 | 0.05 | 0.19167 | 0.19167 |  |  |
| 55671e5894780c5e | null | arp_gaussian | mosum24 | 0.005 | 0.055 | 0.055 |  |  |
| 55671e5894780c5e | null | arp_gaussian | mosum168 | 0.05 | 0.050833 | 0.050833 |  |  |
| 55671e5894780c5e | null | arp_gaussian | mosum168 | 0.005 | 0.01 | 0.01 |  |  |
| 55671e5894780c5e | null | arp_gaussian | ph_running | 0.05 | 0.043333 | 0.043333 |  |  |
| 55671e5894780c5e | null | arp_gaussian | ph_running | 0.005 | 0.005 | 0.005 |  |  |
| 55671e5894780c5e | null | arp_gaussian | clipped_cusum | 0.05 | 0.11833 | 0.11833 |  |  |
| 55671e5894780c5e | null | arp_gaussian | clipped_cusum | 0.005 | 0.02 | 0.02 |  |  |
| 55671e5894780c5e | null | arp_t | cusum025 | 0.05 | 0.15167 | 0.15167 |  |  |
| 55671e5894780c5e | null | arp_t | cusum025 | 0.005 | 0.035833 | 0.035833 |  |  |
| 55671e5894780c5e | null | arp_t | cusum050 | 0.05 | 0.28 | 0.28 |  |  |
| 55671e5894780c5e | null | arp_t | cusum050 | 0.005 | 0.089167 | 0.089167 |  |  |
| 55671e5894780c5e | null | arp_t | ewma005 | 0.05 | 0.37333 | 0.37333 |  |  |
| 55671e5894780c5e | null | arp_t | ewma005 | 0.005 | 0.18583 | 0.18583 |  |  |
| 55671e5894780c5e | null | arp_t | ewma020 | 0.05 | 0.50917 | 0.50917 |  |  |
| 55671e5894780c5e | null | arp_t | ewma020 | 0.005 | 0.2325 | 0.2325 |  |  |
| 55671e5894780c5e | null | arp_t | mean24 | 0.05 | 0.40083 | 0.40083 |  |  |
| 55671e5894780c5e | null | arp_t | mean24 | 0.005 | 0.2175 | 0.2175 |  |  |
| 55671e5894780c5e | null | arp_t | mean168 | 0.05 | 0.12167 | 0.12167 |  |  |
| 55671e5894780c5e | null | arp_t | mean168 | 0.005 | 0.030833 | 0.030833 |  |  |
| 55671e5894780c5e | null | arp_t | mean672 | 0.05 | 0.058333 | 0.058333 |  |  |
| 55671e5894780c5e | null | arp_t | mean672 | 0.005 | 0.0125 | 0.0125 |  |  |
| 55671e5894780c5e | null | arp_t | scan_multiscale | 0.05 | 0.34667 | 0.34667 |  |  |
| 55671e5894780c5e | null | arp_t | scan_multiscale | 0.005 | 0.155 | 0.155 |  |  |
| 55671e5894780c5e | null | arp_t | mosum24 | 0.05 | 0.18333 | 0.18333 |  |  |
| 55671e5894780c5e | null | arp_t | mosum24 | 0.005 | 0.060833 | 0.060833 |  |  |
| 55671e5894780c5e | null | arp_t | mosum168 | 0.05 | 0.053333 | 0.053333 |  |  |
| 55671e5894780c5e | null | arp_t | mosum168 | 0.005 | 0.0091667 | 0.0091667 |  |  |
| 55671e5894780c5e | null | arp_t | ph_running | 0.05 | 0.036667 | 0.036667 |  |  |
| 55671e5894780c5e | null | arp_t | ph_running | 0.005 | 0.005 | 0.005 |  |  |
| 55671e5894780c5e | null | arp_t | clipped_cusum | 0.05 | 0.125 | 0.125 |  |  |
| 55671e5894780c5e | null | arp_t | clipped_cusum | 0.005 | 0.020833 | 0.020833 |  |  |
| 55671e5894780c5e | null | stationary_block24 | cusum025 | 0.05 | 0.11917 | 0.11917 |  |  |
| 55671e5894780c5e | null | stationary_block24 | cusum025 | 0.005 | 0.024167 | 0.024167 |  |  |
| 55671e5894780c5e | null | stationary_block24 | cusum050 | 0.05 | 0.1525 | 0.1525 |  |  |
| 55671e5894780c5e | null | stationary_block24 | cusum050 | 0.005 | 0.043333 | 0.043333 |  |  |
| 55671e5894780c5e | null | stationary_block24 | ewma005 | 0.05 | 0.1775 | 0.1775 |  |  |
| 55671e5894780c5e | null | stationary_block24 | ewma005 | 0.005 | 0.089167 | 0.089167 |  |  |
| 55671e5894780c5e | null | stationary_block24 | ewma020 | 0.05 | 0.18417 | 0.18417 |  |  |
| 55671e5894780c5e | null | stationary_block24 | ewma020 | 0.005 | 0.12917 | 0.12917 |  |  |
| 55671e5894780c5e | null | stationary_block24 | mean24 | 0.05 | 0.19 | 0.19 |  |  |
| 55671e5894780c5e | null | stationary_block24 | mean24 | 0.005 | 0.099167 | 0.099167 |  |  |
| 55671e5894780c5e | null | stationary_block24 | mean168 | 0.05 | 0.10417 | 0.10417 |  |  |
| 55671e5894780c5e | null | stationary_block24 | mean168 | 0.005 | 0.020833 | 0.020833 |  |  |
| 55671e5894780c5e | null | stationary_block24 | mean672 | 0.05 | 0.065 | 0.065 |  |  |
| 55671e5894780c5e | null | stationary_block24 | mean672 | 0.005 | 0.011667 | 0.011667 |  |  |
| 55671e5894780c5e | null | stationary_block24 | scan_multiscale | 0.05 | 0.17667 | 0.17667 |  |  |
| 55671e5894780c5e | null | stationary_block24 | scan_multiscale | 0.005 | 0.0725 | 0.0725 |  |  |
| 55671e5894780c5e | null | stationary_block24 | mosum24 | 0.05 | 0.16083 | 0.16083 |  |  |
| 55671e5894780c5e | null | stationary_block24 | mosum24 | 0.005 | 0.070833 | 0.070833 |  |  |
| 55671e5894780c5e | null | stationary_block24 | mosum168 | 0.05 | 0.088333 | 0.088333 |  |  |
| 55671e5894780c5e | null | stationary_block24 | mosum168 | 0.005 | 0.0175 | 0.0175 |  |  |
| 55671e5894780c5e | null | stationary_block24 | ph_running | 0.05 | 0.0825 | 0.0825 |  |  |
| 55671e5894780c5e | null | stationary_block24 | ph_running | 0.005 | 0.015833 | 0.015833 |  |  |
| 55671e5894780c5e | null | stationary_block24 | clipped_cusum | 0.05 | 0.1125 | 0.1125 |  |  |
| 55671e5894780c5e | null | stationary_block24 | clipped_cusum | 0.005 | 0.02 | 0.02 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | cusum025 | 0.05 | 0.046667 | 0.046667 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | cusum025 | 0.005 | 0.0041667 | 0.0041667 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | cusum050 | 0.05 | 0.05 | 0.05 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | cusum050 | 0.005 | 0.005 | 0.005 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | ewma005 | 0.05 | 0.048333 | 0.048333 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | ewma005 | 0.005 | 0.0025 | 0.0025 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | ewma020 | 0.05 | 0.058333 | 0.058333 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | ewma020 | 0.005 | 0.0025 | 0.0025 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | mean24 | 0.05 | 0.050833 | 0.050833 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | mean24 | 0.005 | 0.0025 | 0.0025 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | mean168 | 0.05 | 0.0425 | 0.0425 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | mean168 | 0.005 | 0.0025 | 0.0025 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | mean672 | 0.05 | 0.0425 | 0.0425 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | mean672 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | scan_multiscale | 0.05 | 0.050833 | 0.050833 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | scan_multiscale | 0.005 | 0.0025 | 0.0025 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | mosum24 | 0.05 | 0.0475 | 0.0475 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | mosum24 | 0.005 | 0.0058333 | 0.0058333 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | mosum168 | 0.05 | 0.0375 | 0.0375 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | mosum168 | 0.005 | 0.0041667 | 0.0041667 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | ph_running | 0.05 | 0.036667 | 0.036667 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | ph_running | 0.005 | 0.0058333 | 0.0058333 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | clipped_cusum | 0.05 | 0.045 | 0.045 |  |  |
| 55671e5894780c5e | null | oracle_unconditional | clipped_cusum | 0.005 | 0.0041667 | 0.0041667 |  |  |
| 55671e5894780c5e | ramp | ar1_gaussian | cusum025 | 0.05 | 0 | 0.96833 | 0.9416666666666667 | 359.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | cusum025 | 0.005 | 0 | 0.81667 | 0.8133333333333334 | 426.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | cusum050 | 0.05 | 0 | 0.91333 | 0.8416666666666667 | 351.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | cusum050 | 0.005 | 0 | 0.73333 | 0.7166666666666667 | 417.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | ewma005 | 0.05 | 0 | 0.85 | 0.7333333333333333 | 315.5 |
| 55671e5894780c5e | ramp | ar1_gaussian | ewma005 | 0.005 | 0 | 0.62667 | 0.5866666666666667 | 363.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | ewma020 | 0.05 | 0 | 0.83 | 0.6716666666666666 | 289.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | ewma020 | 0.005 | 0 | 0.55333 | 0.5066666666666667 | 355.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | mean24 | 0.05 | 0 | 0.77833 | 0.665 | 299.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | mean24 | 0.005 | 0 | 0.56333 | 0.515 | 364.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | mean168 | 0.05 | 0 | 0.94833 | 0.93 | 359.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | mean168 | 0.005 | 0 | 0.705 | 0.7016666666666667 | 423.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | mean672 | 0.05 | 0 | 0.91333 | 0.9133333333333333 | 491.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | mean672 | 0.005 | 0 | 0.61167 | 0.6116666666666667 | 491.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | scan_multiscale | 0.05 | 0 | 0.945 | 0.85 | 353.5 |
| 55671e5894780c5e | ramp | ar1_gaussian | scan_multiscale | 0.005 | 0 | 0.775 | 0.745 | 408.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | mosum24 | 0.05 | 0 | 0.235 | 0.2 | 296.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | mosum24 | 0.005 | 0 | 0.063333 | 0.056666666666666664 | 227.5 |
| 55671e5894780c5e | ramp | ar1_gaussian | mosum168 | 0.05 | 0 | 0.405 | 0.405 | 335.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | mosum168 | 0.005 | 0 | 0.11333 | 0.11333333333333333 | 348.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | ph_running | 0.05 | 0 | 0.85333 | 0.8516666666666667 | 404.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | ph_running | 0.005 | 0 | 0.475 | 0.475 | 466.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | clipped_cusum | 0.05 | 0 | 0.965 | 0.9483333333333334 | 362.0 |
| 55671e5894780c5e | ramp | ar1_gaussian | clipped_cusum | 0.005 | 0 | 0.79833 | 0.795 | 429.0 |
| 55671e5894780c5e | ramp | arp_gaussian | cusum025 | 0.05 | 0 | 0.955 | 0.93 | 367.0 |
| 55671e5894780c5e | ramp | arp_gaussian | cusum025 | 0.005 | 0 | 0.78833 | 0.785 | 441.0 |
| 55671e5894780c5e | ramp | arp_gaussian | cusum050 | 0.05 | 0 | 0.89833 | 0.8366666666666667 | 358.0 |
| 55671e5894780c5e | ramp | arp_gaussian | cusum050 | 0.005 | 0 | 0.71667 | 0.7033333333333334 | 431.0 |
| 55671e5894780c5e | ramp | arp_gaussian | ewma005 | 0.05 | 0 | 0.83833 | 0.7316666666666667 | 322.0 |
| 55671e5894780c5e | ramp | arp_gaussian | ewma005 | 0.005 | 0 | 0.57833 | 0.5383333333333333 | 372.0 |
| 55671e5894780c5e | ramp | arp_gaussian | ewma020 | 0.05 | 0 | 0.81833 | 0.67 | 292.5 |
| 55671e5894780c5e | ramp | arp_gaussian | ewma020 | 0.005 | 0 | 0.52667 | 0.48 | 355.0 |
| 55671e5894780c5e | ramp | arp_gaussian | mean24 | 0.05 | 0 | 0.76833 | 0.6633333333333333 | 301.0 |
| 55671e5894780c5e | ramp | arp_gaussian | mean24 | 0.005 | 0 | 0.50667 | 0.465 | 368.0 |
| 55671e5894780c5e | ramp | arp_gaussian | mean168 | 0.05 | 0 | 0.93333 | 0.9183333333333333 | 367.0 |
| 55671e5894780c5e | ramp | arp_gaussian | mean168 | 0.005 | 0 | 0.67667 | 0.6733333333333333 | 424.0 |
| 55671e5894780c5e | ramp | arp_gaussian | mean672 | 0.05 | 0 | 0.89833 | 0.8983333333333333 | 491.0 |
| 55671e5894780c5e | ramp | arp_gaussian | mean672 | 0.005 | 0 | 0.57 | 0.57 | 491.0 |
| 55671e5894780c5e | ramp | arp_gaussian | scan_multiscale | 0.05 | 0 | 0.93167 | 0.84 | 362.5 |
| 55671e5894780c5e | ramp | arp_gaussian | scan_multiscale | 0.005 | 0 | 0.72333 | 0.695 | 415.0 |
| 55671e5894780c5e | ramp | arp_gaussian | mosum24 | 0.05 | 0 | 0.19667 | 0.16833333333333333 | 294.0 |
| 55671e5894780c5e | ramp | arp_gaussian | mosum24 | 0.005 | 0 | 0.053333 | 0.045 | 239.0 |
| 55671e5894780c5e | ramp | arp_gaussian | mosum168 | 0.05 | 0 | 0.37167 | 0.37166666666666665 | 339.0 |
| 55671e5894780c5e | ramp | arp_gaussian | mosum168 | 0.005 | 0 | 0.10667 | 0.10666666666666667 | 352.5 |
| 55671e5894780c5e | ramp | arp_gaussian | ph_running | 0.05 | 0 | 0.81833 | 0.8166666666666667 | 407.5 |
| 55671e5894780c5e | ramp | arp_gaussian | ph_running | 0.005 | 0 | 0.44167 | 0.44166666666666665 | 465.0 |
| 55671e5894780c5e | ramp | arp_gaussian | clipped_cusum | 0.05 | 0 | 0.95667 | 0.9416666666666667 | 376.0 |
| 55671e5894780c5e | ramp | arp_gaussian | clipped_cusum | 0.005 | 0 | 0.775 | 0.7716666666666666 | 445.0 |
| 55671e5894780c5e | ramp | arp_t | cusum025 | 0.05 | 0 | 0.96167 | 0.9433333333333334 | 366.5 |
| 55671e5894780c5e | ramp | arp_t | cusum025 | 0.005 | 0 | 0.78167 | 0.7783333333333333 | 443.0 |
| 55671e5894780c5e | ramp | arp_t | cusum050 | 0.05 | 0 | 0.89333 | 0.8316666666666667 | 364.0 |
| 55671e5894780c5e | ramp | arp_t | cusum050 | 0.005 | 0 | 0.705 | 0.695 | 423.0 |
| 55671e5894780c5e | ramp | arp_t | ewma005 | 0.05 | 0 | 0.83667 | 0.7266666666666667 | 323.5 |
| 55671e5894780c5e | ramp | arp_t | ewma005 | 0.005 | 0 | 0.59833 | 0.5583333333333333 | 373.0 |
| 55671e5894780c5e | ramp | arp_t | ewma020 | 0.05 | 0 | 0.81333 | 0.6633333333333333 | 294.0 |
| 55671e5894780c5e | ramp | arp_t | ewma020 | 0.005 | 0 | 0.53 | 0.49 | 357.5 |
| 55671e5894780c5e | ramp | arp_t | mean24 | 0.05 | 0 | 0.76667 | 0.655 | 301.0 |
| 55671e5894780c5e | ramp | arp_t | mean24 | 0.005 | 0 | 0.50667 | 0.465 | 366.0 |
| 55671e5894780c5e | ramp | arp_t | mean168 | 0.05 | 0 | 0.93 | 0.9166666666666666 | 366.0 |
| 55671e5894780c5e | ramp | arp_t | mean168 | 0.005 | 0 | 0.66667 | 0.6633333333333333 | 426.0 |
| 55671e5894780c5e | ramp | arp_t | mean672 | 0.05 | 0 | 0.90667 | 0.9066666666666666 | 491.0 |
| 55671e5894780c5e | ramp | arp_t | mean672 | 0.005 | 0 | 0.57333 | 0.5733333333333334 | 491.0 |
| 55671e5894780c5e | ramp | arp_t | scan_multiscale | 0.05 | 0 | 0.93 | 0.8366666666666667 | 362.0 |
| 55671e5894780c5e | ramp | arp_t | scan_multiscale | 0.005 | 0 | 0.715 | 0.6933333333333334 | 415.0 |
| 55671e5894780c5e | ramp | arp_t | mosum24 | 0.05 | 0 | 0.20833 | 0.17833333333333334 | 293.0 |
| 55671e5894780c5e | ramp | arp_t | mosum24 | 0.005 | 0 | 0.051667 | 0.041666666666666664 | 241.0 |
| 55671e5894780c5e | ramp | arp_t | mosum168 | 0.05 | 0 | 0.37667 | 0.37666666666666665 | 336.5 |
| 55671e5894780c5e | ramp | arp_t | mosum168 | 0.005 | 0 | 0.105 | 0.105 | 350.0 |
| 55671e5894780c5e | ramp | arp_t | ph_running | 0.05 | 0 | 0.82333 | 0.8216666666666667 | 409.0 |
| 55671e5894780c5e | ramp | arp_t | ph_running | 0.005 | 0 | 0.44667 | 0.44666666666666666 | 462.5 |
| 55671e5894780c5e | ramp | arp_t | clipped_cusum | 0.05 | 0 | 0.96 | 0.945 | 376.0 |
| 55671e5894780c5e | ramp | arp_t | clipped_cusum | 0.005 | 0 | 0.75667 | 0.7533333333333333 | 445.0 |
| 55671e5894780c5e | ramp | stationary_block24 | cusum025 | 0.05 | 0 | 0.94 | 0.925 | 380.0 |
| 55671e5894780c5e | ramp | stationary_block24 | cusum025 | 0.005 | 0 | 0.705 | 0.7016666666666667 | 445.0 |
| 55671e5894780c5e | ramp | stationary_block24 | cusum050 | 0.05 | 0 | 0.775 | 0.7416666666666667 | 392.0 |
| 55671e5894780c5e | ramp | stationary_block24 | cusum050 | 0.005 | 0 | 0.55667 | 0.55 | 447.0 |
| 55671e5894780c5e | ramp | stationary_block24 | ewma005 | 0.05 | 0 | 0.505 | 0.4683333333333333 | 359.0 |
| 55671e5894780c5e | ramp | stationary_block24 | ewma005 | 0.005 | 0 | 0.32833 | 0.31666666666666665 | 399.0 |
| 55671e5894780c5e | ramp | stationary_block24 | ewma020 | 0.05 | 0 | 0.41 | 0.37166666666666665 | 348.0 |
| 55671e5894780c5e | ramp | stationary_block24 | ewma020 | 0.005 | 0 | 0.30333 | 0.2816666666666667 | 366.0 |
| 55671e5894780c5e | ramp | stationary_block24 | mean24 | 0.05 | 0 | 0.43333 | 0.395 | 359.0 |
| 55671e5894780c5e | ramp | stationary_block24 | mean24 | 0.005 | 0 | 0.29167 | 0.27666666666666667 | 384.0 |
| 55671e5894780c5e | ramp | stationary_block24 | mean168 | 0.05 | 0 | 0.89 | 0.8766666666666667 | 381.5 |
| 55671e5894780c5e | ramp | stationary_block24 | mean168 | 0.005 | 0 | 0.53167 | 0.5283333333333333 | 429.0 |
| 55671e5894780c5e | ramp | stationary_block24 | mean672 | 0.05 | 0 | 0.90833 | 0.9083333333333333 | 491.0 |
| 55671e5894780c5e | ramp | stationary_block24 | mean672 | 0.005 | 0 | 0.57 | 0.57 | 491.0 |
| 55671e5894780c5e | ramp | stationary_block24 | scan_multiscale | 0.05 | 0 | 0.71167 | 0.6766666666666666 | 400.0 |
| 55671e5894780c5e | ramp | stationary_block24 | scan_multiscale | 0.005 | 0 | 0.51667 | 0.5033333333333333 | 445.0 |
| 55671e5894780c5e | ramp | stationary_block24 | mosum24 | 0.05 | 0 | 0.14 | 0.11833333333333333 | 305.0 |
| 55671e5894780c5e | ramp | stationary_block24 | mosum24 | 0.005 | 0 | 0.055 | 0.04666666666666667 | 269.5 |
| 55671e5894780c5e | ramp | stationary_block24 | mosum168 | 0.05 | 0 | 0.46833 | 0.4683333333333333 | 331.0 |
| 55671e5894780c5e | ramp | stationary_block24 | mosum168 | 0.005 | 0 | 0.15 | 0.15 | 354.5 |
| 55671e5894780c5e | ramp | stationary_block24 | ph_running | 0.05 | 0 | 0.90167 | 0.9 | 382.5 |
| 55671e5894780c5e | ramp | stationary_block24 | ph_running | 0.005 | 0 | 0.63 | 0.63 | 442.0 |
| 55671e5894780c5e | ramp | stationary_block24 | clipped_cusum | 0.05 | 0 | 0.94667 | 0.9333333333333333 | 377.5 |
| 55671e5894780c5e | ramp | stationary_block24 | clipped_cusum | 0.005 | 0 | 0.75167 | 0.7483333333333333 | 446.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | cusum025 | 0.05 | 0 | 0.89667 | 0.8933333333333333 | 414.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | cusum025 | 0.005 | 0 | 0.48833 | 0.48833333333333334 | 468.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | cusum050 | 0.05 | 0 | 0.67167 | 0.6666666666666666 | 434.5 |
| 55671e5894780c5e | ramp | oracle_unconditional | cusum050 | 0.005 | 0 | 0.35333 | 0.3516666666666667 | 486.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | ewma005 | 0.05 | 0 | 0.27833 | 0.27 | 432.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | ewma005 | 0.005 | 0 | 0.04 | 0.03833333333333333 | 449.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | ewma020 | 0.05 | 0 | 0.17667 | 0.165 | 419.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | ewma020 | 0.005 | 0 | 0.015 | 0.015 | 484.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | mean24 | 0.05 | 0 | 0.18667 | 0.17666666666666667 | 417.5 |
| 55671e5894780c5e | ramp | oracle_unconditional | mean24 | 0.005 | 0 | 0.013333 | 0.011666666666666667 | 491.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | mean168 | 0.05 | 0 | 0.82167 | 0.8183333333333334 | 415.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | mean168 | 0.005 | 0 | 0.265 | 0.265 | 465.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | mean672 | 0.05 | 0 | 0.88 | 0.88 | 491.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | mean672 | 0.005 | 0 | 0.50833 | 0.5083333333333333 | 491.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | scan_multiscale | 0.05 | 0 | 0.52833 | 0.52 | 457.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | scan_multiscale | 0.005 | 0 | 0.10833 | 0.10666666666666667 | 502.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | mosum24 | 0.05 | 0 | 0.041667 | 0.03333333333333333 | 256.5 |
| 55671e5894780c5e | ramp | oracle_unconditional | mosum24 | 0.005 | 0 | 0 | 0.0 |  |
| 55671e5894780c5e | ramp | oracle_unconditional | mosum168 | 0.05 | 0 | 0.30333 | 0.30333333333333334 | 351.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | mosum168 | 0.005 | 0 | 0.051667 | 0.051666666666666666 | 377.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | ph_running | 0.05 | 0 | 0.82167 | 0.8216666666666667 | 407.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | ph_running | 0.005 | 0 | 0.545 | 0.545 | 466.0 |
| 55671e5894780c5e | ramp | oracle_unconditional | clipped_cusum | 0.05 | 0 | 0.91667 | 0.9133333333333333 | 407.5 |
| 55671e5894780c5e | ramp | oracle_unconditional | clipped_cusum | 0.005 | 0 | 0.62667 | 0.6266666666666667 | 469.5 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | cusum025 | 0.05 | 0 | 1 | 0.9816666666666667 | 45.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | cusum025 | 0.005 | 0 | 1 | 0.9983333333333333 | 65.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | cusum050 | 0.05 | 0 | 0.99667 | 0.935 | 56.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | cusum050 | 0.005 | 0 | 0.98 | 0.9733333333333334 | 93.5 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | ewma005 | 0.05 | 0 | 1 | 0.9766666666666667 | 46.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | ewma005 | 0.005 | 0 | 0.995 | 0.99 | 75.5 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | ewma020 | 0.05 | 0 | 0.995 | 0.8933333333333333 | 70.5 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | ewma020 | 0.005 | 0 | 0.82333 | 0.7983333333333333 | 150.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | mean24 | 0.05 | 0 | 0.99667 | 0.975 | 51.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | mean24 | 0.005 | 0 | 0.95167 | 0.9483333333333334 | 119.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | mean168 | 0.05 | 0 | 1 | 0.9983333333333333 | 76.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | mean168 | 0.005 | 0 | 1 | 1.0 | 97.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.9833333333333333 | 51.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.9983333333333333 | 70.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | mosum24 | 0.05 | 0 | 0.15 | 0.14166666666666666 | 23.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | mosum24 | 0.005 | 0 | 0.025 | 0.023333333333333334 | 24.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | mosum168 | 0.05 | 0 | 0.985 | 0.985 | 155.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | mosum168 | 0.005 | 0 | 0.90333 | 0.9033333333333333 | 155.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | ph_running | 0.05 | 0 | 0.99833 | 0.9983333333333333 | 85.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | ph_running | 0.005 | 0 | 0.99 | 0.99 | 150.5 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.985 | 47.0 |
| 7177cf4e1331624d | step_mid | ar1_gaussian | clipped_cusum | 0.005 | 0 | 1 | 0.9983333333333333 | 68.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | cusum025 | 0.05 | 0 | 1 | 0.9833333333333333 | 44.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | cusum025 | 0.005 | 0 | 1 | 1.0 | 65.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | cusum050 | 0.05 | 0 | 0.99833 | 0.94 | 57.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | cusum050 | 0.005 | 0 | 0.975 | 0.9666666666666667 | 94.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | ewma005 | 0.05 | 0 | 1 | 0.98 | 45.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | ewma005 | 0.005 | 0 | 0.99167 | 0.9883333333333333 | 74.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | ewma020 | 0.05 | 0 | 0.99333 | 0.9 | 72.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | ewma020 | 0.005 | 0 | 0.82667 | 0.805 | 142.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | mean24 | 0.05 | 0 | 0.99833 | 0.975 | 51.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | mean24 | 0.005 | 0 | 0.93333 | 0.9316666666666666 | 110.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | mean168 | 0.05 | 0 | 1 | 0.9983333333333333 | 76.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | mean168 | 0.005 | 0 | 1 | 1.0 | 97.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.9816666666666667 | 51.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.9983333333333333 | 70.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | mosum24 | 0.05 | 0 | 0.14 | 0.135 | 23.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | mosum24 | 0.005 | 0 | 0.018333 | 0.016666666666666666 | 23.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | mosum168 | 0.05 | 0 | 0.98667 | 0.9866666666666667 | 155.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | mosum168 | 0.005 | 0 | 0.905 | 0.905 | 155.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | ph_running | 0.05 | 0 | 0.99833 | 0.9983333333333333 | 86.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | ph_running | 0.005 | 0 | 0.98833 | 0.9883333333333333 | 149.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.985 | 46.0 |
| 7177cf4e1331624d | step_mid | arp_gaussian | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 68.0 |
| 7177cf4e1331624d | step_mid | arp_t | cusum025 | 0.05 | 0 | 1 | 0.985 | 43.0 |
| 7177cf4e1331624d | step_mid | arp_t | cusum025 | 0.005 | 0 | 1 | 0.9983333333333333 | 65.0 |
| 7177cf4e1331624d | step_mid | arp_t | cusum050 | 0.05 | 0 | 0.99833 | 0.9533333333333334 | 61.0 |
| 7177cf4e1331624d | step_mid | arp_t | cusum050 | 0.005 | 0 | 0.97333 | 0.9666666666666667 | 100.5 |
| 7177cf4e1331624d | step_mid | arp_t | ewma005 | 0.05 | 0 | 1 | 0.98 | 47.0 |
| 7177cf4e1331624d | step_mid | arp_t | ewma005 | 0.005 | 0 | 0.99 | 0.9883333333333333 | 82.0 |
| 7177cf4e1331624d | step_mid | arp_t | ewma020 | 0.05 | 0 | 0.97667 | 0.91 | 93.0 |
| 7177cf4e1331624d | step_mid | arp_t | ewma020 | 0.005 | 0 | 0.525 | 0.5133333333333333 | 193.0 |
| 7177cf4e1331624d | step_mid | arp_t | mean24 | 0.05 | 0 | 0.99833 | 0.9783333333333334 | 53.0 |
| 7177cf4e1331624d | step_mid | arp_t | mean24 | 0.005 | 0 | 0.92333 | 0.92 | 119.0 |
| 7177cf4e1331624d | step_mid | arp_t | mean168 | 0.05 | 0 | 1 | 0.9983333333333333 | 75.0 |
| 7177cf4e1331624d | step_mid | arp_t | mean168 | 0.005 | 0 | 1 | 1.0 | 98.0 |
| 7177cf4e1331624d | step_mid | arp_t | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | step_mid | arp_t | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | step_mid | arp_t | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 51.0 |
| 7177cf4e1331624d | step_mid | arp_t | scan_multiscale | 0.005 | 0 | 1 | 0.9966666666666667 | 70.0 |
| 7177cf4e1331624d | step_mid | arp_t | mosum24 | 0.05 | 0 | 0.135 | 0.13166666666666665 | 23.0 |
| 7177cf4e1331624d | step_mid | arp_t | mosum24 | 0.005 | 0 | 0.021667 | 0.02 | 23.0 |
| 7177cf4e1331624d | step_mid | arp_t | mosum168 | 0.05 | 0 | 0.985 | 0.985 | 155.0 |
| 7177cf4e1331624d | step_mid | arp_t | mosum168 | 0.005 | 0 | 0.90333 | 0.9033333333333333 | 155.0 |
| 7177cf4e1331624d | step_mid | arp_t | ph_running | 0.05 | 0 | 0.99833 | 0.9983333333333333 | 86.0 |
| 7177cf4e1331624d | step_mid | arp_t | ph_running | 0.005 | 0 | 0.99 | 0.99 | 150.0 |
| 7177cf4e1331624d | step_mid | arp_t | clipped_cusum | 0.05 | 0 | 1 | 0.9866666666666667 | 45.0 |
| 7177cf4e1331624d | step_mid | arp_t | clipped_cusum | 0.005 | 0 | 1 | 0.9983333333333333 | 67.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | cusum025 | 0.05 | 0 | 1 | 0.9833333333333333 | 49.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | cusum025 | 0.005 | 0 | 1 | 0.9983333333333333 | 70.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | cusum050 | 0.05 | 0 | 0.98667 | 0.9616666666666667 | 72.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | cusum050 | 0.005 | 0 | 0.95833 | 0.955 | 112.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | ewma005 | 0.05 | 0 | 0.99667 | 0.9816666666666667 | 55.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | ewma005 | 0.005 | 0 | 0.95333 | 0.95 | 87.5 |
| 7177cf4e1331624d | step_mid | stationary_block24 | ewma020 | 0.05 | 0 | 0.84 | 0.8 | 115.5 |
| 7177cf4e1331624d | step_mid | stationary_block24 | ewma020 | 0.005 | 0 | 0.57167 | 0.5583333333333333 | 184.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | mean24 | 0.05 | 0 | 0.97167 | 0.9583333333333334 | 60.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | mean24 | 0.005 | 0 | 0.86667 | 0.865 | 122.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | mean168 | 0.05 | 0 | 1 | 0.9983333333333333 | 77.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | mean168 | 0.005 | 0 | 1 | 1.0 | 100.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | scan_multiscale | 0.05 | 0 | 1 | 0.9866666666666667 | 57.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | scan_multiscale | 0.005 | 0 | 1 | 0.9983333333333333 | 73.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | mosum24 | 0.05 | 0 | 0.17167 | 0.16166666666666665 | 24.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | mosum24 | 0.005 | 0 | 0.043333 | 0.041666666666666664 | 23.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | mosum168 | 0.05 | 0 | 0.985 | 0.985 | 155.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | mosum168 | 0.005 | 0 | 0.91 | 0.91 | 155.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | ph_running | 0.05 | 0 | 1 | 1.0 | 84.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | ph_running | 0.005 | 0 | 0.995 | 0.995 | 139.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | clipped_cusum | 0.05 | 0 | 1 | 0.9766666666666667 | 48.0 |
| 7177cf4e1331624d | step_mid | stationary_block24 | clipped_cusum | 0.005 | 0 | 1 | 0.9983333333333333 | 67.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | cusum025 | 0.05 | 0 | 1 | 0.99 | 52.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | cusum025 | 0.005 | 0 | 1 | 1.0 | 75.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | cusum050 | 0.05 | 0 | 0.98667 | 0.975 | 86.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | cusum050 | 0.005 | 0 | 0.94333 | 0.9433333333333334 | 129.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | ewma005 | 0.05 | 0 | 1 | 0.9933333333333333 | 62.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | ewma005 | 0.005 | 0 | 0.96833 | 0.9683333333333334 | 123.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | ewma020 | 0.05 | 0 | 0.7 | 0.6883333333333334 | 191.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | ewma020 | 0.005 | 0 | 0.245 | 0.24166666666666667 | 233.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | mean24 | 0.05 | 0 | 0.99 | 0.985 | 76.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | mean24 | 0.005 | 0 | 0.80833 | 0.8083333333333333 | 176.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | mean168 | 0.05 | 0 | 1 | 1.0 | 80.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | mean168 | 0.005 | 0 | 1 | 1.0 | 101.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | scan_multiscale | 0.05 | 0 | 1 | 0.995 | 60.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 86.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | mosum24 | 0.05 | 0 | 0.13833 | 0.13333333333333333 | 23.5 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | mosum24 | 0.005 | 0 | 0.028333 | 0.02666666666666667 | 23.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | mosum168 | 0.05 | 0 | 0.985 | 0.985 | 155.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | mosum168 | 0.005 | 0 | 0.89667 | 0.8966666666666666 | 155.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | ph_running | 0.05 | 0 | 0.99833 | 0.9983333333333333 | 85.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | ph_running | 0.005 | 0 | 0.995 | 0.995 | 146.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | clipped_cusum | 0.05 | 0 | 1 | 0.9916666666666667 | 51.0 |
| 7177cf4e1331624d | step_mid | oracle_unconditional | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 72.0 |
| 7177cf4e1331624d | null | ar1_gaussian | cusum025 | 0.05 | 0.125 | 0.125 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | cusum025 | 0.005 | 0.010833 | 0.010833 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | cusum050 | 0.05 | 0.2225 | 0.2225 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | cusum050 | 0.005 | 0.038333 | 0.038333 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | ewma005 | 0.05 | 0.14083 | 0.14083 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | ewma005 | 0.005 | 0.025 | 0.025 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | ewma020 | 0.05 | 0.32417 | 0.32417 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | ewma020 | 0.005 | 0.1 | 0.1 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | mean24 | 0.05 | 0.125 | 0.125 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | mean24 | 0.005 | 0.019167 | 0.019167 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | mean168 | 0.05 | 0.055833 | 0.055833 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | mean168 | 0.005 | 0.0058333 | 0.0058333 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | mean672 | 0.05 | 0.05 | 0.05 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | mean672 | 0.005 | 0.0058333 | 0.0058333 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | scan_multiscale | 0.05 | 0.10167 | 0.10167 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | scan_multiscale | 0.005 | 0.015833 | 0.015833 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | mosum24 | 0.05 | 0.05 | 0.05 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | mosum24 | 0.005 | 0.0041667 | 0.0041667 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | mosum168 | 0.05 | 0.049167 | 0.049167 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | mosum168 | 0.005 | 0.00083333 | 0.00083333 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | ph_running | 0.05 | 0.05 | 0.05 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | ph_running | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | clipped_cusum | 0.05 | 0.085833 | 0.085833 |  |  |
| 7177cf4e1331624d | null | ar1_gaussian | clipped_cusum | 0.005 | 0.0083333 | 0.0083333 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | cusum025 | 0.05 | 0.1175 | 0.1175 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | cusum025 | 0.005 | 0.015 | 0.015 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | cusum050 | 0.05 | 0.23167 | 0.23167 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | cusum050 | 0.005 | 0.0425 | 0.0425 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | ewma005 | 0.05 | 0.13667 | 0.13667 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | ewma005 | 0.005 | 0.03 | 0.03 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | ewma020 | 0.05 | 0.32417 | 0.32417 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | ewma020 | 0.005 | 0.099167 | 0.099167 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | mean24 | 0.05 | 0.12167 | 0.12167 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | mean24 | 0.005 | 0.0225 | 0.0225 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | mean168 | 0.05 | 0.055 | 0.055 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | mean168 | 0.005 | 0.0075 | 0.0075 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | mean672 | 0.05 | 0.054167 | 0.054167 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | mean672 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | scan_multiscale | 0.05 | 0.099167 | 0.099167 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | scan_multiscale | 0.005 | 0.015 | 0.015 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | mosum24 | 0.05 | 0.049167 | 0.049167 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | mosum24 | 0.005 | 0.0041667 | 0.0041667 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | mosum168 | 0.05 | 0.040833 | 0.040833 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | mosum168 | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | ph_running | 0.05 | 0.05 | 0.05 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | ph_running | 0.005 | 0.00083333 | 0.00083333 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | clipped_cusum | 0.05 | 0.086667 | 0.086667 |  |  |
| 7177cf4e1331624d | null | arp_gaussian | clipped_cusum | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 7177cf4e1331624d | null | arp_t | cusum025 | 0.05 | 0.11333 | 0.11333 |  |  |
| 7177cf4e1331624d | null | arp_t | cusum025 | 0.005 | 0.014167 | 0.014167 |  |  |
| 7177cf4e1331624d | null | arp_t | cusum050 | 0.05 | 0.1925 | 0.1925 |  |  |
| 7177cf4e1331624d | null | arp_t | cusum050 | 0.005 | 0.035 | 0.035 |  |  |
| 7177cf4e1331624d | null | arp_t | ewma005 | 0.05 | 0.13083 | 0.13083 |  |  |
| 7177cf4e1331624d | null | arp_t | ewma005 | 0.005 | 0.023333 | 0.023333 |  |  |
| 7177cf4e1331624d | null | arp_t | ewma020 | 0.05 | 0.22667 | 0.22667 |  |  |
| 7177cf4e1331624d | null | arp_t | ewma020 | 0.005 | 0.036667 | 0.036667 |  |  |
| 7177cf4e1331624d | null | arp_t | mean24 | 0.05 | 0.1125 | 0.1125 |  |  |
| 7177cf4e1331624d | null | arp_t | mean24 | 0.005 | 0.020833 | 0.020833 |  |  |
| 7177cf4e1331624d | null | arp_t | mean168 | 0.05 | 0.061667 | 0.061667 |  |  |
| 7177cf4e1331624d | null | arp_t | mean168 | 0.005 | 0.005 | 0.005 |  |  |
| 7177cf4e1331624d | null | arp_t | mean672 | 0.05 | 0.058333 | 0.058333 |  |  |
| 7177cf4e1331624d | null | arp_t | mean672 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 7177cf4e1331624d | null | arp_t | scan_multiscale | 0.05 | 0.095 | 0.095 |  |  |
| 7177cf4e1331624d | null | arp_t | scan_multiscale | 0.005 | 0.010833 | 0.010833 |  |  |
| 7177cf4e1331624d | null | arp_t | mosum24 | 0.05 | 0.048333 | 0.048333 |  |  |
| 7177cf4e1331624d | null | arp_t | mosum24 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 7177cf4e1331624d | null | arp_t | mosum168 | 0.05 | 0.045 | 0.045 |  |  |
| 7177cf4e1331624d | null | arp_t | mosum168 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 7177cf4e1331624d | null | arp_t | ph_running | 0.05 | 0.045 | 0.045 |  |  |
| 7177cf4e1331624d | null | arp_t | ph_running | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 7177cf4e1331624d | null | arp_t | clipped_cusum | 0.05 | 0.091667 | 0.091667 |  |  |
| 7177cf4e1331624d | null | arp_t | clipped_cusum | 0.005 | 0.010833 | 0.010833 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | cusum025 | 0.05 | 0.093333 | 0.093333 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | cusum025 | 0.005 | 0.015833 | 0.015833 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | cusum050 | 0.05 | 0.14167 | 0.14167 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | cusum050 | 0.005 | 0.023333 | 0.023333 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | ewma005 | 0.05 | 0.098333 | 0.098333 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | ewma005 | 0.005 | 0.018333 | 0.018333 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | ewma020 | 0.05 | 0.16667 | 0.16667 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | ewma020 | 0.005 | 0.043333 | 0.043333 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | mean24 | 0.05 | 0.10417 | 0.10417 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | mean24 | 0.005 | 0.019167 | 0.019167 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | mean168 | 0.05 | 0.055 | 0.055 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | mean168 | 0.005 | 0.005 | 0.005 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | mean672 | 0.05 | 0.051667 | 0.051667 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | mean672 | 0.005 | 0.005 | 0.005 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | scan_multiscale | 0.05 | 0.0925 | 0.0925 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | scan_multiscale | 0.005 | 0.013333 | 0.013333 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | mosum24 | 0.05 | 0.0675 | 0.0675 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | mosum24 | 0.005 | 0.013333 | 0.013333 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | mosum168 | 0.05 | 0.054167 | 0.054167 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | mosum168 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | ph_running | 0.05 | 0.055 | 0.055 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | ph_running | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | clipped_cusum | 0.05 | 0.0975 | 0.0975 |  |  |
| 7177cf4e1331624d | null | stationary_block24 | clipped_cusum | 0.005 | 0.013333 | 0.013333 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | cusum025 | 0.05 | 0.045833 | 0.045833 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | cusum025 | 0.005 | 0.0025 | 0.0025 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | cusum050 | 0.05 | 0.055 | 0.055 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | cusum050 | 0.005 | 0.0041667 | 0.0041667 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | ewma005 | 0.05 | 0.061667 | 0.061667 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | ewma005 | 0.005 | 0.00083333 | 0.00083333 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | ewma020 | 0.05 | 0.0525 | 0.0525 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | ewma020 | 0.005 | 0.0041667 | 0.0041667 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | mean24 | 0.05 | 0.048333 | 0.048333 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | mean24 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | mean168 | 0.05 | 0.041667 | 0.041667 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | mean168 | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | mean672 | 0.05 | 0.043333 | 0.043333 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | mean672 | 0.005 | 0.005 | 0.005 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | scan_multiscale | 0.05 | 0.046667 | 0.046667 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | scan_multiscale | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | mosum24 | 0.05 | 0.043333 | 0.043333 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | mosum24 | 0.005 | 0.005 | 0.005 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | mosum168 | 0.05 | 0.034167 | 0.034167 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | mosum168 | 0.005 | 0 | 0 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | ph_running | 0.05 | 0.05 | 0.05 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | ph_running | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | clipped_cusum | 0.05 | 0.046667 | 0.046667 |  |  |
| 7177cf4e1331624d | null | oracle_unconditional | clipped_cusum | 0.005 | 0.0025 | 0.0025 |  |  |
| 7177cf4e1331624d | ramp | ar1_gaussian | cusum025 | 0.05 | 0 | 1 | 0.9766666666666667 | 210.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | cusum025 | 0.005 | 0 | 1 | 1.0 | 244.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | cusum050 | 0.05 | 0 | 1 | 0.935 | 245.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | cusum050 | 0.005 | 0 | 1 | 0.9916666666666667 | 306.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | ewma005 | 0.05 | 0 | 1 | 0.975 | 213.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | ewma005 | 0.005 | 0 | 1 | 0.995 | 274.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | ewma020 | 0.05 | 0 | 1 | 0.92 | 239.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | ewma020 | 0.005 | 0 | 0.96667 | 0.9633333333333334 | 360.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | mean24 | 0.05 | 0 | 1 | 0.9666666666666667 | 242.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | mean24 | 0.005 | 0 | 1 | 0.9966666666666667 | 322.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | mean168 | 0.05 | 0 | 1 | 0.9916666666666667 | 201.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | mean168 | 0.005 | 0 | 1 | 1.0 | 236.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.9733333333333334 | 210.5 |
| 7177cf4e1331624d | ramp | ar1_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.9983333333333333 | 246.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | mosum24 | 0.05 | 0 | 0.085 | 0.07333333333333333 | 275.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | mosum24 | 0.005 | 0 | 0.013333 | 0.01 | 263.5 |
| 7177cf4e1331624d | ramp | ar1_gaussian | mosum168 | 0.05 | 0 | 0.99833 | 0.9983333333333333 | 242.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | mosum168 | 0.005 | 0 | 0.86 | 0.86 | 311.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | ph_running | 0.05 | 0 | 1 | 1.0 | 231.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | ph_running | 0.005 | 0 | 1 | 1.0 | 293.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.985 | 217.0 |
| 7177cf4e1331624d | ramp | ar1_gaussian | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 248.5 |
| 7177cf4e1331624d | ramp | arp_gaussian | cusum025 | 0.05 | 0 | 1 | 0.9716666666666667 | 210.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | cusum025 | 0.005 | 0 | 1 | 1.0 | 245.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | cusum050 | 0.05 | 0 | 1 | 0.9383333333333334 | 246.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | cusum050 | 0.005 | 0 | 1 | 0.9933333333333333 | 305.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | ewma005 | 0.05 | 0 | 1 | 0.9733333333333334 | 214.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | ewma005 | 0.005 | 0 | 1 | 0.9966666666666667 | 275.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | ewma020 | 0.05 | 0 | 1 | 0.925 | 238.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | ewma020 | 0.005 | 0 | 0.95667 | 0.95 | 362.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | mean24 | 0.05 | 0 | 1 | 0.97 | 243.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | mean24 | 0.005 | 0 | 0.99833 | 0.9983333333333333 | 327.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | mean168 | 0.05 | 0 | 1 | 0.9916666666666667 | 201.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | mean168 | 0.005 | 0 | 1 | 1.0 | 237.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.97 | 212.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 246.5 |
| 7177cf4e1331624d | ramp | arp_gaussian | mosum24 | 0.05 | 0 | 0.081667 | 0.06833333333333333 | 275.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | mosum24 | 0.005 | 0 | 0.01 | 0.008333333333333333 | 288.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | mosum168 | 0.05 | 0 | 0.99667 | 0.9966666666666667 | 242.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | mosum168 | 0.005 | 0 | 0.86667 | 0.8666666666666667 | 304.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | ph_running | 0.05 | 0 | 1 | 0.9983333333333333 | 231.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | ph_running | 0.005 | 0 | 1 | 1.0 | 292.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.98 | 217.0 |
| 7177cf4e1331624d | ramp | arp_gaussian | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 249.5 |
| 7177cf4e1331624d | ramp | arp_t | cusum025 | 0.05 | 0 | 1 | 0.975 | 210.0 |
| 7177cf4e1331624d | ramp | arp_t | cusum025 | 0.005 | 0 | 1 | 1.0 | 245.5 |
| 7177cf4e1331624d | ramp | arp_t | cusum050 | 0.05 | 0 | 1 | 0.95 | 253.5 |
| 7177cf4e1331624d | ramp | arp_t | cusum050 | 0.005 | 0 | 1 | 0.9966666666666667 | 313.0 |
| 7177cf4e1331624d | ramp | arp_t | ewma005 | 0.05 | 0 | 1 | 0.9783333333333334 | 217.0 |
| 7177cf4e1331624d | ramp | arp_t | ewma005 | 0.005 | 0 | 1 | 1.0 | 278.5 |
| 7177cf4e1331624d | ramp | arp_t | ewma020 | 0.05 | 0 | 0.99833 | 0.9633333333333334 | 285.0 |
| 7177cf4e1331624d | ramp | arp_t | ewma020 | 0.005 | 0 | 0.86 | 0.8566666666666667 | 404.0 |
| 7177cf4e1331624d | ramp | arp_t | mean24 | 0.05 | 0 | 1 | 0.97 | 245.0 |
| 7177cf4e1331624d | ramp | arp_t | mean24 | 0.005 | 0 | 1 | 0.9983333333333333 | 331.0 |
| 7177cf4e1331624d | ramp | arp_t | mean168 | 0.05 | 0 | 1 | 0.995 | 201.0 |
| 7177cf4e1331624d | ramp | arp_t | mean168 | 0.005 | 0 | 1 | 1.0 | 235.0 |
| 7177cf4e1331624d | ramp | arp_t | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | ramp | arp_t | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | ramp | arp_t | scan_multiscale | 0.05 | 0 | 1 | 0.9733333333333334 | 211.5 |
| 7177cf4e1331624d | ramp | arp_t | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 248.0 |
| 7177cf4e1331624d | ramp | arp_t | mosum24 | 0.05 | 0 | 0.081667 | 0.06666666666666667 | 275.0 |
| 7177cf4e1331624d | ramp | arp_t | mosum24 | 0.005 | 0 | 0.01 | 0.006666666666666667 | 236.5 |
| 7177cf4e1331624d | ramp | arp_t | mosum168 | 0.05 | 0 | 0.995 | 0.995 | 242.0 |
| 7177cf4e1331624d | ramp | arp_t | mosum168 | 0.005 | 0 | 0.86 | 0.86 | 310.0 |
| 7177cf4e1331624d | ramp | arp_t | ph_running | 0.05 | 0 | 1 | 0.9983333333333333 | 233.0 |
| 7177cf4e1331624d | ramp | arp_t | ph_running | 0.005 | 0 | 1 | 1.0 | 293.0 |
| 7177cf4e1331624d | ramp | arp_t | clipped_cusum | 0.05 | 0 | 1 | 0.98 | 214.0 |
| 7177cf4e1331624d | ramp | arp_t | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 248.5 |
| 7177cf4e1331624d | ramp | stationary_block24 | cusum025 | 0.05 | 0 | 1 | 0.9816666666666667 | 219.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | cusum025 | 0.005 | 0 | 1 | 1.0 | 249.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | cusum050 | 0.05 | 0 | 1 | 0.9633333333333334 | 277.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | cusum050 | 0.005 | 0 | 1 | 0.9983333333333333 | 328.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | ewma005 | 0.05 | 0 | 1 | 0.975 | 237.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | ewma005 | 0.005 | 0 | 0.99833 | 0.9983333333333333 | 298.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | ewma020 | 0.05 | 0 | 0.94833 | 0.9183333333333333 | 331.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | ewma020 | 0.005 | 0 | 0.815 | 0.8116666666666666 | 404.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | mean24 | 0.05 | 0 | 0.99833 | 0.9683333333333334 | 263.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | mean24 | 0.005 | 0 | 0.99 | 0.9866666666666667 | 345.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | mean168 | 0.05 | 0 | 1 | 0.9966666666666667 | 203.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | mean168 | 0.005 | 0 | 1 | 1.0 | 239.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | scan_multiscale | 0.05 | 0 | 1 | 0.98 | 221.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 258.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | mosum24 | 0.05 | 0 | 0.096667 | 0.08166666666666667 | 291.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | mosum24 | 0.005 | 0 | 0.018333 | 0.016666666666666666 | 291.5 |
| 7177cf4e1331624d | ramp | stationary_block24 | mosum168 | 0.05 | 0 | 0.995 | 0.995 | 241.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | mosum168 | 0.005 | 0 | 0.87333 | 0.8733333333333333 | 302.5 |
| 7177cf4e1331624d | ramp | stationary_block24 | ph_running | 0.05 | 0 | 1 | 1.0 | 229.5 |
| 7177cf4e1331624d | ramp | stationary_block24 | ph_running | 0.005 | 0 | 1 | 1.0 | 283.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | clipped_cusum | 0.05 | 0 | 1 | 0.985 | 220.0 |
| 7177cf4e1331624d | ramp | stationary_block24 | clipped_cusum | 0.005 | 0 | 1 | 0.9983333333333333 | 249.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | cusum025 | 0.05 | 0 | 1 | 0.9983333333333333 | 226.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | cusum025 | 0.005 | 0 | 1 | 1.0 | 258.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | cusum050 | 0.05 | 0 | 1 | 0.9883333333333333 | 297.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | cusum050 | 0.005 | 0 | 1 | 1.0 | 335.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | ewma005 | 0.05 | 0 | 1 | 0.99 | 248.5 |
| 7177cf4e1331624d | ramp | oracle_unconditional | ewma005 | 0.005 | 0 | 1 | 1.0 | 325.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | ewma020 | 0.05 | 0 | 0.93333 | 0.93 | 399.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | ewma020 | 0.005 | 0 | 0.6 | 0.5983333333333334 | 454.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | mean24 | 0.05 | 0 | 1 | 0.9816666666666667 | 276.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | mean24 | 0.005 | 0 | 0.99667 | 0.9966666666666667 | 363.5 |
| 7177cf4e1331624d | ramp | oracle_unconditional | mean168 | 0.05 | 0 | 1 | 0.9983333333333333 | 209.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | mean168 | 0.005 | 0 | 1 | 1.0 | 243.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 229.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 264.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | mosum24 | 0.05 | 0 | 0.07 | 0.056666666666666664 | 255.5 |
| 7177cf4e1331624d | ramp | oracle_unconditional | mosum24 | 0.005 | 0 | 0.013333 | 0.011666666666666667 | 290.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | mosum168 | 0.05 | 0 | 0.99833 | 0.9983333333333333 | 247.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | mosum168 | 0.005 | 0 | 0.83667 | 0.8366666666666667 | 335.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | ph_running | 0.05 | 0 | 1 | 1.0 | 233.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | ph_running | 0.005 | 0 | 1 | 1.0 | 289.5 |
| 7177cf4e1331624d | ramp | oracle_unconditional | clipped_cusum | 0.05 | 0 | 1 | 0.9883333333333333 | 226.0 |
| 7177cf4e1331624d | ramp | oracle_unconditional | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 256.0 |
| c713d427cfd6ba86 | null | ar1_gaussian | cusum025 | 0.05 | 0.26833 | 0.26833 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | cusum025 | 0.005 | 0.071667 | 0.071667 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | cusum050 | 0.05 | 0.61667 | 0.61667 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | cusum050 | 0.005 | 0.23833 | 0.23833 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | ewma005 | 0.05 | 0.4425 | 0.4425 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | ewma005 | 0.005 | 0.18083 | 0.18083 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | ewma020 | 0.05 | 0.91667 | 0.91667 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | ewma020 | 0.005 | 0.69333 | 0.69333 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | mean24 | 0.05 | 0.34333 | 0.34333 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | mean24 | 0.005 | 0.135 | 0.135 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | mean168 | 0.05 | 0.115 | 0.115 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | mean168 | 0.005 | 0.023333 | 0.023333 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | mean672 | 0.05 | 0.071667 | 0.071667 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | mean672 | 0.005 | 0.01 | 0.01 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | scan_multiscale | 0.05 | 0.2975 | 0.2975 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | scan_multiscale | 0.005 | 0.10833 | 0.10833 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | mosum24 | 0.05 | 0.13083 | 0.13083 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | mosum24 | 0.005 | 0.03 | 0.03 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | mosum168 | 0.05 | 0.061667 | 0.061667 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | mosum168 | 0.005 | 0.0075 | 0.0075 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | ph_running | 0.05 | 0.060833 | 0.060833 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | ph_running | 0.005 | 0.01 | 0.01 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | clipped_cusum | 0.05 | 0.060833 | 0.060833 |  |  |
| c713d427cfd6ba86 | null | ar1_gaussian | clipped_cusum | 0.005 | 0.0066667 | 0.0066667 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | cusum025 | 0.05 | 0.22917 | 0.22917 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | cusum025 | 0.005 | 0.049167 | 0.049167 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | cusum050 | 0.05 | 0.56583 | 0.56583 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | cusum050 | 0.005 | 0.195 | 0.195 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | ewma005 | 0.05 | 0.4 | 0.4 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | ewma005 | 0.005 | 0.17 | 0.17 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | ewma020 | 0.05 | 0.88833 | 0.88833 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | ewma020 | 0.005 | 0.64667 | 0.64667 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | mean24 | 0.05 | 0.3025 | 0.3025 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | mean24 | 0.005 | 0.10917 | 0.10917 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | mean168 | 0.05 | 0.0975 | 0.0975 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | mean168 | 0.005 | 0.0225 | 0.0225 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | mean672 | 0.05 | 0.065 | 0.065 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | mean672 | 0.005 | 0.01 | 0.01 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | scan_multiscale | 0.05 | 0.26917 | 0.26917 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | scan_multiscale | 0.005 | 0.094167 | 0.094167 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | mosum24 | 0.05 | 0.11333 | 0.11333 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | mosum24 | 0.005 | 0.023333 | 0.023333 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | mosum168 | 0.05 | 0.050833 | 0.050833 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | mosum168 | 0.005 | 0.005 | 0.005 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | ph_running | 0.05 | 0.045 | 0.045 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | ph_running | 0.005 | 0.0033333 | 0.0033333 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | clipped_cusum | 0.05 | 0.056667 | 0.056667 |  |  |
| c713d427cfd6ba86 | null | arp_gaussian | clipped_cusum | 0.005 | 0.0075 | 0.0075 |  |  |
| c713d427cfd6ba86 | null | arp_t | cusum025 | 0.05 | 0.19583 | 0.19583 |  |  |
| c713d427cfd6ba86 | null | arp_t | cusum025 | 0.005 | 0.030833 | 0.030833 |  |  |
| c713d427cfd6ba86 | null | arp_t | cusum050 | 0.05 | 0.31833 | 0.31833 |  |  |
| c713d427cfd6ba86 | null | arp_t | cusum050 | 0.005 | 0.0475 | 0.0475 |  |  |
| c713d427cfd6ba86 | null | arp_t | ewma005 | 0.05 | 0.27167 | 0.27167 |  |  |
| c713d427cfd6ba86 | null | arp_t | ewma005 | 0.005 | 0.046667 | 0.046667 |  |  |
| c713d427cfd6ba86 | null | arp_t | ewma020 | 0.05 | 0.36583 | 0.36583 |  |  |
| c713d427cfd6ba86 | null | arp_t | ewma020 | 0.005 | 0.026667 | 0.026667 |  |  |
| c713d427cfd6ba86 | null | arp_t | mean24 | 0.05 | 0.23083 | 0.23083 |  |  |
| c713d427cfd6ba86 | null | arp_t | mean24 | 0.005 | 0.046667 | 0.046667 |  |  |
| c713d427cfd6ba86 | null | arp_t | mean168 | 0.05 | 0.090833 | 0.090833 |  |  |
| c713d427cfd6ba86 | null | arp_t | mean168 | 0.005 | 0.023333 | 0.023333 |  |  |
| c713d427cfd6ba86 | null | arp_t | mean672 | 0.05 | 0.065833 | 0.065833 |  |  |
| c713d427cfd6ba86 | null | arp_t | mean672 | 0.005 | 0.0091667 | 0.0091667 |  |  |
| c713d427cfd6ba86 | null | arp_t | scan_multiscale | 0.05 | 0.2075 | 0.2075 |  |  |
| c713d427cfd6ba86 | null | arp_t | scan_multiscale | 0.005 | 0.045833 | 0.045833 |  |  |
| c713d427cfd6ba86 | null | arp_t | mosum24 | 0.05 | 0.0775 | 0.0775 |  |  |
| c713d427cfd6ba86 | null | arp_t | mosum24 | 0.005 | 0.0125 | 0.0125 |  |  |
| c713d427cfd6ba86 | null | arp_t | mosum168 | 0.05 | 0.0525 | 0.0525 |  |  |
| c713d427cfd6ba86 | null | arp_t | mosum168 | 0.005 | 0.0058333 | 0.0058333 |  |  |
| c713d427cfd6ba86 | null | arp_t | ph_running | 0.05 | 0.048333 | 0.048333 |  |  |
| c713d427cfd6ba86 | null | arp_t | ph_running | 0.005 | 0.005 | 0.005 |  |  |
| c713d427cfd6ba86 | null | arp_t | clipped_cusum | 0.05 | 0.079167 | 0.079167 |  |  |
| c713d427cfd6ba86 | null | arp_t | clipped_cusum | 0.005 | 0.0083333 | 0.0083333 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | cusum025 | 0.05 | 0.0975 | 0.0975 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | cusum025 | 0.005 | 0.0125 | 0.0125 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | cusum050 | 0.05 | 0.13417 | 0.13417 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | cusum050 | 0.005 | 0.031667 | 0.031667 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | ewma005 | 0.05 | 0.12167 | 0.12167 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | ewma005 | 0.005 | 0.033333 | 0.033333 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | ewma020 | 0.05 | 0.17417 | 0.17417 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | ewma020 | 0.005 | 0.059167 | 0.059167 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | mean24 | 0.05 | 0.11083 | 0.11083 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | mean24 | 0.005 | 0.026667 | 0.026667 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | mean168 | 0.05 | 0.065 | 0.065 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | mean168 | 0.005 | 0.0075 | 0.0075 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | mean672 | 0.05 | 0.053333 | 0.053333 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | mean672 | 0.005 | 0.01 | 0.01 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | scan_multiscale | 0.05 | 0.10583 | 0.10583 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | scan_multiscale | 0.005 | 0.025 | 0.025 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | mosum24 | 0.05 | 0.0925 | 0.0925 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | mosum24 | 0.005 | 0.02 | 0.02 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | mosum168 | 0.05 | 0.061667 | 0.061667 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | mosum168 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | ph_running | 0.05 | 0.064167 | 0.064167 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | ph_running | 0.005 | 0.0091667 | 0.0091667 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | clipped_cusum | 0.05 | 0.1025 | 0.1025 |  |  |
| c713d427cfd6ba86 | null | stationary_block24 | clipped_cusum | 0.005 | 0.015 | 0.015 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | cusum025 | 0.05 | 0.051667 | 0.051667 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | cusum025 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | cusum050 | 0.05 | 0.058333 | 0.058333 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | cusum050 | 0.005 | 0.01 | 0.01 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | ewma005 | 0.05 | 0.055 | 0.055 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | ewma005 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | ewma020 | 0.05 | 0.065833 | 0.065833 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | ewma020 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | mean24 | 0.05 | 0.060833 | 0.060833 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | mean24 | 0.005 | 0.0075 | 0.0075 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | mean168 | 0.05 | 0.061667 | 0.061667 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | mean168 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | mean672 | 0.05 | 0.055833 | 0.055833 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | mean672 | 0.005 | 0.0058333 | 0.0058333 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | scan_multiscale | 0.05 | 0.0575 | 0.0575 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | scan_multiscale | 0.005 | 0.0075 | 0.0075 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | mosum24 | 0.05 | 0.05 | 0.05 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | mosum24 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | mosum168 | 0.05 | 0.0525 | 0.0525 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | mosum168 | 0.005 | 0.0058333 | 0.0058333 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | ph_running | 0.05 | 0.05 | 0.05 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | ph_running | 0.005 | 0.0066667 | 0.0066667 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | clipped_cusum | 0.05 | 0.048333 | 0.048333 |  |  |
| c713d427cfd6ba86 | null | oracle_unconditional | clipped_cusum | 0.005 | 0.0041667 | 0.0041667 |  |  |
| c713d427cfd6ba86 | ramp | ar1_gaussian | cusum025 | 0.05 | 0 | 1 | 0.92 | 228.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | cusum025 | 0.005 | 0 | 1 | 0.98 | 275.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | cusum050 | 0.05 | 0 | 1 | 0.8 | 233.5 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | cusum050 | 0.005 | 0 | 1 | 0.9383333333333334 | 311.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | ewma005 | 0.05 | 0 | 1 | 0.8683333333333333 | 224.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | ewma005 | 0.005 | 0 | 0.99833 | 0.945 | 293.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | ewma020 | 0.05 | 0 | 1 | 0.5533333333333333 | 161.5 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | ewma020 | 0.005 | 0 | 0.97833 | 0.7183333333333334 | 223.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | mean24 | 0.05 | 0 | 1 | 0.895 | 258.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | mean24 | 0.005 | 0 | 0.985 | 0.945 | 336.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | mean168 | 0.05 | 0 | 1 | 0.99 | 223.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | mean168 | 0.005 | 0 | 1 | 0.9983333333333333 | 269.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.9083333333333333 | 234.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.9733333333333334 | 280.5 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | mosum24 | 0.05 | 0 | 0.13 | 0.11166666666666666 | 258.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | mosum24 | 0.005 | 0 | 0.02 | 0.015 | 162.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | mosum168 | 0.05 | 0 | 0.97833 | 0.9783333333333334 | 270.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | mosum168 | 0.005 | 0 | 0.655 | 0.655 | 340.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | ph_running | 0.05 | 0 | 1 | 0.9983333333333333 | 267.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | ph_running | 0.005 | 0 | 1 | 1.0 | 334.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.9883333333333333 | 262.0 |
| c713d427cfd6ba86 | ramp | ar1_gaussian | clipped_cusum | 0.005 | 0 | 1 | 0.995 | 298.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | cusum025 | 0.05 | 0 | 1 | 0.9283333333333333 | 236.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | cusum025 | 0.005 | 0 | 1 | 0.99 | 281.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | cusum050 | 0.05 | 0 | 1 | 0.8166666666666667 | 254.5 |
| c713d427cfd6ba86 | ramp | arp_gaussian | cusum050 | 0.005 | 0 | 1 | 0.9466666666666667 | 322.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | ewma005 | 0.05 | 0 | 1 | 0.8716666666666667 | 228.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | ewma005 | 0.005 | 0 | 1 | 0.9533333333333334 | 301.5 |
| c713d427cfd6ba86 | ramp | arp_gaussian | ewma020 | 0.05 | 0 | 0.99833 | 0.5783333333333334 | 177.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | ewma020 | 0.005 | 0 | 0.98333 | 0.7483333333333333 | 239.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | mean24 | 0.05 | 0 | 0.99833 | 0.9 | 273.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | mean24 | 0.005 | 0 | 0.96333 | 0.9316666666666666 | 348.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | mean168 | 0.05 | 0 | 1 | 0.9883333333333333 | 227.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | mean168 | 0.005 | 0 | 1 | 0.9983333333333333 | 275.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.9116666666666666 | 239.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.98 | 287.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | mosum24 | 0.05 | 0 | 0.105 | 0.09 | 259.5 |
| c713d427cfd6ba86 | ramp | arp_gaussian | mosum24 | 0.005 | 0 | 0.02 | 0.013333333333333334 | 245.5 |
| c713d427cfd6ba86 | ramp | arp_gaussian | mosum168 | 0.05 | 0 | 0.96333 | 0.9633333333333334 | 282.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | mosum168 | 0.005 | 0 | 0.6 | 0.6 | 341.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | ph_running | 0.05 | 0 | 1 | 1.0 | 270.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | ph_running | 0.005 | 0 | 0.99833 | 0.9983333333333333 | 341.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.9916666666666667 | 269.0 |
| c713d427cfd6ba86 | ramp | arp_gaussian | clipped_cusum | 0.005 | 0 | 1 | 0.9966666666666667 | 306.5 |
| c713d427cfd6ba86 | ramp | arp_t | cusum025 | 0.05 | 0 | 1 | 0.9416666666666667 | 244.0 |
| c713d427cfd6ba86 | ramp | arp_t | cusum025 | 0.005 | 0 | 1 | 0.9916666666666667 | 290.0 |
| c713d427cfd6ba86 | ramp | arp_t | cusum050 | 0.05 | 0 | 1 | 0.9133333333333333 | 301.0 |
| c713d427cfd6ba86 | ramp | arp_t | cusum050 | 0.005 | 0 | 0.99667 | 0.985 | 374.0 |
| c713d427cfd6ba86 | ramp | arp_t | ewma005 | 0.05 | 0 | 0.99833 | 0.9233333333333333 | 267.5 |
| c713d427cfd6ba86 | ramp | arp_t | ewma005 | 0.005 | 0 | 0.85167 | 0.845 | 394.0 |
| c713d427cfd6ba86 | ramp | arp_t | ewma020 | 0.05 | 0 | 0.83333 | 0.7216666666666667 | 319.0 |
| c713d427cfd6ba86 | ramp | arp_t | ewma020 | 0.005 | 0 | 0.135 | 0.13166666666666665 | 409.0 |
| c713d427cfd6ba86 | ramp | arp_t | mean24 | 0.05 | 0 | 0.995 | 0.9333333333333333 | 299.0 |
| c713d427cfd6ba86 | ramp | arp_t | mean24 | 0.005 | 0 | 0.75 | 0.745 | 406.0 |
| c713d427cfd6ba86 | ramp | arp_t | mean168 | 0.05 | 0 | 1 | 0.9933333333333333 | 227.5 |
| c713d427cfd6ba86 | ramp | arp_t | mean168 | 0.005 | 0 | 1 | 0.9983333333333333 | 276.0 |
| c713d427cfd6ba86 | ramp | arp_t | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | ramp | arp_t | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | ramp | arp_t | scan_multiscale | 0.05 | 0 | 1 | 0.94 | 253.5 |
| c713d427cfd6ba86 | ramp | arp_t | scan_multiscale | 0.005 | 0 | 1 | 0.995 | 317.0 |
| c713d427cfd6ba86 | ramp | arp_t | mosum24 | 0.05 | 0 | 0.073333 | 0.06166666666666667 | 253.0 |
| c713d427cfd6ba86 | ramp | arp_t | mosum24 | 0.005 | 0 | 0.0033333 | 0.0016666666666666668 | 263.0 |
| c713d427cfd6ba86 | ramp | arp_t | mosum168 | 0.05 | 0 | 0.96167 | 0.9616666666666667 | 281.0 |
| c713d427cfd6ba86 | ramp | arp_t | mosum168 | 0.005 | 0 | 0.57833 | 0.5783333333333334 | 344.0 |
| c713d427cfd6ba86 | ramp | arp_t | ph_running | 0.05 | 0 | 1 | 1.0 | 273.0 |
| c713d427cfd6ba86 | ramp | arp_t | ph_running | 0.005 | 0 | 0.99667 | 0.9966666666666667 | 347.0 |
| c713d427cfd6ba86 | ramp | arp_t | clipped_cusum | 0.05 | 0 | 1 | 0.9866666666666667 | 261.0 |
| c713d427cfd6ba86 | ramp | arp_t | clipped_cusum | 0.005 | 0 | 1 | 0.995 | 297.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | cusum025 | 0.05 | 0 | 1 | 0.9816666666666667 | 264.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | cusum025 | 0.005 | 0 | 1 | 0.9966666666666667 | 308.5 |
| c713d427cfd6ba86 | ramp | stationary_block24 | cusum050 | 0.05 | 0 | 1 | 0.97 | 341.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | cusum050 | 0.005 | 0 | 0.99833 | 0.99 | 379.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | ewma005 | 0.05 | 0 | 0.97833 | 0.9483333333333334 | 332.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | ewma005 | 0.005 | 0 | 0.85167 | 0.845 | 398.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | ewma020 | 0.05 | 0 | 0.50833 | 0.46 | 389.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | ewma020 | 0.005 | 0 | 0.24667 | 0.23166666666666666 | 419.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | mean24 | 0.05 | 0 | 0.92167 | 0.9016666666666666 | 347.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | mean24 | 0.005 | 0 | 0.66667 | 0.66 | 426.5 |
| c713d427cfd6ba86 | ramp | stationary_block24 | mean168 | 0.05 | 0 | 1 | 0.9933333333333333 | 238.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | mean168 | 0.005 | 0 | 1 | 0.9983333333333333 | 299.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | scan_multiscale | 0.05 | 0 | 1 | 0.9816666666666667 | 286.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 334.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | mosum24 | 0.05 | 0 | 0.093333 | 0.08166666666666667 | 253.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | mosum24 | 0.005 | 0 | 0.016667 | 0.011666666666666667 | 253.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | mosum168 | 0.05 | 0 | 0.96 | 0.96 | 279.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | mosum168 | 0.005 | 0 | 0.6 | 0.6 | 342.5 |
| c713d427cfd6ba86 | ramp | stationary_block24 | ph_running | 0.05 | 0 | 1 | 0.9983333333333333 | 267.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | ph_running | 0.005 | 0 | 1 | 1.0 | 327.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | clipped_cusum | 0.05 | 0 | 1 | 0.975 | 255.0 |
| c713d427cfd6ba86 | ramp | stationary_block24 | clipped_cusum | 0.005 | 0 | 1 | 0.9916666666666667 | 289.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | cusum025 | 0.05 | 0 | 1 | 0.9883333333333333 | 273.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | cusum025 | 0.005 | 0 | 1 | 1.0 | 308.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | cusum050 | 0.05 | 0 | 1 | 0.9866666666666667 | 352.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | cusum050 | 0.005 | 0 | 0.99667 | 0.995 | 390.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | ewma005 | 0.05 | 0 | 0.985 | 0.975 | 365.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | ewma005 | 0.005 | 0 | 0.79167 | 0.7883333333333333 | 446.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | ewma020 | 0.05 | 0 | 0.27167 | 0.26166666666666666 | 420.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | ewma020 | 0.005 | 0 | 0.058333 | 0.055 | 445.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | mean24 | 0.05 | 0 | 0.91333 | 0.905 | 391.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | mean24 | 0.005 | 0 | 0.47667 | 0.4766666666666667 | 471.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | mean168 | 0.05 | 0 | 1 | 0.9933333333333333 | 241.5 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | mean168 | 0.005 | 0 | 1 | 1.0 | 298.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | scan_multiscale | 0.05 | 0 | 1 | 0.9916666666666667 | 300.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 351.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | mosum24 | 0.05 | 0 | 0.048333 | 0.04 | 235.5 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | mosum24 | 0.005 | 0 | 0.0016667 | 0.0016666666666666668 | 82.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | mosum168 | 0.05 | 0 | 0.96667 | 0.9666666666666667 | 284.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | mosum168 | 0.005 | 0 | 0.56667 | 0.5666666666666667 | 352.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | ph_running | 0.05 | 0 | 1 | 1.0 | 271.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | ph_running | 0.005 | 0 | 1 | 1.0 | 332.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | clipped_cusum | 0.05 | 0 | 1 | 0.9916666666666667 | 269.0 |
| c713d427cfd6ba86 | ramp | oracle_unconditional | clipped_cusum | 0.005 | 0 | 1 | 0.9983333333333333 | 301.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | cusum025 | 0.05 | 0 | 1 | 0.94 | 61.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | cusum025 | 0.005 | 0 | 1 | 0.9866666666666667 | 91.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | cusum050 | 0.05 | 0 | 0.99667 | 0.8083333333333333 | 80.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | cusum050 | 0.005 | 0 | 0.945 | 0.88 | 123.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | ewma005 | 0.05 | 0 | 1 | 0.8933333333333333 | 65.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | ewma005 | 0.005 | 0 | 0.95833 | 0.9183333333333333 | 105.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | ewma020 | 0.05 | 0 | 1 | 0.5566666666666666 | 73.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | ewma020 | 0.005 | 0 | 0.97 | 0.715 | 109.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | mean24 | 0.05 | 0 | 0.98833 | 0.9066666666666666 | 85.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | mean24 | 0.005 | 0 | 0.83667 | 0.8066666666666666 | 143.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | mean168 | 0.05 | 0 | 1 | 0.9916666666666667 | 92.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | mean168 | 0.005 | 0 | 1 | 1.0 | 117.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.93 | 66.5 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.9716666666666667 | 107.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | mosum24 | 0.05 | 0 | 0.18833 | 0.16166666666666665 | 88.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | mosum24 | 0.005 | 0 | 0.05 | 0.041666666666666664 | 30.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | mosum168 | 0.05 | 0 | 0.92667 | 0.9266666666666666 | 155.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | mosum168 | 0.005 | 0 | 0.68333 | 0.6833333333333333 | 155.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | ph_running | 0.05 | 0 | 0.99333 | 0.9933333333333333 | 115.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | ph_running | 0.005 | 0 | 0.935 | 0.935 | 208.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.985 | 77.0 |
| c713d427cfd6ba86 | step_mid | ar1_gaussian | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 111.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | cusum025 | 0.05 | 0 | 1 | 0.945 | 65.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | cusum025 | 0.005 | 0 | 1 | 0.9866666666666667 | 98.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | cusum050 | 0.05 | 0 | 0.99167 | 0.8066666666666666 | 83.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | cusum050 | 0.005 | 0 | 0.92167 | 0.8733333333333333 | 136.5 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | ewma005 | 0.05 | 0 | 1 | 0.9033333333333333 | 71.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | ewma005 | 0.005 | 0 | 0.93833 | 0.9033333333333333 | 113.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | ewma020 | 0.05 | 0 | 0.99833 | 0.57 | 76.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | ewma020 | 0.005 | 0 | 0.955 | 0.715 | 111.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | mean24 | 0.05 | 0 | 0.975 | 0.905 | 86.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | mean24 | 0.005 | 0 | 0.79167 | 0.7616666666666667 | 157.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | mean168 | 0.05 | 0 | 1 | 0.99 | 96.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | mean168 | 0.005 | 0 | 0.99833 | 0.9966666666666667 | 119.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.9416666666666667 | 69.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.9783333333333334 | 117.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | mosum24 | 0.05 | 0 | 0.15167 | 0.12666666666666668 | 86.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | mosum24 | 0.005 | 0 | 0.035 | 0.028333333333333332 | 30.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | mosum168 | 0.05 | 0 | 0.90667 | 0.9066666666666666 | 155.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | mosum168 | 0.005 | 0 | 0.65167 | 0.6516666666666666 | 155.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | ph_running | 0.05 | 0 | 0.99167 | 0.9916666666666667 | 121.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | ph_running | 0.005 | 0 | 0.92 | 0.92 | 218.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.99 | 82.0 |
| c713d427cfd6ba86 | step_mid | arp_gaussian | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 117.0 |
| c713d427cfd6ba86 | step_mid | arp_t | cusum025 | 0.05 | 0 | 1 | 0.9533333333333334 | 69.0 |
| c713d427cfd6ba86 | step_mid | arp_t | cusum025 | 0.005 | 0 | 1 | 0.9933333333333333 | 107.0 |
| c713d427cfd6ba86 | step_mid | arp_t | cusum050 | 0.05 | 0 | 0.96333 | 0.8833333333333333 | 111.5 |
| c713d427cfd6ba86 | step_mid | arp_t | cusum050 | 0.005 | 0 | 0.73333 | 0.725 | 183.0 |
| c713d427cfd6ba86 | step_mid | arp_t | ewma005 | 0.05 | 0 | 0.99333 | 0.9266666666666666 | 88.0 |
| c713d427cfd6ba86 | step_mid | arp_t | ewma005 | 0.005 | 0 | 0.54 | 0.5316666666666666 | 186.0 |
| c713d427cfd6ba86 | step_mid | arp_t | ewma020 | 0.05 | 0 | 0.735 | 0.6 | 168.5 |
| c713d427cfd6ba86 | step_mid | arp_t | ewma020 | 0.005 | 0 | 0.10333 | 0.09333333333333334 | 316.5 |
| c713d427cfd6ba86 | step_mid | arp_t | mean24 | 0.05 | 0 | 0.92667 | 0.8733333333333333 | 109.0 |
| c713d427cfd6ba86 | step_mid | arp_t | mean24 | 0.005 | 0 | 0.44 | 0.43166666666666664 | 187.0 |
| c713d427cfd6ba86 | step_mid | arp_t | mean168 | 0.05 | 0 | 1 | 0.9916666666666667 | 96.0 |
| c713d427cfd6ba86 | step_mid | arp_t | mean168 | 0.005 | 0 | 0.99833 | 0.9983333333333333 | 122.0 |
| c713d427cfd6ba86 | step_mid | arp_t | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | step_mid | arp_t | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | step_mid | arp_t | scan_multiscale | 0.05 | 0 | 1 | 0.9483333333333334 | 80.0 |
| c713d427cfd6ba86 | step_mid | arp_t | scan_multiscale | 0.005 | 0 | 0.98833 | 0.98 | 151.5 |
| c713d427cfd6ba86 | step_mid | arp_t | mosum24 | 0.05 | 0 | 0.12333 | 0.105 | 84.0 |
| c713d427cfd6ba86 | step_mid | arp_t | mosum24 | 0.005 | 0 | 0.011667 | 0.01 | 17.5 |
| c713d427cfd6ba86 | step_mid | arp_t | mosum168 | 0.05 | 0 | 0.90833 | 0.9083333333333333 | 155.0 |
| c713d427cfd6ba86 | step_mid | arp_t | mosum168 | 0.005 | 0 | 0.62667 | 0.6266666666666667 | 155.0 |
| c713d427cfd6ba86 | step_mid | arp_t | ph_running | 0.05 | 0 | 0.99167 | 0.9916666666666667 | 125.0 |
| c713d427cfd6ba86 | step_mid | arp_t | ph_running | 0.005 | 0 | 0.90667 | 0.9066666666666666 | 226.0 |
| c713d427cfd6ba86 | step_mid | arp_t | clipped_cusum | 0.05 | 0 | 1 | 0.985 | 74.0 |
| c713d427cfd6ba86 | step_mid | arp_t | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 109.5 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | cusum025 | 0.05 | 0 | 1 | 0.9733333333333334 | 86.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | cusum025 | 0.005 | 0 | 1 | 0.9983333333333333 | 129.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | cusum050 | 0.05 | 0 | 0.88167 | 0.8416666666666667 | 161.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | cusum050 | 0.005 | 0 | 0.72667 | 0.7183333333333334 | 212.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | ewma005 | 0.05 | 0 | 0.855 | 0.8266666666666667 | 129.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | ewma005 | 0.005 | 0 | 0.525 | 0.5116666666666667 | 186.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | ewma020 | 0.05 | 0 | 0.43333 | 0.37 | 209.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | ewma020 | 0.005 | 0 | 0.2 | 0.18166666666666667 | 279.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | mean24 | 0.05 | 0 | 0.73667 | 0.7133333333333334 | 140.5 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | mean24 | 0.005 | 0 | 0.34667 | 0.33666666666666667 | 211.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | mean168 | 0.05 | 0 | 1 | 0.9933333333333333 | 101.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | mean168 | 0.005 | 0 | 0.99667 | 0.9966666666666667 | 133.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | scan_multiscale | 0.05 | 0 | 1 | 0.9766666666666667 | 111.5 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | scan_multiscale | 0.005 | 0 | 0.99833 | 0.9883333333333333 | 165.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | mosum24 | 0.05 | 0 | 0.13333 | 0.115 | 88.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | mosum24 | 0.005 | 0 | 0.028333 | 0.023333333333333334 | 247.5 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | mosum168 | 0.05 | 0 | 0.92 | 0.92 | 155.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | mosum168 | 0.005 | 0 | 0.64667 | 0.6466666666666666 | 155.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | ph_running | 0.05 | 0 | 0.995 | 0.995 | 115.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | ph_running | 0.005 | 0 | 0.93333 | 0.9333333333333333 | 193.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | clipped_cusum | 0.05 | 0 | 1 | 0.975 | 69.0 |
| c713d427cfd6ba86 | step_mid | stationary_block24 | clipped_cusum | 0.005 | 0 | 1 | 0.9983333333333333 | 104.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | cusum025 | 0.05 | 0 | 1 | 0.99 | 95.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | cusum025 | 0.005 | 0 | 1 | 0.9983333333333333 | 129.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | cusum050 | 0.05 | 0 | 0.83167 | 0.8166666666666667 | 176.5 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | cusum050 | 0.005 | 0 | 0.67 | 0.6666666666666666 | 237.5 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | ewma005 | 0.05 | 0 | 0.785 | 0.7716666666666666 | 183.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | ewma005 | 0.005 | 0 | 0.355 | 0.3516666666666667 | 282.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | ewma020 | 0.05 | 0 | 0.195 | 0.18 | 253.5 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | ewma020 | 0.005 | 0 | 0.038333 | 0.03333333333333333 | 350.5 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | mean24 | 0.05 | 0 | 0.655 | 0.6433333333333333 | 186.5 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | mean24 | 0.005 | 0 | 0.16167 | 0.16166666666666665 | 275.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | mean168 | 0.05 | 0 | 1 | 0.9933333333333333 | 102.5 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | mean168 | 0.005 | 0 | 0.99833 | 0.9983333333333333 | 136.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | scan_multiscale | 0.05 | 0 | 1 | 0.9883333333333333 | 135.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | scan_multiscale | 0.005 | 0 | 0.99833 | 0.9983333333333333 | 199.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | mosum24 | 0.05 | 0 | 0.085 | 0.07333333333333333 | 27.5 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | mosum24 | 0.005 | 0 | 0.0083333 | 0.008333333333333333 | 23.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | mosum168 | 0.05 | 0 | 0.90667 | 0.9066666666666666 | 155.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | mosum168 | 0.005 | 0 | 0.61833 | 0.6183333333333333 | 155.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | ph_running | 0.05 | 0 | 0.99167 | 0.9916666666666667 | 124.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | ph_running | 0.005 | 0 | 0.94667 | 0.9466666666666667 | 205.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | clipped_cusum | 0.05 | 0 | 1 | 0.9883333333333333 | 82.0 |
| c713d427cfd6ba86 | step_mid | oracle_unconditional | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 113.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | cusum025 | 0.05 | 0 | 1 | 0.9816666666666667 | 51.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | cusum025 | 0.005 | 0 | 1 | 0.9983333333333333 | 76.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | cusum050 | 0.05 | 0 | 0.99333 | 0.9 | 69.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | cusum050 | 0.005 | 0 | 0.96333 | 0.955 | 104.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | ewma005 | 0.05 | 0 | 1 | 0.9633333333333334 | 53.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | ewma005 | 0.005 | 0 | 0.97167 | 0.9666666666666667 | 93.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | ewma020 | 0.05 | 0 | 0.98833 | 0.8433333333333334 | 82.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | ewma020 | 0.005 | 0 | 0.84833 | 0.81 | 158.5 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | mean24 | 0.05 | 0 | 0.99333 | 0.9683333333333334 | 69.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | mean24 | 0.005 | 0 | 0.895 | 0.8883333333333333 | 133.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | mean168 | 0.05 | 0 | 1 | 0.995 | 83.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | mean168 | 0.005 | 0 | 1 | 0.9983333333333333 | 106.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.98 | 60.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.995 | 85.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | mosum24 | 0.05 | 0 | 0.10667 | 0.09333333333333334 | 28.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | mosum24 | 0.005 | 0 | 0.013333 | 0.01 | 31.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | mosum168 | 0.05 | 0 | 0.96167 | 0.9616666666666667 | 155.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | mosum168 | 0.005 | 0 | 0.77833 | 0.7783333333333333 | 155.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | ph_running | 0.05 | 0 | 0.99833 | 0.9983333333333333 | 100.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | ph_running | 0.005 | 0 | 0.98167 | 0.9816666666666667 | 179.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.9866666666666667 | 53.0 |
| b58b1aef6d0aa08f | step_mid | ar1_gaussian | clipped_cusum | 0.005 | 0 | 1 | 0.9983333333333333 | 80.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | cusum025 | 0.05 | 0 | 1 | 0.975 | 52.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | cusum025 | 0.005 | 0 | 1 | 1.0 | 78.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | cusum050 | 0.05 | 0 | 0.99333 | 0.905 | 68.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | cusum050 | 0.005 | 0 | 0.96167 | 0.9466666666666667 | 109.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | ewma005 | 0.05 | 0 | 0.99833 | 0.96 | 53.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | ewma005 | 0.005 | 0 | 0.975 | 0.9716666666666667 | 94.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | ewma020 | 0.05 | 0 | 0.99167 | 0.845 | 85.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | ewma020 | 0.005 | 0 | 0.83667 | 0.8016666666666666 | 151.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | mean24 | 0.05 | 0 | 0.995 | 0.9716666666666667 | 67.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | mean24 | 0.005 | 0 | 0.86833 | 0.86 | 136.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | mean168 | 0.05 | 0 | 1 | 0.9916666666666667 | 83.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | mean168 | 0.005 | 0 | 1 | 1.0 | 105.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.9783333333333334 | 59.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.9966666666666667 | 86.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | mosum24 | 0.05 | 0 | 0.10667 | 0.09333333333333334 | 29.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | mosum24 | 0.005 | 0 | 0.015 | 0.015 | 27.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | mosum168 | 0.05 | 0 | 0.96667 | 0.9666666666666667 | 155.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | mosum168 | 0.005 | 0 | 0.80333 | 0.8033333333333333 | 155.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | ph_running | 0.05 | 0 | 0.99667 | 0.9966666666666667 | 100.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | ph_running | 0.005 | 0 | 0.97167 | 0.9716666666666667 | 178.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.985 | 54.0 |
| b58b1aef6d0aa08f | step_mid | arp_gaussian | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 82.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | cusum025 | 0.05 | 0 | 1 | 0.9766666666666667 | 51.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | cusum025 | 0.005 | 0 | 1 | 0.9966666666666667 | 78.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | cusum050 | 0.05 | 0 | 0.99333 | 0.92 | 71.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | cusum050 | 0.005 | 0 | 0.96 | 0.95 | 111.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | ewma005 | 0.05 | 0 | 1 | 0.9633333333333334 | 54.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | ewma005 | 0.005 | 0 | 0.97667 | 0.9733333333333334 | 101.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | ewma020 | 0.05 | 0 | 0.97667 | 0.865 | 101.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | ewma020 | 0.005 | 0 | 0.66833 | 0.655 | 202.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | mean24 | 0.05 | 0 | 0.99167 | 0.97 | 69.5 |
| b58b1aef6d0aa08f | step_mid | arp_t | mean24 | 0.005 | 0 | 0.875 | 0.87 | 136.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | mean168 | 0.05 | 0 | 1 | 0.9933333333333333 | 83.5 |
| b58b1aef6d0aa08f | step_mid | arp_t | mean168 | 0.005 | 0 | 1 | 1.0 | 105.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | scan_multiscale | 0.05 | 0 | 1 | 0.9783333333333334 | 61.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | scan_multiscale | 0.005 | 0 | 1 | 0.9966666666666667 | 86.5 |
| b58b1aef6d0aa08f | step_mid | arp_t | mosum24 | 0.05 | 0 | 0.10333 | 0.09166666666666666 | 30.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | mosum24 | 0.005 | 0 | 0.011667 | 0.01 | 20.5 |
| b58b1aef6d0aa08f | step_mid | arp_t | mosum168 | 0.05 | 0 | 0.97167 | 0.9716666666666667 | 155.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | mosum168 | 0.005 | 0 | 0.79667 | 0.7966666666666666 | 155.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | ph_running | 0.05 | 0 | 0.99667 | 0.9966666666666667 | 100.5 |
| b58b1aef6d0aa08f | step_mid | arp_t | ph_running | 0.005 | 0 | 0.97667 | 0.9766666666666667 | 180.0 |
| b58b1aef6d0aa08f | step_mid | arp_t | clipped_cusum | 0.05 | 0 | 1 | 0.98 | 53.5 |
| b58b1aef6d0aa08f | step_mid | arp_t | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 79.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | cusum025 | 0.05 | 0 | 1 | 0.99 | 59.5 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | cusum025 | 0.005 | 0 | 1 | 1.0 | 86.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | cusum050 | 0.05 | 0 | 0.96667 | 0.935 | 92.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | cusum050 | 0.005 | 0 | 0.905 | 0.9 | 133.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | ewma005 | 0.05 | 0 | 0.97667 | 0.9533333333333334 | 71.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | ewma005 | 0.005 | 0 | 0.875 | 0.875 | 117.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | ewma020 | 0.05 | 0 | 0.76333 | 0.72 | 151.5 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | ewma020 | 0.005 | 0 | 0.49 | 0.48333333333333334 | 222.5 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | mean24 | 0.05 | 0 | 0.95 | 0.9316666666666666 | 87.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | mean24 | 0.005 | 0 | 0.73 | 0.7266666666666667 | 165.5 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | mean168 | 0.05 | 0 | 1 | 0.9966666666666667 | 85.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | mean168 | 0.005 | 0 | 1 | 1.0 | 109.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | scan_multiscale | 0.05 | 0 | 1 | 0.9816666666666667 | 67.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | scan_multiscale | 0.005 | 0 | 1 | 0.9983333333333333 | 104.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | mosum24 | 0.05 | 0 | 0.11833 | 0.10166666666666667 | 26.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | mosum24 | 0.005 | 0 | 0.021667 | 0.018333333333333333 | 26.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | mosum168 | 0.05 | 0 | 0.97333 | 0.9733333333333334 | 155.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | mosum168 | 0.005 | 0 | 0.81833 | 0.8183333333333334 | 155.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | ph_running | 0.05 | 0 | 0.99833 | 0.9983333333333333 | 94.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | ph_running | 0.005 | 0 | 0.985 | 0.985 | 169.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | clipped_cusum | 0.05 | 0 | 1 | 0.9916666666666667 | 57.0 |
| b58b1aef6d0aa08f | step_mid | stationary_block24 | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 84.5 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | cusum025 | 0.05 | 0 | 1 | 0.995 | 61.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | cusum025 | 0.005 | 0 | 1 | 1.0 | 93.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | cusum050 | 0.05 | 0 | 0.96333 | 0.9533333333333334 | 114.5 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | cusum050 | 0.005 | 0 | 0.84333 | 0.8433333333333334 | 161.5 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | ewma005 | 0.05 | 0 | 0.99167 | 0.9866666666666667 | 86.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | ewma005 | 0.005 | 0 | 0.77667 | 0.7766666666666666 | 179.5 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | ewma020 | 0.05 | 0 | 0.495 | 0.49 | 242.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | ewma020 | 0.005 | 0 | 0.071667 | 0.07166666666666667 | 315.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | mean24 | 0.05 | 0 | 0.955 | 0.95 | 120.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | mean24 | 0.005 | 0 | 0.45 | 0.45 | 243.5 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | mean168 | 0.05 | 0 | 1 | 0.995 | 86.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | mean168 | 0.005 | 0 | 1 | 1.0 | 108.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | scan_multiscale | 0.05 | 0 | 1 | 0.9966666666666667 | 71.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 129.5 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | mosum24 | 0.05 | 0 | 0.085 | 0.07333333333333333 | 29.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | mosum24 | 0.005 | 0 | 0.0033333 | 0.0033333333333333335 | 23.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | mosum168 | 0.05 | 0 | 0.97167 | 0.9716666666666667 | 155.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | mosum168 | 0.005 | 0 | 0.825 | 0.825 | 155.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | ph_running | 0.05 | 0 | 0.99667 | 0.9966666666666667 | 97.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | ph_running | 0.005 | 0 | 0.985 | 0.985 | 174.0 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | clipped_cusum | 0.05 | 0 | 1 | 0.9933333333333333 | 60.5 |
| b58b1aef6d0aa08f | step_mid | oracle_unconditional | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 89.0 |
| b58b1aef6d0aa08f | null | ar1_gaussian | cusum025 | 0.05 | 0.145 | 0.145 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | cusum025 | 0.005 | 0.023333 | 0.023333 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | cusum050 | 0.05 | 0.325 | 0.325 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | cusum050 | 0.005 | 0.081667 | 0.081667 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | ewma005 | 0.05 | 0.20583 | 0.20583 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | ewma005 | 0.005 | 0.044167 | 0.044167 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | ewma020 | 0.05 | 0.49167 | 0.49167 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | ewma020 | 0.005 | 0.19333 | 0.19333 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | mean24 | 0.05 | 0.17917 | 0.17917 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | mean24 | 0.005 | 0.0425 | 0.0425 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | mean168 | 0.05 | 0.065 | 0.065 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | mean168 | 0.005 | 0.0083333 | 0.0083333 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | mean672 | 0.05 | 0.060833 | 0.060833 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | mean672 | 0.005 | 0.0058333 | 0.0058333 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | scan_multiscale | 0.05 | 0.155 | 0.155 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | scan_multiscale | 0.005 | 0.034167 | 0.034167 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | mosum24 | 0.05 | 0.0725 | 0.0725 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | mosum24 | 0.005 | 0.0075 | 0.0075 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | mosum168 | 0.05 | 0.049167 | 0.049167 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | mosum168 | 0.005 | 0.0041667 | 0.0041667 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | ph_running | 0.05 | 0.039167 | 0.039167 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | ph_running | 0.005 | 0.0025 | 0.0025 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | clipped_cusum | 0.05 | 0.11167 | 0.11167 |  |  |
| b58b1aef6d0aa08f | null | ar1_gaussian | clipped_cusum | 0.005 | 0.013333 | 0.013333 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | cusum025 | 0.05 | 0.14583 | 0.14583 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | cusum025 | 0.005 | 0.023333 | 0.023333 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | cusum050 | 0.05 | 0.33083 | 0.33083 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | cusum050 | 0.005 | 0.078333 | 0.078333 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | ewma005 | 0.05 | 0.20917 | 0.20917 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | ewma005 | 0.005 | 0.043333 | 0.043333 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | ewma020 | 0.05 | 0.4925 | 0.4925 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | ewma020 | 0.005 | 0.2025 | 0.2025 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | mean24 | 0.05 | 0.175 | 0.175 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | mean24 | 0.005 | 0.046667 | 0.046667 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | mean168 | 0.05 | 0.0625 | 0.0625 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | mean168 | 0.005 | 0.0083333 | 0.0083333 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | mean672 | 0.05 | 0.058333 | 0.058333 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | mean672 | 0.005 | 0.0083333 | 0.0083333 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | scan_multiscale | 0.05 | 0.14583 | 0.14583 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | scan_multiscale | 0.005 | 0.043333 | 0.043333 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | mosum24 | 0.05 | 0.070833 | 0.070833 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | mosum24 | 0.005 | 0.010833 | 0.010833 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | mosum168 | 0.05 | 0.051667 | 0.051667 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | mosum168 | 0.005 | 0.0041667 | 0.0041667 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | ph_running | 0.05 | 0.046667 | 0.046667 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | ph_running | 0.005 | 0.0041667 | 0.0041667 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | clipped_cusum | 0.05 | 0.10833 | 0.10833 |  |  |
| b58b1aef6d0aa08f | null | arp_gaussian | clipped_cusum | 0.005 | 0.0125 | 0.0125 |  |  |
| b58b1aef6d0aa08f | null | arp_t | cusum025 | 0.05 | 0.13917 | 0.13917 |  |  |
| b58b1aef6d0aa08f | null | arp_t | cusum025 | 0.005 | 0.019167 | 0.019167 |  |  |
| b58b1aef6d0aa08f | null | arp_t | cusum050 | 0.05 | 0.29417 | 0.29417 |  |  |
| b58b1aef6d0aa08f | null | arp_t | cusum050 | 0.005 | 0.074167 | 0.074167 |  |  |
| b58b1aef6d0aa08f | null | arp_t | ewma005 | 0.05 | 0.195 | 0.195 |  |  |
| b58b1aef6d0aa08f | null | arp_t | ewma005 | 0.005 | 0.036667 | 0.036667 |  |  |
| b58b1aef6d0aa08f | null | arp_t | ewma020 | 0.05 | 0.38833 | 0.38833 |  |  |
| b58b1aef6d0aa08f | null | arp_t | ewma020 | 0.005 | 0.095833 | 0.095833 |  |  |
| b58b1aef6d0aa08f | null | arp_t | mean24 | 0.05 | 0.16917 | 0.16917 |  |  |
| b58b1aef6d0aa08f | null | arp_t | mean24 | 0.005 | 0.038333 | 0.038333 |  |  |
| b58b1aef6d0aa08f | null | arp_t | mean168 | 0.05 | 0.0675 | 0.0675 |  |  |
| b58b1aef6d0aa08f | null | arp_t | mean168 | 0.005 | 0.0091667 | 0.0091667 |  |  |
| b58b1aef6d0aa08f | null | arp_t | mean672 | 0.05 | 0.06 | 0.06 |  |  |
| b58b1aef6d0aa08f | null | arp_t | mean672 | 0.005 | 0.005 | 0.005 |  |  |
| b58b1aef6d0aa08f | null | arp_t | scan_multiscale | 0.05 | 0.14417 | 0.14417 |  |  |
| b58b1aef6d0aa08f | null | arp_t | scan_multiscale | 0.005 | 0.029167 | 0.029167 |  |  |
| b58b1aef6d0aa08f | null | arp_t | mosum24 | 0.05 | 0.068333 | 0.068333 |  |  |
| b58b1aef6d0aa08f | null | arp_t | mosum24 | 0.005 | 0.0125 | 0.0125 |  |  |
| b58b1aef6d0aa08f | null | arp_t | mosum168 | 0.05 | 0.046667 | 0.046667 |  |  |
| b58b1aef6d0aa08f | null | arp_t | mosum168 | 0.005 | 0.0041667 | 0.0041667 |  |  |
| b58b1aef6d0aa08f | null | arp_t | ph_running | 0.05 | 0.045833 | 0.045833 |  |  |
| b58b1aef6d0aa08f | null | arp_t | ph_running | 0.005 | 0.005 | 0.005 |  |  |
| b58b1aef6d0aa08f | null | arp_t | clipped_cusum | 0.05 | 0.11333 | 0.11333 |  |  |
| b58b1aef6d0aa08f | null | arp_t | clipped_cusum | 0.005 | 0.015 | 0.015 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | cusum025 | 0.05 | 0.095 | 0.095 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | cusum025 | 0.005 | 0.020833 | 0.020833 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | cusum050 | 0.05 | 0.1625 | 0.1625 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | cusum050 | 0.005 | 0.036667 | 0.036667 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | ewma005 | 0.05 | 0.11 | 0.11 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | ewma005 | 0.005 | 0.025 | 0.025 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | ewma020 | 0.05 | 0.20083 | 0.20083 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | ewma020 | 0.005 | 0.070833 | 0.070833 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | mean24 | 0.05 | 0.11083 | 0.11083 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | mean24 | 0.005 | 0.029167 | 0.029167 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | mean168 | 0.05 | 0.060833 | 0.060833 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | mean168 | 0.005 | 0.0125 | 0.0125 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | mean672 | 0.05 | 0.060833 | 0.060833 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | mean672 | 0.005 | 0.01 | 0.01 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | scan_multiscale | 0.05 | 0.105 | 0.105 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | scan_multiscale | 0.005 | 0.023333 | 0.023333 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | mosum24 | 0.05 | 0.078333 | 0.078333 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | mosum24 | 0.005 | 0.015 | 0.015 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | mosum168 | 0.05 | 0.058333 | 0.058333 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | mosum168 | 0.005 | 0.0058333 | 0.0058333 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | ph_running | 0.05 | 0.054167 | 0.054167 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | ph_running | 0.005 | 0.0058333 | 0.0058333 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | clipped_cusum | 0.05 | 0.10083 | 0.10083 |  |  |
| b58b1aef6d0aa08f | null | stationary_block24 | clipped_cusum | 0.005 | 0.02 | 0.02 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | cusum025 | 0.05 | 0.063333 | 0.063333 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | cusum025 | 0.005 | 0.0016667 | 0.0016667 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | cusum050 | 0.05 | 0.063333 | 0.063333 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | cusum050 | 0.005 | 0.005 | 0.005 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | ewma005 | 0.05 | 0.0525 | 0.0525 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | ewma005 | 0.005 | 0.0016667 | 0.0016667 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | ewma020 | 0.05 | 0.05 | 0.05 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | ewma020 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | mean24 | 0.05 | 0.055 | 0.055 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | mean24 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | mean168 | 0.05 | 0.049167 | 0.049167 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | mean168 | 0.005 | 0.0058333 | 0.0058333 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | mean672 | 0.05 | 0.053333 | 0.053333 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | mean672 | 0.005 | 0.0075 | 0.0075 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | scan_multiscale | 0.05 | 0.05 | 0.05 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | scan_multiscale | 0.005 | 0.0041667 | 0.0041667 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | mosum24 | 0.05 | 0.055 | 0.055 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | mosum24 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | mosum168 | 0.05 | 0.055 | 0.055 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | mosum168 | 0.005 | 0.005 | 0.005 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | ph_running | 0.05 | 0.044167 | 0.044167 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | ph_running | 0.005 | 0.0025 | 0.0025 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | clipped_cusum | 0.05 | 0.054167 | 0.054167 |  |  |
| b58b1aef6d0aa08f | null | oracle_unconditional | clipped_cusum | 0.005 | 0.0016667 | 0.0016667 |  |  |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | cusum025 | 0.05 | 0 | 1 | 0.97 | 216.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | cusum025 | 0.005 | 0 | 1 | 0.9983333333333333 | 256.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | cusum050 | 0.05 | 0 | 1 | 0.915 | 244.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | cusum050 | 0.005 | 0 | 1 | 0.9833333333333333 | 314.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | ewma005 | 0.05 | 0 | 1 | 0.96 | 221.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | ewma005 | 0.005 | 0 | 1 | 0.9883333333333333 | 290.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | ewma020 | 0.05 | 0 | 1 | 0.8566666666666667 | 235.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | ewma020 | 0.005 | 0 | 0.955 | 0.9133333333333333 | 349.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | mean24 | 0.05 | 0 | 1 | 0.965 | 251.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | mean24 | 0.005 | 0 | 0.99833 | 0.99 | 345.5 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | mean168 | 0.05 | 0 | 1 | 0.995 | 208.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | mean168 | 0.005 | 0 | 1 | 1.0 | 250.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.9733333333333334 | 219.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.9933333333333333 | 261.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | mosum24 | 0.05 | 0 | 0.083333 | 0.07166666666666667 | 172.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | mosum24 | 0.005 | 0 | 0.01 | 0.01 | 147.5 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | mosum168 | 0.05 | 0 | 0.98833 | 0.9883333333333333 | 256.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | mosum168 | 0.005 | 0 | 0.74667 | 0.7466666666666667 | 319.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | ph_running | 0.05 | 0 | 1 | 0.9966666666666667 | 243.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | ph_running | 0.005 | 0 | 1 | 1.0 | 307.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.9816666666666667 | 222.0 |
| b58b1aef6d0aa08f | ramp | ar1_gaussian | clipped_cusum | 0.005 | 0 | 1 | 0.9983333333333333 | 261.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | cusum025 | 0.05 | 0 | 1 | 0.975 | 214.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | cusum025 | 0.005 | 0 | 1 | 0.9966666666666667 | 254.5 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | cusum050 | 0.05 | 0 | 1 | 0.9233333333333333 | 244.5 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | cusum050 | 0.005 | 0 | 1 | 0.985 | 315.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | ewma005 | 0.05 | 0 | 1 | 0.9616666666666667 | 223.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | ewma005 | 0.005 | 0 | 1 | 0.9916666666666667 | 288.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | ewma020 | 0.05 | 0 | 1 | 0.8566666666666667 | 233.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | ewma020 | 0.005 | 0 | 0.94167 | 0.9116666666666666 | 349.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | mean24 | 0.05 | 0 | 1 | 0.965 | 246.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | mean24 | 0.005 | 0 | 0.99833 | 0.9916666666666667 | 345.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | mean168 | 0.05 | 0 | 1 | 0.995 | 208.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | mean168 | 0.005 | 0 | 1 | 0.9983333333333333 | 248.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.97 | 220.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | scan_multiscale | 0.005 | 0 | 1 | 0.995 | 261.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | mosum24 | 0.05 | 0 | 0.085 | 0.075 | 165.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | mosum24 | 0.005 | 0 | 0.011667 | 0.008333333333333333 | 206.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | mosum168 | 0.05 | 0 | 0.985 | 0.985 | 254.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | mosum168 | 0.005 | 0 | 0.755 | 0.755 | 329.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | ph_running | 0.05 | 0 | 1 | 0.9966666666666667 | 242.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | ph_running | 0.005 | 0 | 1 | 1.0 | 304.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.9833333333333333 | 220.0 |
| b58b1aef6d0aa08f | ramp | arp_gaussian | clipped_cusum | 0.005 | 0 | 1 | 0.9983333333333333 | 261.0 |
| b58b1aef6d0aa08f | ramp | arp_t | cusum025 | 0.05 | 0 | 1 | 0.975 | 214.0 |
| b58b1aef6d0aa08f | ramp | arp_t | cusum025 | 0.005 | 0 | 1 | 0.9983333333333333 | 254.0 |
| b58b1aef6d0aa08f | ramp | arp_t | cusum050 | 0.05 | 0 | 1 | 0.9266666666666666 | 252.0 |
| b58b1aef6d0aa08f | ramp | arp_t | cusum050 | 0.005 | 0 | 1 | 0.985 | 319.0 |
| b58b1aef6d0aa08f | ramp | arp_t | ewma005 | 0.05 | 0 | 1 | 0.9616666666666667 | 223.0 |
| b58b1aef6d0aa08f | ramp | arp_t | ewma005 | 0.005 | 0 | 1 | 0.99 | 292.0 |
| b58b1aef6d0aa08f | ramp | arp_t | ewma020 | 0.05 | 0 | 0.99667 | 0.9016666666666666 | 272.0 |
| b58b1aef6d0aa08f | ramp | arp_t | ewma020 | 0.005 | 0 | 0.82667 | 0.8066666666666666 | 390.5 |
| b58b1aef6d0aa08f | ramp | arp_t | mean24 | 0.05 | 0 | 1 | 0.9716666666666667 | 251.0 |
| b58b1aef6d0aa08f | ramp | arp_t | mean24 | 0.005 | 0 | 0.99833 | 0.99 | 349.5 |
| b58b1aef6d0aa08f | ramp | arp_t | mean168 | 0.05 | 0 | 1 | 0.9933333333333333 | 208.0 |
| b58b1aef6d0aa08f | ramp | arp_t | mean168 | 0.005 | 0 | 1 | 0.9983333333333333 | 248.0 |
| b58b1aef6d0aa08f | ramp | arp_t | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | ramp | arp_t | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | ramp | arp_t | scan_multiscale | 0.05 | 0 | 1 | 0.975 | 220.0 |
| b58b1aef6d0aa08f | ramp | arp_t | scan_multiscale | 0.005 | 0 | 1 | 0.995 | 262.0 |
| b58b1aef6d0aa08f | ramp | arp_t | mosum24 | 0.05 | 0 | 0.09 | 0.07666666666666666 | 161.0 |
| b58b1aef6d0aa08f | ramp | arp_t | mosum24 | 0.005 | 0 | 0.01 | 0.008333333333333333 | 206.0 |
| b58b1aef6d0aa08f | ramp | arp_t | mosum168 | 0.05 | 0 | 0.99167 | 0.9916666666666667 | 253.0 |
| b58b1aef6d0aa08f | ramp | arp_t | mosum168 | 0.005 | 0 | 0.75833 | 0.7583333333333333 | 322.0 |
| b58b1aef6d0aa08f | ramp | arp_t | ph_running | 0.05 | 0 | 1 | 0.9966666666666667 | 241.5 |
| b58b1aef6d0aa08f | ramp | arp_t | ph_running | 0.005 | 0 | 1 | 1.0 | 306.0 |
| b58b1aef6d0aa08f | ramp | arp_t | clipped_cusum | 0.05 | 0 | 1 | 0.98 | 220.5 |
| b58b1aef6d0aa08f | ramp | arp_t | clipped_cusum | 0.005 | 0 | 1 | 0.9983333333333333 | 259.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | cusum025 | 0.05 | 0 | 1 | 0.9833333333333333 | 229.5 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | cusum025 | 0.005 | 0 | 1 | 0.9966666666666667 | 267.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | cusum050 | 0.05 | 0 | 1 | 0.9633333333333334 | 294.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | cusum050 | 0.005 | 0 | 1 | 0.9916666666666667 | 340.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | ewma005 | 0.05 | 0 | 1 | 0.9816666666666667 | 257.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | ewma005 | 0.005 | 0 | 0.99167 | 0.9866666666666667 | 330.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | ewma020 | 0.05 | 0 | 0.85167 | 0.8033333333333333 | 351.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | ewma020 | 0.005 | 0 | 0.66333 | 0.6483333333333333 | 411.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | mean24 | 0.05 | 0 | 0.99833 | 0.9766666666666667 | 289.5 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | mean24 | 0.005 | 0 | 0.94333 | 0.9366666666666666 | 375.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | mean168 | 0.05 | 0 | 1 | 0.9933333333333333 | 211.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | mean168 | 0.005 | 0 | 1 | 0.9983333333333333 | 254.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | scan_multiscale | 0.05 | 0 | 1 | 0.98 | 236.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | scan_multiscale | 0.005 | 0 | 1 | 0.9966666666666667 | 281.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | mosum24 | 0.05 | 0 | 0.10167 | 0.085 | 172.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | mosum24 | 0.005 | 0 | 0.011667 | 0.01 | 232.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | mosum168 | 0.05 | 0 | 0.99333 | 0.9933333333333333 | 253.5 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | mosum168 | 0.005 | 0 | 0.78 | 0.78 | 315.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | ph_running | 0.05 | 0 | 1 | 0.9966666666666667 | 237.5 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | ph_running | 0.005 | 0 | 1 | 1.0 | 297.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | clipped_cusum | 0.05 | 0 | 1 | 0.9816666666666667 | 228.0 |
| b58b1aef6d0aa08f | ramp | stationary_block24 | clipped_cusum | 0.005 | 0 | 1 | 0.9983333333333333 | 266.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | cusum025 | 0.05 | 0 | 1 | 0.9916666666666667 | 232.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | cusum025 | 0.005 | 0 | 1 | 0.9983333333333333 | 275.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | cusum050 | 0.05 | 0 | 1 | 0.9866666666666667 | 318.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | cusum050 | 0.005 | 0 | 1 | 0.9983333333333333 | 362.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | ewma005 | 0.05 | 0 | 1 | 0.985 | 274.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | ewma005 | 0.005 | 0 | 1 | 0.9983333333333333 | 373.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | ewma020 | 0.05 | 0 | 0.74 | 0.7266666666666667 | 427.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | ewma020 | 0.005 | 0 | 0.17333 | 0.17333333333333334 | 467.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | mean24 | 0.05 | 0 | 1 | 0.99 | 319.5 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | mean24 | 0.005 | 0 | 0.93333 | 0.9333333333333333 | 429.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | mean168 | 0.05 | 0 | 1 | 0.995 | 213.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | mean168 | 0.005 | 0 | 1 | 0.9983333333333333 | 252.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 247.5 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | scan_multiscale | 0.005 | 0 | 1 | 0.9983333333333333 | 299.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | mosum24 | 0.05 | 0 | 0.065 | 0.055 | 172.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | mosum24 | 0.005 | 0 | 0.005 | 0.0033333333333333335 | 132.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | mosum168 | 0.05 | 0 | 0.995 | 0.995 | 250.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | mosum168 | 0.005 | 0 | 0.8 | 0.8 | 314.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | ph_running | 0.05 | 0 | 1 | 0.9983333333333333 | 241.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | ph_running | 0.005 | 0 | 1 | 1.0 | 300.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | clipped_cusum | 0.05 | 0 | 1 | 0.9916666666666667 | 232.0 |
| b58b1aef6d0aa08f | ramp | oracle_unconditional | clipped_cusum | 0.005 | 0 | 1 | 0.9983333333333333 | 275.0 |
| 292889a9b6964ff3 | null | ar1_gaussian | cusum025 | 0.05 | 0.585 | 0.585 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | cusum025 | 0.005 | 0.35917 | 0.35917 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | cusum050 | 0.05 | 0.68583 | 0.68583 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | cusum050 | 0.005 | 0.48417 | 0.48417 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | ewma005 | 0.05 | 0.66917 | 0.66917 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | ewma005 | 0.005 | 0.49 | 0.49 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | ewma020 | 0.05 | 0.81833 | 0.81833 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | ewma020 | 0.005 | 0.6325 | 0.6325 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | mean24 | 0.05 | 0.64667 | 0.64667 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | mean24 | 0.005 | 0.465 | 0.465 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | mean168 | 0.05 | 0.38583 | 0.38583 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | mean168 | 0.005 | 0.22833 | 0.22833 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | mean672 | 0.05 | 0.17083 | 0.17083 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | mean672 | 0.005 | 0.08 | 0.08 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | scan_multiscale | 0.05 | 0.6225 | 0.6225 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | scan_multiscale | 0.005 | 0.45833 | 0.45833 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | mosum24 | 0.05 | 0.3575 | 0.3575 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | mosum24 | 0.005 | 0.1725 | 0.1725 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | mosum168 | 0.05 | 0.31583 | 0.31583 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | mosum168 | 0.005 | 0.1575 | 0.1575 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | ph_running | 0.05 | 0.325 | 0.325 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | ph_running | 0.005 | 0.11583 | 0.11583 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | clipped_cusum | 0.05 | 0.51833 | 0.51833 |  |  |
| 292889a9b6964ff3 | null | ar1_gaussian | clipped_cusum | 0.005 | 0.27667 | 0.27667 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | cusum025 | 0.05 | 0.34333 | 0.34333 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | cusum025 | 0.005 | 0.16083 | 0.16083 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | cusum050 | 0.05 | 0.44333 | 0.44333 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | cusum050 | 0.005 | 0.26 | 0.26 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | ewma005 | 0.05 | 0.48167 | 0.48167 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | ewma005 | 0.005 | 0.3175 | 0.3175 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | ewma020 | 0.05 | 0.7225 | 0.7225 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | ewma020 | 0.005 | 0.5 | 0.5 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | mean24 | 0.05 | 0.45417 | 0.45417 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | mean24 | 0.005 | 0.29417 | 0.29417 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | mean168 | 0.05 | 0.24 | 0.24 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | mean168 | 0.005 | 0.11167 | 0.11167 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | mean672 | 0.05 | 0.11 | 0.11 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | mean672 | 0.005 | 0.04 | 0.04 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | scan_multiscale | 0.05 | 0.4175 | 0.4175 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | scan_multiscale | 0.005 | 0.265 | 0.265 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | mosum24 | 0.05 | 0.20167 | 0.20167 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | mosum24 | 0.005 | 0.085833 | 0.085833 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | mosum168 | 0.05 | 0.165 | 0.165 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | mosum168 | 0.005 | 0.056667 | 0.056667 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | ph_running | 0.05 | 0.15333 | 0.15333 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | ph_running | 0.005 | 0.045 | 0.045 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | clipped_cusum | 0.05 | 0.25583 | 0.25583 |  |  |
| 292889a9b6964ff3 | null | arp_gaussian | clipped_cusum | 0.005 | 0.094167 | 0.094167 |  |  |
| 292889a9b6964ff3 | null | arp_t | cusum025 | 0.05 | 0.34083 | 0.34083 |  |  |
| 292889a9b6964ff3 | null | arp_t | cusum025 | 0.005 | 0.15667 | 0.15667 |  |  |
| 292889a9b6964ff3 | null | arp_t | cusum050 | 0.05 | 0.43417 | 0.43417 |  |  |
| 292889a9b6964ff3 | null | arp_t | cusum050 | 0.005 | 0.25 | 0.25 |  |  |
| 292889a9b6964ff3 | null | arp_t | ewma005 | 0.05 | 0.47 | 0.47 |  |  |
| 292889a9b6964ff3 | null | arp_t | ewma005 | 0.005 | 0.3025 | 0.3025 |  |  |
| 292889a9b6964ff3 | null | arp_t | ewma020 | 0.05 | 0.65917 | 0.65917 |  |  |
| 292889a9b6964ff3 | null | arp_t | ewma020 | 0.005 | 0.39417 | 0.39417 |  |  |
| 292889a9b6964ff3 | null | arp_t | mean24 | 0.05 | 0.44083 | 0.44083 |  |  |
| 292889a9b6964ff3 | null | arp_t | mean24 | 0.005 | 0.27167 | 0.27167 |  |  |
| 292889a9b6964ff3 | null | arp_t | mean168 | 0.05 | 0.23833 | 0.23833 |  |  |
| 292889a9b6964ff3 | null | arp_t | mean168 | 0.005 | 0.11167 | 0.11167 |  |  |
| 292889a9b6964ff3 | null | arp_t | mean672 | 0.05 | 0.11083 | 0.11083 |  |  |
| 292889a9b6964ff3 | null | arp_t | mean672 | 0.005 | 0.0425 | 0.0425 |  |  |
| 292889a9b6964ff3 | null | arp_t | scan_multiscale | 0.05 | 0.41167 | 0.41167 |  |  |
| 292889a9b6964ff3 | null | arp_t | scan_multiscale | 0.005 | 0.25667 | 0.25667 |  |  |
| 292889a9b6964ff3 | null | arp_t | mosum24 | 0.05 | 0.1975 | 0.1975 |  |  |
| 292889a9b6964ff3 | null | arp_t | mosum24 | 0.005 | 0.080833 | 0.080833 |  |  |
| 292889a9b6964ff3 | null | arp_t | mosum168 | 0.05 | 0.16 | 0.16 |  |  |
| 292889a9b6964ff3 | null | arp_t | mosum168 | 0.005 | 0.056667 | 0.056667 |  |  |
| 292889a9b6964ff3 | null | arp_t | ph_running | 0.05 | 0.1575 | 0.1575 |  |  |
| 292889a9b6964ff3 | null | arp_t | ph_running | 0.005 | 0.039167 | 0.039167 |  |  |
| 292889a9b6964ff3 | null | arp_t | clipped_cusum | 0.05 | 0.2675 | 0.2675 |  |  |
| 292889a9b6964ff3 | null | arp_t | clipped_cusum | 0.005 | 0.095 | 0.095 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | cusum025 | 0.05 | 0.205 | 0.205 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | cusum025 | 0.005 | 0.076667 | 0.076667 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | cusum050 | 0.05 | 0.21167 | 0.21167 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | cusum050 | 0.005 | 0.11167 | 0.11167 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | ewma005 | 0.05 | 0.21083 | 0.21083 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | ewma005 | 0.005 | 0.12667 | 0.12667 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | ewma020 | 0.05 | 0.20417 | 0.20417 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | ewma020 | 0.005 | 0.1575 | 0.1575 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | mean24 | 0.05 | 0.20917 | 0.20917 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | mean24 | 0.005 | 0.12917 | 0.12917 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | mean168 | 0.05 | 0.16083 | 0.16083 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | mean168 | 0.005 | 0.0575 | 0.0575 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | mean672 | 0.05 | 0.1 | 0.1 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | mean672 | 0.005 | 0.025 | 0.025 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | scan_multiscale | 0.05 | 0.20833 | 0.20833 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | scan_multiscale | 0.005 | 0.12583 | 0.12583 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | mosum24 | 0.05 | 0.13917 | 0.13917 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | mosum24 | 0.005 | 0.07 | 0.07 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | mosum168 | 0.05 | 0.1525 | 0.1525 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | mosum168 | 0.005 | 0.046667 | 0.046667 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | ph_running | 0.05 | 0.16 | 0.16 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | ph_running | 0.005 | 0.045833 | 0.045833 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | clipped_cusum | 0.05 | 0.19417 | 0.19417 |  |  |
| 292889a9b6964ff3 | null | stationary_block24 | clipped_cusum | 0.005 | 0.066667 | 0.066667 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | cusum025 | 0.05 | 0.048333 | 0.048333 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | cusum025 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | cusum050 | 0.05 | 0.044167 | 0.044167 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | cusum050 | 0.005 | 0.00083333 | 0.00083333 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | ewma005 | 0.05 | 0.06 | 0.06 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | ewma005 | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | ewma020 | 0.05 | 0.059167 | 0.059167 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | ewma020 | 0.005 | 0.0025 | 0.0025 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | mean24 | 0.05 | 0.053333 | 0.053333 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | mean24 | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | mean168 | 0.05 | 0.049167 | 0.049167 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | mean168 | 0.005 | 0.00083333 | 0.00083333 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | mean672 | 0.05 | 0.0425 | 0.0425 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | mean672 | 0.005 | 0.0041667 | 0.0041667 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | scan_multiscale | 0.05 | 0.046667 | 0.046667 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | scan_multiscale | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | mosum24 | 0.05 | 0.054167 | 0.054167 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | mosum24 | 0.005 | 0.00083333 | 0.00083333 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | mosum168 | 0.05 | 0.0475 | 0.0475 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | mosum168 | 0.005 | 0.00083333 | 0.00083333 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | ph_running | 0.05 | 0.045833 | 0.045833 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | ph_running | 0.005 | 0.00083333 | 0.00083333 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | clipped_cusum | 0.05 | 0.046667 | 0.046667 |  |  |
| 292889a9b6964ff3 | null | oracle_unconditional | clipped_cusum | 0.005 | 0.0025 | 0.0025 |  |  |
| 292889a9b6964ff3 | ramp | ar1_gaussian | cusum025 | 0.05 | 0 | 1 | 0.83 | 243.5 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | cusum025 | 0.005 | 0 | 1 | 0.8983333333333333 | 296.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | cusum050 | 0.05 | 0 | 0.99667 | 0.74 | 246.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | cusum050 | 0.005 | 0 | 0.98 | 0.8416666666666667 | 309.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | ewma005 | 0.05 | 0 | 0.98667 | 0.7516666666666667 | 241.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | ewma005 | 0.005 | 0 | 0.94167 | 0.7933333333333333 | 298.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | ewma020 | 0.05 | 0 | 0.965 | 0.6233333333333333 | 210.5 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | ewma020 | 0.005 | 0 | 0.865 | 0.635 | 275.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | mean24 | 0.05 | 0 | 0.97333 | 0.7416666666666667 | 265.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | mean24 | 0.005 | 0 | 0.87667 | 0.7483333333333333 | 313.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | mean168 | 0.05 | 0 | 1 | 0.9333333333333333 | 252.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | mean168 | 0.005 | 0 | 1 | 0.955 | 305.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | mean672 | 0.05 | 0 | 0.99333 | 0.9933333333333333 | 491.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | mean672 | 0.005 | 0 | 0.97 | 0.97 | 491.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | scan_multiscale | 0.05 | 0 | 1 | 0.79 | 247.5 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | scan_multiscale | 0.005 | 0 | 0.99833 | 0.875 | 307.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | mosum24 | 0.05 | 0 | 0.35 | 0.2683333333333333 | 263.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | mosum24 | 0.005 | 0 | 0.18167 | 0.14166666666666666 | 289.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | mosum168 | 0.05 | 0 | 0.89667 | 0.8966666666666666 | 276.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | mosum168 | 0.005 | 0 | 0.63333 | 0.6333333333333333 | 317.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | ph_running | 0.05 | 0 | 0.99667 | 0.975 | 289.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | ph_running | 0.005 | 0 | 0.95333 | 0.95 | 360.5 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | clipped_cusum | 0.05 | 0 | 1 | 0.8616666666666667 | 250.0 |
| 292889a9b6964ff3 | ramp | ar1_gaussian | clipped_cusum | 0.005 | 0 | 1 | 0.93 | 305.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | cusum025 | 0.05 | 0 | 0.995 | 0.9 | 305.5 |
| 292889a9b6964ff3 | ramp | arp_gaussian | cusum025 | 0.005 | 0 | 0.96833 | 0.9283333333333333 | 369.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | cusum050 | 0.05 | 0 | 0.965 | 0.8333333333333334 | 320.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | cusum050 | 0.005 | 0 | 0.89667 | 0.825 | 391.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | ewma005 | 0.05 | 0 | 0.92667 | 0.7733333333333333 | 295.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | ewma005 | 0.005 | 0 | 0.75667 | 0.6683333333333333 | 348.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | ewma020 | 0.05 | 0 | 0.915 | 0.6383333333333333 | 240.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | ewma020 | 0.005 | 0 | 0.74167 | 0.5733333333333334 | 300.5 |
| 292889a9b6964ff3 | ramp | arp_gaussian | mean24 | 0.05 | 0 | 0.83667 | 0.6966666666666667 | 311.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | mean24 | 0.005 | 0 | 0.65333 | 0.5716666666666667 | 353.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | mean168 | 0.05 | 0 | 0.99 | 0.9416666666666667 | 302.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | mean168 | 0.005 | 0 | 0.94667 | 0.9316666666666666 | 372.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | mean672 | 0.05 | 0 | 0.97667 | 0.9766666666666667 | 491.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | mean672 | 0.005 | 0 | 0.87333 | 0.8733333333333333 | 491.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | scan_multiscale | 0.05 | 0 | 0.99 | 0.865 | 321.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | scan_multiscale | 0.005 | 0 | 0.94833 | 0.8783333333333333 | 380.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | mosum24 | 0.05 | 0 | 0.20333 | 0.16333333333333333 | 285.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | mosum24 | 0.005 | 0 | 0.093333 | 0.07833333333333334 | 299.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | mosum168 | 0.05 | 0 | 0.64667 | 0.6466666666666666 | 312.5 |
| 292889a9b6964ff3 | ramp | arp_gaussian | mosum168 | 0.005 | 0 | 0.31333 | 0.31333333333333335 | 352.5 |
| 292889a9b6964ff3 | ramp | arp_gaussian | ph_running | 0.05 | 0 | 0.95333 | 0.95 | 353.5 |
| 292889a9b6964ff3 | ramp | arp_gaussian | ph_running | 0.005 | 0 | 0.77 | 0.77 | 418.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | clipped_cusum | 0.05 | 0 | 0.99333 | 0.9266666666666666 | 315.0 |
| 292889a9b6964ff3 | ramp | arp_gaussian | clipped_cusum | 0.005 | 0 | 0.965 | 0.9516666666666667 | 375.0 |
| 292889a9b6964ff3 | ramp | arp_t | cusum025 | 0.05 | 0 | 0.995 | 0.9 | 306.5 |
| 292889a9b6964ff3 | ramp | arp_t | cusum025 | 0.005 | 0 | 0.95667 | 0.915 | 366.0 |
| 292889a9b6964ff3 | ramp | arp_t | cusum050 | 0.05 | 0 | 0.96333 | 0.835 | 322.0 |
| 292889a9b6964ff3 | ramp | arp_t | cusum050 | 0.005 | 0 | 0.88167 | 0.8183333333333334 | 385.0 |
| 292889a9b6964ff3 | ramp | arp_t | ewma005 | 0.05 | 0 | 0.92333 | 0.775 | 298.0 |
| 292889a9b6964ff3 | ramp | arp_t | ewma005 | 0.005 | 0 | 0.735 | 0.65 | 352.5 |
| 292889a9b6964ff3 | ramp | arp_t | ewma020 | 0.05 | 0 | 0.87333 | 0.6383333333333333 | 267.0 |
| 292889a9b6964ff3 | ramp | arp_t | ewma020 | 0.005 | 0 | 0.60667 | 0.4766666666666667 | 306.5 |
| 292889a9b6964ff3 | ramp | arp_t | mean24 | 0.05 | 0 | 0.81833 | 0.6866666666666666 | 315.5 |
| 292889a9b6964ff3 | ramp | arp_t | mean24 | 0.005 | 0 | 0.61 | 0.535 | 341.0 |
| 292889a9b6964ff3 | ramp | arp_t | mean168 | 0.05 | 0 | 0.99167 | 0.945 | 302.0 |
| 292889a9b6964ff3 | ramp | arp_t | mean168 | 0.005 | 0 | 0.935 | 0.9166666666666666 | 375.0 |
| 292889a9b6964ff3 | ramp | arp_t | mean672 | 0.05 | 0 | 0.975 | 0.975 | 491.0 |
| 292889a9b6964ff3 | ramp | arp_t | mean672 | 0.005 | 0 | 0.87 | 0.87 | 491.0 |
| 292889a9b6964ff3 | ramp | arp_t | scan_multiscale | 0.05 | 0 | 0.99 | 0.87 | 322.0 |
| 292889a9b6964ff3 | ramp | arp_t | scan_multiscale | 0.005 | 0 | 0.945 | 0.88 | 383.0 |
| 292889a9b6964ff3 | ramp | arp_t | mosum24 | 0.05 | 0 | 0.205 | 0.165 | 276.0 |
| 292889a9b6964ff3 | ramp | arp_t | mosum24 | 0.005 | 0 | 0.09 | 0.07 | 294.0 |
| 292889a9b6964ff3 | ramp | arp_t | mosum168 | 0.05 | 0 | 0.64667 | 0.6466666666666666 | 314.5 |
| 292889a9b6964ff3 | ramp | arp_t | mosum168 | 0.005 | 0 | 0.31833 | 0.31833333333333336 | 339.0 |
| 292889a9b6964ff3 | ramp | arp_t | ph_running | 0.05 | 0 | 0.94667 | 0.94 | 351.0 |
| 292889a9b6964ff3 | ramp | arp_t | ph_running | 0.005 | 0 | 0.76667 | 0.7666666666666667 | 416.5 |
| 292889a9b6964ff3 | ramp | arp_t | clipped_cusum | 0.05 | 0 | 0.995 | 0.9283333333333333 | 315.0 |
| 292889a9b6964ff3 | ramp | arp_t | clipped_cusum | 0.005 | 0 | 0.95667 | 0.9383333333333334 | 371.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | cusum025 | 0.05 | 0 | 0.98 | 0.93 | 348.5 |
| 292889a9b6964ff3 | ramp | stationary_block24 | cusum025 | 0.005 | 0 | 0.86833 | 0.8583333333333333 | 406.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | cusum050 | 0.05 | 0 | 0.85833 | 0.7966666666666666 | 396.5 |
| 292889a9b6964ff3 | ramp | stationary_block24 | cusum050 | 0.005 | 0 | 0.695 | 0.6616666666666666 | 422.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | ewma005 | 0.05 | 0 | 0.54667 | 0.4866666666666667 | 336.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | ewma005 | 0.005 | 0 | 0.40333 | 0.37333333333333335 | 357.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | ewma020 | 0.05 | 0 | 0.365 | 0.31 | 326.5 |
| 292889a9b6964ff3 | ramp | stationary_block24 | ewma020 | 0.005 | 0 | 0.28833 | 0.24666666666666667 | 329.5 |
| 292889a9b6964ff3 | ramp | stationary_block24 | mean24 | 0.05 | 0 | 0.46833 | 0.41333333333333333 | 342.5 |
| 292889a9b6964ff3 | ramp | stationary_block24 | mean24 | 0.005 | 0 | 0.33 | 0.295 | 359.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | mean168 | 0.05 | 0 | 0.95333 | 0.9233333333333333 | 341.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | mean168 | 0.005 | 0 | 0.745 | 0.735 | 401.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | mean672 | 0.05 | 0 | 0.975 | 0.975 | 491.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | mean672 | 0.005 | 0 | 0.8 | 0.8 | 491.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | scan_multiscale | 0.05 | 0 | 0.86167 | 0.8016666666666666 | 389.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | scan_multiscale | 0.005 | 0 | 0.71667 | 0.6816666666666666 | 410.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | mosum24 | 0.05 | 0 | 0.16167 | 0.13333333333333333 | 271.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | mosum24 | 0.005 | 0 | 0.08 | 0.06666666666666667 | 288.5 |
| 292889a9b6964ff3 | ramp | stationary_block24 | mosum168 | 0.05 | 0 | 0.61167 | 0.6116666666666667 | 319.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | mosum168 | 0.005 | 0 | 0.26 | 0.26 | 347.5 |
| 292889a9b6964ff3 | ramp | stationary_block24 | ph_running | 0.05 | 0 | 0.96 | 0.9566666666666667 | 351.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | ph_running | 0.005 | 0 | 0.815 | 0.815 | 413.0 |
| 292889a9b6964ff3 | ramp | stationary_block24 | clipped_cusum | 0.05 | 0 | 0.99167 | 0.94 | 329.5 |
| 292889a9b6964ff3 | ramp | stationary_block24 | clipped_cusum | 0.005 | 0 | 0.94167 | 0.9316666666666666 | 389.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | cusum025 | 0.05 | 0 | 0.93333 | 0.9266666666666666 | 417.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | cusum025 | 0.005 | 0 | 0.46833 | 0.4683333333333333 | 489.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | cusum050 | 0.05 | 0 | 0.66667 | 0.655 | 455.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | cusum050 | 0.005 | 0 | 0.18333 | 0.18333333333333332 | 494.5 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | ewma005 | 0.05 | 0 | 0.19833 | 0.18333333333333332 | 396.5 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | ewma005 | 0.005 | 0 | 0.02 | 0.02 | 409.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | ewma020 | 0.05 | 0 | 0.1 | 0.09 | 400.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | ewma020 | 0.005 | 0 | 0.01 | 0.01 | 382.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | mean24 | 0.05 | 0 | 0.14833 | 0.13833333333333334 | 396.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | mean24 | 0.005 | 0 | 0.0066667 | 0.006666666666666667 | 390.5 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | mean168 | 0.05 | 0 | 0.85667 | 0.8533333333333334 | 422.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | mean168 | 0.005 | 0 | 0.12333 | 0.12333333333333334 | 481.5 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | mean672 | 0.05 | 0 | 0.92833 | 0.9283333333333333 | 491.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | mean672 | 0.005 | 0 | 0.54833 | 0.5483333333333333 | 491.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | scan_multiscale | 0.05 | 0 | 0.585 | 0.575 | 464.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | scan_multiscale | 0.005 | 0 | 0.053333 | 0.05333333333333334 | 491.5 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | mosum24 | 0.05 | 0 | 0.061667 | 0.05333333333333334 | 301.5 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | mosum24 | 0.005 | 0 | 0.005 | 0.005 | 200.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | mosum168 | 0.05 | 0 | 0.32 | 0.32 | 364.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | mosum168 | 0.005 | 0 | 0.031667 | 0.03166666666666667 | 263.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | ph_running | 0.05 | 0 | 0.89167 | 0.8916666666666667 | 404.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | ph_running | 0.005 | 0 | 0.48833 | 0.48833333333333334 | 477.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | clipped_cusum | 0.05 | 0 | 0.975 | 0.9683333333333334 | 391.0 |
| 292889a9b6964ff3 | ramp | oracle_unconditional | clipped_cusum | 0.005 | 0 | 0.74667 | 0.7466666666666667 | 469.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | cusum025 | 0.05 | 0 | 0.985 | 0.82 | 97.5 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | cusum025 | 0.005 | 0 | 0.965 | 0.89 | 141.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | cusum050 | 0.05 | 0 | 0.945 | 0.71 | 103.5 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | cusum050 | 0.005 | 0 | 0.85167 | 0.7166666666666667 | 135.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | ewma005 | 0.05 | 0 | 0.96167 | 0.7283333333333334 | 102.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | ewma005 | 0.005 | 0 | 0.865 | 0.725 | 138.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | ewma020 | 0.05 | 0 | 0.95833 | 0.6166666666666667 | 113.5 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | ewma020 | 0.005 | 0 | 0.83167 | 0.62 | 160.5 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | mean24 | 0.05 | 0 | 0.92333 | 0.7116666666666667 | 120.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | mean24 | 0.005 | 0 | 0.795 | 0.66 | 162.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | mean168 | 0.05 | 0 | 0.99167 | 0.9333333333333333 | 117.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | mean168 | 0.005 | 0 | 0.935 | 0.91 | 144.5 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | mean672 | 0.05 | 0 | 0.99833 | 0.9983333333333333 | 491.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | mean672 | 0.005 | 0 | 0.96667 | 0.9666666666666667 | 491.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | scan_multiscale | 0.05 | 0 | 0.98667 | 0.79 | 105.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | scan_multiscale | 0.005 | 0 | 0.965 | 0.84 | 155.5 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | mosum24 | 0.05 | 0 | 0.38 | 0.2916666666666667 | 147.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | mosum24 | 0.005 | 0 | 0.18333 | 0.145 | 206.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | mosum168 | 0.05 | 0 | 0.77167 | 0.7716666666666666 | 155.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | mosum168 | 0.005 | 0 | 0.53833 | 0.5383333333333333 | 155.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | ph_running | 0.05 | 0 | 0.90667 | 0.8966666666666666 | 142.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | ph_running | 0.005 | 0 | 0.74833 | 0.7466666666666667 | 226.5 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | clipped_cusum | 0.05 | 0 | 0.985 | 0.8633333333333333 | 101.0 |
| 292889a9b6964ff3 | step_mid | ar1_gaussian | clipped_cusum | 0.005 | 0 | 0.96 | 0.9083333333333333 | 144.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | cusum025 | 0.05 | 0 | 0.94833 | 0.87 | 146.5 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | cusum025 | 0.005 | 0 | 0.84333 | 0.8216666666666667 | 199.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | cusum050 | 0.05 | 0 | 0.82167 | 0.685 | 141.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | cusum050 | 0.005 | 0 | 0.67833 | 0.6166666666666667 | 182.5 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | ewma005 | 0.05 | 0 | 0.84 | 0.7066666666666667 | 132.5 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | ewma005 | 0.005 | 0 | 0.66167 | 0.57 | 163.5 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | ewma020 | 0.05 | 0 | 0.88167 | 0.62 | 141.5 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | ewma020 | 0.005 | 0 | 0.73 | 0.5666666666666667 | 169.5 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | mean24 | 0.05 | 0 | 0.755 | 0.6266666666666667 | 155.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | mean24 | 0.005 | 0 | 0.58 | 0.505 | 167.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | mean168 | 0.05 | 0 | 0.91167 | 0.8816666666666667 | 142.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | mean168 | 0.005 | 0 | 0.73167 | 0.7166666666666667 | 165.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | mean672 | 0.05 | 0 | 0.97833 | 0.9783333333333334 | 491.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | mean672 | 0.005 | 0 | 0.84833 | 0.8483333333333334 | 491.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | scan_multiscale | 0.05 | 0 | 0.935 | 0.8133333333333334 | 160.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | scan_multiscale | 0.005 | 0 | 0.80167 | 0.74 | 214.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | mosum24 | 0.05 | 0 | 0.22 | 0.17666666666666667 | 204.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | mosum24 | 0.005 | 0 | 0.088333 | 0.07333333333333333 | 222.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | mosum168 | 0.05 | 0 | 0.53167 | 0.5316666666666666 | 155.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | mosum168 | 0.005 | 0 | 0.25333 | 0.25333333333333335 | 155.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | ph_running | 0.05 | 0 | 0.75833 | 0.7566666666666667 | 211.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | ph_running | 0.005 | 0 | 0.46 | 0.46 | 307.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | clipped_cusum | 0.05 | 0 | 0.94167 | 0.895 | 153.0 |
| 292889a9b6964ff3 | step_mid | arp_gaussian | clipped_cusum | 0.005 | 0 | 0.82333 | 0.8133333333333334 | 222.0 |
| 292889a9b6964ff3 | step_mid | arp_t | cusum025 | 0.05 | 0 | 0.95167 | 0.8733333333333333 | 150.0 |
| 292889a9b6964ff3 | step_mid | arp_t | cusum025 | 0.005 | 0 | 0.84667 | 0.8283333333333334 | 202.0 |
| 292889a9b6964ff3 | step_mid | arp_t | cusum050 | 0.05 | 0 | 0.825 | 0.6916666666666667 | 144.0 |
| 292889a9b6964ff3 | step_mid | arp_t | cusum050 | 0.005 | 0 | 0.685 | 0.635 | 180.0 |
| 292889a9b6964ff3 | step_mid | arp_t | ewma005 | 0.05 | 0 | 0.84 | 0.705 | 137.0 |
| 292889a9b6964ff3 | step_mid | arp_t | ewma005 | 0.005 | 0 | 0.64 | 0.565 | 160.0 |
| 292889a9b6964ff3 | step_mid | arp_t | ewma020 | 0.05 | 0 | 0.84167 | 0.6116666666666667 | 152.0 |
| 292889a9b6964ff3 | step_mid | arp_t | ewma020 | 0.005 | 0 | 0.61167 | 0.49166666666666664 | 188.0 |
| 292889a9b6964ff3 | step_mid | arp_t | mean24 | 0.05 | 0 | 0.74333 | 0.6166666666666667 | 158.0 |
| 292889a9b6964ff3 | step_mid | arp_t | mean24 | 0.005 | 0 | 0.52833 | 0.4666666666666667 | 163.0 |
| 292889a9b6964ff3 | step_mid | arp_t | mean168 | 0.05 | 0 | 0.91 | 0.8816666666666667 | 145.0 |
| 292889a9b6964ff3 | step_mid | arp_t | mean168 | 0.005 | 0 | 0.715 | 0.7033333333333334 | 162.5 |
| 292889a9b6964ff3 | step_mid | arp_t | mean672 | 0.05 | 0 | 0.97667 | 0.9766666666666667 | 491.0 |
| 292889a9b6964ff3 | step_mid | arp_t | mean672 | 0.005 | 0 | 0.85333 | 0.8533333333333334 | 491.0 |
| 292889a9b6964ff3 | step_mid | arp_t | scan_multiscale | 0.05 | 0 | 0.93 | 0.8133333333333334 | 160.5 |
| 292889a9b6964ff3 | step_mid | arp_t | scan_multiscale | 0.005 | 0 | 0.805 | 0.75 | 215.5 |
| 292889a9b6964ff3 | step_mid | arp_t | mosum24 | 0.05 | 0 | 0.21833 | 0.17666666666666667 | 185.0 |
| 292889a9b6964ff3 | step_mid | arp_t | mosum24 | 0.005 | 0 | 0.078333 | 0.06333333333333334 | 222.0 |
| 292889a9b6964ff3 | step_mid | arp_t | mosum168 | 0.05 | 0 | 0.53833 | 0.5383333333333333 | 155.0 |
| 292889a9b6964ff3 | step_mid | arp_t | mosum168 | 0.005 | 0 | 0.24833 | 0.24833333333333332 | 156.0 |
| 292889a9b6964ff3 | step_mid | arp_t | ph_running | 0.05 | 0 | 0.76333 | 0.7616666666666667 | 211.0 |
| 292889a9b6964ff3 | step_mid | arp_t | ph_running | 0.005 | 0 | 0.45333 | 0.4533333333333333 | 315.0 |
| 292889a9b6964ff3 | step_mid | arp_t | clipped_cusum | 0.05 | 0 | 0.94833 | 0.8966666666666666 | 151.5 |
| 292889a9b6964ff3 | step_mid | arp_t | clipped_cusum | 0.005 | 0 | 0.84 | 0.8266666666666667 | 223.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | cusum025 | 0.05 | 0 | 0.88167 | 0.8466666666666667 | 179.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | cusum025 | 0.005 | 0 | 0.72667 | 0.7183333333333334 | 258.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | cusum050 | 0.05 | 0 | 0.64833 | 0.6066666666666667 | 197.5 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | cusum050 | 0.005 | 0 | 0.48333 | 0.465 | 207.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | ewma005 | 0.05 | 0 | 0.51167 | 0.4583333333333333 | 175.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | ewma005 | 0.005 | 0 | 0.33833 | 0.305 | 202.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | ewma020 | 0.05 | 0 | 0.36167 | 0.3016666666666667 | 198.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | ewma020 | 0.005 | 0 | 0.28 | 0.24 | 223.5 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | mean24 | 0.05 | 0 | 0.45 | 0.3933333333333333 | 178.5 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | mean24 | 0.005 | 0 | 0.28 | 0.25333333333333335 | 213.5 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | mean168 | 0.05 | 0 | 0.80833 | 0.7933333333333333 | 154.5 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | mean168 | 0.005 | 0 | 0.53 | 0.5233333333333333 | 191.5 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | mean672 | 0.05 | 0 | 0.96667 | 0.9666666666666667 | 491.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | mean672 | 0.005 | 0 | 0.76667 | 0.7666666666666667 | 491.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | scan_multiscale | 0.05 | 0 | 0.72833 | 0.6783333333333333 | 206.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | scan_multiscale | 0.005 | 0 | 0.58167 | 0.5616666666666666 | 272.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | mosum24 | 0.05 | 0 | 0.14833 | 0.11666666666666667 | 179.5 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | mosum24 | 0.005 | 0 | 0.068333 | 0.055 | 185.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | mosum168 | 0.05 | 0 | 0.50833 | 0.5083333333333333 | 155.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | mosum168 | 0.005 | 0 | 0.21833 | 0.21833333333333332 | 155.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | ph_running | 0.05 | 0 | 0.765 | 0.7633333333333333 | 203.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | ph_running | 0.005 | 0 | 0.51833 | 0.5183333333333333 | 308.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | clipped_cusum | 0.05 | 0 | 0.925 | 0.8916666666666667 | 170.0 |
| 292889a9b6964ff3 | step_mid | stationary_block24 | clipped_cusum | 0.005 | 0 | 0.79333 | 0.785 | 240.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | cusum025 | 0.05 | 0 | 0.78167 | 0.7783333333333333 | 273.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | cusum025 | 0.005 | 0 | 0.35833 | 0.35833333333333334 | 410.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | cusum050 | 0.05 | 0 | 0.39167 | 0.3883333333333333 | 274.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | cusum050 | 0.005 | 0 | 0.10167 | 0.10166666666666667 | 397.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | ewma005 | 0.05 | 0 | 0.15 | 0.14666666666666667 | 264.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | ewma005 | 0.005 | 0 | 0.015 | 0.015 | 329.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | ewma020 | 0.05 | 0 | 0.086667 | 0.08 | 220.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | ewma020 | 0.005 | 0 | 0.01 | 0.01 | 354.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | mean24 | 0.05 | 0 | 0.125 | 0.12 | 290.5 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | mean24 | 0.005 | 0 | 0.0083333 | 0.008333333333333333 | 273.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | mean168 | 0.05 | 0 | 0.56167 | 0.56 | 218.5 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | mean168 | 0.005 | 0 | 0.063333 | 0.06333333333333334 | 271.5 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | mean672 | 0.05 | 0 | 0.93167 | 0.9316666666666666 | 491.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | mean672 | 0.005 | 0 | 0.54667 | 0.5466666666666666 | 491.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | scan_multiscale | 0.05 | 0 | 0.40167 | 0.3983333333333333 | 330.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | scan_multiscale | 0.005 | 0 | 0.038333 | 0.03833333333333333 | 356.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | mosum24 | 0.05 | 0 | 0.051667 | 0.043333333333333335 | 224.5 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | mosum24 | 0.005 | 0 | 0.0033333 | 0.0033333333333333335 | 236.5 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | mosum168 | 0.05 | 0 | 0.25167 | 0.25166666666666665 | 155.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | mosum168 | 0.005 | 0 | 0.031667 | 0.03166666666666667 | 160.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | ph_running | 0.05 | 0 | 0.62333 | 0.6233333333333333 | 282.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | ph_running | 0.005 | 0 | 0.14167 | 0.14166666666666666 | 426.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | clipped_cusum | 0.05 | 0 | 0.83667 | 0.835 | 244.0 |
| 292889a9b6964ff3 | step_mid | oracle_unconditional | clipped_cusum | 0.005 | 0 | 0.53667 | 0.5366666666666666 | 366.5 |
