# J: broad screening (complete numerical summary)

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
| e87fa226db955da5 | null | raw | cusum025 | 0.05 | 0.060667 | 0.060667 |  |  |
| e87fa226db955da5 | null | raw | cusum025 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| e87fa226db955da5 | null | raw | cusum050 | 0.05 | 0.061 | 0.061 |  |  |
| e87fa226db955da5 | null | raw | cusum050 | 0.005 | 0.005 | 0.005 |  |  |
| e87fa226db955da5 | null | raw | ewma005 | 0.05 | 0.048333 | 0.048333 |  |  |
| e87fa226db955da5 | null | raw | ewma005 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| e87fa226db955da5 | null | raw | ewma020 | 0.05 | 0.064667 | 0.064667 |  |  |
| e87fa226db955da5 | null | raw | ewma020 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| e87fa226db955da5 | null | raw | mean24 | 0.05 | 0.057333 | 0.057333 |  |  |
| e87fa226db955da5 | null | raw | mean24 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| e87fa226db955da5 | null | raw | mean168 | 0.05 | 0.057667 | 0.057667 |  |  |
| e87fa226db955da5 | null | raw | mean168 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| e87fa226db955da5 | null | raw | mean672 | 0.05 | 0.064 | 0.064 |  |  |
| e87fa226db955da5 | null | raw | mean672 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| e87fa226db955da5 | null | raw | scan_multiscale | 0.05 | 0.056333 | 0.056333 |  |  |
| e87fa226db955da5 | null | raw | scan_multiscale | 0.005 | 0.0066667 | 0.0066667 |  |  |
| e87fa226db955da5 | null | raw | mosum24 | 0.05 | 0.049333 | 0.049333 |  |  |
| e87fa226db955da5 | null | raw | mosum24 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| e87fa226db955da5 | null | raw | mosum168 | 0.05 | 0.038667 | 0.038667 |  |  |
| e87fa226db955da5 | null | raw | mosum168 | 0.005 | 0.006 | 0.006 |  |  |
| e87fa226db955da5 | null | raw | ph_running | 0.05 | 0.058333 | 0.058333 |  |  |
| e87fa226db955da5 | null | raw | ph_running | 0.005 | 0.004 | 0.004 |  |  |
| e87fa226db955da5 | null | raw | clipped_cusum | 0.05 | 0.061333 | 0.061333 |  |  |
| e87fa226db955da5 | null | raw | clipped_cusum | 0.005 | 0.0063333 | 0.0063333 |  |  |
| e87fa226db955da5 | null | hour | cusum025 | 0.05 | 0.062667 | 0.062667 |  |  |
| e87fa226db955da5 | null | hour | cusum025 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| e87fa226db955da5 | null | hour | cusum050 | 0.05 | 0.06 | 0.06 |  |  |
| e87fa226db955da5 | null | hour | cusum050 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| e87fa226db955da5 | null | hour | ewma005 | 0.05 | 0.047667 | 0.047667 |  |  |
| e87fa226db955da5 | null | hour | ewma005 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| e87fa226db955da5 | null | hour | ewma020 | 0.05 | 0.062667 | 0.062667 |  |  |
| e87fa226db955da5 | null | hour | ewma020 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| e87fa226db955da5 | null | hour | mean24 | 0.05 | 0.057333 | 0.057333 |  |  |
| e87fa226db955da5 | null | hour | mean24 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| e87fa226db955da5 | null | hour | mean168 | 0.05 | 0.058333 | 0.058333 |  |  |
| e87fa226db955da5 | null | hour | mean168 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| e87fa226db955da5 | null | hour | mean672 | 0.05 | 0.064 | 0.064 |  |  |
| e87fa226db955da5 | null | hour | mean672 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| e87fa226db955da5 | null | hour | scan_multiscale | 0.05 | 0.055667 | 0.055667 |  |  |
| e87fa226db955da5 | null | hour | scan_multiscale | 0.005 | 0.007 | 0.007 |  |  |
| e87fa226db955da5 | null | hour | mosum24 | 0.05 | 0.048667 | 0.048667 |  |  |
| e87fa226db955da5 | null | hour | mosum24 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| e87fa226db955da5 | null | hour | mosum168 | 0.05 | 0.039 | 0.039 |  |  |
| e87fa226db955da5 | null | hour | mosum168 | 0.005 | 0.006 | 0.006 |  |  |
| e87fa226db955da5 | null | hour | ph_running | 0.05 | 0.059 | 0.059 |  |  |
| e87fa226db955da5 | null | hour | ph_running | 0.005 | 0.0046667 | 0.0046667 |  |  |
| e87fa226db955da5 | null | hour | clipped_cusum | 0.05 | 0.061667 | 0.061667 |  |  |
| e87fa226db955da5 | null | hour | clipped_cusum | 0.005 | 0.0073333 | 0.0073333 |  |  |
| e87fa226db955da5 | null | fourier_short | cusum025 | 0.05 | 0.065667 | 0.065667 |  |  |
| e87fa226db955da5 | null | fourier_short | cusum025 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| e87fa226db955da5 | null | fourier_short | cusum050 | 0.05 | 0.059333 | 0.059333 |  |  |
| e87fa226db955da5 | null | fourier_short | cusum050 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| e87fa226db955da5 | null | fourier_short | ewma005 | 0.05 | 0.059 | 0.059 |  |  |
| e87fa226db955da5 | null | fourier_short | ewma005 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| e87fa226db955da5 | null | fourier_short | ewma020 | 0.05 | 0.061333 | 0.061333 |  |  |
| e87fa226db955da5 | null | fourier_short | ewma020 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| e87fa226db955da5 | null | fourier_short | mean24 | 0.05 | 0.055 | 0.055 |  |  |
| e87fa226db955da5 | null | fourier_short | mean24 | 0.005 | 0.007 | 0.007 |  |  |
| e87fa226db955da5 | null | fourier_short | mean168 | 0.05 | 0.059667 | 0.059667 |  |  |
| e87fa226db955da5 | null | fourier_short | mean168 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| e87fa226db955da5 | null | fourier_short | mean672 | 0.05 | 0.060333 | 0.060333 |  |  |
| e87fa226db955da5 | null | fourier_short | mean672 | 0.005 | 0.010333 | 0.010333 |  |  |
| e87fa226db955da5 | null | fourier_short | scan_multiscale | 0.05 | 0.055 | 0.055 |  |  |
| e87fa226db955da5 | null | fourier_short | scan_multiscale | 0.005 | 0.0063333 | 0.0063333 |  |  |
| e87fa226db955da5 | null | fourier_short | mosum24 | 0.05 | 0.049 | 0.049 |  |  |
| e87fa226db955da5 | null | fourier_short | mosum24 | 0.005 | 0.005 | 0.005 |  |  |
| e87fa226db955da5 | null | fourier_short | mosum168 | 0.05 | 0.037 | 0.037 |  |  |
| e87fa226db955da5 | null | fourier_short | mosum168 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| e87fa226db955da5 | null | fourier_short | ph_running | 0.05 | 0.048 | 0.048 |  |  |
| e87fa226db955da5 | null | fourier_short | ph_running | 0.005 | 0.008 | 0.008 |  |  |
| e87fa226db955da5 | null | fourier_short | clipped_cusum | 0.05 | 0.059667 | 0.059667 |  |  |
| e87fa226db955da5 | null | fourier_short | clipped_cusum | 0.005 | 0.0073333 | 0.0073333 |  |  |
| e87fa226db955da5 | null | fourier_covered | cusum025 | 0.05 | 0.065667 | 0.065667 |  |  |
| e87fa226db955da5 | null | fourier_covered | cusum025 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| e87fa226db955da5 | null | fourier_covered | cusum050 | 0.05 | 0.059333 | 0.059333 |  |  |
| e87fa226db955da5 | null | fourier_covered | cusum050 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| e87fa226db955da5 | null | fourier_covered | ewma005 | 0.05 | 0.059 | 0.059 |  |  |
| e87fa226db955da5 | null | fourier_covered | ewma005 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| e87fa226db955da5 | null | fourier_covered | ewma020 | 0.05 | 0.061333 | 0.061333 |  |  |
| e87fa226db955da5 | null | fourier_covered | ewma020 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| e87fa226db955da5 | null | fourier_covered | mean24 | 0.05 | 0.055 | 0.055 |  |  |
| e87fa226db955da5 | null | fourier_covered | mean24 | 0.005 | 0.007 | 0.007 |  |  |
| e87fa226db955da5 | null | fourier_covered | mean168 | 0.05 | 0.059667 | 0.059667 |  |  |
| e87fa226db955da5 | null | fourier_covered | mean168 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| e87fa226db955da5 | null | fourier_covered | mean672 | 0.05 | 0.060333 | 0.060333 |  |  |
| e87fa226db955da5 | null | fourier_covered | mean672 | 0.005 | 0.010333 | 0.010333 |  |  |
| e87fa226db955da5 | null | fourier_covered | scan_multiscale | 0.05 | 0.055 | 0.055 |  |  |
| e87fa226db955da5 | null | fourier_covered | scan_multiscale | 0.005 | 0.0063333 | 0.0063333 |  |  |
| e87fa226db955da5 | null | fourier_covered | mosum24 | 0.05 | 0.049 | 0.049 |  |  |
| e87fa226db955da5 | null | fourier_covered | mosum24 | 0.005 | 0.005 | 0.005 |  |  |
| e87fa226db955da5 | null | fourier_covered | mosum168 | 0.05 | 0.037 | 0.037 |  |  |
| e87fa226db955da5 | null | fourier_covered | mosum168 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| e87fa226db955da5 | null | fourier_covered | ph_running | 0.05 | 0.048 | 0.048 |  |  |
| e87fa226db955da5 | null | fourier_covered | ph_running | 0.005 | 0.008 | 0.008 |  |  |
| e87fa226db955da5 | null | fourier_covered | clipped_cusum | 0.05 | 0.059667 | 0.059667 |  |  |
| e87fa226db955da5 | null | fourier_covered | clipped_cusum | 0.005 | 0.0073333 | 0.0073333 |  |  |
| e87fa226db955da5 | null | context | cusum025 | 0.05 | 0.066667 | 0.066667 |  |  |
| e87fa226db955da5 | null | context | cusum025 | 0.005 | 0.005 | 0.005 |  |  |
| e87fa226db955da5 | null | context | cusum050 | 0.05 | 0.059 | 0.059 |  |  |
| e87fa226db955da5 | null | context | cusum050 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| e87fa226db955da5 | null | context | ewma005 | 0.05 | 0.057 | 0.057 |  |  |
| e87fa226db955da5 | null | context | ewma005 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| e87fa226db955da5 | null | context | ewma020 | 0.05 | 0.060667 | 0.060667 |  |  |
| e87fa226db955da5 | null | context | ewma020 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| e87fa226db955da5 | null | context | mean24 | 0.05 | 0.054333 | 0.054333 |  |  |
| e87fa226db955da5 | null | context | mean24 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| e87fa226db955da5 | null | context | mean168 | 0.05 | 0.055333 | 0.055333 |  |  |
| e87fa226db955da5 | null | context | mean168 | 0.005 | 0.008 | 0.008 |  |  |
| e87fa226db955da5 | null | context | mean672 | 0.05 | 0.066 | 0.066 |  |  |
| e87fa226db955da5 | null | context | mean672 | 0.005 | 0.009 | 0.009 |  |  |
| e87fa226db955da5 | null | context | scan_multiscale | 0.05 | 0.055667 | 0.055667 |  |  |
| e87fa226db955da5 | null | context | scan_multiscale | 0.005 | 0.007 | 0.007 |  |  |
| e87fa226db955da5 | null | context | mosum24 | 0.05 | 0.049667 | 0.049667 |  |  |
| e87fa226db955da5 | null | context | mosum24 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| e87fa226db955da5 | null | context | mosum168 | 0.05 | 0.043333 | 0.043333 |  |  |
| e87fa226db955da5 | null | context | mosum168 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| e87fa226db955da5 | null | context | ph_running | 0.05 | 0.045667 | 0.045667 |  |  |
| e87fa226db955da5 | null | context | ph_running | 0.005 | 0.006 | 0.006 |  |  |
| e87fa226db955da5 | null | context | clipped_cusum | 0.05 | 0.058667 | 0.058667 |  |  |
| e87fa226db955da5 | null | context | clipped_cusum | 0.005 | 0.0053333 | 0.0053333 |  |  |
| e87fa226db955da5 | null | oracle_profile | cusum025 | 0.05 | 0.063667 | 0.063667 |  |  |
| e87fa226db955da5 | null | oracle_profile | cusum025 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| e87fa226db955da5 | null | oracle_profile | cusum050 | 0.05 | 0.061333 | 0.061333 |  |  |
| e87fa226db955da5 | null | oracle_profile | cusum050 | 0.005 | 0.007 | 0.007 |  |  |
| e87fa226db955da5 | null | oracle_profile | ewma005 | 0.05 | 0.063667 | 0.063667 |  |  |
| e87fa226db955da5 | null | oracle_profile | ewma005 | 0.005 | 0.0083333 | 0.0083333 |  |  |
| e87fa226db955da5 | null | oracle_profile | ewma020 | 0.05 | 0.060667 | 0.060667 |  |  |
| e87fa226db955da5 | null | oracle_profile | ewma020 | 0.005 | 0.0083333 | 0.0083333 |  |  |
| e87fa226db955da5 | null | oracle_profile | mean24 | 0.05 | 0.053 | 0.053 |  |  |
| e87fa226db955da5 | null | oracle_profile | mean24 | 0.005 | 0.007 | 0.007 |  |  |
| e87fa226db955da5 | null | oracle_profile | mean168 | 0.05 | 0.054333 | 0.054333 |  |  |
| e87fa226db955da5 | null | oracle_profile | mean168 | 0.005 | 0.008 | 0.008 |  |  |
| e87fa226db955da5 | null | oracle_profile | mean672 | 0.05 | 0.065667 | 0.065667 |  |  |
| e87fa226db955da5 | null | oracle_profile | mean672 | 0.005 | 0.009 | 0.009 |  |  |
| e87fa226db955da5 | null | oracle_profile | scan_multiscale | 0.05 | 0.056667 | 0.056667 |  |  |
| e87fa226db955da5 | null | oracle_profile | scan_multiscale | 0.005 | 0.0073333 | 0.0073333 |  |  |
| e87fa226db955da5 | null | oracle_profile | mosum24 | 0.05 | 0.050667 | 0.050667 |  |  |
| e87fa226db955da5 | null | oracle_profile | mosum24 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| e87fa226db955da5 | null | oracle_profile | mosum168 | 0.05 | 0.043333 | 0.043333 |  |  |
| e87fa226db955da5 | null | oracle_profile | mosum168 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| e87fa226db955da5 | null | oracle_profile | ph_running | 0.05 | 0.047 | 0.047 |  |  |
| e87fa226db955da5 | null | oracle_profile | ph_running | 0.005 | 0.0063333 | 0.0063333 |  |  |
| e87fa226db955da5 | null | oracle_profile | clipped_cusum | 0.05 | 0.06 | 0.06 |  |  |
| e87fa226db955da5 | null | oracle_profile | clipped_cusum | 0.005 | 0.008 | 0.008 |  |  |
| e87fa226db955da5 | ramp | raw | cusum025 | 0.05 | 0 | 1 | 0.9925 | 235.0 |
| e87fa226db955da5 | ramp | raw | cusum025 | 0.005 | 0 | 1 | 1.0 | 271.0 |
| e87fa226db955da5 | ramp | raw | cusum050 | 0.05 | 0 | 1 | 0.9875 | 243.0 |
| e87fa226db955da5 | ramp | raw | cusum050 | 0.005 | 0 | 1 | 1.0 | 295.0 |
| e87fa226db955da5 | ramp | raw | ewma005 | 0.05 | 0 | 1 | 0.99125 | 271.0 |
| e87fa226db955da5 | ramp | raw | ewma005 | 0.005 | 0 | 0.99625 | 0.99625 | 357.0 |
| e87fa226db955da5 | ramp | raw | ewma020 | 0.05 | 0 | 0.8575 | 0.8475 | 387.0 |
| e87fa226db955da5 | ramp | raw | ewma020 | 0.005 | 0 | 0.40375 | 0.40375 | 456.0 |
| e87fa226db955da5 | ramp | raw | mean24 | 0.05 | 0 | 0.99875 | 0.99125 | 298.0 |
| e87fa226db955da5 | ramp | raw | mean24 | 0.005 | 0 | 0.9475 | 0.94625 | 387.0 |
| e87fa226db955da5 | ramp | raw | mean168 | 0.05 | 0 | 1 | 0.9975 | 194.0 |
| e87fa226db955da5 | ramp | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 232.0 |
| e87fa226db955da5 | ramp | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | ramp | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | ramp | raw | scan_multiscale | 0.05 | 0 | 1 | 0.9925 | 240.0 |
| e87fa226db955da5 | ramp | raw | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 288.0 |
| e87fa226db955da5 | ramp | raw | mosum24 | 0.05 | 0 | 0.07 | 0.06125 | 276.0 |
| e87fa226db955da5 | ramp | raw | mosum24 | 0.005 | 0 | 0.00625 | 0.00625 | 397.0 |
| e87fa226db955da5 | ramp | raw | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 228.0 |
| e87fa226db955da5 | ramp | raw | mosum168 | 0.005 | 0 | 0.975 | 0.975 | 278.0 |
| e87fa226db955da5 | ramp | raw | ph_running | 0.05 | 0 | 1 | 1.0 | 330.0 |
| e87fa226db955da5 | ramp | raw | ph_running | 0.005 | 0 | 0.99625 | 0.99625 | 389.0 |
| e87fa226db955da5 | ramp | raw | clipped_cusum | 0.05 | 0 | 1 | 0.99375 | 234.0 |
| e87fa226db955da5 | ramp | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 272.0 |
| e87fa226db955da5 | ramp | hour | cusum025 | 0.05 | 0 | 1 | 0.99125 | 235.0 |
| e87fa226db955da5 | ramp | hour | cusum025 | 0.005 | 0 | 1 | 1.0 | 271.0 |
| e87fa226db955da5 | ramp | hour | cusum050 | 0.05 | 0 | 1 | 0.9875 | 243.0 |
| e87fa226db955da5 | ramp | hour | cusum050 | 0.005 | 0 | 1 | 1.0 | 294.0 |
| e87fa226db955da5 | ramp | hour | ewma005 | 0.05 | 0 | 1 | 0.99125 | 271.0 |
| e87fa226db955da5 | ramp | hour | ewma005 | 0.005 | 0 | 0.99375 | 0.99375 | 355.0 |
| e87fa226db955da5 | ramp | hour | ewma020 | 0.05 | 0 | 0.85375 | 0.84375 | 387.0 |
| e87fa226db955da5 | ramp | hour | ewma020 | 0.005 | 0 | 0.42625 | 0.425 | 453.0 |
| e87fa226db955da5 | ramp | hour | mean24 | 0.05 | 0 | 0.99875 | 0.99125 | 298.0 |
| e87fa226db955da5 | ramp | hour | mean24 | 0.005 | 0 | 0.94625 | 0.945 | 388.0 |
| e87fa226db955da5 | ramp | hour | mean168 | 0.05 | 0 | 1 | 0.9975 | 194.0 |
| e87fa226db955da5 | ramp | hour | mean168 | 0.005 | 0 | 1 | 1.0 | 232.0 |
| e87fa226db955da5 | ramp | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | ramp | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | ramp | hour | scan_multiscale | 0.05 | 0 | 1 | 0.9925 | 241.0 |
| e87fa226db955da5 | ramp | hour | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 287.5 |
| e87fa226db955da5 | ramp | hour | mosum24 | 0.05 | 0 | 0.06875 | 0.06 | 271.5 |
| e87fa226db955da5 | ramp | hour | mosum24 | 0.005 | 0 | 0.0075 | 0.0075 | 320.0 |
| e87fa226db955da5 | ramp | hour | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 228.0 |
| e87fa226db955da5 | ramp | hour | mosum168 | 0.005 | 0 | 0.975 | 0.975 | 278.0 |
| e87fa226db955da5 | ramp | hour | ph_running | 0.05 | 0 | 1 | 1.0 | 330.0 |
| e87fa226db955da5 | ramp | hour | ph_running | 0.005 | 0 | 0.99625 | 0.99625 | 387.0 |
| e87fa226db955da5 | ramp | hour | clipped_cusum | 0.05 | 0 | 1 | 0.99375 | 234.0 |
| e87fa226db955da5 | ramp | hour | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 270.0 |
| e87fa226db955da5 | ramp | fourier_short | cusum025 | 0.05 | 0 | 1 | 0.99375 | 204.0 |
| e87fa226db955da5 | ramp | fourier_short | cusum025 | 0.005 | 0 | 1 | 0.99875 | 240.0 |
| e87fa226db955da5 | ramp | fourier_short | cusum050 | 0.05 | 0 | 1 | 0.98875 | 266.0 |
| e87fa226db955da5 | ramp | fourier_short | cusum050 | 0.005 | 0 | 1 | 1.0 | 305.0 |
| e87fa226db955da5 | ramp | fourier_short | ewma005 | 0.05 | 0 | 1 | 0.99 | 239.0 |
| e87fa226db955da5 | ramp | fourier_short | ewma005 | 0.005 | 0 | 1 | 0.99875 | 312.0 |
| e87fa226db955da5 | ramp | fourier_short | ewma020 | 0.05 | 0 | 0.9675 | 0.95125 | 386.0 |
| e87fa226db955da5 | ramp | fourier_short | ewma020 | 0.005 | 0 | 0.53875 | 0.53625 | 456.0 |
| e87fa226db955da5 | ramp | fourier_short | mean24 | 0.05 | 0 | 1 | 0.99625 | 270.0 |
| e87fa226db955da5 | ramp | fourier_short | mean24 | 0.005 | 0 | 1 | 0.99875 | 360.0 |
| e87fa226db955da5 | ramp | fourier_short | mean168 | 0.05 | 0 | 1 | 0.9975 | 193.5 |
| e87fa226db955da5 | ramp | fourier_short | mean168 | 0.005 | 0 | 1 | 1.0 | 228.0 |
| e87fa226db955da5 | ramp | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | ramp | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | ramp | fourier_short | scan_multiscale | 0.05 | 0 | 1 | 0.995 | 218.0 |
| e87fa226db955da5 | ramp | fourier_short | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 262.0 |
| e87fa226db955da5 | ramp | fourier_short | mosum24 | 0.05 | 0 | 0.075 | 0.0675 | 316.5 |
| e87fa226db955da5 | ramp | fourier_short | mosum24 | 0.005 | 0 | 0.0075 | 0.0075 | 439.0 |
| e87fa226db955da5 | ramp | fourier_short | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 228.0 |
| e87fa226db955da5 | ramp | fourier_short | mosum168 | 0.005 | 0 | 0.97375 | 0.97375 | 278.0 |
| e87fa226db955da5 | ramp | fourier_short | ph_running | 0.05 | 0 | 1 | 1.0 | 221.0 |
| e87fa226db955da5 | ramp | fourier_short | ph_running | 0.005 | 0 | 1 | 1.0 | 267.5 |
| e87fa226db955da5 | ramp | fourier_short | clipped_cusum | 0.05 | 0 | 1 | 0.9925 | 203.0 |
| e87fa226db955da5 | ramp | fourier_short | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 237.0 |
| e87fa226db955da5 | ramp | fourier_covered | cusum025 | 0.05 | 0 | 1 | 0.99375 | 204.0 |
| e87fa226db955da5 | ramp | fourier_covered | cusum025 | 0.005 | 0 | 1 | 0.99875 | 240.0 |
| e87fa226db955da5 | ramp | fourier_covered | cusum050 | 0.05 | 0 | 1 | 0.98875 | 266.0 |
| e87fa226db955da5 | ramp | fourier_covered | cusum050 | 0.005 | 0 | 1 | 1.0 | 305.0 |
| e87fa226db955da5 | ramp | fourier_covered | ewma005 | 0.05 | 0 | 1 | 0.99 | 239.0 |
| e87fa226db955da5 | ramp | fourier_covered | ewma005 | 0.005 | 0 | 1 | 0.99875 | 312.0 |
| e87fa226db955da5 | ramp | fourier_covered | ewma020 | 0.05 | 0 | 0.9675 | 0.95125 | 386.0 |
| e87fa226db955da5 | ramp | fourier_covered | ewma020 | 0.005 | 0 | 0.53875 | 0.53625 | 456.0 |
| e87fa226db955da5 | ramp | fourier_covered | mean24 | 0.05 | 0 | 1 | 0.99625 | 270.0 |
| e87fa226db955da5 | ramp | fourier_covered | mean24 | 0.005 | 0 | 1 | 0.99875 | 360.0 |
| e87fa226db955da5 | ramp | fourier_covered | mean168 | 0.05 | 0 | 1 | 0.9975 | 193.5 |
| e87fa226db955da5 | ramp | fourier_covered | mean168 | 0.005 | 0 | 1 | 1.0 | 228.0 |
| e87fa226db955da5 | ramp | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | ramp | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | ramp | fourier_covered | scan_multiscale | 0.05 | 0 | 1 | 0.995 | 218.0 |
| e87fa226db955da5 | ramp | fourier_covered | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 262.0 |
| e87fa226db955da5 | ramp | fourier_covered | mosum24 | 0.05 | 0 | 0.075 | 0.0675 | 316.5 |
| e87fa226db955da5 | ramp | fourier_covered | mosum24 | 0.005 | 0 | 0.0075 | 0.0075 | 439.0 |
| e87fa226db955da5 | ramp | fourier_covered | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 228.0 |
| e87fa226db955da5 | ramp | fourier_covered | mosum168 | 0.005 | 0 | 0.97375 | 0.97375 | 278.0 |
| e87fa226db955da5 | ramp | fourier_covered | ph_running | 0.05 | 0 | 1 | 1.0 | 221.0 |
| e87fa226db955da5 | ramp | fourier_covered | ph_running | 0.005 | 0 | 1 | 1.0 | 267.5 |
| e87fa226db955da5 | ramp | fourier_covered | clipped_cusum | 0.05 | 0 | 1 | 0.9925 | 203.0 |
| e87fa226db955da5 | ramp | fourier_covered | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 237.0 |
| e87fa226db955da5 | ramp | context | cusum025 | 0.05 | 0 | 1 | 0.9925 | 203.0 |
| e87fa226db955da5 | ramp | context | cusum025 | 0.005 | 0 | 1 | 0.99875 | 238.0 |
| e87fa226db955da5 | ramp | context | cusum050 | 0.05 | 0 | 1 | 0.985 | 268.0 |
| e87fa226db955da5 | ramp | context | cusum050 | 0.005 | 0 | 1 | 1.0 | 300.0 |
| e87fa226db955da5 | ramp | context | ewma005 | 0.05 | 0 | 1 | 0.99 | 236.0 |
| e87fa226db955da5 | ramp | context | ewma005 | 0.005 | 0 | 1 | 0.9975 | 312.0 |
| e87fa226db955da5 | ramp | context | ewma020 | 0.05 | 0 | 0.96875 | 0.95125 | 384.0 |
| e87fa226db955da5 | ramp | context | ewma020 | 0.005 | 0 | 0.55875 | 0.55625 | 454.0 |
| e87fa226db955da5 | ramp | context | mean24 | 0.05 | 0 | 1 | 0.99125 | 271.0 |
| e87fa226db955da5 | ramp | context | mean24 | 0.005 | 0 | 1 | 0.99875 | 350.0 |
| e87fa226db955da5 | ramp | context | mean168 | 0.05 | 0 | 1 | 0.9975 | 192.5 |
| e87fa226db955da5 | ramp | context | mean168 | 0.005 | 0 | 1 | 1.0 | 226.0 |
| e87fa226db955da5 | ramp | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | ramp | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | ramp | context | scan_multiscale | 0.05 | 0 | 1 | 0.9925 | 215.0 |
| e87fa226db955da5 | ramp | context | scan_multiscale | 0.005 | 0 | 1 | 0.9975 | 254.5 |
| e87fa226db955da5 | ramp | context | mosum24 | 0.05 | 0 | 0.07375 | 0.0675 | 291.5 |
| e87fa226db955da5 | ramp | context | mosum24 | 0.005 | 0 | 0.00625 | 0.00625 | 477.0 |
| e87fa226db955da5 | ramp | context | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 226.0 |
| e87fa226db955da5 | ramp | context | mosum168 | 0.005 | 0 | 0.975 | 0.975 | 278.0 |
| e87fa226db955da5 | ramp | context | ph_running | 0.05 | 0 | 1 | 1.0 | 221.0 |
| e87fa226db955da5 | ramp | context | ph_running | 0.005 | 0 | 1 | 1.0 | 267.0 |
| e87fa226db955da5 | ramp | context | clipped_cusum | 0.05 | 0 | 1 | 0.99375 | 204.0 |
| e87fa226db955da5 | ramp | context | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 236.0 |
| e87fa226db955da5 | ramp | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.9925 | 203.0 |
| e87fa226db955da5 | ramp | oracle_profile | cusum025 | 0.005 | 0 | 1 | 0.9975 | 235.5 |
| e87fa226db955da5 | ramp | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.9875 | 266.0 |
| e87fa226db955da5 | ramp | oracle_profile | cusum050 | 0.005 | 0 | 1 | 0.99875 | 299.0 |
| e87fa226db955da5 | ramp | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.9875 | 231.0 |
| e87fa226db955da5 | ramp | oracle_profile | ewma005 | 0.005 | 0 | 1 | 0.9975 | 307.0 |
| e87fa226db955da5 | ramp | oracle_profile | ewma020 | 0.05 | 0 | 0.965 | 0.9475 | 381.0 |
| e87fa226db955da5 | ramp | oracle_profile | ewma020 | 0.005 | 0 | 0.5775 | 0.575 | 450.5 |
| e87fa226db955da5 | ramp | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.99125 | 271.0 |
| e87fa226db955da5 | ramp | oracle_profile | mean24 | 0.005 | 0 | 1 | 0.99875 | 352.0 |
| e87fa226db955da5 | ramp | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.9975 | 192.0 |
| e87fa226db955da5 | ramp | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 226.0 |
| e87fa226db955da5 | ramp | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | ramp | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | ramp | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.99375 | 215.0 |
| e87fa226db955da5 | ramp | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 0.9975 | 254.0 |
| e87fa226db955da5 | ramp | oracle_profile | mosum24 | 0.05 | 0 | 0.06875 | 0.06375 | 291.0 |
| e87fa226db955da5 | ramp | oracle_profile | mosum24 | 0.005 | 0 | 0.0075 | 0.0075 | 437.0 |
| e87fa226db955da5 | ramp | oracle_profile | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 226.0 |
| e87fa226db955da5 | ramp | oracle_profile | mosum168 | 0.005 | 0 | 0.97375 | 0.97375 | 277.0 |
| e87fa226db955da5 | ramp | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 221.0 |
| e87fa226db955da5 | ramp | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 265.0 |
| e87fa226db955da5 | ramp | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.9925 | 203.0 |
| e87fa226db955da5 | ramp | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 232.0 |
| e87fa226db955da5 | step_mid | raw | cusum025 | 0.05 | 0 | 1 | 0.9925 | 86.0 |
| e87fa226db955da5 | step_mid | raw | cusum025 | 0.005 | 0 | 1 | 1.0 | 106.5 |
| e87fa226db955da5 | step_mid | raw | cusum050 | 0.05 | 0 | 1 | 0.98875 | 89.0 |
| e87fa226db955da5 | step_mid | raw | cusum050 | 0.005 | 0 | 1 | 1.0 | 114.0 |
| e87fa226db955da5 | step_mid | raw | ewma005 | 0.05 | 0 | 0.9975 | 0.99125 | 97.0 |
| e87fa226db955da5 | step_mid | raw | ewma005 | 0.005 | 0 | 0.86375 | 0.86375 | 178.0 |
| e87fa226db955da5 | step_mid | raw | ewma020 | 0.05 | 0 | 0.59875 | 0.59125 | 210.0 |
| e87fa226db955da5 | step_mid | raw | ewma020 | 0.005 | 0 | 0.14875 | 0.14875 | 240.0 |
| e87fa226db955da5 | step_mid | raw | mean24 | 0.05 | 0 | 0.96875 | 0.9525 | 117.5 |
| e87fa226db955da5 | step_mid | raw | mean24 | 0.005 | 0 | 0.61 | 0.60875 | 221.0 |
| e87fa226db955da5 | step_mid | raw | mean168 | 0.05 | 0 | 1 | 0.995 | 70.0 |
| e87fa226db955da5 | step_mid | raw | mean168 | 0.005 | 0 | 1 | 0.99875 | 93.0 |
| e87fa226db955da5 | step_mid | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | step_mid | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | step_mid | raw | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 89.0 |
| e87fa226db955da5 | step_mid | raw | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 110.0 |
| e87fa226db955da5 | step_mid | raw | mosum24 | 0.05 | 0 | 0.125 | 0.1125 | 24.5 |
| e87fa226db955da5 | step_mid | raw | mosum24 | 0.005 | 0 | 0.01375 | 0.0125 | 22.0 |
| e87fa226db955da5 | step_mid | raw | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| e87fa226db955da5 | step_mid | raw | mosum168 | 0.005 | 0 | 0.98125 | 0.98125 | 155.0 |
| e87fa226db955da5 | step_mid | raw | ph_running | 0.05 | 0 | 0.96 | 0.96 | 178.0 |
| e87fa226db955da5 | step_mid | raw | ph_running | 0.005 | 0 | 0.7625 | 0.7625 | 263.5 |
| e87fa226db955da5 | step_mid | raw | clipped_cusum | 0.05 | 0 | 1 | 0.9925 | 86.0 |
| e87fa226db955da5 | step_mid | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 106.0 |
| e87fa226db955da5 | step_mid | hour | cusum025 | 0.05 | 0 | 1 | 0.9925 | 86.0 |
| e87fa226db955da5 | step_mid | hour | cusum025 | 0.005 | 0 | 1 | 1.0 | 106.5 |
| e87fa226db955da5 | step_mid | hour | cusum050 | 0.05 | 0 | 1 | 0.98875 | 88.0 |
| e87fa226db955da5 | step_mid | hour | cusum050 | 0.005 | 0 | 1 | 1.0 | 114.0 |
| e87fa226db955da5 | step_mid | hour | ewma005 | 0.05 | 0 | 0.9975 | 0.99125 | 97.0 |
| e87fa226db955da5 | step_mid | hour | ewma005 | 0.005 | 0 | 0.87125 | 0.87125 | 176.0 |
| e87fa226db955da5 | step_mid | hour | ewma020 | 0.05 | 0 | 0.605 | 0.595 | 207.0 |
| e87fa226db955da5 | step_mid | hour | ewma020 | 0.005 | 0 | 0.16875 | 0.1675 | 240.5 |
| e87fa226db955da5 | step_mid | hour | mean24 | 0.05 | 0 | 0.96875 | 0.9525 | 118.0 |
| e87fa226db955da5 | step_mid | hour | mean24 | 0.005 | 0 | 0.605 | 0.60375 | 222.0 |
| e87fa226db955da5 | step_mid | hour | mean168 | 0.05 | 0 | 1 | 0.995 | 70.0 |
| e87fa226db955da5 | step_mid | hour | mean168 | 0.005 | 0 | 1 | 0.99875 | 93.0 |
| e87fa226db955da5 | step_mid | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | step_mid | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | step_mid | hour | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 89.0 |
| e87fa226db955da5 | step_mid | hour | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 110.0 |
| e87fa226db955da5 | step_mid | hour | mosum24 | 0.05 | 0 | 0.125 | 0.1125 | 24.5 |
| e87fa226db955da5 | step_mid | hour | mosum24 | 0.005 | 0 | 0.01375 | 0.0125 | 22.0 |
| e87fa226db955da5 | step_mid | hour | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| e87fa226db955da5 | step_mid | hour | mosum168 | 0.005 | 0 | 0.98125 | 0.98125 | 155.0 |
| e87fa226db955da5 | step_mid | hour | ph_running | 0.05 | 0 | 0.96 | 0.96 | 178.0 |
| e87fa226db955da5 | step_mid | hour | ph_running | 0.005 | 0 | 0.76625 | 0.76625 | 263.0 |
| e87fa226db955da5 | step_mid | hour | clipped_cusum | 0.05 | 0 | 1 | 0.9925 | 86.5 |
| e87fa226db955da5 | step_mid | hour | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 106.0 |
| e87fa226db955da5 | step_mid | fourier_short | cusum025 | 0.05 | 0 | 1 | 0.9875 | 45.0 |
| e87fa226db955da5 | step_mid | fourier_short | cusum025 | 0.005 | 0 | 1 | 0.9975 | 65.0 |
| e87fa226db955da5 | step_mid | fourier_short | cusum050 | 0.05 | 0 | 0.99875 | 0.98125 | 62.0 |
| e87fa226db955da5 | step_mid | fourier_short | cusum050 | 0.005 | 0 | 0.995 | 0.9925 | 98.5 |
| e87fa226db955da5 | step_mid | fourier_short | ewma005 | 0.05 | 0 | 0.99875 | 0.98125 | 56.0 |
| e87fa226db955da5 | step_mid | fourier_short | ewma005 | 0.005 | 0 | 0.9825 | 0.98125 | 118.0 |
| e87fa226db955da5 | step_mid | fourier_short | ewma020 | 0.05 | 0 | 0.675 | 0.6575 | 193.5 |
| e87fa226db955da5 | step_mid | fourier_short | ewma020 | 0.005 | 0 | 0.20875 | 0.2075 | 225.0 |
| e87fa226db955da5 | step_mid | fourier_short | mean24 | 0.05 | 0 | 0.9975 | 0.98125 | 67.0 |
| e87fa226db955da5 | step_mid | fourier_short | mean24 | 0.005 | 0 | 0.79625 | 0.79375 | 196.0 |
| e87fa226db955da5 | step_mid | fourier_short | mean168 | 0.05 | 0 | 1 | 0.995 | 70.0 |
| e87fa226db955da5 | step_mid | fourier_short | mean168 | 0.005 | 0 | 1 | 0.99875 | 92.0 |
| e87fa226db955da5 | step_mid | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | step_mid | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | step_mid | fourier_short | scan_multiscale | 0.05 | 0 | 1 | 0.98625 | 56.0 |
| e87fa226db955da5 | step_mid | fourier_short | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 76.0 |
| e87fa226db955da5 | step_mid | fourier_short | mosum24 | 0.05 | 0 | 0.15625 | 0.145 | 23.0 |
| e87fa226db955da5 | step_mid | fourier_short | mosum24 | 0.005 | 0 | 0.0225 | 0.02125 | 23.0 |
| e87fa226db955da5 | step_mid | fourier_short | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| e87fa226db955da5 | step_mid | fourier_short | mosum168 | 0.005 | 0 | 0.98125 | 0.98125 | 155.0 |
| e87fa226db955da5 | step_mid | fourier_short | ph_running | 0.05 | 0 | 1 | 1.0 | 76.0 |
| e87fa226db955da5 | step_mid | fourier_short | ph_running | 0.005 | 0 | 1 | 1.0 | 119.0 |
| e87fa226db955da5 | step_mid | fourier_short | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 44.0 |
| e87fa226db955da5 | step_mid | fourier_short | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 62.0 |
| e87fa226db955da5 | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 1 | 0.9875 | 45.0 |
| e87fa226db955da5 | step_mid | fourier_covered | cusum025 | 0.005 | 0 | 1 | 0.9975 | 65.0 |
| e87fa226db955da5 | step_mid | fourier_covered | cusum050 | 0.05 | 0 | 0.99875 | 0.98125 | 62.0 |
| e87fa226db955da5 | step_mid | fourier_covered | cusum050 | 0.005 | 0 | 0.995 | 0.9925 | 98.5 |
| e87fa226db955da5 | step_mid | fourier_covered | ewma005 | 0.05 | 0 | 0.99875 | 0.98125 | 56.0 |
| e87fa226db955da5 | step_mid | fourier_covered | ewma005 | 0.005 | 0 | 0.9825 | 0.98125 | 118.0 |
| e87fa226db955da5 | step_mid | fourier_covered | ewma020 | 0.05 | 0 | 0.675 | 0.6575 | 193.5 |
| e87fa226db955da5 | step_mid | fourier_covered | ewma020 | 0.005 | 0 | 0.20875 | 0.2075 | 225.0 |
| e87fa226db955da5 | step_mid | fourier_covered | mean24 | 0.05 | 0 | 0.9975 | 0.98125 | 67.0 |
| e87fa226db955da5 | step_mid | fourier_covered | mean24 | 0.005 | 0 | 0.79625 | 0.79375 | 196.0 |
| e87fa226db955da5 | step_mid | fourier_covered | mean168 | 0.05 | 0 | 1 | 0.995 | 70.0 |
| e87fa226db955da5 | step_mid | fourier_covered | mean168 | 0.005 | 0 | 1 | 0.99875 | 92.0 |
| e87fa226db955da5 | step_mid | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | step_mid | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | step_mid | fourier_covered | scan_multiscale | 0.05 | 0 | 1 | 0.98625 | 56.0 |
| e87fa226db955da5 | step_mid | fourier_covered | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 76.0 |
| e87fa226db955da5 | step_mid | fourier_covered | mosum24 | 0.05 | 0 | 0.15625 | 0.145 | 23.0 |
| e87fa226db955da5 | step_mid | fourier_covered | mosum24 | 0.005 | 0 | 0.0225 | 0.02125 | 23.0 |
| e87fa226db955da5 | step_mid | fourier_covered | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| e87fa226db955da5 | step_mid | fourier_covered | mosum168 | 0.005 | 0 | 0.98125 | 0.98125 | 155.0 |
| e87fa226db955da5 | step_mid | fourier_covered | ph_running | 0.05 | 0 | 1 | 1.0 | 76.0 |
| e87fa226db955da5 | step_mid | fourier_covered | ph_running | 0.005 | 0 | 1 | 1.0 | 119.0 |
| e87fa226db955da5 | step_mid | fourier_covered | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 44.0 |
| e87fa226db955da5 | step_mid | fourier_covered | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 62.0 |
| e87fa226db955da5 | step_mid | context | cusum025 | 0.05 | 0 | 1 | 0.98375 | 44.0 |
| e87fa226db955da5 | step_mid | context | cusum025 | 0.005 | 0 | 1 | 0.99625 | 64.0 |
| e87fa226db955da5 | step_mid | context | cusum050 | 0.05 | 0 | 0.99875 | 0.9775 | 62.0 |
| e87fa226db955da5 | step_mid | context | cusum050 | 0.005 | 0 | 0.99625 | 0.995 | 95.0 |
| e87fa226db955da5 | step_mid | context | ewma005 | 0.05 | 0 | 1 | 0.97875 | 54.0 |
| e87fa226db955da5 | step_mid | context | ewma005 | 0.005 | 0 | 0.9825 | 0.98 | 123.5 |
| e87fa226db955da5 | step_mid | context | ewma020 | 0.05 | 0 | 0.68625 | 0.66875 | 191.0 |
| e87fa226db955da5 | step_mid | context | ewma020 | 0.005 | 0 | 0.215 | 0.21375 | 235.0 |
| e87fa226db955da5 | step_mid | context | mean24 | 0.05 | 0 | 0.9975 | 0.97875 | 67.0 |
| e87fa226db955da5 | step_mid | context | mean24 | 0.005 | 0 | 0.83 | 0.8275 | 161.5 |
| e87fa226db955da5 | step_mid | context | mean168 | 0.05 | 0 | 1 | 0.995 | 70.0 |
| e87fa226db955da5 | step_mid | context | mean168 | 0.005 | 0 | 1 | 0.99875 | 91.0 |
| e87fa226db955da5 | step_mid | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | step_mid | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | step_mid | context | scan_multiscale | 0.05 | 0 | 1 | 0.98125 | 56.0 |
| e87fa226db955da5 | step_mid | context | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 71.0 |
| e87fa226db955da5 | step_mid | context | mosum24 | 0.05 | 0 | 0.175 | 0.16375 | 23.0 |
| e87fa226db955da5 | step_mid | context | mosum24 | 0.005 | 0 | 0.02375 | 0.02375 | 23.0 |
| e87fa226db955da5 | step_mid | context | mosum168 | 0.05 | 0 | 0.9975 | 0.9975 | 155.0 |
| e87fa226db955da5 | step_mid | context | mosum168 | 0.005 | 0 | 0.9825 | 0.9825 | 155.0 |
| e87fa226db955da5 | step_mid | context | ph_running | 0.05 | 0 | 1 | 1.0 | 74.0 |
| e87fa226db955da5 | step_mid | context | ph_running | 0.005 | 0 | 1 | 1.0 | 119.0 |
| e87fa226db955da5 | step_mid | context | clipped_cusum | 0.05 | 0 | 1 | 0.9875 | 43.0 |
| e87fa226db955da5 | step_mid | context | clipped_cusum | 0.005 | 0 | 1 | 0.99625 | 61.0 |
| e87fa226db955da5 | step_mid | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.9825 | 44.0 |
| e87fa226db955da5 | step_mid | oracle_profile | cusum025 | 0.005 | 0 | 1 | 0.99625 | 62.0 |
| e87fa226db955da5 | step_mid | oracle_profile | cusum050 | 0.05 | 0 | 0.99875 | 0.97875 | 62.0 |
| e87fa226db955da5 | step_mid | oracle_profile | cusum050 | 0.005 | 0 | 0.99625 | 0.995 | 94.0 |
| e87fa226db955da5 | step_mid | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.975 | 53.0 |
| e87fa226db955da5 | step_mid | oracle_profile | ewma005 | 0.005 | 0 | 0.98625 | 0.98375 | 110.0 |
| e87fa226db955da5 | step_mid | oracle_profile | ewma020 | 0.05 | 0 | 0.69 | 0.67375 | 185.0 |
| e87fa226db955da5 | step_mid | oracle_profile | ewma020 | 0.005 | 0 | 0.22625 | 0.225 | 232.5 |
| e87fa226db955da5 | step_mid | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.9825 | 69.0 |
| e87fa226db955da5 | step_mid | oracle_profile | mean24 | 0.005 | 0 | 0.82875 | 0.82625 | 164.0 |
| e87fa226db955da5 | step_mid | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.995 | 70.0 |
| e87fa226db955da5 | step_mid | oracle_profile | mean168 | 0.005 | 0 | 1 | 0.99875 | 91.0 |
| e87fa226db955da5 | step_mid | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | step_mid | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| e87fa226db955da5 | step_mid | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.9825 | 55.0 |
| e87fa226db955da5 | step_mid | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 70.0 |
| e87fa226db955da5 | step_mid | oracle_profile | mosum24 | 0.05 | 0 | 0.175 | 0.16375 | 23.0 |
| e87fa226db955da5 | step_mid | oracle_profile | mosum24 | 0.005 | 0 | 0.02625 | 0.025 | 23.0 |
| e87fa226db955da5 | step_mid | oracle_profile | mosum168 | 0.05 | 0 | 0.9975 | 0.9975 | 155.0 |
| e87fa226db955da5 | step_mid | oracle_profile | mosum168 | 0.005 | 0 | 0.9825 | 0.9825 | 155.0 |
| e87fa226db955da5 | step_mid | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 75.0 |
| e87fa226db955da5 | step_mid | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 117.5 |
| e87fa226db955da5 | step_mid | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.985 | 43.0 |
| e87fa226db955da5 | step_mid | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 0.99625 | 60.0 |
| cec57ede9f9356c6 | null | raw | cusum025 | 0.05 | 0.047 | 0.047 |  |  |
| cec57ede9f9356c6 | null | raw | cusum025 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| cec57ede9f9356c6 | null | raw | cusum050 | 0.05 | 0.052 | 0.052 |  |  |
| cec57ede9f9356c6 | null | raw | cusum050 | 0.005 | 0.005 | 0.005 |  |  |
| cec57ede9f9356c6 | null | raw | ewma005 | 0.05 | 0.047667 | 0.047667 |  |  |
| cec57ede9f9356c6 | null | raw | ewma005 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| cec57ede9f9356c6 | null | raw | ewma020 | 0.05 | 0.057 | 0.057 |  |  |
| cec57ede9f9356c6 | null | raw | ewma020 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| cec57ede9f9356c6 | null | raw | mean24 | 0.05 | 0.055 | 0.055 |  |  |
| cec57ede9f9356c6 | null | raw | mean24 | 0.005 | 0.004 | 0.004 |  |  |
| cec57ede9f9356c6 | null | raw | mean168 | 0.05 | 0.050667 | 0.050667 |  |  |
| cec57ede9f9356c6 | null | raw | mean168 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| cec57ede9f9356c6 | null | raw | mean672 | 0.05 | 0.046667 | 0.046667 |  |  |
| cec57ede9f9356c6 | null | raw | mean672 | 0.005 | 0.008 | 0.008 |  |  |
| cec57ede9f9356c6 | null | raw | scan_multiscale | 0.05 | 0.045 | 0.045 |  |  |
| cec57ede9f9356c6 | null | raw | scan_multiscale | 0.005 | 0.0043333 | 0.0043333 |  |  |
| cec57ede9f9356c6 | null | raw | mosum24 | 0.05 | 0.045667 | 0.045667 |  |  |
| cec57ede9f9356c6 | null | raw | mosum24 | 0.005 | 0.005 | 0.005 |  |  |
| cec57ede9f9356c6 | null | raw | mosum168 | 0.05 | 0.044667 | 0.044667 |  |  |
| cec57ede9f9356c6 | null | raw | mosum168 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| cec57ede9f9356c6 | null | raw | ph_running | 0.05 | 0.052333 | 0.052333 |  |  |
| cec57ede9f9356c6 | null | raw | ph_running | 0.005 | 0.004 | 0.004 |  |  |
| cec57ede9f9356c6 | null | raw | clipped_cusum | 0.05 | 0.043 | 0.043 |  |  |
| cec57ede9f9356c6 | null | raw | clipped_cusum | 0.005 | 0.0043333 | 0.0043333 |  |  |
| cec57ede9f9356c6 | null | hour | cusum025 | 0.05 | 0.044667 | 0.044667 |  |  |
| cec57ede9f9356c6 | null | hour | cusum025 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| cec57ede9f9356c6 | null | hour | cusum050 | 0.05 | 0.050333 | 0.050333 |  |  |
| cec57ede9f9356c6 | null | hour | cusum050 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| cec57ede9f9356c6 | null | hour | ewma005 | 0.05 | 0.050667 | 0.050667 |  |  |
| cec57ede9f9356c6 | null | hour | ewma005 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| cec57ede9f9356c6 | null | hour | ewma020 | 0.05 | 0.052667 | 0.052667 |  |  |
| cec57ede9f9356c6 | null | hour | ewma020 | 0.005 | 0.005 | 0.005 |  |  |
| cec57ede9f9356c6 | null | hour | mean24 | 0.05 | 0.055 | 0.055 |  |  |
| cec57ede9f9356c6 | null | hour | mean24 | 0.005 | 0.004 | 0.004 |  |  |
| cec57ede9f9356c6 | null | hour | mean168 | 0.05 | 0.051667 | 0.051667 |  |  |
| cec57ede9f9356c6 | null | hour | mean168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| cec57ede9f9356c6 | null | hour | mean672 | 0.05 | 0.046333 | 0.046333 |  |  |
| cec57ede9f9356c6 | null | hour | mean672 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| cec57ede9f9356c6 | null | hour | scan_multiscale | 0.05 | 0.043333 | 0.043333 |  |  |
| cec57ede9f9356c6 | null | hour | scan_multiscale | 0.005 | 0.0036667 | 0.0036667 |  |  |
| cec57ede9f9356c6 | null | hour | mosum24 | 0.05 | 0.046667 | 0.046667 |  |  |
| cec57ede9f9356c6 | null | hour | mosum24 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| cec57ede9f9356c6 | null | hour | mosum168 | 0.05 | 0.043333 | 0.043333 |  |  |
| cec57ede9f9356c6 | null | hour | mosum168 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| cec57ede9f9356c6 | null | hour | ph_running | 0.05 | 0.053333 | 0.053333 |  |  |
| cec57ede9f9356c6 | null | hour | ph_running | 0.005 | 0.0036667 | 0.0036667 |  |  |
| cec57ede9f9356c6 | null | hour | clipped_cusum | 0.05 | 0.045333 | 0.045333 |  |  |
| cec57ede9f9356c6 | null | hour | clipped_cusum | 0.005 | 0.0053333 | 0.0053333 |  |  |
| cec57ede9f9356c6 | null | fourier_short | cusum025 | 0.05 | 0.045333 | 0.045333 |  |  |
| cec57ede9f9356c6 | null | fourier_short | cusum025 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| cec57ede9f9356c6 | null | fourier_short | cusum050 | 0.05 | 0.052667 | 0.052667 |  |  |
| cec57ede9f9356c6 | null | fourier_short | cusum050 | 0.005 | 0.003 | 0.003 |  |  |
| cec57ede9f9356c6 | null | fourier_short | ewma005 | 0.05 | 0.039667 | 0.039667 |  |  |
| cec57ede9f9356c6 | null | fourier_short | ewma005 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| cec57ede9f9356c6 | null | fourier_short | ewma020 | 0.05 | 0.051333 | 0.051333 |  |  |
| cec57ede9f9356c6 | null | fourier_short | ewma020 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| cec57ede9f9356c6 | null | fourier_short | mean24 | 0.05 | 0.044333 | 0.044333 |  |  |
| cec57ede9f9356c6 | null | fourier_short | mean24 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| cec57ede9f9356c6 | null | fourier_short | mean168 | 0.05 | 0.052 | 0.052 |  |  |
| cec57ede9f9356c6 | null | fourier_short | mean168 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| cec57ede9f9356c6 | null | fourier_short | mean672 | 0.05 | 0.047667 | 0.047667 |  |  |
| cec57ede9f9356c6 | null | fourier_short | mean672 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| cec57ede9f9356c6 | null | fourier_short | scan_multiscale | 0.05 | 0.046667 | 0.046667 |  |  |
| cec57ede9f9356c6 | null | fourier_short | scan_multiscale | 0.005 | 0.0016667 | 0.0016667 |  |  |
| cec57ede9f9356c6 | null | fourier_short | mosum24 | 0.05 | 0.050333 | 0.050333 |  |  |
| cec57ede9f9356c6 | null | fourier_short | mosum24 | 0.005 | 0.002 | 0.002 |  |  |
| cec57ede9f9356c6 | null | fourier_short | mosum168 | 0.05 | 0.045 | 0.045 |  |  |
| cec57ede9f9356c6 | null | fourier_short | mosum168 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| cec57ede9f9356c6 | null | fourier_short | ph_running | 0.05 | 0.052667 | 0.052667 |  |  |
| cec57ede9f9356c6 | null | fourier_short | ph_running | 0.005 | 0.0033333 | 0.0033333 |  |  |
| cec57ede9f9356c6 | null | fourier_short | clipped_cusum | 0.05 | 0.044333 | 0.044333 |  |  |
| cec57ede9f9356c6 | null | fourier_short | clipped_cusum | 0.005 | 0.0023333 | 0.0023333 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | cusum025 | 0.05 | 0.045333 | 0.045333 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | cusum025 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | cusum050 | 0.05 | 0.049333 | 0.049333 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | cusum050 | 0.005 | 0.003 | 0.003 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | ewma005 | 0.05 | 0.043667 | 0.043667 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | ewma005 | 0.005 | 0.004 | 0.004 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | ewma020 | 0.05 | 0.051 | 0.051 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | ewma020 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | mean24 | 0.05 | 0.051667 | 0.051667 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | mean24 | 0.005 | 0.002 | 0.002 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | mean168 | 0.05 | 0.056 | 0.056 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | mean168 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | mean672 | 0.05 | 0.048667 | 0.048667 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | mean672 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | scan_multiscale | 0.05 | 0.051 | 0.051 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | scan_multiscale | 0.005 | 0.002 | 0.002 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | mosum24 | 0.05 | 0.050667 | 0.050667 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | mosum24 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | mosum168 | 0.05 | 0.048 | 0.048 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | mosum168 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | ph_running | 0.05 | 0.052 | 0.052 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | ph_running | 0.005 | 0.006 | 0.006 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | clipped_cusum | 0.05 | 0.045 | 0.045 |  |  |
| cec57ede9f9356c6 | null | fourier_covered | clipped_cusum | 0.005 | 0.004 | 0.004 |  |  |
| cec57ede9f9356c6 | null | context | cusum025 | 0.05 | 0.052 | 0.052 |  |  |
| cec57ede9f9356c6 | null | context | cusum025 | 0.005 | 0.002 | 0.002 |  |  |
| cec57ede9f9356c6 | null | context | cusum050 | 0.05 | 0.055333 | 0.055333 |  |  |
| cec57ede9f9356c6 | null | context | cusum050 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| cec57ede9f9356c6 | null | context | ewma005 | 0.05 | 0.045667 | 0.045667 |  |  |
| cec57ede9f9356c6 | null | context | ewma005 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| cec57ede9f9356c6 | null | context | ewma020 | 0.05 | 0.053333 | 0.053333 |  |  |
| cec57ede9f9356c6 | null | context | ewma020 | 0.005 | 0.003 | 0.003 |  |  |
| cec57ede9f9356c6 | null | context | mean24 | 0.05 | 0.047667 | 0.047667 |  |  |
| cec57ede9f9356c6 | null | context | mean24 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| cec57ede9f9356c6 | null | context | mean168 | 0.05 | 0.05 | 0.05 |  |  |
| cec57ede9f9356c6 | null | context | mean168 | 0.005 | 0.006 | 0.006 |  |  |
| cec57ede9f9356c6 | null | context | mean672 | 0.05 | 0.049 | 0.049 |  |  |
| cec57ede9f9356c6 | null | context | mean672 | 0.005 | 0.008 | 0.008 |  |  |
| cec57ede9f9356c6 | null | context | scan_multiscale | 0.05 | 0.045 | 0.045 |  |  |
| cec57ede9f9356c6 | null | context | scan_multiscale | 0.005 | 0.0036667 | 0.0036667 |  |  |
| cec57ede9f9356c6 | null | context | mosum24 | 0.05 | 0.051333 | 0.051333 |  |  |
| cec57ede9f9356c6 | null | context | mosum24 | 0.005 | 0.003 | 0.003 |  |  |
| cec57ede9f9356c6 | null | context | mosum168 | 0.05 | 0.043333 | 0.043333 |  |  |
| cec57ede9f9356c6 | null | context | mosum168 | 0.005 | 0.003 | 0.003 |  |  |
| cec57ede9f9356c6 | null | context | ph_running | 0.05 | 0.048667 | 0.048667 |  |  |
| cec57ede9f9356c6 | null | context | ph_running | 0.005 | 0.003 | 0.003 |  |  |
| cec57ede9f9356c6 | null | context | clipped_cusum | 0.05 | 0.052333 | 0.052333 |  |  |
| cec57ede9f9356c6 | null | context | clipped_cusum | 0.005 | 0.003 | 0.003 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | cusum025 | 0.05 | 0.055667 | 0.055667 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | cusum025 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | cusum050 | 0.05 | 0.057333 | 0.057333 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | cusum050 | 0.005 | 0.003 | 0.003 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | ewma005 | 0.05 | 0.047333 | 0.047333 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | ewma005 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | ewma020 | 0.05 | 0.051 | 0.051 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | ewma020 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | mean24 | 0.05 | 0.048333 | 0.048333 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | mean24 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | mean168 | 0.05 | 0.05 | 0.05 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | mean168 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | mean672 | 0.05 | 0.048667 | 0.048667 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | mean672 | 0.005 | 0.008 | 0.008 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | scan_multiscale | 0.05 | 0.047667 | 0.047667 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | scan_multiscale | 0.005 | 0.0036667 | 0.0036667 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | mosum24 | 0.05 | 0.051333 | 0.051333 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | mosum24 | 0.005 | 0.003 | 0.003 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | mosum168 | 0.05 | 0.043667 | 0.043667 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | mosum168 | 0.005 | 0.003 | 0.003 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | ph_running | 0.05 | 0.050333 | 0.050333 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | ph_running | 0.005 | 0.0026667 | 0.0026667 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | clipped_cusum | 0.05 | 0.054667 | 0.054667 |  |  |
| cec57ede9f9356c6 | null | oracle_profile | clipped_cusum | 0.005 | 0.003 | 0.003 |  |  |
| cec57ede9f9356c6 | step_mid | raw | cusum025 | 0.05 | 0 | 1 | 0.995 | 77.0 |
| cec57ede9f9356c6 | step_mid | raw | cusum025 | 0.005 | 0 | 1 | 1.0 | 97.0 |
| cec57ede9f9356c6 | step_mid | raw | cusum050 | 0.05 | 0 | 1 | 0.98875 | 81.0 |
| cec57ede9f9356c6 | step_mid | raw | cusum050 | 0.005 | 0 | 1 | 1.0 | 105.0 |
| cec57ede9f9356c6 | step_mid | raw | ewma005 | 0.05 | 0 | 1 | 0.99125 | 84.0 |
| cec57ede9f9356c6 | step_mid | raw | ewma005 | 0.005 | 0 | 0.98375 | 0.98125 | 126.0 |
| cec57ede9f9356c6 | step_mid | raw | ewma020 | 0.05 | 0 | 0.67625 | 0.66 | 182.0 |
| cec57ede9f9356c6 | step_mid | raw | ewma020 | 0.005 | 0 | 0.16375 | 0.1625 | 289.5 |
| cec57ede9f9356c6 | step_mid | raw | mean24 | 0.05 | 0 | 0.9975 | 0.9825 | 98.0 |
| cec57ede9f9356c6 | step_mid | raw | mean24 | 0.005 | 0 | 0.7775 | 0.77625 | 185.0 |
| cec57ede9f9356c6 | step_mid | raw | mean168 | 0.05 | 0 | 1 | 0.99875 | 60.0 |
| cec57ede9f9356c6 | step_mid | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 77.0 |
| cec57ede9f9356c6 | step_mid | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | step_mid | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | step_mid | raw | scan_multiscale | 0.05 | 0 | 1 | 0.9875 | 77.5 |
| cec57ede9f9356c6 | step_mid | raw | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 99.0 |
| cec57ede9f9356c6 | step_mid | raw | mosum24 | 0.05 | 0 | 0.14 | 0.1325 | 22.0 |
| cec57ede9f9356c6 | step_mid | raw | mosum24 | 0.005 | 0 | 0.04375 | 0.04375 | 22.0 |
| cec57ede9f9356c6 | step_mid | raw | mosum168 | 0.05 | 0 | 1 | 1.0 | 155.0 |
| cec57ede9f9356c6 | step_mid | raw | mosum168 | 0.005 | 0 | 0.99625 | 0.99625 | 155.0 |
| cec57ede9f9356c6 | step_mid | raw | ph_running | 0.05 | 0 | 0.98375 | 0.98375 | 158.0 |
| cec57ede9f9356c6 | step_mid | raw | ph_running | 0.005 | 0 | 0.92125 | 0.92125 | 230.0 |
| cec57ede9f9356c6 | step_mid | raw | clipped_cusum | 0.05 | 0 | 1 | 0.99375 | 77.0 |
| cec57ede9f9356c6 | step_mid | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 93.0 |
| cec57ede9f9356c6 | step_mid | hour | cusum025 | 0.05 | 0 | 1 | 0.99 | 76.0 |
| cec57ede9f9356c6 | step_mid | hour | cusum025 | 0.005 | 0 | 1 | 1.0 | 96.0 |
| cec57ede9f9356c6 | step_mid | hour | cusum050 | 0.05 | 0 | 1 | 0.99 | 75.5 |
| cec57ede9f9356c6 | step_mid | hour | cusum050 | 0.005 | 0 | 1 | 1.0 | 99.0 |
| cec57ede9f9356c6 | step_mid | hour | ewma005 | 0.05 | 0 | 1 | 0.99125 | 85.0 |
| cec57ede9f9356c6 | step_mid | hour | ewma005 | 0.005 | 0 | 0.97125 | 0.97125 | 135.0 |
| cec57ede9f9356c6 | step_mid | hour | ewma020 | 0.05 | 0 | 0.73625 | 0.72875 | 196.0 |
| cec57ede9f9356c6 | step_mid | hour | ewma020 | 0.005 | 0 | 0.2325 | 0.2325 | 280.0 |
| cec57ede9f9356c6 | step_mid | hour | mean24 | 0.05 | 0 | 0.9975 | 0.9825 | 97.0 |
| cec57ede9f9356c6 | step_mid | hour | mean24 | 0.005 | 0 | 0.79375 | 0.7925 | 182.5 |
| cec57ede9f9356c6 | step_mid | hour | mean168 | 0.05 | 0 | 1 | 0.99875 | 60.0 |
| cec57ede9f9356c6 | step_mid | hour | mean168 | 0.005 | 0 | 1 | 1.0 | 77.0 |
| cec57ede9f9356c6 | step_mid | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | step_mid | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | step_mid | hour | scan_multiscale | 0.05 | 0 | 1 | 0.98875 | 78.0 |
| cec57ede9f9356c6 | step_mid | hour | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 99.0 |
| cec57ede9f9356c6 | step_mid | hour | mosum24 | 0.05 | 0 | 0.14375 | 0.135 | 22.0 |
| cec57ede9f9356c6 | step_mid | hour | mosum24 | 0.005 | 0 | 0.0425 | 0.0425 | 22.0 |
| cec57ede9f9356c6 | step_mid | hour | mosum168 | 0.05 | 0 | 1 | 1.0 | 155.0 |
| cec57ede9f9356c6 | step_mid | hour | mosum168 | 0.005 | 0 | 0.99625 | 0.99625 | 155.0 |
| cec57ede9f9356c6 | step_mid | hour | ph_running | 0.05 | 0 | 0.99125 | 0.99125 | 158.0 |
| cec57ede9f9356c6 | step_mid | hour | ph_running | 0.005 | 0 | 0.93125 | 0.93125 | 229.0 |
| cec57ede9f9356c6 | step_mid | hour | clipped_cusum | 0.05 | 0 | 1 | 0.98875 | 76.0 |
| cec57ede9f9356c6 | step_mid | hour | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 92.5 |
| cec57ede9f9356c6 | step_mid | fourier_short | cusum025 | 0.05 | 0 | 1 | 0.99375 | 38.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | cusum025 | 0.005 | 0 | 1 | 1.0 | 50.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | cusum050 | 0.05 | 0 | 1 | 0.9875 | 45.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | cusum050 | 0.005 | 0 | 1 | 1.0 | 62.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | ewma005 | 0.05 | 0 | 1 | 0.9825 | 41.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | ewma005 | 0.005 | 0 | 1 | 0.99875 | 66.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | ewma020 | 0.05 | 0 | 0.85375 | 0.83875 | 173.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | ewma020 | 0.005 | 0 | 0.23875 | 0.23875 | 252.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | mean24 | 0.05 | 0 | 1 | 0.98625 | 43.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | mean24 | 0.005 | 0 | 0.9475 | 0.9475 | 123.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | mean168 | 0.05 | 0 | 1 | 0.99875 | 60.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | mean168 | 0.005 | 0 | 1 | 1.0 | 75.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | scan_multiscale | 0.05 | 0 | 1 | 0.98875 | 42.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 63.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | mosum24 | 0.05 | 0 | 0.23875 | 0.23 | 22.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | mosum24 | 0.005 | 0 | 0.0525 | 0.0525 | 23.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | mosum168 | 0.05 | 0 | 1 | 1.0 | 155.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | mosum168 | 0.005 | 0 | 0.99625 | 0.99625 | 155.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | ph_running | 0.05 | 0 | 1 | 0.99875 | 64.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | ph_running | 0.005 | 0 | 1 | 1.0 | 98.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | clipped_cusum | 0.05 | 0 | 1 | 0.9925 | 36.0 |
| cec57ede9f9356c6 | step_mid | fourier_short | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 48.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 1 | 0.99375 | 38.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | cusum025 | 0.005 | 0 | 1 | 1.0 | 50.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | cusum050 | 0.05 | 0 | 1 | 0.98875 | 45.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | cusum050 | 0.005 | 0 | 1 | 1.0 | 62.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | ewma005 | 0.05 | 0 | 1 | 0.985 | 42.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | ewma005 | 0.005 | 0 | 1 | 0.99875 | 69.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | ewma020 | 0.05 | 0 | 0.85625 | 0.8425 | 172.5 |
| cec57ede9f9356c6 | step_mid | fourier_covered | ewma020 | 0.005 | 0 | 0.25125 | 0.25125 | 248.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | mean24 | 0.05 | 0 | 1 | 0.9875 | 43.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | mean24 | 0.005 | 0 | 0.93625 | 0.93625 | 131.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | mean168 | 0.05 | 0 | 1 | 0.99875 | 61.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | mean168 | 0.005 | 0 | 1 | 1.0 | 77.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | scan_multiscale | 0.05 | 0 | 1 | 0.98875 | 43.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 64.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | mosum24 | 0.05 | 0 | 0.24375 | 0.23375 | 22.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | mosum24 | 0.005 | 0 | 0.05125 | 0.05125 | 23.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | mosum168 | 0.05 | 0 | 1 | 1.0 | 155.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | mosum168 | 0.005 | 0 | 0.99625 | 0.99625 | 155.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | ph_running | 0.05 | 0 | 1 | 0.99875 | 67.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | ph_running | 0.005 | 0 | 1 | 1.0 | 106.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | clipped_cusum | 0.05 | 0 | 1 | 0.9925 | 36.0 |
| cec57ede9f9356c6 | step_mid | fourier_covered | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 48.0 |
| cec57ede9f9356c6 | step_mid | context | cusum025 | 0.05 | 0 | 1 | 0.99125 | 37.0 |
| cec57ede9f9356c6 | step_mid | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 49.0 |
| cec57ede9f9356c6 | step_mid | context | cusum050 | 0.05 | 0 | 1 | 0.98625 | 44.0 |
| cec57ede9f9356c6 | step_mid | context | cusum050 | 0.005 | 0 | 1 | 1.0 | 60.0 |
| cec57ede9f9356c6 | step_mid | context | ewma005 | 0.05 | 0 | 1 | 0.9825 | 41.0 |
| cec57ede9f9356c6 | step_mid | context | ewma005 | 0.005 | 0 | 1 | 1.0 | 68.0 |
| cec57ede9f9356c6 | step_mid | context | ewma020 | 0.05 | 0 | 0.86 | 0.8475 | 170.5 |
| cec57ede9f9356c6 | step_mid | context | ewma020 | 0.005 | 0 | 0.26875 | 0.26875 | 260.0 |
| cec57ede9f9356c6 | step_mid | context | mean24 | 0.05 | 0 | 1 | 0.98875 | 42.0 |
| cec57ede9f9356c6 | step_mid | context | mean24 | 0.005 | 0 | 0.95375 | 0.95375 | 115.0 |
| cec57ede9f9356c6 | step_mid | context | mean168 | 0.05 | 0 | 1 | 0.9975 | 60.0 |
| cec57ede9f9356c6 | step_mid | context | mean168 | 0.005 | 0 | 1 | 1.0 | 75.0 |
| cec57ede9f9356c6 | step_mid | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | step_mid | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | step_mid | context | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 41.0 |
| cec57ede9f9356c6 | step_mid | context | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 62.0 |
| cec57ede9f9356c6 | step_mid | context | mosum24 | 0.05 | 0 | 0.2425 | 0.23375 | 22.0 |
| cec57ede9f9356c6 | step_mid | context | mosum24 | 0.005 | 0 | 0.05875 | 0.0575 | 23.0 |
| cec57ede9f9356c6 | step_mid | context | mosum168 | 0.05 | 0 | 1 | 1.0 | 155.0 |
| cec57ede9f9356c6 | step_mid | context | mosum168 | 0.005 | 0 | 0.99875 | 0.99875 | 155.0 |
| cec57ede9f9356c6 | step_mid | context | ph_running | 0.05 | 0 | 1 | 0.99875 | 63.0 |
| cec57ede9f9356c6 | step_mid | context | ph_running | 0.005 | 0 | 1 | 1.0 | 99.0 |
| cec57ede9f9356c6 | step_mid | context | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 35.0 |
| cec57ede9f9356c6 | step_mid | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 47.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.99125 | 36.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 49.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.98375 | 44.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | cusum050 | 0.005 | 0 | 1 | 1.0 | 60.5 |
| cec57ede9f9356c6 | step_mid | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.9825 | 41.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | ewma005 | 0.005 | 0 | 1 | 1.0 | 65.5 |
| cec57ede9f9356c6 | step_mid | oracle_profile | ewma020 | 0.05 | 0 | 0.86 | 0.84625 | 170.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | ewma020 | 0.005 | 0 | 0.26625 | 0.26625 | 262.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.98625 | 42.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | mean24 | 0.005 | 0 | 0.95 | 0.95 | 114.5 |
| cec57ede9f9356c6 | step_mid | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.9975 | 60.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 75.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.9875 | 41.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 62.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | mosum24 | 0.05 | 0 | 0.24125 | 0.23375 | 22.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | mosum24 | 0.005 | 0 | 0.0575 | 0.05625 | 23.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | mosum168 | 0.05 | 0 | 1 | 1.0 | 155.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | mosum168 | 0.005 | 0 | 0.99875 | 0.99875 | 155.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | ph_running | 0.05 | 0 | 1 | 0.99875 | 63.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 100.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.9925 | 35.0 |
| cec57ede9f9356c6 | step_mid | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 47.0 |
| cec57ede9f9356c6 | ramp | raw | cusum025 | 0.05 | 0 | 1 | 0.985 | 212.0 |
| cec57ede9f9356c6 | ramp | raw | cusum025 | 0.005 | 0 | 1 | 0.99875 | 261.0 |
| cec57ede9f9356c6 | ramp | raw | cusum050 | 0.05 | 0 | 1 | 0.98125 | 220.0 |
| cec57ede9f9356c6 | ramp | raw | cusum050 | 0.005 | 0 | 1 | 0.99875 | 281.0 |
| cec57ede9f9356c6 | ramp | raw | ewma005 | 0.05 | 0 | 1 | 0.99375 | 244.0 |
| cec57ede9f9356c6 | ramp | raw | ewma005 | 0.005 | 0 | 1 | 1.0 | 319.0 |
| cec57ede9f9356c6 | ramp | raw | ewma020 | 0.05 | 0 | 0.91 | 0.9 | 388.0 |
| cec57ede9f9356c6 | ramp | raw | ewma020 | 0.005 | 0 | 0.4425 | 0.44125 | 466.0 |
| cec57ede9f9356c6 | ramp | raw | mean24 | 0.05 | 0 | 0.99875 | 0.99 | 279.5 |
| cec57ede9f9356c6 | ramp | raw | mean24 | 0.005 | 0 | 0.98375 | 0.98375 | 372.0 |
| cec57ede9f9356c6 | ramp | raw | mean168 | 0.05 | 0 | 1 | 0.99625 | 177.0 |
| cec57ede9f9356c6 | ramp | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 206.0 |
| cec57ede9f9356c6 | ramp | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | ramp | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | ramp | raw | scan_multiscale | 0.05 | 0 | 1 | 0.98875 | 211.0 |
| cec57ede9f9356c6 | ramp | raw | scan_multiscale | 0.005 | 0 | 1 | 0.9975 | 264.5 |
| cec57ede9f9356c6 | ramp | raw | mosum24 | 0.05 | 0 | 0.0725 | 0.06 | 262.5 |
| cec57ede9f9356c6 | ramp | raw | mosum24 | 0.005 | 0 | 0.01 | 0.00875 | 315.0 |
| cec57ede9f9356c6 | ramp | raw | mosum168 | 0.05 | 0 | 1 | 1.0 | 208.5 |
| cec57ede9f9356c6 | ramp | raw | mosum168 | 0.005 | 0 | 0.9975 | 0.9975 | 254.0 |
| cec57ede9f9356c6 | ramp | raw | ph_running | 0.05 | 0 | 1 | 0.99625 | 311.0 |
| cec57ede9f9356c6 | ramp | raw | ph_running | 0.005 | 0 | 1 | 1.0 | 350.0 |
| cec57ede9f9356c6 | ramp | raw | clipped_cusum | 0.05 | 0 | 1 | 0.9875 | 211.0 |
| cec57ede9f9356c6 | ramp | raw | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 254.0 |
| cec57ede9f9356c6 | ramp | hour | cusum025 | 0.05 | 0 | 1 | 0.9875 | 207.5 |
| cec57ede9f9356c6 | ramp | hour | cusum025 | 0.005 | 0 | 1 | 0.9975 | 253.0 |
| cec57ede9f9356c6 | ramp | hour | cusum050 | 0.05 | 0 | 1 | 0.985 | 219.0 |
| cec57ede9f9356c6 | ramp | hour | cusum050 | 0.005 | 0 | 1 | 0.99875 | 274.0 |
| cec57ede9f9356c6 | ramp | hour | ewma005 | 0.05 | 0 | 1 | 0.99 | 250.0 |
| cec57ede9f9356c6 | ramp | hour | ewma005 | 0.005 | 0 | 0.99875 | 0.99875 | 325.0 |
| cec57ede9f9356c6 | ramp | hour | ewma020 | 0.05 | 0 | 0.9375 | 0.92875 | 376.0 |
| cec57ede9f9356c6 | ramp | hour | ewma020 | 0.005 | 0 | 0.505 | 0.505 | 457.0 |
| cec57ede9f9356c6 | ramp | hour | mean24 | 0.05 | 0 | 0.99875 | 0.99 | 279.0 |
| cec57ede9f9356c6 | ramp | hour | mean24 | 0.005 | 0 | 0.98375 | 0.98375 | 368.0 |
| cec57ede9f9356c6 | ramp | hour | mean168 | 0.05 | 0 | 1 | 0.99625 | 177.0 |
| cec57ede9f9356c6 | ramp | hour | mean168 | 0.005 | 0 | 1 | 1.0 | 206.0 |
| cec57ede9f9356c6 | ramp | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | ramp | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | ramp | hour | scan_multiscale | 0.05 | 0 | 1 | 0.98875 | 212.0 |
| cec57ede9f9356c6 | ramp | hour | scan_multiscale | 0.005 | 0 | 1 | 0.9975 | 266.0 |
| cec57ede9f9356c6 | ramp | hour | mosum24 | 0.05 | 0 | 0.07 | 0.06 | 271.5 |
| cec57ede9f9356c6 | ramp | hour | mosum24 | 0.005 | 0 | 0.00875 | 0.0075 | 379.0 |
| cec57ede9f9356c6 | ramp | hour | mosum168 | 0.05 | 0 | 1 | 1.0 | 209.0 |
| cec57ede9f9356c6 | ramp | hour | mosum168 | 0.005 | 0 | 0.9975 | 0.9975 | 254.0 |
| cec57ede9f9356c6 | ramp | hour | ph_running | 0.05 | 0 | 1 | 0.99875 | 307.0 |
| cec57ede9f9356c6 | ramp | hour | ph_running | 0.005 | 0 | 1 | 1.0 | 349.5 |
| cec57ede9f9356c6 | ramp | hour | clipped_cusum | 0.05 | 0 | 1 | 0.9875 | 207.0 |
| cec57ede9f9356c6 | ramp | hour | clipped_cusum | 0.005 | 0 | 1 | 0.99625 | 248.0 |
| cec57ede9f9356c6 | ramp | fourier_short | cusum025 | 0.05 | 0 | 1 | 0.985 | 186.0 |
| cec57ede9f9356c6 | ramp | fourier_short | cusum025 | 0.005 | 0 | 1 | 1.0 | 213.0 |
| cec57ede9f9356c6 | ramp | fourier_short | cusum050 | 0.05 | 0 | 1 | 0.99 | 236.0 |
| cec57ede9f9356c6 | ramp | fourier_short | cusum050 | 0.005 | 0 | 1 | 1.0 | 267.0 |
| cec57ede9f9356c6 | ramp | fourier_short | ewma005 | 0.05 | 0 | 1 | 0.99125 | 216.0 |
| cec57ede9f9356c6 | ramp | fourier_short | ewma005 | 0.005 | 0 | 1 | 0.9975 | 264.0 |
| cec57ede9f9356c6 | ramp | fourier_short | ewma020 | 0.05 | 0 | 0.9975 | 0.99125 | 346.0 |
| cec57ede9f9356c6 | ramp | fourier_short | ewma020 | 0.005 | 0 | 0.68875 | 0.68875 | 457.0 |
| cec57ede9f9356c6 | ramp | fourier_short | mean24 | 0.05 | 0 | 1 | 0.985 | 240.5 |
| cec57ede9f9356c6 | ramp | fourier_short | mean24 | 0.005 | 0 | 1 | 0.9975 | 322.0 |
| cec57ede9f9356c6 | ramp | fourier_short | mean168 | 0.05 | 0 | 1 | 0.99625 | 178.0 |
| cec57ede9f9356c6 | ramp | fourier_short | mean168 | 0.005 | 0 | 1 | 1.0 | 205.0 |
| cec57ede9f9356c6 | ramp | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | ramp | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | ramp | fourier_short | scan_multiscale | 0.05 | 0 | 1 | 0.985 | 195.0 |
| cec57ede9f9356c6 | ramp | fourier_short | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 235.0 |
| cec57ede9f9356c6 | ramp | fourier_short | mosum24 | 0.05 | 0 | 0.07375 | 0.06375 | 269.0 |
| cec57ede9f9356c6 | ramp | fourier_short | mosum24 | 0.005 | 0 | 0.0025 | 0.0025 | 243.5 |
| cec57ede9f9356c6 | ramp | fourier_short | mosum168 | 0.05 | 0 | 1 | 1.0 | 208.0 |
| cec57ede9f9356c6 | ramp | fourier_short | mosum168 | 0.005 | 0 | 0.9975 | 0.9975 | 253.5 |
| cec57ede9f9356c6 | ramp | fourier_short | ph_running | 0.05 | 0 | 1 | 0.99875 | 203.0 |
| cec57ede9f9356c6 | ramp | fourier_short | ph_running | 0.005 | 0 | 1 | 1.0 | 245.5 |
| cec57ede9f9356c6 | ramp | fourier_short | clipped_cusum | 0.05 | 0 | 1 | 0.98 | 185.0 |
| cec57ede9f9356c6 | ramp | fourier_short | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 212.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | cusum025 | 0.05 | 0 | 1 | 0.98875 | 188.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | cusum025 | 0.005 | 0 | 1 | 1.0 | 212.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | cusum050 | 0.05 | 0 | 1 | 0.99125 | 238.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | cusum050 | 0.005 | 0 | 1 | 0.99875 | 266.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | ewma005 | 0.05 | 0 | 1 | 0.9875 | 216.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | ewma005 | 0.005 | 0 | 1 | 0.9975 | 269.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | ewma020 | 0.05 | 0 | 0.9975 | 0.99125 | 347.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | ewma020 | 0.005 | 0 | 0.69 | 0.69 | 459.5 |
| cec57ede9f9356c6 | ramp | fourier_covered | mean24 | 0.05 | 0 | 1 | 0.985 | 240.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | mean24 | 0.005 | 0 | 1 | 0.9975 | 324.5 |
| cec57ede9f9356c6 | ramp | fourier_covered | mean168 | 0.05 | 0 | 1 | 0.99875 | 179.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | mean168 | 0.005 | 0 | 1 | 1.0 | 207.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | scan_multiscale | 0.05 | 0 | 1 | 0.9875 | 195.5 |
| cec57ede9f9356c6 | ramp | fourier_covered | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 233.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | mosum24 | 0.05 | 0 | 0.075 | 0.065 | 270.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | mosum24 | 0.005 | 0 | 0.0025 | 0.0025 | 243.5 |
| cec57ede9f9356c6 | ramp | fourier_covered | mosum168 | 0.05 | 0 | 1 | 1.0 | 211.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | mosum168 | 0.005 | 0 | 0.99625 | 0.99625 | 258.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | ph_running | 0.05 | 0 | 1 | 0.99875 | 206.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | ph_running | 0.005 | 0 | 1 | 1.0 | 251.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | clipped_cusum | 0.05 | 0 | 1 | 0.985 | 186.0 |
| cec57ede9f9356c6 | ramp | fourier_covered | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 210.0 |
| cec57ede9f9356c6 | ramp | context | cusum025 | 0.05 | 0 | 1 | 0.985 | 185.0 |
| cec57ede9f9356c6 | ramp | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 211.0 |
| cec57ede9f9356c6 | ramp | context | cusum050 | 0.05 | 0 | 1 | 0.985 | 237.0 |
| cec57ede9f9356c6 | ramp | context | cusum050 | 0.005 | 0 | 1 | 1.0 | 266.0 |
| cec57ede9f9356c6 | ramp | context | ewma005 | 0.05 | 0 | 1 | 0.98625 | 216.0 |
| cec57ede9f9356c6 | ramp | context | ewma005 | 0.005 | 0 | 1 | 0.99875 | 267.0 |
| cec57ede9f9356c6 | ramp | context | ewma020 | 0.05 | 0 | 0.9975 | 0.98875 | 347.0 |
| cec57ede9f9356c6 | ramp | context | ewma020 | 0.005 | 0 | 0.69 | 0.69 | 456.5 |
| cec57ede9f9356c6 | ramp | context | mean24 | 0.05 | 0 | 1 | 0.98625 | 240.0 |
| cec57ede9f9356c6 | ramp | context | mean24 | 0.005 | 0 | 1 | 1.0 | 317.0 |
| cec57ede9f9356c6 | ramp | context | mean168 | 0.05 | 0 | 1 | 0.995 | 177.0 |
| cec57ede9f9356c6 | ramp | context | mean168 | 0.005 | 0 | 1 | 1.0 | 205.0 |
| cec57ede9f9356c6 | ramp | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | ramp | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | ramp | context | scan_multiscale | 0.05 | 0 | 1 | 0.98625 | 196.0 |
| cec57ede9f9356c6 | ramp | context | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 233.0 |
| cec57ede9f9356c6 | ramp | context | mosum24 | 0.05 | 0 | 0.07625 | 0.06625 | 271.0 |
| cec57ede9f9356c6 | ramp | context | mosum24 | 0.005 | 0 | 0.00625 | 0.00625 | 315.0 |
| cec57ede9f9356c6 | ramp | context | mosum168 | 0.05 | 0 | 1 | 1.0 | 209.0 |
| cec57ede9f9356c6 | ramp | context | mosum168 | 0.005 | 0 | 1 | 1.0 | 250.0 |
| cec57ede9f9356c6 | ramp | context | ph_running | 0.05 | 0 | 1 | 0.99875 | 202.0 |
| cec57ede9f9356c6 | ramp | context | ph_running | 0.005 | 0 | 1 | 1.0 | 245.0 |
| cec57ede9f9356c6 | ramp | context | clipped_cusum | 0.05 | 0 | 1 | 0.98 | 183.0 |
| cec57ede9f9356c6 | ramp | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 210.5 |
| cec57ede9f9356c6 | ramp | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.9825 | 185.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 211.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.985 | 236.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | cusum050 | 0.005 | 0 | 1 | 1.0 | 265.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.98625 | 215.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | ewma005 | 0.005 | 0 | 1 | 0.99875 | 264.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | ewma020 | 0.05 | 0 | 0.9975 | 0.99 | 347.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | ewma020 | 0.005 | 0 | 0.69875 | 0.69875 | 456.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.98625 | 240.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | mean24 | 0.005 | 0 | 1 | 1.0 | 317.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.995 | 177.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 205.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.9875 | 195.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 233.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | mosum24 | 0.05 | 0 | 0.07625 | 0.065 | 273.5 |
| cec57ede9f9356c6 | ramp | oracle_profile | mosum24 | 0.005 | 0 | 0.005 | 0.005 | 381.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | mosum168 | 0.05 | 0 | 1 | 1.0 | 209.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | mosum168 | 0.005 | 0 | 1 | 1.0 | 250.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | ph_running | 0.05 | 0 | 1 | 0.99875 | 202.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 245.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.97875 | 183.0 |
| cec57ede9f9356c6 | ramp | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 210.0 |
| b842623a7d93bbf6 | null | raw | cusum025 | 0.05 | 0.061333 | 0.061333 |  |  |
| b842623a7d93bbf6 | null | raw | cusum025 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| b842623a7d93bbf6 | null | raw | cusum050 | 0.05 | 0.056333 | 0.056333 |  |  |
| b842623a7d93bbf6 | null | raw | cusum050 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| b842623a7d93bbf6 | null | raw | ewma005 | 0.05 | 0.045 | 0.045 |  |  |
| b842623a7d93bbf6 | null | raw | ewma005 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| b842623a7d93bbf6 | null | raw | ewma020 | 0.05 | 0.047333 | 0.047333 |  |  |
| b842623a7d93bbf6 | null | raw | ewma020 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| b842623a7d93bbf6 | null | raw | mean24 | 0.05 | 0.046 | 0.046 |  |  |
| b842623a7d93bbf6 | null | raw | mean24 | 0.005 | 0.003 | 0.003 |  |  |
| b842623a7d93bbf6 | null | raw | mean168 | 0.05 | 0.049667 | 0.049667 |  |  |
| b842623a7d93bbf6 | null | raw | mean168 | 0.005 | 0.003 | 0.003 |  |  |
| b842623a7d93bbf6 | null | raw | mean672 | 0.05 | 0.048333 | 0.048333 |  |  |
| b842623a7d93bbf6 | null | raw | mean672 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b842623a7d93bbf6 | null | raw | scan_multiscale | 0.05 | 0.052333 | 0.052333 |  |  |
| b842623a7d93bbf6 | null | raw | scan_multiscale | 0.005 | 0.0066667 | 0.0066667 |  |  |
| b842623a7d93bbf6 | null | raw | mosum24 | 0.05 | 0.047667 | 0.047667 |  |  |
| b842623a7d93bbf6 | null | raw | mosum24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b842623a7d93bbf6 | null | raw | mosum168 | 0.05 | 0.046 | 0.046 |  |  |
| b842623a7d93bbf6 | null | raw | mosum168 | 0.005 | 0.007 | 0.007 |  |  |
| b842623a7d93bbf6 | null | raw | ph_running | 0.05 | 0.053667 | 0.053667 |  |  |
| b842623a7d93bbf6 | null | raw | ph_running | 0.005 | 0.0076667 | 0.0076667 |  |  |
| b842623a7d93bbf6 | null | raw | clipped_cusum | 0.05 | 0.057667 | 0.057667 |  |  |
| b842623a7d93bbf6 | null | raw | clipped_cusum | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b842623a7d93bbf6 | null | hour | cusum025 | 0.05 | 0.061 | 0.061 |  |  |
| b842623a7d93bbf6 | null | hour | cusum025 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| b842623a7d93bbf6 | null | hour | cusum050 | 0.05 | 0.056667 | 0.056667 |  |  |
| b842623a7d93bbf6 | null | hour | cusum050 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| b842623a7d93bbf6 | null | hour | ewma005 | 0.05 | 0.045333 | 0.045333 |  |  |
| b842623a7d93bbf6 | null | hour | ewma005 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| b842623a7d93bbf6 | null | hour | ewma020 | 0.05 | 0.047667 | 0.047667 |  |  |
| b842623a7d93bbf6 | null | hour | ewma020 | 0.005 | 0.005 | 0.005 |  |  |
| b842623a7d93bbf6 | null | hour | mean24 | 0.05 | 0.045667 | 0.045667 |  |  |
| b842623a7d93bbf6 | null | hour | mean24 | 0.005 | 0.003 | 0.003 |  |  |
| b842623a7d93bbf6 | null | hour | mean168 | 0.05 | 0.05 | 0.05 |  |  |
| b842623a7d93bbf6 | null | hour | mean168 | 0.005 | 0.003 | 0.003 |  |  |
| b842623a7d93bbf6 | null | hour | mean672 | 0.05 | 0.048667 | 0.048667 |  |  |
| b842623a7d93bbf6 | null | hour | mean672 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b842623a7d93bbf6 | null | hour | scan_multiscale | 0.05 | 0.052667 | 0.052667 |  |  |
| b842623a7d93bbf6 | null | hour | scan_multiscale | 0.005 | 0.0066667 | 0.0066667 |  |  |
| b842623a7d93bbf6 | null | hour | mosum24 | 0.05 | 0.047667 | 0.047667 |  |  |
| b842623a7d93bbf6 | null | hour | mosum24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b842623a7d93bbf6 | null | hour | mosum168 | 0.05 | 0.046333 | 0.046333 |  |  |
| b842623a7d93bbf6 | null | hour | mosum168 | 0.005 | 0.007 | 0.007 |  |  |
| b842623a7d93bbf6 | null | hour | ph_running | 0.05 | 0.054333 | 0.054333 |  |  |
| b842623a7d93bbf6 | null | hour | ph_running | 0.005 | 0.0076667 | 0.0076667 |  |  |
| b842623a7d93bbf6 | null | hour | clipped_cusum | 0.05 | 0.057 | 0.057 |  |  |
| b842623a7d93bbf6 | null | hour | clipped_cusum | 0.005 | 0.0053333 | 0.0053333 |  |  |
| b842623a7d93bbf6 | null | fourier_short | cusum025 | 0.05 | 0.061333 | 0.061333 |  |  |
| b842623a7d93bbf6 | null | fourier_short | cusum025 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| b842623a7d93bbf6 | null | fourier_short | cusum050 | 0.05 | 0.058 | 0.058 |  |  |
| b842623a7d93bbf6 | null | fourier_short | cusum050 | 0.005 | 0.007 | 0.007 |  |  |
| b842623a7d93bbf6 | null | fourier_short | ewma005 | 0.05 | 0.045333 | 0.045333 |  |  |
| b842623a7d93bbf6 | null | fourier_short | ewma005 | 0.005 | 0.004 | 0.004 |  |  |
| b842623a7d93bbf6 | null | fourier_short | ewma020 | 0.05 | 0.051667 | 0.051667 |  |  |
| b842623a7d93bbf6 | null | fourier_short | ewma020 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| b842623a7d93bbf6 | null | fourier_short | mean24 | 0.05 | 0.051333 | 0.051333 |  |  |
| b842623a7d93bbf6 | null | fourier_short | mean24 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| b842623a7d93bbf6 | null | fourier_short | mean168 | 0.05 | 0.049667 | 0.049667 |  |  |
| b842623a7d93bbf6 | null | fourier_short | mean168 | 0.005 | 0.003 | 0.003 |  |  |
| b842623a7d93bbf6 | null | fourier_short | mean672 | 0.05 | 0.048667 | 0.048667 |  |  |
| b842623a7d93bbf6 | null | fourier_short | mean672 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b842623a7d93bbf6 | null | fourier_short | scan_multiscale | 0.05 | 0.052333 | 0.052333 |  |  |
| b842623a7d93bbf6 | null | fourier_short | scan_multiscale | 0.005 | 0.0066667 | 0.0066667 |  |  |
| b842623a7d93bbf6 | null | fourier_short | mosum24 | 0.05 | 0.048 | 0.048 |  |  |
| b842623a7d93bbf6 | null | fourier_short | mosum24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b842623a7d93bbf6 | null | fourier_short | mosum168 | 0.05 | 0.046 | 0.046 |  |  |
| b842623a7d93bbf6 | null | fourier_short | mosum168 | 0.005 | 0.007 | 0.007 |  |  |
| b842623a7d93bbf6 | null | fourier_short | ph_running | 0.05 | 0.055333 | 0.055333 |  |  |
| b842623a7d93bbf6 | null | fourier_short | ph_running | 0.005 | 0.0083333 | 0.0083333 |  |  |
| b842623a7d93bbf6 | null | fourier_short | clipped_cusum | 0.05 | 0.06 | 0.06 |  |  |
| b842623a7d93bbf6 | null | fourier_short | clipped_cusum | 0.005 | 0.006 | 0.006 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | cusum025 | 0.05 | 0.049333 | 0.049333 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | cusum025 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | cusum050 | 0.05 | 0.049667 | 0.049667 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | cusum050 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | ewma005 | 0.05 | 0.048667 | 0.048667 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | ewma005 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | ewma020 | 0.05 | 0.060333 | 0.060333 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | ewma020 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | mean24 | 0.05 | 0.044333 | 0.044333 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | mean24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | mean168 | 0.05 | 0.047667 | 0.047667 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | mean168 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | mean672 | 0.05 | 0.052333 | 0.052333 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | mean672 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | scan_multiscale | 0.05 | 0.051 | 0.051 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | scan_multiscale | 0.005 | 0.005 | 0.005 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | mosum24 | 0.05 | 0.053667 | 0.053667 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | mosum24 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | mosum168 | 0.05 | 0.05 | 0.05 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | mosum168 | 0.005 | 0.004 | 0.004 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | ph_running | 0.05 | 0.049 | 0.049 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | ph_running | 0.005 | 0.0053333 | 0.0053333 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | clipped_cusum | 0.05 | 0.047 | 0.047 |  |  |
| b842623a7d93bbf6 | null | fourier_covered | clipped_cusum | 0.005 | 0.004 | 0.004 |  |  |
| b842623a7d93bbf6 | null | context | cusum025 | 0.05 | 0.043 | 0.043 |  |  |
| b842623a7d93bbf6 | null | context | cusum025 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b842623a7d93bbf6 | null | context | cusum050 | 0.05 | 0.040667 | 0.040667 |  |  |
| b842623a7d93bbf6 | null | context | cusum050 | 0.005 | 0.002 | 0.002 |  |  |
| b842623a7d93bbf6 | null | context | ewma005 | 0.05 | 0.048333 | 0.048333 |  |  |
| b842623a7d93bbf6 | null | context | ewma005 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| b842623a7d93bbf6 | null | context | ewma020 | 0.05 | 0.05 | 0.05 |  |  |
| b842623a7d93bbf6 | null | context | ewma020 | 0.005 | 0.005 | 0.005 |  |  |
| b842623a7d93bbf6 | null | context | mean24 | 0.05 | 0.046333 | 0.046333 |  |  |
| b842623a7d93bbf6 | null | context | mean24 | 0.005 | 0.003 | 0.003 |  |  |
| b842623a7d93bbf6 | null | context | mean168 | 0.05 | 0.042667 | 0.042667 |  |  |
| b842623a7d93bbf6 | null | context | mean168 | 0.005 | 0.0086667 | 0.0086667 |  |  |
| b842623a7d93bbf6 | null | context | mean672 | 0.05 | 0.053 | 0.053 |  |  |
| b842623a7d93bbf6 | null | context | mean672 | 0.005 | 0.004 | 0.004 |  |  |
| b842623a7d93bbf6 | null | context | scan_multiscale | 0.05 | 0.051333 | 0.051333 |  |  |
| b842623a7d93bbf6 | null | context | scan_multiscale | 0.005 | 0.003 | 0.003 |  |  |
| b842623a7d93bbf6 | null | context | mosum24 | 0.05 | 0.052 | 0.052 |  |  |
| b842623a7d93bbf6 | null | context | mosum24 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| b842623a7d93bbf6 | null | context | mosum168 | 0.05 | 0.050333 | 0.050333 |  |  |
| b842623a7d93bbf6 | null | context | mosum168 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| b842623a7d93bbf6 | null | context | ph_running | 0.05 | 0.047 | 0.047 |  |  |
| b842623a7d93bbf6 | null | context | ph_running | 0.005 | 0.003 | 0.003 |  |  |
| b842623a7d93bbf6 | null | context | clipped_cusum | 0.05 | 0.049 | 0.049 |  |  |
| b842623a7d93bbf6 | null | context | clipped_cusum | 0.005 | 0.0033333 | 0.0033333 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | cusum025 | 0.05 | 0.045333 | 0.045333 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | cusum025 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | cusum050 | 0.05 | 0.041667 | 0.041667 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | cusum050 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | ewma005 | 0.05 | 0.048 | 0.048 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | ewma005 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | ewma020 | 0.05 | 0.051667 | 0.051667 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | ewma020 | 0.005 | 0.004 | 0.004 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | mean24 | 0.05 | 0.047 | 0.047 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | mean24 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | mean168 | 0.05 | 0.041667 | 0.041667 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | mean168 | 0.005 | 0.0096667 | 0.0096667 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | mean672 | 0.05 | 0.053667 | 0.053667 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | mean672 | 0.005 | 0.004 | 0.004 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | scan_multiscale | 0.05 | 0.054 | 0.054 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | scan_multiscale | 0.005 | 0.0026667 | 0.0026667 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | mosum24 | 0.05 | 0.051333 | 0.051333 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | mosum24 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | mosum168 | 0.05 | 0.054 | 0.054 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | mosum168 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | ph_running | 0.05 | 0.047667 | 0.047667 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | ph_running | 0.005 | 0.004 | 0.004 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | clipped_cusum | 0.05 | 0.048333 | 0.048333 |  |  |
| b842623a7d93bbf6 | null | oracle_profile | clipped_cusum | 0.005 | 0.003 | 0.003 |  |  |
| b842623a7d93bbf6 | ramp | raw | cusum025 | 0.05 | 0 | 0.875 | 0.875 | 318.5 |
| b842623a7d93bbf6 | ramp | raw | cusum025 | 0.005 | 0 | 0.78875 | 0.78875 | 344.0 |
| b842623a7d93bbf6 | ramp | raw | cusum050 | 0.05 | 0 | 0.87875 | 0.8775 | 311.0 |
| b842623a7d93bbf6 | ramp | raw | cusum050 | 0.005 | 0 | 0.78375 | 0.78375 | 336.0 |
| b842623a7d93bbf6 | ramp | raw | ewma005 | 0.05 | 0 | 0.77625 | 0.76625 | 327.0 |
| b842623a7d93bbf6 | ramp | raw | ewma005 | 0.005 | 0 | 0.67125 | 0.6675 | 366.0 |
| b842623a7d93bbf6 | ramp | raw | ewma020 | 0.05 | 0 | 0.62125 | 0.605 | 387.0 |
| b842623a7d93bbf6 | ramp | raw | ewma020 | 0.005 | 0 | 0.29 | 0.2875 | 451.0 |
| b842623a7d93bbf6 | ramp | raw | mean24 | 0.05 | 0 | 0.75875 | 0.74625 | 333.0 |
| b842623a7d93bbf6 | ramp | raw | mean24 | 0.005 | 0 | 0.5575 | 0.55625 | 400.0 |
| b842623a7d93bbf6 | ramp | raw | mean168 | 0.05 | 0 | 0.8375 | 0.83375 | 319.0 |
| b842623a7d93bbf6 | ramp | raw | mean168 | 0.005 | 0 | 0.73125 | 0.73125 | 350.0 |
| b842623a7d93bbf6 | ramp | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | ramp | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | ramp | raw | scan_multiscale | 0.05 | 0 | 0.90375 | 0.9025 | 308.0 |
| b842623a7d93bbf6 | ramp | raw | scan_multiscale | 0.005 | 0 | 0.81375 | 0.81375 | 328.0 |
| b842623a7d93bbf6 | ramp | raw | mosum24 | 0.05 | 0 | 0.07625 | 0.06875 | 300.0 |
| b842623a7d93bbf6 | ramp | raw | mosum24 | 0.005 | 0 | 0.00625 | 0.00625 | 245.0 |
| b842623a7d93bbf6 | ramp | raw | mosum168 | 0.05 | 0 | 0.59875 | 0.59875 | 317.0 |
| b842623a7d93bbf6 | ramp | raw | mosum168 | 0.005 | 0 | 0.4725 | 0.4725 | 351.0 |
| b842623a7d93bbf6 | ramp | raw | ph_running | 0.05 | 0 | 0.48625 | 0.48625 | 371.0 |
| b842623a7d93bbf6 | ramp | raw | ph_running | 0.005 | 0 | 0.44 | 0.44 | 388.0 |
| b842623a7d93bbf6 | ramp | raw | clipped_cusum | 0.05 | 0 | 0.87125 | 0.87125 | 319.0 |
| b842623a7d93bbf6 | ramp | raw | clipped_cusum | 0.005 | 0 | 0.79 | 0.79 | 344.5 |
| b842623a7d93bbf6 | ramp | hour | cusum025 | 0.05 | 0 | 0.875 | 0.875 | 319.0 |
| b842623a7d93bbf6 | ramp | hour | cusum025 | 0.005 | 0 | 0.7875 | 0.7875 | 344.5 |
| b842623a7d93bbf6 | ramp | hour | cusum050 | 0.05 | 0 | 0.8775 | 0.87625 | 311.0 |
| b842623a7d93bbf6 | ramp | hour | cusum050 | 0.005 | 0 | 0.785 | 0.785 | 336.0 |
| b842623a7d93bbf6 | ramp | hour | ewma005 | 0.05 | 0 | 0.77625 | 0.76625 | 327.0 |
| b842623a7d93bbf6 | ramp | hour | ewma005 | 0.005 | 0 | 0.66375 | 0.66 | 369.0 |
| b842623a7d93bbf6 | ramp | hour | ewma020 | 0.05 | 0 | 0.62 | 0.6025 | 387.0 |
| b842623a7d93bbf6 | ramp | hour | ewma020 | 0.005 | 0 | 0.29375 | 0.29125 | 450.0 |
| b842623a7d93bbf6 | ramp | hour | mean24 | 0.05 | 0 | 0.75875 | 0.74625 | 333.0 |
| b842623a7d93bbf6 | ramp | hour | mean24 | 0.005 | 0 | 0.55875 | 0.5575 | 400.5 |
| b842623a7d93bbf6 | ramp | hour | mean168 | 0.05 | 0 | 0.835 | 0.83125 | 319.0 |
| b842623a7d93bbf6 | ramp | hour | mean168 | 0.005 | 0 | 0.73125 | 0.73125 | 350.0 |
| b842623a7d93bbf6 | ramp | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | ramp | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | ramp | hour | scan_multiscale | 0.05 | 0 | 0.905 | 0.90375 | 308.0 |
| b842623a7d93bbf6 | ramp | hour | scan_multiscale | 0.005 | 0 | 0.81375 | 0.81375 | 328.0 |
| b842623a7d93bbf6 | ramp | hour | mosum24 | 0.05 | 0 | 0.07625 | 0.06875 | 300.0 |
| b842623a7d93bbf6 | ramp | hour | mosum24 | 0.005 | 0 | 0.00625 | 0.00625 | 245.0 |
| b842623a7d93bbf6 | ramp | hour | mosum168 | 0.05 | 0 | 0.6 | 0.6 | 316.5 |
| b842623a7d93bbf6 | ramp | hour | mosum168 | 0.005 | 0 | 0.47375 | 0.47375 | 350.0 |
| b842623a7d93bbf6 | ramp | hour | ph_running | 0.05 | 0 | 0.48625 | 0.48625 | 371.0 |
| b842623a7d93bbf6 | ramp | hour | ph_running | 0.005 | 0 | 0.44 | 0.44 | 388.0 |
| b842623a7d93bbf6 | ramp | hour | clipped_cusum | 0.05 | 0 | 0.87125 | 0.87125 | 319.0 |
| b842623a7d93bbf6 | ramp | hour | clipped_cusum | 0.005 | 0 | 0.79 | 0.79 | 344.5 |
| b842623a7d93bbf6 | ramp | fourier_short | cusum025 | 0.05 | 0 | 0.875 | 0.875 | 319.0 |
| b842623a7d93bbf6 | ramp | fourier_short | cusum025 | 0.005 | 0 | 0.79125 | 0.79125 | 344.0 |
| b842623a7d93bbf6 | ramp | fourier_short | cusum050 | 0.05 | 0 | 0.87875 | 0.8775 | 311.0 |
| b842623a7d93bbf6 | ramp | fourier_short | cusum050 | 0.005 | 0 | 0.785 | 0.785 | 336.0 |
| b842623a7d93bbf6 | ramp | fourier_short | ewma005 | 0.05 | 0 | 0.78 | 0.77 | 328.0 |
| b842623a7d93bbf6 | ramp | fourier_short | ewma005 | 0.005 | 0 | 0.645 | 0.6425 | 376.0 |
| b842623a7d93bbf6 | ramp | fourier_short | ewma020 | 0.05 | 0 | 0.6225 | 0.60375 | 387.0 |
| b842623a7d93bbf6 | ramp | fourier_short | ewma020 | 0.005 | 0 | 0.295 | 0.29375 | 451.0 |
| b842623a7d93bbf6 | ramp | fourier_short | mean24 | 0.05 | 0 | 0.76375 | 0.75125 | 332.0 |
| b842623a7d93bbf6 | ramp | fourier_short | mean24 | 0.005 | 0 | 0.5625 | 0.56125 | 400.0 |
| b842623a7d93bbf6 | ramp | fourier_short | mean168 | 0.05 | 0 | 0.83625 | 0.83125 | 319.0 |
| b842623a7d93bbf6 | ramp | fourier_short | mean168 | 0.005 | 0 | 0.73 | 0.73 | 350.0 |
| b842623a7d93bbf6 | ramp | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | ramp | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | ramp | fourier_short | scan_multiscale | 0.05 | 0 | 0.905 | 0.90375 | 308.0 |
| b842623a7d93bbf6 | ramp | fourier_short | scan_multiscale | 0.005 | 0 | 0.81375 | 0.81375 | 328.0 |
| b842623a7d93bbf6 | ramp | fourier_short | mosum24 | 0.05 | 0 | 0.08 | 0.0725 | 273.0 |
| b842623a7d93bbf6 | ramp | fourier_short | mosum24 | 0.005 | 0 | 0.00875 | 0.00875 | 231.0 |
| b842623a7d93bbf6 | ramp | fourier_short | mosum168 | 0.05 | 0 | 0.59875 | 0.59875 | 317.0 |
| b842623a7d93bbf6 | ramp | fourier_short | mosum168 | 0.005 | 0 | 0.47375 | 0.47375 | 351.0 |
| b842623a7d93bbf6 | ramp | fourier_short | ph_running | 0.05 | 0 | 0.4875 | 0.4875 | 371.5 |
| b842623a7d93bbf6 | ramp | fourier_short | ph_running | 0.005 | 0 | 0.44125 | 0.44125 | 388.0 |
| b842623a7d93bbf6 | ramp | fourier_short | clipped_cusum | 0.05 | 0 | 0.87625 | 0.87625 | 318.0 |
| b842623a7d93bbf6 | ramp | fourier_short | clipped_cusum | 0.005 | 0 | 0.79 | 0.79 | 344.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | cusum025 | 0.05 | 0 | 0.9975 | 0.9975 | 341.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | cusum025 | 0.005 | 0 | 0.98625 | 0.98625 | 379.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | cusum050 | 0.05 | 0 | 0.96875 | 0.965 | 330.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | cusum050 | 0.005 | 0 | 0.88875 | 0.88875 | 371.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | ewma005 | 0.05 | 0 | 0.91875 | 0.91125 | 340.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | ewma005 | 0.005 | 0 | 0.76125 | 0.76 | 387.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | ewma020 | 0.05 | 0 | 0.70125 | 0.68875 | 397.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | ewma020 | 0.005 | 0 | 0.28625 | 0.2825 | 462.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | mean24 | 0.05 | 0 | 0.88625 | 0.87875 | 354.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | mean24 | 0.005 | 0 | 0.685 | 0.68375 | 407.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | mean168 | 0.05 | 0 | 0.95 | 0.9475 | 336.5 |
| b842623a7d93bbf6 | ramp | fourier_covered | mean168 | 0.005 | 0 | 0.82375 | 0.82375 | 371.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | scan_multiscale | 0.05 | 0 | 0.99875 | 0.99625 | 332.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | scan_multiscale | 0.005 | 0 | 0.98625 | 0.98625 | 376.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | mosum24 | 0.05 | 0 | 0.0775 | 0.06875 | 276.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | mosum24 | 0.005 | 0 | 0.00375 | 0.00375 | 232.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | mosum168 | 0.05 | 0 | 0.4375 | 0.4375 | 335.5 |
| b842623a7d93bbf6 | ramp | fourier_covered | mosum168 | 0.005 | 0 | 0.24625 | 0.24625 | 372.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | ph_running | 0.05 | 0 | 0.56 | 0.56 | 384.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | ph_running | 0.005 | 0 | 0.475 | 0.475 | 420.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | clipped_cusum | 0.05 | 0 | 0.99625 | 0.99625 | 342.0 |
| b842623a7d93bbf6 | ramp | fourier_covered | clipped_cusum | 0.005 | 0 | 0.9825 | 0.9825 | 379.0 |
| b842623a7d93bbf6 | ramp | context | cusum025 | 0.05 | 0 | 1 | 0.985 | 207.0 |
| b842623a7d93bbf6 | ramp | context | cusum025 | 0.005 | 0 | 1 | 0.99875 | 236.0 |
| b842623a7d93bbf6 | ramp | context | cusum050 | 0.05 | 0 | 1 | 0.99125 | 270.0 |
| b842623a7d93bbf6 | ramp | context | cusum050 | 0.005 | 0 | 1 | 1.0 | 305.0 |
| b842623a7d93bbf6 | ramp | context | ewma005 | 0.05 | 0 | 1 | 0.98625 | 233.0 |
| b842623a7d93bbf6 | ramp | context | ewma005 | 0.005 | 0 | 1 | 1.0 | 320.0 |
| b842623a7d93bbf6 | ramp | context | ewma020 | 0.05 | 0 | 0.94875 | 0.92875 | 383.0 |
| b842623a7d93bbf6 | ramp | context | ewma020 | 0.005 | 0 | 0.34875 | 0.34625 | 465.0 |
| b842623a7d93bbf6 | ramp | context | mean24 | 0.05 | 0 | 1 | 0.98625 | 270.0 |
| b842623a7d93bbf6 | ramp | context | mean24 | 0.005 | 0 | 1 | 1.0 | 372.0 |
| b842623a7d93bbf6 | ramp | context | mean168 | 0.05 | 0 | 1 | 0.99375 | 193.0 |
| b842623a7d93bbf6 | ramp | context | mean168 | 0.005 | 0 | 1 | 0.99875 | 218.0 |
| b842623a7d93bbf6 | ramp | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | ramp | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | ramp | context | scan_multiscale | 0.05 | 0 | 1 | 0.985 | 217.0 |
| b842623a7d93bbf6 | ramp | context | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 263.0 |
| b842623a7d93bbf6 | ramp | context | mosum24 | 0.05 | 0 | 0.08 | 0.07375 | 288.0 |
| b842623a7d93bbf6 | ramp | context | mosum24 | 0.005 | 0 | 0.00625 | 0.00625 | 232.0 |
| b842623a7d93bbf6 | ramp | context | mosum168 | 0.05 | 0 | 1 | 1.0 | 222.0 |
| b842623a7d93bbf6 | ramp | context | mosum168 | 0.005 | 0 | 0.9875 | 0.9875 | 280.5 |
| b842623a7d93bbf6 | ramp | context | ph_running | 0.05 | 0 | 1 | 0.99875 | 218.0 |
| b842623a7d93bbf6 | ramp | context | ph_running | 0.005 | 0 | 1 | 1.0 | 272.0 |
| b842623a7d93bbf6 | ramp | context | clipped_cusum | 0.05 | 0 | 1 | 0.98375 | 205.0 |
| b842623a7d93bbf6 | ramp | context | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 235.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.985 | 206.5 |
| b842623a7d93bbf6 | ramp | oracle_profile | cusum025 | 0.005 | 0 | 1 | 0.99875 | 236.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.99125 | 269.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | cusum050 | 0.005 | 0 | 1 | 1.0 | 305.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.98625 | 233.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | ewma005 | 0.005 | 0 | 1 | 1.0 | 317.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | ewma020 | 0.05 | 0 | 0.95375 | 0.9325 | 382.5 |
| b842623a7d93bbf6 | ramp | oracle_profile | ewma020 | 0.005 | 0 | 0.34 | 0.3375 | 465.5 |
| b842623a7d93bbf6 | ramp | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.98625 | 269.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | mean24 | 0.005 | 0 | 1 | 1.0 | 372.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.995 | 191.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 218.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.98375 | 216.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 264.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | mosum24 | 0.05 | 0 | 0.08 | 0.07375 | 300.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | mosum24 | 0.005 | 0 | 0.00625 | 0.00625 | 232.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | mosum168 | 0.05 | 0 | 1 | 1.0 | 223.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | mosum168 | 0.005 | 0 | 0.98875 | 0.98875 | 280.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | ph_running | 0.05 | 0 | 1 | 0.99875 | 216.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 263.5 |
| b842623a7d93bbf6 | ramp | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.985 | 205.0 |
| b842623a7d93bbf6 | ramp | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 236.0 |
| b842623a7d93bbf6 | step_mid | raw | cusum025 | 0.05 | 0 | 0.89625 | 0.89625 | 219.0 |
| b842623a7d93bbf6 | step_mid | raw | cusum025 | 0.005 | 0 | 0.85375 | 0.85375 | 236.0 |
| b842623a7d93bbf6 | step_mid | raw | cusum050 | 0.05 | 0 | 0.92625 | 0.92625 | 212.0 |
| b842623a7d93bbf6 | step_mid | raw | cusum050 | 0.005 | 0 | 0.87 | 0.87 | 228.0 |
| b842623a7d93bbf6 | step_mid | raw | ewma005 | 0.05 | 0 | 0.9075 | 0.89625 | 228.0 |
| b842623a7d93bbf6 | step_mid | raw | ewma005 | 0.005 | 0 | 0.78375 | 0.7775 | 253.0 |
| b842623a7d93bbf6 | step_mid | raw | ewma020 | 0.05 | 0 | 0.56625 | 0.5525 | 267.5 |
| b842623a7d93bbf6 | step_mid | raw | ewma020 | 0.005 | 0 | 0.12625 | 0.1225 | 298.0 |
| b842623a7d93bbf6 | step_mid | raw | mean24 | 0.05 | 0 | 0.8725 | 0.86 | 238.0 |
| b842623a7d93bbf6 | step_mid | raw | mean24 | 0.005 | 0 | 0.47625 | 0.47375 | 271.0 |
| b842623a7d93bbf6 | step_mid | raw | mean168 | 0.05 | 0 | 0.905 | 0.90125 | 216.0 |
| b842623a7d93bbf6 | step_mid | raw | mean168 | 0.005 | 0 | 0.84375 | 0.84375 | 235.0 |
| b842623a7d93bbf6 | step_mid | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | step_mid | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | step_mid | raw | scan_multiscale | 0.05 | 0 | 0.9175 | 0.9175 | 212.0 |
| b842623a7d93bbf6 | step_mid | raw | scan_multiscale | 0.005 | 0 | 0.875 | 0.875 | 225.0 |
| b842623a7d93bbf6 | step_mid | raw | mosum24 | 0.05 | 0 | 0.13125 | 0.12375 | 23.0 |
| b842623a7d93bbf6 | step_mid | raw | mosum24 | 0.005 | 0 | 0.02625 | 0.02625 | 23.0 |
| b842623a7d93bbf6 | step_mid | raw | mosum168 | 0.05 | 0 | 0.38375 | 0.38375 | 155.0 |
| b842623a7d93bbf6 | step_mid | raw | mosum168 | 0.005 | 0 | 0.295 | 0.295 | 155.0 |
| b842623a7d93bbf6 | step_mid | raw | ph_running | 0.05 | 0 | 0.40375 | 0.40375 | 309.0 |
| b842623a7d93bbf6 | step_mid | raw | ph_running | 0.005 | 0 | 0.35 | 0.35 | 335.0 |
| b842623a7d93bbf6 | step_mid | raw | clipped_cusum | 0.05 | 0 | 0.89625 | 0.89625 | 218.0 |
| b842623a7d93bbf6 | step_mid | raw | clipped_cusum | 0.005 | 0 | 0.85875 | 0.85875 | 235.0 |
| b842623a7d93bbf6 | step_mid | hour | cusum025 | 0.05 | 0 | 0.89625 | 0.89625 | 219.0 |
| b842623a7d93bbf6 | step_mid | hour | cusum025 | 0.005 | 0 | 0.85375 | 0.85375 | 236.0 |
| b842623a7d93bbf6 | step_mid | hour | cusum050 | 0.05 | 0 | 0.92625 | 0.92625 | 212.0 |
| b842623a7d93bbf6 | step_mid | hour | cusum050 | 0.005 | 0 | 0.87 | 0.87 | 228.0 |
| b842623a7d93bbf6 | step_mid | hour | ewma005 | 0.05 | 0 | 0.9075 | 0.89625 | 226.0 |
| b842623a7d93bbf6 | step_mid | hour | ewma005 | 0.005 | 0 | 0.77125 | 0.765 | 258.0 |
| b842623a7d93bbf6 | step_mid | hour | ewma020 | 0.05 | 0 | 0.5725 | 0.555 | 267.5 |
| b842623a7d93bbf6 | step_mid | hour | ewma020 | 0.005 | 0 | 0.12375 | 0.12 | 311.5 |
| b842623a7d93bbf6 | step_mid | hour | mean24 | 0.05 | 0 | 0.8725 | 0.86 | 238.0 |
| b842623a7d93bbf6 | step_mid | hour | mean24 | 0.005 | 0 | 0.47625 | 0.47375 | 271.0 |
| b842623a7d93bbf6 | step_mid | hour | mean168 | 0.05 | 0 | 0.905 | 0.90125 | 216.0 |
| b842623a7d93bbf6 | step_mid | hour | mean168 | 0.005 | 0 | 0.84375 | 0.84375 | 235.0 |
| b842623a7d93bbf6 | step_mid | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | step_mid | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | step_mid | hour | scan_multiscale | 0.05 | 0 | 0.9175 | 0.9175 | 212.0 |
| b842623a7d93bbf6 | step_mid | hour | scan_multiscale | 0.005 | 0 | 0.875 | 0.875 | 225.0 |
| b842623a7d93bbf6 | step_mid | hour | mosum24 | 0.05 | 0 | 0.13125 | 0.12375 | 23.0 |
| b842623a7d93bbf6 | step_mid | hour | mosum24 | 0.005 | 0 | 0.02625 | 0.02625 | 23.0 |
| b842623a7d93bbf6 | step_mid | hour | mosum168 | 0.05 | 0 | 0.38375 | 0.38375 | 155.0 |
| b842623a7d93bbf6 | step_mid | hour | mosum168 | 0.005 | 0 | 0.295 | 0.295 | 155.0 |
| b842623a7d93bbf6 | step_mid | hour | ph_running | 0.05 | 0 | 0.40375 | 0.40375 | 309.0 |
| b842623a7d93bbf6 | step_mid | hour | ph_running | 0.005 | 0 | 0.35125 | 0.35125 | 335.0 |
| b842623a7d93bbf6 | step_mid | hour | clipped_cusum | 0.05 | 0 | 0.895 | 0.895 | 219.0 |
| b842623a7d93bbf6 | step_mid | hour | clipped_cusum | 0.005 | 0 | 0.85875 | 0.85875 | 236.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | cusum025 | 0.05 | 0 | 0.89625 | 0.89625 | 219.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | cusum025 | 0.005 | 0 | 0.86125 | 0.86125 | 236.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | cusum050 | 0.05 | 0 | 0.9275 | 0.9275 | 210.5 |
| b842623a7d93bbf6 | step_mid | fourier_short | cusum050 | 0.005 | 0 | 0.87125 | 0.87125 | 228.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | ewma005 | 0.05 | 0 | 0.91125 | 0.90125 | 228.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | ewma005 | 0.005 | 0 | 0.7475 | 0.74125 | 264.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | ewma020 | 0.05 | 0 | 0.57125 | 0.55375 | 264.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | ewma020 | 0.005 | 0 | 0.13 | 0.12625 | 302.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | mean24 | 0.05 | 0 | 0.87875 | 0.8625 | 233.5 |
| b842623a7d93bbf6 | step_mid | fourier_short | mean24 | 0.005 | 0 | 0.4925 | 0.49 | 269.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | mean168 | 0.05 | 0 | 0.905 | 0.90125 | 216.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | mean168 | 0.005 | 0 | 0.84375 | 0.84375 | 235.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | scan_multiscale | 0.05 | 0 | 0.91625 | 0.91625 | 212.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | scan_multiscale | 0.005 | 0 | 0.875 | 0.875 | 225.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | mosum24 | 0.05 | 0 | 0.13125 | 0.12125 | 24.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | mosum24 | 0.005 | 0 | 0.02375 | 0.02375 | 23.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | mosum168 | 0.05 | 0 | 0.38375 | 0.38375 | 155.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | mosum168 | 0.005 | 0 | 0.295 | 0.295 | 155.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | ph_running | 0.05 | 0 | 0.405 | 0.405 | 308.5 |
| b842623a7d93bbf6 | step_mid | fourier_short | ph_running | 0.005 | 0 | 0.35375 | 0.35375 | 334.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | clipped_cusum | 0.05 | 0 | 0.8975 | 0.8975 | 219.0 |
| b842623a7d93bbf6 | step_mid | fourier_short | clipped_cusum | 0.005 | 0 | 0.85875 | 0.85875 | 237.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 0.9975 | 0.9975 | 212.5 |
| b842623a7d93bbf6 | step_mid | fourier_covered | cusum025 | 0.005 | 0 | 0.975 | 0.975 | 269.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | cusum050 | 0.05 | 0 | 0.97375 | 0.97125 | 196.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | cusum050 | 0.005 | 0 | 0.87125 | 0.87125 | 248.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | ewma005 | 0.05 | 0 | 0.9225 | 0.91 | 206.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | ewma005 | 0.005 | 0 | 0.67375 | 0.6725 | 271.5 |
| b842623a7d93bbf6 | step_mid | fourier_covered | ewma020 | 0.05 | 0 | 0.5925 | 0.5775 | 237.5 |
| b842623a7d93bbf6 | step_mid | fourier_covered | ewma020 | 0.005 | 0 | 0.10375 | 0.1025 | 269.5 |
| b842623a7d93bbf6 | step_mid | fourier_covered | mean24 | 0.05 | 0 | 0.8675 | 0.85625 | 221.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | mean24 | 0.005 | 0 | 0.51375 | 0.5125 | 275.5 |
| b842623a7d93bbf6 | step_mid | fourier_covered | mean168 | 0.05 | 0 | 0.9675 | 0.96375 | 202.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | mean168 | 0.005 | 0 | 0.84 | 0.84 | 248.5 |
| b842623a7d93bbf6 | step_mid | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | scan_multiscale | 0.05 | 0 | 1 | 0.99875 | 201.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | scan_multiscale | 0.005 | 0 | 0.97 | 0.97 | 269.5 |
| b842623a7d93bbf6 | step_mid | fourier_covered | mosum24 | 0.05 | 0 | 0.13125 | 0.12375 | 23.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | mosum24 | 0.005 | 0 | 0.025 | 0.025 | 22.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | mosum168 | 0.05 | 0 | 0.33 | 0.33 | 155.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | mosum168 | 0.005 | 0 | 0.2025 | 0.2025 | 155.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | ph_running | 0.05 | 0 | 0.41875 | 0.41875 | 317.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | ph_running | 0.005 | 0 | 0.2875 | 0.2875 | 338.5 |
| b842623a7d93bbf6 | step_mid | fourier_covered | clipped_cusum | 0.05 | 0 | 0.99625 | 0.99625 | 214.0 |
| b842623a7d93bbf6 | step_mid | fourier_covered | clipped_cusum | 0.005 | 0 | 0.96875 | 0.96875 | 269.0 |
| b842623a7d93bbf6 | step_mid | context | cusum025 | 0.05 | 0 | 1 | 0.98875 | 45.0 |
| b842623a7d93bbf6 | step_mid | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 62.0 |
| b842623a7d93bbf6 | step_mid | context | cusum050 | 0.05 | 0 | 1 | 0.99 | 65.0 |
| b842623a7d93bbf6 | step_mid | context | cusum050 | 0.005 | 0 | 0.99875 | 0.9975 | 101.0 |
| b842623a7d93bbf6 | step_mid | context | ewma005 | 0.05 | 0 | 1 | 0.9775 | 54.5 |
| b842623a7d93bbf6 | step_mid | context | ewma005 | 0.005 | 0 | 0.97125 | 0.97 | 129.0 |
| b842623a7d93bbf6 | step_mid | context | ewma020 | 0.05 | 0 | 0.69 | 0.67375 | 192.0 |
| b842623a7d93bbf6 | step_mid | context | ewma020 | 0.005 | 0 | 0.1 | 0.09875 | 233.0 |
| b842623a7d93bbf6 | step_mid | context | mean24 | 0.05 | 0 | 1 | 0.9875 | 68.0 |
| b842623a7d93bbf6 | step_mid | context | mean24 | 0.005 | 0 | 0.6975 | 0.6975 | 195.5 |
| b842623a7d93bbf6 | step_mid | context | mean168 | 0.05 | 0 | 1 | 0.99375 | 68.0 |
| b842623a7d93bbf6 | step_mid | context | mean168 | 0.005 | 0 | 1 | 1.0 | 83.0 |
| b842623a7d93bbf6 | step_mid | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | step_mid | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | step_mid | context | scan_multiscale | 0.05 | 0 | 1 | 0.98625 | 55.0 |
| b842623a7d93bbf6 | step_mid | context | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 77.5 |
| b842623a7d93bbf6 | step_mid | context | mosum24 | 0.05 | 0 | 0.1575 | 0.15125 | 23.0 |
| b842623a7d93bbf6 | step_mid | context | mosum24 | 0.005 | 0 | 0.025 | 0.025 | 22.0 |
| b842623a7d93bbf6 | step_mid | context | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| b842623a7d93bbf6 | step_mid | context | mosum168 | 0.005 | 0 | 0.97 | 0.97 | 155.0 |
| b842623a7d93bbf6 | step_mid | context | ph_running | 0.05 | 0 | 1 | 1.0 | 76.0 |
| b842623a7d93bbf6 | step_mid | context | ph_running | 0.005 | 0 | 0.9975 | 0.9975 | 128.0 |
| b842623a7d93bbf6 | step_mid | context | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 42.0 |
| b842623a7d93bbf6 | step_mid | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 62.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.98875 | 45.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 63.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.99125 | 65.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | cusum050 | 0.005 | 0 | 1 | 0.99875 | 99.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.97875 | 54.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | ewma005 | 0.005 | 0 | 0.975 | 0.97375 | 127.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | ewma020 | 0.05 | 0 | 0.6975 | 0.6825 | 190.5 |
| b842623a7d93bbf6 | step_mid | oracle_profile | ewma020 | 0.005 | 0 | 0.0975 | 0.09625 | 233.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.98875 | 68.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | mean24 | 0.005 | 0 | 0.6975 | 0.6975 | 198.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.99375 | 67.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 84.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.98625 | 55.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 78.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | mosum24 | 0.05 | 0 | 0.16 | 0.15375 | 23.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | mosum24 | 0.005 | 0 | 0.025 | 0.025 | 22.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | mosum168 | 0.005 | 0 | 0.9725 | 0.9725 | 155.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 74.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 119.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.99 | 43.0 |
| b842623a7d93bbf6 | step_mid | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 62.0 |
| 8e4da04a54a3f033 | null | raw | cusum025 | 0.05 | 0.054667 | 0.054667 |  |  |
| 8e4da04a54a3f033 | null | raw | cusum025 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 8e4da04a54a3f033 | null | raw | cusum050 | 0.05 | 0.055 | 0.055 |  |  |
| 8e4da04a54a3f033 | null | raw | cusum050 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 8e4da04a54a3f033 | null | raw | ewma005 | 0.05 | 0.054333 | 0.054333 |  |  |
| 8e4da04a54a3f033 | null | raw | ewma005 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 8e4da04a54a3f033 | null | raw | ewma020 | 0.05 | 0.051667 | 0.051667 |  |  |
| 8e4da04a54a3f033 | null | raw | ewma020 | 0.005 | 0.004 | 0.004 |  |  |
| 8e4da04a54a3f033 | null | raw | mean24 | 0.05 | 0.058333 | 0.058333 |  |  |
| 8e4da04a54a3f033 | null | raw | mean24 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 8e4da04a54a3f033 | null | raw | mean168 | 0.05 | 0.052667 | 0.052667 |  |  |
| 8e4da04a54a3f033 | null | raw | mean168 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 8e4da04a54a3f033 | null | raw | mean672 | 0.05 | 0.056333 | 0.056333 |  |  |
| 8e4da04a54a3f033 | null | raw | mean672 | 0.005 | 0.007 | 0.007 |  |  |
| 8e4da04a54a3f033 | null | raw | scan_multiscale | 0.05 | 0.056333 | 0.056333 |  |  |
| 8e4da04a54a3f033 | null | raw | scan_multiscale | 0.005 | 0.007 | 0.007 |  |  |
| 8e4da04a54a3f033 | null | raw | mosum24 | 0.05 | 0.046 | 0.046 |  |  |
| 8e4da04a54a3f033 | null | raw | mosum24 | 0.005 | 0.002 | 0.002 |  |  |
| 8e4da04a54a3f033 | null | raw | mosum168 | 0.05 | 0.047333 | 0.047333 |  |  |
| 8e4da04a54a3f033 | null | raw | mosum168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 8e4da04a54a3f033 | null | raw | ph_running | 0.05 | 0.059333 | 0.059333 |  |  |
| 8e4da04a54a3f033 | null | raw | ph_running | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 8e4da04a54a3f033 | null | raw | clipped_cusum | 0.05 | 0.053 | 0.053 |  |  |
| 8e4da04a54a3f033 | null | raw | clipped_cusum | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 8e4da04a54a3f033 | null | hour | cusum025 | 0.05 | 0.054333 | 0.054333 |  |  |
| 8e4da04a54a3f033 | null | hour | cusum025 | 0.005 | 0.005 | 0.005 |  |  |
| 8e4da04a54a3f033 | null | hour | cusum050 | 0.05 | 0.055 | 0.055 |  |  |
| 8e4da04a54a3f033 | null | hour | cusum050 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 8e4da04a54a3f033 | null | hour | ewma005 | 0.05 | 0.053667 | 0.053667 |  |  |
| 8e4da04a54a3f033 | null | hour | ewma005 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 8e4da04a54a3f033 | null | hour | ewma020 | 0.05 | 0.051 | 0.051 |  |  |
| 8e4da04a54a3f033 | null | hour | ewma020 | 0.005 | 0.004 | 0.004 |  |  |
| 8e4da04a54a3f033 | null | hour | mean24 | 0.05 | 0.057667 | 0.057667 |  |  |
| 8e4da04a54a3f033 | null | hour | mean24 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 8e4da04a54a3f033 | null | hour | mean168 | 0.05 | 0.053 | 0.053 |  |  |
| 8e4da04a54a3f033 | null | hour | mean168 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 8e4da04a54a3f033 | null | hour | mean672 | 0.05 | 0.055333 | 0.055333 |  |  |
| 8e4da04a54a3f033 | null | hour | mean672 | 0.005 | 0.007 | 0.007 |  |  |
| 8e4da04a54a3f033 | null | hour | scan_multiscale | 0.05 | 0.055333 | 0.055333 |  |  |
| 8e4da04a54a3f033 | null | hour | scan_multiscale | 0.005 | 0.007 | 0.007 |  |  |
| 8e4da04a54a3f033 | null | hour | mosum24 | 0.05 | 0.046 | 0.046 |  |  |
| 8e4da04a54a3f033 | null | hour | mosum24 | 0.005 | 0.002 | 0.002 |  |  |
| 8e4da04a54a3f033 | null | hour | mosum168 | 0.05 | 0.047333 | 0.047333 |  |  |
| 8e4da04a54a3f033 | null | hour | mosum168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 8e4da04a54a3f033 | null | hour | ph_running | 0.05 | 0.059333 | 0.059333 |  |  |
| 8e4da04a54a3f033 | null | hour | ph_running | 0.005 | 0.007 | 0.007 |  |  |
| 8e4da04a54a3f033 | null | hour | clipped_cusum | 0.05 | 0.053 | 0.053 |  |  |
| 8e4da04a54a3f033 | null | hour | clipped_cusum | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | cusum025 | 0.05 | 0.053667 | 0.053667 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | cusum025 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | cusum050 | 0.05 | 0.055 | 0.055 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | cusum050 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | ewma005 | 0.05 | 0.053 | 0.053 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | ewma005 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | ewma020 | 0.05 | 0.052 | 0.052 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | ewma020 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | mean24 | 0.05 | 0.058667 | 0.058667 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | mean24 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | mean168 | 0.05 | 0.052667 | 0.052667 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | mean168 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | mean672 | 0.05 | 0.056333 | 0.056333 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | mean672 | 0.005 | 0.007 | 0.007 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | scan_multiscale | 0.05 | 0.056333 | 0.056333 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | scan_multiscale | 0.005 | 0.007 | 0.007 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | mosum24 | 0.05 | 0.045 | 0.045 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | mosum24 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | mosum168 | 0.05 | 0.047333 | 0.047333 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | mosum168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | ph_running | 0.05 | 0.058333 | 0.058333 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | ph_running | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | clipped_cusum | 0.05 | 0.052667 | 0.052667 |  |  |
| 8e4da04a54a3f033 | null | fourier_short | clipped_cusum | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | cusum025 | 0.05 | 0.053 | 0.053 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | cusum025 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | cusum050 | 0.05 | 0.054 | 0.054 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | cusum050 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | ewma005 | 0.05 | 0.053667 | 0.053667 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | ewma005 | 0.005 | 0.006 | 0.006 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | ewma020 | 0.05 | 0.053667 | 0.053667 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | ewma020 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | mean24 | 0.05 | 0.055 | 0.055 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | mean24 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | mean168 | 0.05 | 0.048667 | 0.048667 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | mean168 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | mean672 | 0.05 | 0.057333 | 0.057333 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | mean672 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | scan_multiscale | 0.05 | 0.057333 | 0.057333 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | scan_multiscale | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | mosum24 | 0.05 | 0.046333 | 0.046333 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | mosum24 | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | mosum168 | 0.05 | 0.041 | 0.041 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | mosum168 | 0.005 | 0.003 | 0.003 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | ph_running | 0.05 | 0.054667 | 0.054667 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | ph_running | 0.005 | 0.008 | 0.008 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | clipped_cusum | 0.05 | 0.053 | 0.053 |  |  |
| 8e4da04a54a3f033 | null | fourier_covered | clipped_cusum | 0.005 | 0.005 | 0.005 |  |  |
| 8e4da04a54a3f033 | null | context | cusum025 | 0.05 | 0.045667 | 0.045667 |  |  |
| 8e4da04a54a3f033 | null | context | cusum025 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 8e4da04a54a3f033 | null | context | cusum050 | 0.05 | 0.048667 | 0.048667 |  |  |
| 8e4da04a54a3f033 | null | context | cusum050 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 8e4da04a54a3f033 | null | context | ewma005 | 0.05 | 0.051333 | 0.051333 |  |  |
| 8e4da04a54a3f033 | null | context | ewma005 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 8e4da04a54a3f033 | null | context | ewma020 | 0.05 | 0.049333 | 0.049333 |  |  |
| 8e4da04a54a3f033 | null | context | ewma020 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 8e4da04a54a3f033 | null | context | mean24 | 0.05 | 0.049 | 0.049 |  |  |
| 8e4da04a54a3f033 | null | context | mean24 | 0.005 | 0.003 | 0.003 |  |  |
| 8e4da04a54a3f033 | null | context | mean168 | 0.05 | 0.051333 | 0.051333 |  |  |
| 8e4da04a54a3f033 | null | context | mean168 | 0.005 | 0.004 | 0.004 |  |  |
| 8e4da04a54a3f033 | null | context | mean672 | 0.05 | 0.053667 | 0.053667 |  |  |
| 8e4da04a54a3f033 | null | context | mean672 | 0.005 | 0.005 | 0.005 |  |  |
| 8e4da04a54a3f033 | null | context | scan_multiscale | 0.05 | 0.047667 | 0.047667 |  |  |
| 8e4da04a54a3f033 | null | context | scan_multiscale | 0.005 | 0.004 | 0.004 |  |  |
| 8e4da04a54a3f033 | null | context | mosum24 | 0.05 | 0.050333 | 0.050333 |  |  |
| 8e4da04a54a3f033 | null | context | mosum24 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 8e4da04a54a3f033 | null | context | mosum168 | 0.05 | 0.052667 | 0.052667 |  |  |
| 8e4da04a54a3f033 | null | context | mosum168 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 8e4da04a54a3f033 | null | context | ph_running | 0.05 | 0.058 | 0.058 |  |  |
| 8e4da04a54a3f033 | null | context | ph_running | 0.005 | 0.005 | 0.005 |  |  |
| 8e4da04a54a3f033 | null | context | clipped_cusum | 0.05 | 0.045667 | 0.045667 |  |  |
| 8e4da04a54a3f033 | null | context | clipped_cusum | 0.005 | 0.005 | 0.005 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | cusum025 | 0.05 | 0.049667 | 0.049667 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | cusum025 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | cusum050 | 0.05 | 0.049333 | 0.049333 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | cusum050 | 0.005 | 0.003 | 0.003 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | ewma005 | 0.05 | 0.053333 | 0.053333 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | ewma005 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | ewma020 | 0.05 | 0.048333 | 0.048333 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | ewma020 | 0.005 | 0.004 | 0.004 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | mean24 | 0.05 | 0.051667 | 0.051667 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | mean24 | 0.005 | 0.003 | 0.003 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | mean168 | 0.05 | 0.057333 | 0.057333 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | mean168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | mean672 | 0.05 | 0.056667 | 0.056667 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | mean672 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | scan_multiscale | 0.05 | 0.046667 | 0.046667 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | scan_multiscale | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | mosum24 | 0.05 | 0.049667 | 0.049667 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | mosum24 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | mosum168 | 0.05 | 0.052667 | 0.052667 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | mosum168 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | ph_running | 0.05 | 0.058667 | 0.058667 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | ph_running | 0.005 | 0.005 | 0.005 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | clipped_cusum | 0.05 | 0.048333 | 0.048333 |  |  |
| 8e4da04a54a3f033 | null | oracle_profile | clipped_cusum | 0.005 | 0.005 | 0.005 |  |  |
| 8e4da04a54a3f033 | ramp | raw | cusum025 | 0.05 | 0 | 0.2975 | 0.2975 | 389.0 |
| 8e4da04a54a3f033 | ramp | raw | cusum025 | 0.005 | 0 | 0.26375 | 0.26375 | 416.0 |
| 8e4da04a54a3f033 | ramp | raw | cusum050 | 0.05 | 0 | 0.3175 | 0.3175 | 356.0 |
| 8e4da04a54a3f033 | ramp | raw | cusum050 | 0.005 | 0 | 0.27375 | 0.27375 | 390.0 |
| 8e4da04a54a3f033 | ramp | raw | ewma005 | 0.05 | 0 | 0.445 | 0.43625 | 282.0 |
| 8e4da04a54a3f033 | ramp | raw | ewma005 | 0.005 | 0 | 0.38 | 0.38 | 332.0 |
| 8e4da04a54a3f033 | ramp | raw | ewma020 | 0.05 | 0 | 0.37125 | 0.3625 | 342.0 |
| 8e4da04a54a3f033 | ramp | raw | ewma020 | 0.005 | 0 | 0.19625 | 0.19625 | 419.0 |
| 8e4da04a54a3f033 | ramp | raw | mean24 | 0.05 | 0 | 0.44 | 0.42875 | 298.0 |
| 8e4da04a54a3f033 | ramp | raw | mean24 | 0.005 | 0 | 0.36625 | 0.36625 | 346.0 |
| 8e4da04a54a3f033 | ramp | raw | mean168 | 0.05 | 0 | 0.44625 | 0.44125 | 263.0 |
| 8e4da04a54a3f033 | ramp | raw | mean168 | 0.005 | 0 | 0.415 | 0.415 | 295.5 |
| 8e4da04a54a3f033 | ramp | raw | mean672 | 0.05 | 0 | 0.30875 | 0.30875 | 491.0 |
| 8e4da04a54a3f033 | ramp | raw | mean672 | 0.005 | 0 | 0.27125 | 0.27125 | 491.0 |
| 8e4da04a54a3f033 | ramp | raw | scan_multiscale | 0.05 | 0 | 0.31625 | 0.31625 | 423.0 |
| 8e4da04a54a3f033 | ramp | raw | scan_multiscale | 0.005 | 0 | 0.2775 | 0.2775 | 458.0 |
| 8e4da04a54a3f033 | ramp | raw | mosum24 | 0.05 | 0 | 0.0675 | 0.0525 | 313.0 |
| 8e4da04a54a3f033 | ramp | raw | mosum24 | 0.005 | 0 | 0.00875 | 0.00875 | 303.0 |
| 8e4da04a54a3f033 | ramp | raw | mosum168 | 0.05 | 0 | 0.9525 | 0.9525 | 249.0 |
| 8e4da04a54a3f033 | ramp | raw | mosum168 | 0.005 | 0 | 0.72875 | 0.72875 | 299.0 |
| 8e4da04a54a3f033 | ramp | raw | ph_running | 0.05 | 0 | 0.99625 | 0.99625 | 324.0 |
| 8e4da04a54a3f033 | ramp | raw | ph_running | 0.005 | 0 | 0.965 | 0.965 | 379.0 |
| 8e4da04a54a3f033 | ramp | raw | clipped_cusum | 0.05 | 0 | 0.29875 | 0.29875 | 390.0 |
| 8e4da04a54a3f033 | ramp | raw | clipped_cusum | 0.005 | 0 | 0.265 | 0.265 | 419.0 |
| 8e4da04a54a3f033 | ramp | hour | cusum025 | 0.05 | 0 | 0.2975 | 0.2975 | 389.0 |
| 8e4da04a54a3f033 | ramp | hour | cusum025 | 0.005 | 0 | 0.26375 | 0.26375 | 416.0 |
| 8e4da04a54a3f033 | ramp | hour | cusum050 | 0.05 | 0 | 0.3175 | 0.3175 | 356.5 |
| 8e4da04a54a3f033 | ramp | hour | cusum050 | 0.005 | 0 | 0.2725 | 0.2725 | 389.5 |
| 8e4da04a54a3f033 | ramp | hour | ewma005 | 0.05 | 0 | 0.445 | 0.43625 | 282.0 |
| 8e4da04a54a3f033 | ramp | hour | ewma005 | 0.005 | 0 | 0.38 | 0.38 | 332.0 |
| 8e4da04a54a3f033 | ramp | hour | ewma020 | 0.05 | 0 | 0.3725 | 0.365 | 342.0 |
| 8e4da04a54a3f033 | ramp | hour | ewma020 | 0.005 | 0 | 0.19625 | 0.19625 | 422.0 |
| 8e4da04a54a3f033 | ramp | hour | mean24 | 0.05 | 0 | 0.44 | 0.42875 | 298.0 |
| 8e4da04a54a3f033 | ramp | hour | mean24 | 0.005 | 0 | 0.36625 | 0.36625 | 346.0 |
| 8e4da04a54a3f033 | ramp | hour | mean168 | 0.05 | 0 | 0.44625 | 0.44125 | 263.0 |
| 8e4da04a54a3f033 | ramp | hour | mean168 | 0.005 | 0 | 0.415 | 0.415 | 295.5 |
| 8e4da04a54a3f033 | ramp | hour | mean672 | 0.05 | 0 | 0.30875 | 0.30875 | 491.0 |
| 8e4da04a54a3f033 | ramp | hour | mean672 | 0.005 | 0 | 0.27125 | 0.27125 | 491.0 |
| 8e4da04a54a3f033 | ramp | hour | scan_multiscale | 0.05 | 0 | 0.31625 | 0.31625 | 423.0 |
| 8e4da04a54a3f033 | ramp | hour | scan_multiscale | 0.005 | 0 | 0.2775 | 0.2775 | 458.0 |
| 8e4da04a54a3f033 | ramp | hour | mosum24 | 0.05 | 0 | 0.0675 | 0.0525 | 313.0 |
| 8e4da04a54a3f033 | ramp | hour | mosum24 | 0.005 | 0 | 0.00875 | 0.00875 | 303.0 |
| 8e4da04a54a3f033 | ramp | hour | mosum168 | 0.05 | 0 | 0.9525 | 0.9525 | 249.0 |
| 8e4da04a54a3f033 | ramp | hour | mosum168 | 0.005 | 0 | 0.72875 | 0.72875 | 299.0 |
| 8e4da04a54a3f033 | ramp | hour | ph_running | 0.05 | 0 | 0.99625 | 0.99625 | 324.0 |
| 8e4da04a54a3f033 | ramp | hour | ph_running | 0.005 | 0 | 0.96375 | 0.96375 | 379.0 |
| 8e4da04a54a3f033 | ramp | hour | clipped_cusum | 0.05 | 0 | 0.2975 | 0.2975 | 390.0 |
| 8e4da04a54a3f033 | ramp | hour | clipped_cusum | 0.005 | 0 | 0.265 | 0.265 | 419.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | cusum025 | 0.05 | 0 | 0.29625 | 0.29625 | 389.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | cusum025 | 0.005 | 0 | 0.265 | 0.265 | 415.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | cusum050 | 0.05 | 0 | 0.31625 | 0.31625 | 357.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | cusum050 | 0.005 | 0 | 0.27375 | 0.27375 | 391.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | ewma005 | 0.05 | 0 | 0.445 | 0.435 | 280.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | ewma005 | 0.005 | 0 | 0.38 | 0.38 | 333.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | ewma020 | 0.05 | 0 | 0.37125 | 0.36375 | 341.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | ewma020 | 0.005 | 0 | 0.19 | 0.19 | 419.5 |
| 8e4da04a54a3f033 | ramp | fourier_short | mean24 | 0.05 | 0 | 0.44125 | 0.43 | 300.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | mean24 | 0.005 | 0 | 0.36375 | 0.36375 | 346.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | mean168 | 0.05 | 0 | 0.44625 | 0.44125 | 263.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | mean168 | 0.005 | 0 | 0.41375 | 0.41375 | 295.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | mean672 | 0.05 | 0 | 0.30875 | 0.30875 | 491.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | mean672 | 0.005 | 0 | 0.27125 | 0.27125 | 491.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | scan_multiscale | 0.05 | 0 | 0.31625 | 0.31625 | 423.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | scan_multiscale | 0.005 | 0 | 0.2775 | 0.2775 | 458.5 |
| 8e4da04a54a3f033 | ramp | fourier_short | mosum24 | 0.05 | 0 | 0.07 | 0.05625 | 308.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | mosum24 | 0.005 | 0 | 0.0075 | 0.0075 | 293.5 |
| 8e4da04a54a3f033 | ramp | fourier_short | mosum168 | 0.05 | 0 | 0.9525 | 0.9525 | 249.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | mosum168 | 0.005 | 0 | 0.72875 | 0.72875 | 299.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | ph_running | 0.05 | 0 | 0.995 | 0.995 | 324.5 |
| 8e4da04a54a3f033 | ramp | fourier_short | ph_running | 0.005 | 0 | 0.96375 | 0.96375 | 380.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | clipped_cusum | 0.05 | 0 | 0.2975 | 0.2975 | 391.0 |
| 8e4da04a54a3f033 | ramp | fourier_short | clipped_cusum | 0.005 | 0 | 0.26625 | 0.26625 | 418.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | cusum025 | 0.05 | 0 | 0.29625 | 0.29625 | 386.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | cusum025 | 0.005 | 0 | 0.26375 | 0.26375 | 413.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | cusum050 | 0.05 | 0 | 0.31625 | 0.31625 | 355.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | cusum050 | 0.005 | 0 | 0.2725 | 0.2725 | 386.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | ewma005 | 0.05 | 0 | 0.44375 | 0.4325 | 280.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | ewma005 | 0.005 | 0 | 0.37875 | 0.37875 | 322.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | ewma020 | 0.05 | 0 | 0.365 | 0.355 | 337.5 |
| 8e4da04a54a3f033 | ramp | fourier_covered | ewma020 | 0.005 | 0 | 0.1875 | 0.1875 | 414.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | mean24 | 0.05 | 0 | 0.435 | 0.4225 | 300.5 |
| 8e4da04a54a3f033 | ramp | fourier_covered | mean24 | 0.005 | 0 | 0.355 | 0.355 | 337.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | mean168 | 0.05 | 0 | 0.4425 | 0.43625 | 268.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | mean168 | 0.005 | 0 | 0.4125 | 0.4125 | 289.5 |
| 8e4da04a54a3f033 | ramp | fourier_covered | mean672 | 0.05 | 0 | 0.30625 | 0.30625 | 491.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | mean672 | 0.005 | 0 | 0.27 | 0.27 | 491.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | scan_multiscale | 0.05 | 0 | 0.31375 | 0.31375 | 421.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | scan_multiscale | 0.005 | 0 | 0.275 | 0.275 | 459.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | mosum24 | 0.05 | 0 | 0.07375 | 0.06 | 313.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | mosum24 | 0.005 | 0 | 0.00625 | 0.00625 | 267.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | mosum168 | 0.05 | 0 | 0.91875 | 0.91875 | 255.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | mosum168 | 0.005 | 0 | 0.6825 | 0.6825 | 308.5 |
| 8e4da04a54a3f033 | ramp | fourier_covered | ph_running | 0.05 | 0 | 0.9925 | 0.9925 | 339.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | ph_running | 0.005 | 0 | 0.92125 | 0.92125 | 384.0 |
| 8e4da04a54a3f033 | ramp | fourier_covered | clipped_cusum | 0.05 | 0 | 0.2975 | 0.2975 | 386.5 |
| 8e4da04a54a3f033 | ramp | fourier_covered | clipped_cusum | 0.005 | 0 | 0.26625 | 0.26625 | 415.0 |
| 8e4da04a54a3f033 | ramp | context | cusum025 | 0.05 | 0 | 1 | 0.9925 | 207.0 |
| 8e4da04a54a3f033 | ramp | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 239.0 |
| 8e4da04a54a3f033 | ramp | context | cusum050 | 0.05 | 0 | 1 | 0.99125 | 267.0 |
| 8e4da04a54a3f033 | ramp | context | cusum050 | 0.005 | 0 | 1 | 1.0 | 299.0 |
| 8e4da04a54a3f033 | ramp | context | ewma005 | 0.05 | 0 | 1 | 0.9925 | 240.0 |
| 8e4da04a54a3f033 | ramp | context | ewma005 | 0.005 | 0 | 1 | 1.0 | 311.0 |
| 8e4da04a54a3f033 | ramp | context | ewma020 | 0.05 | 0 | 0.945 | 0.93125 | 384.0 |
| 8e4da04a54a3f033 | ramp | context | ewma020 | 0.005 | 0 | 0.4075 | 0.4075 | 460.5 |
| 8e4da04a54a3f033 | ramp | context | mean24 | 0.05 | 0 | 1 | 0.9875 | 269.0 |
| 8e4da04a54a3f033 | ramp | context | mean24 | 0.005 | 0 | 0.99875 | 0.99875 | 347.0 |
| 8e4da04a54a3f033 | ramp | context | mean168 | 0.05 | 0 | 1 | 0.9975 | 193.0 |
| 8e4da04a54a3f033 | ramp | context | mean168 | 0.005 | 0 | 1 | 1.0 | 229.0 |
| 8e4da04a54a3f033 | ramp | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 8e4da04a54a3f033 | ramp | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 8e4da04a54a3f033 | ramp | context | scan_multiscale | 0.05 | 0 | 1 | 0.98875 | 217.0 |
| 8e4da04a54a3f033 | ramp | context | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 257.0 |
| 8e4da04a54a3f033 | ramp | context | mosum24 | 0.05 | 0 | 0.065 | 0.05125 | 353.0 |
| 8e4da04a54a3f033 | ramp | context | mosum24 | 0.005 | 0 | 0.00375 | 0.00375 | 253.0 |
| 8e4da04a54a3f033 | ramp | context | mosum168 | 0.05 | 0 | 1 | 1.0 | 223.0 |
| 8e4da04a54a3f033 | ramp | context | mosum168 | 0.005 | 0 | 0.9825 | 0.9825 | 284.0 |
| 8e4da04a54a3f033 | ramp | context | ph_running | 0.05 | 0 | 1 | 1.0 | 216.0 |
| 8e4da04a54a3f033 | ramp | context | ph_running | 0.005 | 0 | 1 | 1.0 | 267.0 |
| 8e4da04a54a3f033 | ramp | context | clipped_cusum | 0.05 | 0 | 1 | 0.99375 | 205.0 |
| 8e4da04a54a3f033 | ramp | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 238.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.9925 | 206.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 238.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.98875 | 266.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | cusum050 | 0.005 | 0 | 1 | 0.99875 | 300.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.99 | 235.5 |
| 8e4da04a54a3f033 | ramp | oracle_profile | ewma005 | 0.005 | 0 | 1 | 1.0 | 313.5 |
| 8e4da04a54a3f033 | ramp | oracle_profile | ewma020 | 0.05 | 0 | 0.94375 | 0.93125 | 384.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | ewma020 | 0.005 | 0 | 0.425 | 0.425 | 460.5 |
| 8e4da04a54a3f033 | ramp | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.9875 | 267.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | mean24 | 0.005 | 0 | 1 | 1.0 | 348.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.9975 | 192.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 229.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.98875 | 217.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 255.5 |
| 8e4da04a54a3f033 | ramp | oracle_profile | mosum24 | 0.05 | 0 | 0.0625 | 0.04875 | 355.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | mosum24 | 0.005 | 0 | 0.00375 | 0.00375 | 253.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | mosum168 | 0.05 | 0 | 1 | 1.0 | 223.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | mosum168 | 0.005 | 0 | 0.9825 | 0.9825 | 284.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 216.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 266.5 |
| 8e4da04a54a3f033 | ramp | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.9925 | 205.0 |
| 8e4da04a54a3f033 | ramp | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 236.0 |
| 8e4da04a54a3f033 | step_mid | raw | cusum025 | 0.05 | 0 | 0.28875 | 0.28875 | 335.0 |
| 8e4da04a54a3f033 | step_mid | raw | cusum025 | 0.005 | 0 | 0.26625 | 0.26625 | 370.0 |
| 8e4da04a54a3f033 | step_mid | raw | cusum050 | 0.05 | 0 | 0.30125 | 0.30125 | 274.0 |
| 8e4da04a54a3f033 | step_mid | raw | cusum050 | 0.005 | 0 | 0.2675 | 0.2675 | 318.0 |
| 8e4da04a54a3f033 | step_mid | raw | ewma005 | 0.05 | 0 | 0.32375 | 0.3175 | 49.0 |
| 8e4da04a54a3f033 | step_mid | raw | ewma005 | 0.005 | 0 | 0.265 | 0.265 | 88.0 |
| 8e4da04a54a3f033 | step_mid | raw | ewma020 | 0.05 | 0 | 0.295 | 0.28875 | 131.0 |
| 8e4da04a54a3f033 | step_mid | raw | ewma020 | 0.005 | 0 | 0.1 | 0.1 | 210.5 |
| 8e4da04a54a3f033 | step_mid | raw | mean24 | 0.05 | 0 | 0.325 | 0.31375 | 51.0 |
| 8e4da04a54a3f033 | step_mid | raw | mean24 | 0.005 | 0 | 0.2525 | 0.2525 | 111.5 |
| 8e4da04a54a3f033 | step_mid | raw | mean168 | 0.05 | 0 | 0.34 | 0.33625 | 83.0 |
| 8e4da04a54a3f033 | step_mid | raw | mean168 | 0.005 | 0 | 0.31 | 0.31 | 106.5 |
| 8e4da04a54a3f033 | step_mid | raw | mean672 | 0.05 | 0 | 0.29375 | 0.29375 | 491.0 |
| 8e4da04a54a3f033 | step_mid | raw | mean672 | 0.005 | 0 | 0.27125 | 0.27125 | 491.0 |
| 8e4da04a54a3f033 | step_mid | raw | scan_multiscale | 0.05 | 0 | 0.29375 | 0.29375 | 298.0 |
| 8e4da04a54a3f033 | step_mid | raw | scan_multiscale | 0.005 | 0 | 0.27125 | 0.27125 | 403.0 |
| 8e4da04a54a3f033 | step_mid | raw | mosum24 | 0.05 | 0 | 0.165 | 0.15875 | 22.0 |
| 8e4da04a54a3f033 | step_mid | raw | mosum24 | 0.005 | 0 | 0.02375 | 0.0225 | 23.0 |
| 8e4da04a54a3f033 | step_mid | raw | mosum168 | 0.05 | 0 | 0.97 | 0.97 | 155.0 |
| 8e4da04a54a3f033 | step_mid | raw | mosum168 | 0.005 | 0 | 0.855 | 0.855 | 155.0 |
| 8e4da04a54a3f033 | step_mid | raw | ph_running | 0.05 | 0 | 0.815 | 0.815 | 180.0 |
| 8e4da04a54a3f033 | step_mid | raw | ph_running | 0.005 | 0 | 0.62875 | 0.62875 | 264.0 |
| 8e4da04a54a3f033 | step_mid | raw | clipped_cusum | 0.05 | 0 | 0.28875 | 0.28875 | 338.0 |
| 8e4da04a54a3f033 | step_mid | raw | clipped_cusum | 0.005 | 0 | 0.26625 | 0.26625 | 371.0 |
| 8e4da04a54a3f033 | step_mid | hour | cusum025 | 0.05 | 0 | 0.28875 | 0.28875 | 336.0 |
| 8e4da04a54a3f033 | step_mid | hour | cusum025 | 0.005 | 0 | 0.26625 | 0.26625 | 370.0 |
| 8e4da04a54a3f033 | step_mid | hour | cusum050 | 0.05 | 0 | 0.30125 | 0.30125 | 275.0 |
| 8e4da04a54a3f033 | step_mid | hour | cusum050 | 0.005 | 0 | 0.2675 | 0.2675 | 318.5 |
| 8e4da04a54a3f033 | step_mid | hour | ewma005 | 0.05 | 0 | 0.32625 | 0.32 | 49.5 |
| 8e4da04a54a3f033 | step_mid | hour | ewma005 | 0.005 | 0 | 0.2675 | 0.2675 | 88.5 |
| 8e4da04a54a3f033 | step_mid | hour | ewma020 | 0.05 | 0 | 0.2925 | 0.28625 | 131.0 |
| 8e4da04a54a3f033 | step_mid | hour | ewma020 | 0.005 | 0 | 0.1 | 0.1 | 210.5 |
| 8e4da04a54a3f033 | step_mid | hour | mean24 | 0.05 | 0 | 0.32375 | 0.3125 | 51.0 |
| 8e4da04a54a3f033 | step_mid | hour | mean24 | 0.005 | 0 | 0.2525 | 0.2525 | 111.5 |
| 8e4da04a54a3f033 | step_mid | hour | mean168 | 0.05 | 0 | 0.34 | 0.33625 | 83.0 |
| 8e4da04a54a3f033 | step_mid | hour | mean168 | 0.005 | 0 | 0.31 | 0.31 | 106.5 |
| 8e4da04a54a3f033 | step_mid | hour | mean672 | 0.05 | 0 | 0.29375 | 0.29375 | 491.0 |
| 8e4da04a54a3f033 | step_mid | hour | mean672 | 0.005 | 0 | 0.27125 | 0.27125 | 491.0 |
| 8e4da04a54a3f033 | step_mid | hour | scan_multiscale | 0.05 | 0 | 0.29375 | 0.29375 | 298.0 |
| 8e4da04a54a3f033 | step_mid | hour | scan_multiscale | 0.005 | 0 | 0.27125 | 0.27125 | 403.0 |
| 8e4da04a54a3f033 | step_mid | hour | mosum24 | 0.05 | 0 | 0.165 | 0.15875 | 22.0 |
| 8e4da04a54a3f033 | step_mid | hour | mosum24 | 0.005 | 0 | 0.02375 | 0.0225 | 23.0 |
| 8e4da04a54a3f033 | step_mid | hour | mosum168 | 0.05 | 0 | 0.97 | 0.97 | 155.0 |
| 8e4da04a54a3f033 | step_mid | hour | mosum168 | 0.005 | 0 | 0.855 | 0.855 | 155.0 |
| 8e4da04a54a3f033 | step_mid | hour | ph_running | 0.05 | 0 | 0.815 | 0.815 | 179.5 |
| 8e4da04a54a3f033 | step_mid | hour | ph_running | 0.005 | 0 | 0.62875 | 0.62875 | 264.0 |
| 8e4da04a54a3f033 | step_mid | hour | clipped_cusum | 0.05 | 0 | 0.28875 | 0.28875 | 337.0 |
| 8e4da04a54a3f033 | step_mid | hour | clipped_cusum | 0.005 | 0 | 0.26625 | 0.26625 | 371.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | cusum025 | 0.05 | 0 | 0.28875 | 0.28875 | 337.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | cusum025 | 0.005 | 0 | 0.26625 | 0.26625 | 370.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | cusum050 | 0.05 | 0 | 0.29875 | 0.29875 | 275.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | cusum050 | 0.005 | 0 | 0.2675 | 0.2675 | 319.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | ewma005 | 0.05 | 0 | 0.32375 | 0.31875 | 48.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | ewma005 | 0.005 | 0 | 0.27 | 0.27 | 89.5 |
| 8e4da04a54a3f033 | step_mid | fourier_short | ewma020 | 0.05 | 0 | 0.2875 | 0.27875 | 131.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | ewma020 | 0.005 | 0 | 0.0925 | 0.0925 | 210.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | mean24 | 0.05 | 0 | 0.3225 | 0.31 | 48.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | mean24 | 0.005 | 0 | 0.2575 | 0.2575 | 108.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | mean168 | 0.05 | 0 | 0.34 | 0.33625 | 83.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | mean168 | 0.005 | 0 | 0.31 | 0.31 | 106.5 |
| 8e4da04a54a3f033 | step_mid | fourier_short | mean672 | 0.05 | 0 | 0.29375 | 0.29375 | 491.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | mean672 | 0.005 | 0 | 0.27125 | 0.27125 | 491.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | scan_multiscale | 0.05 | 0 | 0.29375 | 0.29375 | 298.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | scan_multiscale | 0.005 | 0 | 0.27125 | 0.27125 | 404.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | mosum24 | 0.05 | 0 | 0.1625 | 0.15875 | 22.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | mosum24 | 0.005 | 0 | 0.025 | 0.02375 | 22.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | mosum168 | 0.05 | 0 | 0.97 | 0.97 | 155.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | mosum168 | 0.005 | 0 | 0.855 | 0.855 | 155.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | ph_running | 0.05 | 0 | 0.81 | 0.81 | 180.5 |
| 8e4da04a54a3f033 | step_mid | fourier_short | ph_running | 0.005 | 0 | 0.63 | 0.63 | 266.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | clipped_cusum | 0.05 | 0 | 0.28875 | 0.28875 | 338.0 |
| 8e4da04a54a3f033 | step_mid | fourier_short | clipped_cusum | 0.005 | 0 | 0.26625 | 0.26625 | 370.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 0.28875 | 0.28875 | 333.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | cusum025 | 0.005 | 0 | 0.26625 | 0.26625 | 368.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | cusum050 | 0.05 | 0 | 0.30125 | 0.30125 | 272.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | cusum050 | 0.005 | 0 | 0.26875 | 0.26875 | 315.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | ewma005 | 0.05 | 0 | 0.32375 | 0.31875 | 49.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | ewma005 | 0.005 | 0 | 0.2675 | 0.2675 | 88.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | ewma020 | 0.05 | 0 | 0.29 | 0.28125 | 131.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | ewma020 | 0.005 | 0 | 0.09875 | 0.09875 | 214.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | mean24 | 0.05 | 0 | 0.32375 | 0.3125 | 45.5 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | mean24 | 0.005 | 0 | 0.25 | 0.25 | 105.5 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | mean168 | 0.05 | 0 | 0.3375 | 0.33625 | 86.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | mean168 | 0.005 | 0 | 0.3075 | 0.3075 | 103.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | mean672 | 0.05 | 0 | 0.29375 | 0.29375 | 491.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | mean672 | 0.005 | 0 | 0.27125 | 0.27125 | 491.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | scan_multiscale | 0.05 | 0 | 0.29375 | 0.29375 | 295.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | scan_multiscale | 0.005 | 0 | 0.27125 | 0.27125 | 371.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | mosum24 | 0.05 | 0 | 0.17 | 0.165 | 23.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | mosum24 | 0.005 | 0 | 0.025 | 0.02375 | 22.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | mosum168 | 0.05 | 0 | 0.95375 | 0.95375 | 155.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | mosum168 | 0.005 | 0 | 0.8075 | 0.8075 | 155.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | ph_running | 0.05 | 0 | 0.745 | 0.745 | 191.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | ph_running | 0.005 | 0 | 0.59125 | 0.59125 | 274.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | clipped_cusum | 0.05 | 0 | 0.28875 | 0.28875 | 335.0 |
| 8e4da04a54a3f033 | step_mid | fourier_covered | clipped_cusum | 0.005 | 0 | 0.26625 | 0.26625 | 368.0 |
| 8e4da04a54a3f033 | step_mid | context | cusum025 | 0.05 | 0 | 1 | 0.99125 | 45.0 |
| 8e4da04a54a3f033 | step_mid | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 63.0 |
| 8e4da04a54a3f033 | step_mid | context | cusum050 | 0.05 | 0 | 1 | 0.995 | 61.0 |
| 8e4da04a54a3f033 | step_mid | context | cusum050 | 0.005 | 0 | 0.99875 | 0.99875 | 91.0 |
| 8e4da04a54a3f033 | step_mid | context | ewma005 | 0.05 | 0 | 1 | 0.99375 | 56.0 |
| 8e4da04a54a3f033 | step_mid | context | ewma005 | 0.005 | 0 | 0.98125 | 0.98125 | 119.0 |
| 8e4da04a54a3f033 | step_mid | context | ewma020 | 0.05 | 0 | 0.69625 | 0.6875 | 191.0 |
| 8e4da04a54a3f033 | step_mid | context | ewma020 | 0.005 | 0 | 0.13875 | 0.13875 | 236.0 |
| 8e4da04a54a3f033 | step_mid | context | mean24 | 0.05 | 0 | 0.99875 | 0.99 | 67.0 |
| 8e4da04a54a3f033 | step_mid | context | mean24 | 0.005 | 0 | 0.8475 | 0.8475 | 153.0 |
| 8e4da04a54a3f033 | step_mid | context | mean168 | 0.05 | 0 | 1 | 0.99375 | 68.0 |
| 8e4da04a54a3f033 | step_mid | context | mean168 | 0.005 | 0 | 1 | 1.0 | 91.0 |
| 8e4da04a54a3f033 | step_mid | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 8e4da04a54a3f033 | step_mid | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 8e4da04a54a3f033 | step_mid | context | scan_multiscale | 0.05 | 0 | 1 | 0.99375 | 54.0 |
| 8e4da04a54a3f033 | step_mid | context | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 72.0 |
| 8e4da04a54a3f033 | step_mid | context | mosum24 | 0.05 | 0 | 0.17625 | 0.1675 | 22.0 |
| 8e4da04a54a3f033 | step_mid | context | mosum24 | 0.005 | 0 | 0.02125 | 0.02 | 23.0 |
| 8e4da04a54a3f033 | step_mid | context | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| 8e4da04a54a3f033 | step_mid | context | mosum168 | 0.005 | 0 | 0.9825 | 0.9825 | 155.0 |
| 8e4da04a54a3f033 | step_mid | context | ph_running | 0.05 | 0 | 1 | 1.0 | 72.0 |
| 8e4da04a54a3f033 | step_mid | context | ph_running | 0.005 | 0 | 1 | 1.0 | 120.0 |
| 8e4da04a54a3f033 | step_mid | context | clipped_cusum | 0.05 | 0 | 1 | 0.99 | 43.0 |
| 8e4da04a54a3f033 | step_mid | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 61.5 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.99125 | 44.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 62.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.995 | 61.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | cusum050 | 0.005 | 0 | 1 | 1.0 | 91.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.9925 | 55.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | ewma005 | 0.005 | 0 | 0.9775 | 0.9775 | 120.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | ewma020 | 0.05 | 0 | 0.69125 | 0.6825 | 195.5 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | ewma020 | 0.005 | 0 | 0.13625 | 0.13625 | 240.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.99 | 65.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | mean24 | 0.005 | 0 | 0.84125 | 0.84125 | 158.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.99625 | 67.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 90.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.99375 | 54.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 71.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | mosum24 | 0.05 | 0 | 0.17625 | 0.1675 | 22.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | mosum24 | 0.005 | 0 | 0.02125 | 0.02 | 23.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | mosum168 | 0.005 | 0 | 0.9825 | 0.9825 | 155.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 72.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 119.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.99 | 42.0 |
| 8e4da04a54a3f033 | step_mid | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 60.0 |
| 5e2a722e582cd0ac | step_mid | raw | cusum025 | 0.05 | 0 | 1 | 0.98375 | 46.0 |
| 5e2a722e582cd0ac | step_mid | raw | cusum025 | 0.005 | 0 | 1 | 1.0 | 69.0 |
| 5e2a722e582cd0ac | step_mid | raw | cusum050 | 0.05 | 0 | 0.9875 | 0.97625 | 94.0 |
| 5e2a722e582cd0ac | step_mid | raw | cusum050 | 0.005 | 0 | 0.93125 | 0.93125 | 139.0 |
| 5e2a722e582cd0ac | step_mid | raw | ewma005 | 0.05 | 0 | 1 | 0.98625 | 55.0 |
| 5e2a722e582cd0ac | step_mid | raw | ewma005 | 0.005 | 0 | 0.9875 | 0.9875 | 114.5 |
| 5e2a722e582cd0ac | step_mid | raw | ewma020 | 0.05 | 0 | 0.6125 | 0.5975 | 203.5 |
| 5e2a722e582cd0ac | step_mid | raw | ewma020 | 0.005 | 0 | 0.185 | 0.18375 | 237.0 |
| 5e2a722e582cd0ac | step_mid | raw | mean24 | 0.05 | 0 | 1 | 0.99 | 61.0 |
| 5e2a722e582cd0ac | step_mid | raw | mean24 | 0.005 | 0 | 0.85625 | 0.85375 | 170.0 |
| 5e2a722e582cd0ac | step_mid | raw | mean168 | 0.05 | 0 | 1 | 0.9975 | 68.0 |
| 5e2a722e582cd0ac | step_mid | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 90.0 |
| 5e2a722e582cd0ac | step_mid | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | step_mid | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | step_mid | raw | scan_multiscale | 0.05 | 0 | 1 | 0.99125 | 53.0 |
| 5e2a722e582cd0ac | step_mid | raw | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 71.0 |
| 5e2a722e582cd0ac | step_mid | raw | mosum24 | 0.05 | 0 | 0.1675 | 0.155 | 23.0 |
| 5e2a722e582cd0ac | step_mid | raw | mosum24 | 0.005 | 0 | 0.02625 | 0.02625 | 22.0 |
| 5e2a722e582cd0ac | step_mid | raw | mosum168 | 0.05 | 0 | 1 | 1.0 | 155.0 |
| 5e2a722e582cd0ac | step_mid | raw | mosum168 | 0.005 | 0 | 0.97 | 0.97 | 155.0 |
| 5e2a722e582cd0ac | step_mid | raw | ph_running | 0.05 | 0 | 1 | 0.99875 | 78.0 |
| 5e2a722e582cd0ac | step_mid | raw | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 129.0 |
| 5e2a722e582cd0ac | step_mid | raw | clipped_cusum | 0.05 | 0 | 1 | 0.9875 | 45.0 |
| 5e2a722e582cd0ac | step_mid | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 67.0 |
| 5e2a722e582cd0ac | step_mid | hour | cusum025 | 0.05 | 0 | 1 | 0.99125 | 44.0 |
| 5e2a722e582cd0ac | step_mid | hour | cusum025 | 0.005 | 0 | 1 | 1.0 | 67.0 |
| 5e2a722e582cd0ac | step_mid | hour | cusum050 | 0.05 | 0 | 1 | 0.98875 | 60.0 |
| 5e2a722e582cd0ac | step_mid | hour | cusum050 | 0.005 | 0 | 0.99625 | 0.995 | 90.0 |
| 5e2a722e582cd0ac | step_mid | hour | ewma005 | 0.05 | 0 | 1 | 0.98625 | 52.0 |
| 5e2a722e582cd0ac | step_mid | hour | ewma005 | 0.005 | 0 | 0.98125 | 0.98125 | 112.0 |
| 5e2a722e582cd0ac | step_mid | hour | ewma020 | 0.05 | 0 | 0.65875 | 0.645 | 195.5 |
| 5e2a722e582cd0ac | step_mid | hour | ewma020 | 0.005 | 0 | 0.195 | 0.19375 | 230.0 |
| 5e2a722e582cd0ac | step_mid | hour | mean24 | 0.05 | 0 | 1 | 0.99 | 62.0 |
| 5e2a722e582cd0ac | step_mid | hour | mean24 | 0.005 | 0 | 0.8525 | 0.85125 | 170.0 |
| 5e2a722e582cd0ac | step_mid | hour | mean168 | 0.05 | 0 | 1 | 0.9975 | 68.0 |
| 5e2a722e582cd0ac | step_mid | hour | mean168 | 0.005 | 0 | 1 | 1.0 | 91.5 |
| 5e2a722e582cd0ac | step_mid | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | step_mid | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | step_mid | hour | scan_multiscale | 0.05 | 0 | 1 | 0.9925 | 53.0 |
| 5e2a722e582cd0ac | step_mid | hour | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 72.0 |
| 5e2a722e582cd0ac | step_mid | hour | mosum24 | 0.05 | 0 | 0.16875 | 0.15625 | 24.0 |
| 5e2a722e582cd0ac | step_mid | hour | mosum24 | 0.005 | 0 | 0.0325 | 0.0325 | 22.0 |
| 5e2a722e582cd0ac | step_mid | hour | mosum168 | 0.05 | 0 | 1 | 1.0 | 155.0 |
| 5e2a722e582cd0ac | step_mid | hour | mosum168 | 0.005 | 0 | 0.9675 | 0.9675 | 155.0 |
| 5e2a722e582cd0ac | step_mid | hour | ph_running | 0.05 | 0 | 1 | 1.0 | 75.0 |
| 5e2a722e582cd0ac | step_mid | hour | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 127.0 |
| 5e2a722e582cd0ac | step_mid | hour | clipped_cusum | 0.05 | 0 | 1 | 0.9925 | 43.0 |
| 5e2a722e582cd0ac | step_mid | hour | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 66.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | cusum025 | 0.05 | 0 | 1 | 0.99375 | 45.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | cusum025 | 0.005 | 0 | 1 | 1.0 | 68.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | cusum050 | 0.05 | 0 | 1 | 0.9875 | 61.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | cusum050 | 0.005 | 0 | 0.9975 | 0.99625 | 92.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | ewma005 | 0.05 | 0 | 1 | 0.985 | 53.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | ewma005 | 0.005 | 0 | 0.97375 | 0.97375 | 113.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | ewma020 | 0.05 | 0 | 0.6575 | 0.6425 | 197.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | ewma020 | 0.005 | 0 | 0.20625 | 0.205 | 240.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | mean24 | 0.05 | 0 | 0.99875 | 0.98875 | 63.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | mean24 | 0.005 | 0 | 0.79625 | 0.79625 | 183.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | mean168 | 0.05 | 0 | 1 | 0.9975 | 68.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | mean168 | 0.005 | 0 | 1 | 1.0 | 91.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | scan_multiscale | 0.05 | 0 | 1 | 0.99125 | 54.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 75.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | mosum24 | 0.05 | 0 | 0.15125 | 0.14125 | 24.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | mosum24 | 0.005 | 0 | 0.02875 | 0.02875 | 23.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | mosum168 | 0.05 | 0 | 1 | 1.0 | 155.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | mosum168 | 0.005 | 0 | 0.9675 | 0.9675 | 155.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | ph_running | 0.05 | 0 | 1 | 1.0 | 74.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 129.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | clipped_cusum | 0.05 | 0 | 1 | 0.99625 | 44.0 |
| 5e2a722e582cd0ac | step_mid | fourier_short | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 65.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 1 | 0.99375 | 45.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | cusum025 | 0.005 | 0 | 1 | 1.0 | 68.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | cusum050 | 0.05 | 0 | 1 | 0.9875 | 61.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | cusum050 | 0.005 | 0 | 0.9975 | 0.99625 | 92.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | ewma005 | 0.05 | 0 | 1 | 0.985 | 53.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | ewma005 | 0.005 | 0 | 0.97375 | 0.97375 | 113.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | ewma020 | 0.05 | 0 | 0.6575 | 0.6425 | 197.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | ewma020 | 0.005 | 0 | 0.20625 | 0.205 | 240.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | mean24 | 0.05 | 0 | 0.99875 | 0.98875 | 63.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | mean24 | 0.005 | 0 | 0.79625 | 0.79625 | 183.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | mean168 | 0.05 | 0 | 1 | 0.9975 | 68.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | mean168 | 0.005 | 0 | 1 | 1.0 | 91.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | scan_multiscale | 0.05 | 0 | 1 | 0.99125 | 54.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 75.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | mosum24 | 0.05 | 0 | 0.15125 | 0.14125 | 24.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | mosum24 | 0.005 | 0 | 0.02875 | 0.02875 | 23.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | mosum168 | 0.05 | 0 | 1 | 1.0 | 155.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | mosum168 | 0.005 | 0 | 0.9675 | 0.9675 | 155.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | ph_running | 0.05 | 0 | 1 | 1.0 | 74.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 129.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | clipped_cusum | 0.05 | 0 | 1 | 0.99625 | 44.0 |
| 5e2a722e582cd0ac | step_mid | fourier_covered | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 65.0 |
| 5e2a722e582cd0ac | step_mid | context | cusum025 | 0.05 | 0 | 1 | 0.9925 | 43.0 |
| 5e2a722e582cd0ac | step_mid | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 66.0 |
| 5e2a722e582cd0ac | step_mid | context | cusum050 | 0.05 | 0 | 1 | 0.98625 | 59.0 |
| 5e2a722e582cd0ac | step_mid | context | cusum050 | 0.005 | 0 | 0.99875 | 0.9975 | 89.0 |
| 5e2a722e582cd0ac | step_mid | context | ewma005 | 0.05 | 0 | 1 | 0.98625 | 51.0 |
| 5e2a722e582cd0ac | step_mid | context | ewma005 | 0.005 | 0 | 0.985 | 0.985 | 105.0 |
| 5e2a722e582cd0ac | step_mid | context | ewma020 | 0.05 | 0 | 0.65375 | 0.64125 | 199.0 |
| 5e2a722e582cd0ac | step_mid | context | ewma020 | 0.005 | 0 | 0.2125 | 0.21125 | 220.0 |
| 5e2a722e582cd0ac | step_mid | context | mean24 | 0.05 | 0 | 1 | 0.98875 | 60.0 |
| 5e2a722e582cd0ac | step_mid | context | mean24 | 0.005 | 0 | 0.84375 | 0.8425 | 176.0 |
| 5e2a722e582cd0ac | step_mid | context | mean168 | 0.05 | 0 | 1 | 0.99875 | 68.0 |
| 5e2a722e582cd0ac | step_mid | context | mean168 | 0.005 | 0 | 1 | 1.0 | 91.0 |
| 5e2a722e582cd0ac | step_mid | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | step_mid | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | step_mid | context | scan_multiscale | 0.05 | 0 | 1 | 0.99125 | 52.0 |
| 5e2a722e582cd0ac | step_mid | context | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 72.0 |
| 5e2a722e582cd0ac | step_mid | context | mosum24 | 0.05 | 0 | 0.1825 | 0.1675 | 23.0 |
| 5e2a722e582cd0ac | step_mid | context | mosum24 | 0.005 | 0 | 0.0325 | 0.0325 | 20.5 |
| 5e2a722e582cd0ac | step_mid | context | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| 5e2a722e582cd0ac | step_mid | context | mosum168 | 0.005 | 0 | 0.96125 | 0.96125 | 155.0 |
| 5e2a722e582cd0ac | step_mid | context | ph_running | 0.05 | 0 | 1 | 1.0 | 74.0 |
| 5e2a722e582cd0ac | step_mid | context | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 121.0 |
| 5e2a722e582cd0ac | step_mid | context | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 42.0 |
| 5e2a722e582cd0ac | step_mid | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 64.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.99125 | 43.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 66.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.98625 | 59.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | cusum050 | 0.005 | 0 | 0.9975 | 0.99625 | 90.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.98625 | 52.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | ewma005 | 0.005 | 0 | 0.98125 | 0.98125 | 106.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | ewma020 | 0.05 | 0 | 0.6575 | 0.645 | 193.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | ewma020 | 0.005 | 0 | 0.21 | 0.20875 | 220.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.98875 | 60.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | mean24 | 0.005 | 0 | 0.84 | 0.83875 | 176.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.99875 | 68.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 91.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.99125 | 52.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 72.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | mosum24 | 0.05 | 0 | 0.18 | 0.165 | 23.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | mosum24 | 0.005 | 0 | 0.0325 | 0.0325 | 20.5 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | mosum168 | 0.005 | 0 | 0.96 | 0.96 | 155.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 74.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 121.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 42.0 |
| 5e2a722e582cd0ac | step_mid | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 64.0 |
| 5e2a722e582cd0ac | null | raw | cusum025 | 0.05 | 0.053 | 0.053 |  |  |
| 5e2a722e582cd0ac | null | raw | cusum025 | 0.005 | 0.003 | 0.003 |  |  |
| 5e2a722e582cd0ac | null | raw | cusum050 | 0.05 | 0.045 | 0.045 |  |  |
| 5e2a722e582cd0ac | null | raw | cusum050 | 0.005 | 0.005 | 0.005 |  |  |
| 5e2a722e582cd0ac | null | raw | ewma005 | 0.05 | 0.045667 | 0.045667 |  |  |
| 5e2a722e582cd0ac | null | raw | ewma005 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 5e2a722e582cd0ac | null | raw | ewma020 | 0.05 | 0.041333 | 0.041333 |  |  |
| 5e2a722e582cd0ac | null | raw | ewma020 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 5e2a722e582cd0ac | null | raw | mean24 | 0.05 | 0.052 | 0.052 |  |  |
| 5e2a722e582cd0ac | null | raw | mean24 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 5e2a722e582cd0ac | null | raw | mean168 | 0.05 | 0.045667 | 0.045667 |  |  |
| 5e2a722e582cd0ac | null | raw | mean168 | 0.005 | 0.003 | 0.003 |  |  |
| 5e2a722e582cd0ac | null | raw | mean672 | 0.05 | 0.048333 | 0.048333 |  |  |
| 5e2a722e582cd0ac | null | raw | mean672 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 5e2a722e582cd0ac | null | raw | scan_multiscale | 0.05 | 0.054 | 0.054 |  |  |
| 5e2a722e582cd0ac | null | raw | scan_multiscale | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 5e2a722e582cd0ac | null | raw | mosum24 | 0.05 | 0.052 | 0.052 |  |  |
| 5e2a722e582cd0ac | null | raw | mosum24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 5e2a722e582cd0ac | null | raw | mosum168 | 0.05 | 0.05 | 0.05 |  |  |
| 5e2a722e582cd0ac | null | raw | mosum168 | 0.005 | 0.006 | 0.006 |  |  |
| 5e2a722e582cd0ac | null | raw | ph_running | 0.05 | 0.041 | 0.041 |  |  |
| 5e2a722e582cd0ac | null | raw | ph_running | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 5e2a722e582cd0ac | null | raw | clipped_cusum | 0.05 | 0.052 | 0.052 |  |  |
| 5e2a722e582cd0ac | null | raw | clipped_cusum | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 5e2a722e582cd0ac | null | hour | cusum025 | 0.05 | 0.051333 | 0.051333 |  |  |
| 5e2a722e582cd0ac | null | hour | cusum025 | 0.005 | 0.004 | 0.004 |  |  |
| 5e2a722e582cd0ac | null | hour | cusum050 | 0.05 | 0.049333 | 0.049333 |  |  |
| 5e2a722e582cd0ac | null | hour | cusum050 | 0.005 | 0.006 | 0.006 |  |  |
| 5e2a722e582cd0ac | null | hour | ewma005 | 0.05 | 0.048333 | 0.048333 |  |  |
| 5e2a722e582cd0ac | null | hour | ewma005 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 5e2a722e582cd0ac | null | hour | ewma020 | 0.05 | 0.047333 | 0.047333 |  |  |
| 5e2a722e582cd0ac | null | hour | ewma020 | 0.005 | 0.006 | 0.006 |  |  |
| 5e2a722e582cd0ac | null | hour | mean24 | 0.05 | 0.052333 | 0.052333 |  |  |
| 5e2a722e582cd0ac | null | hour | mean24 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 5e2a722e582cd0ac | null | hour | mean168 | 0.05 | 0.048667 | 0.048667 |  |  |
| 5e2a722e582cd0ac | null | hour | mean168 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 5e2a722e582cd0ac | null | hour | mean672 | 0.05 | 0.049 | 0.049 |  |  |
| 5e2a722e582cd0ac | null | hour | mean672 | 0.005 | 0.005 | 0.005 |  |  |
| 5e2a722e582cd0ac | null | hour | scan_multiscale | 0.05 | 0.054 | 0.054 |  |  |
| 5e2a722e582cd0ac | null | hour | scan_multiscale | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 5e2a722e582cd0ac | null | hour | mosum24 | 0.05 | 0.048667 | 0.048667 |  |  |
| 5e2a722e582cd0ac | null | hour | mosum24 | 0.005 | 0.008 | 0.008 |  |  |
| 5e2a722e582cd0ac | null | hour | mosum168 | 0.05 | 0.052 | 0.052 |  |  |
| 5e2a722e582cd0ac | null | hour | mosum168 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 5e2a722e582cd0ac | null | hour | ph_running | 0.05 | 0.044667 | 0.044667 |  |  |
| 5e2a722e582cd0ac | null | hour | ph_running | 0.005 | 0.002 | 0.002 |  |  |
| 5e2a722e582cd0ac | null | hour | clipped_cusum | 0.05 | 0.050333 | 0.050333 |  |  |
| 5e2a722e582cd0ac | null | hour | clipped_cusum | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | cusum025 | 0.05 | 0.051333 | 0.051333 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | cusum025 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | cusum050 | 0.05 | 0.049 | 0.049 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | cusum050 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | ewma005 | 0.05 | 0.051333 | 0.051333 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | ewma005 | 0.005 | 0.005 | 0.005 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | ewma020 | 0.05 | 0.046333 | 0.046333 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | ewma020 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | mean24 | 0.05 | 0.053333 | 0.053333 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | mean24 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | mean168 | 0.05 | 0.049667 | 0.049667 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | mean168 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | mean672 | 0.05 | 0.049 | 0.049 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | mean672 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | scan_multiscale | 0.05 | 0.053333 | 0.053333 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | scan_multiscale | 0.005 | 0.003 | 0.003 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | mosum24 | 0.05 | 0.046 | 0.046 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | mosum24 | 0.005 | 0.007 | 0.007 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | mosum168 | 0.05 | 0.052333 | 0.052333 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | mosum168 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | ph_running | 0.05 | 0.048333 | 0.048333 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | ph_running | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | clipped_cusum | 0.05 | 0.048 | 0.048 |  |  |
| 5e2a722e582cd0ac | null | fourier_short | clipped_cusum | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | cusum025 | 0.05 | 0.051333 | 0.051333 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | cusum025 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | cusum050 | 0.05 | 0.049 | 0.049 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | cusum050 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | ewma005 | 0.05 | 0.051333 | 0.051333 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | ewma005 | 0.005 | 0.005 | 0.005 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | ewma020 | 0.05 | 0.046333 | 0.046333 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | ewma020 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | mean24 | 0.05 | 0.053333 | 0.053333 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | mean24 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | mean168 | 0.05 | 0.049667 | 0.049667 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | mean168 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | mean672 | 0.05 | 0.049 | 0.049 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | mean672 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | scan_multiscale | 0.05 | 0.053333 | 0.053333 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | scan_multiscale | 0.005 | 0.003 | 0.003 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | mosum24 | 0.05 | 0.046 | 0.046 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | mosum24 | 0.005 | 0.007 | 0.007 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | mosum168 | 0.05 | 0.052333 | 0.052333 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | mosum168 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | ph_running | 0.05 | 0.048333 | 0.048333 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | ph_running | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | clipped_cusum | 0.05 | 0.048 | 0.048 |  |  |
| 5e2a722e582cd0ac | null | fourier_covered | clipped_cusum | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 5e2a722e582cd0ac | null | context | cusum025 | 0.05 | 0.049667 | 0.049667 |  |  |
| 5e2a722e582cd0ac | null | context | cusum025 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 5e2a722e582cd0ac | null | context | cusum050 | 0.05 | 0.049 | 0.049 |  |  |
| 5e2a722e582cd0ac | null | context | cusum050 | 0.005 | 0.006 | 0.006 |  |  |
| 5e2a722e582cd0ac | null | context | ewma005 | 0.05 | 0.047 | 0.047 |  |  |
| 5e2a722e582cd0ac | null | context | ewma005 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 5e2a722e582cd0ac | null | context | ewma020 | 0.05 | 0.045667 | 0.045667 |  |  |
| 5e2a722e582cd0ac | null | context | ewma020 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 5e2a722e582cd0ac | null | context | mean24 | 0.05 | 0.051667 | 0.051667 |  |  |
| 5e2a722e582cd0ac | null | context | mean24 | 0.005 | 0.005 | 0.005 |  |  |
| 5e2a722e582cd0ac | null | context | mean168 | 0.05 | 0.046333 | 0.046333 |  |  |
| 5e2a722e582cd0ac | null | context | mean168 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 5e2a722e582cd0ac | null | context | mean672 | 0.05 | 0.045 | 0.045 |  |  |
| 5e2a722e582cd0ac | null | context | mean672 | 0.005 | 0.004 | 0.004 |  |  |
| 5e2a722e582cd0ac | null | context | scan_multiscale | 0.05 | 0.055667 | 0.055667 |  |  |
| 5e2a722e582cd0ac | null | context | scan_multiscale | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 5e2a722e582cd0ac | null | context | mosum24 | 0.05 | 0.051667 | 0.051667 |  |  |
| 5e2a722e582cd0ac | null | context | mosum24 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 5e2a722e582cd0ac | null | context | mosum168 | 0.05 | 0.052333 | 0.052333 |  |  |
| 5e2a722e582cd0ac | null | context | mosum168 | 0.005 | 0.003 | 0.003 |  |  |
| 5e2a722e582cd0ac | null | context | ph_running | 0.05 | 0.041667 | 0.041667 |  |  |
| 5e2a722e582cd0ac | null | context | ph_running | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 5e2a722e582cd0ac | null | context | clipped_cusum | 0.05 | 0.046667 | 0.046667 |  |  |
| 5e2a722e582cd0ac | null | context | clipped_cusum | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | cusum025 | 0.05 | 0.050333 | 0.050333 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | cusum025 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | cusum050 | 0.05 | 0.048667 | 0.048667 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | cusum050 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | ewma005 | 0.05 | 0.045333 | 0.045333 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | ewma005 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | ewma020 | 0.05 | 0.045667 | 0.045667 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | ewma020 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | mean24 | 0.05 | 0.050333 | 0.050333 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | mean24 | 0.005 | 0.005 | 0.005 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | mean168 | 0.05 | 0.046667 | 0.046667 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | mean168 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | mean672 | 0.05 | 0.045 | 0.045 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | mean672 | 0.005 | 0.004 | 0.004 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | scan_multiscale | 0.05 | 0.056 | 0.056 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | scan_multiscale | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | mosum24 | 0.05 | 0.052 | 0.052 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | mosum24 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | mosum168 | 0.05 | 0.052 | 0.052 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | mosum168 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | ph_running | 0.05 | 0.040667 | 0.040667 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | ph_running | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | clipped_cusum | 0.05 | 0.047333 | 0.047333 |  |  |
| 5e2a722e582cd0ac | null | oracle_profile | clipped_cusum | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 5e2a722e582cd0ac | ramp | raw | cusum025 | 0.05 | 0 | 1 | 0.97875 | 216.0 |
| 5e2a722e582cd0ac | ramp | raw | cusum025 | 0.005 | 0 | 1 | 0.99875 | 253.0 |
| 5e2a722e582cd0ac | ramp | raw | cusum050 | 0.05 | 0 | 1 | 0.98 | 304.5 |
| 5e2a722e582cd0ac | ramp | raw | cusum050 | 0.005 | 0 | 1 | 0.995 | 338.0 |
| 5e2a722e582cd0ac | ramp | raw | ewma005 | 0.05 | 0 | 1 | 0.985 | 243.5 |
| 5e2a722e582cd0ac | ramp | raw | ewma005 | 0.005 | 0 | 1 | 0.9975 | 308.0 |
| 5e2a722e582cd0ac | ramp | raw | ewma020 | 0.05 | 0 | 0.8875 | 0.87625 | 397.0 |
| 5e2a722e582cd0ac | ramp | raw | ewma020 | 0.005 | 0 | 0.47125 | 0.4675 | 456.5 |
| 5e2a722e582cd0ac | ramp | raw | mean24 | 0.05 | 0 | 1 | 0.97875 | 269.0 |
| 5e2a722e582cd0ac | ramp | raw | mean24 | 0.005 | 0 | 1 | 0.99375 | 350.0 |
| 5e2a722e582cd0ac | ramp | raw | mean168 | 0.05 | 0 | 1 | 0.995 | 194.0 |
| 5e2a722e582cd0ac | ramp | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 230.0 |
| 5e2a722e582cd0ac | ramp | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | ramp | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | ramp | raw | scan_multiscale | 0.05 | 0 | 1 | 0.97625 | 213.0 |
| 5e2a722e582cd0ac | ramp | raw | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 257.0 |
| 5e2a722e582cd0ac | ramp | raw | mosum24 | 0.05 | 0 | 0.07875 | 0.0675 | 283.5 |
| 5e2a722e582cd0ac | ramp | raw | mosum24 | 0.005 | 0 | 0.01 | 0.0075 | 363.0 |
| 5e2a722e582cd0ac | ramp | raw | mosum168 | 0.05 | 0 | 1 | 1.0 | 221.0 |
| 5e2a722e582cd0ac | ramp | raw | mosum168 | 0.005 | 0 | 0.97375 | 0.97375 | 272.0 |
| 5e2a722e582cd0ac | ramp | raw | ph_running | 0.05 | 0 | 1 | 0.9975 | 221.0 |
| 5e2a722e582cd0ac | ramp | raw | ph_running | 0.005 | 0 | 1 | 1.0 | 273.0 |
| 5e2a722e582cd0ac | ramp | raw | clipped_cusum | 0.05 | 0 | 1 | 0.98 | 214.0 |
| 5e2a722e582cd0ac | ramp | raw | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 253.0 |
| 5e2a722e582cd0ac | ramp | hour | cusum025 | 0.05 | 0 | 1 | 0.9825 | 205.0 |
| 5e2a722e582cd0ac | ramp | hour | cusum025 | 0.005 | 0 | 1 | 0.99625 | 240.0 |
| 5e2a722e582cd0ac | ramp | hour | cusum050 | 0.05 | 0 | 1 | 0.98375 | 269.0 |
| 5e2a722e582cd0ac | ramp | hour | cusum050 | 0.005 | 0 | 1 | 0.99375 | 298.0 |
| 5e2a722e582cd0ac | ramp | hour | ewma005 | 0.05 | 0 | 1 | 0.98 | 239.0 |
| 5e2a722e582cd0ac | ramp | hour | ewma005 | 0.005 | 0 | 1 | 0.9975 | 312.5 |
| 5e2a722e582cd0ac | ramp | hour | ewma020 | 0.05 | 0 | 0.93125 | 0.91375 | 395.0 |
| 5e2a722e582cd0ac | ramp | hour | ewma020 | 0.005 | 0 | 0.55 | 0.5475 | 464.5 |
| 5e2a722e582cd0ac | ramp | hour | mean24 | 0.05 | 0 | 1 | 0.9775 | 270.0 |
| 5e2a722e582cd0ac | ramp | hour | mean24 | 0.005 | 0 | 1 | 0.99625 | 349.0 |
| 5e2a722e582cd0ac | ramp | hour | mean168 | 0.05 | 0 | 1 | 0.995 | 194.0 |
| 5e2a722e582cd0ac | ramp | hour | mean168 | 0.005 | 0 | 1 | 1.0 | 233.5 |
| 5e2a722e582cd0ac | ramp | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | ramp | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | ramp | hour | scan_multiscale | 0.05 | 0 | 1 | 0.97625 | 214.0 |
| 5e2a722e582cd0ac | ramp | hour | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 257.0 |
| 5e2a722e582cd0ac | ramp | hour | mosum24 | 0.05 | 0 | 0.07625 | 0.065 | 294.5 |
| 5e2a722e582cd0ac | ramp | hour | mosum24 | 0.005 | 0 | 0.01125 | 0.00875 | 375.0 |
| 5e2a722e582cd0ac | ramp | hour | mosum168 | 0.05 | 0 | 1 | 1.0 | 220.5 |
| 5e2a722e582cd0ac | ramp | hour | mosum168 | 0.005 | 0 | 0.97 | 0.97 | 279.0 |
| 5e2a722e582cd0ac | ramp | hour | ph_running | 0.05 | 0 | 1 | 1.0 | 218.0 |
| 5e2a722e582cd0ac | ramp | hour | ph_running | 0.005 | 0 | 1 | 1.0 | 272.0 |
| 5e2a722e582cd0ac | ramp | hour | clipped_cusum | 0.05 | 0 | 1 | 0.9825 | 204.0 |
| 5e2a722e582cd0ac | ramp | hour | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 239.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | cusum025 | 0.05 | 0 | 1 | 0.98375 | 207.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | cusum025 | 0.005 | 0 | 1 | 0.99375 | 241.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | cusum050 | 0.05 | 0 | 1 | 0.9825 | 270.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | cusum050 | 0.005 | 0 | 1 | 0.99375 | 302.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | ewma005 | 0.05 | 0 | 1 | 0.98375 | 240.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | ewma005 | 0.005 | 0 | 1 | 0.995 | 316.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | ewma020 | 0.05 | 0 | 0.9275 | 0.91 | 391.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | ewma020 | 0.005 | 0 | 0.5425 | 0.54 | 466.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | mean24 | 0.05 | 0 | 1 | 0.97375 | 269.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | mean24 | 0.005 | 0 | 1 | 0.995 | 361.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | mean168 | 0.05 | 0 | 1 | 0.995 | 194.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | mean168 | 0.005 | 0 | 1 | 1.0 | 233.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | scan_multiscale | 0.05 | 0 | 1 | 0.975 | 215.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 262.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | mosum24 | 0.05 | 0 | 0.08 | 0.07 | 272.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | mosum24 | 0.005 | 0 | 0.01125 | 0.00875 | 374.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | mosum168 | 0.05 | 0 | 1 | 1.0 | 221.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | mosum168 | 0.005 | 0 | 0.97 | 0.97 | 279.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | ph_running | 0.05 | 0 | 1 | 1.0 | 217.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | ph_running | 0.005 | 0 | 1 | 1.0 | 272.0 |
| 5e2a722e582cd0ac | ramp | fourier_short | clipped_cusum | 0.05 | 0 | 1 | 0.985 | 204.5 |
| 5e2a722e582cd0ac | ramp | fourier_short | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 240.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | cusum025 | 0.05 | 0 | 1 | 0.98375 | 207.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | cusum025 | 0.005 | 0 | 1 | 0.99375 | 241.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | cusum050 | 0.05 | 0 | 1 | 0.9825 | 270.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | cusum050 | 0.005 | 0 | 1 | 0.99375 | 302.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | ewma005 | 0.05 | 0 | 1 | 0.98375 | 240.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | ewma005 | 0.005 | 0 | 1 | 0.995 | 316.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | ewma020 | 0.05 | 0 | 0.9275 | 0.91 | 391.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | ewma020 | 0.005 | 0 | 0.5425 | 0.54 | 466.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | mean24 | 0.05 | 0 | 1 | 0.97375 | 269.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | mean24 | 0.005 | 0 | 1 | 0.995 | 361.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | mean168 | 0.05 | 0 | 1 | 0.995 | 194.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | mean168 | 0.005 | 0 | 1 | 1.0 | 233.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | scan_multiscale | 0.05 | 0 | 1 | 0.975 | 215.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 262.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | mosum24 | 0.05 | 0 | 0.08 | 0.07 | 272.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | mosum24 | 0.005 | 0 | 0.01125 | 0.00875 | 374.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | mosum168 | 0.05 | 0 | 1 | 1.0 | 221.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | mosum168 | 0.005 | 0 | 0.97 | 0.97 | 279.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | ph_running | 0.05 | 0 | 1 | 1.0 | 217.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | ph_running | 0.005 | 0 | 1 | 1.0 | 272.0 |
| 5e2a722e582cd0ac | ramp | fourier_covered | clipped_cusum | 0.05 | 0 | 1 | 0.985 | 204.5 |
| 5e2a722e582cd0ac | ramp | fourier_covered | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 240.0 |
| 5e2a722e582cd0ac | ramp | context | cusum025 | 0.05 | 0 | 1 | 0.98125 | 203.0 |
| 5e2a722e582cd0ac | ramp | context | cusum025 | 0.005 | 0 | 1 | 0.9975 | 240.0 |
| 5e2a722e582cd0ac | ramp | context | cusum050 | 0.05 | 0 | 1 | 0.9825 | 269.0 |
| 5e2a722e582cd0ac | ramp | context | cusum050 | 0.005 | 0 | 1 | 0.99375 | 298.0 |
| 5e2a722e582cd0ac | ramp | context | ewma005 | 0.05 | 0 | 1 | 0.975 | 238.0 |
| 5e2a722e582cd0ac | ramp | context | ewma005 | 0.005 | 0 | 1 | 0.99625 | 309.0 |
| 5e2a722e582cd0ac | ramp | context | ewma020 | 0.05 | 0 | 0.9225 | 0.9075 | 390.5 |
| 5e2a722e582cd0ac | ramp | context | ewma020 | 0.005 | 0 | 0.56375 | 0.56125 | 461.0 |
| 5e2a722e582cd0ac | ramp | context | mean24 | 0.05 | 0 | 1 | 0.9775 | 269.0 |
| 5e2a722e582cd0ac | ramp | context | mean24 | 0.005 | 0 | 1 | 0.99625 | 352.0 |
| 5e2a722e582cd0ac | ramp | context | mean168 | 0.05 | 0 | 1 | 0.995 | 195.0 |
| 5e2a722e582cd0ac | ramp | context | mean168 | 0.005 | 0 | 1 | 1.0 | 233.0 |
| 5e2a722e582cd0ac | ramp | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | ramp | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | ramp | context | scan_multiscale | 0.05 | 0 | 1 | 0.9775 | 211.0 |
| 5e2a722e582cd0ac | ramp | context | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 256.0 |
| 5e2a722e582cd0ac | ramp | context | mosum24 | 0.05 | 0 | 0.07875 | 0.06625 | 302.0 |
| 5e2a722e582cd0ac | ramp | context | mosum24 | 0.005 | 0 | 0.0125 | 0.01 | 321.0 |
| 5e2a722e582cd0ac | ramp | context | mosum168 | 0.05 | 0 | 1 | 1.0 | 219.0 |
| 5e2a722e582cd0ac | ramp | context | mosum168 | 0.005 | 0 | 0.97 | 0.97 | 281.0 |
| 5e2a722e582cd0ac | ramp | context | ph_running | 0.05 | 0 | 1 | 1.0 | 216.5 |
| 5e2a722e582cd0ac | ramp | context | ph_running | 0.005 | 0 | 1 | 1.0 | 269.0 |
| 5e2a722e582cd0ac | ramp | context | clipped_cusum | 0.05 | 0 | 1 | 0.98125 | 202.0 |
| 5e2a722e582cd0ac | ramp | context | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 239.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.98125 | 204.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | cusum025 | 0.005 | 0 | 1 | 0.9975 | 240.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.98125 | 268.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | cusum050 | 0.005 | 0 | 1 | 0.99375 | 298.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.975 | 237.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | ewma005 | 0.005 | 0 | 1 | 0.99625 | 309.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | ewma020 | 0.05 | 0 | 0.9175 | 0.9025 | 391.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | ewma020 | 0.005 | 0 | 0.55875 | 0.55625 | 464.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.9775 | 268.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | mean24 | 0.005 | 0 | 1 | 0.99625 | 352.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.995 | 195.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 233.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.9775 | 211.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 256.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | mosum24 | 0.05 | 0 | 0.0775 | 0.065 | 300.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | mosum24 | 0.005 | 0 | 0.0125 | 0.01 | 321.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | mosum168 | 0.05 | 0 | 1 | 1.0 | 219.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | mosum168 | 0.005 | 0 | 0.97125 | 0.97125 | 281.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 217.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 269.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.98125 | 203.0 |
| 5e2a722e582cd0ac | ramp | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 239.0 |
| b6e9cbe06d1926db | null | raw | cusum025 | 0.05 | 0.051333 | 0.051333 |  |  |
| b6e9cbe06d1926db | null | raw | cusum025 | 0.005 | 0.005 | 0.005 |  |  |
| b6e9cbe06d1926db | null | raw | cusum050 | 0.05 | 0.055 | 0.055 |  |  |
| b6e9cbe06d1926db | null | raw | cusum050 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b6e9cbe06d1926db | null | raw | ewma005 | 0.05 | 0.06 | 0.06 |  |  |
| b6e9cbe06d1926db | null | raw | ewma005 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| b6e9cbe06d1926db | null | raw | ewma020 | 0.05 | 0.053667 | 0.053667 |  |  |
| b6e9cbe06d1926db | null | raw | ewma020 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| b6e9cbe06d1926db | null | raw | mean24 | 0.05 | 0.054 | 0.054 |  |  |
| b6e9cbe06d1926db | null | raw | mean24 | 0.005 | 0.004 | 0.004 |  |  |
| b6e9cbe06d1926db | null | raw | mean168 | 0.05 | 0.051333 | 0.051333 |  |  |
| b6e9cbe06d1926db | null | raw | mean168 | 0.005 | 0.005 | 0.005 |  |  |
| b6e9cbe06d1926db | null | raw | mean672 | 0.05 | 0.044333 | 0.044333 |  |  |
| b6e9cbe06d1926db | null | raw | mean672 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b6e9cbe06d1926db | null | raw | scan_multiscale | 0.05 | 0.051333 | 0.051333 |  |  |
| b6e9cbe06d1926db | null | raw | scan_multiscale | 0.005 | 0.0073333 | 0.0073333 |  |  |
| b6e9cbe06d1926db | null | raw | mosum24 | 0.05 | 0.047667 | 0.047667 |  |  |
| b6e9cbe06d1926db | null | raw | mosum24 | 0.005 | 0.003 | 0.003 |  |  |
| b6e9cbe06d1926db | null | raw | mosum168 | 0.05 | 0.043667 | 0.043667 |  |  |
| b6e9cbe06d1926db | null | raw | mosum168 | 0.005 | 0.003 | 0.003 |  |  |
| b6e9cbe06d1926db | null | raw | ph_running | 0.05 | 0.048 | 0.048 |  |  |
| b6e9cbe06d1926db | null | raw | ph_running | 0.005 | 0.004 | 0.004 |  |  |
| b6e9cbe06d1926db | null | raw | clipped_cusum | 0.05 | 0.052333 | 0.052333 |  |  |
| b6e9cbe06d1926db | null | raw | clipped_cusum | 0.005 | 0.0046667 | 0.0046667 |  |  |
| b6e9cbe06d1926db | null | hour | cusum025 | 0.05 | 0.049667 | 0.049667 |  |  |
| b6e9cbe06d1926db | null | hour | cusum025 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| b6e9cbe06d1926db | null | hour | cusum050 | 0.05 | 0.053 | 0.053 |  |  |
| b6e9cbe06d1926db | null | hour | cusum050 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| b6e9cbe06d1926db | null | hour | ewma005 | 0.05 | 0.055667 | 0.055667 |  |  |
| b6e9cbe06d1926db | null | hour | ewma005 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| b6e9cbe06d1926db | null | hour | ewma020 | 0.05 | 0.050333 | 0.050333 |  |  |
| b6e9cbe06d1926db | null | hour | ewma020 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| b6e9cbe06d1926db | null | hour | mean24 | 0.05 | 0.053 | 0.053 |  |  |
| b6e9cbe06d1926db | null | hour | mean24 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| b6e9cbe06d1926db | null | hour | mean168 | 0.05 | 0.052333 | 0.052333 |  |  |
| b6e9cbe06d1926db | null | hour | mean168 | 0.005 | 0.006 | 0.006 |  |  |
| b6e9cbe06d1926db | null | hour | mean672 | 0.05 | 0.044667 | 0.044667 |  |  |
| b6e9cbe06d1926db | null | hour | mean672 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| b6e9cbe06d1926db | null | hour | scan_multiscale | 0.05 | 0.052333 | 0.052333 |  |  |
| b6e9cbe06d1926db | null | hour | scan_multiscale | 0.005 | 0.0066667 | 0.0066667 |  |  |
| b6e9cbe06d1926db | null | hour | mosum24 | 0.05 | 0.049333 | 0.049333 |  |  |
| b6e9cbe06d1926db | null | hour | mosum24 | 0.005 | 0.003 | 0.003 |  |  |
| b6e9cbe06d1926db | null | hour | mosum168 | 0.05 | 0.046333 | 0.046333 |  |  |
| b6e9cbe06d1926db | null | hour | mosum168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| b6e9cbe06d1926db | null | hour | ph_running | 0.05 | 0.048667 | 0.048667 |  |  |
| b6e9cbe06d1926db | null | hour | ph_running | 0.005 | 0.0036667 | 0.0036667 |  |  |
| b6e9cbe06d1926db | null | hour | clipped_cusum | 0.05 | 0.048333 | 0.048333 |  |  |
| b6e9cbe06d1926db | null | hour | clipped_cusum | 0.005 | 0.0046667 | 0.0046667 |  |  |
| b6e9cbe06d1926db | null | fourier_short | cusum025 | 0.05 | 0.044333 | 0.044333 |  |  |
| b6e9cbe06d1926db | null | fourier_short | cusum025 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b6e9cbe06d1926db | null | fourier_short | cusum050 | 0.05 | 0.048667 | 0.048667 |  |  |
| b6e9cbe06d1926db | null | fourier_short | cusum050 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| b6e9cbe06d1926db | null | fourier_short | ewma005 | 0.05 | 0.050667 | 0.050667 |  |  |
| b6e9cbe06d1926db | null | fourier_short | ewma005 | 0.005 | 0.008 | 0.008 |  |  |
| b6e9cbe06d1926db | null | fourier_short | ewma020 | 0.05 | 0.045667 | 0.045667 |  |  |
| b6e9cbe06d1926db | null | fourier_short | ewma020 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| b6e9cbe06d1926db | null | fourier_short | mean24 | 0.05 | 0.049 | 0.049 |  |  |
| b6e9cbe06d1926db | null | fourier_short | mean24 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| b6e9cbe06d1926db | null | fourier_short | mean168 | 0.05 | 0.052667 | 0.052667 |  |  |
| b6e9cbe06d1926db | null | fourier_short | mean168 | 0.005 | 0.006 | 0.006 |  |  |
| b6e9cbe06d1926db | null | fourier_short | mean672 | 0.05 | 0.046333 | 0.046333 |  |  |
| b6e9cbe06d1926db | null | fourier_short | mean672 | 0.005 | 0.005 | 0.005 |  |  |
| b6e9cbe06d1926db | null | fourier_short | scan_multiscale | 0.05 | 0.053 | 0.053 |  |  |
| b6e9cbe06d1926db | null | fourier_short | scan_multiscale | 0.005 | 0.0063333 | 0.0063333 |  |  |
| b6e9cbe06d1926db | null | fourier_short | mosum24 | 0.05 | 0.052667 | 0.052667 |  |  |
| b6e9cbe06d1926db | null | fourier_short | mosum24 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| b6e9cbe06d1926db | null | fourier_short | mosum168 | 0.05 | 0.043667 | 0.043667 |  |  |
| b6e9cbe06d1926db | null | fourier_short | mosum168 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| b6e9cbe06d1926db | null | fourier_short | ph_running | 0.05 | 0.046333 | 0.046333 |  |  |
| b6e9cbe06d1926db | null | fourier_short | ph_running | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b6e9cbe06d1926db | null | fourier_short | clipped_cusum | 0.05 | 0.044 | 0.044 |  |  |
| b6e9cbe06d1926db | null | fourier_short | clipped_cusum | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | cusum025 | 0.05 | 0.049333 | 0.049333 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | cusum025 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | cusum050 | 0.05 | 0.049667 | 0.049667 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | cusum050 | 0.005 | 0.006 | 0.006 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | ewma005 | 0.05 | 0.042333 | 0.042333 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | ewma005 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | ewma020 | 0.05 | 0.042 | 0.042 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | ewma020 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | mean24 | 0.05 | 0.046333 | 0.046333 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | mean24 | 0.005 | 0.004 | 0.004 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | mean168 | 0.05 | 0.044 | 0.044 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | mean168 | 0.005 | 0.004 | 0.004 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | mean672 | 0.05 | 0.051 | 0.051 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | mean672 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | scan_multiscale | 0.05 | 0.051 | 0.051 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | scan_multiscale | 0.005 | 0.0046667 | 0.0046667 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | mosum24 | 0.05 | 0.048333 | 0.048333 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | mosum24 | 0.005 | 0.004 | 0.004 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | mosum168 | 0.05 | 0.042333 | 0.042333 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | mosum168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | ph_running | 0.05 | 0.045333 | 0.045333 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | ph_running | 0.005 | 0.009 | 0.009 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | clipped_cusum | 0.05 | 0.049667 | 0.049667 |  |  |
| b6e9cbe06d1926db | null | fourier_covered | clipped_cusum | 0.005 | 0.006 | 0.006 |  |  |
| b6e9cbe06d1926db | null | context | cusum025 | 0.05 | 0.052333 | 0.052333 |  |  |
| b6e9cbe06d1926db | null | context | cusum025 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| b6e9cbe06d1926db | null | context | cusum050 | 0.05 | 0.044333 | 0.044333 |  |  |
| b6e9cbe06d1926db | null | context | cusum050 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| b6e9cbe06d1926db | null | context | ewma005 | 0.05 | 0.044 | 0.044 |  |  |
| b6e9cbe06d1926db | null | context | ewma005 | 0.005 | 0.003 | 0.003 |  |  |
| b6e9cbe06d1926db | null | context | ewma020 | 0.05 | 0.043333 | 0.043333 |  |  |
| b6e9cbe06d1926db | null | context | ewma020 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| b6e9cbe06d1926db | null | context | mean24 | 0.05 | 0.039333 | 0.039333 |  |  |
| b6e9cbe06d1926db | null | context | mean24 | 0.005 | 0.004 | 0.004 |  |  |
| b6e9cbe06d1926db | null | context | mean168 | 0.05 | 0.046667 | 0.046667 |  |  |
| b6e9cbe06d1926db | null | context | mean168 | 0.005 | 0.006 | 0.006 |  |  |
| b6e9cbe06d1926db | null | context | mean672 | 0.05 | 0.060667 | 0.060667 |  |  |
| b6e9cbe06d1926db | null | context | mean672 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b6e9cbe06d1926db | null | context | scan_multiscale | 0.05 | 0.042667 | 0.042667 |  |  |
| b6e9cbe06d1926db | null | context | scan_multiscale | 0.005 | 0.0046667 | 0.0046667 |  |  |
| b6e9cbe06d1926db | null | context | mosum24 | 0.05 | 0.047333 | 0.047333 |  |  |
| b6e9cbe06d1926db | null | context | mosum24 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| b6e9cbe06d1926db | null | context | mosum168 | 0.05 | 0.042667 | 0.042667 |  |  |
| b6e9cbe06d1926db | null | context | mosum168 | 0.005 | 0.004 | 0.004 |  |  |
| b6e9cbe06d1926db | null | context | ph_running | 0.05 | 0.051667 | 0.051667 |  |  |
| b6e9cbe06d1926db | null | context | ph_running | 0.005 | 0.005 | 0.005 |  |  |
| b6e9cbe06d1926db | null | context | clipped_cusum | 0.05 | 0.048333 | 0.048333 |  |  |
| b6e9cbe06d1926db | null | context | clipped_cusum | 0.005 | 0.005 | 0.005 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | cusum025 | 0.05 | 0.052667 | 0.052667 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | cusum025 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | cusum050 | 0.05 | 0.046 | 0.046 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | cusum050 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | ewma005 | 0.05 | 0.045667 | 0.045667 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | ewma005 | 0.005 | 0.004 | 0.004 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | ewma020 | 0.05 | 0.046 | 0.046 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | ewma020 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | mean24 | 0.05 | 0.039 | 0.039 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | mean24 | 0.005 | 0.004 | 0.004 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | mean168 | 0.05 | 0.045 | 0.045 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | mean168 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | mean672 | 0.05 | 0.06 | 0.06 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | mean672 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | scan_multiscale | 0.05 | 0.041 | 0.041 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | scan_multiscale | 0.005 | 0.004 | 0.004 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | mosum24 | 0.05 | 0.046667 | 0.046667 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | mosum24 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | mosum168 | 0.05 | 0.045 | 0.045 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | mosum168 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | ph_running | 0.05 | 0.053333 | 0.053333 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | ph_running | 0.005 | 0.0063333 | 0.0063333 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | clipped_cusum | 0.05 | 0.046333 | 0.046333 |  |  |
| b6e9cbe06d1926db | null | oracle_profile | clipped_cusum | 0.005 | 0.0063333 | 0.0063333 |  |  |
| b6e9cbe06d1926db | step_mid | raw | cusum025 | 0.05 | 0 | 0.36875 | 0.36875 | 333.0 |
| b6e9cbe06d1926db | step_mid | raw | cusum025 | 0.005 | 0 | 0.3275 | 0.3275 | 358.5 |
| b6e9cbe06d1926db | step_mid | raw | cusum050 | 0.05 | 0 | 0.365 | 0.365 | 298.0 |
| b6e9cbe06d1926db | step_mid | raw | cusum050 | 0.005 | 0 | 0.3325 | 0.3325 | 317.5 |
| b6e9cbe06d1926db | step_mid | raw | ewma005 | 0.05 | 0 | 0.37 | 0.3625 | 239.0 |
| b6e9cbe06d1926db | step_mid | raw | ewma005 | 0.005 | 0 | 0.295 | 0.29375 | 242.0 |
| b6e9cbe06d1926db | step_mid | raw | ewma020 | 0.05 | 0 | 0.32875 | 0.315 | 252.5 |
| b6e9cbe06d1926db | step_mid | raw | ewma020 | 0.005 | 0 | 0.135 | 0.135 | 256.0 |
| b6e9cbe06d1926db | step_mid | raw | mean24 | 0.05 | 0 | 0.37375 | 0.36125 | 233.0 |
| b6e9cbe06d1926db | step_mid | raw | mean24 | 0.005 | 0 | 0.2675 | 0.2675 | 242.0 |
| b6e9cbe06d1926db | step_mid | raw | mean168 | 0.05 | 0 | 0.37 | 0.3675 | 237.5 |
| b6e9cbe06d1926db | step_mid | raw | mean168 | 0.005 | 0 | 0.31 | 0.31 | 249.0 |
| b6e9cbe06d1926db | step_mid | raw | mean672 | 0.05 | 0 | 0.3475 | 0.3475 | 491.0 |
| b6e9cbe06d1926db | step_mid | raw | mean672 | 0.005 | 0 | 0.32125 | 0.32125 | 491.0 |
| b6e9cbe06d1926db | step_mid | raw | scan_multiscale | 0.05 | 0 | 0.36125 | 0.36125 | 300.0 |
| b6e9cbe06d1926db | step_mid | raw | scan_multiscale | 0.005 | 0 | 0.3325 | 0.3325 | 314.0 |
| b6e9cbe06d1926db | step_mid | raw | mosum24 | 0.05 | 0 | 0.15625 | 0.1475 | 22.0 |
| b6e9cbe06d1926db | step_mid | raw | mosum24 | 0.005 | 0 | 0.0375 | 0.03625 | 23.0 |
| b6e9cbe06d1926db | step_mid | raw | mosum168 | 0.05 | 0 | 0.405 | 0.405 | 155.0 |
| b6e9cbe06d1926db | step_mid | raw | mosum168 | 0.005 | 0 | 0.3325 | 0.3325 | 155.0 |
| b6e9cbe06d1926db | step_mid | raw | ph_running | 0.05 | 0 | 0.37875 | 0.37875 | 320.0 |
| b6e9cbe06d1926db | step_mid | raw | ph_running | 0.005 | 0 | 0.23375 | 0.23375 | 373.0 |
| b6e9cbe06d1926db | step_mid | raw | clipped_cusum | 0.05 | 0 | 0.37 | 0.37 | 335.5 |
| b6e9cbe06d1926db | step_mid | raw | clipped_cusum | 0.005 | 0 | 0.3275 | 0.3275 | 358.0 |
| b6e9cbe06d1926db | step_mid | hour | cusum025 | 0.05 | 0 | 0.37 | 0.37 | 343.0 |
| b6e9cbe06d1926db | step_mid | hour | cusum025 | 0.005 | 0 | 0.325 | 0.325 | 363.0 |
| b6e9cbe06d1926db | step_mid | hour | cusum050 | 0.05 | 0 | 0.36125 | 0.36125 | 302.0 |
| b6e9cbe06d1926db | step_mid | hour | cusum050 | 0.005 | 0 | 0.33625 | 0.33625 | 324.0 |
| b6e9cbe06d1926db | step_mid | hour | ewma005 | 0.05 | 0 | 0.3725 | 0.36625 | 248.0 |
| b6e9cbe06d1926db | step_mid | hour | ewma005 | 0.005 | 0 | 0.2975 | 0.2975 | 243.5 |
| b6e9cbe06d1926db | step_mid | hour | ewma020 | 0.05 | 0 | 0.335 | 0.3275 | 241.0 |
| b6e9cbe06d1926db | step_mid | hour | ewma020 | 0.005 | 0 | 0.1675 | 0.1675 | 255.5 |
| b6e9cbe06d1926db | step_mid | hour | mean24 | 0.05 | 0 | 0.37125 | 0.35875 | 233.0 |
| b6e9cbe06d1926db | step_mid | hour | mean24 | 0.005 | 0 | 0.26625 | 0.26625 | 243.0 |
| b6e9cbe06d1926db | step_mid | hour | mean168 | 0.05 | 0 | 0.37125 | 0.36875 | 237.0 |
| b6e9cbe06d1926db | step_mid | hour | mean168 | 0.005 | 0 | 0.31 | 0.31 | 250.0 |
| b6e9cbe06d1926db | step_mid | hour | mean672 | 0.05 | 0 | 0.345 | 0.345 | 491.0 |
| b6e9cbe06d1926db | step_mid | hour | mean672 | 0.005 | 0 | 0.31875 | 0.31875 | 491.0 |
| b6e9cbe06d1926db | step_mid | hour | scan_multiscale | 0.05 | 0 | 0.36125 | 0.36125 | 300.0 |
| b6e9cbe06d1926db | step_mid | hour | scan_multiscale | 0.005 | 0 | 0.3275 | 0.3275 | 314.5 |
| b6e9cbe06d1926db | step_mid | hour | mosum24 | 0.05 | 0 | 0.155 | 0.14625 | 22.0 |
| b6e9cbe06d1926db | step_mid | hour | mosum24 | 0.005 | 0 | 0.0375 | 0.03625 | 23.0 |
| b6e9cbe06d1926db | step_mid | hour | mosum168 | 0.05 | 0 | 0.4075 | 0.4075 | 155.0 |
| b6e9cbe06d1926db | step_mid | hour | mosum168 | 0.005 | 0 | 0.3325 | 0.3325 | 155.0 |
| b6e9cbe06d1926db | step_mid | hour | ph_running | 0.05 | 0 | 0.385 | 0.385 | 319.5 |
| b6e9cbe06d1926db | step_mid | hour | ph_running | 0.005 | 0 | 0.23625 | 0.23625 | 369.0 |
| b6e9cbe06d1926db | step_mid | hour | clipped_cusum | 0.05 | 0 | 0.36875 | 0.36875 | 346.0 |
| b6e9cbe06d1926db | step_mid | hour | clipped_cusum | 0.005 | 0 | 0.32625 | 0.32625 | 365.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | cusum025 | 0.05 | 0 | 0.36875 | 0.36875 | 335.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | cusum025 | 0.005 | 0 | 0.34375 | 0.34375 | 361.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | cusum050 | 0.05 | 0 | 0.3525 | 0.3525 | 299.5 |
| b6e9cbe06d1926db | step_mid | fourier_short | cusum050 | 0.005 | 0 | 0.3325 | 0.3325 | 323.5 |
| b6e9cbe06d1926db | step_mid | fourier_short | ewma005 | 0.05 | 0 | 0.38 | 0.37125 | 205.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | ewma005 | 0.005 | 0 | 0.3025 | 0.3025 | 226.5 |
| b6e9cbe06d1926db | step_mid | fourier_short | ewma020 | 0.05 | 0 | 0.35125 | 0.34375 | 223.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | ewma020 | 0.005 | 0 | 0.17 | 0.16875 | 253.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | mean24 | 0.05 | 0 | 0.3725 | 0.36125 | 207.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | mean24 | 0.005 | 0 | 0.27375 | 0.2725 | 221.5 |
| b6e9cbe06d1926db | step_mid | fourier_short | mean168 | 0.05 | 0 | 0.36625 | 0.36375 | 237.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | mean168 | 0.005 | 0 | 0.31 | 0.31 | 249.5 |
| b6e9cbe06d1926db | step_mid | fourier_short | mean672 | 0.05 | 0 | 0.34625 | 0.34625 | 491.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | mean672 | 0.005 | 0 | 0.31625 | 0.31625 | 491.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | scan_multiscale | 0.05 | 0 | 0.35625 | 0.35625 | 302.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | scan_multiscale | 0.005 | 0 | 0.32875 | 0.32875 | 315.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | mosum24 | 0.05 | 0 | 0.24875 | 0.23875 | 22.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | mosum24 | 0.005 | 0 | 0.05375 | 0.0525 | 21.5 |
| b6e9cbe06d1926db | step_mid | fourier_short | mosum168 | 0.05 | 0 | 0.405 | 0.405 | 155.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | mosum168 | 0.005 | 0 | 0.335 | 0.335 | 155.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | ph_running | 0.05 | 0 | 0.3975 | 0.3975 | 318.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | ph_running | 0.005 | 0 | 0.295 | 0.295 | 346.5 |
| b6e9cbe06d1926db | step_mid | fourier_short | clipped_cusum | 0.05 | 0 | 0.36875 | 0.36875 | 336.0 |
| b6e9cbe06d1926db | step_mid | fourier_short | clipped_cusum | 0.005 | 0 | 0.34375 | 0.34375 | 360.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 0.3525 | 0.3525 | 303.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | cusum025 | 0.005 | 0 | 0.325 | 0.325 | 327.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | cusum050 | 0.05 | 0 | 0.365 | 0.365 | 242.5 |
| b6e9cbe06d1926db | step_mid | fourier_covered | cusum050 | 0.005 | 0 | 0.33625 | 0.33625 | 278.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | ewma005 | 0.05 | 0 | 0.3975 | 0.385 | 32.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | ewma005 | 0.005 | 0 | 0.345 | 0.34375 | 55.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | ewma020 | 0.05 | 0 | 0.36 | 0.34625 | 68.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | ewma020 | 0.005 | 0 | 0.1825 | 0.1825 | 200.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | mean24 | 0.05 | 0 | 0.39125 | 0.38 | 27.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | mean24 | 0.005 | 0 | 0.31375 | 0.31375 | 52.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | mean168 | 0.05 | 0 | 0.4175 | 0.4125 | 74.5 |
| b6e9cbe06d1926db | step_mid | fourier_covered | mean168 | 0.005 | 0 | 0.385 | 0.385 | 90.5 |
| b6e9cbe06d1926db | step_mid | fourier_covered | mean672 | 0.05 | 0 | 0.3575 | 0.3575 | 491.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | mean672 | 0.005 | 0 | 0.33 | 0.33 | 491.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | scan_multiscale | 0.05 | 0 | 0.3575 | 0.3575 | 246.5 |
| b6e9cbe06d1926db | step_mid | fourier_covered | scan_multiscale | 0.005 | 0 | 0.33 | 0.33 | 274.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | mosum24 | 0.05 | 0 | 0.3125 | 0.305 | 21.5 |
| b6e9cbe06d1926db | step_mid | fourier_covered | mosum24 | 0.005 | 0 | 0.08375 | 0.08375 | 21.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | mosum168 | 0.05 | 0 | 1 | 1.0 | 155.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | mosum168 | 0.005 | 0 | 0.98375 | 0.98375 | 155.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | ph_running | 0.05 | 0 | 0.955 | 0.955 | 149.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | ph_running | 0.005 | 0 | 0.825 | 0.825 | 204.0 |
| b6e9cbe06d1926db | step_mid | fourier_covered | clipped_cusum | 0.05 | 0 | 0.3525 | 0.3525 | 305.5 |
| b6e9cbe06d1926db | step_mid | fourier_covered | clipped_cusum | 0.005 | 0 | 0.325 | 0.325 | 330.0 |
| b6e9cbe06d1926db | step_mid | context | cusum025 | 0.05 | 0 | 1 | 0.99375 | 28.0 |
| b6e9cbe06d1926db | step_mid | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 40.0 |
| b6e9cbe06d1926db | step_mid | context | cusum050 | 0.05 | 0 | 1 | 0.9925 | 31.0 |
| b6e9cbe06d1926db | step_mid | context | cusum050 | 0.005 | 0 | 1 | 1.0 | 44.0 |
| b6e9cbe06d1926db | step_mid | context | ewma005 | 0.05 | 0 | 1 | 0.9925 | 30.0 |
| b6e9cbe06d1926db | step_mid | context | ewma005 | 0.005 | 0 | 1 | 1.0 | 49.0 |
| b6e9cbe06d1926db | step_mid | context | ewma020 | 0.05 | 0 | 0.95 | 0.94125 | 114.0 |
| b6e9cbe06d1926db | step_mid | context | ewma020 | 0.005 | 0 | 0.4175 | 0.4175 | 237.0 |
| b6e9cbe06d1926db | step_mid | context | mean24 | 0.05 | 0 | 1 | 0.99 | 27.0 |
| b6e9cbe06d1926db | step_mid | context | mean24 | 0.005 | 0 | 1 | 1.0 | 62.0 |
| b6e9cbe06d1926db | step_mid | context | mean168 | 0.05 | 0 | 1 | 0.9975 | 51.5 |
| b6e9cbe06d1926db | step_mid | context | mean168 | 0.005 | 0 | 1 | 1.0 | 66.0 |
| b6e9cbe06d1926db | step_mid | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b6e9cbe06d1926db | step_mid | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b6e9cbe06d1926db | step_mid | context | scan_multiscale | 0.05 | 0 | 1 | 0.99125 | 27.0 |
| b6e9cbe06d1926db | step_mid | context | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 51.0 |
| b6e9cbe06d1926db | step_mid | context | mosum24 | 0.05 | 0 | 0.32125 | 0.315 | 21.0 |
| b6e9cbe06d1926db | step_mid | context | mosum24 | 0.005 | 0 | 0.07875 | 0.07875 | 22.0 |
| b6e9cbe06d1926db | step_mid | context | mosum168 | 0.05 | 0 | 1 | 1.0 | 155.0 |
| b6e9cbe06d1926db | step_mid | context | mosum168 | 0.005 | 0 | 1 | 1.0 | 155.0 |
| b6e9cbe06d1926db | step_mid | context | ph_running | 0.05 | 0 | 1 | 1.0 | 52.0 |
| b6e9cbe06d1926db | step_mid | context | ph_running | 0.005 | 0 | 1 | 1.0 | 83.0 |
| b6e9cbe06d1926db | step_mid | context | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 28.0 |
| b6e9cbe06d1926db | step_mid | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 39.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.99125 | 28.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 38.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.99125 | 31.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | cusum050 | 0.005 | 0 | 1 | 1.0 | 44.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.9925 | 30.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | ewma005 | 0.005 | 0 | 1 | 1.0 | 48.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | ewma020 | 0.05 | 0 | 0.95375 | 0.945 | 108.5 |
| b6e9cbe06d1926db | step_mid | oracle_profile | ewma020 | 0.005 | 0 | 0.42875 | 0.42875 | 246.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.99 | 27.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | mean24 | 0.005 | 0 | 1 | 1.0 | 62.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.9975 | 52.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 65.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.9925 | 28.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 51.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | mosum24 | 0.05 | 0 | 0.32 | 0.31375 | 21.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | mosum24 | 0.005 | 0 | 0.08 | 0.08 | 21.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | mosum168 | 0.05 | 0 | 1 | 1.0 | 155.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | mosum168 | 0.005 | 0 | 1 | 1.0 | 155.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 52.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 79.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 28.0 |
| b6e9cbe06d1926db | step_mid | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 38.0 |
| b6e9cbe06d1926db | ramp | raw | cusum025 | 0.05 | 0 | 0.3925 | 0.3925 | 403.5 |
| b6e9cbe06d1926db | ramp | raw | cusum025 | 0.005 | 0 | 0.34375 | 0.34375 | 423.0 |
| b6e9cbe06d1926db | ramp | raw | cusum050 | 0.05 | 0 | 0.3775 | 0.3775 | 381.0 |
| b6e9cbe06d1926db | ramp | raw | cusum050 | 0.005 | 0 | 0.3525 | 0.3525 | 397.5 |
| b6e9cbe06d1926db | ramp | raw | ewma005 | 0.05 | 0 | 0.38625 | 0.3775 | 354.0 |
| b6e9cbe06d1926db | ramp | raw | ewma005 | 0.005 | 0 | 0.3075 | 0.3075 | 362.5 |
| b6e9cbe06d1926db | ramp | raw | ewma020 | 0.05 | 0 | 0.3425 | 0.33125 | 356.0 |
| b6e9cbe06d1926db | ramp | raw | ewma020 | 0.005 | 0 | 0.18875 | 0.1875 | 423.5 |
| b6e9cbe06d1926db | ramp | raw | mean24 | 0.05 | 0 | 0.3825 | 0.36625 | 351.0 |
| b6e9cbe06d1926db | ramp | raw | mean24 | 0.005 | 0 | 0.275 | 0.27375 | 378.0 |
| b6e9cbe06d1926db | ramp | raw | mean168 | 0.05 | 0 | 0.38 | 0.375 | 353.5 |
| b6e9cbe06d1926db | ramp | raw | mean168 | 0.005 | 0 | 0.32875 | 0.32875 | 377.0 |
| b6e9cbe06d1926db | ramp | raw | mean672 | 0.05 | 0 | 0.3475 | 0.3475 | 491.0 |
| b6e9cbe06d1926db | ramp | raw | mean672 | 0.005 | 0 | 0.32625 | 0.32625 | 491.0 |
| b6e9cbe06d1926db | ramp | raw | scan_multiscale | 0.05 | 0 | 0.38875 | 0.38875 | 394.0 |
| b6e9cbe06d1926db | ramp | raw | scan_multiscale | 0.005 | 0 | 0.35375 | 0.35375 | 418.0 |
| b6e9cbe06d1926db | ramp | raw | mosum24 | 0.05 | 0 | 0.09 | 0.085 | 264.0 |
| b6e9cbe06d1926db | ramp | raw | mosum24 | 0.005 | 0 | 0.01125 | 0.01125 | 259.0 |
| b6e9cbe06d1926db | ramp | raw | mosum168 | 0.05 | 0 | 0.665 | 0.665 | 304.0 |
| b6e9cbe06d1926db | ramp | raw | mosum168 | 0.005 | 0 | 0.52375 | 0.52375 | 326.0 |
| b6e9cbe06d1926db | ramp | raw | ph_running | 0.05 | 0 | 0.50125 | 0.50125 | 372.0 |
| b6e9cbe06d1926db | ramp | raw | ph_running | 0.005 | 0 | 0.39875 | 0.39875 | 428.0 |
| b6e9cbe06d1926db | ramp | raw | clipped_cusum | 0.05 | 0 | 0.3925 | 0.3925 | 404.0 |
| b6e9cbe06d1926db | ramp | raw | clipped_cusum | 0.005 | 0 | 0.3425 | 0.3425 | 423.5 |
| b6e9cbe06d1926db | ramp | hour | cusum025 | 0.05 | 0 | 0.3875 | 0.3875 | 402.0 |
| b6e9cbe06d1926db | ramp | hour | cusum025 | 0.005 | 0 | 0.33375 | 0.33375 | 423.0 |
| b6e9cbe06d1926db | ramp | hour | cusum050 | 0.05 | 0 | 0.37625 | 0.37625 | 385.0 |
| b6e9cbe06d1926db | ramp | hour | cusum050 | 0.005 | 0 | 0.34875 | 0.34875 | 399.0 |
| b6e9cbe06d1926db | ramp | hour | ewma005 | 0.05 | 0 | 0.3825 | 0.375 | 352.5 |
| b6e9cbe06d1926db | ramp | hour | ewma005 | 0.005 | 0 | 0.29875 | 0.29875 | 362.0 |
| b6e9cbe06d1926db | ramp | hour | ewma020 | 0.05 | 0 | 0.34875 | 0.3325 | 348.0 |
| b6e9cbe06d1926db | ramp | hour | ewma020 | 0.005 | 0 | 0.215 | 0.21375 | 408.0 |
| b6e9cbe06d1926db | ramp | hour | mean24 | 0.05 | 0 | 0.3775 | 0.35875 | 349.0 |
| b6e9cbe06d1926db | ramp | hour | mean24 | 0.005 | 0 | 0.2775 | 0.27625 | 378.0 |
| b6e9cbe06d1926db | ramp | hour | mean168 | 0.05 | 0 | 0.37875 | 0.37375 | 350.0 |
| b6e9cbe06d1926db | ramp | hour | mean168 | 0.005 | 0 | 0.32875 | 0.32875 | 374.0 |
| b6e9cbe06d1926db | ramp | hour | mean672 | 0.05 | 0 | 0.3475 | 0.3475 | 491.0 |
| b6e9cbe06d1926db | ramp | hour | mean672 | 0.005 | 0 | 0.32375 | 0.32375 | 491.0 |
| b6e9cbe06d1926db | ramp | hour | scan_multiscale | 0.05 | 0 | 0.3875 | 0.3875 | 394.5 |
| b6e9cbe06d1926db | ramp | hour | scan_multiscale | 0.005 | 0 | 0.35 | 0.35 | 419.0 |
| b6e9cbe06d1926db | ramp | hour | mosum24 | 0.05 | 0 | 0.09 | 0.085 | 264.0 |
| b6e9cbe06d1926db | ramp | hour | mosum24 | 0.005 | 0 | 0.01125 | 0.01125 | 259.0 |
| b6e9cbe06d1926db | ramp | hour | mosum168 | 0.05 | 0 | 0.6675 | 0.6675 | 303.5 |
| b6e9cbe06d1926db | ramp | hour | mosum168 | 0.005 | 0 | 0.52625 | 0.52625 | 324.0 |
| b6e9cbe06d1926db | ramp | hour | ph_running | 0.05 | 0 | 0.505 | 0.505 | 373.0 |
| b6e9cbe06d1926db | ramp | hour | ph_running | 0.005 | 0 | 0.4025 | 0.4025 | 423.5 |
| b6e9cbe06d1926db | ramp | hour | clipped_cusum | 0.05 | 0 | 0.38875 | 0.38875 | 409.0 |
| b6e9cbe06d1926db | ramp | hour | clipped_cusum | 0.005 | 0 | 0.335 | 0.335 | 423.0 |
| b6e9cbe06d1926db | ramp | fourier_short | cusum025 | 0.05 | 0 | 0.3975 | 0.3975 | 398.5 |
| b6e9cbe06d1926db | ramp | fourier_short | cusum025 | 0.005 | 0 | 0.3475 | 0.3475 | 413.5 |
| b6e9cbe06d1926db | ramp | fourier_short | cusum050 | 0.05 | 0 | 0.38125 | 0.38125 | 389.0 |
| b6e9cbe06d1926db | ramp | fourier_short | cusum050 | 0.005 | 0 | 0.3475 | 0.3475 | 400.5 |
| b6e9cbe06d1926db | ramp | fourier_short | ewma005 | 0.05 | 0 | 0.41375 | 0.4075 | 335.0 |
| b6e9cbe06d1926db | ramp | fourier_short | ewma005 | 0.005 | 0 | 0.3375 | 0.33625 | 369.0 |
| b6e9cbe06d1926db | ramp | fourier_short | ewma020 | 0.05 | 0 | 0.37125 | 0.36 | 358.0 |
| b6e9cbe06d1926db | ramp | fourier_short | ewma020 | 0.005 | 0 | 0.215 | 0.215 | 410.0 |
| b6e9cbe06d1926db | ramp | fourier_short | mean24 | 0.05 | 0 | 0.4 | 0.39125 | 347.0 |
| b6e9cbe06d1926db | ramp | fourier_short | mean24 | 0.005 | 0 | 0.32 | 0.32 | 380.0 |
| b6e9cbe06d1926db | ramp | fourier_short | mean168 | 0.05 | 0 | 0.38125 | 0.37625 | 354.0 |
| b6e9cbe06d1926db | ramp | fourier_short | mean168 | 0.005 | 0 | 0.33 | 0.33 | 376.5 |
| b6e9cbe06d1926db | ramp | fourier_short | mean672 | 0.05 | 0 | 0.3475 | 0.3475 | 491.0 |
| b6e9cbe06d1926db | ramp | fourier_short | mean672 | 0.005 | 0 | 0.3175 | 0.3175 | 491.0 |
| b6e9cbe06d1926db | ramp | fourier_short | scan_multiscale | 0.05 | 0 | 0.385 | 0.385 | 393.0 |
| b6e9cbe06d1926db | ramp | fourier_short | scan_multiscale | 0.005 | 0 | 0.35 | 0.35 | 421.0 |
| b6e9cbe06d1926db | ramp | fourier_short | mosum24 | 0.05 | 0 | 0.08625 | 0.08125 | 283.0 |
| b6e9cbe06d1926db | ramp | fourier_short | mosum24 | 0.005 | 0 | 0.01 | 0.01 | 456.0 |
| b6e9cbe06d1926db | ramp | fourier_short | mosum168 | 0.05 | 0 | 0.66125 | 0.66125 | 305.0 |
| b6e9cbe06d1926db | ramp | fourier_short | mosum168 | 0.005 | 0 | 0.52875 | 0.52875 | 323.0 |
| b6e9cbe06d1926db | ramp | fourier_short | ph_running | 0.05 | 0 | 0.50125 | 0.50125 | 368.0 |
| b6e9cbe06d1926db | ramp | fourier_short | ph_running | 0.005 | 0 | 0.455 | 0.455 | 400.0 |
| b6e9cbe06d1926db | ramp | fourier_short | clipped_cusum | 0.05 | 0 | 0.39625 | 0.39625 | 400.0 |
| b6e9cbe06d1926db | ramp | fourier_short | clipped_cusum | 0.005 | 0 | 0.35125 | 0.35125 | 414.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | cusum025 | 0.05 | 0 | 0.35 | 0.35 | 371.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | cusum025 | 0.005 | 0 | 0.32875 | 0.32875 | 395.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | cusum050 | 0.05 | 0 | 0.36875 | 0.36875 | 343.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | cusum050 | 0.005 | 0 | 0.3425 | 0.3425 | 370.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | ewma005 | 0.05 | 0 | 0.51625 | 0.51 | 257.5 |
| b6e9cbe06d1926db | ramp | fourier_covered | ewma005 | 0.005 | 0 | 0.45125 | 0.45125 | 288.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | ewma020 | 0.05 | 0 | 0.44375 | 0.4375 | 304.5 |
| b6e9cbe06d1926db | ramp | fourier_covered | ewma020 | 0.005 | 0 | 0.32375 | 0.32375 | 403.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | mean24 | 0.05 | 0 | 0.515 | 0.5075 | 268.5 |
| b6e9cbe06d1926db | ramp | fourier_covered | mean24 | 0.005 | 0 | 0.4325 | 0.43125 | 313.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | mean168 | 0.05 | 0 | 0.52375 | 0.51875 | 249.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | mean168 | 0.005 | 0 | 0.4925 | 0.4925 | 271.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | mean672 | 0.05 | 0 | 0.3525 | 0.3525 | 491.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | mean672 | 0.005 | 0 | 0.3375 | 0.3375 | 491.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | scan_multiscale | 0.05 | 0 | 0.37 | 0.37 | 372.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | scan_multiscale | 0.005 | 0 | 0.34625 | 0.34625 | 404.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | mosum24 | 0.05 | 0 | 0.09875 | 0.0925 | 297.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | mosum24 | 0.005 | 0 | 0.00625 | 0.00625 | 458.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | mosum168 | 0.05 | 0 | 1 | 1.0 | 221.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | mosum168 | 0.005 | 0 | 0.9325 | 0.9325 | 264.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | ph_running | 0.05 | 0 | 1 | 1.0 | 293.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | ph_running | 0.005 | 0 | 1 | 1.0 | 335.5 |
| b6e9cbe06d1926db | ramp | fourier_covered | clipped_cusum | 0.05 | 0 | 0.34875 | 0.34875 | 372.0 |
| b6e9cbe06d1926db | ramp | fourier_covered | clipped_cusum | 0.005 | 0 | 0.33 | 0.33 | 396.0 |
| b6e9cbe06d1926db | ramp | context | cusum025 | 0.05 | 0 | 1 | 0.99375 | 172.0 |
| b6e9cbe06d1926db | ramp | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 195.0 |
| b6e9cbe06d1926db | ramp | context | cusum050 | 0.05 | 0 | 1 | 0.99375 | 218.0 |
| b6e9cbe06d1926db | ramp | context | cusum050 | 0.005 | 0 | 1 | 1.0 | 241.0 |
| b6e9cbe06d1926db | ramp | context | ewma005 | 0.05 | 0 | 1 | 0.99125 | 197.0 |
| b6e9cbe06d1926db | ramp | context | ewma005 | 0.005 | 0 | 1 | 1.0 | 244.5 |
| b6e9cbe06d1926db | ramp | context | ewma020 | 0.05 | 0 | 1 | 0.99 | 310.0 |
| b6e9cbe06d1926db | ramp | context | ewma020 | 0.005 | 0 | 0.945 | 0.945 | 427.0 |
| b6e9cbe06d1926db | ramp | context | mean24 | 0.05 | 0 | 1 | 0.99 | 223.0 |
| b6e9cbe06d1926db | ramp | context | mean24 | 0.005 | 0 | 1 | 1.0 | 279.0 |
| b6e9cbe06d1926db | ramp | context | mean168 | 0.05 | 0 | 1 | 0.99875 | 168.0 |
| b6e9cbe06d1926db | ramp | context | mean168 | 0.005 | 0 | 1 | 1.0 | 193.0 |
| b6e9cbe06d1926db | ramp | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b6e9cbe06d1926db | ramp | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b6e9cbe06d1926db | ramp | context | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 184.0 |
| b6e9cbe06d1926db | ramp | context | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 212.0 |
| b6e9cbe06d1926db | ramp | context | mosum24 | 0.05 | 0 | 0.10375 | 0.0975 | 288.0 |
| b6e9cbe06d1926db | ramp | context | mosum24 | 0.005 | 0 | 0.0075 | 0.0075 | 456.0 |
| b6e9cbe06d1926db | ramp | context | mosum168 | 0.05 | 0 | 1 | 1.0 | 191.0 |
| b6e9cbe06d1926db | ramp | context | mosum168 | 0.005 | 0 | 1 | 1.0 | 224.0 |
| b6e9cbe06d1926db | ramp | context | ph_running | 0.05 | 0 | 1 | 0.99875 | 185.0 |
| b6e9cbe06d1926db | ramp | context | ph_running | 0.005 | 0 | 1 | 1.0 | 228.0 |
| b6e9cbe06d1926db | ramp | context | clipped_cusum | 0.05 | 0 | 1 | 0.9975 | 171.0 |
| b6e9cbe06d1926db | ramp | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 193.5 |
| b6e9cbe06d1926db | ramp | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.9925 | 171.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 191.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.9925 | 217.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | cusum050 | 0.005 | 0 | 1 | 1.0 | 240.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.99125 | 196.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | ewma005 | 0.005 | 0 | 1 | 1.0 | 242.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | ewma020 | 0.05 | 0 | 1 | 0.99 | 309.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | ewma020 | 0.005 | 0 | 0.9425 | 0.9425 | 425.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.99 | 223.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | mean24 | 0.005 | 0 | 1 | 1.0 | 279.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.99875 | 168.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 191.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 184.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 212.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | mosum24 | 0.05 | 0 | 0.10625 | 0.1 | 276.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | mosum24 | 0.005 | 0 | 0.0075 | 0.0075 | 456.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | mosum168 | 0.05 | 0 | 1 | 1.0 | 190.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | mosum168 | 0.005 | 0 | 1 | 1.0 | 222.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | ph_running | 0.05 | 0 | 1 | 0.99875 | 185.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 223.5 |
| b6e9cbe06d1926db | ramp | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.99625 | 171.0 |
| b6e9cbe06d1926db | ramp | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 191.5 |
| 55508c78f6ce637e | step_mid | raw | cusum025 | 0.05 | 0 | 0.2975 | 0.2975 | 373.5 |
| 55508c78f6ce637e | step_mid | raw | cusum025 | 0.005 | 0 | 0.26125 | 0.26125 | 414.0 |
| 55508c78f6ce637e | step_mid | raw | cusum050 | 0.05 | 0 | 0.30875 | 0.30875 | 321.0 |
| 55508c78f6ce637e | step_mid | raw | cusum050 | 0.005 | 0 | 0.27375 | 0.27375 | 378.0 |
| 55508c78f6ce637e | step_mid | raw | ewma005 | 0.05 | 0 | 0.31375 | 0.31375 | 128.0 |
| 55508c78f6ce637e | step_mid | raw | ewma005 | 0.005 | 0 | 0.225 | 0.225 | 277.0 |
| 55508c78f6ce637e | step_mid | raw | ewma020 | 0.05 | 0 | 0.26125 | 0.25875 | 259.0 |
| 55508c78f6ce637e | step_mid | raw | ewma020 | 0.005 | 0 | 0.07125 | 0.07125 | 383.0 |
| 55508c78f6ce637e | step_mid | raw | mean24 | 0.05 | 0 | 0.30875 | 0.3075 | 152.0 |
| 55508c78f6ce637e | step_mid | raw | mean24 | 0.005 | 0 | 0.18625 | 0.18625 | 320.0 |
| 55508c78f6ce637e | step_mid | raw | mean168 | 0.05 | 0 | 0.31875 | 0.31875 | 141.0 |
| 55508c78f6ce637e | step_mid | raw | mean168 | 0.005 | 0 | 0.27625 | 0.27625 | 162.0 |
| 55508c78f6ce637e | step_mid | raw | mean672 | 0.05 | 0 | 0.29875 | 0.29875 | 491.0 |
| 55508c78f6ce637e | step_mid | raw | mean672 | 0.005 | 0 | 0.27 | 0.27 | 491.0 |
| 55508c78f6ce637e | step_mid | raw | scan_multiscale | 0.05 | 0 | 0.29875 | 0.29875 | 341.0 |
| 55508c78f6ce637e | step_mid | raw | scan_multiscale | 0.005 | 0 | 0.27 | 0.27 | 491.0 |
| 55508c78f6ce637e | step_mid | raw | mosum24 | 0.05 | 0 | 0.1075 | 0.09625 | 23.0 |
| 55508c78f6ce637e | step_mid | raw | mosum24 | 0.005 | 0 | 0.02625 | 0.025 | 20.0 |
| 55508c78f6ce637e | step_mid | raw | mosum168 | 0.05 | 0 | 0.8725 | 0.8725 | 155.0 |
| 55508c78f6ce637e | step_mid | raw | mosum168 | 0.005 | 0 | 0.61625 | 0.61625 | 155.0 |
| 55508c78f6ce637e | step_mid | raw | ph_running | 0.05 | 0 | 0.63125 | 0.63125 | 232.0 |
| 55508c78f6ce637e | step_mid | raw | ph_running | 0.005 | 0 | 0.47375 | 0.47375 | 327.0 |
| 55508c78f6ce637e | step_mid | raw | clipped_cusum | 0.05 | 0 | 0.295 | 0.295 | 374.5 |
| 55508c78f6ce637e | step_mid | raw | clipped_cusum | 0.005 | 0 | 0.26125 | 0.26125 | 413.0 |
| 55508c78f6ce637e | step_mid | hour | cusum025 | 0.05 | 0 | 0.2975 | 0.2975 | 373.5 |
| 55508c78f6ce637e | step_mid | hour | cusum025 | 0.005 | 0 | 0.26125 | 0.26125 | 415.0 |
| 55508c78f6ce637e | step_mid | hour | cusum050 | 0.05 | 0 | 0.31 | 0.31 | 322.0 |
| 55508c78f6ce637e | step_mid | hour | cusum050 | 0.005 | 0 | 0.2725 | 0.2725 | 378.5 |
| 55508c78f6ce637e | step_mid | hour | ewma005 | 0.05 | 0 | 0.315 | 0.315 | 128.5 |
| 55508c78f6ce637e | step_mid | hour | ewma005 | 0.005 | 0 | 0.2225 | 0.2225 | 281.0 |
| 55508c78f6ce637e | step_mid | hour | ewma020 | 0.05 | 0 | 0.2525 | 0.25 | 258.0 |
| 55508c78f6ce637e | step_mid | hour | ewma020 | 0.005 | 0 | 0.07375 | 0.07375 | 383.0 |
| 55508c78f6ce637e | step_mid | hour | mean24 | 0.05 | 0 | 0.30875 | 0.3075 | 152.0 |
| 55508c78f6ce637e | step_mid | hour | mean24 | 0.005 | 0 | 0.1875 | 0.1875 | 317.5 |
| 55508c78f6ce637e | step_mid | hour | mean168 | 0.05 | 0 | 0.3175 | 0.3175 | 141.0 |
| 55508c78f6ce637e | step_mid | hour | mean168 | 0.005 | 0 | 0.27625 | 0.27625 | 162.0 |
| 55508c78f6ce637e | step_mid | hour | mean672 | 0.05 | 0 | 0.29875 | 0.29875 | 491.0 |
| 55508c78f6ce637e | step_mid | hour | mean672 | 0.005 | 0 | 0.27 | 0.27 | 491.0 |
| 55508c78f6ce637e | step_mid | hour | scan_multiscale | 0.05 | 0 | 0.29875 | 0.29875 | 341.0 |
| 55508c78f6ce637e | step_mid | hour | scan_multiscale | 0.005 | 0 | 0.27 | 0.27 | 491.0 |
| 55508c78f6ce637e | step_mid | hour | mosum24 | 0.05 | 0 | 0.1075 | 0.09625 | 23.0 |
| 55508c78f6ce637e | step_mid | hour | mosum24 | 0.005 | 0 | 0.02625 | 0.025 | 20.0 |
| 55508c78f6ce637e | step_mid | hour | mosum168 | 0.05 | 0 | 0.8725 | 0.8725 | 155.0 |
| 55508c78f6ce637e | step_mid | hour | mosum168 | 0.005 | 0 | 0.6125 | 0.6125 | 155.0 |
| 55508c78f6ce637e | step_mid | hour | ph_running | 0.05 | 0 | 0.63125 | 0.63125 | 233.0 |
| 55508c78f6ce637e | step_mid | hour | ph_running | 0.005 | 0 | 0.47625 | 0.47625 | 324.0 |
| 55508c78f6ce637e | step_mid | hour | clipped_cusum | 0.05 | 0 | 0.295 | 0.295 | 374.5 |
| 55508c78f6ce637e | step_mid | hour | clipped_cusum | 0.005 | 0 | 0.2625 | 0.2625 | 413.0 |
| 55508c78f6ce637e | step_mid | fourier_short | cusum025 | 0.05 | 0 | 0.2975 | 0.2975 | 374.0 |
| 55508c78f6ce637e | step_mid | fourier_short | cusum025 | 0.005 | 0 | 0.26125 | 0.26125 | 414.0 |
| 55508c78f6ce637e | step_mid | fourier_short | cusum050 | 0.05 | 0 | 0.3075 | 0.3075 | 322.0 |
| 55508c78f6ce637e | step_mid | fourier_short | cusum050 | 0.005 | 0 | 0.27375 | 0.27375 | 379.0 |
| 55508c78f6ce637e | step_mid | fourier_short | ewma005 | 0.05 | 0 | 0.3125 | 0.3125 | 123.5 |
| 55508c78f6ce637e | step_mid | fourier_short | ewma005 | 0.005 | 0 | 0.2225 | 0.2225 | 291.5 |
| 55508c78f6ce637e | step_mid | fourier_short | ewma020 | 0.05 | 0 | 0.2675 | 0.265 | 246.0 |
| 55508c78f6ce637e | step_mid | fourier_short | ewma020 | 0.005 | 0 | 0.0725 | 0.0725 | 396.0 |
| 55508c78f6ce637e | step_mid | fourier_short | mean24 | 0.05 | 0 | 0.315 | 0.315 | 144.5 |
| 55508c78f6ce637e | step_mid | fourier_short | mean24 | 0.005 | 0 | 0.17125 | 0.17125 | 334.0 |
| 55508c78f6ce637e | step_mid | fourier_short | mean168 | 0.05 | 0 | 0.3175 | 0.3175 | 141.0 |
| 55508c78f6ce637e | step_mid | fourier_short | mean168 | 0.005 | 0 | 0.27625 | 0.27625 | 162.0 |
| 55508c78f6ce637e | step_mid | fourier_short | mean672 | 0.05 | 0 | 0.29875 | 0.29875 | 491.0 |
| 55508c78f6ce637e | step_mid | fourier_short | mean672 | 0.005 | 0 | 0.27 | 0.27 | 491.0 |
| 55508c78f6ce637e | step_mid | fourier_short | scan_multiscale | 0.05 | 0 | 0.29875 | 0.29875 | 341.0 |
| 55508c78f6ce637e | step_mid | fourier_short | scan_multiscale | 0.005 | 0 | 0.27 | 0.27 | 491.0 |
| 55508c78f6ce637e | step_mid | fourier_short | mosum24 | 0.05 | 0 | 0.1075 | 0.095 | 26.0 |
| 55508c78f6ce637e | step_mid | fourier_short | mosum24 | 0.005 | 0 | 0.0275 | 0.02625 | 24.0 |
| 55508c78f6ce637e | step_mid | fourier_short | mosum168 | 0.05 | 0 | 0.8725 | 0.8725 | 155.0 |
| 55508c78f6ce637e | step_mid | fourier_short | mosum168 | 0.005 | 0 | 0.61625 | 0.61625 | 155.0 |
| 55508c78f6ce637e | step_mid | fourier_short | ph_running | 0.05 | 0 | 0.635 | 0.635 | 232.5 |
| 55508c78f6ce637e | step_mid | fourier_short | ph_running | 0.005 | 0 | 0.4775 | 0.4775 | 329.0 |
| 55508c78f6ce637e | step_mid | fourier_short | clipped_cusum | 0.05 | 0 | 0.295 | 0.295 | 374.0 |
| 55508c78f6ce637e | step_mid | fourier_short | clipped_cusum | 0.005 | 0 | 0.26125 | 0.26125 | 413.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 0.2975 | 0.2975 | 374.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | cusum025 | 0.005 | 0 | 0.26125 | 0.26125 | 414.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | cusum050 | 0.05 | 0 | 0.3075 | 0.3075 | 322.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | cusum050 | 0.005 | 0 | 0.27375 | 0.27375 | 379.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | ewma005 | 0.05 | 0 | 0.3125 | 0.3125 | 123.5 |
| 55508c78f6ce637e | step_mid | fourier_covered | ewma005 | 0.005 | 0 | 0.2225 | 0.2225 | 291.5 |
| 55508c78f6ce637e | step_mid | fourier_covered | ewma020 | 0.05 | 0 | 0.2675 | 0.265 | 246.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | ewma020 | 0.005 | 0 | 0.0725 | 0.0725 | 396.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | mean24 | 0.05 | 0 | 0.315 | 0.315 | 144.5 |
| 55508c78f6ce637e | step_mid | fourier_covered | mean24 | 0.005 | 0 | 0.17125 | 0.17125 | 334.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | mean168 | 0.05 | 0 | 0.3175 | 0.3175 | 141.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | mean168 | 0.005 | 0 | 0.27625 | 0.27625 | 162.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | mean672 | 0.05 | 0 | 0.29875 | 0.29875 | 491.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | mean672 | 0.005 | 0 | 0.27 | 0.27 | 491.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | scan_multiscale | 0.05 | 0 | 0.29875 | 0.29875 | 341.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | scan_multiscale | 0.005 | 0 | 0.27 | 0.27 | 491.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | mosum24 | 0.05 | 0 | 0.1075 | 0.095 | 26.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | mosum24 | 0.005 | 0 | 0.0275 | 0.02625 | 24.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | mosum168 | 0.05 | 0 | 0.8725 | 0.8725 | 155.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | mosum168 | 0.005 | 0 | 0.61625 | 0.61625 | 155.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | ph_running | 0.05 | 0 | 0.635 | 0.635 | 232.5 |
| 55508c78f6ce637e | step_mid | fourier_covered | ph_running | 0.005 | 0 | 0.4775 | 0.4775 | 329.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | clipped_cusum | 0.05 | 0 | 0.295 | 0.295 | 374.0 |
| 55508c78f6ce637e | step_mid | fourier_covered | clipped_cusum | 0.005 | 0 | 0.26125 | 0.26125 | 413.0 |
| 55508c78f6ce637e | step_mid | context | cusum025 | 0.05 | 0 | 1 | 0.99125 | 61.0 |
| 55508c78f6ce637e | step_mid | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 96.0 |
| 55508c78f6ce637e | step_mid | context | cusum050 | 0.05 | 0 | 0.97125 | 0.96 | 97.5 |
| 55508c78f6ce637e | step_mid | context | cusum050 | 0.005 | 0 | 0.9 | 0.8975 | 142.0 |
| 55508c78f6ce637e | step_mid | context | ewma005 | 0.05 | 0 | 0.9925 | 0.9825 | 82.0 |
| 55508c78f6ce637e | step_mid | context | ewma005 | 0.005 | 0 | 0.7825 | 0.7825 | 179.0 |
| 55508c78f6ce637e | step_mid | context | ewma020 | 0.05 | 0 | 0.44875 | 0.4375 | 224.0 |
| 55508c78f6ce637e | step_mid | context | ewma020 | 0.005 | 0 | 0.08375 | 0.08375 | 206.0 |
| 55508c78f6ce637e | step_mid | context | mean24 | 0.05 | 0 | 0.955 | 0.945 | 105.5 |
| 55508c78f6ce637e | step_mid | context | mean24 | 0.005 | 0 | 0.50625 | 0.50625 | 216.0 |
| 55508c78f6ce637e | step_mid | context | mean168 | 0.05 | 0 | 1 | 0.9975 | 86.5 |
| 55508c78f6ce637e | step_mid | context | mean168 | 0.005 | 0 | 0.99875 | 0.99875 | 120.0 |
| 55508c78f6ce637e | step_mid | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 55508c78f6ce637e | step_mid | context | mean672 | 0.005 | 0 | 0.99875 | 0.99875 | 491.0 |
| 55508c78f6ce637e | step_mid | context | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 70.0 |
| 55508c78f6ce637e | step_mid | context | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 129.0 |
| 55508c78f6ce637e | step_mid | context | mosum24 | 0.05 | 0 | 0.12 | 0.10875 | 23.0 |
| 55508c78f6ce637e | step_mid | context | mosum24 | 0.005 | 0 | 0.03 | 0.02875 | 20.0 |
| 55508c78f6ce637e | step_mid | context | mosum168 | 0.05 | 0 | 0.98125 | 0.98125 | 155.0 |
| 55508c78f6ce637e | step_mid | context | mosum168 | 0.005 | 0 | 0.8775 | 0.8775 | 155.0 |
| 55508c78f6ce637e | step_mid | context | ph_running | 0.05 | 0 | 1 | 1.0 | 93.5 |
| 55508c78f6ce637e | step_mid | context | ph_running | 0.005 | 0 | 0.99 | 0.99 | 154.0 |
| 55508c78f6ce637e | step_mid | context | clipped_cusum | 0.05 | 0 | 1 | 0.99 | 60.0 |
| 55508c78f6ce637e | step_mid | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 92.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.98875 | 58.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 83.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | cusum050 | 0.05 | 0 | 0.98875 | 0.97625 | 98.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | cusum050 | 0.005 | 0 | 0.9325 | 0.93125 | 142.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | ewma005 | 0.05 | 0 | 0.99875 | 0.98625 | 80.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | ewma005 | 0.005 | 0 | 0.85 | 0.85 | 168.5 |
| 55508c78f6ce637e | step_mid | oracle_profile | ewma020 | 0.05 | 0 | 0.4375 | 0.43125 | 223.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | ewma020 | 0.005 | 0 | 0.07625 | 0.07625 | 208.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | mean24 | 0.05 | 0 | 0.9725 | 0.96375 | 103.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | mean24 | 0.005 | 0 | 0.51 | 0.51 | 244.5 |
| 55508c78f6ce637e | step_mid | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.9975 | 81.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 106.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.9925 | 67.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 122.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | mosum24 | 0.05 | 0 | 0.12 | 0.11 | 23.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | mosum24 | 0.005 | 0 | 0.03 | 0.02875 | 20.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | mosum168 | 0.05 | 0 | 0.98375 | 0.98375 | 155.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | mosum168 | 0.005 | 0 | 0.87 | 0.87 | 155.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | ph_running | 0.05 | 0 | 0.99875 | 0.99875 | 93.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | ph_running | 0.005 | 0 | 0.99375 | 0.99375 | 151.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 56.0 |
| 55508c78f6ce637e | step_mid | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 80.0 |
| 55508c78f6ce637e | ramp | raw | cusum025 | 0.05 | 0 | 0.3225 | 0.3225 | 402.5 |
| 55508c78f6ce637e | ramp | raw | cusum025 | 0.005 | 0 | 0.2975 | 0.2975 | 438.0 |
| 55508c78f6ce637e | ramp | raw | cusum050 | 0.05 | 0 | 0.345 | 0.345 | 374.0 |
| 55508c78f6ce637e | ramp | raw | cusum050 | 0.005 | 0 | 0.31 | 0.31 | 416.0 |
| 55508c78f6ce637e | ramp | raw | ewma005 | 0.05 | 0 | 0.4525 | 0.45125 | 301.0 |
| 55508c78f6ce637e | ramp | raw | ewma005 | 0.005 | 0 | 0.38625 | 0.38625 | 351.0 |
| 55508c78f6ce637e | ramp | raw | ewma020 | 0.05 | 0 | 0.395 | 0.39375 | 354.0 |
| 55508c78f6ce637e | ramp | raw | ewma020 | 0.005 | 0 | 0.21125 | 0.21125 | 430.0 |
| 55508c78f6ce637e | ramp | raw | mean24 | 0.05 | 0 | 0.43625 | 0.435 | 316.0 |
| 55508c78f6ce637e | ramp | raw | mean24 | 0.005 | 0 | 0.3425 | 0.3425 | 382.5 |
| 55508c78f6ce637e | ramp | raw | mean168 | 0.05 | 0 | 0.4575 | 0.4575 | 293.5 |
| 55508c78f6ce637e | ramp | raw | mean168 | 0.005 | 0 | 0.40875 | 0.40875 | 326.0 |
| 55508c78f6ce637e | ramp | raw | mean672 | 0.05 | 0 | 0.325 | 0.325 | 491.0 |
| 55508c78f6ce637e | ramp | raw | mean672 | 0.005 | 0 | 0.30625 | 0.30625 | 491.0 |
| 55508c78f6ce637e | ramp | raw | scan_multiscale | 0.05 | 0 | 0.335 | 0.335 | 402.5 |
| 55508c78f6ce637e | ramp | raw | scan_multiscale | 0.005 | 0 | 0.31125 | 0.31125 | 438.0 |
| 55508c78f6ce637e | ramp | raw | mosum24 | 0.05 | 0 | 0.055 | 0.045 | 333.5 |
| 55508c78f6ce637e | ramp | raw | mosum24 | 0.005 | 0 | 0.0075 | 0.005 | 431.5 |
| 55508c78f6ce637e | ramp | raw | mosum168 | 0.05 | 0 | 0.8175 | 0.8175 | 278.0 |
| 55508c78f6ce637e | ramp | raw | mosum168 | 0.005 | 0 | 0.5375 | 0.5375 | 327.5 |
| 55508c78f6ce637e | ramp | raw | ph_running | 0.05 | 0 | 0.92125 | 0.92125 | 360.0 |
| 55508c78f6ce637e | ramp | raw | ph_running | 0.005 | 0 | 0.79 | 0.79 | 400.5 |
| 55508c78f6ce637e | ramp | raw | clipped_cusum | 0.05 | 0 | 0.32125 | 0.32125 | 405.0 |
| 55508c78f6ce637e | ramp | raw | clipped_cusum | 0.005 | 0 | 0.2975 | 0.2975 | 435.5 |
| 55508c78f6ce637e | ramp | hour | cusum025 | 0.05 | 0 | 0.3225 | 0.3225 | 402.5 |
| 55508c78f6ce637e | ramp | hour | cusum025 | 0.005 | 0 | 0.2975 | 0.2975 | 438.0 |
| 55508c78f6ce637e | ramp | hour | cusum050 | 0.05 | 0 | 0.345 | 0.345 | 374.5 |
| 55508c78f6ce637e | ramp | hour | cusum050 | 0.005 | 0 | 0.31 | 0.31 | 416.0 |
| 55508c78f6ce637e | ramp | hour | ewma005 | 0.05 | 0 | 0.45125 | 0.45 | 303.5 |
| 55508c78f6ce637e | ramp | hour | ewma005 | 0.005 | 0 | 0.385 | 0.385 | 349.5 |
| 55508c78f6ce637e | ramp | hour | ewma020 | 0.05 | 0 | 0.39375 | 0.3925 | 357.0 |
| 55508c78f6ce637e | ramp | hour | ewma020 | 0.005 | 0 | 0.20875 | 0.20875 | 430.0 |
| 55508c78f6ce637e | ramp | hour | mean24 | 0.05 | 0 | 0.43625 | 0.435 | 314.0 |
| 55508c78f6ce637e | ramp | hour | mean24 | 0.005 | 0 | 0.34625 | 0.34625 | 382.0 |
| 55508c78f6ce637e | ramp | hour | mean168 | 0.05 | 0 | 0.4575 | 0.4575 | 293.0 |
| 55508c78f6ce637e | ramp | hour | mean168 | 0.005 | 0 | 0.41 | 0.41 | 325.5 |
| 55508c78f6ce637e | ramp | hour | mean672 | 0.05 | 0 | 0.325 | 0.325 | 491.0 |
| 55508c78f6ce637e | ramp | hour | mean672 | 0.005 | 0 | 0.305 | 0.305 | 491.0 |
| 55508c78f6ce637e | ramp | hour | scan_multiscale | 0.05 | 0 | 0.335 | 0.335 | 402.0 |
| 55508c78f6ce637e | ramp | hour | scan_multiscale | 0.005 | 0 | 0.31 | 0.31 | 440.0 |
| 55508c78f6ce637e | ramp | hour | mosum24 | 0.05 | 0 | 0.05625 | 0.04625 | 323.0 |
| 55508c78f6ce637e | ramp | hour | mosum24 | 0.005 | 0 | 0.0075 | 0.005 | 431.5 |
| 55508c78f6ce637e | ramp | hour | mosum168 | 0.05 | 0 | 0.81625 | 0.81625 | 278.0 |
| 55508c78f6ce637e | ramp | hour | mosum168 | 0.005 | 0 | 0.5375 | 0.5375 | 328.0 |
| 55508c78f6ce637e | ramp | hour | ph_running | 0.05 | 0 | 0.92375 | 0.92375 | 360.0 |
| 55508c78f6ce637e | ramp | hour | ph_running | 0.005 | 0 | 0.79125 | 0.79125 | 399.0 |
| 55508c78f6ce637e | ramp | hour | clipped_cusum | 0.05 | 0 | 0.32125 | 0.32125 | 404.0 |
| 55508c78f6ce637e | ramp | hour | clipped_cusum | 0.005 | 0 | 0.2975 | 0.2975 | 435.0 |
| 55508c78f6ce637e | ramp | fourier_short | cusum025 | 0.05 | 0 | 0.3225 | 0.3225 | 402.0 |
| 55508c78f6ce637e | ramp | fourier_short | cusum025 | 0.005 | 0 | 0.29625 | 0.29625 | 438.0 |
| 55508c78f6ce637e | ramp | fourier_short | cusum050 | 0.05 | 0 | 0.345 | 0.345 | 375.5 |
| 55508c78f6ce637e | ramp | fourier_short | cusum050 | 0.005 | 0 | 0.31125 | 0.31125 | 415.0 |
| 55508c78f6ce637e | ramp | fourier_short | ewma005 | 0.05 | 0 | 0.44875 | 0.4475 | 302.0 |
| 55508c78f6ce637e | ramp | fourier_short | ewma005 | 0.005 | 0 | 0.3775 | 0.3775 | 351.5 |
| 55508c78f6ce637e | ramp | fourier_short | ewma020 | 0.05 | 0 | 0.3975 | 0.395 | 354.0 |
| 55508c78f6ce637e | ramp | fourier_short | ewma020 | 0.005 | 0 | 0.20375 | 0.20375 | 430.0 |
| 55508c78f6ce637e | ramp | fourier_short | mean24 | 0.05 | 0 | 0.43875 | 0.4375 | 309.0 |
| 55508c78f6ce637e | ramp | fourier_short | mean24 | 0.005 | 0 | 0.3375 | 0.3375 | 386.0 |
| 55508c78f6ce637e | ramp | fourier_short | mean168 | 0.05 | 0 | 0.4575 | 0.4575 | 293.5 |
| 55508c78f6ce637e | ramp | fourier_short | mean168 | 0.005 | 0 | 0.40875 | 0.40875 | 327.0 |
| 55508c78f6ce637e | ramp | fourier_short | mean672 | 0.05 | 0 | 0.325 | 0.325 | 491.0 |
| 55508c78f6ce637e | ramp | fourier_short | mean672 | 0.005 | 0 | 0.30625 | 0.30625 | 491.0 |
| 55508c78f6ce637e | ramp | fourier_short | scan_multiscale | 0.05 | 0 | 0.335 | 0.335 | 402.0 |
| 55508c78f6ce637e | ramp | fourier_short | scan_multiscale | 0.005 | 0 | 0.31125 | 0.31125 | 438.0 |
| 55508c78f6ce637e | ramp | fourier_short | mosum24 | 0.05 | 0 | 0.05625 | 0.04625 | 352.0 |
| 55508c78f6ce637e | ramp | fourier_short | mosum24 | 0.005 | 0 | 0.0075 | 0.00625 | 429.0 |
| 55508c78f6ce637e | ramp | fourier_short | mosum168 | 0.05 | 0 | 0.8175 | 0.8175 | 278.0 |
| 55508c78f6ce637e | ramp | fourier_short | mosum168 | 0.005 | 0 | 0.5375 | 0.5375 | 326.5 |
| 55508c78f6ce637e | ramp | fourier_short | ph_running | 0.05 | 0 | 0.92875 | 0.92875 | 362.0 |
| 55508c78f6ce637e | ramp | fourier_short | ph_running | 0.005 | 0 | 0.79125 | 0.79125 | 402.0 |
| 55508c78f6ce637e | ramp | fourier_short | clipped_cusum | 0.05 | 0 | 0.32125 | 0.32125 | 405.0 |
| 55508c78f6ce637e | ramp | fourier_short | clipped_cusum | 0.005 | 0 | 0.2975 | 0.2975 | 436.0 |
| 55508c78f6ce637e | ramp | fourier_covered | cusum025 | 0.05 | 0 | 0.3225 | 0.3225 | 402.0 |
| 55508c78f6ce637e | ramp | fourier_covered | cusum025 | 0.005 | 0 | 0.29625 | 0.29625 | 438.0 |
| 55508c78f6ce637e | ramp | fourier_covered | cusum050 | 0.05 | 0 | 0.345 | 0.345 | 375.5 |
| 55508c78f6ce637e | ramp | fourier_covered | cusum050 | 0.005 | 0 | 0.31125 | 0.31125 | 415.0 |
| 55508c78f6ce637e | ramp | fourier_covered | ewma005 | 0.05 | 0 | 0.44875 | 0.4475 | 302.0 |
| 55508c78f6ce637e | ramp | fourier_covered | ewma005 | 0.005 | 0 | 0.3775 | 0.3775 | 351.5 |
| 55508c78f6ce637e | ramp | fourier_covered | ewma020 | 0.05 | 0 | 0.3975 | 0.395 | 354.0 |
| 55508c78f6ce637e | ramp | fourier_covered | ewma020 | 0.005 | 0 | 0.20375 | 0.20375 | 430.0 |
| 55508c78f6ce637e | ramp | fourier_covered | mean24 | 0.05 | 0 | 0.43875 | 0.4375 | 309.0 |
| 55508c78f6ce637e | ramp | fourier_covered | mean24 | 0.005 | 0 | 0.3375 | 0.3375 | 386.0 |
| 55508c78f6ce637e | ramp | fourier_covered | mean168 | 0.05 | 0 | 0.4575 | 0.4575 | 293.5 |
| 55508c78f6ce637e | ramp | fourier_covered | mean168 | 0.005 | 0 | 0.40875 | 0.40875 | 327.0 |
| 55508c78f6ce637e | ramp | fourier_covered | mean672 | 0.05 | 0 | 0.325 | 0.325 | 491.0 |
| 55508c78f6ce637e | ramp | fourier_covered | mean672 | 0.005 | 0 | 0.30625 | 0.30625 | 491.0 |
| 55508c78f6ce637e | ramp | fourier_covered | scan_multiscale | 0.05 | 0 | 0.335 | 0.335 | 402.0 |
| 55508c78f6ce637e | ramp | fourier_covered | scan_multiscale | 0.005 | 0 | 0.31125 | 0.31125 | 438.0 |
| 55508c78f6ce637e | ramp | fourier_covered | mosum24 | 0.05 | 0 | 0.05625 | 0.04625 | 352.0 |
| 55508c78f6ce637e | ramp | fourier_covered | mosum24 | 0.005 | 0 | 0.0075 | 0.00625 | 429.0 |
| 55508c78f6ce637e | ramp | fourier_covered | mosum168 | 0.05 | 0 | 0.8175 | 0.8175 | 278.0 |
| 55508c78f6ce637e | ramp | fourier_covered | mosum168 | 0.005 | 0 | 0.5375 | 0.5375 | 326.5 |
| 55508c78f6ce637e | ramp | fourier_covered | ph_running | 0.05 | 0 | 0.92875 | 0.92875 | 362.0 |
| 55508c78f6ce637e | ramp | fourier_covered | ph_running | 0.005 | 0 | 0.79125 | 0.79125 | 402.0 |
| 55508c78f6ce637e | ramp | fourier_covered | clipped_cusum | 0.05 | 0 | 0.32125 | 0.32125 | 405.0 |
| 55508c78f6ce637e | ramp | fourier_covered | clipped_cusum | 0.005 | 0 | 0.2975 | 0.2975 | 436.0 |
| 55508c78f6ce637e | ramp | context | cusum025 | 0.05 | 0 | 1 | 0.99375 | 234.0 |
| 55508c78f6ce637e | ramp | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 277.0 |
| 55508c78f6ce637e | ramp | context | cusum050 | 0.05 | 0 | 1 | 0.98875 | 301.0 |
| 55508c78f6ce637e | ramp | context | cusum050 | 0.005 | 0 | 0.99875 | 0.9975 | 340.0 |
| 55508c78f6ce637e | ramp | context | ewma005 | 0.05 | 0 | 1 | 0.99 | 277.0 |
| 55508c78f6ce637e | ramp | context | ewma005 | 0.005 | 0 | 0.9925 | 0.98875 | 359.0 |
| 55508c78f6ce637e | ramp | context | ewma020 | 0.05 | 0 | 0.7525 | 0.74125 | 416.0 |
| 55508c78f6ce637e | ramp | context | ewma020 | 0.005 | 0 | 0.22375 | 0.22125 | 464.0 |
| 55508c78f6ce637e | ramp | context | mean24 | 0.05 | 0 | 1 | 0.99 | 313.5 |
| 55508c78f6ce637e | ramp | context | mean24 | 0.005 | 0 | 0.93125 | 0.93125 | 410.0 |
| 55508c78f6ce637e | ramp | context | mean168 | 0.05 | 0 | 1 | 0.99625 | 221.0 |
| 55508c78f6ce637e | ramp | context | mean168 | 0.005 | 0 | 1 | 1.0 | 276.0 |
| 55508c78f6ce637e | ramp | context | mean672 | 0.05 | 0 | 0.99875 | 0.99875 | 491.0 |
| 55508c78f6ce637e | ramp | context | mean672 | 0.005 | 0 | 0.99875 | 0.99875 | 491.0 |
| 55508c78f6ce637e | ramp | context | scan_multiscale | 0.05 | 0 | 1 | 0.99375 | 250.0 |
| 55508c78f6ce637e | ramp | context | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 295.0 |
| 55508c78f6ce637e | ramp | context | mosum24 | 0.05 | 0 | 0.06625 | 0.055 | 322.0 |
| 55508c78f6ce637e | ramp | context | mosum24 | 0.005 | 0 | 0.01125 | 0.00875 | 411.0 |
| 55508c78f6ce637e | ramp | context | mosum168 | 0.05 | 0 | 0.99625 | 0.99625 | 250.0 |
| 55508c78f6ce637e | ramp | context | mosum168 | 0.005 | 0 | 0.88125 | 0.88125 | 317.0 |
| 55508c78f6ce637e | ramp | context | ph_running | 0.05 | 0 | 1 | 1.0 | 239.0 |
| 55508c78f6ce637e | ramp | context | ph_running | 0.005 | 0 | 1 | 1.0 | 293.5 |
| 55508c78f6ce637e | ramp | context | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 233.0 |
| 55508c78f6ce637e | ramp | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 273.0 |
| 55508c78f6ce637e | ramp | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.99125 | 230.0 |
| 55508c78f6ce637e | ramp | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 266.0 |
| 55508c78f6ce637e | ramp | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.98875 | 303.0 |
| 55508c78f6ce637e | ramp | oracle_profile | cusum050 | 0.005 | 0 | 1 | 0.995 | 339.0 |
| 55508c78f6ce637e | ramp | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.9925 | 273.0 |
| 55508c78f6ce637e | ramp | oracle_profile | ewma005 | 0.005 | 0 | 1 | 0.99625 | 348.0 |
| 55508c78f6ce637e | ramp | oracle_profile | ewma020 | 0.05 | 0 | 0.7225 | 0.7125 | 418.0 |
| 55508c78f6ce637e | ramp | oracle_profile | ewma020 | 0.005 | 0 | 0.2325 | 0.23 | 470.5 |
| 55508c78f6ce637e | ramp | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.99125 | 306.0 |
| 55508c78f6ce637e | ramp | oracle_profile | mean24 | 0.005 | 0 | 0.94375 | 0.9425 | 414.0 |
| 55508c78f6ce637e | ramp | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.9975 | 213.0 |
| 55508c78f6ce637e | ramp | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 254.0 |
| 55508c78f6ce637e | ramp | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 55508c78f6ce637e | ramp | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 55508c78f6ce637e | ramp | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.9925 | 242.0 |
| 55508c78f6ce637e | ramp | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 293.5 |
| 55508c78f6ce637e | ramp | oracle_profile | mosum24 | 0.05 | 0 | 0.065 | 0.05375 | 321.0 |
| 55508c78f6ce637e | ramp | oracle_profile | mosum24 | 0.005 | 0 | 0.01125 | 0.00875 | 411.0 |
| 55508c78f6ce637e | ramp | oracle_profile | mosum168 | 0.05 | 0 | 0.99625 | 0.99625 | 249.0 |
| 55508c78f6ce637e | ramp | oracle_profile | mosum168 | 0.005 | 0 | 0.86125 | 0.86125 | 320.0 |
| 55508c78f6ce637e | ramp | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 238.0 |
| 55508c78f6ce637e | ramp | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 293.0 |
| 55508c78f6ce637e | ramp | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.9925 | 228.0 |
| 55508c78f6ce637e | ramp | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 266.0 |
| 55508c78f6ce637e | null | raw | cusum025 | 0.05 | 0.046333 | 0.046333 |  |  |
| 55508c78f6ce637e | null | raw | cusum025 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 55508c78f6ce637e | null | raw | cusum050 | 0.05 | 0.045333 | 0.045333 |  |  |
| 55508c78f6ce637e | null | raw | cusum050 | 0.005 | 0.006 | 0.006 |  |  |
| 55508c78f6ce637e | null | raw | ewma005 | 0.05 | 0.049 | 0.049 |  |  |
| 55508c78f6ce637e | null | raw | ewma005 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 55508c78f6ce637e | null | raw | ewma020 | 0.05 | 0.042667 | 0.042667 |  |  |
| 55508c78f6ce637e | null | raw | ewma020 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 55508c78f6ce637e | null | raw | mean24 | 0.05 | 0.049667 | 0.049667 |  |  |
| 55508c78f6ce637e | null | raw | mean24 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 55508c78f6ce637e | null | raw | mean168 | 0.05 | 0.039667 | 0.039667 |  |  |
| 55508c78f6ce637e | null | raw | mean168 | 0.005 | 0.007 | 0.007 |  |  |
| 55508c78f6ce637e | null | raw | mean672 | 0.05 | 0.045333 | 0.045333 |  |  |
| 55508c78f6ce637e | null | raw | mean672 | 0.005 | 0.007 | 0.007 |  |  |
| 55508c78f6ce637e | null | raw | scan_multiscale | 0.05 | 0.045333 | 0.045333 |  |  |
| 55508c78f6ce637e | null | raw | scan_multiscale | 0.005 | 0.007 | 0.007 |  |  |
| 55508c78f6ce637e | null | raw | mosum24 | 0.05 | 0.048333 | 0.048333 |  |  |
| 55508c78f6ce637e | null | raw | mosum24 | 0.005 | 0.005 | 0.005 |  |  |
| 55508c78f6ce637e | null | raw | mosum168 | 0.05 | 0.047 | 0.047 |  |  |
| 55508c78f6ce637e | null | raw | mosum168 | 0.005 | 0.005 | 0.005 |  |  |
| 55508c78f6ce637e | null | raw | ph_running | 0.05 | 0.052 | 0.052 |  |  |
| 55508c78f6ce637e | null | raw | ph_running | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 55508c78f6ce637e | null | raw | clipped_cusum | 0.05 | 0.045 | 0.045 |  |  |
| 55508c78f6ce637e | null | raw | clipped_cusum | 0.005 | 0.007 | 0.007 |  |  |
| 55508c78f6ce637e | null | hour | cusum025 | 0.05 | 0.047333 | 0.047333 |  |  |
| 55508c78f6ce637e | null | hour | cusum025 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 55508c78f6ce637e | null | hour | cusum050 | 0.05 | 0.045667 | 0.045667 |  |  |
| 55508c78f6ce637e | null | hour | cusum050 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 55508c78f6ce637e | null | hour | ewma005 | 0.05 | 0.047333 | 0.047333 |  |  |
| 55508c78f6ce637e | null | hour | ewma005 | 0.005 | 0.007 | 0.007 |  |  |
| 55508c78f6ce637e | null | hour | ewma020 | 0.05 | 0.042667 | 0.042667 |  |  |
| 55508c78f6ce637e | null | hour | ewma020 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 55508c78f6ce637e | null | hour | mean24 | 0.05 | 0.050333 | 0.050333 |  |  |
| 55508c78f6ce637e | null | hour | mean24 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 55508c78f6ce637e | null | hour | mean168 | 0.05 | 0.039667 | 0.039667 |  |  |
| 55508c78f6ce637e | null | hour | mean168 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 55508c78f6ce637e | null | hour | mean672 | 0.05 | 0.044667 | 0.044667 |  |  |
| 55508c78f6ce637e | null | hour | mean672 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 55508c78f6ce637e | null | hour | scan_multiscale | 0.05 | 0.044667 | 0.044667 |  |  |
| 55508c78f6ce637e | null | hour | scan_multiscale | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 55508c78f6ce637e | null | hour | mosum24 | 0.05 | 0.048333 | 0.048333 |  |  |
| 55508c78f6ce637e | null | hour | mosum24 | 0.005 | 0.005 | 0.005 |  |  |
| 55508c78f6ce637e | null | hour | mosum168 | 0.05 | 0.046667 | 0.046667 |  |  |
| 55508c78f6ce637e | null | hour | mosum168 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 55508c78f6ce637e | null | hour | ph_running | 0.05 | 0.052333 | 0.052333 |  |  |
| 55508c78f6ce637e | null | hour | ph_running | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 55508c78f6ce637e | null | hour | clipped_cusum | 0.05 | 0.045333 | 0.045333 |  |  |
| 55508c78f6ce637e | null | hour | clipped_cusum | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 55508c78f6ce637e | null | fourier_short | cusum025 | 0.05 | 0.047 | 0.047 |  |  |
| 55508c78f6ce637e | null | fourier_short | cusum025 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 55508c78f6ce637e | null | fourier_short | cusum050 | 0.05 | 0.045667 | 0.045667 |  |  |
| 55508c78f6ce637e | null | fourier_short | cusum050 | 0.005 | 0.006 | 0.006 |  |  |
| 55508c78f6ce637e | null | fourier_short | ewma005 | 0.05 | 0.047667 | 0.047667 |  |  |
| 55508c78f6ce637e | null | fourier_short | ewma005 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 55508c78f6ce637e | null | fourier_short | ewma020 | 0.05 | 0.044333 | 0.044333 |  |  |
| 55508c78f6ce637e | null | fourier_short | ewma020 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 55508c78f6ce637e | null | fourier_short | mean24 | 0.05 | 0.058667 | 0.058667 |  |  |
| 55508c78f6ce637e | null | fourier_short | mean24 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 55508c78f6ce637e | null | fourier_short | mean168 | 0.05 | 0.039667 | 0.039667 |  |  |
| 55508c78f6ce637e | null | fourier_short | mean168 | 0.005 | 0.007 | 0.007 |  |  |
| 55508c78f6ce637e | null | fourier_short | mean672 | 0.05 | 0.045333 | 0.045333 |  |  |
| 55508c78f6ce637e | null | fourier_short | mean672 | 0.005 | 0.007 | 0.007 |  |  |
| 55508c78f6ce637e | null | fourier_short | scan_multiscale | 0.05 | 0.045333 | 0.045333 |  |  |
| 55508c78f6ce637e | null | fourier_short | scan_multiscale | 0.005 | 0.007 | 0.007 |  |  |
| 55508c78f6ce637e | null | fourier_short | mosum24 | 0.05 | 0.048333 | 0.048333 |  |  |
| 55508c78f6ce637e | null | fourier_short | mosum24 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 55508c78f6ce637e | null | fourier_short | mosum168 | 0.05 | 0.046667 | 0.046667 |  |  |
| 55508c78f6ce637e | null | fourier_short | mosum168 | 0.005 | 0.005 | 0.005 |  |  |
| 55508c78f6ce637e | null | fourier_short | ph_running | 0.05 | 0.05 | 0.05 |  |  |
| 55508c78f6ce637e | null | fourier_short | ph_running | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 55508c78f6ce637e | null | fourier_short | clipped_cusum | 0.05 | 0.044667 | 0.044667 |  |  |
| 55508c78f6ce637e | null | fourier_short | clipped_cusum | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 55508c78f6ce637e | null | fourier_covered | cusum025 | 0.05 | 0.047 | 0.047 |  |  |
| 55508c78f6ce637e | null | fourier_covered | cusum025 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 55508c78f6ce637e | null | fourier_covered | cusum050 | 0.05 | 0.045667 | 0.045667 |  |  |
| 55508c78f6ce637e | null | fourier_covered | cusum050 | 0.005 | 0.006 | 0.006 |  |  |
| 55508c78f6ce637e | null | fourier_covered | ewma005 | 0.05 | 0.047667 | 0.047667 |  |  |
| 55508c78f6ce637e | null | fourier_covered | ewma005 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 55508c78f6ce637e | null | fourier_covered | ewma020 | 0.05 | 0.044333 | 0.044333 |  |  |
| 55508c78f6ce637e | null | fourier_covered | ewma020 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 55508c78f6ce637e | null | fourier_covered | mean24 | 0.05 | 0.058667 | 0.058667 |  |  |
| 55508c78f6ce637e | null | fourier_covered | mean24 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 55508c78f6ce637e | null | fourier_covered | mean168 | 0.05 | 0.039667 | 0.039667 |  |  |
| 55508c78f6ce637e | null | fourier_covered | mean168 | 0.005 | 0.007 | 0.007 |  |  |
| 55508c78f6ce637e | null | fourier_covered | mean672 | 0.05 | 0.045333 | 0.045333 |  |  |
| 55508c78f6ce637e | null | fourier_covered | mean672 | 0.005 | 0.007 | 0.007 |  |  |
| 55508c78f6ce637e | null | fourier_covered | scan_multiscale | 0.05 | 0.045333 | 0.045333 |  |  |
| 55508c78f6ce637e | null | fourier_covered | scan_multiscale | 0.005 | 0.007 | 0.007 |  |  |
| 55508c78f6ce637e | null | fourier_covered | mosum24 | 0.05 | 0.048333 | 0.048333 |  |  |
| 55508c78f6ce637e | null | fourier_covered | mosum24 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 55508c78f6ce637e | null | fourier_covered | mosum168 | 0.05 | 0.046667 | 0.046667 |  |  |
| 55508c78f6ce637e | null | fourier_covered | mosum168 | 0.005 | 0.005 | 0.005 |  |  |
| 55508c78f6ce637e | null | fourier_covered | ph_running | 0.05 | 0.05 | 0.05 |  |  |
| 55508c78f6ce637e | null | fourier_covered | ph_running | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 55508c78f6ce637e | null | fourier_covered | clipped_cusum | 0.05 | 0.044667 | 0.044667 |  |  |
| 55508c78f6ce637e | null | fourier_covered | clipped_cusum | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 55508c78f6ce637e | null | context | cusum025 | 0.05 | 0.046333 | 0.046333 |  |  |
| 55508c78f6ce637e | null | context | cusum025 | 0.005 | 0.006 | 0.006 |  |  |
| 55508c78f6ce637e | null | context | cusum050 | 0.05 | 0.036 | 0.036 |  |  |
| 55508c78f6ce637e | null | context | cusum050 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 55508c78f6ce637e | null | context | ewma005 | 0.05 | 0.039333 | 0.039333 |  |  |
| 55508c78f6ce637e | null | context | ewma005 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 55508c78f6ce637e | null | context | ewma020 | 0.05 | 0.036667 | 0.036667 |  |  |
| 55508c78f6ce637e | null | context | ewma020 | 0.005 | 0.002 | 0.002 |  |  |
| 55508c78f6ce637e | null | context | mean24 | 0.05 | 0.040333 | 0.040333 |  |  |
| 55508c78f6ce637e | null | context | mean24 | 0.005 | 0.003 | 0.003 |  |  |
| 55508c78f6ce637e | null | context | mean168 | 0.05 | 0.058667 | 0.058667 |  |  |
| 55508c78f6ce637e | null | context | mean168 | 0.005 | 0.004 | 0.004 |  |  |
| 55508c78f6ce637e | null | context | mean672 | 0.05 | 0.054333 | 0.054333 |  |  |
| 55508c78f6ce637e | null | context | mean672 | 0.005 | 0.003 | 0.003 |  |  |
| 55508c78f6ce637e | null | context | scan_multiscale | 0.05 | 0.045333 | 0.045333 |  |  |
| 55508c78f6ce637e | null | context | scan_multiscale | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 55508c78f6ce637e | null | context | mosum24 | 0.05 | 0.052667 | 0.052667 |  |  |
| 55508c78f6ce637e | null | context | mosum24 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 55508c78f6ce637e | null | context | mosum168 | 0.05 | 0.052667 | 0.052667 |  |  |
| 55508c78f6ce637e | null | context | mosum168 | 0.005 | 0.0086667 | 0.0086667 |  |  |
| 55508c78f6ce637e | null | context | ph_running | 0.05 | 0.05 | 0.05 |  |  |
| 55508c78f6ce637e | null | context | ph_running | 0.005 | 0.007 | 0.007 |  |  |
| 55508c78f6ce637e | null | context | clipped_cusum | 0.05 | 0.049 | 0.049 |  |  |
| 55508c78f6ce637e | null | context | clipped_cusum | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 55508c78f6ce637e | null | oracle_profile | cusum025 | 0.05 | 0.042667 | 0.042667 |  |  |
| 55508c78f6ce637e | null | oracle_profile | cusum025 | 0.005 | 0.006 | 0.006 |  |  |
| 55508c78f6ce637e | null | oracle_profile | cusum050 | 0.05 | 0.037667 | 0.037667 |  |  |
| 55508c78f6ce637e | null | oracle_profile | cusum050 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 55508c78f6ce637e | null | oracle_profile | ewma005 | 0.05 | 0.037 | 0.037 |  |  |
| 55508c78f6ce637e | null | oracle_profile | ewma005 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 55508c78f6ce637e | null | oracle_profile | ewma020 | 0.05 | 0.035333 | 0.035333 |  |  |
| 55508c78f6ce637e | null | oracle_profile | ewma020 | 0.005 | 0.0013333 | 0.0013333 |  |  |
| 55508c78f6ce637e | null | oracle_profile | mean24 | 0.05 | 0.039667 | 0.039667 |  |  |
| 55508c78f6ce637e | null | oracle_profile | mean24 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 55508c78f6ce637e | null | oracle_profile | mean168 | 0.05 | 0.048 | 0.048 |  |  |
| 55508c78f6ce637e | null | oracle_profile | mean168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 55508c78f6ce637e | null | oracle_profile | mean672 | 0.05 | 0.06 | 0.06 |  |  |
| 55508c78f6ce637e | null | oracle_profile | mean672 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 55508c78f6ce637e | null | oracle_profile | scan_multiscale | 0.05 | 0.037333 | 0.037333 |  |  |
| 55508c78f6ce637e | null | oracle_profile | scan_multiscale | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 55508c78f6ce637e | null | oracle_profile | mosum24 | 0.05 | 0.053 | 0.053 |  |  |
| 55508c78f6ce637e | null | oracle_profile | mosum24 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 55508c78f6ce637e | null | oracle_profile | mosum168 | 0.05 | 0.052 | 0.052 |  |  |
| 55508c78f6ce637e | null | oracle_profile | mosum168 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 55508c78f6ce637e | null | oracle_profile | ph_running | 0.05 | 0.050333 | 0.050333 |  |  |
| 55508c78f6ce637e | null | oracle_profile | ph_running | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 55508c78f6ce637e | null | oracle_profile | clipped_cusum | 0.05 | 0.046667 | 0.046667 |  |  |
| 55508c78f6ce637e | null | oracle_profile | clipped_cusum | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 7818e05889fc4c86 | step_mid | raw | cusum025 | 0.05 | 0 | 1 | 0.985 | 46.0 |
| 7818e05889fc4c86 | step_mid | raw | cusum025 | 0.005 | 0 | 1 | 0.99875 | 66.0 |
| 7818e05889fc4c86 | step_mid | raw | cusum050 | 0.05 | 0 | 0.99 | 0.9775 | 97.5 |
| 7818e05889fc4c86 | step_mid | raw | cusum050 | 0.005 | 0 | 0.93875 | 0.9375 | 147.5 |
| 7818e05889fc4c86 | step_mid | raw | ewma005 | 0.05 | 0 | 1 | 0.98625 | 53.0 |
| 7818e05889fc4c86 | step_mid | raw | ewma005 | 0.005 | 0 | 0.98 | 0.98 | 117.0 |
| 7818e05889fc4c86 | step_mid | raw | ewma020 | 0.05 | 0 | 0.6775 | 0.66625 | 208.0 |
| 7818e05889fc4c86 | step_mid | raw | ewma020 | 0.005 | 0 | 0.175 | 0.17375 | 291.0 |
| 7818e05889fc4c86 | step_mid | raw | mean24 | 0.05 | 0 | 1 | 0.985 | 63.0 |
| 7818e05889fc4c86 | step_mid | raw | mean24 | 0.005 | 0 | 0.89875 | 0.89375 | 137.0 |
| 7818e05889fc4c86 | step_mid | raw | mean168 | 0.05 | 0 | 1 | 0.99375 | 66.0 |
| 7818e05889fc4c86 | step_mid | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 88.0 |
| 7818e05889fc4c86 | step_mid | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | step_mid | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | step_mid | raw | scan_multiscale | 0.05 | 0 | 1 | 0.98375 | 53.0 |
| 7818e05889fc4c86 | step_mid | raw | scan_multiscale | 0.005 | 0 | 1 | 0.99375 | 71.0 |
| 7818e05889fc4c86 | step_mid | raw | mosum24 | 0.05 | 0 | 0.17 | 0.1575 | 22.5 |
| 7818e05889fc4c86 | step_mid | raw | mosum24 | 0.005 | 0 | 0.0425 | 0.03875 | 22.0 |
| 7818e05889fc4c86 | step_mid | raw | mosum168 | 0.05 | 0 | 0.9975 | 0.9975 | 155.0 |
| 7818e05889fc4c86 | step_mid | raw | mosum168 | 0.005 | 0 | 0.955 | 0.955 | 155.0 |
| 7818e05889fc4c86 | step_mid | raw | ph_running | 0.05 | 0 | 1 | 0.9975 | 73.0 |
| 7818e05889fc4c86 | step_mid | raw | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 115.0 |
| 7818e05889fc4c86 | step_mid | raw | clipped_cusum | 0.05 | 0 | 1 | 0.98625 | 45.0 |
| 7818e05889fc4c86 | step_mid | raw | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 66.0 |
| 7818e05889fc4c86 | step_mid | hour | cusum025 | 0.05 | 0 | 1 | 0.98125 | 42.0 |
| 7818e05889fc4c86 | step_mid | hour | cusum025 | 0.005 | 0 | 1 | 0.9975 | 61.0 |
| 7818e05889fc4c86 | step_mid | hour | cusum050 | 0.05 | 0 | 1 | 0.9775 | 62.0 |
| 7818e05889fc4c86 | step_mid | hour | cusum050 | 0.005 | 0 | 0.9975 | 0.9925 | 94.0 |
| 7818e05889fc4c86 | step_mid | hour | ewma005 | 0.05 | 0 | 1 | 0.98375 | 53.0 |
| 7818e05889fc4c86 | step_mid | hour | ewma005 | 0.005 | 0 | 0.9825 | 0.9775 | 110.5 |
| 7818e05889fc4c86 | step_mid | hour | ewma020 | 0.05 | 0 | 0.7275 | 0.71 | 191.0 |
| 7818e05889fc4c86 | step_mid | hour | ewma020 | 0.005 | 0 | 0.14 | 0.1375 | 279.0 |
| 7818e05889fc4c86 | step_mid | hour | mean24 | 0.05 | 0 | 1 | 0.98375 | 62.0 |
| 7818e05889fc4c86 | step_mid | hour | mean24 | 0.005 | 0 | 0.89625 | 0.89125 | 136.0 |
| 7818e05889fc4c86 | step_mid | hour | mean168 | 0.05 | 0 | 1 | 0.99375 | 66.0 |
| 7818e05889fc4c86 | step_mid | hour | mean168 | 0.005 | 0 | 1 | 1.0 | 88.0 |
| 7818e05889fc4c86 | step_mid | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | step_mid | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | step_mid | hour | scan_multiscale | 0.05 | 0 | 1 | 0.98375 | 53.0 |
| 7818e05889fc4c86 | step_mid | hour | scan_multiscale | 0.005 | 0 | 1 | 0.99375 | 71.0 |
| 7818e05889fc4c86 | step_mid | hour | mosum24 | 0.05 | 0 | 0.16875 | 0.1575 | 22.5 |
| 7818e05889fc4c86 | step_mid | hour | mosum24 | 0.005 | 0 | 0.04125 | 0.0375 | 22.0 |
| 7818e05889fc4c86 | step_mid | hour | mosum168 | 0.05 | 0 | 0.9975 | 0.9975 | 155.0 |
| 7818e05889fc4c86 | step_mid | hour | mosum168 | 0.005 | 0 | 0.9575 | 0.9575 | 155.0 |
| 7818e05889fc4c86 | step_mid | hour | ph_running | 0.05 | 0 | 1 | 0.99875 | 75.0 |
| 7818e05889fc4c86 | step_mid | hour | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 117.0 |
| 7818e05889fc4c86 | step_mid | hour | clipped_cusum | 0.05 | 0 | 1 | 0.985 | 42.0 |
| 7818e05889fc4c86 | step_mid | hour | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 62.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | cusum025 | 0.05 | 0 | 1 | 0.97875 | 43.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | cusum025 | 0.005 | 0 | 1 | 0.9975 | 63.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | cusum050 | 0.05 | 0 | 1 | 0.97625 | 62.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | cusum050 | 0.005 | 0 | 0.9975 | 0.9925 | 91.5 |
| 7818e05889fc4c86 | step_mid | fourier_short | ewma005 | 0.05 | 0 | 1 | 0.98375 | 52.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | ewma005 | 0.005 | 0 | 0.97875 | 0.9775 | 112.5 |
| 7818e05889fc4c86 | step_mid | fourier_short | ewma020 | 0.05 | 0 | 0.71 | 0.695 | 190.5 |
| 7818e05889fc4c86 | step_mid | fourier_short | ewma020 | 0.005 | 0 | 0.13125 | 0.12875 | 303.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | mean24 | 0.05 | 0 | 0.99875 | 0.985 | 64.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | mean24 | 0.005 | 0 | 0.8425 | 0.8375 | 155.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | mean168 | 0.05 | 0 | 1 | 0.99375 | 66.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | mean168 | 0.005 | 0 | 1 | 1.0 | 88.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | scan_multiscale | 0.05 | 0 | 1 | 0.985 | 53.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | scan_multiscale | 0.005 | 0 | 1 | 0.99375 | 72.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | mosum24 | 0.05 | 0 | 0.17625 | 0.16125 | 22.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | mosum24 | 0.005 | 0 | 0.04375 | 0.03875 | 22.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | mosum168 | 0.05 | 0 | 0.9975 | 0.9975 | 155.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | mosum168 | 0.005 | 0 | 0.9575 | 0.9575 | 155.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | ph_running | 0.05 | 0 | 1 | 0.99875 | 76.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 118.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | clipped_cusum | 0.05 | 0 | 1 | 0.98375 | 42.0 |
| 7818e05889fc4c86 | step_mid | fourier_short | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 61.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 1 | 0.98375 | 44.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | cusum025 | 0.005 | 0 | 1 | 0.9975 | 65.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | cusum050 | 0.05 | 0 | 1 | 0.97625 | 64.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | cusum050 | 0.005 | 0 | 1 | 0.995 | 94.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | ewma005 | 0.05 | 0 | 1 | 0.98625 | 53.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | ewma005 | 0.005 | 0 | 0.97 | 0.9675 | 121.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | ewma020 | 0.05 | 0 | 0.73625 | 0.71875 | 190.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | ewma020 | 0.005 | 0 | 0.11875 | 0.11625 | 274.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | mean24 | 0.05 | 0 | 0.9975 | 0.985 | 64.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | mean24 | 0.005 | 0 | 0.8675 | 0.8625 | 155.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | mean168 | 0.05 | 0 | 1 | 0.995 | 67.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | mean168 | 0.005 | 0 | 1 | 1.0 | 89.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | scan_multiscale | 0.05 | 0 | 1 | 0.985 | 53.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | scan_multiscale | 0.005 | 0 | 1 | 0.99375 | 71.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | mosum24 | 0.05 | 0 | 0.16625 | 0.15125 | 22.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | mosum24 | 0.005 | 0 | 0.045 | 0.04125 | 22.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | mosum168 | 0.05 | 0 | 0.995 | 0.995 | 155.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | mosum168 | 0.005 | 0 | 0.9325 | 0.9325 | 155.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | ph_running | 0.05 | 0 | 1 | 1.0 | 78.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | ph_running | 0.005 | 0 | 1 | 1.0 | 122.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | clipped_cusum | 0.05 | 0 | 1 | 0.9825 | 43.0 |
| 7818e05889fc4c86 | step_mid | fourier_covered | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 64.0 |
| 7818e05889fc4c86 | step_mid | context | cusum025 | 0.05 | 0 | 1 | 0.98125 | 42.0 |
| 7818e05889fc4c86 | step_mid | context | cusum025 | 0.005 | 0 | 1 | 0.9975 | 61.0 |
| 7818e05889fc4c86 | step_mid | context | cusum050 | 0.05 | 0 | 1 | 0.975 | 61.0 |
| 7818e05889fc4c86 | step_mid | context | cusum050 | 0.005 | 0 | 0.9975 | 0.9925 | 89.0 |
| 7818e05889fc4c86 | step_mid | context | ewma005 | 0.05 | 0 | 1 | 0.98625 | 51.0 |
| 7818e05889fc4c86 | step_mid | context | ewma005 | 0.005 | 0 | 0.97875 | 0.97625 | 111.0 |
| 7818e05889fc4c86 | step_mid | context | ewma020 | 0.05 | 0 | 0.73375 | 0.715 | 185.5 |
| 7818e05889fc4c86 | step_mid | context | ewma020 | 0.005 | 0 | 0.13625 | 0.13375 | 303.0 |
| 7818e05889fc4c86 | step_mid | context | mean24 | 0.05 | 0 | 1 | 0.985 | 64.0 |
| 7818e05889fc4c86 | step_mid | context | mean24 | 0.005 | 0 | 0.90625 | 0.90125 | 143.0 |
| 7818e05889fc4c86 | step_mid | context | mean168 | 0.05 | 0 | 1 | 0.99375 | 65.0 |
| 7818e05889fc4c86 | step_mid | context | mean168 | 0.005 | 0 | 1 | 0.99875 | 87.0 |
| 7818e05889fc4c86 | step_mid | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | step_mid | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | step_mid | context | scan_multiscale | 0.05 | 0 | 1 | 0.98375 | 52.0 |
| 7818e05889fc4c86 | step_mid | context | scan_multiscale | 0.005 | 0 | 1 | 0.99375 | 70.0 |
| 7818e05889fc4c86 | step_mid | context | mosum24 | 0.05 | 0 | 0.17375 | 0.16 | 22.5 |
| 7818e05889fc4c86 | step_mid | context | mosum24 | 0.005 | 0 | 0.04125 | 0.03875 | 22.0 |
| 7818e05889fc4c86 | step_mid | context | mosum168 | 0.05 | 0 | 0.9975 | 0.9975 | 155.0 |
| 7818e05889fc4c86 | step_mid | context | mosum168 | 0.005 | 0 | 0.95625 | 0.95625 | 155.0 |
| 7818e05889fc4c86 | step_mid | context | ph_running | 0.05 | 0 | 1 | 0.99875 | 74.0 |
| 7818e05889fc4c86 | step_mid | context | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 113.0 |
| 7818e05889fc4c86 | step_mid | context | clipped_cusum | 0.05 | 0 | 1 | 0.98125 | 41.0 |
| 7818e05889fc4c86 | step_mid | context | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 60.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.98125 | 42.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | cusum025 | 0.005 | 0 | 1 | 0.9975 | 61.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.975 | 61.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | cusum050 | 0.005 | 0 | 0.9975 | 0.99375 | 90.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.98625 | 51.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | ewma005 | 0.005 | 0 | 0.98 | 0.97625 | 110.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | ewma020 | 0.05 | 0 | 0.73125 | 0.7125 | 184.5 |
| 7818e05889fc4c86 | step_mid | oracle_profile | ewma020 | 0.005 | 0 | 0.13375 | 0.13125 | 303.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.985 | 63.5 |
| 7818e05889fc4c86 | step_mid | oracle_profile | mean24 | 0.005 | 0 | 0.90625 | 0.90125 | 143.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.99375 | 65.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | mean168 | 0.005 | 0 | 1 | 0.99875 | 87.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.98375 | 52.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 0.99375 | 70.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | mosum24 | 0.05 | 0 | 0.17375 | 0.16 | 22.5 |
| 7818e05889fc4c86 | step_mid | oracle_profile | mosum24 | 0.005 | 0 | 0.04125 | 0.03875 | 22.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | mosum168 | 0.05 | 0 | 0.9975 | 0.9975 | 155.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | mosum168 | 0.005 | 0 | 0.95625 | 0.95625 | 155.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | ph_running | 0.05 | 0 | 1 | 0.99875 | 74.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 113.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.98125 | 41.0 |
| 7818e05889fc4c86 | step_mid | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 60.0 |
| 7818e05889fc4c86 | null | raw | cusum025 | 0.05 | 0.051333 | 0.051333 |  |  |
| 7818e05889fc4c86 | null | raw | cusum025 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 7818e05889fc4c86 | null | raw | cusum050 | 0.05 | 0.048 | 0.048 |  |  |
| 7818e05889fc4c86 | null | raw | cusum050 | 0.005 | 0.006 | 0.006 |  |  |
| 7818e05889fc4c86 | null | raw | ewma005 | 0.05 | 0.057 | 0.057 |  |  |
| 7818e05889fc4c86 | null | raw | ewma005 | 0.005 | 0.004 | 0.004 |  |  |
| 7818e05889fc4c86 | null | raw | ewma020 | 0.05 | 0.045 | 0.045 |  |  |
| 7818e05889fc4c86 | null | raw | ewma020 | 0.005 | 0.005 | 0.005 |  |  |
| 7818e05889fc4c86 | null | raw | mean24 | 0.05 | 0.053667 | 0.053667 |  |  |
| 7818e05889fc4c86 | null | raw | mean24 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 7818e05889fc4c86 | null | raw | mean168 | 0.05 | 0.052 | 0.052 |  |  |
| 7818e05889fc4c86 | null | raw | mean168 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 7818e05889fc4c86 | null | raw | mean672 | 0.05 | 0.044667 | 0.044667 |  |  |
| 7818e05889fc4c86 | null | raw | mean672 | 0.005 | 0.0086667 | 0.0086667 |  |  |
| 7818e05889fc4c86 | null | raw | scan_multiscale | 0.05 | 0.049 | 0.049 |  |  |
| 7818e05889fc4c86 | null | raw | scan_multiscale | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 7818e05889fc4c86 | null | raw | mosum24 | 0.05 | 0.065333 | 0.065333 |  |  |
| 7818e05889fc4c86 | null | raw | mosum24 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 7818e05889fc4c86 | null | raw | mosum168 | 0.05 | 0.047667 | 0.047667 |  |  |
| 7818e05889fc4c86 | null | raw | mosum168 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 7818e05889fc4c86 | null | raw | ph_running | 0.05 | 0.058 | 0.058 |  |  |
| 7818e05889fc4c86 | null | raw | ph_running | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 7818e05889fc4c86 | null | raw | clipped_cusum | 0.05 | 0.048 | 0.048 |  |  |
| 7818e05889fc4c86 | null | raw | clipped_cusum | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 7818e05889fc4c86 | null | hour | cusum025 | 0.05 | 0.056 | 0.056 |  |  |
| 7818e05889fc4c86 | null | hour | cusum025 | 0.005 | 0.003 | 0.003 |  |  |
| 7818e05889fc4c86 | null | hour | cusum050 | 0.05 | 0.048333 | 0.048333 |  |  |
| 7818e05889fc4c86 | null | hour | cusum050 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 7818e05889fc4c86 | null | hour | ewma005 | 0.05 | 0.055667 | 0.055667 |  |  |
| 7818e05889fc4c86 | null | hour | ewma005 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 7818e05889fc4c86 | null | hour | ewma020 | 0.05 | 0.051333 | 0.051333 |  |  |
| 7818e05889fc4c86 | null | hour | ewma020 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 7818e05889fc4c86 | null | hour | mean24 | 0.05 | 0.053333 | 0.053333 |  |  |
| 7818e05889fc4c86 | null | hour | mean24 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 7818e05889fc4c86 | null | hour | mean168 | 0.05 | 0.051 | 0.051 |  |  |
| 7818e05889fc4c86 | null | hour | mean168 | 0.005 | 0.004 | 0.004 |  |  |
| 7818e05889fc4c86 | null | hour | mean672 | 0.05 | 0.046667 | 0.046667 |  |  |
| 7818e05889fc4c86 | null | hour | mean672 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| 7818e05889fc4c86 | null | hour | scan_multiscale | 0.05 | 0.048 | 0.048 |  |  |
| 7818e05889fc4c86 | null | hour | scan_multiscale | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 7818e05889fc4c86 | null | hour | mosum24 | 0.05 | 0.064 | 0.064 |  |  |
| 7818e05889fc4c86 | null | hour | mosum24 | 0.005 | 0.004 | 0.004 |  |  |
| 7818e05889fc4c86 | null | hour | mosum168 | 0.05 | 0.047667 | 0.047667 |  |  |
| 7818e05889fc4c86 | null | hour | mosum168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 7818e05889fc4c86 | null | hour | ph_running | 0.05 | 0.048667 | 0.048667 |  |  |
| 7818e05889fc4c86 | null | hour | ph_running | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 7818e05889fc4c86 | null | hour | clipped_cusum | 0.05 | 0.049 | 0.049 |  |  |
| 7818e05889fc4c86 | null | hour | clipped_cusum | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 7818e05889fc4c86 | null | fourier_short | cusum025 | 0.05 | 0.056333 | 0.056333 |  |  |
| 7818e05889fc4c86 | null | fourier_short | cusum025 | 0.005 | 0.003 | 0.003 |  |  |
| 7818e05889fc4c86 | null | fourier_short | cusum050 | 0.05 | 0.049 | 0.049 |  |  |
| 7818e05889fc4c86 | null | fourier_short | cusum050 | 0.005 | 0.004 | 0.004 |  |  |
| 7818e05889fc4c86 | null | fourier_short | ewma005 | 0.05 | 0.056333 | 0.056333 |  |  |
| 7818e05889fc4c86 | null | fourier_short | ewma005 | 0.005 | 0.003 | 0.003 |  |  |
| 7818e05889fc4c86 | null | fourier_short | ewma020 | 0.05 | 0.051 | 0.051 |  |  |
| 7818e05889fc4c86 | null | fourier_short | ewma020 | 0.005 | 0.003 | 0.003 |  |  |
| 7818e05889fc4c86 | null | fourier_short | mean24 | 0.05 | 0.051 | 0.051 |  |  |
| 7818e05889fc4c86 | null | fourier_short | mean24 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 7818e05889fc4c86 | null | fourier_short | mean168 | 0.05 | 0.051 | 0.051 |  |  |
| 7818e05889fc4c86 | null | fourier_short | mean168 | 0.005 | 0.004 | 0.004 |  |  |
| 7818e05889fc4c86 | null | fourier_short | mean672 | 0.05 | 0.046333 | 0.046333 |  |  |
| 7818e05889fc4c86 | null | fourier_short | mean672 | 0.005 | 0.008 | 0.008 |  |  |
| 7818e05889fc4c86 | null | fourier_short | scan_multiscale | 0.05 | 0.048333 | 0.048333 |  |  |
| 7818e05889fc4c86 | null | fourier_short | scan_multiscale | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 7818e05889fc4c86 | null | fourier_short | mosum24 | 0.05 | 0.065333 | 0.065333 |  |  |
| 7818e05889fc4c86 | null | fourier_short | mosum24 | 0.005 | 0.005 | 0.005 |  |  |
| 7818e05889fc4c86 | null | fourier_short | mosum168 | 0.05 | 0.048 | 0.048 |  |  |
| 7818e05889fc4c86 | null | fourier_short | mosum168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 7818e05889fc4c86 | null | fourier_short | ph_running | 0.05 | 0.047667 | 0.047667 |  |  |
| 7818e05889fc4c86 | null | fourier_short | ph_running | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 7818e05889fc4c86 | null | fourier_short | clipped_cusum | 0.05 | 0.051 | 0.051 |  |  |
| 7818e05889fc4c86 | null | fourier_short | clipped_cusum | 0.005 | 0.003 | 0.003 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | cusum025 | 0.05 | 0.053 | 0.053 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | cusum025 | 0.005 | 0.003 | 0.003 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | cusum050 | 0.05 | 0.05 | 0.05 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | cusum050 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | ewma005 | 0.05 | 0.056 | 0.056 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | ewma005 | 0.005 | 0.0013333 | 0.0013333 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | ewma020 | 0.05 | 0.053 | 0.053 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | ewma020 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | mean24 | 0.05 | 0.054333 | 0.054333 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | mean24 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | mean168 | 0.05 | 0.054 | 0.054 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | mean168 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | mean672 | 0.05 | 0.047333 | 0.047333 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | mean672 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | scan_multiscale | 0.05 | 0.050667 | 0.050667 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | scan_multiscale | 0.005 | 0.005 | 0.005 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | mosum24 | 0.05 | 0.064333 | 0.064333 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | mosum24 | 0.005 | 0.005 | 0.005 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | mosum168 | 0.05 | 0.044667 | 0.044667 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | mosum168 | 0.005 | 0.004 | 0.004 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | ph_running | 0.05 | 0.053667 | 0.053667 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | ph_running | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | clipped_cusum | 0.05 | 0.047 | 0.047 |  |  |
| 7818e05889fc4c86 | null | fourier_covered | clipped_cusum | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 7818e05889fc4c86 | null | context | cusum025 | 0.05 | 0.051333 | 0.051333 |  |  |
| 7818e05889fc4c86 | null | context | cusum025 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 7818e05889fc4c86 | null | context | cusum050 | 0.05 | 0.048667 | 0.048667 |  |  |
| 7818e05889fc4c86 | null | context | cusum050 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 7818e05889fc4c86 | null | context | ewma005 | 0.05 | 0.055667 | 0.055667 |  |  |
| 7818e05889fc4c86 | null | context | ewma005 | 0.005 | 0.002 | 0.002 |  |  |
| 7818e05889fc4c86 | null | context | ewma020 | 0.05 | 0.055333 | 0.055333 |  |  |
| 7818e05889fc4c86 | null | context | ewma020 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 7818e05889fc4c86 | null | context | mean24 | 0.05 | 0.05 | 0.05 |  |  |
| 7818e05889fc4c86 | null | context | mean24 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 7818e05889fc4c86 | null | context | mean168 | 0.05 | 0.046667 | 0.046667 |  |  |
| 7818e05889fc4c86 | null | context | mean168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 7818e05889fc4c86 | null | context | mean672 | 0.05 | 0.047333 | 0.047333 |  |  |
| 7818e05889fc4c86 | null | context | mean672 | 0.005 | 0.0096667 | 0.0096667 |  |  |
| 7818e05889fc4c86 | null | context | scan_multiscale | 0.05 | 0.048333 | 0.048333 |  |  |
| 7818e05889fc4c86 | null | context | scan_multiscale | 0.005 | 0.006 | 0.006 |  |  |
| 7818e05889fc4c86 | null | context | mosum24 | 0.05 | 0.064 | 0.064 |  |  |
| 7818e05889fc4c86 | null | context | mosum24 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 7818e05889fc4c86 | null | context | mosum168 | 0.05 | 0.046667 | 0.046667 |  |  |
| 7818e05889fc4c86 | null | context | mosum168 | 0.005 | 0.005 | 0.005 |  |  |
| 7818e05889fc4c86 | null | context | ph_running | 0.05 | 0.049333 | 0.049333 |  |  |
| 7818e05889fc4c86 | null | context | ph_running | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 7818e05889fc4c86 | null | context | clipped_cusum | 0.05 | 0.053667 | 0.053667 |  |  |
| 7818e05889fc4c86 | null | context | clipped_cusum | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | cusum025 | 0.05 | 0.052667 | 0.052667 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | cusum025 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | cusum050 | 0.05 | 0.048667 | 0.048667 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | cusum050 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | ewma005 | 0.05 | 0.055667 | 0.055667 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | ewma005 | 0.005 | 0.002 | 0.002 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | ewma020 | 0.05 | 0.055 | 0.055 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | ewma020 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | mean24 | 0.05 | 0.049667 | 0.049667 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | mean24 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | mean168 | 0.05 | 0.047333 | 0.047333 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | mean168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | mean672 | 0.05 | 0.047333 | 0.047333 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | mean672 | 0.005 | 0.0093333 | 0.0093333 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | scan_multiscale | 0.05 | 0.048333 | 0.048333 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | scan_multiscale | 0.005 | 0.006 | 0.006 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | mosum24 | 0.05 | 0.063667 | 0.063667 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | mosum24 | 0.005 | 0.007 | 0.007 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | mosum168 | 0.05 | 0.046667 | 0.046667 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | mosum168 | 0.005 | 0.005 | 0.005 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | ph_running | 0.05 | 0.049 | 0.049 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | ph_running | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | clipped_cusum | 0.05 | 0.053667 | 0.053667 |  |  |
| 7818e05889fc4c86 | null | oracle_profile | clipped_cusum | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 7818e05889fc4c86 | ramp | raw | cusum025 | 0.05 | 0 | 1 | 0.9825 | 211.0 |
| 7818e05889fc4c86 | ramp | raw | cusum025 | 0.005 | 0 | 1 | 0.99875 | 243.0 |
| 7818e05889fc4c86 | ramp | raw | cusum050 | 0.05 | 0 | 1 | 0.985 | 292.0 |
| 7818e05889fc4c86 | ramp | raw | cusum050 | 0.005 | 0 | 1 | 0.9975 | 332.0 |
| 7818e05889fc4c86 | ramp | raw | ewma005 | 0.05 | 0 | 1 | 0.9825 | 228.0 |
| 7818e05889fc4c86 | ramp | raw | ewma005 | 0.005 | 0 | 1 | 0.9975 | 309.0 |
| 7818e05889fc4c86 | ramp | raw | ewma020 | 0.05 | 0 | 0.93375 | 0.91875 | 389.0 |
| 7818e05889fc4c86 | ramp | raw | ewma020 | 0.005 | 0 | 0.48375 | 0.4825 | 462.5 |
| 7818e05889fc4c86 | ramp | raw | mean24 | 0.05 | 0 | 1 | 0.98375 | 251.0 |
| 7818e05889fc4c86 | ramp | raw | mean24 | 0.005 | 0 | 1 | 0.9975 | 331.0 |
| 7818e05889fc4c86 | ramp | raw | mean168 | 0.05 | 0 | 1 | 0.9925 | 191.0 |
| 7818e05889fc4c86 | ramp | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 222.5 |
| 7818e05889fc4c86 | ramp | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | ramp | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | ramp | raw | scan_multiscale | 0.05 | 0 | 1 | 0.98125 | 209.0 |
| 7818e05889fc4c86 | ramp | raw | scan_multiscale | 0.005 | 0 | 1 | 0.9975 | 250.0 |
| 7818e05889fc4c86 | ramp | raw | mosum24 | 0.05 | 0 | 0.1075 | 0.09 | 252.0 |
| 7818e05889fc4c86 | ramp | raw | mosum24 | 0.005 | 0 | 0.01375 | 0.01375 | 79.0 |
| 7818e05889fc4c86 | ramp | raw | mosum168 | 0.05 | 0 | 1 | 1.0 | 222.5 |
| 7818e05889fc4c86 | ramp | raw | mosum168 | 0.005 | 0 | 0.97375 | 0.97375 | 283.0 |
| 7818e05889fc4c86 | ramp | raw | ph_running | 0.05 | 0 | 1 | 0.9975 | 220.0 |
| 7818e05889fc4c86 | ramp | raw | ph_running | 0.005 | 0 | 1 | 1.0 | 267.0 |
| 7818e05889fc4c86 | ramp | raw | clipped_cusum | 0.05 | 0 | 1 | 0.98125 | 210.0 |
| 7818e05889fc4c86 | ramp | raw | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 243.0 |
| 7818e05889fc4c86 | ramp | hour | cusum025 | 0.05 | 0 | 1 | 0.98625 | 198.0 |
| 7818e05889fc4c86 | ramp | hour | cusum025 | 0.005 | 0 | 1 | 0.99625 | 230.0 |
| 7818e05889fc4c86 | ramp | hour | cusum050 | 0.05 | 0 | 1 | 0.9775 | 259.0 |
| 7818e05889fc4c86 | ramp | hour | cusum050 | 0.005 | 0 | 1 | 0.99875 | 295.0 |
| 7818e05889fc4c86 | ramp | hour | ewma005 | 0.05 | 0 | 1 | 0.9825 | 227.0 |
| 7818e05889fc4c86 | ramp | hour | ewma005 | 0.005 | 0 | 1 | 0.99875 | 302.0 |
| 7818e05889fc4c86 | ramp | hour | ewma020 | 0.05 | 0 | 0.95375 | 0.935 | 370.5 |
| 7818e05889fc4c86 | ramp | hour | ewma020 | 0.005 | 0 | 0.46125 | 0.45875 | 462.0 |
| 7818e05889fc4c86 | ramp | hour | mean24 | 0.05 | 0 | 1 | 0.98375 | 250.0 |
| 7818e05889fc4c86 | ramp | hour | mean24 | 0.005 | 0 | 1 | 0.9975 | 331.0 |
| 7818e05889fc4c86 | ramp | hour | mean168 | 0.05 | 0 | 1 | 0.9925 | 191.0 |
| 7818e05889fc4c86 | ramp | hour | mean168 | 0.005 | 0 | 1 | 1.0 | 222.0 |
| 7818e05889fc4c86 | ramp | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | ramp | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | ramp | hour | scan_multiscale | 0.05 | 0 | 1 | 0.98375 | 210.0 |
| 7818e05889fc4c86 | ramp | hour | scan_multiscale | 0.005 | 0 | 1 | 0.9975 | 250.0 |
| 7818e05889fc4c86 | ramp | hour | mosum24 | 0.05 | 0 | 0.1075 | 0.09 | 251.5 |
| 7818e05889fc4c86 | ramp | hour | mosum24 | 0.005 | 0 | 0.01375 | 0.01375 | 101.0 |
| 7818e05889fc4c86 | ramp | hour | mosum168 | 0.05 | 0 | 1 | 1.0 | 223.0 |
| 7818e05889fc4c86 | ramp | hour | mosum168 | 0.005 | 0 | 0.97625 | 0.97625 | 283.0 |
| 7818e05889fc4c86 | ramp | hour | ph_running | 0.05 | 0 | 1 | 1.0 | 220.0 |
| 7818e05889fc4c86 | ramp | hour | ph_running | 0.005 | 0 | 1 | 1.0 | 266.0 |
| 7818e05889fc4c86 | ramp | hour | clipped_cusum | 0.05 | 0 | 1 | 0.9875 | 200.0 |
| 7818e05889fc4c86 | ramp | hour | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 233.0 |
| 7818e05889fc4c86 | ramp | fourier_short | cusum025 | 0.05 | 0 | 1 | 0.9875 | 198.0 |
| 7818e05889fc4c86 | ramp | fourier_short | cusum025 | 0.005 | 0 | 1 | 0.99625 | 232.0 |
| 7818e05889fc4c86 | ramp | fourier_short | cusum050 | 0.05 | 0 | 1 | 0.9775 | 257.5 |
| 7818e05889fc4c86 | ramp | fourier_short | cusum050 | 0.005 | 0 | 1 | 0.99875 | 294.0 |
| 7818e05889fc4c86 | ramp | fourier_short | ewma005 | 0.05 | 0 | 1 | 0.98125 | 227.0 |
| 7818e05889fc4c86 | ramp | fourier_short | ewma005 | 0.005 | 0 | 1 | 0.99875 | 307.0 |
| 7818e05889fc4c86 | ramp | fourier_short | ewma020 | 0.05 | 0 | 0.95875 | 0.94 | 373.0 |
| 7818e05889fc4c86 | ramp | fourier_short | ewma020 | 0.005 | 0 | 0.44875 | 0.4475 | 460.0 |
| 7818e05889fc4c86 | ramp | fourier_short | mean24 | 0.05 | 0 | 1 | 0.98625 | 254.0 |
| 7818e05889fc4c86 | ramp | fourier_short | mean24 | 0.005 | 0 | 1 | 0.9975 | 348.0 |
| 7818e05889fc4c86 | ramp | fourier_short | mean168 | 0.05 | 0 | 1 | 0.9925 | 191.0 |
| 7818e05889fc4c86 | ramp | fourier_short | mean168 | 0.005 | 0 | 1 | 1.0 | 222.0 |
| 7818e05889fc4c86 | ramp | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | ramp | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | ramp | fourier_short | scan_multiscale | 0.05 | 0 | 1 | 0.985 | 210.0 |
| 7818e05889fc4c86 | ramp | fourier_short | scan_multiscale | 0.005 | 0 | 1 | 0.9975 | 252.0 |
| 7818e05889fc4c86 | ramp | fourier_short | mosum24 | 0.05 | 0 | 0.1025 | 0.085 | 206.5 |
| 7818e05889fc4c86 | ramp | fourier_short | mosum24 | 0.005 | 0 | 0.0125 | 0.0125 | 132.5 |
| 7818e05889fc4c86 | ramp | fourier_short | mosum168 | 0.05 | 0 | 1 | 1.0 | 223.0 |
| 7818e05889fc4c86 | ramp | fourier_short | mosum168 | 0.005 | 0 | 0.97625 | 0.97625 | 283.0 |
| 7818e05889fc4c86 | ramp | fourier_short | ph_running | 0.05 | 0 | 1 | 1.0 | 220.0 |
| 7818e05889fc4c86 | ramp | fourier_short | ph_running | 0.005 | 0 | 1 | 1.0 | 266.0 |
| 7818e05889fc4c86 | ramp | fourier_short | clipped_cusum | 0.05 | 0 | 1 | 0.9875 | 198.5 |
| 7818e05889fc4c86 | ramp | fourier_short | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 230.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | cusum025 | 0.05 | 0 | 1 | 0.985 | 199.5 |
| 7818e05889fc4c86 | ramp | fourier_covered | cusum025 | 0.005 | 0 | 1 | 0.99625 | 232.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | cusum050 | 0.05 | 0 | 1 | 0.97875 | 257.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | cusum050 | 0.005 | 0 | 1 | 0.99875 | 296.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | ewma005 | 0.05 | 0 | 1 | 0.98125 | 228.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | ewma005 | 0.005 | 0 | 1 | 0.99875 | 312.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | ewma020 | 0.05 | 0 | 0.95875 | 0.9375 | 369.5 |
| 7818e05889fc4c86 | ramp | fourier_covered | ewma020 | 0.005 | 0 | 0.42125 | 0.42 | 464.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | mean24 | 0.05 | 0 | 1 | 0.98375 | 255.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | mean24 | 0.005 | 0 | 1 | 0.9975 | 341.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | mean168 | 0.05 | 0 | 1 | 0.995 | 194.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | mean168 | 0.005 | 0 | 1 | 1.0 | 226.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | scan_multiscale | 0.05 | 0 | 1 | 0.98125 | 212.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 250.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | mosum24 | 0.05 | 0 | 0.0925 | 0.0775 | 202.5 |
| 7818e05889fc4c86 | ramp | fourier_covered | mosum24 | 0.005 | 0 | 0.01375 | 0.01375 | 101.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | mosum168 | 0.05 | 0 | 1 | 1.0 | 228.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | mosum168 | 0.005 | 0 | 0.96 | 0.96 | 293.5 |
| 7818e05889fc4c86 | ramp | fourier_covered | ph_running | 0.05 | 0 | 1 | 1.0 | 224.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | ph_running | 0.005 | 0 | 1 | 1.0 | 269.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | clipped_cusum | 0.05 | 0 | 1 | 0.9875 | 200.0 |
| 7818e05889fc4c86 | ramp | fourier_covered | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 232.5 |
| 7818e05889fc4c86 | ramp | context | cusum025 | 0.05 | 0 | 1 | 0.9875 | 198.0 |
| 7818e05889fc4c86 | ramp | context | cusum025 | 0.005 | 0 | 1 | 0.9975 | 230.0 |
| 7818e05889fc4c86 | ramp | context | cusum050 | 0.05 | 0 | 1 | 0.98125 | 258.0 |
| 7818e05889fc4c86 | ramp | context | cusum050 | 0.005 | 0 | 1 | 0.99875 | 293.0 |
| 7818e05889fc4c86 | ramp | context | ewma005 | 0.05 | 0 | 1 | 0.9825 | 226.5 |
| 7818e05889fc4c86 | ramp | context | ewma005 | 0.005 | 0 | 1 | 0.99875 | 302.0 |
| 7818e05889fc4c86 | ramp | context | ewma020 | 0.05 | 0 | 0.97 | 0.95375 | 369.0 |
| 7818e05889fc4c86 | ramp | context | ewma020 | 0.005 | 0 | 0.4475 | 0.4475 | 464.0 |
| 7818e05889fc4c86 | ramp | context | mean24 | 0.05 | 0 | 1 | 0.98625 | 254.0 |
| 7818e05889fc4c86 | ramp | context | mean24 | 0.005 | 0 | 1 | 0.9975 | 334.0 |
| 7818e05889fc4c86 | ramp | context | mean168 | 0.05 | 0 | 1 | 0.995 | 190.0 |
| 7818e05889fc4c86 | ramp | context | mean168 | 0.005 | 0 | 1 | 0.9975 | 221.0 |
| 7818e05889fc4c86 | ramp | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | ramp | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | ramp | context | scan_multiscale | 0.05 | 0 | 1 | 0.985 | 211.0 |
| 7818e05889fc4c86 | ramp | context | scan_multiscale | 0.005 | 0 | 1 | 0.9975 | 248.0 |
| 7818e05889fc4c86 | ramp | context | mosum24 | 0.05 | 0 | 0.10125 | 0.0875 | 250.5 |
| 7818e05889fc4c86 | ramp | context | mosum24 | 0.005 | 0 | 0.02125 | 0.02 | 184.0 |
| 7818e05889fc4c86 | ramp | context | mosum168 | 0.05 | 0 | 1 | 1.0 | 222.0 |
| 7818e05889fc4c86 | ramp | context | mosum168 | 0.005 | 0 | 0.97875 | 0.97875 | 283.0 |
| 7818e05889fc4c86 | ramp | context | ph_running | 0.05 | 0 | 1 | 1.0 | 219.5 |
| 7818e05889fc4c86 | ramp | context | ph_running | 0.005 | 0 | 1 | 1.0 | 262.5 |
| 7818e05889fc4c86 | ramp | context | clipped_cusum | 0.05 | 0 | 1 | 0.98375 | 197.0 |
| 7818e05889fc4c86 | ramp | context | clipped_cusum | 0.005 | 0 | 1 | 0.99625 | 230.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.9875 | 197.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | cusum025 | 0.005 | 0 | 1 | 0.9975 | 230.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.98125 | 259.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | cusum050 | 0.005 | 0 | 1 | 0.99875 | 293.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.9825 | 226.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | ewma005 | 0.005 | 0 | 1 | 0.99875 | 301.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | ewma020 | 0.05 | 0 | 0.96875 | 0.9525 | 371.5 |
| 7818e05889fc4c86 | ramp | oracle_profile | ewma020 | 0.005 | 0 | 0.4425 | 0.4425 | 464.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.98625 | 254.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | mean24 | 0.005 | 0 | 1 | 0.9975 | 334.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.995 | 190.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | mean168 | 0.005 | 0 | 1 | 0.9975 | 221.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.985 | 211.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 0.9975 | 248.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | mosum24 | 0.05 | 0 | 0.10125 | 0.0875 | 250.5 |
| 7818e05889fc4c86 | ramp | oracle_profile | mosum24 | 0.005 | 0 | 0.02125 | 0.02 | 184.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | mosum168 | 0.05 | 0 | 1 | 1.0 | 222.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | mosum168 | 0.005 | 0 | 0.97875 | 0.97875 | 282.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 219.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 263.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.98375 | 197.0 |
| 7818e05889fc4c86 | ramp | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 230.0 |
| 9a9b727c8df8c35a | step_mid | raw | cusum025 | 0.05 | 0 | 0.40125 | 0.40125 | 337.0 |
| 9a9b727c8df8c35a | step_mid | raw | cusum025 | 0.005 | 0 | 0.34375 | 0.34375 | 357.0 |
| 9a9b727c8df8c35a | step_mid | raw | cusum050 | 0.05 | 0 | 0.385 | 0.385 | 303.0 |
| 9a9b727c8df8c35a | step_mid | raw | cusum050 | 0.005 | 0 | 0.31875 | 0.31875 | 335.0 |
| 9a9b727c8df8c35a | step_mid | raw | ewma005 | 0.05 | 0 | 0.38125 | 0.375 | 226.0 |
| 9a9b727c8df8c35a | step_mid | raw | ewma005 | 0.005 | 0 | 0.2125 | 0.21125 | 303.0 |
| 9a9b727c8df8c35a | step_mid | raw | ewma020 | 0.05 | 0 | 0.32125 | 0.31125 | 270.0 |
| 9a9b727c8df8c35a | step_mid | raw | ewma020 | 0.005 | 0 | 0.1025 | 0.10125 | 328.0 |
| 9a9b727c8df8c35a | step_mid | raw | mean24 | 0.05 | 0 | 0.3625 | 0.3475 | 232.0 |
| 9a9b727c8df8c35a | step_mid | raw | mean24 | 0.005 | 0 | 0.2125 | 0.21125 | 273.0 |
| 9a9b727c8df8c35a | step_mid | raw | mean168 | 0.05 | 0 | 0.4075 | 0.40625 | 235.0 |
| 9a9b727c8df8c35a | step_mid | raw | mean168 | 0.005 | 0 | 0.3225 | 0.3225 | 261.5 |
| 9a9b727c8df8c35a | step_mid | raw | mean672 | 0.05 | 0 | 0.36 | 0.36 | 491.0 |
| 9a9b727c8df8c35a | step_mid | raw | mean672 | 0.005 | 0 | 0.34125 | 0.34125 | 491.0 |
| 9a9b727c8df8c35a | step_mid | raw | scan_multiscale | 0.05 | 0 | 0.40125 | 0.40125 | 305.0 |
| 9a9b727c8df8c35a | step_mid | raw | scan_multiscale | 0.005 | 0 | 0.34 | 0.34 | 323.0 |
| 9a9b727c8df8c35a | step_mid | raw | mosum24 | 0.05 | 0 | 0.1475 | 0.14 | 22.0 |
| 9a9b727c8df8c35a | step_mid | raw | mosum24 | 0.005 | 0 | 0.05 | 0.05 | 22.0 |
| 9a9b727c8df8c35a | step_mid | raw | mosum168 | 0.05 | 0 | 0.4125 | 0.4125 | 155.0 |
| 9a9b727c8df8c35a | step_mid | raw | mosum168 | 0.005 | 0 | 0.31 | 0.31 | 155.0 |
| 9a9b727c8df8c35a | step_mid | raw | ph_running | 0.05 | 0 | 0.355 | 0.355 | 329.0 |
| 9a9b727c8df8c35a | step_mid | raw | ph_running | 0.005 | 0 | 0.22375 | 0.22375 | 360.0 |
| 9a9b727c8df8c35a | step_mid | raw | clipped_cusum | 0.05 | 0 | 0.40125 | 0.40125 | 339.0 |
| 9a9b727c8df8c35a | step_mid | raw | clipped_cusum | 0.005 | 0 | 0.3425 | 0.3425 | 356.0 |
| 9a9b727c8df8c35a | step_mid | hour | cusum025 | 0.05 | 0 | 0.40125 | 0.40125 | 336.0 |
| 9a9b727c8df8c35a | step_mid | hour | cusum025 | 0.005 | 0 | 0.35375 | 0.35375 | 363.0 |
| 9a9b727c8df8c35a | step_mid | hour | cusum050 | 0.05 | 0 | 0.38875 | 0.38875 | 313.0 |
| 9a9b727c8df8c35a | step_mid | hour | cusum050 | 0.005 | 0 | 0.31625 | 0.31625 | 340.0 |
| 9a9b727c8df8c35a | step_mid | hour | ewma005 | 0.05 | 0 | 0.3775 | 0.37 | 223.5 |
| 9a9b727c8df8c35a | step_mid | hour | ewma005 | 0.005 | 0 | 0.22375 | 0.2225 | 305.0 |
| 9a9b727c8df8c35a | step_mid | hour | ewma020 | 0.05 | 0 | 0.3125 | 0.2925 | 221.0 |
| 9a9b727c8df8c35a | step_mid | hour | ewma020 | 0.005 | 0 | 0.1075 | 0.10625 | 307.0 |
| 9a9b727c8df8c35a | step_mid | hour | mean24 | 0.05 | 0 | 0.36875 | 0.3525 | 228.0 |
| 9a9b727c8df8c35a | step_mid | hour | mean24 | 0.005 | 0 | 0.22625 | 0.225 | 274.5 |
| 9a9b727c8df8c35a | step_mid | hour | mean168 | 0.05 | 0 | 0.40875 | 0.4075 | 233.5 |
| 9a9b727c8df8c35a | step_mid | hour | mean168 | 0.005 | 0 | 0.32125 | 0.32125 | 262.0 |
| 9a9b727c8df8c35a | step_mid | hour | mean672 | 0.05 | 0 | 0.35875 | 0.35875 | 491.0 |
| 9a9b727c8df8c35a | step_mid | hour | mean672 | 0.005 | 0 | 0.34125 | 0.34125 | 491.0 |
| 9a9b727c8df8c35a | step_mid | hour | scan_multiscale | 0.05 | 0 | 0.405 | 0.405 | 305.5 |
| 9a9b727c8df8c35a | step_mid | hour | scan_multiscale | 0.005 | 0 | 0.34375 | 0.34375 | 323.0 |
| 9a9b727c8df8c35a | step_mid | hour | mosum24 | 0.05 | 0 | 0.15 | 0.1425 | 23.0 |
| 9a9b727c8df8c35a | step_mid | hour | mosum24 | 0.005 | 0 | 0.04 | 0.04 | 22.0 |
| 9a9b727c8df8c35a | step_mid | hour | mosum168 | 0.05 | 0 | 0.41125 | 0.41125 | 155.0 |
| 9a9b727c8df8c35a | step_mid | hour | mosum168 | 0.005 | 0 | 0.3125 | 0.3125 | 155.0 |
| 9a9b727c8df8c35a | step_mid | hour | ph_running | 0.05 | 0 | 0.3475 | 0.3475 | 331.0 |
| 9a9b727c8df8c35a | step_mid | hour | ph_running | 0.005 | 0 | 0.22625 | 0.22625 | 362.0 |
| 9a9b727c8df8c35a | step_mid | hour | clipped_cusum | 0.05 | 0 | 0.405 | 0.405 | 339.0 |
| 9a9b727c8df8c35a | step_mid | hour | clipped_cusum | 0.005 | 0 | 0.35875 | 0.35875 | 363.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | cusum025 | 0.05 | 0 | 0.41 | 0.41 | 329.5 |
| 9a9b727c8df8c35a | step_mid | fourier_short | cusum025 | 0.005 | 0 | 0.36125 | 0.36125 | 359.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | cusum050 | 0.05 | 0 | 0.41 | 0.41 | 292.5 |
| 9a9b727c8df8c35a | step_mid | fourier_short | cusum050 | 0.005 | 0 | 0.35375 | 0.35375 | 327.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | ewma005 | 0.05 | 0 | 0.40625 | 0.39875 | 214.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | ewma005 | 0.005 | 0 | 0.2875 | 0.285 | 271.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | ewma020 | 0.05 | 0 | 0.3325 | 0.325 | 234.5 |
| 9a9b727c8df8c35a | step_mid | fourier_short | ewma020 | 0.005 | 0 | 0.12375 | 0.1225 | 307.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | mean24 | 0.05 | 0 | 0.40375 | 0.39625 | 212.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | mean24 | 0.005 | 0 | 0.28125 | 0.27875 | 263.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | mean168 | 0.05 | 0 | 0.40875 | 0.4075 | 232.5 |
| 9a9b727c8df8c35a | step_mid | fourier_short | mean168 | 0.005 | 0 | 0.32 | 0.32 | 258.5 |
| 9a9b727c8df8c35a | step_mid | fourier_short | mean672 | 0.05 | 0 | 0.3625 | 0.3625 | 491.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | mean672 | 0.005 | 0 | 0.34 | 0.34 | 491.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | scan_multiscale | 0.05 | 0 | 0.41 | 0.41 | 305.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | scan_multiscale | 0.005 | 0 | 0.35125 | 0.35125 | 321.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | mosum24 | 0.05 | 0 | 0.1925 | 0.18375 | 23.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | mosum24 | 0.005 | 0 | 0.05125 | 0.05125 | 23.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | mosum168 | 0.05 | 0 | 0.40875 | 0.40875 | 155.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | mosum168 | 0.005 | 0 | 0.305 | 0.305 | 155.0 |
| 9a9b727c8df8c35a | step_mid | fourier_short | ph_running | 0.05 | 0 | 0.3775 | 0.3775 | 309.5 |
| 9a9b727c8df8c35a | step_mid | fourier_short | ph_running | 0.005 | 0 | 0.27 | 0.27 | 352.5 |
| 9a9b727c8df8c35a | step_mid | fourier_short | clipped_cusum | 0.05 | 0 | 0.4075 | 0.4075 | 330.5 |
| 9a9b727c8df8c35a | step_mid | fourier_short | clipped_cusum | 0.005 | 0 | 0.36375 | 0.36375 | 358.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 0.41 | 0.41 | 329.5 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | cusum025 | 0.005 | 0 | 0.36125 | 0.36125 | 359.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | cusum050 | 0.05 | 0 | 0.41 | 0.41 | 292.5 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | cusum050 | 0.005 | 0 | 0.35375 | 0.35375 | 327.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | ewma005 | 0.05 | 0 | 0.40625 | 0.39875 | 214.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | ewma005 | 0.005 | 0 | 0.2875 | 0.285 | 271.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | ewma020 | 0.05 | 0 | 0.3325 | 0.325 | 234.5 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | ewma020 | 0.005 | 0 | 0.12375 | 0.1225 | 307.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | mean24 | 0.05 | 0 | 0.40375 | 0.39625 | 212.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | mean24 | 0.005 | 0 | 0.28125 | 0.27875 | 263.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | mean168 | 0.05 | 0 | 0.40875 | 0.4075 | 232.5 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | mean168 | 0.005 | 0 | 0.32 | 0.32 | 258.5 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | mean672 | 0.05 | 0 | 0.3625 | 0.3625 | 491.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | mean672 | 0.005 | 0 | 0.34 | 0.34 | 491.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | scan_multiscale | 0.05 | 0 | 0.41 | 0.41 | 305.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | scan_multiscale | 0.005 | 0 | 0.35125 | 0.35125 | 321.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | mosum24 | 0.05 | 0 | 0.1925 | 0.18375 | 23.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | mosum24 | 0.005 | 0 | 0.05125 | 0.05125 | 23.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | mosum168 | 0.05 | 0 | 0.40875 | 0.40875 | 155.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | mosum168 | 0.005 | 0 | 0.305 | 0.305 | 155.0 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | ph_running | 0.05 | 0 | 0.3775 | 0.3775 | 309.5 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | ph_running | 0.005 | 0 | 0.27 | 0.27 | 352.5 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | clipped_cusum | 0.05 | 0 | 0.4075 | 0.4075 | 330.5 |
| 9a9b727c8df8c35a | step_mid | fourier_covered | clipped_cusum | 0.005 | 0 | 0.36375 | 0.36375 | 358.0 |
| 9a9b727c8df8c35a | step_mid | context | cusum025 | 0.05 | 0 | 1 | 0.99125 | 32.0 |
| 9a9b727c8df8c35a | step_mid | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 48.0 |
| 9a9b727c8df8c35a | step_mid | context | cusum050 | 0.05 | 0 | 1 | 0.99125 | 37.0 |
| 9a9b727c8df8c35a | step_mid | context | cusum050 | 0.005 | 0 | 1 | 1.0 | 53.0 |
| 9a9b727c8df8c35a | step_mid | context | ewma005 | 0.05 | 0 | 1 | 0.98875 | 36.0 |
| 9a9b727c8df8c35a | step_mid | context | ewma005 | 0.005 | 0 | 1 | 1.0 | 65.0 |
| 9a9b727c8df8c35a | step_mid | context | ewma020 | 0.05 | 0 | 0.895 | 0.885 | 148.5 |
| 9a9b727c8df8c35a | step_mid | context | ewma020 | 0.005 | 0 | 0.35625 | 0.355 | 239.0 |
| 9a9b727c8df8c35a | step_mid | context | mean24 | 0.05 | 0 | 1 | 0.9875 | 32.5 |
| 9a9b727c8df8c35a | step_mid | context | mean24 | 0.005 | 0 | 0.99375 | 0.9925 | 76.0 |
| 9a9b727c8df8c35a | step_mid | context | mean168 | 0.05 | 0 | 1 | 0.9975 | 56.0 |
| 9a9b727c8df8c35a | step_mid | context | mean168 | 0.005 | 0 | 1 | 1.0 | 71.0 |
| 9a9b727c8df8c35a | step_mid | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 9a9b727c8df8c35a | step_mid | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 9a9b727c8df8c35a | step_mid | context | scan_multiscale | 0.05 | 0 | 1 | 0.98875 | 35.0 |
| 9a9b727c8df8c35a | step_mid | context | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 59.0 |
| 9a9b727c8df8c35a | step_mid | context | mosum24 | 0.05 | 0 | 0.29375 | 0.285 | 23.0 |
| 9a9b727c8df8c35a | step_mid | context | mosum24 | 0.005 | 0 | 0.06 | 0.05875 | 22.0 |
| 9a9b727c8df8c35a | step_mid | context | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| 9a9b727c8df8c35a | step_mid | context | mosum168 | 0.005 | 0 | 0.99875 | 0.99875 | 155.0 |
| 9a9b727c8df8c35a | step_mid | context | ph_running | 0.05 | 0 | 1 | 1.0 | 58.0 |
| 9a9b727c8df8c35a | step_mid | context | ph_running | 0.005 | 0 | 1 | 1.0 | 89.0 |
| 9a9b727c8df8c35a | step_mid | context | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 31.0 |
| 9a9b727c8df8c35a | step_mid | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 45.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.99125 | 32.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 48.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.99 | 37.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | cusum050 | 0.005 | 0 | 1 | 1.0 | 54.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.98875 | 35.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | ewma005 | 0.005 | 0 | 1 | 1.0 | 62.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | ewma020 | 0.05 | 0 | 0.89625 | 0.8875 | 150.5 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | ewma020 | 0.005 | 0 | 0.35625 | 0.355 | 247.5 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.98375 | 31.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | mean24 | 0.005 | 0 | 0.99125 | 0.99 | 83.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.99875 | 56.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 70.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.98375 | 31.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 59.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | mosum24 | 0.05 | 0 | 0.30125 | 0.29125 | 23.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | mosum24 | 0.005 | 0 | 0.0575 | 0.0575 | 22.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | mosum168 | 0.005 | 0 | 0.99875 | 0.99875 | 155.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 56.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 89.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 31.0 |
| 9a9b727c8df8c35a | step_mid | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 44.5 |
| 9a9b727c8df8c35a | null | raw | cusum025 | 0.05 | 0.052 | 0.052 |  |  |
| 9a9b727c8df8c35a | null | raw | cusum025 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 9a9b727c8df8c35a | null | raw | cusum050 | 0.05 | 0.047667 | 0.047667 |  |  |
| 9a9b727c8df8c35a | null | raw | cusum050 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| 9a9b727c8df8c35a | null | raw | ewma005 | 0.05 | 0.059 | 0.059 |  |  |
| 9a9b727c8df8c35a | null | raw | ewma005 | 0.005 | 0.005 | 0.005 |  |  |
| 9a9b727c8df8c35a | null | raw | ewma020 | 0.05 | 0.055333 | 0.055333 |  |  |
| 9a9b727c8df8c35a | null | raw | ewma020 | 0.005 | 0.004 | 0.004 |  |  |
| 9a9b727c8df8c35a | null | raw | mean24 | 0.05 | 0.053 | 0.053 |  |  |
| 9a9b727c8df8c35a | null | raw | mean24 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| 9a9b727c8df8c35a | null | raw | mean168 | 0.05 | 0.06 | 0.06 |  |  |
| 9a9b727c8df8c35a | null | raw | mean168 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 9a9b727c8df8c35a | null | raw | mean672 | 0.05 | 0.054333 | 0.054333 |  |  |
| 9a9b727c8df8c35a | null | raw | mean672 | 0.005 | 0.004 | 0.004 |  |  |
| 9a9b727c8df8c35a | null | raw | scan_multiscale | 0.05 | 0.047 | 0.047 |  |  |
| 9a9b727c8df8c35a | null | raw | scan_multiscale | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 9a9b727c8df8c35a | null | raw | mosum24 | 0.05 | 0.05 | 0.05 |  |  |
| 9a9b727c8df8c35a | null | raw | mosum24 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 9a9b727c8df8c35a | null | raw | mosum168 | 0.05 | 0.046333 | 0.046333 |  |  |
| 9a9b727c8df8c35a | null | raw | mosum168 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 9a9b727c8df8c35a | null | raw | ph_running | 0.05 | 0.049 | 0.049 |  |  |
| 9a9b727c8df8c35a | null | raw | ph_running | 0.005 | 0.004 | 0.004 |  |  |
| 9a9b727c8df8c35a | null | raw | clipped_cusum | 0.05 | 0.050667 | 0.050667 |  |  |
| 9a9b727c8df8c35a | null | raw | clipped_cusum | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 9a9b727c8df8c35a | null | hour | cusum025 | 0.05 | 0.053667 | 0.053667 |  |  |
| 9a9b727c8df8c35a | null | hour | cusum025 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 9a9b727c8df8c35a | null | hour | cusum050 | 0.05 | 0.052 | 0.052 |  |  |
| 9a9b727c8df8c35a | null | hour | cusum050 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 9a9b727c8df8c35a | null | hour | ewma005 | 0.05 | 0.057333 | 0.057333 |  |  |
| 9a9b727c8df8c35a | null | hour | ewma005 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 9a9b727c8df8c35a | null | hour | ewma020 | 0.05 | 0.055333 | 0.055333 |  |  |
| 9a9b727c8df8c35a | null | hour | ewma020 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 9a9b727c8df8c35a | null | hour | mean24 | 0.05 | 0.053 | 0.053 |  |  |
| 9a9b727c8df8c35a | null | hour | mean24 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 9a9b727c8df8c35a | null | hour | mean168 | 0.05 | 0.058667 | 0.058667 |  |  |
| 9a9b727c8df8c35a | null | hour | mean168 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 9a9b727c8df8c35a | null | hour | mean672 | 0.05 | 0.055333 | 0.055333 |  |  |
| 9a9b727c8df8c35a | null | hour | mean672 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 9a9b727c8df8c35a | null | hour | scan_multiscale | 0.05 | 0.049333 | 0.049333 |  |  |
| 9a9b727c8df8c35a | null | hour | scan_multiscale | 0.005 | 0.007 | 0.007 |  |  |
| 9a9b727c8df8c35a | null | hour | mosum24 | 0.05 | 0.050333 | 0.050333 |  |  |
| 9a9b727c8df8c35a | null | hour | mosum24 | 0.005 | 0.005 | 0.005 |  |  |
| 9a9b727c8df8c35a | null | hour | mosum168 | 0.05 | 0.048 | 0.048 |  |  |
| 9a9b727c8df8c35a | null | hour | mosum168 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 9a9b727c8df8c35a | null | hour | ph_running | 0.05 | 0.046667 | 0.046667 |  |  |
| 9a9b727c8df8c35a | null | hour | ph_running | 0.005 | 0.003 | 0.003 |  |  |
| 9a9b727c8df8c35a | null | hour | clipped_cusum | 0.05 | 0.054667 | 0.054667 |  |  |
| 9a9b727c8df8c35a | null | hour | clipped_cusum | 0.005 | 0.0083333 | 0.0083333 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | cusum025 | 0.05 | 0.056667 | 0.056667 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | cusum025 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | cusum050 | 0.05 | 0.054 | 0.054 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | cusum050 | 0.005 | 0.008 | 0.008 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | ewma005 | 0.05 | 0.058 | 0.058 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | ewma005 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | ewma020 | 0.05 | 0.047 | 0.047 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | ewma020 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | mean24 | 0.05 | 0.055667 | 0.055667 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | mean24 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | mean168 | 0.05 | 0.059667 | 0.059667 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | mean168 | 0.005 | 0.006 | 0.006 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | mean672 | 0.05 | 0.053333 | 0.053333 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | mean672 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | scan_multiscale | 0.05 | 0.049 | 0.049 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | scan_multiscale | 0.005 | 0.008 | 0.008 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | mosum24 | 0.05 | 0.049667 | 0.049667 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | mosum24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | mosum168 | 0.05 | 0.046 | 0.046 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | mosum168 | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | ph_running | 0.05 | 0.058 | 0.058 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | ph_running | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | clipped_cusum | 0.05 | 0.056667 | 0.056667 |  |  |
| 9a9b727c8df8c35a | null | fourier_short | clipped_cusum | 0.005 | 0.008 | 0.008 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | cusum025 | 0.05 | 0.056667 | 0.056667 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | cusum025 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | cusum050 | 0.05 | 0.054 | 0.054 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | cusum050 | 0.005 | 0.008 | 0.008 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | ewma005 | 0.05 | 0.058 | 0.058 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | ewma005 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | ewma020 | 0.05 | 0.047 | 0.047 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | ewma020 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | mean24 | 0.05 | 0.055667 | 0.055667 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | mean24 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | mean168 | 0.05 | 0.059667 | 0.059667 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | mean168 | 0.005 | 0.006 | 0.006 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | mean672 | 0.05 | 0.053333 | 0.053333 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | mean672 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | scan_multiscale | 0.05 | 0.049 | 0.049 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | scan_multiscale | 0.005 | 0.008 | 0.008 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | mosum24 | 0.05 | 0.049667 | 0.049667 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | mosum24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | mosum168 | 0.05 | 0.046 | 0.046 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | mosum168 | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | ph_running | 0.05 | 0.058 | 0.058 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | ph_running | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | clipped_cusum | 0.05 | 0.056667 | 0.056667 |  |  |
| 9a9b727c8df8c35a | null | fourier_covered | clipped_cusum | 0.005 | 0.008 | 0.008 |  |  |
| 9a9b727c8df8c35a | null | context | cusum025 | 0.05 | 0.059 | 0.059 |  |  |
| 9a9b727c8df8c35a | null | context | cusum025 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 9a9b727c8df8c35a | null | context | cusum050 | 0.05 | 0.056 | 0.056 |  |  |
| 9a9b727c8df8c35a | null | context | cusum050 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 9a9b727c8df8c35a | null | context | ewma005 | 0.05 | 0.061 | 0.061 |  |  |
| 9a9b727c8df8c35a | null | context | ewma005 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 9a9b727c8df8c35a | null | context | ewma020 | 0.05 | 0.042333 | 0.042333 |  |  |
| 9a9b727c8df8c35a | null | context | ewma020 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 9a9b727c8df8c35a | null | context | mean24 | 0.05 | 0.056667 | 0.056667 |  |  |
| 9a9b727c8df8c35a | null | context | mean24 | 0.005 | 0.007 | 0.007 |  |  |
| 9a9b727c8df8c35a | null | context | mean168 | 0.05 | 0.054667 | 0.054667 |  |  |
| 9a9b727c8df8c35a | null | context | mean168 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 9a9b727c8df8c35a | null | context | mean672 | 0.05 | 0.048667 | 0.048667 |  |  |
| 9a9b727c8df8c35a | null | context | mean672 | 0.005 | 0.004 | 0.004 |  |  |
| 9a9b727c8df8c35a | null | context | scan_multiscale | 0.05 | 0.053333 | 0.053333 |  |  |
| 9a9b727c8df8c35a | null | context | scan_multiscale | 0.005 | 0.005 | 0.005 |  |  |
| 9a9b727c8df8c35a | null | context | mosum24 | 0.05 | 0.047667 | 0.047667 |  |  |
| 9a9b727c8df8c35a | null | context | mosum24 | 0.005 | 0.003 | 0.003 |  |  |
| 9a9b727c8df8c35a | null | context | mosum168 | 0.05 | 0.056 | 0.056 |  |  |
| 9a9b727c8df8c35a | null | context | mosum168 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 9a9b727c8df8c35a | null | context | ph_running | 0.05 | 0.052 | 0.052 |  |  |
| 9a9b727c8df8c35a | null | context | ph_running | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 9a9b727c8df8c35a | null | context | clipped_cusum | 0.05 | 0.056667 | 0.056667 |  |  |
| 9a9b727c8df8c35a | null | context | clipped_cusum | 0.005 | 0.004 | 0.004 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | cusum025 | 0.05 | 0.057667 | 0.057667 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | cusum025 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | cusum050 | 0.05 | 0.055 | 0.055 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | cusum050 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | ewma005 | 0.05 | 0.056333 | 0.056333 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | ewma005 | 0.005 | 0.004 | 0.004 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | ewma020 | 0.05 | 0.043 | 0.043 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | ewma020 | 0.005 | 0.005 | 0.005 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | mean24 | 0.05 | 0.059 | 0.059 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | mean24 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | mean168 | 0.05 | 0.051 | 0.051 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | mean168 | 0.005 | 0.006 | 0.006 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | mean672 | 0.05 | 0.051 | 0.051 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | mean672 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | scan_multiscale | 0.05 | 0.058333 | 0.058333 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | scan_multiscale | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | mosum24 | 0.05 | 0.051 | 0.051 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | mosum24 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | mosum168 | 0.05 | 0.055667 | 0.055667 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | mosum168 | 0.005 | 0.004 | 0.004 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | ph_running | 0.05 | 0.054 | 0.054 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | ph_running | 0.005 | 0.007 | 0.007 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | clipped_cusum | 0.05 | 0.053 | 0.053 |  |  |
| 9a9b727c8df8c35a | null | oracle_profile | clipped_cusum | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 9a9b727c8df8c35a | ramp | raw | cusum025 | 0.05 | 0 | 0.4 | 0.4 | 398.5 |
| 9a9b727c8df8c35a | ramp | raw | cusum025 | 0.005 | 0 | 0.36625 | 0.36625 | 416.0 |
| 9a9b727c8df8c35a | ramp | raw | cusum050 | 0.05 | 0 | 0.36875 | 0.36875 | 374.0 |
| 9a9b727c8df8c35a | ramp | raw | cusum050 | 0.005 | 0 | 0.33875 | 0.33875 | 397.0 |
| 9a9b727c8df8c35a | ramp | raw | ewma005 | 0.05 | 0 | 0.35875 | 0.35125 | 335.0 |
| 9a9b727c8df8c35a | ramp | raw | ewma005 | 0.005 | 0 | 0.25 | 0.24875 | 406.0 |
| 9a9b727c8df8c35a | ramp | raw | ewma020 | 0.05 | 0 | 0.3175 | 0.31 | 374.0 |
| 9a9b727c8df8c35a | ramp | raw | ewma020 | 0.005 | 0 | 0.165 | 0.1625 | 449.5 |
| 9a9b727c8df8c35a | ramp | raw | mean24 | 0.05 | 0 | 0.34125 | 0.33375 | 351.0 |
| 9a9b727c8df8c35a | ramp | raw | mean24 | 0.005 | 0 | 0.24875 | 0.2475 | 415.0 |
| 9a9b727c8df8c35a | ramp | raw | mean168 | 0.05 | 0 | 0.37875 | 0.3775 | 332.0 |
| 9a9b727c8df8c35a | ramp | raw | mean168 | 0.005 | 0 | 0.32 | 0.32 | 364.5 |
| 9a9b727c8df8c35a | ramp | raw | mean672 | 0.05 | 0 | 0.375 | 0.375 | 491.0 |
| 9a9b727c8df8c35a | ramp | raw | mean672 | 0.005 | 0 | 0.3375 | 0.3375 | 491.0 |
| 9a9b727c8df8c35a | ramp | raw | scan_multiscale | 0.05 | 0 | 0.39375 | 0.39375 | 373.0 |
| 9a9b727c8df8c35a | ramp | raw | scan_multiscale | 0.005 | 0 | 0.3475 | 0.3475 | 396.0 |
| 9a9b727c8df8c35a | ramp | raw | mosum24 | 0.05 | 0 | 0.06875 | 0.06 | 246.0 |
| 9a9b727c8df8c35a | ramp | raw | mosum24 | 0.005 | 0 | 0.01125 | 0.01125 | 344.0 |
| 9a9b727c8df8c35a | ramp | raw | mosum168 | 0.05 | 0 | 0.58625 | 0.58625 | 298.0 |
| 9a9b727c8df8c35a | ramp | raw | mosum168 | 0.005 | 0 | 0.41 | 0.41 | 336.5 |
| 9a9b727c8df8c35a | ramp | raw | ph_running | 0.05 | 0 | 0.4325 | 0.4325 | 379.0 |
| 9a9b727c8df8c35a | ramp | raw | ph_running | 0.005 | 0 | 0.355 | 0.355 | 412.0 |
| 9a9b727c8df8c35a | ramp | raw | clipped_cusum | 0.05 | 0 | 0.3975 | 0.3975 | 400.5 |
| 9a9b727c8df8c35a | ramp | raw | clipped_cusum | 0.005 | 0 | 0.36625 | 0.36625 | 417.0 |
| 9a9b727c8df8c35a | ramp | hour | cusum025 | 0.05 | 0 | 0.4 | 0.4 | 397.0 |
| 9a9b727c8df8c35a | ramp | hour | cusum025 | 0.005 | 0 | 0.37 | 0.37 | 415.5 |
| 9a9b727c8df8c35a | ramp | hour | cusum050 | 0.05 | 0 | 0.38625 | 0.38625 | 381.0 |
| 9a9b727c8df8c35a | ramp | hour | cusum050 | 0.005 | 0 | 0.34375 | 0.34375 | 398.0 |
| 9a9b727c8df8c35a | ramp | hour | ewma005 | 0.05 | 0 | 0.365 | 0.36 | 343.5 |
| 9a9b727c8df8c35a | ramp | hour | ewma005 | 0.005 | 0 | 0.25125 | 0.25125 | 408.0 |
| 9a9b727c8df8c35a | ramp | hour | ewma020 | 0.05 | 0 | 0.32375 | 0.31625 | 363.0 |
| 9a9b727c8df8c35a | ramp | hour | ewma020 | 0.005 | 0 | 0.16375 | 0.1625 | 454.0 |
| 9a9b727c8df8c35a | ramp | hour | mean24 | 0.05 | 0 | 0.345 | 0.3375 | 351.0 |
| 9a9b727c8df8c35a | ramp | hour | mean24 | 0.005 | 0 | 0.255 | 0.2525 | 411.0 |
| 9a9b727c8df8c35a | ramp | hour | mean168 | 0.05 | 0 | 0.38 | 0.37875 | 332.0 |
| 9a9b727c8df8c35a | ramp | hour | mean168 | 0.005 | 0 | 0.3225 | 0.3225 | 365.0 |
| 9a9b727c8df8c35a | ramp | hour | mean672 | 0.05 | 0 | 0.37625 | 0.37625 | 491.0 |
| 9a9b727c8df8c35a | ramp | hour | mean672 | 0.005 | 0 | 0.34 | 0.34 | 491.0 |
| 9a9b727c8df8c35a | ramp | hour | scan_multiscale | 0.05 | 0 | 0.3975 | 0.3975 | 373.0 |
| 9a9b727c8df8c35a | ramp | hour | scan_multiscale | 0.005 | 0 | 0.34875 | 0.34875 | 398.0 |
| 9a9b727c8df8c35a | ramp | hour | mosum24 | 0.05 | 0 | 0.07875 | 0.0675 | 246.0 |
| 9a9b727c8df8c35a | ramp | hour | mosum24 | 0.005 | 0 | 0.00875 | 0.00875 | 344.0 |
| 9a9b727c8df8c35a | ramp | hour | mosum168 | 0.05 | 0 | 0.58875 | 0.58875 | 298.0 |
| 9a9b727c8df8c35a | ramp | hour | mosum168 | 0.005 | 0 | 0.41625 | 0.41625 | 335.0 |
| 9a9b727c8df8c35a | ramp | hour | ph_running | 0.05 | 0 | 0.42375 | 0.42375 | 377.0 |
| 9a9b727c8df8c35a | ramp | hour | ph_running | 0.005 | 0 | 0.3525 | 0.3525 | 409.0 |
| 9a9b727c8df8c35a | ramp | hour | clipped_cusum | 0.05 | 0 | 0.3975 | 0.3975 | 400.5 |
| 9a9b727c8df8c35a | ramp | hour | clipped_cusum | 0.005 | 0 | 0.37125 | 0.37125 | 417.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | cusum025 | 0.05 | 0 | 0.41 | 0.41 | 390.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | cusum025 | 0.005 | 0 | 0.37875 | 0.37875 | 414.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | cusum050 | 0.05 | 0 | 0.40375 | 0.40375 | 377.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | cusum050 | 0.005 | 0 | 0.36125 | 0.36125 | 393.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | ewma005 | 0.05 | 0 | 0.395 | 0.39125 | 339.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | ewma005 | 0.005 | 0 | 0.31125 | 0.31125 | 368.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | ewma020 | 0.05 | 0 | 0.34 | 0.33625 | 364.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | ewma020 | 0.005 | 0 | 0.2025 | 0.20125 | 428.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | mean24 | 0.05 | 0 | 0.38375 | 0.37625 | 339.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | mean24 | 0.005 | 0 | 0.2925 | 0.29125 | 378.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | mean168 | 0.05 | 0 | 0.38375 | 0.3825 | 332.5 |
| 9a9b727c8df8c35a | ramp | fourier_short | mean168 | 0.005 | 0 | 0.32125 | 0.32125 | 365.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | mean672 | 0.05 | 0 | 0.375 | 0.375 | 491.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | mean672 | 0.005 | 0 | 0.34125 | 0.34125 | 491.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | scan_multiscale | 0.05 | 0 | 0.39875 | 0.39875 | 373.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | scan_multiscale | 0.005 | 0 | 0.3525 | 0.3525 | 395.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | mosum24 | 0.05 | 0 | 0.08625 | 0.07375 | 203.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | mosum24 | 0.005 | 0 | 0.0175 | 0.0175 | 329.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | mosum168 | 0.05 | 0 | 0.5875 | 0.5875 | 297.5 |
| 9a9b727c8df8c35a | ramp | fourier_short | mosum168 | 0.005 | 0 | 0.40125 | 0.40125 | 335.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | ph_running | 0.05 | 0 | 0.45 | 0.45 | 363.5 |
| 9a9b727c8df8c35a | ramp | fourier_short | ph_running | 0.005 | 0 | 0.37375 | 0.37375 | 396.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | clipped_cusum | 0.05 | 0 | 0.40875 | 0.40875 | 393.0 |
| 9a9b727c8df8c35a | ramp | fourier_short | clipped_cusum | 0.005 | 0 | 0.38125 | 0.38125 | 415.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | cusum025 | 0.05 | 0 | 0.41 | 0.41 | 390.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | cusum025 | 0.005 | 0 | 0.37875 | 0.37875 | 414.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | cusum050 | 0.05 | 0 | 0.40375 | 0.40375 | 377.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | cusum050 | 0.005 | 0 | 0.36125 | 0.36125 | 393.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | ewma005 | 0.05 | 0 | 0.395 | 0.39125 | 339.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | ewma005 | 0.005 | 0 | 0.31125 | 0.31125 | 368.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | ewma020 | 0.05 | 0 | 0.34 | 0.33625 | 364.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | ewma020 | 0.005 | 0 | 0.2025 | 0.20125 | 428.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | mean24 | 0.05 | 0 | 0.38375 | 0.37625 | 339.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | mean24 | 0.005 | 0 | 0.2925 | 0.29125 | 378.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | mean168 | 0.05 | 0 | 0.38375 | 0.3825 | 332.5 |
| 9a9b727c8df8c35a | ramp | fourier_covered | mean168 | 0.005 | 0 | 0.32125 | 0.32125 | 365.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | mean672 | 0.05 | 0 | 0.375 | 0.375 | 491.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | mean672 | 0.005 | 0 | 0.34125 | 0.34125 | 491.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | scan_multiscale | 0.05 | 0 | 0.39875 | 0.39875 | 373.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | scan_multiscale | 0.005 | 0 | 0.3525 | 0.3525 | 395.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | mosum24 | 0.05 | 0 | 0.08625 | 0.07375 | 203.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | mosum24 | 0.005 | 0 | 0.0175 | 0.0175 | 329.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | mosum168 | 0.05 | 0 | 0.5875 | 0.5875 | 297.5 |
| 9a9b727c8df8c35a | ramp | fourier_covered | mosum168 | 0.005 | 0 | 0.40125 | 0.40125 | 335.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | ph_running | 0.05 | 0 | 0.45 | 0.45 | 363.5 |
| 9a9b727c8df8c35a | ramp | fourier_covered | ph_running | 0.005 | 0 | 0.37375 | 0.37375 | 396.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | clipped_cusum | 0.05 | 0 | 0.40875 | 0.40875 | 393.0 |
| 9a9b727c8df8c35a | ramp | fourier_covered | clipped_cusum | 0.005 | 0 | 0.38125 | 0.38125 | 415.0 |
| 9a9b727c8df8c35a | ramp | context | cusum025 | 0.05 | 0 | 1 | 0.98625 | 177.0 |
| 9a9b727c8df8c35a | ramp | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 204.5 |
| 9a9b727c8df8c35a | ramp | context | cusum050 | 0.05 | 0 | 1 | 0.98875 | 224.0 |
| 9a9b727c8df8c35a | ramp | context | cusum050 | 0.005 | 0 | 1 | 1.0 | 257.0 |
| 9a9b727c8df8c35a | ramp | context | ewma005 | 0.05 | 0 | 1 | 0.99125 | 201.0 |
| 9a9b727c8df8c35a | ramp | context | ewma005 | 0.005 | 0 | 1 | 0.99875 | 265.0 |
| 9a9b727c8df8c35a | ramp | context | ewma020 | 0.05 | 0 | 1 | 0.9925 | 333.0 |
| 9a9b727c8df8c35a | ramp | context | ewma020 | 0.005 | 0 | 0.815 | 0.8125 | 432.5 |
| 9a9b727c8df8c35a | ramp | context | mean24 | 0.05 | 0 | 1 | 0.98875 | 226.0 |
| 9a9b727c8df8c35a | ramp | context | mean24 | 0.005 | 0 | 1 | 0.9975 | 297.0 |
| 9a9b727c8df8c35a | ramp | context | mean168 | 0.05 | 0 | 1 | 0.9925 | 172.0 |
| 9a9b727c8df8c35a | ramp | context | mean168 | 0.005 | 0 | 1 | 1.0 | 196.0 |
| 9a9b727c8df8c35a | ramp | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 9a9b727c8df8c35a | ramp | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 9a9b727c8df8c35a | ramp | context | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 188.0 |
| 9a9b727c8df8c35a | ramp | context | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 224.0 |
| 9a9b727c8df8c35a | ramp | context | mosum24 | 0.05 | 0 | 0.085 | 0.0725 | 285.0 |
| 9a9b727c8df8c35a | ramp | context | mosum24 | 0.005 | 0 | 0.00875 | 0.00875 | 259.0 |
| 9a9b727c8df8c35a | ramp | context | mosum168 | 0.05 | 0 | 1 | 1.0 | 197.0 |
| 9a9b727c8df8c35a | ramp | context | mosum168 | 0.005 | 0 | 1 | 1.0 | 241.0 |
| 9a9b727c8df8c35a | ramp | context | ph_running | 0.05 | 0 | 1 | 1.0 | 193.0 |
| 9a9b727c8df8c35a | ramp | context | ph_running | 0.005 | 0 | 1 | 1.0 | 232.0 |
| 9a9b727c8df8c35a | ramp | context | clipped_cusum | 0.05 | 0 | 1 | 0.9825 | 176.0 |
| 9a9b727c8df8c35a | ramp | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 201.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.98625 | 177.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | cusum025 | 0.005 | 0 | 1 | 0.99875 | 205.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.98875 | 225.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | cusum050 | 0.005 | 0 | 1 | 1.0 | 258.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.9925 | 202.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | ewma005 | 0.005 | 0 | 1 | 1.0 | 263.5 |
| 9a9b727c8df8c35a | ramp | oracle_profile | ewma020 | 0.05 | 0 | 1 | 0.9925 | 333.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | ewma020 | 0.005 | 0 | 0.82125 | 0.81875 | 431.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.9875 | 224.5 |
| 9a9b727c8df8c35a | ramp | oracle_profile | mean24 | 0.005 | 0 | 1 | 1.0 | 299.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.995 | 172.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | mean168 | 0.005 | 0 | 1 | 0.99875 | 195.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.98875 | 186.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 224.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | mosum24 | 0.05 | 0 | 0.0875 | 0.075 | 294.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | mosum24 | 0.005 | 0 | 0.00875 | 0.00875 | 259.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | mosum168 | 0.05 | 0 | 1 | 1.0 | 195.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | mosum168 | 0.005 | 0 | 1 | 1.0 | 241.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 190.5 |
| 9a9b727c8df8c35a | ramp | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 233.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.98625 | 176.0 |
| 9a9b727c8df8c35a | ramp | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 201.0 |
| 257339a27aa72c62 | ramp | raw | cusum025 | 0.05 | 0 | 1 | 0.99375 | 231.0 |
| 257339a27aa72c62 | ramp | raw | cusum025 | 0.005 | 0 | 1 | 0.99875 | 273.0 |
| 257339a27aa72c62 | ramp | raw | cusum050 | 0.05 | 0 | 1 | 0.99375 | 242.0 |
| 257339a27aa72c62 | ramp | raw | cusum050 | 0.005 | 0 | 1 | 0.99875 | 290.0 |
| 257339a27aa72c62 | ramp | raw | ewma005 | 0.05 | 0 | 1 | 0.98875 | 269.0 |
| 257339a27aa72c62 | ramp | raw | ewma005 | 0.005 | 0 | 0.99625 | 0.99625 | 362.0 |
| 257339a27aa72c62 | ramp | raw | ewma020 | 0.05 | 0 | 0.83625 | 0.82875 | 402.0 |
| 257339a27aa72c62 | ramp | raw | ewma020 | 0.005 | 0 | 0.34375 | 0.34375 | 455.0 |
| 257339a27aa72c62 | ramp | raw | mean24 | 0.05 | 0 | 0.99875 | 0.9875 | 302.0 |
| 257339a27aa72c62 | ramp | raw | mean24 | 0.005 | 0 | 0.95375 | 0.95375 | 396.0 |
| 257339a27aa72c62 | ramp | raw | mean168 | 0.05 | 0 | 1 | 1.0 | 192.0 |
| 257339a27aa72c62 | ramp | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 224.0 |
| 257339a27aa72c62 | ramp | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | ramp | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | ramp | raw | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 239.5 |
| 257339a27aa72c62 | ramp | raw | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 291.0 |
| 257339a27aa72c62 | ramp | raw | mosum24 | 0.05 | 0 | 0.06 | 0.04875 | 215.0 |
| 257339a27aa72c62 | ramp | raw | mosum24 | 0.005 | 0 | 0.0075 | 0.00625 | 279.0 |
| 257339a27aa72c62 | ramp | raw | mosum168 | 0.05 | 0 | 1 | 1.0 | 221.0 |
| 257339a27aa72c62 | ramp | raw | mosum168 | 0.005 | 0 | 0.98375 | 0.98375 | 274.0 |
| 257339a27aa72c62 | ramp | raw | ph_running | 0.05 | 0 | 1 | 0.99875 | 318.0 |
| 257339a27aa72c62 | ramp | raw | ph_running | 0.005 | 0 | 0.9975 | 0.9975 | 376.5 |
| 257339a27aa72c62 | ramp | raw | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 230.0 |
| 257339a27aa72c62 | ramp | raw | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 271.0 |
| 257339a27aa72c62 | ramp | hour | cusum025 | 0.05 | 0 | 1 | 0.99375 | 231.0 |
| 257339a27aa72c62 | ramp | hour | cusum025 | 0.005 | 0 | 1 | 0.99875 | 272.0 |
| 257339a27aa72c62 | ramp | hour | cusum050 | 0.05 | 0 | 1 | 0.99375 | 242.0 |
| 257339a27aa72c62 | ramp | hour | cusum050 | 0.005 | 0 | 1 | 0.99875 | 291.0 |
| 257339a27aa72c62 | ramp | hour | ewma005 | 0.05 | 0 | 1 | 0.98875 | 271.0 |
| 257339a27aa72c62 | ramp | hour | ewma005 | 0.005 | 0 | 0.99625 | 0.99625 | 361.0 |
| 257339a27aa72c62 | ramp | hour | ewma020 | 0.05 | 0 | 0.83875 | 0.83125 | 400.0 |
| 257339a27aa72c62 | ramp | hour | ewma020 | 0.005 | 0 | 0.32125 | 0.32125 | 456.0 |
| 257339a27aa72c62 | ramp | hour | mean24 | 0.05 | 0 | 0.99875 | 0.9875 | 302.0 |
| 257339a27aa72c62 | ramp | hour | mean24 | 0.005 | 0 | 0.9525 | 0.9525 | 395.5 |
| 257339a27aa72c62 | ramp | hour | mean168 | 0.05 | 0 | 1 | 1.0 | 192.0 |
| 257339a27aa72c62 | ramp | hour | mean168 | 0.005 | 0 | 1 | 1.0 | 224.0 |
| 257339a27aa72c62 | ramp | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | ramp | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | ramp | hour | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 239.5 |
| 257339a27aa72c62 | ramp | hour | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 291.0 |
| 257339a27aa72c62 | ramp | hour | mosum24 | 0.05 | 0 | 0.06 | 0.04875 | 215.0 |
| 257339a27aa72c62 | ramp | hour | mosum24 | 0.005 | 0 | 0.0075 | 0.00625 | 279.0 |
| 257339a27aa72c62 | ramp | hour | mosum168 | 0.05 | 0 | 1 | 1.0 | 221.0 |
| 257339a27aa72c62 | ramp | hour | mosum168 | 0.005 | 0 | 0.98375 | 0.98375 | 274.0 |
| 257339a27aa72c62 | ramp | hour | ph_running | 0.05 | 0 | 1 | 0.99875 | 318.0 |
| 257339a27aa72c62 | ramp | hour | ph_running | 0.005 | 0 | 0.9975 | 0.9975 | 376.5 |
| 257339a27aa72c62 | ramp | hour | clipped_cusum | 0.05 | 0 | 1 | 0.9925 | 230.0 |
| 257339a27aa72c62 | ramp | hour | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 270.0 |
| 257339a27aa72c62 | ramp | fourier_short | cusum025 | 0.05 | 0 | 1 | 0.98625 | 206.0 |
| 257339a27aa72c62 | ramp | fourier_short | cusum025 | 0.005 | 0 | 1 | 0.99625 | 234.0 |
| 257339a27aa72c62 | ramp | fourier_short | cusum050 | 0.05 | 0 | 1 | 0.99125 | 266.0 |
| 257339a27aa72c62 | ramp | fourier_short | cusum050 | 0.005 | 0 | 1 | 0.9975 | 297.0 |
| 257339a27aa72c62 | ramp | fourier_short | ewma005 | 0.05 | 0 | 1 | 0.9875 | 236.0 |
| 257339a27aa72c62 | ramp | fourier_short | ewma005 | 0.005 | 0 | 1 | 0.995 | 311.0 |
| 257339a27aa72c62 | ramp | fourier_short | ewma020 | 0.05 | 0 | 0.9425 | 0.935 | 375.5 |
| 257339a27aa72c62 | ramp | fourier_short | ewma020 | 0.005 | 0 | 0.45875 | 0.4575 | 462.5 |
| 257339a27aa72c62 | ramp | fourier_short | mean24 | 0.05 | 0 | 1 | 0.98625 | 262.0 |
| 257339a27aa72c62 | ramp | fourier_short | mean24 | 0.005 | 0 | 1 | 0.9975 | 351.5 |
| 257339a27aa72c62 | ramp | fourier_short | mean168 | 0.05 | 0 | 1 | 1.0 | 191.0 |
| 257339a27aa72c62 | ramp | fourier_short | mean168 | 0.005 | 0 | 1 | 1.0 | 223.0 |
| 257339a27aa72c62 | ramp | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | ramp | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | ramp | fourier_short | scan_multiscale | 0.05 | 0 | 1 | 0.9875 | 214.0 |
| 257339a27aa72c62 | ramp | fourier_short | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 255.0 |
| 257339a27aa72c62 | ramp | fourier_short | mosum24 | 0.05 | 0 | 0.07125 | 0.06375 | 276.0 |
| 257339a27aa72c62 | ramp | fourier_short | mosum24 | 0.005 | 0 | 0.00875 | 0.0075 | 394.5 |
| 257339a27aa72c62 | ramp | fourier_short | mosum168 | 0.05 | 0 | 1 | 1.0 | 220.0 |
| 257339a27aa72c62 | ramp | fourier_short | mosum168 | 0.005 | 0 | 0.98375 | 0.98375 | 275.0 |
| 257339a27aa72c62 | ramp | fourier_short | ph_running | 0.05 | 0 | 1 | 1.0 | 218.0 |
| 257339a27aa72c62 | ramp | fourier_short | ph_running | 0.005 | 0 | 1 | 1.0 | 267.0 |
| 257339a27aa72c62 | ramp | fourier_short | clipped_cusum | 0.05 | 0 | 1 | 0.99 | 205.0 |
| 257339a27aa72c62 | ramp | fourier_short | clipped_cusum | 0.005 | 0 | 1 | 0.99625 | 233.0 |
| 257339a27aa72c62 | ramp | fourier_covered | cusum025 | 0.05 | 0 | 1 | 0.99 | 207.0 |
| 257339a27aa72c62 | ramp | fourier_covered | cusum025 | 0.005 | 0 | 1 | 0.9975 | 237.0 |
| 257339a27aa72c62 | ramp | fourier_covered | cusum050 | 0.05 | 0 | 1 | 0.99 | 267.0 |
| 257339a27aa72c62 | ramp | fourier_covered | cusum050 | 0.005 | 0 | 1 | 0.9975 | 299.0 |
| 257339a27aa72c62 | ramp | fourier_covered | ewma005 | 0.05 | 0 | 1 | 0.9875 | 235.0 |
| 257339a27aa72c62 | ramp | fourier_covered | ewma005 | 0.005 | 0 | 1 | 0.9975 | 313.0 |
| 257339a27aa72c62 | ramp | fourier_covered | ewma020 | 0.05 | 0 | 0.93625 | 0.93125 | 382.0 |
| 257339a27aa72c62 | ramp | fourier_covered | ewma020 | 0.005 | 0 | 0.47125 | 0.47 | 462.0 |
| 257339a27aa72c62 | ramp | fourier_covered | mean24 | 0.05 | 0 | 1 | 0.98625 | 263.0 |
| 257339a27aa72c62 | ramp | fourier_covered | mean24 | 0.005 | 0 | 1 | 0.9975 | 354.0 |
| 257339a27aa72c62 | ramp | fourier_covered | mean168 | 0.05 | 0 | 1 | 0.99375 | 194.0 |
| 257339a27aa72c62 | ramp | fourier_covered | mean168 | 0.005 | 0 | 1 | 1.0 | 230.0 |
| 257339a27aa72c62 | ramp | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | ramp | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | ramp | fourier_covered | scan_multiscale | 0.05 | 0 | 1 | 0.98875 | 217.0 |
| 257339a27aa72c62 | ramp | fourier_covered | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 257.0 |
| 257339a27aa72c62 | ramp | fourier_covered | mosum24 | 0.05 | 0 | 0.075 | 0.06875 | 276.0 |
| 257339a27aa72c62 | ramp | fourier_covered | mosum24 | 0.005 | 0 | 0.01 | 0.00875 | 395.0 |
| 257339a27aa72c62 | ramp | fourier_covered | mosum168 | 0.05 | 0 | 1 | 1.0 | 228.5 |
| 257339a27aa72c62 | ramp | fourier_covered | mosum168 | 0.005 | 0 | 0.96875 | 0.96875 | 283.0 |
| 257339a27aa72c62 | ramp | fourier_covered | ph_running | 0.05 | 0 | 1 | 1.0 | 222.0 |
| 257339a27aa72c62 | ramp | fourier_covered | ph_running | 0.005 | 0 | 1 | 1.0 | 274.0 |
| 257339a27aa72c62 | ramp | fourier_covered | clipped_cusum | 0.05 | 0 | 1 | 0.9925 | 206.0 |
| 257339a27aa72c62 | ramp | fourier_covered | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 237.0 |
| 257339a27aa72c62 | ramp | context | cusum025 | 0.05 | 0 | 1 | 0.99 | 205.0 |
| 257339a27aa72c62 | ramp | context | cusum025 | 0.005 | 0 | 1 | 0.9975 | 235.0 |
| 257339a27aa72c62 | ramp | context | cusum050 | 0.05 | 0 | 1 | 0.9925 | 263.5 |
| 257339a27aa72c62 | ramp | context | cusum050 | 0.005 | 0 | 1 | 0.9975 | 298.0 |
| 257339a27aa72c62 | ramp | context | ewma005 | 0.05 | 0 | 1 | 0.98875 | 236.0 |
| 257339a27aa72c62 | ramp | context | ewma005 | 0.005 | 0 | 1 | 0.99625 | 305.0 |
| 257339a27aa72c62 | ramp | context | ewma020 | 0.05 | 0 | 0.93375 | 0.92375 | 383.0 |
| 257339a27aa72c62 | ramp | context | ewma020 | 0.005 | 0 | 0.445 | 0.44375 | 459.0 |
| 257339a27aa72c62 | ramp | context | mean24 | 0.05 | 0 | 1 | 0.98875 | 258.0 |
| 257339a27aa72c62 | ramp | context | mean24 | 0.005 | 0 | 1 | 0.9975 | 356.0 |
| 257339a27aa72c62 | ramp | context | mean168 | 0.05 | 0 | 1 | 0.99875 | 190.0 |
| 257339a27aa72c62 | ramp | context | mean168 | 0.005 | 0 | 1 | 1.0 | 222.0 |
| 257339a27aa72c62 | ramp | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | ramp | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | ramp | context | scan_multiscale | 0.05 | 0 | 1 | 0.98875 | 213.0 |
| 257339a27aa72c62 | ramp | context | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 254.0 |
| 257339a27aa72c62 | ramp | context | mosum24 | 0.05 | 0 | 0.0725 | 0.065 | 277.5 |
| 257339a27aa72c62 | ramp | context | mosum24 | 0.005 | 0 | 0.01125 | 0.01 | 394.0 |
| 257339a27aa72c62 | ramp | context | mosum168 | 0.05 | 0 | 1 | 1.0 | 221.0 |
| 257339a27aa72c62 | ramp | context | mosum168 | 0.005 | 0 | 0.9875 | 0.9875 | 273.0 |
| 257339a27aa72c62 | ramp | context | ph_running | 0.05 | 0 | 1 | 1.0 | 215.0 |
| 257339a27aa72c62 | ramp | context | ph_running | 0.005 | 0 | 1 | 1.0 | 259.0 |
| 257339a27aa72c62 | ramp | context | clipped_cusum | 0.05 | 0 | 1 | 0.99 | 201.0 |
| 257339a27aa72c62 | ramp | context | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 234.0 |
| 257339a27aa72c62 | ramp | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.99 | 205.0 |
| 257339a27aa72c62 | ramp | oracle_profile | cusum025 | 0.005 | 0 | 1 | 0.99875 | 237.0 |
| 257339a27aa72c62 | ramp | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.9925 | 263.0 |
| 257339a27aa72c62 | ramp | oracle_profile | cusum050 | 0.005 | 0 | 1 | 0.9975 | 297.0 |
| 257339a27aa72c62 | ramp | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.98875 | 235.0 |
| 257339a27aa72c62 | ramp | oracle_profile | ewma005 | 0.005 | 0 | 1 | 0.99625 | 302.0 |
| 257339a27aa72c62 | ramp | oracle_profile | ewma020 | 0.05 | 0 | 0.9375 | 0.9275 | 380.5 |
| 257339a27aa72c62 | ramp | oracle_profile | ewma020 | 0.005 | 0 | 0.4625 | 0.46125 | 463.0 |
| 257339a27aa72c62 | ramp | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.9875 | 261.5 |
| 257339a27aa72c62 | ramp | oracle_profile | mean24 | 0.005 | 0 | 1 | 0.9975 | 354.0 |
| 257339a27aa72c62 | ramp | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.99875 | 190.0 |
| 257339a27aa72c62 | ramp | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 222.0 |
| 257339a27aa72c62 | ramp | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | ramp | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | ramp | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 213.0 |
| 257339a27aa72c62 | ramp | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 253.0 |
| 257339a27aa72c62 | ramp | oracle_profile | mosum24 | 0.05 | 0 | 0.07375 | 0.06625 | 255.0 |
| 257339a27aa72c62 | ramp | oracle_profile | mosum24 | 0.005 | 0 | 0.0125 | 0.01125 | 394.0 |
| 257339a27aa72c62 | ramp | oracle_profile | mosum168 | 0.05 | 0 | 1 | 1.0 | 221.0 |
| 257339a27aa72c62 | ramp | oracle_profile | mosum168 | 0.005 | 0 | 0.98875 | 0.98875 | 273.0 |
| 257339a27aa72c62 | ramp | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 215.0 |
| 257339a27aa72c62 | ramp | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 259.5 |
| 257339a27aa72c62 | ramp | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 202.0 |
| 257339a27aa72c62 | ramp | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 235.0 |
| 257339a27aa72c62 | null | raw | cusum025 | 0.05 | 0.043 | 0.043 |  |  |
| 257339a27aa72c62 | null | raw | cusum025 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 257339a27aa72c62 | null | raw | cusum050 | 0.05 | 0.041 | 0.041 |  |  |
| 257339a27aa72c62 | null | raw | cusum050 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 257339a27aa72c62 | null | raw | ewma005 | 0.05 | 0.051 | 0.051 |  |  |
| 257339a27aa72c62 | null | raw | ewma005 | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 257339a27aa72c62 | null | raw | ewma020 | 0.05 | 0.047667 | 0.047667 |  |  |
| 257339a27aa72c62 | null | raw | ewma020 | 0.005 | 0.004 | 0.004 |  |  |
| 257339a27aa72c62 | null | raw | mean24 | 0.05 | 0.056333 | 0.056333 |  |  |
| 257339a27aa72c62 | null | raw | mean24 | 0.005 | 0.003 | 0.003 |  |  |
| 257339a27aa72c62 | null | raw | mean168 | 0.05 | 0.047 | 0.047 |  |  |
| 257339a27aa72c62 | null | raw | mean168 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 257339a27aa72c62 | null | raw | mean672 | 0.05 | 0.043667 | 0.043667 |  |  |
| 257339a27aa72c62 | null | raw | mean672 | 0.005 | 0.007 | 0.007 |  |  |
| 257339a27aa72c62 | null | raw | scan_multiscale | 0.05 | 0.041 | 0.041 |  |  |
| 257339a27aa72c62 | null | raw | scan_multiscale | 0.005 | 0.003 | 0.003 |  |  |
| 257339a27aa72c62 | null | raw | mosum24 | 0.05 | 0.045667 | 0.045667 |  |  |
| 257339a27aa72c62 | null | raw | mosum24 | 0.005 | 0.006 | 0.006 |  |  |
| 257339a27aa72c62 | null | raw | mosum168 | 0.05 | 0.051667 | 0.051667 |  |  |
| 257339a27aa72c62 | null | raw | mosum168 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 257339a27aa72c62 | null | raw | ph_running | 0.05 | 0.048333 | 0.048333 |  |  |
| 257339a27aa72c62 | null | raw | ph_running | 0.005 | 0.003 | 0.003 |  |  |
| 257339a27aa72c62 | null | raw | clipped_cusum | 0.05 | 0.040333 | 0.040333 |  |  |
| 257339a27aa72c62 | null | raw | clipped_cusum | 0.005 | 0.003 | 0.003 |  |  |
| 257339a27aa72c62 | null | hour | cusum025 | 0.05 | 0.042667 | 0.042667 |  |  |
| 257339a27aa72c62 | null | hour | cusum025 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 257339a27aa72c62 | null | hour | cusum050 | 0.05 | 0.040667 | 0.040667 |  |  |
| 257339a27aa72c62 | null | hour | cusum050 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 257339a27aa72c62 | null | hour | ewma005 | 0.05 | 0.052 | 0.052 |  |  |
| 257339a27aa72c62 | null | hour | ewma005 | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 257339a27aa72c62 | null | hour | ewma020 | 0.05 | 0.045667 | 0.045667 |  |  |
| 257339a27aa72c62 | null | hour | ewma020 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 257339a27aa72c62 | null | hour | mean24 | 0.05 | 0.056333 | 0.056333 |  |  |
| 257339a27aa72c62 | null | hour | mean24 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 257339a27aa72c62 | null | hour | mean168 | 0.05 | 0.046667 | 0.046667 |  |  |
| 257339a27aa72c62 | null | hour | mean168 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 257339a27aa72c62 | null | hour | mean672 | 0.05 | 0.043667 | 0.043667 |  |  |
| 257339a27aa72c62 | null | hour | mean672 | 0.005 | 0.007 | 0.007 |  |  |
| 257339a27aa72c62 | null | hour | scan_multiscale | 0.05 | 0.041 | 0.041 |  |  |
| 257339a27aa72c62 | null | hour | scan_multiscale | 0.005 | 0.003 | 0.003 |  |  |
| 257339a27aa72c62 | null | hour | mosum24 | 0.05 | 0.046 | 0.046 |  |  |
| 257339a27aa72c62 | null | hour | mosum24 | 0.005 | 0.006 | 0.006 |  |  |
| 257339a27aa72c62 | null | hour | mosum168 | 0.05 | 0.051667 | 0.051667 |  |  |
| 257339a27aa72c62 | null | hour | mosum168 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 257339a27aa72c62 | null | hour | ph_running | 0.05 | 0.048333 | 0.048333 |  |  |
| 257339a27aa72c62 | null | hour | ph_running | 0.005 | 0.003 | 0.003 |  |  |
| 257339a27aa72c62 | null | hour | clipped_cusum | 0.05 | 0.039333 | 0.039333 |  |  |
| 257339a27aa72c62 | null | hour | clipped_cusum | 0.005 | 0.003 | 0.003 |  |  |
| 257339a27aa72c62 | null | fourier_short | cusum025 | 0.05 | 0.042667 | 0.042667 |  |  |
| 257339a27aa72c62 | null | fourier_short | cusum025 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 257339a27aa72c62 | null | fourier_short | cusum050 | 0.05 | 0.048 | 0.048 |  |  |
| 257339a27aa72c62 | null | fourier_short | cusum050 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 257339a27aa72c62 | null | fourier_short | ewma005 | 0.05 | 0.045 | 0.045 |  |  |
| 257339a27aa72c62 | null | fourier_short | ewma005 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 257339a27aa72c62 | null | fourier_short | ewma020 | 0.05 | 0.044667 | 0.044667 |  |  |
| 257339a27aa72c62 | null | fourier_short | ewma020 | 0.005 | 0.005 | 0.005 |  |  |
| 257339a27aa72c62 | null | fourier_short | mean24 | 0.05 | 0.048 | 0.048 |  |  |
| 257339a27aa72c62 | null | fourier_short | mean24 | 0.005 | 0.004 | 0.004 |  |  |
| 257339a27aa72c62 | null | fourier_short | mean168 | 0.05 | 0.048 | 0.048 |  |  |
| 257339a27aa72c62 | null | fourier_short | mean168 | 0.005 | 0.004 | 0.004 |  |  |
| 257339a27aa72c62 | null | fourier_short | mean672 | 0.05 | 0.04 | 0.04 |  |  |
| 257339a27aa72c62 | null | fourier_short | mean672 | 0.005 | 0.006 | 0.006 |  |  |
| 257339a27aa72c62 | null | fourier_short | scan_multiscale | 0.05 | 0.044 | 0.044 |  |  |
| 257339a27aa72c62 | null | fourier_short | scan_multiscale | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 257339a27aa72c62 | null | fourier_short | mosum24 | 0.05 | 0.049 | 0.049 |  |  |
| 257339a27aa72c62 | null | fourier_short | mosum24 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 257339a27aa72c62 | null | fourier_short | mosum168 | 0.05 | 0.052667 | 0.052667 |  |  |
| 257339a27aa72c62 | null | fourier_short | mosum168 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 257339a27aa72c62 | null | fourier_short | ph_running | 0.05 | 0.047667 | 0.047667 |  |  |
| 257339a27aa72c62 | null | fourier_short | ph_running | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 257339a27aa72c62 | null | fourier_short | clipped_cusum | 0.05 | 0.041667 | 0.041667 |  |  |
| 257339a27aa72c62 | null | fourier_short | clipped_cusum | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 257339a27aa72c62 | null | fourier_covered | cusum025 | 0.05 | 0.046333 | 0.046333 |  |  |
| 257339a27aa72c62 | null | fourier_covered | cusum025 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 257339a27aa72c62 | null | fourier_covered | cusum050 | 0.05 | 0.047 | 0.047 |  |  |
| 257339a27aa72c62 | null | fourier_covered | cusum050 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 257339a27aa72c62 | null | fourier_covered | ewma005 | 0.05 | 0.049 | 0.049 |  |  |
| 257339a27aa72c62 | null | fourier_covered | ewma005 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 257339a27aa72c62 | null | fourier_covered | ewma020 | 0.05 | 0.045333 | 0.045333 |  |  |
| 257339a27aa72c62 | null | fourier_covered | ewma020 | 0.005 | 0.006 | 0.006 |  |  |
| 257339a27aa72c62 | null | fourier_covered | mean24 | 0.05 | 0.047 | 0.047 |  |  |
| 257339a27aa72c62 | null | fourier_covered | mean24 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 257339a27aa72c62 | null | fourier_covered | mean168 | 0.05 | 0.048333 | 0.048333 |  |  |
| 257339a27aa72c62 | null | fourier_covered | mean168 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 257339a27aa72c62 | null | fourier_covered | mean672 | 0.05 | 0.042667 | 0.042667 |  |  |
| 257339a27aa72c62 | null | fourier_covered | mean672 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 257339a27aa72c62 | null | fourier_covered | scan_multiscale | 0.05 | 0.043 | 0.043 |  |  |
| 257339a27aa72c62 | null | fourier_covered | scan_multiscale | 0.005 | 0.004 | 0.004 |  |  |
| 257339a27aa72c62 | null | fourier_covered | mosum24 | 0.05 | 0.049 | 0.049 |  |  |
| 257339a27aa72c62 | null | fourier_covered | mosum24 | 0.005 | 0.007 | 0.007 |  |  |
| 257339a27aa72c62 | null | fourier_covered | mosum168 | 0.05 | 0.054667 | 0.054667 |  |  |
| 257339a27aa72c62 | null | fourier_covered | mosum168 | 0.005 | 0.005 | 0.005 |  |  |
| 257339a27aa72c62 | null | fourier_covered | ph_running | 0.05 | 0.048 | 0.048 |  |  |
| 257339a27aa72c62 | null | fourier_covered | ph_running | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 257339a27aa72c62 | null | fourier_covered | clipped_cusum | 0.05 | 0.044667 | 0.044667 |  |  |
| 257339a27aa72c62 | null | fourier_covered | clipped_cusum | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 257339a27aa72c62 | null | context | cusum025 | 0.05 | 0.044 | 0.044 |  |  |
| 257339a27aa72c62 | null | context | cusum025 | 0.005 | 0.003 | 0.003 |  |  |
| 257339a27aa72c62 | null | context | cusum050 | 0.05 | 0.049 | 0.049 |  |  |
| 257339a27aa72c62 | null | context | cusum050 | 0.005 | 0.003 | 0.003 |  |  |
| 257339a27aa72c62 | null | context | ewma005 | 0.05 | 0.044667 | 0.044667 |  |  |
| 257339a27aa72c62 | null | context | ewma005 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 257339a27aa72c62 | null | context | ewma020 | 0.05 | 0.042333 | 0.042333 |  |  |
| 257339a27aa72c62 | null | context | ewma020 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 257339a27aa72c62 | null | context | mean24 | 0.05 | 0.050667 | 0.050667 |  |  |
| 257339a27aa72c62 | null | context | mean24 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 257339a27aa72c62 | null | context | mean168 | 0.05 | 0.048667 | 0.048667 |  |  |
| 257339a27aa72c62 | null | context | mean168 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 257339a27aa72c62 | null | context | mean672 | 0.05 | 0.042667 | 0.042667 |  |  |
| 257339a27aa72c62 | null | context | mean672 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 257339a27aa72c62 | null | context | scan_multiscale | 0.05 | 0.047333 | 0.047333 |  |  |
| 257339a27aa72c62 | null | context | scan_multiscale | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 257339a27aa72c62 | null | context | mosum24 | 0.05 | 0.049333 | 0.049333 |  |  |
| 257339a27aa72c62 | null | context | mosum24 | 0.005 | 0.007 | 0.007 |  |  |
| 257339a27aa72c62 | null | context | mosum168 | 0.05 | 0.05 | 0.05 |  |  |
| 257339a27aa72c62 | null | context | mosum168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 257339a27aa72c62 | null | context | ph_running | 0.05 | 0.049667 | 0.049667 |  |  |
| 257339a27aa72c62 | null | context | ph_running | 0.005 | 0.005 | 0.005 |  |  |
| 257339a27aa72c62 | null | context | clipped_cusum | 0.05 | 0.047 | 0.047 |  |  |
| 257339a27aa72c62 | null | context | clipped_cusum | 0.005 | 0.003 | 0.003 |  |  |
| 257339a27aa72c62 | null | oracle_profile | cusum025 | 0.05 | 0.042 | 0.042 |  |  |
| 257339a27aa72c62 | null | oracle_profile | cusum025 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 257339a27aa72c62 | null | oracle_profile | cusum050 | 0.05 | 0.048 | 0.048 |  |  |
| 257339a27aa72c62 | null | oracle_profile | cusum050 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 257339a27aa72c62 | null | oracle_profile | ewma005 | 0.05 | 0.043667 | 0.043667 |  |  |
| 257339a27aa72c62 | null | oracle_profile | ewma005 | 0.005 | 0.003 | 0.003 |  |  |
| 257339a27aa72c62 | null | oracle_profile | ewma020 | 0.05 | 0.043 | 0.043 |  |  |
| 257339a27aa72c62 | null | oracle_profile | ewma020 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 257339a27aa72c62 | null | oracle_profile | mean24 | 0.05 | 0.046333 | 0.046333 |  |  |
| 257339a27aa72c62 | null | oracle_profile | mean24 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 257339a27aa72c62 | null | oracle_profile | mean168 | 0.05 | 0.049 | 0.049 |  |  |
| 257339a27aa72c62 | null | oracle_profile | mean168 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 257339a27aa72c62 | null | oracle_profile | mean672 | 0.05 | 0.042333 | 0.042333 |  |  |
| 257339a27aa72c62 | null | oracle_profile | mean672 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 257339a27aa72c62 | null | oracle_profile | scan_multiscale | 0.05 | 0.046 | 0.046 |  |  |
| 257339a27aa72c62 | null | oracle_profile | scan_multiscale | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 257339a27aa72c62 | null | oracle_profile | mosum24 | 0.05 | 0.048333 | 0.048333 |  |  |
| 257339a27aa72c62 | null | oracle_profile | mosum24 | 0.005 | 0.0083333 | 0.0083333 |  |  |
| 257339a27aa72c62 | null | oracle_profile | mosum168 | 0.05 | 0.05 | 0.05 |  |  |
| 257339a27aa72c62 | null | oracle_profile | mosum168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 257339a27aa72c62 | null | oracle_profile | ph_running | 0.05 | 0.049667 | 0.049667 |  |  |
| 257339a27aa72c62 | null | oracle_profile | ph_running | 0.005 | 0.005 | 0.005 |  |  |
| 257339a27aa72c62 | null | oracle_profile | clipped_cusum | 0.05 | 0.044 | 0.044 |  |  |
| 257339a27aa72c62 | null | oracle_profile | clipped_cusum | 0.005 | 0.003 | 0.003 |  |  |
| 257339a27aa72c62 | step_mid | raw | cusum025 | 0.05 | 0 | 1 | 0.98875 | 86.0 |
| 257339a27aa72c62 | step_mid | raw | cusum025 | 0.005 | 0 | 1 | 1.0 | 112.0 |
| 257339a27aa72c62 | step_mid | raw | cusum050 | 0.05 | 0 | 1 | 0.99 | 88.0 |
| 257339a27aa72c62 | step_mid | raw | cusum050 | 0.005 | 0 | 0.99875 | 0.9975 | 118.5 |
| 257339a27aa72c62 | step_mid | raw | ewma005 | 0.05 | 0 | 0.9975 | 0.98375 | 99.0 |
| 257339a27aa72c62 | step_mid | raw | ewma005 | 0.005 | 0 | 0.86125 | 0.85875 | 180.0 |
| 257339a27aa72c62 | step_mid | raw | ewma020 | 0.05 | 0 | 0.62125 | 0.6075 | 237.5 |
| 257339a27aa72c62 | step_mid | raw | ewma020 | 0.005 | 0 | 0.12125 | 0.11625 | 289.0 |
| 257339a27aa72c62 | step_mid | raw | mean24 | 0.05 | 0 | 0.9825 | 0.96625 | 124.0 |
| 257339a27aa72c62 | step_mid | raw | mean24 | 0.005 | 0 | 0.655 | 0.6525 | 203.5 |
| 257339a27aa72c62 | step_mid | raw | mean168 | 0.05 | 0 | 1 | 0.98875 | 67.0 |
| 257339a27aa72c62 | step_mid | raw | mean168 | 0.005 | 0 | 1 | 0.99875 | 88.0 |
| 257339a27aa72c62 | step_mid | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | step_mid | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | step_mid | raw | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 91.0 |
| 257339a27aa72c62 | step_mid | raw | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 119.0 |
| 257339a27aa72c62 | step_mid | raw | mosum24 | 0.05 | 0 | 0.0925 | 0.0875 | 23.0 |
| 257339a27aa72c62 | step_mid | raw | mosum24 | 0.005 | 0 | 0.02 | 0.01875 | 24.0 |
| 257339a27aa72c62 | step_mid | raw | mosum168 | 0.05 | 0 | 0.99625 | 0.99625 | 155.0 |
| 257339a27aa72c62 | step_mid | raw | mosum168 | 0.005 | 0 | 0.96875 | 0.96875 | 155.0 |
| 257339a27aa72c62 | step_mid | raw | ph_running | 0.05 | 0 | 0.96375 | 0.96375 | 176.0 |
| 257339a27aa72c62 | step_mid | raw | ph_running | 0.005 | 0 | 0.78375 | 0.78375 | 257.0 |
| 257339a27aa72c62 | step_mid | raw | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 86.0 |
| 257339a27aa72c62 | step_mid | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 110.0 |
| 257339a27aa72c62 | step_mid | hour | cusum025 | 0.05 | 0 | 1 | 0.9875 | 86.0 |
| 257339a27aa72c62 | step_mid | hour | cusum025 | 0.005 | 0 | 1 | 1.0 | 111.5 |
| 257339a27aa72c62 | step_mid | hour | cusum050 | 0.05 | 0 | 1 | 0.99125 | 88.0 |
| 257339a27aa72c62 | step_mid | hour | cusum050 | 0.005 | 0 | 0.99875 | 0.9975 | 119.0 |
| 257339a27aa72c62 | step_mid | hour | ewma005 | 0.05 | 0 | 0.99875 | 0.98625 | 99.0 |
| 257339a27aa72c62 | step_mid | hour | ewma005 | 0.005 | 0 | 0.8575 | 0.855 | 179.5 |
| 257339a27aa72c62 | step_mid | hour | ewma020 | 0.05 | 0 | 0.61875 | 0.605 | 239.5 |
| 257339a27aa72c62 | step_mid | hour | ewma020 | 0.005 | 0 | 0.10625 | 0.1025 | 289.5 |
| 257339a27aa72c62 | step_mid | hour | mean24 | 0.05 | 0 | 0.9825 | 0.96625 | 124.0 |
| 257339a27aa72c62 | step_mid | hour | mean24 | 0.005 | 0 | 0.65375 | 0.65125 | 203.0 |
| 257339a27aa72c62 | step_mid | hour | mean168 | 0.05 | 0 | 1 | 0.98875 | 67.0 |
| 257339a27aa72c62 | step_mid | hour | mean168 | 0.005 | 0 | 1 | 0.99875 | 88.0 |
| 257339a27aa72c62 | step_mid | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | step_mid | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | step_mid | hour | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 91.0 |
| 257339a27aa72c62 | step_mid | hour | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 119.0 |
| 257339a27aa72c62 | step_mid | hour | mosum24 | 0.05 | 0 | 0.0925 | 0.0875 | 23.0 |
| 257339a27aa72c62 | step_mid | hour | mosum24 | 0.005 | 0 | 0.02 | 0.01875 | 24.0 |
| 257339a27aa72c62 | step_mid | hour | mosum168 | 0.05 | 0 | 0.99625 | 0.99625 | 155.0 |
| 257339a27aa72c62 | step_mid | hour | mosum168 | 0.005 | 0 | 0.96875 | 0.96875 | 155.0 |
| 257339a27aa72c62 | step_mid | hour | ph_running | 0.05 | 0 | 0.96375 | 0.96375 | 176.0 |
| 257339a27aa72c62 | step_mid | hour | ph_running | 0.005 | 0 | 0.7825 | 0.7825 | 257.0 |
| 257339a27aa72c62 | step_mid | hour | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 86.0 |
| 257339a27aa72c62 | step_mid | hour | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 110.0 |
| 257339a27aa72c62 | step_mid | fourier_short | cusum025 | 0.05 | 0 | 1 | 0.9875 | 44.0 |
| 257339a27aa72c62 | step_mid | fourier_short | cusum025 | 0.005 | 0 | 1 | 0.9975 | 62.0 |
| 257339a27aa72c62 | step_mid | fourier_short | cusum050 | 0.05 | 0 | 1 | 0.985 | 61.0 |
| 257339a27aa72c62 | step_mid | fourier_short | cusum050 | 0.005 | 0 | 0.99875 | 0.9975 | 93.0 |
| 257339a27aa72c62 | step_mid | fourier_short | ewma005 | 0.05 | 0 | 1 | 0.98375 | 54.0 |
| 257339a27aa72c62 | step_mid | fourier_short | ewma005 | 0.005 | 0 | 0.98 | 0.9775 | 122.0 |
| 257339a27aa72c62 | step_mid | fourier_short | ewma020 | 0.05 | 0 | 0.6925 | 0.6775 | 210.0 |
| 257339a27aa72c62 | step_mid | fourier_short | ewma020 | 0.005 | 0 | 0.15125 | 0.15 | 256.5 |
| 257339a27aa72c62 | step_mid | fourier_short | mean24 | 0.05 | 0 | 0.99875 | 0.98125 | 61.0 |
| 257339a27aa72c62 | step_mid | fourier_short | mean24 | 0.005 | 0 | 0.8525 | 0.84875 | 160.0 |
| 257339a27aa72c62 | step_mid | fourier_short | mean168 | 0.05 | 0 | 1 | 0.99 | 67.0 |
| 257339a27aa72c62 | step_mid | fourier_short | mean168 | 0.005 | 0 | 1 | 1.0 | 88.0 |
| 257339a27aa72c62 | step_mid | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | step_mid | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | step_mid | fourier_short | scan_multiscale | 0.05 | 0 | 1 | 0.98875 | 53.0 |
| 257339a27aa72c62 | step_mid | fourier_short | scan_multiscale | 0.005 | 0 | 1 | 0.9975 | 73.0 |
| 257339a27aa72c62 | step_mid | fourier_short | mosum24 | 0.05 | 0 | 0.175 | 0.1675 | 22.0 |
| 257339a27aa72c62 | step_mid | fourier_short | mosum24 | 0.005 | 0 | 0.0475 | 0.045 | 23.0 |
| 257339a27aa72c62 | step_mid | fourier_short | mosum168 | 0.05 | 0 | 0.99625 | 0.99625 | 155.0 |
| 257339a27aa72c62 | step_mid | fourier_short | mosum168 | 0.005 | 0 | 0.97 | 0.97 | 155.0 |
| 257339a27aa72c62 | step_mid | fourier_short | ph_running | 0.05 | 0 | 1 | 1.0 | 73.0 |
| 257339a27aa72c62 | step_mid | fourier_short | ph_running | 0.005 | 0 | 1 | 1.0 | 124.0 |
| 257339a27aa72c62 | step_mid | fourier_short | clipped_cusum | 0.05 | 0 | 1 | 0.99 | 43.0 |
| 257339a27aa72c62 | step_mid | fourier_short | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 61.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 1 | 0.98875 | 45.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | cusum025 | 0.005 | 0 | 1 | 0.9975 | 65.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | cusum050 | 0.05 | 0 | 1 | 0.98375 | 63.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | cusum050 | 0.005 | 0 | 1 | 1.0 | 95.5 |
| 257339a27aa72c62 | step_mid | fourier_covered | ewma005 | 0.05 | 0 | 1 | 0.98375 | 53.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | ewma005 | 0.005 | 0 | 0.9775 | 0.97625 | 125.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | ewma020 | 0.05 | 0 | 0.675 | 0.66 | 213.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | ewma020 | 0.005 | 0 | 0.155 | 0.15375 | 252.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | mean24 | 0.05 | 0 | 0.99875 | 0.985 | 62.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | mean24 | 0.005 | 0 | 0.8475 | 0.84375 | 166.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | mean168 | 0.05 | 0 | 1 | 0.99 | 69.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | mean168 | 0.005 | 0 | 1 | 1.0 | 91.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 55.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 74.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | mosum24 | 0.05 | 0 | 0.18375 | 0.17625 | 22.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | mosum24 | 0.005 | 0 | 0.0425 | 0.04 | 22.5 |
| 257339a27aa72c62 | step_mid | fourier_covered | mosum168 | 0.05 | 0 | 0.995 | 0.995 | 155.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | mosum168 | 0.005 | 0 | 0.96375 | 0.96375 | 155.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | ph_running | 0.05 | 0 | 1 | 1.0 | 78.5 |
| 257339a27aa72c62 | step_mid | fourier_covered | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 131.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 43.0 |
| 257339a27aa72c62 | step_mid | fourier_covered | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 65.0 |
| 257339a27aa72c62 | step_mid | context | cusum025 | 0.05 | 0 | 1 | 0.98625 | 44.0 |
| 257339a27aa72c62 | step_mid | context | cusum025 | 0.005 | 0 | 1 | 0.9975 | 63.0 |
| 257339a27aa72c62 | step_mid | context | cusum050 | 0.05 | 0 | 1 | 0.98375 | 62.0 |
| 257339a27aa72c62 | step_mid | context | cusum050 | 0.005 | 0 | 1 | 1.0 | 95.0 |
| 257339a27aa72c62 | step_mid | context | ewma005 | 0.05 | 0 | 1 | 0.97875 | 52.0 |
| 257339a27aa72c62 | step_mid | context | ewma005 | 0.005 | 0 | 0.99 | 0.98625 | 112.0 |
| 257339a27aa72c62 | step_mid | context | ewma020 | 0.05 | 0 | 0.66125 | 0.6475 | 219.5 |
| 257339a27aa72c62 | step_mid | context | ewma020 | 0.005 | 0 | 0.14375 | 0.14375 | 274.0 |
| 257339a27aa72c62 | step_mid | context | mean24 | 0.05 | 0 | 1 | 0.97875 | 60.0 |
| 257339a27aa72c62 | step_mid | context | mean24 | 0.005 | 0 | 0.8275 | 0.82375 | 171.0 |
| 257339a27aa72c62 | step_mid | context | mean168 | 0.05 | 0 | 1 | 0.98875 | 66.0 |
| 257339a27aa72c62 | step_mid | context | mean168 | 0.005 | 0 | 1 | 1.0 | 88.0 |
| 257339a27aa72c62 | step_mid | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | step_mid | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | step_mid | context | scan_multiscale | 0.05 | 0 | 1 | 0.98375 | 52.0 |
| 257339a27aa72c62 | step_mid | context | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 71.0 |
| 257339a27aa72c62 | step_mid | context | mosum24 | 0.05 | 0 | 0.18 | 0.17125 | 22.0 |
| 257339a27aa72c62 | step_mid | context | mosum24 | 0.005 | 0 | 0.04625 | 0.04375 | 22.0 |
| 257339a27aa72c62 | step_mid | context | mosum168 | 0.05 | 0 | 0.9975 | 0.9975 | 155.0 |
| 257339a27aa72c62 | step_mid | context | mosum168 | 0.005 | 0 | 0.97125 | 0.97125 | 155.0 |
| 257339a27aa72c62 | step_mid | context | ph_running | 0.05 | 0 | 1 | 1.0 | 72.0 |
| 257339a27aa72c62 | step_mid | context | ph_running | 0.005 | 0 | 1 | 1.0 | 112.0 |
| 257339a27aa72c62 | step_mid | context | clipped_cusum | 0.05 | 0 | 1 | 0.98625 | 42.0 |
| 257339a27aa72c62 | step_mid | context | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 61.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.98875 | 44.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | cusum025 | 0.005 | 0 | 1 | 0.9975 | 64.5 |
| 257339a27aa72c62 | step_mid | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.9825 | 62.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | cusum050 | 0.005 | 0 | 1 | 1.0 | 96.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.97875 | 52.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | ewma005 | 0.005 | 0 | 0.99125 | 0.98875 | 108.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | ewma020 | 0.05 | 0 | 0.6675 | 0.65375 | 217.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | ewma020 | 0.005 | 0 | 0.15 | 0.15 | 259.5 |
| 257339a27aa72c62 | step_mid | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.98125 | 59.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | mean24 | 0.005 | 0 | 0.83625 | 0.8325 | 164.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.98875 | 66.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 88.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.98375 | 51.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 0.99625 | 71.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | mosum24 | 0.05 | 0 | 0.18 | 0.17125 | 22.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | mosum24 | 0.005 | 0 | 0.045 | 0.0425 | 22.5 |
| 257339a27aa72c62 | step_mid | oracle_profile | mosum168 | 0.05 | 0 | 0.9975 | 0.9975 | 155.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | mosum168 | 0.005 | 0 | 0.9725 | 0.9725 | 155.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 72.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 113.5 |
| 257339a27aa72c62 | step_mid | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.98625 | 42.0 |
| 257339a27aa72c62 | step_mid | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 62.0 |
| 124ba5a1fdb52791 | null | raw | cusum025 | 0.05 | 0.053 | 0.053 |  |  |
| 124ba5a1fdb52791 | null | raw | cusum025 | 0.005 | 0.005 | 0.005 |  |  |
| 124ba5a1fdb52791 | null | raw | cusum050 | 0.05 | 0.053333 | 0.053333 |  |  |
| 124ba5a1fdb52791 | null | raw | cusum050 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 124ba5a1fdb52791 | null | raw | ewma005 | 0.05 | 0.045 | 0.045 |  |  |
| 124ba5a1fdb52791 | null | raw | ewma005 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 124ba5a1fdb52791 | null | raw | ewma020 | 0.05 | 0.046333 | 0.046333 |  |  |
| 124ba5a1fdb52791 | null | raw | ewma020 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 124ba5a1fdb52791 | null | raw | mean24 | 0.05 | 0.042333 | 0.042333 |  |  |
| 124ba5a1fdb52791 | null | raw | mean24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 124ba5a1fdb52791 | null | raw | mean168 | 0.05 | 0.055667 | 0.055667 |  |  |
| 124ba5a1fdb52791 | null | raw | mean168 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 124ba5a1fdb52791 | null | raw | mean672 | 0.05 | 0.051667 | 0.051667 |  |  |
| 124ba5a1fdb52791 | null | raw | mean672 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 124ba5a1fdb52791 | null | raw | scan_multiscale | 0.05 | 0.046333 | 0.046333 |  |  |
| 124ba5a1fdb52791 | null | raw | scan_multiscale | 0.005 | 0.004 | 0.004 |  |  |
| 124ba5a1fdb52791 | null | raw | mosum24 | 0.05 | 0.051333 | 0.051333 |  |  |
| 124ba5a1fdb52791 | null | raw | mosum24 | 0.005 | 0.006 | 0.006 |  |  |
| 124ba5a1fdb52791 | null | raw | mosum168 | 0.05 | 0.05 | 0.05 |  |  |
| 124ba5a1fdb52791 | null | raw | mosum168 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 124ba5a1fdb52791 | null | raw | ph_running | 0.05 | 0.049333 | 0.049333 |  |  |
| 124ba5a1fdb52791 | null | raw | ph_running | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 124ba5a1fdb52791 | null | raw | clipped_cusum | 0.05 | 0.051667 | 0.051667 |  |  |
| 124ba5a1fdb52791 | null | raw | clipped_cusum | 0.005 | 0.005 | 0.005 |  |  |
| 124ba5a1fdb52791 | null | hour | cusum025 | 0.05 | 0.053 | 0.053 |  |  |
| 124ba5a1fdb52791 | null | hour | cusum025 | 0.005 | 0.005 | 0.005 |  |  |
| 124ba5a1fdb52791 | null | hour | cusum050 | 0.05 | 0.054333 | 0.054333 |  |  |
| 124ba5a1fdb52791 | null | hour | cusum050 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 124ba5a1fdb52791 | null | hour | ewma005 | 0.05 | 0.042333 | 0.042333 |  |  |
| 124ba5a1fdb52791 | null | hour | ewma005 | 0.005 | 0.004 | 0.004 |  |  |
| 124ba5a1fdb52791 | null | hour | ewma020 | 0.05 | 0.047667 | 0.047667 |  |  |
| 124ba5a1fdb52791 | null | hour | ewma020 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 124ba5a1fdb52791 | null | hour | mean24 | 0.05 | 0.042667 | 0.042667 |  |  |
| 124ba5a1fdb52791 | null | hour | mean24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 124ba5a1fdb52791 | null | hour | mean168 | 0.05 | 0.055667 | 0.055667 |  |  |
| 124ba5a1fdb52791 | null | hour | mean168 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 124ba5a1fdb52791 | null | hour | mean672 | 0.05 | 0.051333 | 0.051333 |  |  |
| 124ba5a1fdb52791 | null | hour | mean672 | 0.005 | 0.007 | 0.007 |  |  |
| 124ba5a1fdb52791 | null | hour | scan_multiscale | 0.05 | 0.046333 | 0.046333 |  |  |
| 124ba5a1fdb52791 | null | hour | scan_multiscale | 0.005 | 0.004 | 0.004 |  |  |
| 124ba5a1fdb52791 | null | hour | mosum24 | 0.05 | 0.051333 | 0.051333 |  |  |
| 124ba5a1fdb52791 | null | hour | mosum24 | 0.005 | 0.006 | 0.006 |  |  |
| 124ba5a1fdb52791 | null | hour | mosum168 | 0.05 | 0.05 | 0.05 |  |  |
| 124ba5a1fdb52791 | null | hour | mosum168 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 124ba5a1fdb52791 | null | hour | ph_running | 0.05 | 0.05 | 0.05 |  |  |
| 124ba5a1fdb52791 | null | hour | ph_running | 0.005 | 0.004 | 0.004 |  |  |
| 124ba5a1fdb52791 | null | hour | clipped_cusum | 0.05 | 0.051 | 0.051 |  |  |
| 124ba5a1fdb52791 | null | hour | clipped_cusum | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | cusum025 | 0.05 | 0.054667 | 0.054667 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | cusum025 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | cusum050 | 0.05 | 0.057333 | 0.057333 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | cusum050 | 0.005 | 0.006 | 0.006 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | ewma005 | 0.05 | 0.047 | 0.047 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | ewma005 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | ewma020 | 0.05 | 0.054333 | 0.054333 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | ewma020 | 0.005 | 0.007 | 0.007 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | mean24 | 0.05 | 0.046 | 0.046 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | mean24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | mean168 | 0.05 | 0.055667 | 0.055667 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | mean168 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | mean672 | 0.05 | 0.051667 | 0.051667 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | mean672 | 0.005 | 0.007 | 0.007 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | scan_multiscale | 0.05 | 0.046333 | 0.046333 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | scan_multiscale | 0.005 | 0.004 | 0.004 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | mosum24 | 0.05 | 0.043333 | 0.043333 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | mosum24 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | mosum168 | 0.05 | 0.050333 | 0.050333 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | mosum168 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | ph_running | 0.05 | 0.050667 | 0.050667 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | ph_running | 0.005 | 0.004 | 0.004 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | clipped_cusum | 0.05 | 0.053333 | 0.053333 |  |  |
| 124ba5a1fdb52791 | null | fourier_short | clipped_cusum | 0.005 | 0.005 | 0.005 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | cusum025 | 0.05 | 0.054667 | 0.054667 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | cusum025 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | cusum050 | 0.05 | 0.057333 | 0.057333 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | cusum050 | 0.005 | 0.006 | 0.006 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | ewma005 | 0.05 | 0.047 | 0.047 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | ewma005 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | ewma020 | 0.05 | 0.054333 | 0.054333 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | ewma020 | 0.005 | 0.007 | 0.007 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | mean24 | 0.05 | 0.046 | 0.046 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | mean24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | mean168 | 0.05 | 0.055667 | 0.055667 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | mean168 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | mean672 | 0.05 | 0.051667 | 0.051667 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | mean672 | 0.005 | 0.007 | 0.007 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | scan_multiscale | 0.05 | 0.046333 | 0.046333 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | scan_multiscale | 0.005 | 0.004 | 0.004 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | mosum24 | 0.05 | 0.043333 | 0.043333 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | mosum24 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | mosum168 | 0.05 | 0.050333 | 0.050333 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | mosum168 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | ph_running | 0.05 | 0.050667 | 0.050667 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | ph_running | 0.005 | 0.004 | 0.004 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | clipped_cusum | 0.05 | 0.053333 | 0.053333 |  |  |
| 124ba5a1fdb52791 | null | fourier_covered | clipped_cusum | 0.005 | 0.005 | 0.005 |  |  |
| 124ba5a1fdb52791 | null | context | cusum025 | 0.05 | 0.049 | 0.049 |  |  |
| 124ba5a1fdb52791 | null | context | cusum025 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 124ba5a1fdb52791 | null | context | cusum050 | 0.05 | 0.051667 | 0.051667 |  |  |
| 124ba5a1fdb52791 | null | context | cusum050 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 124ba5a1fdb52791 | null | context | ewma005 | 0.05 | 0.05 | 0.05 |  |  |
| 124ba5a1fdb52791 | null | context | ewma005 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 124ba5a1fdb52791 | null | context | ewma020 | 0.05 | 0.052 | 0.052 |  |  |
| 124ba5a1fdb52791 | null | context | ewma020 | 0.005 | 0.0083333 | 0.0083333 |  |  |
| 124ba5a1fdb52791 | null | context | mean24 | 0.05 | 0.045667 | 0.045667 |  |  |
| 124ba5a1fdb52791 | null | context | mean24 | 0.005 | 0.006 | 0.006 |  |  |
| 124ba5a1fdb52791 | null | context | mean168 | 0.05 | 0.042667 | 0.042667 |  |  |
| 124ba5a1fdb52791 | null | context | mean168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 124ba5a1fdb52791 | null | context | mean672 | 0.05 | 0.055 | 0.055 |  |  |
| 124ba5a1fdb52791 | null | context | mean672 | 0.005 | 0.008 | 0.008 |  |  |
| 124ba5a1fdb52791 | null | context | scan_multiscale | 0.05 | 0.046333 | 0.046333 |  |  |
| 124ba5a1fdb52791 | null | context | scan_multiscale | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 124ba5a1fdb52791 | null | context | mosum24 | 0.05 | 0.045667 | 0.045667 |  |  |
| 124ba5a1fdb52791 | null | context | mosum24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 124ba5a1fdb52791 | null | context | mosum168 | 0.05 | 0.037 | 0.037 |  |  |
| 124ba5a1fdb52791 | null | context | mosum168 | 0.005 | 0.0013333 | 0.0013333 |  |  |
| 124ba5a1fdb52791 | null | context | ph_running | 0.05 | 0.042667 | 0.042667 |  |  |
| 124ba5a1fdb52791 | null | context | ph_running | 0.005 | 0.006 | 0.006 |  |  |
| 124ba5a1fdb52791 | null | context | clipped_cusum | 0.05 | 0.046 | 0.046 |  |  |
| 124ba5a1fdb52791 | null | context | clipped_cusum | 0.005 | 0.004 | 0.004 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | cusum025 | 0.05 | 0.052333 | 0.052333 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | cusum025 | 0.005 | 0.005 | 0.005 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | cusum050 | 0.05 | 0.053333 | 0.053333 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | cusum050 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | ewma005 | 0.05 | 0.051333 | 0.051333 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | ewma005 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | ewma020 | 0.05 | 0.053 | 0.053 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | ewma020 | 0.005 | 0.008 | 0.008 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | mean24 | 0.05 | 0.042333 | 0.042333 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | mean24 | 0.005 | 0.0083333 | 0.0083333 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | mean168 | 0.05 | 0.041 | 0.041 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | mean168 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | mean672 | 0.05 | 0.052667 | 0.052667 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | mean672 | 0.005 | 0.008 | 0.008 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | scan_multiscale | 0.05 | 0.047667 | 0.047667 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | scan_multiscale | 0.005 | 0.0083333 | 0.0083333 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | mosum24 | 0.05 | 0.045333 | 0.045333 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | mosum24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | mosum168 | 0.05 | 0.040667 | 0.040667 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | mosum168 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | ph_running | 0.05 | 0.042667 | 0.042667 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | ph_running | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | clipped_cusum | 0.05 | 0.051333 | 0.051333 |  |  |
| 124ba5a1fdb52791 | null | oracle_profile | clipped_cusum | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 124ba5a1fdb52791 | step_mid | raw | cusum025 | 0.05 | 0 | 0.94375 | 0.94375 | 243.0 |
| 124ba5a1fdb52791 | step_mid | raw | cusum025 | 0.005 | 0 | 0.89875 | 0.89875 | 265.0 |
| 124ba5a1fdb52791 | step_mid | raw | cusum050 | 0.05 | 0 | 0.9525 | 0.9475 | 231.0 |
| 124ba5a1fdb52791 | step_mid | raw | cusum050 | 0.005 | 0 | 0.89375 | 0.89375 | 254.0 |
| 124ba5a1fdb52791 | step_mid | raw | ewma005 | 0.05 | 0 | 0.9125 | 0.89625 | 238.0 |
| 124ba5a1fdb52791 | step_mid | raw | ewma005 | 0.005 | 0 | 0.595 | 0.595 | 267.0 |
| 124ba5a1fdb52791 | step_mid | raw | ewma020 | 0.05 | 0 | 0.52 | 0.50375 | 245.0 |
| 124ba5a1fdb52791 | step_mid | raw | ewma020 | 0.005 | 0 | 0.15 | 0.15 | 229.0 |
| 124ba5a1fdb52791 | step_mid | raw | mean24 | 0.05 | 0 | 0.86875 | 0.8525 | 238.5 |
| 124ba5a1fdb52791 | step_mid | raw | mean24 | 0.005 | 0 | 0.47375 | 0.4725 | 267.0 |
| 124ba5a1fdb52791 | step_mid | raw | mean168 | 0.05 | 0 | 0.92875 | 0.91625 | 237.0 |
| 124ba5a1fdb52791 | step_mid | raw | mean168 | 0.005 | 0 | 0.86125 | 0.86125 | 263.0 |
| 124ba5a1fdb52791 | step_mid | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | step_mid | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | step_mid | raw | scan_multiscale | 0.05 | 0 | 0.945 | 0.94 | 232.0 |
| 124ba5a1fdb52791 | step_mid | raw | scan_multiscale | 0.005 | 0 | 0.90125 | 0.90125 | 249.0 |
| 124ba5a1fdb52791 | step_mid | raw | mosum24 | 0.05 | 0 | 0.13 | 0.1225 | 23.5 |
| 124ba5a1fdb52791 | step_mid | raw | mosum24 | 0.005 | 0 | 0.02625 | 0.025 | 22.0 |
| 124ba5a1fdb52791 | step_mid | raw | mosum168 | 0.05 | 0 | 0.33375 | 0.33375 | 155.0 |
| 124ba5a1fdb52791 | step_mid | raw | mosum168 | 0.005 | 0 | 0.2525 | 0.2525 | 155.0 |
| 124ba5a1fdb52791 | step_mid | raw | ph_running | 0.05 | 0 | 0.39 | 0.39 | 319.0 |
| 124ba5a1fdb52791 | step_mid | raw | ph_running | 0.005 | 0 | 0.3275 | 0.3275 | 342.5 |
| 124ba5a1fdb52791 | step_mid | raw | clipped_cusum | 0.05 | 0 | 0.945 | 0.945 | 243.0 |
| 124ba5a1fdb52791 | step_mid | raw | clipped_cusum | 0.005 | 0 | 0.89875 | 0.89875 | 262.0 |
| 124ba5a1fdb52791 | step_mid | hour | cusum025 | 0.05 | 0 | 0.94375 | 0.94375 | 243.0 |
| 124ba5a1fdb52791 | step_mid | hour | cusum025 | 0.005 | 0 | 0.89875 | 0.89875 | 265.0 |
| 124ba5a1fdb52791 | step_mid | hour | cusum050 | 0.05 | 0 | 0.95375 | 0.94875 | 231.0 |
| 124ba5a1fdb52791 | step_mid | hour | cusum050 | 0.005 | 0 | 0.895 | 0.895 | 254.0 |
| 124ba5a1fdb52791 | step_mid | hour | ewma005 | 0.05 | 0 | 0.9075 | 0.89125 | 238.0 |
| 124ba5a1fdb52791 | step_mid | hour | ewma005 | 0.005 | 0 | 0.59875 | 0.59875 | 266.0 |
| 124ba5a1fdb52791 | step_mid | hour | ewma020 | 0.05 | 0 | 0.53 | 0.515 | 242.0 |
| 124ba5a1fdb52791 | step_mid | hour | ewma020 | 0.005 | 0 | 0.13875 | 0.13875 | 215.0 |
| 124ba5a1fdb52791 | step_mid | hour | mean24 | 0.05 | 0 | 0.87 | 0.85375 | 237.0 |
| 124ba5a1fdb52791 | step_mid | hour | mean24 | 0.005 | 0 | 0.47125 | 0.47 | 262.5 |
| 124ba5a1fdb52791 | step_mid | hour | mean168 | 0.05 | 0 | 0.92875 | 0.91625 | 237.0 |
| 124ba5a1fdb52791 | step_mid | hour | mean168 | 0.005 | 0 | 0.86125 | 0.86125 | 263.0 |
| 124ba5a1fdb52791 | step_mid | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | step_mid | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | step_mid | hour | scan_multiscale | 0.05 | 0 | 0.945 | 0.94 | 232.5 |
| 124ba5a1fdb52791 | step_mid | hour | scan_multiscale | 0.005 | 0 | 0.90125 | 0.90125 | 250.0 |
| 124ba5a1fdb52791 | step_mid | hour | mosum24 | 0.05 | 0 | 0.13125 | 0.12375 | 23.0 |
| 124ba5a1fdb52791 | step_mid | hour | mosum24 | 0.005 | 0 | 0.02625 | 0.025 | 22.0 |
| 124ba5a1fdb52791 | step_mid | hour | mosum168 | 0.05 | 0 | 0.33625 | 0.33625 | 155.0 |
| 124ba5a1fdb52791 | step_mid | hour | mosum168 | 0.005 | 0 | 0.2525 | 0.2525 | 155.0 |
| 124ba5a1fdb52791 | step_mid | hour | ph_running | 0.05 | 0 | 0.39 | 0.39 | 319.0 |
| 124ba5a1fdb52791 | step_mid | hour | ph_running | 0.005 | 0 | 0.3275 | 0.3275 | 343.5 |
| 124ba5a1fdb52791 | step_mid | hour | clipped_cusum | 0.05 | 0 | 0.945 | 0.945 | 243.0 |
| 124ba5a1fdb52791 | step_mid | hour | clipped_cusum | 0.005 | 0 | 0.89875 | 0.89875 | 262.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | cusum025 | 0.05 | 0 | 0.9425 | 0.9425 | 245.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | cusum025 | 0.005 | 0 | 0.8975 | 0.8975 | 266.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | cusum050 | 0.05 | 0 | 0.95125 | 0.94625 | 231.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | cusum050 | 0.005 | 0 | 0.89375 | 0.89375 | 254.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | ewma005 | 0.05 | 0 | 0.9025 | 0.89 | 237.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | ewma005 | 0.005 | 0 | 0.555 | 0.555 | 271.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | ewma020 | 0.05 | 0 | 0.5325 | 0.51375 | 242.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | ewma020 | 0.005 | 0 | 0.1525 | 0.1525 | 229.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | mean24 | 0.05 | 0 | 0.8625 | 0.84625 | 242.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | mean24 | 0.005 | 0 | 0.4025 | 0.4025 | 254.5 |
| 124ba5a1fdb52791 | step_mid | fourier_short | mean168 | 0.05 | 0 | 0.92875 | 0.91625 | 237.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | mean168 | 0.005 | 0 | 0.8625 | 0.8625 | 263.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | scan_multiscale | 0.05 | 0 | 0.945 | 0.94 | 232.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | scan_multiscale | 0.005 | 0 | 0.9025 | 0.9025 | 250.5 |
| 124ba5a1fdb52791 | step_mid | fourier_short | mosum24 | 0.05 | 0 | 0.11875 | 0.10625 | 26.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | mosum24 | 0.005 | 0 | 0.03 | 0.02875 | 23.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | mosum168 | 0.05 | 0 | 0.33375 | 0.33375 | 155.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | mosum168 | 0.005 | 0 | 0.2525 | 0.2525 | 155.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | ph_running | 0.05 | 0 | 0.3925 | 0.3925 | 316.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | ph_running | 0.005 | 0 | 0.32875 | 0.32875 | 344.0 |
| 124ba5a1fdb52791 | step_mid | fourier_short | clipped_cusum | 0.05 | 0 | 0.945 | 0.945 | 244.5 |
| 124ba5a1fdb52791 | step_mid | fourier_short | clipped_cusum | 0.005 | 0 | 0.90125 | 0.90125 | 263.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 0.9425 | 0.9425 | 245.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | cusum025 | 0.005 | 0 | 0.8975 | 0.8975 | 266.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | cusum050 | 0.05 | 0 | 0.95125 | 0.94625 | 231.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | cusum050 | 0.005 | 0 | 0.89375 | 0.89375 | 254.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | ewma005 | 0.05 | 0 | 0.9025 | 0.89 | 237.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | ewma005 | 0.005 | 0 | 0.555 | 0.555 | 271.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | ewma020 | 0.05 | 0 | 0.5325 | 0.51375 | 242.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | ewma020 | 0.005 | 0 | 0.1525 | 0.1525 | 229.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | mean24 | 0.05 | 0 | 0.8625 | 0.84625 | 242.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | mean24 | 0.005 | 0 | 0.4025 | 0.4025 | 254.5 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | mean168 | 0.05 | 0 | 0.92875 | 0.91625 | 237.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | mean168 | 0.005 | 0 | 0.8625 | 0.8625 | 263.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | scan_multiscale | 0.05 | 0 | 0.945 | 0.94 | 232.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | scan_multiscale | 0.005 | 0 | 0.9025 | 0.9025 | 250.5 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | mosum24 | 0.05 | 0 | 0.11875 | 0.10625 | 26.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | mosum24 | 0.005 | 0 | 0.03 | 0.02875 | 23.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | mosum168 | 0.05 | 0 | 0.33375 | 0.33375 | 155.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | mosum168 | 0.005 | 0 | 0.2525 | 0.2525 | 155.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | ph_running | 0.05 | 0 | 0.3925 | 0.3925 | 316.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | ph_running | 0.005 | 0 | 0.32875 | 0.32875 | 344.0 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | clipped_cusum | 0.05 | 0 | 0.945 | 0.945 | 244.5 |
| 124ba5a1fdb52791 | step_mid | fourier_covered | clipped_cusum | 0.005 | 0 | 0.90125 | 0.90125 | 263.0 |
| 124ba5a1fdb52791 | step_mid | context | cusum025 | 0.05 | 0 | 1 | 0.9875 | 44.0 |
| 124ba5a1fdb52791 | step_mid | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 70.0 |
| 124ba5a1fdb52791 | step_mid | context | cusum050 | 0.05 | 0 | 1 | 0.995 | 62.0 |
| 124ba5a1fdb52791 | step_mid | context | cusum050 | 0.005 | 0 | 0.99875 | 0.9975 | 90.0 |
| 124ba5a1fdb52791 | step_mid | context | ewma005 | 0.05 | 0 | 1 | 0.98875 | 54.0 |
| 124ba5a1fdb52791 | step_mid | context | ewma005 | 0.005 | 0 | 0.98125 | 0.98 | 116.0 |
| 124ba5a1fdb52791 | step_mid | context | ewma020 | 0.05 | 0 | 0.6675 | 0.66 | 185.0 |
| 124ba5a1fdb52791 | step_mid | context | ewma020 | 0.005 | 0 | 0.2525 | 0.25125 | 254.0 |
| 124ba5a1fdb52791 | step_mid | context | mean24 | 0.05 | 0 | 0.99875 | 0.99 | 66.0 |
| 124ba5a1fdb52791 | step_mid | context | mean24 | 0.005 | 0 | 0.8325 | 0.83125 | 158.0 |
| 124ba5a1fdb52791 | step_mid | context | mean168 | 0.05 | 0 | 1 | 0.99375 | 71.0 |
| 124ba5a1fdb52791 | step_mid | context | mean168 | 0.005 | 0 | 1 | 1.0 | 94.0 |
| 124ba5a1fdb52791 | step_mid | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | step_mid | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | step_mid | context | scan_multiscale | 0.05 | 0 | 1 | 0.9925 | 54.0 |
| 124ba5a1fdb52791 | step_mid | context | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 73.0 |
| 124ba5a1fdb52791 | step_mid | context | mosum24 | 0.05 | 0 | 0.1475 | 0.1425 | 23.5 |
| 124ba5a1fdb52791 | step_mid | context | mosum24 | 0.005 | 0 | 0.0275 | 0.02625 | 21.0 |
| 124ba5a1fdb52791 | step_mid | context | mosum168 | 0.05 | 0 | 0.995 | 0.995 | 155.0 |
| 124ba5a1fdb52791 | step_mid | context | mosum168 | 0.005 | 0 | 0.9425 | 0.9425 | 155.0 |
| 124ba5a1fdb52791 | step_mid | context | ph_running | 0.05 | 0 | 1 | 1.0 | 82.0 |
| 124ba5a1fdb52791 | step_mid | context | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 129.0 |
| 124ba5a1fdb52791 | step_mid | context | clipped_cusum | 0.05 | 0 | 1 | 0.98625 | 43.0 |
| 124ba5a1fdb52791 | step_mid | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 65.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.98625 | 43.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | cusum025 | 0.005 | 0 | 1 | 0.99875 | 64.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.9925 | 61.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | cusum050 | 0.005 | 0 | 1 | 0.99875 | 86.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.9875 | 54.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | ewma005 | 0.005 | 0 | 0.9925 | 0.99 | 107.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | ewma020 | 0.05 | 0 | 0.67125 | 0.66375 | 188.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | ewma020 | 0.005 | 0 | 0.2575 | 0.25625 | 254.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | mean24 | 0.05 | 0 | 0.9975 | 0.99 | 66.5 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | mean24 | 0.005 | 0 | 0.87125 | 0.86875 | 156.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.99625 | 71.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 92.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.9925 | 53.5 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 0.9975 | 71.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | mosum24 | 0.05 | 0 | 0.14625 | 0.14125 | 24.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | mosum24 | 0.005 | 0 | 0.0275 | 0.02625 | 21.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | mosum168 | 0.05 | 0 | 0.995 | 0.995 | 155.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | mosum168 | 0.005 | 0 | 0.9625 | 0.9625 | 155.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 76.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 119.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.9875 | 42.0 |
| 124ba5a1fdb52791 | step_mid | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 62.0 |
| 124ba5a1fdb52791 | ramp | raw | cusum025 | 0.05 | 0 | 0.92125 | 0.92125 | 324.0 |
| 124ba5a1fdb52791 | ramp | raw | cusum025 | 0.005 | 0 | 0.8075 | 0.8075 | 360.0 |
| 124ba5a1fdb52791 | ramp | raw | cusum050 | 0.05 | 0 | 0.88625 | 0.87375 | 319.0 |
| 124ba5a1fdb52791 | ramp | raw | cusum050 | 0.005 | 0 | 0.77375 | 0.77375 | 360.0 |
| 124ba5a1fdb52791 | ramp | raw | ewma005 | 0.05 | 0 | 0.76875 | 0.74625 | 342.0 |
| 124ba5a1fdb52791 | ramp | raw | ewma005 | 0.005 | 0 | 0.58625 | 0.58625 | 400.0 |
| 124ba5a1fdb52791 | ramp | raw | ewma020 | 0.05 | 0 | 0.6125 | 0.595 | 400.0 |
| 124ba5a1fdb52791 | ramp | raw | ewma020 | 0.005 | 0 | 0.3275 | 0.3225 | 455.5 |
| 124ba5a1fdb52791 | ramp | raw | mean24 | 0.05 | 0 | 0.73125 | 0.70875 | 359.0 |
| 124ba5a1fdb52791 | ramp | raw | mean24 | 0.005 | 0 | 0.54375 | 0.54125 | 410.0 |
| 124ba5a1fdb52791 | ramp | raw | mean168 | 0.05 | 0 | 0.82875 | 0.81 | 330.5 |
| 124ba5a1fdb52791 | ramp | raw | mean168 | 0.005 | 0 | 0.69 | 0.68875 | 376.0 |
| 124ba5a1fdb52791 | ramp | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | ramp | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | ramp | raw | scan_multiscale | 0.05 | 0 | 0.9125 | 0.9 | 313.0 |
| 124ba5a1fdb52791 | ramp | raw | scan_multiscale | 0.005 | 0 | 0.82 | 0.82 | 346.0 |
| 124ba5a1fdb52791 | ramp | raw | mosum24 | 0.05 | 0 | 0.07 | 0.06125 | 321.0 |
| 124ba5a1fdb52791 | ramp | raw | mosum24 | 0.005 | 0 | 0.005 | 0.005 | 288.0 |
| 124ba5a1fdb52791 | ramp | raw | mosum168 | 0.05 | 0 | 0.59875 | 0.59875 | 329.0 |
| 124ba5a1fdb52791 | ramp | raw | mosum168 | 0.005 | 0 | 0.46125 | 0.46125 | 354.0 |
| 124ba5a1fdb52791 | ramp | raw | ph_running | 0.05 | 0 | 0.47125 | 0.47125 | 380.0 |
| 124ba5a1fdb52791 | ramp | raw | ph_running | 0.005 | 0 | 0.40875 | 0.40875 | 398.0 |
| 124ba5a1fdb52791 | ramp | raw | clipped_cusum | 0.05 | 0 | 0.92 | 0.92 | 322.0 |
| 124ba5a1fdb52791 | ramp | raw | clipped_cusum | 0.005 | 0 | 0.8125 | 0.8125 | 359.5 |
| 124ba5a1fdb52791 | ramp | hour | cusum025 | 0.05 | 0 | 0.92125 | 0.92125 | 324.0 |
| 124ba5a1fdb52791 | ramp | hour | cusum025 | 0.005 | 0 | 0.80875 | 0.80875 | 360.0 |
| 124ba5a1fdb52791 | ramp | hour | cusum050 | 0.05 | 0 | 0.88625 | 0.87375 | 319.0 |
| 124ba5a1fdb52791 | ramp | hour | cusum050 | 0.005 | 0 | 0.7725 | 0.7725 | 360.0 |
| 124ba5a1fdb52791 | ramp | hour | ewma005 | 0.05 | 0 | 0.7675 | 0.74375 | 344.0 |
| 124ba5a1fdb52791 | ramp | hour | ewma005 | 0.005 | 0 | 0.5925 | 0.5925 | 399.5 |
| 124ba5a1fdb52791 | ramp | hour | ewma020 | 0.05 | 0 | 0.605 | 0.5875 | 400.5 |
| 124ba5a1fdb52791 | ramp | hour | ewma020 | 0.005 | 0 | 0.3125 | 0.3075 | 457.5 |
| 124ba5a1fdb52791 | ramp | hour | mean24 | 0.05 | 0 | 0.735 | 0.71125 | 356.0 |
| 124ba5a1fdb52791 | ramp | hour | mean24 | 0.005 | 0 | 0.54375 | 0.54125 | 411.0 |
| 124ba5a1fdb52791 | ramp | hour | mean168 | 0.05 | 0 | 0.82875 | 0.81 | 331.0 |
| 124ba5a1fdb52791 | ramp | hour | mean168 | 0.005 | 0 | 0.69 | 0.68875 | 376.0 |
| 124ba5a1fdb52791 | ramp | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | ramp | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | ramp | hour | scan_multiscale | 0.05 | 0 | 0.91125 | 0.89875 | 313.0 |
| 124ba5a1fdb52791 | ramp | hour | scan_multiscale | 0.005 | 0 | 0.82 | 0.82 | 347.0 |
| 124ba5a1fdb52791 | ramp | hour | mosum24 | 0.05 | 0 | 0.07125 | 0.0625 | 321.5 |
| 124ba5a1fdb52791 | ramp | hour | mosum24 | 0.005 | 0 | 0.005 | 0.005 | 288.0 |
| 124ba5a1fdb52791 | ramp | hour | mosum168 | 0.05 | 0 | 0.59875 | 0.59875 | 329.0 |
| 124ba5a1fdb52791 | ramp | hour | mosum168 | 0.005 | 0 | 0.46125 | 0.46125 | 354.0 |
| 124ba5a1fdb52791 | ramp | hour | ph_running | 0.05 | 0 | 0.47 | 0.47 | 380.0 |
| 124ba5a1fdb52791 | ramp | hour | ph_running | 0.005 | 0 | 0.4075 | 0.4075 | 397.5 |
| 124ba5a1fdb52791 | ramp | hour | clipped_cusum | 0.05 | 0 | 0.92 | 0.92 | 322.0 |
| 124ba5a1fdb52791 | ramp | hour | clipped_cusum | 0.005 | 0 | 0.815 | 0.815 | 359.5 |
| 124ba5a1fdb52791 | ramp | fourier_short | cusum025 | 0.05 | 0 | 0.9175 | 0.9175 | 323.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | cusum025 | 0.005 | 0 | 0.80625 | 0.80625 | 360.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | cusum050 | 0.05 | 0 | 0.885 | 0.8725 | 318.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | cusum050 | 0.005 | 0 | 0.77 | 0.77 | 360.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | ewma005 | 0.05 | 0 | 0.7725 | 0.74625 | 344.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | ewma005 | 0.005 | 0 | 0.5675 | 0.5675 | 400.5 |
| 124ba5a1fdb52791 | ramp | fourier_short | ewma020 | 0.05 | 0 | 0.62 | 0.6025 | 399.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | ewma020 | 0.005 | 0 | 0.32 | 0.315 | 458.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | mean24 | 0.05 | 0 | 0.745 | 0.72 | 353.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | mean24 | 0.005 | 0 | 0.5225 | 0.52125 | 416.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | mean168 | 0.05 | 0 | 0.83 | 0.81125 | 331.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | mean168 | 0.005 | 0 | 0.69125 | 0.69 | 376.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | scan_multiscale | 0.05 | 0 | 0.91375 | 0.90125 | 313.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | scan_multiscale | 0.005 | 0 | 0.82 | 0.82 | 347.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | mosum24 | 0.05 | 0 | 0.0625 | 0.05625 | 325.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | mosum24 | 0.005 | 0 | 0.00625 | 0.00625 | 172.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | mosum168 | 0.05 | 0 | 0.5975 | 0.5975 | 329.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | mosum168 | 0.005 | 0 | 0.46375 | 0.46375 | 353.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | ph_running | 0.05 | 0 | 0.46875 | 0.46875 | 380.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | ph_running | 0.005 | 0 | 0.405 | 0.405 | 395.0 |
| 124ba5a1fdb52791 | ramp | fourier_short | clipped_cusum | 0.05 | 0 | 0.9225 | 0.9225 | 321.5 |
| 124ba5a1fdb52791 | ramp | fourier_short | clipped_cusum | 0.005 | 0 | 0.81625 | 0.81625 | 359.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | cusum025 | 0.05 | 0 | 0.9175 | 0.9175 | 323.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | cusum025 | 0.005 | 0 | 0.80625 | 0.80625 | 360.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | cusum050 | 0.05 | 0 | 0.885 | 0.8725 | 318.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | cusum050 | 0.005 | 0 | 0.77 | 0.77 | 360.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | ewma005 | 0.05 | 0 | 0.7725 | 0.74625 | 344.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | ewma005 | 0.005 | 0 | 0.5675 | 0.5675 | 400.5 |
| 124ba5a1fdb52791 | ramp | fourier_covered | ewma020 | 0.05 | 0 | 0.62 | 0.6025 | 399.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | ewma020 | 0.005 | 0 | 0.32 | 0.315 | 458.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | mean24 | 0.05 | 0 | 0.745 | 0.72 | 353.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | mean24 | 0.005 | 0 | 0.5225 | 0.52125 | 416.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | mean168 | 0.05 | 0 | 0.83 | 0.81125 | 331.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | mean168 | 0.005 | 0 | 0.69125 | 0.69 | 376.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | scan_multiscale | 0.05 | 0 | 0.91375 | 0.90125 | 313.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | scan_multiscale | 0.005 | 0 | 0.82 | 0.82 | 347.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | mosum24 | 0.05 | 0 | 0.0625 | 0.05625 | 325.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | mosum24 | 0.005 | 0 | 0.00625 | 0.00625 | 172.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | mosum168 | 0.05 | 0 | 0.5975 | 0.5975 | 329.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | mosum168 | 0.005 | 0 | 0.46375 | 0.46375 | 353.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | ph_running | 0.05 | 0 | 0.46875 | 0.46875 | 380.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | ph_running | 0.005 | 0 | 0.405 | 0.405 | 395.0 |
| 124ba5a1fdb52791 | ramp | fourier_covered | clipped_cusum | 0.05 | 0 | 0.9225 | 0.9225 | 321.5 |
| 124ba5a1fdb52791 | ramp | fourier_covered | clipped_cusum | 0.005 | 0 | 0.81625 | 0.81625 | 359.0 |
| 124ba5a1fdb52791 | ramp | context | cusum025 | 0.05 | 0 | 1 | 0.98875 | 210.0 |
| 124ba5a1fdb52791 | ramp | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 243.0 |
| 124ba5a1fdb52791 | ramp | context | cusum050 | 0.05 | 0 | 1 | 0.99 | 263.0 |
| 124ba5a1fdb52791 | ramp | context | cusum050 | 0.005 | 0 | 1 | 0.99875 | 296.0 |
| 124ba5a1fdb52791 | ramp | context | ewma005 | 0.05 | 0 | 1 | 0.98875 | 243.0 |
| 124ba5a1fdb52791 | ramp | context | ewma005 | 0.005 | 0 | 1 | 0.99875 | 307.0 |
| 124ba5a1fdb52791 | ramp | context | ewma020 | 0.05 | 0 | 0.93625 | 0.9175 | 378.0 |
| 124ba5a1fdb52791 | ramp | context | ewma020 | 0.005 | 0 | 0.5825 | 0.58 | 450.0 |
| 124ba5a1fdb52791 | ramp | context | mean24 | 0.05 | 0 | 1 | 0.9875 | 269.0 |
| 124ba5a1fdb52791 | ramp | context | mean24 | 0.005 | 0 | 0.9975 | 0.99625 | 348.0 |
| 124ba5a1fdb52791 | ramp | context | mean168 | 0.05 | 0 | 1 | 0.9975 | 199.0 |
| 124ba5a1fdb52791 | ramp | context | mean168 | 0.005 | 0 | 1 | 1.0 | 237.0 |
| 124ba5a1fdb52791 | ramp | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | ramp | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | ramp | context | scan_multiscale | 0.05 | 0 | 1 | 0.995 | 218.0 |
| 124ba5a1fdb52791 | ramp | context | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 257.0 |
| 124ba5a1fdb52791 | ramp | context | mosum24 | 0.05 | 0 | 0.06875 | 0.06375 | 286.0 |
| 124ba5a1fdb52791 | ramp | context | mosum24 | 0.005 | 0 | 0.00625 | 0.00625 | 370.0 |
| 124ba5a1fdb52791 | ramp | context | mosum168 | 0.05 | 0 | 1 | 1.0 | 231.0 |
| 124ba5a1fdb52791 | ramp | context | mosum168 | 0.005 | 0 | 0.91375 | 0.91375 | 299.0 |
| 124ba5a1fdb52791 | ramp | context | ph_running | 0.05 | 0 | 1 | 1.0 | 228.0 |
| 124ba5a1fdb52791 | ramp | context | ph_running | 0.005 | 0 | 1 | 1.0 | 272.5 |
| 124ba5a1fdb52791 | ramp | context | clipped_cusum | 0.05 | 0 | 1 | 0.98875 | 208.0 |
| 124ba5a1fdb52791 | ramp | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 240.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.9875 | 208.5 |
| 124ba5a1fdb52791 | ramp | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 237.5 |
| 124ba5a1fdb52791 | ramp | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.99 | 263.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | cusum050 | 0.005 | 0 | 1 | 0.9975 | 293.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.98375 | 238.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | ewma005 | 0.005 | 0 | 1 | 0.99875 | 298.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | ewma020 | 0.05 | 0 | 0.94125 | 0.9225 | 380.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | ewma020 | 0.005 | 0 | 0.58375 | 0.58125 | 453.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.9875 | 269.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | mean24 | 0.005 | 0 | 1 | 0.99875 | 338.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.9975 | 197.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 233.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.9925 | 218.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 252.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | mosum24 | 0.05 | 0 | 0.07 | 0.065 | 306.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | mosum24 | 0.005 | 0 | 0.00625 | 0.00625 | 370.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | mosum168 | 0.05 | 0 | 1 | 1.0 | 227.5 |
| 124ba5a1fdb52791 | ramp | oracle_profile | mosum168 | 0.005 | 0 | 0.975 | 0.975 | 284.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 220.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 261.5 |
| 124ba5a1fdb52791 | ramp | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.9875 | 207.0 |
| 124ba5a1fdb52791 | ramp | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 236.5 |
| 28d5073d4122af15 | step_mid | raw | cusum025 | 0.05 | 0 | 0.92375 | 0.92375 | 247.0 |
| 28d5073d4122af15 | step_mid | raw | cusum025 | 0.005 | 0 | 0.8375 | 0.8375 | 271.0 |
| 28d5073d4122af15 | step_mid | raw | cusum050 | 0.05 | 0 | 0.93125 | 0.92375 | 229.0 |
| 28d5073d4122af15 | step_mid | raw | cusum050 | 0.005 | 0 | 0.8625 | 0.8625 | 258.5 |
| 28d5073d4122af15 | step_mid | raw | ewma005 | 0.05 | 0 | 0.90375 | 0.88875 | 237.0 |
| 28d5073d4122af15 | step_mid | raw | ewma005 | 0.005 | 0 | 0.62375 | 0.62 | 278.0 |
| 28d5073d4122af15 | step_mid | raw | ewma020 | 0.05 | 0 | 0.4475 | 0.4325 | 258.5 |
| 28d5073d4122af15 | step_mid | raw | ewma020 | 0.005 | 0 | 0.09625 | 0.095 | 285.0 |
| 28d5073d4122af15 | step_mid | raw | mean24 | 0.05 | 0 | 0.86 | 0.8425 | 245.0 |
| 28d5073d4122af15 | step_mid | raw | mean24 | 0.005 | 0 | 0.4025 | 0.39875 | 273.0 |
| 28d5073d4122af15 | step_mid | raw | mean168 | 0.05 | 0 | 0.90875 | 0.89125 | 235.0 |
| 28d5073d4122af15 | step_mid | raw | mean168 | 0.005 | 0 | 0.845 | 0.84375 | 261.0 |
| 28d5073d4122af15 | step_mid | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | step_mid | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | step_mid | raw | scan_multiscale | 0.05 | 0 | 0.9325 | 0.92375 | 234.0 |
| 28d5073d4122af15 | step_mid | raw | scan_multiscale | 0.005 | 0 | 0.8775 | 0.87625 | 259.0 |
| 28d5073d4122af15 | step_mid | raw | mosum24 | 0.05 | 0 | 0.13875 | 0.1325 | 23.0 |
| 28d5073d4122af15 | step_mid | raw | mosum24 | 0.005 | 0 | 0.02875 | 0.0275 | 23.0 |
| 28d5073d4122af15 | step_mid | raw | mosum168 | 0.05 | 0 | 0.375 | 0.375 | 155.0 |
| 28d5073d4122af15 | step_mid | raw | mosum168 | 0.005 | 0 | 0.2775 | 0.2775 | 155.0 |
| 28d5073d4122af15 | step_mid | raw | ph_running | 0.05 | 0 | 0.40375 | 0.40375 | 307.0 |
| 28d5073d4122af15 | step_mid | raw | ph_running | 0.005 | 0 | 0.34875 | 0.34875 | 334.0 |
| 28d5073d4122af15 | step_mid | raw | clipped_cusum | 0.05 | 0 | 0.92 | 0.92 | 245.5 |
| 28d5073d4122af15 | step_mid | raw | clipped_cusum | 0.005 | 0 | 0.83625 | 0.83625 | 272.0 |
| 28d5073d4122af15 | step_mid | hour | cusum025 | 0.05 | 0 | 0.9225 | 0.9225 | 246.5 |
| 28d5073d4122af15 | step_mid | hour | cusum025 | 0.005 | 0 | 0.8375 | 0.8375 | 271.0 |
| 28d5073d4122af15 | step_mid | hour | cusum050 | 0.05 | 0 | 0.93125 | 0.92375 | 229.0 |
| 28d5073d4122af15 | step_mid | hour | cusum050 | 0.005 | 0 | 0.86 | 0.86 | 259.5 |
| 28d5073d4122af15 | step_mid | hour | ewma005 | 0.05 | 0 | 0.9025 | 0.88625 | 236.0 |
| 28d5073d4122af15 | step_mid | hour | ewma005 | 0.005 | 0 | 0.6125 | 0.60875 | 278.0 |
| 28d5073d4122af15 | step_mid | hour | ewma020 | 0.05 | 0 | 0.46 | 0.445 | 258.5 |
| 28d5073d4122af15 | step_mid | hour | ewma020 | 0.005 | 0 | 0.09375 | 0.09125 | 288.0 |
| 28d5073d4122af15 | step_mid | hour | mean24 | 0.05 | 0 | 0.86 | 0.84125 | 245.0 |
| 28d5073d4122af15 | step_mid | hour | mean24 | 0.005 | 0 | 0.4075 | 0.40375 | 273.0 |
| 28d5073d4122af15 | step_mid | hour | mean168 | 0.05 | 0 | 0.90875 | 0.8925 | 235.0 |
| 28d5073d4122af15 | step_mid | hour | mean168 | 0.005 | 0 | 0.85125 | 0.85 | 261.0 |
| 28d5073d4122af15 | step_mid | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | step_mid | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | step_mid | hour | scan_multiscale | 0.05 | 0 | 0.935 | 0.92625 | 233.0 |
| 28d5073d4122af15 | step_mid | hour | scan_multiscale | 0.005 | 0 | 0.8775 | 0.87625 | 259.0 |
| 28d5073d4122af15 | step_mid | hour | mosum24 | 0.05 | 0 | 0.14375 | 0.1375 | 23.0 |
| 28d5073d4122af15 | step_mid | hour | mosum24 | 0.005 | 0 | 0.03 | 0.02875 | 23.0 |
| 28d5073d4122af15 | step_mid | hour | mosum168 | 0.05 | 0 | 0.375 | 0.375 | 155.0 |
| 28d5073d4122af15 | step_mid | hour | mosum168 | 0.005 | 0 | 0.28 | 0.28 | 155.0 |
| 28d5073d4122af15 | step_mid | hour | ph_running | 0.05 | 0 | 0.40375 | 0.40375 | 307.0 |
| 28d5073d4122af15 | step_mid | hour | ph_running | 0.005 | 0 | 0.35 | 0.35 | 335.0 |
| 28d5073d4122af15 | step_mid | hour | clipped_cusum | 0.05 | 0 | 0.92 | 0.92 | 245.0 |
| 28d5073d4122af15 | step_mid | hour | clipped_cusum | 0.005 | 0 | 0.835 | 0.835 | 272.5 |
| 28d5073d4122af15 | step_mid | fourier_short | cusum025 | 0.05 | 0 | 0.92625 | 0.92625 | 246.0 |
| 28d5073d4122af15 | step_mid | fourier_short | cusum025 | 0.005 | 0 | 0.83875 | 0.83875 | 270.0 |
| 28d5073d4122af15 | step_mid | fourier_short | cusum050 | 0.05 | 0 | 0.9375 | 0.93 | 228.5 |
| 28d5073d4122af15 | step_mid | fourier_short | cusum050 | 0.005 | 0 | 0.86375 | 0.86375 | 258.0 |
| 28d5073d4122af15 | step_mid | fourier_short | ewma005 | 0.05 | 0 | 0.90625 | 0.89125 | 239.0 |
| 28d5073d4122af15 | step_mid | fourier_short | ewma005 | 0.005 | 0 | 0.6075 | 0.60375 | 280.0 |
| 28d5073d4122af15 | step_mid | fourier_short | ewma020 | 0.05 | 0 | 0.465 | 0.4475 | 277.5 |
| 28d5073d4122af15 | step_mid | fourier_short | ewma020 | 0.005 | 0 | 0.095 | 0.0925 | 290.0 |
| 28d5073d4122af15 | step_mid | fourier_short | mean24 | 0.05 | 0 | 0.865 | 0.84375 | 247.0 |
| 28d5073d4122af15 | step_mid | fourier_short | mean24 | 0.005 | 0 | 0.38875 | 0.38625 | 285.0 |
| 28d5073d4122af15 | step_mid | fourier_short | mean168 | 0.05 | 0 | 0.90875 | 0.89125 | 235.0 |
| 28d5073d4122af15 | step_mid | fourier_short | mean168 | 0.005 | 0 | 0.84375 | 0.8425 | 261.0 |
| 28d5073d4122af15 | step_mid | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | step_mid | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | step_mid | fourier_short | scan_multiscale | 0.05 | 0 | 0.93375 | 0.925 | 233.5 |
| 28d5073d4122af15 | step_mid | fourier_short | scan_multiscale | 0.005 | 0 | 0.87875 | 0.8775 | 258.5 |
| 28d5073d4122af15 | step_mid | fourier_short | mosum24 | 0.05 | 0 | 0.14125 | 0.13 | 23.0 |
| 28d5073d4122af15 | step_mid | fourier_short | mosum24 | 0.005 | 0 | 0.02125 | 0.02 | 24.0 |
| 28d5073d4122af15 | step_mid | fourier_short | mosum168 | 0.05 | 0 | 0.37625 | 0.37625 | 155.0 |
| 28d5073d4122af15 | step_mid | fourier_short | mosum168 | 0.005 | 0 | 0.28125 | 0.28125 | 155.0 |
| 28d5073d4122af15 | step_mid | fourier_short | ph_running | 0.05 | 0 | 0.40375 | 0.40375 | 305.0 |
| 28d5073d4122af15 | step_mid | fourier_short | ph_running | 0.005 | 0 | 0.3525 | 0.3525 | 331.5 |
| 28d5073d4122af15 | step_mid | fourier_short | clipped_cusum | 0.05 | 0 | 0.9225 | 0.9225 | 246.5 |
| 28d5073d4122af15 | step_mid | fourier_short | clipped_cusum | 0.005 | 0 | 0.8375 | 0.8375 | 272.5 |
| 28d5073d4122af15 | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 0.92625 | 0.92625 | 246.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | cusum025 | 0.005 | 0 | 0.83875 | 0.83875 | 270.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | cusum050 | 0.05 | 0 | 0.9375 | 0.93 | 228.5 |
| 28d5073d4122af15 | step_mid | fourier_covered | cusum050 | 0.005 | 0 | 0.86375 | 0.86375 | 258.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | ewma005 | 0.05 | 0 | 0.90625 | 0.89125 | 239.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | ewma005 | 0.005 | 0 | 0.6075 | 0.60375 | 280.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | ewma020 | 0.05 | 0 | 0.465 | 0.4475 | 277.5 |
| 28d5073d4122af15 | step_mid | fourier_covered | ewma020 | 0.005 | 0 | 0.095 | 0.0925 | 290.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | mean24 | 0.05 | 0 | 0.865 | 0.84375 | 247.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | mean24 | 0.005 | 0 | 0.38875 | 0.38625 | 285.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | mean168 | 0.05 | 0 | 0.90875 | 0.89125 | 235.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | mean168 | 0.005 | 0 | 0.84375 | 0.8425 | 261.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | scan_multiscale | 0.05 | 0 | 0.93375 | 0.925 | 233.5 |
| 28d5073d4122af15 | step_mid | fourier_covered | scan_multiscale | 0.005 | 0 | 0.87875 | 0.8775 | 258.5 |
| 28d5073d4122af15 | step_mid | fourier_covered | mosum24 | 0.05 | 0 | 0.14125 | 0.13 | 23.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | mosum24 | 0.005 | 0 | 0.02125 | 0.02 | 24.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | mosum168 | 0.05 | 0 | 0.37625 | 0.37625 | 155.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | mosum168 | 0.005 | 0 | 0.28125 | 0.28125 | 155.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | ph_running | 0.05 | 0 | 0.40375 | 0.40375 | 305.0 |
| 28d5073d4122af15 | step_mid | fourier_covered | ph_running | 0.005 | 0 | 0.3525 | 0.3525 | 331.5 |
| 28d5073d4122af15 | step_mid | fourier_covered | clipped_cusum | 0.05 | 0 | 0.9225 | 0.9225 | 246.5 |
| 28d5073d4122af15 | step_mid | fourier_covered | clipped_cusum | 0.005 | 0 | 0.8375 | 0.8375 | 272.5 |
| 28d5073d4122af15 | step_mid | context | cusum025 | 0.05 | 0 | 1 | 0.99 | 47.0 |
| 28d5073d4122af15 | step_mid | context | cusum025 | 0.005 | 0 | 1 | 0.99875 | 71.0 |
| 28d5073d4122af15 | step_mid | context | cusum050 | 0.05 | 0 | 0.99875 | 0.99 | 67.0 |
| 28d5073d4122af15 | step_mid | context | cusum050 | 0.005 | 0 | 0.99625 | 0.99375 | 97.0 |
| 28d5073d4122af15 | step_mid | context | ewma005 | 0.05 | 0 | 1 | 0.99 | 60.0 |
| 28d5073d4122af15 | step_mid | context | ewma005 | 0.005 | 0 | 0.98 | 0.97875 | 116.0 |
| 28d5073d4122af15 | step_mid | context | ewma020 | 0.05 | 0 | 0.65875 | 0.645 | 217.5 |
| 28d5073d4122af15 | step_mid | context | ewma020 | 0.005 | 0 | 0.1825 | 0.18 | 279.5 |
| 28d5073d4122af15 | step_mid | context | mean24 | 0.05 | 0 | 0.995 | 0.98375 | 71.0 |
| 28d5073d4122af15 | step_mid | context | mean24 | 0.005 | 0 | 0.85 | 0.84875 | 166.0 |
| 28d5073d4122af15 | step_mid | context | mean168 | 0.05 | 0 | 1 | 0.99625 | 73.0 |
| 28d5073d4122af15 | step_mid | context | mean168 | 0.005 | 0 | 1 | 0.99875 | 94.0 |
| 28d5073d4122af15 | step_mid | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | step_mid | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | step_mid | context | scan_multiscale | 0.05 | 0 | 1 | 0.99125 | 56.0 |
| 28d5073d4122af15 | step_mid | context | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 73.0 |
| 28d5073d4122af15 | step_mid | context | mosum24 | 0.05 | 0 | 0.145 | 0.13875 | 23.0 |
| 28d5073d4122af15 | step_mid | context | mosum24 | 0.005 | 0 | 0.02375 | 0.02375 | 23.0 |
| 28d5073d4122af15 | step_mid | context | mosum168 | 0.05 | 0 | 0.99625 | 0.99625 | 155.0 |
| 28d5073d4122af15 | step_mid | context | mosum168 | 0.005 | 0 | 0.94 | 0.94 | 155.0 |
| 28d5073d4122af15 | step_mid | context | ph_running | 0.05 | 0 | 1 | 1.0 | 82.0 |
| 28d5073d4122af15 | step_mid | context | ph_running | 0.005 | 0 | 1 | 1.0 | 131.0 |
| 28d5073d4122af15 | step_mid | context | clipped_cusum | 0.05 | 0 | 1 | 0.99375 | 45.0 |
| 28d5073d4122af15 | step_mid | context | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 65.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.99125 | 47.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | cusum025 | 0.005 | 0 | 1 | 0.99875 | 69.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | cusum050 | 0.05 | 0 | 0.99875 | 0.99 | 67.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | cusum050 | 0.005 | 0 | 0.995 | 0.9925 | 96.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.99125 | 58.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | ewma005 | 0.005 | 0 | 0.97625 | 0.975 | 117.5 |
| 28d5073d4122af15 | step_mid | oracle_profile | ewma020 | 0.05 | 0 | 0.65625 | 0.6425 | 214.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | ewma020 | 0.005 | 0 | 0.17375 | 0.17125 | 301.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | mean24 | 0.05 | 0 | 0.995 | 0.985 | 70.5 |
| 28d5073d4122af15 | step_mid | oracle_profile | mean24 | 0.005 | 0 | 0.85 | 0.84875 | 163.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.99625 | 71.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 92.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.99125 | 57.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 72.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | mosum24 | 0.05 | 0 | 0.14625 | 0.14 | 23.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | mosum24 | 0.005 | 0 | 0.0225 | 0.0225 | 22.5 |
| 28d5073d4122af15 | step_mid | oracle_profile | mosum168 | 0.05 | 0 | 0.99625 | 0.99625 | 155.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | mosum168 | 0.005 | 0 | 0.96375 | 0.96375 | 155.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 74.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 114.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.99375 | 45.0 |
| 28d5073d4122af15 | step_mid | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 65.0 |
| 28d5073d4122af15 | null | raw | cusum025 | 0.05 | 0.051333 | 0.051333 |  |  |
| 28d5073d4122af15 | null | raw | cusum025 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 28d5073d4122af15 | null | raw | cusum050 | 0.05 | 0.051333 | 0.051333 |  |  |
| 28d5073d4122af15 | null | raw | cusum050 | 0.005 | 0.003 | 0.003 |  |  |
| 28d5073d4122af15 | null | raw | ewma005 | 0.05 | 0.049 | 0.049 |  |  |
| 28d5073d4122af15 | null | raw | ewma005 | 0.005 | 0.006 | 0.006 |  |  |
| 28d5073d4122af15 | null | raw | ewma020 | 0.05 | 0.045667 | 0.045667 |  |  |
| 28d5073d4122af15 | null | raw | ewma020 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 28d5073d4122af15 | null | raw | mean24 | 0.05 | 0.057667 | 0.057667 |  |  |
| 28d5073d4122af15 | null | raw | mean24 | 0.005 | 0.004 | 0.004 |  |  |
| 28d5073d4122af15 | null | raw | mean168 | 0.05 | 0.044333 | 0.044333 |  |  |
| 28d5073d4122af15 | null | raw | mean168 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 28d5073d4122af15 | null | raw | mean672 | 0.05 | 0.052667 | 0.052667 |  |  |
| 28d5073d4122af15 | null | raw | mean672 | 0.005 | 0.004 | 0.004 |  |  |
| 28d5073d4122af15 | null | raw | scan_multiscale | 0.05 | 0.052 | 0.052 |  |  |
| 28d5073d4122af15 | null | raw | scan_multiscale | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 28d5073d4122af15 | null | raw | mosum24 | 0.05 | 0.052667 | 0.052667 |  |  |
| 28d5073d4122af15 | null | raw | mosum24 | 0.005 | 0.006 | 0.006 |  |  |
| 28d5073d4122af15 | null | raw | mosum168 | 0.05 | 0.051667 | 0.051667 |  |  |
| 28d5073d4122af15 | null | raw | mosum168 | 0.005 | 0.004 | 0.004 |  |  |
| 28d5073d4122af15 | null | raw | ph_running | 0.05 | 0.059 | 0.059 |  |  |
| 28d5073d4122af15 | null | raw | ph_running | 0.005 | 0.005 | 0.005 |  |  |
| 28d5073d4122af15 | null | raw | clipped_cusum | 0.05 | 0.049 | 0.049 |  |  |
| 28d5073d4122af15 | null | raw | clipped_cusum | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 28d5073d4122af15 | null | hour | cusum025 | 0.05 | 0.050333 | 0.050333 |  |  |
| 28d5073d4122af15 | null | hour | cusum025 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 28d5073d4122af15 | null | hour | cusum050 | 0.05 | 0.050667 | 0.050667 |  |  |
| 28d5073d4122af15 | null | hour | cusum050 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 28d5073d4122af15 | null | hour | ewma005 | 0.05 | 0.048333 | 0.048333 |  |  |
| 28d5073d4122af15 | null | hour | ewma005 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 28d5073d4122af15 | null | hour | ewma020 | 0.05 | 0.047333 | 0.047333 |  |  |
| 28d5073d4122af15 | null | hour | ewma020 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 28d5073d4122af15 | null | hour | mean24 | 0.05 | 0.058 | 0.058 |  |  |
| 28d5073d4122af15 | null | hour | mean24 | 0.005 | 0.004 | 0.004 |  |  |
| 28d5073d4122af15 | null | hour | mean168 | 0.05 | 0.043667 | 0.043667 |  |  |
| 28d5073d4122af15 | null | hour | mean168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 28d5073d4122af15 | null | hour | mean672 | 0.05 | 0.052333 | 0.052333 |  |  |
| 28d5073d4122af15 | null | hour | mean672 | 0.005 | 0.004 | 0.004 |  |  |
| 28d5073d4122af15 | null | hour | scan_multiscale | 0.05 | 0.055 | 0.055 |  |  |
| 28d5073d4122af15 | null | hour | scan_multiscale | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 28d5073d4122af15 | null | hour | mosum24 | 0.05 | 0.052333 | 0.052333 |  |  |
| 28d5073d4122af15 | null | hour | mosum24 | 0.005 | 0.006 | 0.006 |  |  |
| 28d5073d4122af15 | null | hour | mosum168 | 0.05 | 0.051333 | 0.051333 |  |  |
| 28d5073d4122af15 | null | hour | mosum168 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 28d5073d4122af15 | null | hour | ph_running | 0.05 | 0.057667 | 0.057667 |  |  |
| 28d5073d4122af15 | null | hour | ph_running | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 28d5073d4122af15 | null | hour | clipped_cusum | 0.05 | 0.049333 | 0.049333 |  |  |
| 28d5073d4122af15 | null | hour | clipped_cusum | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 28d5073d4122af15 | null | fourier_short | cusum025 | 0.05 | 0.050667 | 0.050667 |  |  |
| 28d5073d4122af15 | null | fourier_short | cusum025 | 0.005 | 0.003 | 0.003 |  |  |
| 28d5073d4122af15 | null | fourier_short | cusum050 | 0.05 | 0.054 | 0.054 |  |  |
| 28d5073d4122af15 | null | fourier_short | cusum050 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 28d5073d4122af15 | null | fourier_short | ewma005 | 0.05 | 0.048 | 0.048 |  |  |
| 28d5073d4122af15 | null | fourier_short | ewma005 | 0.005 | 0.006 | 0.006 |  |  |
| 28d5073d4122af15 | null | fourier_short | ewma020 | 0.05 | 0.045667 | 0.045667 |  |  |
| 28d5073d4122af15 | null | fourier_short | ewma020 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 28d5073d4122af15 | null | fourier_short | mean24 | 0.05 | 0.052333 | 0.052333 |  |  |
| 28d5073d4122af15 | null | fourier_short | mean24 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 28d5073d4122af15 | null | fourier_short | mean168 | 0.05 | 0.045 | 0.045 |  |  |
| 28d5073d4122af15 | null | fourier_short | mean168 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 28d5073d4122af15 | null | fourier_short | mean672 | 0.05 | 0.052333 | 0.052333 |  |  |
| 28d5073d4122af15 | null | fourier_short | mean672 | 0.005 | 0.004 | 0.004 |  |  |
| 28d5073d4122af15 | null | fourier_short | scan_multiscale | 0.05 | 0.053 | 0.053 |  |  |
| 28d5073d4122af15 | null | fourier_short | scan_multiscale | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 28d5073d4122af15 | null | fourier_short | mosum24 | 0.05 | 0.051 | 0.051 |  |  |
| 28d5073d4122af15 | null | fourier_short | mosum24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 28d5073d4122af15 | null | fourier_short | mosum168 | 0.05 | 0.051667 | 0.051667 |  |  |
| 28d5073d4122af15 | null | fourier_short | mosum168 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 28d5073d4122af15 | null | fourier_short | ph_running | 0.05 | 0.058667 | 0.058667 |  |  |
| 28d5073d4122af15 | null | fourier_short | ph_running | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 28d5073d4122af15 | null | fourier_short | clipped_cusum | 0.05 | 0.049667 | 0.049667 |  |  |
| 28d5073d4122af15 | null | fourier_short | clipped_cusum | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 28d5073d4122af15 | null | fourier_covered | cusum025 | 0.05 | 0.050667 | 0.050667 |  |  |
| 28d5073d4122af15 | null | fourier_covered | cusum025 | 0.005 | 0.003 | 0.003 |  |  |
| 28d5073d4122af15 | null | fourier_covered | cusum050 | 0.05 | 0.054 | 0.054 |  |  |
| 28d5073d4122af15 | null | fourier_covered | cusum050 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 28d5073d4122af15 | null | fourier_covered | ewma005 | 0.05 | 0.048 | 0.048 |  |  |
| 28d5073d4122af15 | null | fourier_covered | ewma005 | 0.005 | 0.006 | 0.006 |  |  |
| 28d5073d4122af15 | null | fourier_covered | ewma020 | 0.05 | 0.045667 | 0.045667 |  |  |
| 28d5073d4122af15 | null | fourier_covered | ewma020 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 28d5073d4122af15 | null | fourier_covered | mean24 | 0.05 | 0.052333 | 0.052333 |  |  |
| 28d5073d4122af15 | null | fourier_covered | mean24 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 28d5073d4122af15 | null | fourier_covered | mean168 | 0.05 | 0.045 | 0.045 |  |  |
| 28d5073d4122af15 | null | fourier_covered | mean168 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 28d5073d4122af15 | null | fourier_covered | mean672 | 0.05 | 0.052333 | 0.052333 |  |  |
| 28d5073d4122af15 | null | fourier_covered | mean672 | 0.005 | 0.004 | 0.004 |  |  |
| 28d5073d4122af15 | null | fourier_covered | scan_multiscale | 0.05 | 0.053 | 0.053 |  |  |
| 28d5073d4122af15 | null | fourier_covered | scan_multiscale | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 28d5073d4122af15 | null | fourier_covered | mosum24 | 0.05 | 0.051 | 0.051 |  |  |
| 28d5073d4122af15 | null | fourier_covered | mosum24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 28d5073d4122af15 | null | fourier_covered | mosum168 | 0.05 | 0.051667 | 0.051667 |  |  |
| 28d5073d4122af15 | null | fourier_covered | mosum168 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 28d5073d4122af15 | null | fourier_covered | ph_running | 0.05 | 0.058667 | 0.058667 |  |  |
| 28d5073d4122af15 | null | fourier_covered | ph_running | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 28d5073d4122af15 | null | fourier_covered | clipped_cusum | 0.05 | 0.049667 | 0.049667 |  |  |
| 28d5073d4122af15 | null | fourier_covered | clipped_cusum | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 28d5073d4122af15 | null | context | cusum025 | 0.05 | 0.052667 | 0.052667 |  |  |
| 28d5073d4122af15 | null | context | cusum025 | 0.005 | 0.003 | 0.003 |  |  |
| 28d5073d4122af15 | null | context | cusum050 | 0.05 | 0.055 | 0.055 |  |  |
| 28d5073d4122af15 | null | context | cusum050 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 28d5073d4122af15 | null | context | ewma005 | 0.05 | 0.048667 | 0.048667 |  |  |
| 28d5073d4122af15 | null | context | ewma005 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 28d5073d4122af15 | null | context | ewma020 | 0.05 | 0.055333 | 0.055333 |  |  |
| 28d5073d4122af15 | null | context | ewma020 | 0.005 | 0.004 | 0.004 |  |  |
| 28d5073d4122af15 | null | context | mean24 | 0.05 | 0.052333 | 0.052333 |  |  |
| 28d5073d4122af15 | null | context | mean24 | 0.005 | 0.007 | 0.007 |  |  |
| 28d5073d4122af15 | null | context | mean168 | 0.05 | 0.05 | 0.05 |  |  |
| 28d5073d4122af15 | null | context | mean168 | 0.005 | 0.006 | 0.006 |  |  |
| 28d5073d4122af15 | null | context | mean672 | 0.05 | 0.049667 | 0.049667 |  |  |
| 28d5073d4122af15 | null | context | mean672 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 28d5073d4122af15 | null | context | scan_multiscale | 0.05 | 0.050667 | 0.050667 |  |  |
| 28d5073d4122af15 | null | context | scan_multiscale | 0.005 | 0.0076667 | 0.0076667 |  |  |
| 28d5073d4122af15 | null | context | mosum24 | 0.05 | 0.054 | 0.054 |  |  |
| 28d5073d4122af15 | null | context | mosum24 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 28d5073d4122af15 | null | context | mosum168 | 0.05 | 0.049 | 0.049 |  |  |
| 28d5073d4122af15 | null | context | mosum168 | 0.005 | 0.0016667 | 0.0016667 |  |  |
| 28d5073d4122af15 | null | context | ph_running | 0.05 | 0.049667 | 0.049667 |  |  |
| 28d5073d4122af15 | null | context | ph_running | 0.005 | 0.005 | 0.005 |  |  |
| 28d5073d4122af15 | null | context | clipped_cusum | 0.05 | 0.052333 | 0.052333 |  |  |
| 28d5073d4122af15 | null | context | clipped_cusum | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 28d5073d4122af15 | null | oracle_profile | cusum025 | 0.05 | 0.049667 | 0.049667 |  |  |
| 28d5073d4122af15 | null | oracle_profile | cusum025 | 0.005 | 0.003 | 0.003 |  |  |
| 28d5073d4122af15 | null | oracle_profile | cusum050 | 0.05 | 0.050667 | 0.050667 |  |  |
| 28d5073d4122af15 | null | oracle_profile | cusum050 | 0.005 | 0.005 | 0.005 |  |  |
| 28d5073d4122af15 | null | oracle_profile | ewma005 | 0.05 | 0.045333 | 0.045333 |  |  |
| 28d5073d4122af15 | null | oracle_profile | ewma005 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 28d5073d4122af15 | null | oracle_profile | ewma020 | 0.05 | 0.052333 | 0.052333 |  |  |
| 28d5073d4122af15 | null | oracle_profile | ewma020 | 0.005 | 0.004 | 0.004 |  |  |
| 28d5073d4122af15 | null | oracle_profile | mean24 | 0.05 | 0.05 | 0.05 |  |  |
| 28d5073d4122af15 | null | oracle_profile | mean24 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| 28d5073d4122af15 | null | oracle_profile | mean168 | 0.05 | 0.048333 | 0.048333 |  |  |
| 28d5073d4122af15 | null | oracle_profile | mean168 | 0.005 | 0.003 | 0.003 |  |  |
| 28d5073d4122af15 | null | oracle_profile | mean672 | 0.05 | 0.049 | 0.049 |  |  |
| 28d5073d4122af15 | null | oracle_profile | mean672 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 28d5073d4122af15 | null | oracle_profile | scan_multiscale | 0.05 | 0.047667 | 0.047667 |  |  |
| 28d5073d4122af15 | null | oracle_profile | scan_multiscale | 0.005 | 0.008 | 0.008 |  |  |
| 28d5073d4122af15 | null | oracle_profile | mosum24 | 0.05 | 0.054667 | 0.054667 |  |  |
| 28d5073d4122af15 | null | oracle_profile | mosum24 | 0.005 | 0.005 | 0.005 |  |  |
| 28d5073d4122af15 | null | oracle_profile | mosum168 | 0.05 | 0.048 | 0.048 |  |  |
| 28d5073d4122af15 | null | oracle_profile | mosum168 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 28d5073d4122af15 | null | oracle_profile | ph_running | 0.05 | 0.05 | 0.05 |  |  |
| 28d5073d4122af15 | null | oracle_profile | ph_running | 0.005 | 0.007 | 0.007 |  |  |
| 28d5073d4122af15 | null | oracle_profile | clipped_cusum | 0.05 | 0.050333 | 0.050333 |  |  |
| 28d5073d4122af15 | null | oracle_profile | clipped_cusum | 0.005 | 0.005 | 0.005 |  |  |
| 28d5073d4122af15 | ramp | raw | cusum025 | 0.05 | 0 | 0.9075 | 0.9075 | 319.0 |
| 28d5073d4122af15 | ramp | raw | cusum025 | 0.005 | 0 | 0.75875 | 0.75875 | 359.0 |
| 28d5073d4122af15 | ramp | raw | cusum050 | 0.05 | 0 | 0.89 | 0.88375 | 305.0 |
| 28d5073d4122af15 | ramp | raw | cusum050 | 0.005 | 0 | 0.71625 | 0.71625 | 354.0 |
| 28d5073d4122af15 | ramp | raw | ewma005 | 0.05 | 0 | 0.77375 | 0.74625 | 329.0 |
| 28d5073d4122af15 | ramp | raw | ewma005 | 0.005 | 0 | 0.59875 | 0.59625 | 386.0 |
| 28d5073d4122af15 | ramp | raw | ewma020 | 0.05 | 0 | 0.565 | 0.54125 | 400.0 |
| 28d5073d4122af15 | ramp | raw | ewma020 | 0.005 | 0 | 0.25625 | 0.255 | 469.5 |
| 28d5073d4122af15 | ramp | raw | mean24 | 0.05 | 0 | 0.75625 | 0.71875 | 335.0 |
| 28d5073d4122af15 | ramp | raw | mean24 | 0.005 | 0 | 0.52375 | 0.51875 | 415.0 |
| 28d5073d4122af15 | ramp | raw | mean168 | 0.05 | 0 | 0.82875 | 0.8125 | 316.5 |
| 28d5073d4122af15 | ramp | raw | mean168 | 0.005 | 0 | 0.665 | 0.66375 | 364.0 |
| 28d5073d4122af15 | ramp | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | ramp | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | ramp | raw | scan_multiscale | 0.05 | 0 | 0.9175 | 0.91 | 301.0 |
| 28d5073d4122af15 | ramp | raw | scan_multiscale | 0.005 | 0 | 0.77875 | 0.7775 | 338.5 |
| 28d5073d4122af15 | ramp | raw | mosum24 | 0.05 | 0 | 0.0775 | 0.06375 | 318.0 |
| 28d5073d4122af15 | ramp | raw | mosum24 | 0.005 | 0 | 0.01125 | 0.01 | 239.0 |
| 28d5073d4122af15 | ramp | raw | mosum168 | 0.05 | 0 | 0.58125 | 0.58125 | 313.0 |
| 28d5073d4122af15 | ramp | raw | mosum168 | 0.005 | 0 | 0.42375 | 0.42375 | 344.0 |
| 28d5073d4122af15 | ramp | raw | ph_running | 0.05 | 0 | 0.4425 | 0.4425 | 359.5 |
| 28d5073d4122af15 | ramp | raw | ph_running | 0.005 | 0 | 0.41 | 0.41 | 383.5 |
| 28d5073d4122af15 | ramp | raw | clipped_cusum | 0.05 | 0 | 0.905 | 0.905 | 318.0 |
| 28d5073d4122af15 | ramp | raw | clipped_cusum | 0.005 | 0 | 0.76 | 0.76 | 355.0 |
| 28d5073d4122af15 | ramp | hour | cusum025 | 0.05 | 0 | 0.90875 | 0.90875 | 319.0 |
| 28d5073d4122af15 | ramp | hour | cusum025 | 0.005 | 0 | 0.76 | 0.76 | 359.0 |
| 28d5073d4122af15 | ramp | hour | cusum050 | 0.05 | 0 | 0.88875 | 0.88375 | 306.0 |
| 28d5073d4122af15 | ramp | hour | cusum050 | 0.005 | 0 | 0.71125 | 0.71125 | 358.0 |
| 28d5073d4122af15 | ramp | hour | ewma005 | 0.05 | 0 | 0.7725 | 0.745 | 329.0 |
| 28d5073d4122af15 | ramp | hour | ewma005 | 0.005 | 0 | 0.595 | 0.5925 | 386.0 |
| 28d5073d4122af15 | ramp | hour | ewma020 | 0.05 | 0 | 0.5675 | 0.5425 | 396.0 |
| 28d5073d4122af15 | ramp | hour | ewma020 | 0.005 | 0 | 0.2525 | 0.25 | 469.5 |
| 28d5073d4122af15 | ramp | hour | mean24 | 0.05 | 0 | 0.75625 | 0.71875 | 335.0 |
| 28d5073d4122af15 | ramp | hour | mean24 | 0.005 | 0 | 0.52625 | 0.52125 | 415.0 |
| 28d5073d4122af15 | ramp | hour | mean168 | 0.05 | 0 | 0.83 | 0.81375 | 316.0 |
| 28d5073d4122af15 | ramp | hour | mean168 | 0.005 | 0 | 0.66875 | 0.6675 | 363.0 |
| 28d5073d4122af15 | ramp | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | ramp | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | ramp | hour | scan_multiscale | 0.05 | 0 | 0.92 | 0.9125 | 300.0 |
| 28d5073d4122af15 | ramp | hour | scan_multiscale | 0.005 | 0 | 0.77625 | 0.775 | 339.0 |
| 28d5073d4122af15 | ramp | hour | mosum24 | 0.05 | 0 | 0.07625 | 0.06375 | 318.0 |
| 28d5073d4122af15 | ramp | hour | mosum24 | 0.005 | 0 | 0.01125 | 0.01 | 239.0 |
| 28d5073d4122af15 | ramp | hour | mosum168 | 0.05 | 0 | 0.58 | 0.58 | 313.5 |
| 28d5073d4122af15 | ramp | hour | mosum168 | 0.005 | 0 | 0.425 | 0.425 | 344.5 |
| 28d5073d4122af15 | ramp | hour | ph_running | 0.05 | 0 | 0.4425 | 0.4425 | 360.5 |
| 28d5073d4122af15 | ramp | hour | ph_running | 0.005 | 0 | 0.41 | 0.41 | 384.0 |
| 28d5073d4122af15 | ramp | hour | clipped_cusum | 0.05 | 0 | 0.905 | 0.905 | 318.0 |
| 28d5073d4122af15 | ramp | hour | clipped_cusum | 0.005 | 0 | 0.76 | 0.76 | 356.0 |
| 28d5073d4122af15 | ramp | fourier_short | cusum025 | 0.05 | 0 | 0.90625 | 0.90625 | 319.0 |
| 28d5073d4122af15 | ramp | fourier_short | cusum025 | 0.005 | 0 | 0.77 | 0.77 | 356.5 |
| 28d5073d4122af15 | ramp | fourier_short | cusum050 | 0.05 | 0 | 0.88875 | 0.88375 | 305.0 |
| 28d5073d4122af15 | ramp | fourier_short | cusum050 | 0.005 | 0 | 0.71625 | 0.71625 | 356.0 |
| 28d5073d4122af15 | ramp | fourier_short | ewma005 | 0.05 | 0 | 0.765 | 0.735 | 331.5 |
| 28d5073d4122af15 | ramp | fourier_short | ewma005 | 0.005 | 0 | 0.59875 | 0.59625 | 390.0 |
| 28d5073d4122af15 | ramp | fourier_short | ewma020 | 0.05 | 0 | 0.55375 | 0.53 | 399.0 |
| 28d5073d4122af15 | ramp | fourier_short | ewma020 | 0.005 | 0 | 0.255 | 0.2525 | 471.0 |
| 28d5073d4122af15 | ramp | fourier_short | mean24 | 0.05 | 0 | 0.7475 | 0.70875 | 341.0 |
| 28d5073d4122af15 | ramp | fourier_short | mean24 | 0.005 | 0 | 0.51125 | 0.5075 | 417.5 |
| 28d5073d4122af15 | ramp | fourier_short | mean168 | 0.05 | 0 | 0.82875 | 0.8125 | 317.0 |
| 28d5073d4122af15 | ramp | fourier_short | mean168 | 0.005 | 0 | 0.665 | 0.66375 | 364.0 |
| 28d5073d4122af15 | ramp | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | ramp | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | ramp | fourier_short | scan_multiscale | 0.05 | 0 | 0.92 | 0.9125 | 301.0 |
| 28d5073d4122af15 | ramp | fourier_short | scan_multiscale | 0.005 | 0 | 0.775 | 0.77375 | 339.0 |
| 28d5073d4122af15 | ramp | fourier_short | mosum24 | 0.05 | 0 | 0.08375 | 0.0675 | 248.0 |
| 28d5073d4122af15 | ramp | fourier_short | mosum24 | 0.005 | 0 | 0.0075 | 0.00625 | 344.0 |
| 28d5073d4122af15 | ramp | fourier_short | mosum168 | 0.05 | 0 | 0.58125 | 0.58125 | 313.0 |
| 28d5073d4122af15 | ramp | fourier_short | mosum168 | 0.005 | 0 | 0.425 | 0.425 | 344.5 |
| 28d5073d4122af15 | ramp | fourier_short | ph_running | 0.05 | 0 | 0.445 | 0.445 | 359.5 |
| 28d5073d4122af15 | ramp | fourier_short | ph_running | 0.005 | 0 | 0.415 | 0.415 | 382.0 |
| 28d5073d4122af15 | ramp | fourier_short | clipped_cusum | 0.05 | 0 | 0.9025 | 0.9025 | 318.5 |
| 28d5073d4122af15 | ramp | fourier_short | clipped_cusum | 0.005 | 0 | 0.7625 | 0.7625 | 355.5 |
| 28d5073d4122af15 | ramp | fourier_covered | cusum025 | 0.05 | 0 | 0.90625 | 0.90625 | 319.0 |
| 28d5073d4122af15 | ramp | fourier_covered | cusum025 | 0.005 | 0 | 0.77 | 0.77 | 356.5 |
| 28d5073d4122af15 | ramp | fourier_covered | cusum050 | 0.05 | 0 | 0.88875 | 0.88375 | 305.0 |
| 28d5073d4122af15 | ramp | fourier_covered | cusum050 | 0.005 | 0 | 0.71625 | 0.71625 | 356.0 |
| 28d5073d4122af15 | ramp | fourier_covered | ewma005 | 0.05 | 0 | 0.765 | 0.735 | 331.5 |
| 28d5073d4122af15 | ramp | fourier_covered | ewma005 | 0.005 | 0 | 0.59875 | 0.59625 | 390.0 |
| 28d5073d4122af15 | ramp | fourier_covered | ewma020 | 0.05 | 0 | 0.55375 | 0.53 | 399.0 |
| 28d5073d4122af15 | ramp | fourier_covered | ewma020 | 0.005 | 0 | 0.255 | 0.2525 | 471.0 |
| 28d5073d4122af15 | ramp | fourier_covered | mean24 | 0.05 | 0 | 0.7475 | 0.70875 | 341.0 |
| 28d5073d4122af15 | ramp | fourier_covered | mean24 | 0.005 | 0 | 0.51125 | 0.5075 | 417.5 |
| 28d5073d4122af15 | ramp | fourier_covered | mean168 | 0.05 | 0 | 0.82875 | 0.8125 | 317.0 |
| 28d5073d4122af15 | ramp | fourier_covered | mean168 | 0.005 | 0 | 0.665 | 0.66375 | 364.0 |
| 28d5073d4122af15 | ramp | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | ramp | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | ramp | fourier_covered | scan_multiscale | 0.05 | 0 | 0.92 | 0.9125 | 301.0 |
| 28d5073d4122af15 | ramp | fourier_covered | scan_multiscale | 0.005 | 0 | 0.775 | 0.77375 | 339.0 |
| 28d5073d4122af15 | ramp | fourier_covered | mosum24 | 0.05 | 0 | 0.08375 | 0.0675 | 248.0 |
| 28d5073d4122af15 | ramp | fourier_covered | mosum24 | 0.005 | 0 | 0.0075 | 0.00625 | 344.0 |
| 28d5073d4122af15 | ramp | fourier_covered | mosum168 | 0.05 | 0 | 0.58125 | 0.58125 | 313.0 |
| 28d5073d4122af15 | ramp | fourier_covered | mosum168 | 0.005 | 0 | 0.425 | 0.425 | 344.5 |
| 28d5073d4122af15 | ramp | fourier_covered | ph_running | 0.05 | 0 | 0.445 | 0.445 | 359.5 |
| 28d5073d4122af15 | ramp | fourier_covered | ph_running | 0.005 | 0 | 0.415 | 0.415 | 382.0 |
| 28d5073d4122af15 | ramp | fourier_covered | clipped_cusum | 0.05 | 0 | 0.9025 | 0.9025 | 318.5 |
| 28d5073d4122af15 | ramp | fourier_covered | clipped_cusum | 0.005 | 0 | 0.7625 | 0.7625 | 355.5 |
| 28d5073d4122af15 | ramp | context | cusum025 | 0.05 | 0 | 1 | 0.98875 | 206.0 |
| 28d5073d4122af15 | ramp | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 239.0 |
| 28d5073d4122af15 | ramp | context | cusum050 | 0.05 | 0 | 1 | 0.98125 | 266.0 |
| 28d5073d4122af15 | ramp | context | cusum050 | 0.005 | 0 | 1 | 0.99875 | 299.0 |
| 28d5073d4122af15 | ramp | context | ewma005 | 0.05 | 0 | 1 | 0.985 | 238.0 |
| 28d5073d4122af15 | ramp | context | ewma005 | 0.005 | 0 | 1 | 0.99875 | 304.0 |
| 28d5073d4122af15 | ramp | context | ewma020 | 0.05 | 0 | 0.95 | 0.9325 | 378.5 |
| 28d5073d4122af15 | ramp | context | ewma020 | 0.005 | 0 | 0.53875 | 0.53625 | 454.0 |
| 28d5073d4122af15 | ramp | context | mean24 | 0.05 | 0 | 1 | 0.985 | 268.0 |
| 28d5073d4122af15 | ramp | context | mean24 | 0.005 | 0 | 1 | 0.99875 | 339.0 |
| 28d5073d4122af15 | ramp | context | mean168 | 0.05 | 0 | 1 | 0.99875 | 197.0 |
| 28d5073d4122af15 | ramp | context | mean168 | 0.005 | 0 | 1 | 1.0 | 229.0 |
| 28d5073d4122af15 | ramp | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | ramp | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | ramp | context | scan_multiscale | 0.05 | 0 | 1 | 0.98375 | 214.0 |
| 28d5073d4122af15 | ramp | context | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 251.0 |
| 28d5073d4122af15 | ramp | context | mosum24 | 0.05 | 0 | 0.07125 | 0.06375 | 305.0 |
| 28d5073d4122af15 | ramp | context | mosum24 | 0.005 | 0 | 0.01 | 0.00875 | 347.0 |
| 28d5073d4122af15 | ramp | context | mosum168 | 0.05 | 0 | 1 | 1.0 | 229.5 |
| 28d5073d4122af15 | ramp | context | mosum168 | 0.005 | 0 | 0.945 | 0.945 | 303.0 |
| 28d5073d4122af15 | ramp | context | ph_running | 0.05 | 0 | 1 | 1.0 | 220.0 |
| 28d5073d4122af15 | ramp | context | ph_running | 0.005 | 0 | 1 | 1.0 | 273.0 |
| 28d5073d4122af15 | ramp | context | clipped_cusum | 0.05 | 0 | 1 | 0.98625 | 205.0 |
| 28d5073d4122af15 | ramp | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 233.0 |
| 28d5073d4122af15 | ramp | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.98875 | 206.0 |
| 28d5073d4122af15 | ramp | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 241.0 |
| 28d5073d4122af15 | ramp | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.98375 | 268.0 |
| 28d5073d4122af15 | ramp | oracle_profile | cusum050 | 0.005 | 0 | 1 | 0.9975 | 299.0 |
| 28d5073d4122af15 | ramp | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.98625 | 239.0 |
| 28d5073d4122af15 | ramp | oracle_profile | ewma005 | 0.005 | 0 | 1 | 0.99875 | 304.0 |
| 28d5073d4122af15 | ramp | oracle_profile | ewma020 | 0.05 | 0 | 0.9475 | 0.92875 | 383.0 |
| 28d5073d4122af15 | ramp | oracle_profile | ewma020 | 0.005 | 0 | 0.52 | 0.51625 | 455.0 |
| 28d5073d4122af15 | ramp | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.9825 | 268.5 |
| 28d5073d4122af15 | ramp | oracle_profile | mean24 | 0.005 | 0 | 1 | 0.99875 | 340.0 |
| 28d5073d4122af15 | ramp | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.9975 | 195.0 |
| 28d5073d4122af15 | ramp | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 229.0 |
| 28d5073d4122af15 | ramp | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | ramp | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 28d5073d4122af15 | ramp | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.98625 | 216.0 |
| 28d5073d4122af15 | ramp | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 252.0 |
| 28d5073d4122af15 | ramp | oracle_profile | mosum24 | 0.05 | 0 | 0.07 | 0.06125 | 301.0 |
| 28d5073d4122af15 | ramp | oracle_profile | mosum24 | 0.005 | 0 | 0.00875 | 0.0075 | 255.0 |
| 28d5073d4122af15 | ramp | oracle_profile | mosum168 | 0.05 | 0 | 1 | 1.0 | 226.0 |
| 28d5073d4122af15 | ramp | oracle_profile | mosum168 | 0.005 | 0 | 0.9775 | 0.9775 | 290.5 |
| 28d5073d4122af15 | ramp | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 213.0 |
| 28d5073d4122af15 | ramp | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 257.0 |
| 28d5073d4122af15 | ramp | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.985 | 204.0 |
| 28d5073d4122af15 | ramp | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 235.0 |
| d900c9a34aee539f | null | raw | cusum025 | 0.05 | 0.055333 | 0.055333 |  |  |
| d900c9a34aee539f | null | raw | cusum025 | 0.005 | 0.007 | 0.007 |  |  |
| d900c9a34aee539f | null | raw | cusum050 | 0.05 | 0.054333 | 0.054333 |  |  |
| d900c9a34aee539f | null | raw | cusum050 | 0.005 | 0.008 | 0.008 |  |  |
| d900c9a34aee539f | null | raw | ewma005 | 0.05 | 0.046333 | 0.046333 |  |  |
| d900c9a34aee539f | null | raw | ewma005 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| d900c9a34aee539f | null | raw | ewma020 | 0.05 | 0.041667 | 0.041667 |  |  |
| d900c9a34aee539f | null | raw | ewma020 | 0.005 | 0.005 | 0.005 |  |  |
| d900c9a34aee539f | null | raw | mean24 | 0.05 | 0.045333 | 0.045333 |  |  |
| d900c9a34aee539f | null | raw | mean24 | 0.005 | 0.004 | 0.004 |  |  |
| d900c9a34aee539f | null | raw | mean168 | 0.05 | 0.049667 | 0.049667 |  |  |
| d900c9a34aee539f | null | raw | mean168 | 0.005 | 0.009 | 0.009 |  |  |
| d900c9a34aee539f | null | raw | mean672 | 0.05 | 0.055667 | 0.055667 |  |  |
| d900c9a34aee539f | null | raw | mean672 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| d900c9a34aee539f | null | raw | scan_multiscale | 0.05 | 0.056333 | 0.056333 |  |  |
| d900c9a34aee539f | null | raw | scan_multiscale | 0.005 | 0.008 | 0.008 |  |  |
| d900c9a34aee539f | null | raw | mosum24 | 0.05 | 0.049 | 0.049 |  |  |
| d900c9a34aee539f | null | raw | mosum24 | 0.005 | 0.003 | 0.003 |  |  |
| d900c9a34aee539f | null | raw | mosum168 | 0.05 | 0.057 | 0.057 |  |  |
| d900c9a34aee539f | null | raw | mosum168 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| d900c9a34aee539f | null | raw | ph_running | 0.05 | 0.043333 | 0.043333 |  |  |
| d900c9a34aee539f | null | raw | ph_running | 0.005 | 0.004 | 0.004 |  |  |
| d900c9a34aee539f | null | raw | clipped_cusum | 0.05 | 0.062 | 0.062 |  |  |
| d900c9a34aee539f | null | raw | clipped_cusum | 0.005 | 0.0076667 | 0.0076667 |  |  |
| d900c9a34aee539f | null | hour | cusum025 | 0.05 | 0.056333 | 0.056333 |  |  |
| d900c9a34aee539f | null | hour | cusum025 | 0.005 | 0.007 | 0.007 |  |  |
| d900c9a34aee539f | null | hour | cusum050 | 0.05 | 0.054333 | 0.054333 |  |  |
| d900c9a34aee539f | null | hour | cusum050 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| d900c9a34aee539f | null | hour | ewma005 | 0.05 | 0.045667 | 0.045667 |  |  |
| d900c9a34aee539f | null | hour | ewma005 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| d900c9a34aee539f | null | hour | ewma020 | 0.05 | 0.042333 | 0.042333 |  |  |
| d900c9a34aee539f | null | hour | ewma020 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| d900c9a34aee539f | null | hour | mean24 | 0.05 | 0.045333 | 0.045333 |  |  |
| d900c9a34aee539f | null | hour | mean24 | 0.005 | 0.004 | 0.004 |  |  |
| d900c9a34aee539f | null | hour | mean168 | 0.05 | 0.049667 | 0.049667 |  |  |
| d900c9a34aee539f | null | hour | mean168 | 0.005 | 0.009 | 0.009 |  |  |
| d900c9a34aee539f | null | hour | mean672 | 0.05 | 0.055667 | 0.055667 |  |  |
| d900c9a34aee539f | null | hour | mean672 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| d900c9a34aee539f | null | hour | scan_multiscale | 0.05 | 0.056333 | 0.056333 |  |  |
| d900c9a34aee539f | null | hour | scan_multiscale | 0.005 | 0.008 | 0.008 |  |  |
| d900c9a34aee539f | null | hour | mosum24 | 0.05 | 0.049333 | 0.049333 |  |  |
| d900c9a34aee539f | null | hour | mosum24 | 0.005 | 0.003 | 0.003 |  |  |
| d900c9a34aee539f | null | hour | mosum168 | 0.05 | 0.057333 | 0.057333 |  |  |
| d900c9a34aee539f | null | hour | mosum168 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| d900c9a34aee539f | null | hour | ph_running | 0.05 | 0.043333 | 0.043333 |  |  |
| d900c9a34aee539f | null | hour | ph_running | 0.005 | 0.004 | 0.004 |  |  |
| d900c9a34aee539f | null | hour | clipped_cusum | 0.05 | 0.061667 | 0.061667 |  |  |
| d900c9a34aee539f | null | hour | clipped_cusum | 0.005 | 0.0076667 | 0.0076667 |  |  |
| d900c9a34aee539f | null | fourier_short | cusum025 | 0.05 | 0.055333 | 0.055333 |  |  |
| d900c9a34aee539f | null | fourier_short | cusum025 | 0.005 | 0.0073333 | 0.0073333 |  |  |
| d900c9a34aee539f | null | fourier_short | cusum050 | 0.05 | 0.052333 | 0.052333 |  |  |
| d900c9a34aee539f | null | fourier_short | cusum050 | 0.005 | 0.007 | 0.007 |  |  |
| d900c9a34aee539f | null | fourier_short | ewma005 | 0.05 | 0.043 | 0.043 |  |  |
| d900c9a34aee539f | null | fourier_short | ewma005 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| d900c9a34aee539f | null | fourier_short | ewma020 | 0.05 | 0.044 | 0.044 |  |  |
| d900c9a34aee539f | null | fourier_short | ewma020 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| d900c9a34aee539f | null | fourier_short | mean24 | 0.05 | 0.046333 | 0.046333 |  |  |
| d900c9a34aee539f | null | fourier_short | mean24 | 0.005 | 0.005 | 0.005 |  |  |
| d900c9a34aee539f | null | fourier_short | mean168 | 0.05 | 0.050667 | 0.050667 |  |  |
| d900c9a34aee539f | null | fourier_short | mean168 | 0.005 | 0.0093333 | 0.0093333 |  |  |
| d900c9a34aee539f | null | fourier_short | mean672 | 0.05 | 0.055667 | 0.055667 |  |  |
| d900c9a34aee539f | null | fourier_short | mean672 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| d900c9a34aee539f | null | fourier_short | scan_multiscale | 0.05 | 0.056667 | 0.056667 |  |  |
| d900c9a34aee539f | null | fourier_short | scan_multiscale | 0.005 | 0.008 | 0.008 |  |  |
| d900c9a34aee539f | null | fourier_short | mosum24 | 0.05 | 0.046667 | 0.046667 |  |  |
| d900c9a34aee539f | null | fourier_short | mosum24 | 0.005 | 0.002 | 0.002 |  |  |
| d900c9a34aee539f | null | fourier_short | mosum168 | 0.05 | 0.057 | 0.057 |  |  |
| d900c9a34aee539f | null | fourier_short | mosum168 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| d900c9a34aee539f | null | fourier_short | ph_running | 0.05 | 0.044 | 0.044 |  |  |
| d900c9a34aee539f | null | fourier_short | ph_running | 0.005 | 0.004 | 0.004 |  |  |
| d900c9a34aee539f | null | fourier_short | clipped_cusum | 0.05 | 0.061 | 0.061 |  |  |
| d900c9a34aee539f | null | fourier_short | clipped_cusum | 0.005 | 0.0066667 | 0.0066667 |  |  |
| d900c9a34aee539f | null | fourier_covered | cusum025 | 0.05 | 0.047667 | 0.047667 |  |  |
| d900c9a34aee539f | null | fourier_covered | cusum025 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| d900c9a34aee539f | null | fourier_covered | cusum050 | 0.05 | 0.048667 | 0.048667 |  |  |
| d900c9a34aee539f | null | fourier_covered | cusum050 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| d900c9a34aee539f | null | fourier_covered | ewma005 | 0.05 | 0.041667 | 0.041667 |  |  |
| d900c9a34aee539f | null | fourier_covered | ewma005 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| d900c9a34aee539f | null | fourier_covered | ewma020 | 0.05 | 0.055 | 0.055 |  |  |
| d900c9a34aee539f | null | fourier_covered | ewma020 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| d900c9a34aee539f | null | fourier_covered | mean24 | 0.05 | 0.054 | 0.054 |  |  |
| d900c9a34aee539f | null | fourier_covered | mean24 | 0.005 | 0.006 | 0.006 |  |  |
| d900c9a34aee539f | null | fourier_covered | mean168 | 0.05 | 0.049333 | 0.049333 |  |  |
| d900c9a34aee539f | null | fourier_covered | mean168 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| d900c9a34aee539f | null | fourier_covered | mean672 | 0.05 | 0.056 | 0.056 |  |  |
| d900c9a34aee539f | null | fourier_covered | mean672 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| d900c9a34aee539f | null | fourier_covered | scan_multiscale | 0.05 | 0.050333 | 0.050333 |  |  |
| d900c9a34aee539f | null | fourier_covered | scan_multiscale | 0.005 | 0.0056667 | 0.0056667 |  |  |
| d900c9a34aee539f | null | fourier_covered | mosum24 | 0.05 | 0.049 | 0.049 |  |  |
| d900c9a34aee539f | null | fourier_covered | mosum24 | 0.005 | 0.0033333 | 0.0033333 |  |  |
| d900c9a34aee539f | null | fourier_covered | mosum168 | 0.05 | 0.064333 | 0.064333 |  |  |
| d900c9a34aee539f | null | fourier_covered | mosum168 | 0.005 | 0.005 | 0.005 |  |  |
| d900c9a34aee539f | null | fourier_covered | ph_running | 0.05 | 0.065667 | 0.065667 |  |  |
| d900c9a34aee539f | null | fourier_covered | ph_running | 0.005 | 0.0053333 | 0.0053333 |  |  |
| d900c9a34aee539f | null | fourier_covered | clipped_cusum | 0.05 | 0.045 | 0.045 |  |  |
| d900c9a34aee539f | null | fourier_covered | clipped_cusum | 0.005 | 0.0033333 | 0.0033333 |  |  |
| d900c9a34aee539f | null | context | cusum025 | 0.05 | 0.046333 | 0.046333 |  |  |
| d900c9a34aee539f | null | context | cusum025 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| d900c9a34aee539f | null | context | cusum050 | 0.05 | 0.046333 | 0.046333 |  |  |
| d900c9a34aee539f | null | context | cusum050 | 0.005 | 0.007 | 0.007 |  |  |
| d900c9a34aee539f | null | context | ewma005 | 0.05 | 0.045 | 0.045 |  |  |
| d900c9a34aee539f | null | context | ewma005 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| d900c9a34aee539f | null | context | ewma020 | 0.05 | 0.059333 | 0.059333 |  |  |
| d900c9a34aee539f | null | context | ewma020 | 0.005 | 0.0066667 | 0.0066667 |  |  |
| d900c9a34aee539f | null | context | mean24 | 0.05 | 0.051 | 0.051 |  |  |
| d900c9a34aee539f | null | context | mean24 | 0.005 | 0.007 | 0.007 |  |  |
| d900c9a34aee539f | null | context | mean168 | 0.05 | 0.048667 | 0.048667 |  |  |
| d900c9a34aee539f | null | context | mean168 | 0.005 | 0.003 | 0.003 |  |  |
| d900c9a34aee539f | null | context | mean672 | 0.05 | 0.055 | 0.055 |  |  |
| d900c9a34aee539f | null | context | mean672 | 0.005 | 0.005 | 0.005 |  |  |
| d900c9a34aee539f | null | context | scan_multiscale | 0.05 | 0.047667 | 0.047667 |  |  |
| d900c9a34aee539f | null | context | scan_multiscale | 0.005 | 0.0056667 | 0.0056667 |  |  |
| d900c9a34aee539f | null | context | mosum24 | 0.05 | 0.054 | 0.054 |  |  |
| d900c9a34aee539f | null | context | mosum24 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| d900c9a34aee539f | null | context | mosum168 | 0.05 | 0.054 | 0.054 |  |  |
| d900c9a34aee539f | null | context | mosum168 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| d900c9a34aee539f | null | context | ph_running | 0.05 | 0.063 | 0.063 |  |  |
| d900c9a34aee539f | null | context | ph_running | 0.005 | 0.0066667 | 0.0066667 |  |  |
| d900c9a34aee539f | null | context | clipped_cusum | 0.05 | 0.045333 | 0.045333 |  |  |
| d900c9a34aee539f | null | context | clipped_cusum | 0.005 | 0.0046667 | 0.0046667 |  |  |
| d900c9a34aee539f | null | oracle_profile | cusum025 | 0.05 | 0.046667 | 0.046667 |  |  |
| d900c9a34aee539f | null | oracle_profile | cusum025 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| d900c9a34aee539f | null | oracle_profile | cusum050 | 0.05 | 0.045333 | 0.045333 |  |  |
| d900c9a34aee539f | null | oracle_profile | cusum050 | 0.005 | 0.0083333 | 0.0083333 |  |  |
| d900c9a34aee539f | null | oracle_profile | ewma005 | 0.05 | 0.044667 | 0.044667 |  |  |
| d900c9a34aee539f | null | oracle_profile | ewma005 | 0.005 | 0.007 | 0.007 |  |  |
| d900c9a34aee539f | null | oracle_profile | ewma020 | 0.05 | 0.059 | 0.059 |  |  |
| d900c9a34aee539f | null | oracle_profile | ewma020 | 0.005 | 0.007 | 0.007 |  |  |
| d900c9a34aee539f | null | oracle_profile | mean24 | 0.05 | 0.052 | 0.052 |  |  |
| d900c9a34aee539f | null | oracle_profile | mean24 | 0.005 | 0.006 | 0.006 |  |  |
| d900c9a34aee539f | null | oracle_profile | mean168 | 0.05 | 0.047333 | 0.047333 |  |  |
| d900c9a34aee539f | null | oracle_profile | mean168 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| d900c9a34aee539f | null | oracle_profile | mean672 | 0.05 | 0.054333 | 0.054333 |  |  |
| d900c9a34aee539f | null | oracle_profile | mean672 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| d900c9a34aee539f | null | oracle_profile | scan_multiscale | 0.05 | 0.050333 | 0.050333 |  |  |
| d900c9a34aee539f | null | oracle_profile | scan_multiscale | 0.005 | 0.0053333 | 0.0053333 |  |  |
| d900c9a34aee539f | null | oracle_profile | mosum24 | 0.05 | 0.054667 | 0.054667 |  |  |
| d900c9a34aee539f | null | oracle_profile | mosum24 | 0.005 | 0.004 | 0.004 |  |  |
| d900c9a34aee539f | null | oracle_profile | mosum168 | 0.05 | 0.051333 | 0.051333 |  |  |
| d900c9a34aee539f | null | oracle_profile | mosum168 | 0.005 | 0.003 | 0.003 |  |  |
| d900c9a34aee539f | null | oracle_profile | ph_running | 0.05 | 0.063 | 0.063 |  |  |
| d900c9a34aee539f | null | oracle_profile | ph_running | 0.005 | 0.0053333 | 0.0053333 |  |  |
| d900c9a34aee539f | null | oracle_profile | clipped_cusum | 0.05 | 0.047667 | 0.047667 |  |  |
| d900c9a34aee539f | null | oracle_profile | clipped_cusum | 0.005 | 0.005 | 0.005 |  |  |
| d900c9a34aee539f | step_mid | raw | cusum025 | 0.05 | 0 | 0.9175 | 0.9175 | 213.0 |
| d900c9a34aee539f | step_mid | raw | cusum025 | 0.005 | 0 | 0.8625 | 0.8625 | 227.0 |
| d900c9a34aee539f | step_mid | raw | cusum050 | 0.05 | 0 | 0.94375 | 0.9425 | 203.0 |
| d900c9a34aee539f | step_mid | raw | cusum050 | 0.005 | 0 | 0.88875 | 0.88875 | 223.0 |
| d900c9a34aee539f | step_mid | raw | ewma005 | 0.05 | 0 | 0.89625 | 0.88625 | 222.0 |
| d900c9a34aee539f | step_mid | raw | ewma005 | 0.005 | 0 | 0.7775 | 0.7775 | 243.0 |
| d900c9a34aee539f | step_mid | raw | ewma020 | 0.05 | 0 | 0.565 | 0.555 | 228.0 |
| d900c9a34aee539f | step_mid | raw | ewma020 | 0.005 | 0 | 0.15875 | 0.1575 | 215.0 |
| d900c9a34aee539f | step_mid | raw | mean24 | 0.05 | 0 | 0.86625 | 0.8575 | 228.5 |
| d900c9a34aee539f | step_mid | raw | mean24 | 0.005 | 0 | 0.585 | 0.585 | 243.0 |
| d900c9a34aee539f | step_mid | raw | mean168 | 0.05 | 0 | 0.9275 | 0.92375 | 212.0 |
| d900c9a34aee539f | step_mid | raw | mean168 | 0.005 | 0 | 0.88 | 0.87875 | 230.0 |
| d900c9a34aee539f | step_mid | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | step_mid | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | step_mid | raw | scan_multiscale | 0.05 | 0 | 0.93125 | 0.93 | 210.0 |
| d900c9a34aee539f | step_mid | raw | scan_multiscale | 0.005 | 0 | 0.8975 | 0.8975 | 220.5 |
| d900c9a34aee539f | step_mid | raw | mosum24 | 0.05 | 0 | 0.13875 | 0.13 | 23.0 |
| d900c9a34aee539f | step_mid | raw | mosum24 | 0.005 | 0 | 0.025 | 0.02375 | 20.0 |
| d900c9a34aee539f | step_mid | raw | mosum168 | 0.05 | 0 | 0.35875 | 0.35875 | 155.0 |
| d900c9a34aee539f | step_mid | raw | mosum168 | 0.005 | 0 | 0.29125 | 0.29125 | 155.0 |
| d900c9a34aee539f | step_mid | raw | ph_running | 0.05 | 0 | 0.38 | 0.38 | 325.0 |
| d900c9a34aee539f | step_mid | raw | ph_running | 0.005 | 0 | 0.325 | 0.325 | 347.0 |
| d900c9a34aee539f | step_mid | raw | clipped_cusum | 0.05 | 0 | 0.91625 | 0.91625 | 209.0 |
| d900c9a34aee539f | step_mid | raw | clipped_cusum | 0.005 | 0 | 0.865 | 0.865 | 226.5 |
| d900c9a34aee539f | step_mid | hour | cusum025 | 0.05 | 0 | 0.9175 | 0.9175 | 213.0 |
| d900c9a34aee539f | step_mid | hour | cusum025 | 0.005 | 0 | 0.8625 | 0.8625 | 227.0 |
| d900c9a34aee539f | step_mid | hour | cusum050 | 0.05 | 0 | 0.94375 | 0.9425 | 203.0 |
| d900c9a34aee539f | step_mid | hour | cusum050 | 0.005 | 0 | 0.8875 | 0.8875 | 222.5 |
| d900c9a34aee539f | step_mid | hour | ewma005 | 0.05 | 0 | 0.8975 | 0.8875 | 223.5 |
| d900c9a34aee539f | step_mid | hour | ewma005 | 0.005 | 0 | 0.7825 | 0.7825 | 243.0 |
| d900c9a34aee539f | step_mid | hour | ewma020 | 0.05 | 0 | 0.56375 | 0.55375 | 226.0 |
| d900c9a34aee539f | step_mid | hour | ewma020 | 0.005 | 0 | 0.1575 | 0.15625 | 225.0 |
| d900c9a34aee539f | step_mid | hour | mean24 | 0.05 | 0 | 0.86625 | 0.8575 | 228.5 |
| d900c9a34aee539f | step_mid | hour | mean24 | 0.005 | 0 | 0.585 | 0.585 | 243.0 |
| d900c9a34aee539f | step_mid | hour | mean168 | 0.05 | 0 | 0.9275 | 0.92375 | 212.0 |
| d900c9a34aee539f | step_mid | hour | mean168 | 0.005 | 0 | 0.88 | 0.87875 | 230.0 |
| d900c9a34aee539f | step_mid | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | step_mid | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | step_mid | hour | scan_multiscale | 0.05 | 0 | 0.93125 | 0.93 | 210.0 |
| d900c9a34aee539f | step_mid | hour | scan_multiscale | 0.005 | 0 | 0.8975 | 0.8975 | 221.0 |
| d900c9a34aee539f | step_mid | hour | mosum24 | 0.05 | 0 | 0.13875 | 0.13 | 23.0 |
| d900c9a34aee539f | step_mid | hour | mosum24 | 0.005 | 0 | 0.025 | 0.02375 | 19.0 |
| d900c9a34aee539f | step_mid | hour | mosum168 | 0.05 | 0 | 0.35875 | 0.35875 | 155.0 |
| d900c9a34aee539f | step_mid | hour | mosum168 | 0.005 | 0 | 0.29125 | 0.29125 | 155.0 |
| d900c9a34aee539f | step_mid | hour | ph_running | 0.05 | 0 | 0.38 | 0.38 | 325.0 |
| d900c9a34aee539f | step_mid | hour | ph_running | 0.005 | 0 | 0.325 | 0.325 | 347.5 |
| d900c9a34aee539f | step_mid | hour | clipped_cusum | 0.05 | 0 | 0.91625 | 0.91625 | 209.0 |
| d900c9a34aee539f | step_mid | hour | clipped_cusum | 0.005 | 0 | 0.865 | 0.865 | 227.0 |
| d900c9a34aee539f | step_mid | fourier_short | cusum025 | 0.05 | 0 | 0.91875 | 0.91875 | 213.0 |
| d900c9a34aee539f | step_mid | fourier_short | cusum025 | 0.005 | 0 | 0.8625 | 0.8625 | 227.5 |
| d900c9a34aee539f | step_mid | fourier_short | cusum050 | 0.05 | 0 | 0.94625 | 0.945 | 205.0 |
| d900c9a34aee539f | step_mid | fourier_short | cusum050 | 0.005 | 0 | 0.88375 | 0.88375 | 223.0 |
| d900c9a34aee539f | step_mid | fourier_short | ewma005 | 0.05 | 0 | 0.90125 | 0.89 | 223.5 |
| d900c9a34aee539f | step_mid | fourier_short | ewma005 | 0.005 | 0 | 0.77125 | 0.77125 | 252.0 |
| d900c9a34aee539f | step_mid | fourier_short | ewma020 | 0.05 | 0 | 0.56 | 0.55 | 228.5 |
| d900c9a34aee539f | step_mid | fourier_short | ewma020 | 0.005 | 0 | 0.16875 | 0.1675 | 221.0 |
| d900c9a34aee539f | step_mid | fourier_short | mean24 | 0.05 | 0 | 0.87 | 0.8575 | 229.5 |
| d900c9a34aee539f | step_mid | fourier_short | mean24 | 0.005 | 0 | 0.59875 | 0.5975 | 243.0 |
| d900c9a34aee539f | step_mid | fourier_short | mean168 | 0.05 | 0 | 0.9275 | 0.92375 | 212.0 |
| d900c9a34aee539f | step_mid | fourier_short | mean168 | 0.005 | 0 | 0.88 | 0.87875 | 230.0 |
| d900c9a34aee539f | step_mid | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | step_mid | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | step_mid | fourier_short | scan_multiscale | 0.05 | 0 | 0.93125 | 0.93 | 210.0 |
| d900c9a34aee539f | step_mid | fourier_short | scan_multiscale | 0.005 | 0 | 0.8975 | 0.8975 | 220.5 |
| d900c9a34aee539f | step_mid | fourier_short | mosum24 | 0.05 | 0 | 0.13625 | 0.12875 | 24.0 |
| d900c9a34aee539f | step_mid | fourier_short | mosum24 | 0.005 | 0 | 0.02 | 0.01875 | 19.0 |
| d900c9a34aee539f | step_mid | fourier_short | mosum168 | 0.05 | 0 | 0.35875 | 0.35875 | 155.0 |
| d900c9a34aee539f | step_mid | fourier_short | mosum168 | 0.005 | 0 | 0.29125 | 0.29125 | 155.0 |
| d900c9a34aee539f | step_mid | fourier_short | ph_running | 0.05 | 0 | 0.38125 | 0.38125 | 326.0 |
| d900c9a34aee539f | step_mid | fourier_short | ph_running | 0.005 | 0 | 0.33 | 0.33 | 346.0 |
| d900c9a34aee539f | step_mid | fourier_short | clipped_cusum | 0.05 | 0 | 0.91625 | 0.91625 | 209.0 |
| d900c9a34aee539f | step_mid | fourier_short | clipped_cusum | 0.005 | 0 | 0.865 | 0.865 | 227.0 |
| d900c9a34aee539f | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 1 | 0.9925 | 45.0 |
| d900c9a34aee539f | step_mid | fourier_covered | cusum025 | 0.005 | 0 | 1 | 1.0 | 66.0 |
| d900c9a34aee539f | step_mid | fourier_covered | cusum050 | 0.05 | 0 | 1 | 0.99 | 60.5 |
| d900c9a34aee539f | step_mid | fourier_covered | cusum050 | 0.005 | 0 | 0.995 | 0.995 | 93.0 |
| d900c9a34aee539f | step_mid | fourier_covered | ewma005 | 0.05 | 0 | 1 | 0.9925 | 53.0 |
| d900c9a34aee539f | step_mid | fourier_covered | ewma005 | 0.005 | 0 | 0.97625 | 0.975 | 116.5 |
| d900c9a34aee539f | step_mid | fourier_covered | ewma020 | 0.05 | 0 | 0.7025 | 0.6875 | 187.5 |
| d900c9a34aee539f | step_mid | fourier_covered | ewma020 | 0.005 | 0 | 0.1775 | 0.175 | 293.5 |
| d900c9a34aee539f | step_mid | fourier_covered | mean24 | 0.05 | 0 | 1 | 0.99125 | 59.0 |
| d900c9a34aee539f | step_mid | fourier_covered | mean24 | 0.005 | 0 | 0.85 | 0.85 | 150.5 |
| d900c9a34aee539f | step_mid | fourier_covered | mean168 | 0.05 | 0 | 1 | 0.995 | 70.0 |
| d900c9a34aee539f | step_mid | fourier_covered | mean168 | 0.005 | 0 | 1 | 1.0 | 92.0 |
| d900c9a34aee539f | step_mid | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | step_mid | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | step_mid | fourier_covered | scan_multiscale | 0.05 | 0 | 1 | 0.995 | 54.0 |
| d900c9a34aee539f | step_mid | fourier_covered | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 71.0 |
| d900c9a34aee539f | step_mid | fourier_covered | mosum24 | 0.05 | 0 | 0.155 | 0.1425 | 23.0 |
| d900c9a34aee539f | step_mid | fourier_covered | mosum24 | 0.005 | 0 | 0.01875 | 0.01875 | 20.0 |
| d900c9a34aee539f | step_mid | fourier_covered | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| d900c9a34aee539f | step_mid | fourier_covered | mosum168 | 0.005 | 0 | 0.95125 | 0.95125 | 155.0 |
| d900c9a34aee539f | step_mid | fourier_covered | ph_running | 0.05 | 0 | 1 | 1.0 | 76.0 |
| d900c9a34aee539f | step_mid | fourier_covered | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 130.0 |
| d900c9a34aee539f | step_mid | fourier_covered | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 44.0 |
| d900c9a34aee539f | step_mid | fourier_covered | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 63.0 |
| d900c9a34aee539f | step_mid | context | cusum025 | 0.05 | 0 | 1 | 0.9925 | 44.0 |
| d900c9a34aee539f | step_mid | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 63.0 |
| d900c9a34aee539f | step_mid | context | cusum050 | 0.05 | 0 | 1 | 0.9925 | 59.0 |
| d900c9a34aee539f | step_mid | context | cusum050 | 0.005 | 0 | 0.9975 | 0.9975 | 87.0 |
| d900c9a34aee539f | step_mid | context | ewma005 | 0.05 | 0 | 1 | 0.98875 | 52.0 |
| d900c9a34aee539f | step_mid | context | ewma005 | 0.005 | 0 | 0.9875 | 0.98625 | 105.0 |
| d900c9a34aee539f | step_mid | context | ewma020 | 0.05 | 0 | 0.75625 | 0.74125 | 191.0 |
| d900c9a34aee539f | step_mid | context | ewma020 | 0.005 | 0 | 0.205 | 0.20375 | 292.0 |
| d900c9a34aee539f | step_mid | context | mean24 | 0.05 | 0 | 0.9975 | 0.98875 | 60.0 |
| d900c9a34aee539f | step_mid | context | mean24 | 0.005 | 0 | 0.85625 | 0.85625 | 143.0 |
| d900c9a34aee539f | step_mid | context | mean168 | 0.05 | 0 | 1 | 0.99375 | 69.0 |
| d900c9a34aee539f | step_mid | context | mean168 | 0.005 | 0 | 1 | 1.0 | 92.0 |
| d900c9a34aee539f | step_mid | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | step_mid | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | step_mid | context | scan_multiscale | 0.05 | 0 | 1 | 0.99375 | 53.0 |
| d900c9a34aee539f | step_mid | context | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 70.0 |
| d900c9a34aee539f | step_mid | context | mosum24 | 0.05 | 0 | 0.15875 | 0.14875 | 23.0 |
| d900c9a34aee539f | step_mid | context | mosum24 | 0.005 | 0 | 0.02625 | 0.02625 | 19.0 |
| d900c9a34aee539f | step_mid | context | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| d900c9a34aee539f | step_mid | context | mosum168 | 0.005 | 0 | 0.955 | 0.955 | 155.0 |
| d900c9a34aee539f | step_mid | context | ph_running | 0.05 | 0 | 1 | 1.0 | 72.0 |
| d900c9a34aee539f | step_mid | context | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 120.0 |
| d900c9a34aee539f | step_mid | context | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 43.0 |
| d900c9a34aee539f | step_mid | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 60.0 |
| d900c9a34aee539f | step_mid | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.99125 | 45.0 |
| d900c9a34aee539f | step_mid | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 63.0 |
| d900c9a34aee539f | step_mid | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.99375 | 60.0 |
| d900c9a34aee539f | step_mid | oracle_profile | cusum050 | 0.005 | 0 | 0.99875 | 0.99875 | 86.0 |
| d900c9a34aee539f | step_mid | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.98875 | 53.0 |
| d900c9a34aee539f | step_mid | oracle_profile | ewma005 | 0.005 | 0 | 0.98625 | 0.985 | 105.0 |
| d900c9a34aee539f | step_mid | oracle_profile | ewma020 | 0.05 | 0 | 0.755 | 0.74 | 189.5 |
| d900c9a34aee539f | step_mid | oracle_profile | ewma020 | 0.005 | 0 | 0.2 | 0.19875 | 289.0 |
| d900c9a34aee539f | step_mid | oracle_profile | mean24 | 0.05 | 0 | 0.9975 | 0.98875 | 59.0 |
| d900c9a34aee539f | step_mid | oracle_profile | mean24 | 0.005 | 0 | 0.855 | 0.855 | 148.0 |
| d900c9a34aee539f | step_mid | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.995 | 69.0 |
| d900c9a34aee539f | step_mid | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 92.0 |
| d900c9a34aee539f | step_mid | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | step_mid | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | step_mid | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.99375 | 53.0 |
| d900c9a34aee539f | step_mid | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 70.0 |
| d900c9a34aee539f | step_mid | oracle_profile | mosum24 | 0.05 | 0 | 0.1625 | 0.1525 | 23.0 |
| d900c9a34aee539f | step_mid | oracle_profile | mosum24 | 0.005 | 0 | 0.0275 | 0.0275 | 19.0 |
| d900c9a34aee539f | step_mid | oracle_profile | mosum168 | 0.05 | 0 | 0.9975 | 0.9975 | 155.0 |
| d900c9a34aee539f | step_mid | oracle_profile | mosum168 | 0.005 | 0 | 0.95375 | 0.95375 | 155.0 |
| d900c9a34aee539f | step_mid | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 72.0 |
| d900c9a34aee539f | step_mid | oracle_profile | ph_running | 0.005 | 0 | 0.99875 | 0.99875 | 118.0 |
| d900c9a34aee539f | step_mid | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 43.0 |
| d900c9a34aee539f | step_mid | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 59.0 |
| d900c9a34aee539f | ramp | raw | cusum025 | 0.05 | 0 | 0.86 | 0.86 | 305.0 |
| d900c9a34aee539f | ramp | raw | cusum025 | 0.005 | 0 | 0.78625 | 0.78625 | 328.0 |
| d900c9a34aee539f | ramp | raw | cusum050 | 0.05 | 0 | 0.8675 | 0.86375 | 298.0 |
| d900c9a34aee539f | ramp | raw | cusum050 | 0.005 | 0 | 0.79125 | 0.79125 | 318.0 |
| d900c9a34aee539f | ramp | raw | ewma005 | 0.05 | 0 | 0.81875 | 0.81125 | 314.0 |
| d900c9a34aee539f | ramp | raw | ewma005 | 0.005 | 0 | 0.66625 | 0.66625 | 364.0 |
| d900c9a34aee539f | ramp | raw | ewma020 | 0.05 | 0 | 0.61125 | 0.60375 | 391.0 |
| d900c9a34aee539f | ramp | raw | ewma020 | 0.005 | 0 | 0.29625 | 0.295 | 448.0 |
| d900c9a34aee539f | ramp | raw | mean24 | 0.05 | 0 | 0.7675 | 0.75875 | 335.0 |
| d900c9a34aee539f | ramp | raw | mean24 | 0.005 | 0 | 0.61125 | 0.61 | 386.5 |
| d900c9a34aee539f | ramp | raw | mean168 | 0.05 | 0 | 0.835 | 0.83 | 303.0 |
| d900c9a34aee539f | ramp | raw | mean168 | 0.005 | 0 | 0.775 | 0.77375 | 317.0 |
| d900c9a34aee539f | ramp | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | ramp | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | ramp | raw | scan_multiscale | 0.05 | 0 | 0.88625 | 0.88375 | 292.0 |
| d900c9a34aee539f | ramp | raw | scan_multiscale | 0.005 | 0 | 0.82 | 0.82 | 312.5 |
| d900c9a34aee539f | ramp | raw | mosum24 | 0.05 | 0 | 0.06875 | 0.06375 | 328.0 |
| d900c9a34aee539f | ramp | raw | mosum24 | 0.005 | 0 | 0.0025 | 0.0025 | 339.0 |
| d900c9a34aee539f | ramp | raw | mosum168 | 0.05 | 0 | 0.645 | 0.645 | 294.0 |
| d900c9a34aee539f | ramp | raw | mosum168 | 0.005 | 0 | 0.5175 | 0.5175 | 323.0 |
| d900c9a34aee539f | ramp | raw | ph_running | 0.05 | 0 | 0.4825 | 0.4825 | 349.0 |
| d900c9a34aee539f | ramp | raw | ph_running | 0.005 | 0 | 0.4325 | 0.4325 | 370.5 |
| d900c9a34aee539f | ramp | raw | clipped_cusum | 0.05 | 0 | 0.86125 | 0.86125 | 305.0 |
| d900c9a34aee539f | ramp | raw | clipped_cusum | 0.005 | 0 | 0.79 | 0.79 | 327.0 |
| d900c9a34aee539f | ramp | hour | cusum025 | 0.05 | 0 | 0.86125 | 0.86125 | 304.0 |
| d900c9a34aee539f | ramp | hour | cusum025 | 0.005 | 0 | 0.7875 | 0.7875 | 328.0 |
| d900c9a34aee539f | ramp | hour | cusum050 | 0.05 | 0 | 0.8675 | 0.86375 | 297.0 |
| d900c9a34aee539f | ramp | hour | cusum050 | 0.005 | 0 | 0.79125 | 0.79125 | 318.0 |
| d900c9a34aee539f | ramp | hour | ewma005 | 0.05 | 0 | 0.81625 | 0.80875 | 314.0 |
| d900c9a34aee539f | ramp | hour | ewma005 | 0.005 | 0 | 0.67375 | 0.67375 | 361.0 |
| d900c9a34aee539f | ramp | hour | ewma020 | 0.05 | 0 | 0.61 | 0.6025 | 389.5 |
| d900c9a34aee539f | ramp | hour | ewma020 | 0.005 | 0 | 0.28875 | 0.2875 | 448.0 |
| d900c9a34aee539f | ramp | hour | mean24 | 0.05 | 0 | 0.76625 | 0.7575 | 335.0 |
| d900c9a34aee539f | ramp | hour | mean24 | 0.005 | 0 | 0.6125 | 0.61125 | 385.0 |
| d900c9a34aee539f | ramp | hour | mean168 | 0.05 | 0 | 0.835 | 0.83 | 303.0 |
| d900c9a34aee539f | ramp | hour | mean168 | 0.005 | 0 | 0.775 | 0.77375 | 317.0 |
| d900c9a34aee539f | ramp | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | ramp | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | ramp | hour | scan_multiscale | 0.05 | 0 | 0.88625 | 0.88375 | 292.0 |
| d900c9a34aee539f | ramp | hour | scan_multiscale | 0.005 | 0 | 0.82 | 0.82 | 312.5 |
| d900c9a34aee539f | ramp | hour | mosum24 | 0.05 | 0 | 0.06875 | 0.06375 | 328.0 |
| d900c9a34aee539f | ramp | hour | mosum24 | 0.005 | 0 | 0.0025 | 0.0025 | 339.0 |
| d900c9a34aee539f | ramp | hour | mosum168 | 0.05 | 0 | 0.64625 | 0.64625 | 294.0 |
| d900c9a34aee539f | ramp | hour | mosum168 | 0.005 | 0 | 0.5175 | 0.5175 | 323.0 |
| d900c9a34aee539f | ramp | hour | ph_running | 0.05 | 0 | 0.4825 | 0.4825 | 349.0 |
| d900c9a34aee539f | ramp | hour | ph_running | 0.005 | 0 | 0.4325 | 0.4325 | 370.5 |
| d900c9a34aee539f | ramp | hour | clipped_cusum | 0.05 | 0 | 0.86125 | 0.86125 | 305.0 |
| d900c9a34aee539f | ramp | hour | clipped_cusum | 0.005 | 0 | 0.79 | 0.79 | 327.5 |
| d900c9a34aee539f | ramp | fourier_short | cusum025 | 0.05 | 0 | 0.86125 | 0.86125 | 305.0 |
| d900c9a34aee539f | ramp | fourier_short | cusum025 | 0.005 | 0 | 0.79125 | 0.79125 | 328.0 |
| d900c9a34aee539f | ramp | fourier_short | cusum050 | 0.05 | 0 | 0.86625 | 0.86375 | 299.0 |
| d900c9a34aee539f | ramp | fourier_short | cusum050 | 0.005 | 0 | 0.7875 | 0.7875 | 318.5 |
| d900c9a34aee539f | ramp | fourier_short | ewma005 | 0.05 | 0 | 0.81 | 0.8025 | 315.0 |
| d900c9a34aee539f | ramp | fourier_short | ewma005 | 0.005 | 0 | 0.66625 | 0.66625 | 364.0 |
| d900c9a34aee539f | ramp | fourier_short | ewma020 | 0.05 | 0 | 0.6075 | 0.6 | 392.5 |
| d900c9a34aee539f | ramp | fourier_short | ewma020 | 0.005 | 0 | 0.3 | 0.29875 | 448.0 |
| d900c9a34aee539f | ramp | fourier_short | mean24 | 0.05 | 0 | 0.77 | 0.75875 | 333.0 |
| d900c9a34aee539f | ramp | fourier_short | mean24 | 0.005 | 0 | 0.6075 | 0.60625 | 383.0 |
| d900c9a34aee539f | ramp | fourier_short | mean168 | 0.05 | 0 | 0.835 | 0.83 | 303.0 |
| d900c9a34aee539f | ramp | fourier_short | mean168 | 0.005 | 0 | 0.775 | 0.77375 | 317.0 |
| d900c9a34aee539f | ramp | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | ramp | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | ramp | fourier_short | scan_multiscale | 0.05 | 0 | 0.88625 | 0.88375 | 292.0 |
| d900c9a34aee539f | ramp | fourier_short | scan_multiscale | 0.005 | 0 | 0.82 | 0.82 | 312.5 |
| d900c9a34aee539f | ramp | fourier_short | mosum24 | 0.05 | 0 | 0.075 | 0.07 | 325.5 |
| d900c9a34aee539f | ramp | fourier_short | mosum24 | 0.005 | 0 | 0.00125 | 0.00125 | 176.0 |
| d900c9a34aee539f | ramp | fourier_short | mosum168 | 0.05 | 0 | 0.645 | 0.645 | 294.0 |
| d900c9a34aee539f | ramp | fourier_short | mosum168 | 0.005 | 0 | 0.5175 | 0.5175 | 323.0 |
| d900c9a34aee539f | ramp | fourier_short | ph_running | 0.05 | 0 | 0.48375 | 0.48375 | 348.0 |
| d900c9a34aee539f | ramp | fourier_short | ph_running | 0.005 | 0 | 0.4325 | 0.4325 | 368.0 |
| d900c9a34aee539f | ramp | fourier_short | clipped_cusum | 0.05 | 0 | 0.85875 | 0.85875 | 305.0 |
| d900c9a34aee539f | ramp | fourier_short | clipped_cusum | 0.005 | 0 | 0.79 | 0.79 | 328.0 |
| d900c9a34aee539f | ramp | fourier_covered | cusum025 | 0.05 | 0 | 1 | 0.99375 | 205.0 |
| d900c9a34aee539f | ramp | fourier_covered | cusum025 | 0.005 | 0 | 1 | 1.0 | 238.0 |
| d900c9a34aee539f | ramp | fourier_covered | cusum050 | 0.05 | 0 | 1 | 0.98875 | 268.0 |
| d900c9a34aee539f | ramp | fourier_covered | cusum050 | 0.005 | 0 | 1 | 1.0 | 303.5 |
| d900c9a34aee539f | ramp | fourier_covered | ewma005 | 0.05 | 0 | 1 | 0.99375 | 241.0 |
| d900c9a34aee539f | ramp | fourier_covered | ewma005 | 0.005 | 0 | 1 | 1.0 | 310.0 |
| d900c9a34aee539f | ramp | fourier_covered | ewma020 | 0.05 | 0 | 0.9625 | 0.94875 | 381.0 |
| d900c9a34aee539f | ramp | fourier_covered | ewma020 | 0.005 | 0 | 0.48 | 0.47875 | 462.0 |
| d900c9a34aee539f | ramp | fourier_covered | mean24 | 0.05 | 0 | 1 | 0.99625 | 263.0 |
| d900c9a34aee539f | ramp | fourier_covered | mean24 | 0.005 | 0 | 0.99875 | 0.99875 | 347.0 |
| d900c9a34aee539f | ramp | fourier_covered | mean168 | 0.05 | 0 | 1 | 0.99375 | 190.0 |
| d900c9a34aee539f | ramp | fourier_covered | mean168 | 0.005 | 0 | 1 | 1.0 | 227.0 |
| d900c9a34aee539f | ramp | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | ramp | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | ramp | fourier_covered | scan_multiscale | 0.05 | 0 | 1 | 0.99625 | 215.0 |
| d900c9a34aee539f | ramp | fourier_covered | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 251.0 |
| d900c9a34aee539f | ramp | fourier_covered | mosum24 | 0.05 | 0 | 0.0675 | 0.06125 | 323.0 |
| d900c9a34aee539f | ramp | fourier_covered | mosum24 | 0.005 | 0 | 0.00375 | 0.00375 | 199.0 |
| d900c9a34aee539f | ramp | fourier_covered | mosum168 | 0.05 | 0 | 1 | 1.0 | 221.0 |
| d900c9a34aee539f | ramp | fourier_covered | mosum168 | 0.005 | 0 | 0.975 | 0.975 | 285.0 |
| d900c9a34aee539f | ramp | fourier_covered | ph_running | 0.05 | 0 | 1 | 1.0 | 215.5 |
| d900c9a34aee539f | ramp | fourier_covered | ph_running | 0.005 | 0 | 1 | 1.0 | 275.0 |
| d900c9a34aee539f | ramp | fourier_covered | clipped_cusum | 0.05 | 0 | 1 | 0.99375 | 205.0 |
| d900c9a34aee539f | ramp | fourier_covered | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 236.0 |
| d900c9a34aee539f | ramp | context | cusum025 | 0.05 | 0 | 1 | 0.99125 | 203.0 |
| d900c9a34aee539f | ramp | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 234.0 |
| d900c9a34aee539f | ramp | context | cusum050 | 0.05 | 0 | 1 | 0.9925 | 267.5 |
| d900c9a34aee539f | ramp | context | cusum050 | 0.005 | 0 | 1 | 0.99875 | 301.0 |
| d900c9a34aee539f | ramp | context | ewma005 | 0.05 | 0 | 1 | 0.9925 | 240.0 |
| d900c9a34aee539f | ramp | context | ewma005 | 0.005 | 0 | 1 | 1.0 | 303.0 |
| d900c9a34aee539f | ramp | context | ewma020 | 0.05 | 0 | 0.97 | 0.95625 | 378.0 |
| d900c9a34aee539f | ramp | context | ewma020 | 0.005 | 0 | 0.495 | 0.49375 | 458.0 |
| d900c9a34aee539f | ramp | context | mean24 | 0.05 | 0 | 1 | 0.9975 | 265.0 |
| d900c9a34aee539f | ramp | context | mean24 | 0.005 | 0 | 0.99875 | 0.99875 | 341.0 |
| d900c9a34aee539f | ramp | context | mean168 | 0.05 | 0 | 1 | 0.995 | 191.0 |
| d900c9a34aee539f | ramp | context | mean168 | 0.005 | 0 | 1 | 1.0 | 229.0 |
| d900c9a34aee539f | ramp | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | ramp | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | ramp | context | scan_multiscale | 0.05 | 0 | 1 | 0.9975 | 215.0 |
| d900c9a34aee539f | ramp | context | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 249.0 |
| d900c9a34aee539f | ramp | context | mosum24 | 0.05 | 0 | 0.07 | 0.06125 | 348.0 |
| d900c9a34aee539f | ramp | context | mosum24 | 0.005 | 0 | 0.00125 | 0.00125 | 199.0 |
| d900c9a34aee539f | ramp | context | mosum168 | 0.05 | 0 | 1 | 1.0 | 220.0 |
| d900c9a34aee539f | ramp | context | mosum168 | 0.005 | 0 | 0.96625 | 0.96625 | 287.0 |
| d900c9a34aee539f | ramp | context | ph_running | 0.05 | 0 | 1 | 1.0 | 212.0 |
| d900c9a34aee539f | ramp | context | ph_running | 0.005 | 0 | 1 | 1.0 | 264.5 |
| d900c9a34aee539f | ramp | context | clipped_cusum | 0.05 | 0 | 1 | 0.99375 | 203.0 |
| d900c9a34aee539f | ramp | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 232.0 |
| d900c9a34aee539f | ramp | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.99 | 203.0 |
| d900c9a34aee539f | ramp | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 234.0 |
| d900c9a34aee539f | ramp | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.9925 | 267.0 |
| d900c9a34aee539f | ramp | oracle_profile | cusum050 | 0.005 | 0 | 1 | 0.99875 | 298.0 |
| d900c9a34aee539f | ramp | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.9925 | 241.0 |
| d900c9a34aee539f | ramp | oracle_profile | ewma005 | 0.005 | 0 | 1 | 1.0 | 302.5 |
| d900c9a34aee539f | ramp | oracle_profile | ewma020 | 0.05 | 0 | 0.97125 | 0.9575 | 378.5 |
| d900c9a34aee539f | ramp | oracle_profile | ewma020 | 0.005 | 0 | 0.49875 | 0.4975 | 458.0 |
| d900c9a34aee539f | ramp | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.9975 | 264.0 |
| d900c9a34aee539f | ramp | oracle_profile | mean24 | 0.005 | 0 | 0.99875 | 0.99875 | 343.0 |
| d900c9a34aee539f | ramp | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.99375 | 191.0 |
| d900c9a34aee539f | ramp | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 229.0 |
| d900c9a34aee539f | ramp | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | ramp | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| d900c9a34aee539f | ramp | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.9975 | 212.0 |
| d900c9a34aee539f | ramp | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 250.0 |
| d900c9a34aee539f | ramp | oracle_profile | mosum24 | 0.05 | 0 | 0.0725 | 0.06375 | 341.0 |
| d900c9a34aee539f | ramp | oracle_profile | mosum24 | 0.005 | 0 | 0.00125 | 0.00125 | 199.0 |
| d900c9a34aee539f | ramp | oracle_profile | mosum168 | 0.05 | 0 | 1 | 1.0 | 220.0 |
| d900c9a34aee539f | ramp | oracle_profile | mosum168 | 0.005 | 0 | 0.97 | 0.97 | 287.0 |
| d900c9a34aee539f | ramp | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 211.0 |
| d900c9a34aee539f | ramp | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 264.0 |
| d900c9a34aee539f | ramp | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 202.0 |
| d900c9a34aee539f | ramp | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 231.5 |
| 00096f41b8f6dc64 | step_mid | raw | cusum025 | 0.05 | 0 | 1 | 0.9825 | 81.0 |
| 00096f41b8f6dc64 | step_mid | raw | cusum025 | 0.005 | 0 | 1 | 0.99875 | 95.0 |
| 00096f41b8f6dc64 | step_mid | raw | cusum050 | 0.05 | 0 | 1 | 0.98375 | 82.0 |
| 00096f41b8f6dc64 | step_mid | raw | cusum050 | 0.005 | 0 | 1 | 0.995 | 97.5 |
| 00096f41b8f6dc64 | step_mid | raw | ewma005 | 0.05 | 0 | 1 | 0.97875 | 85.0 |
| 00096f41b8f6dc64 | step_mid | raw | ewma005 | 0.005 | 0 | 0.98125 | 0.97625 | 123.0 |
| 00096f41b8f6dc64 | step_mid | raw | ewma020 | 0.05 | 0 | 0.66375 | 0.645 | 209.0 |
| 00096f41b8f6dc64 | step_mid | raw | ewma020 | 0.005 | 0 | 0.15125 | 0.15 | 241.5 |
| 00096f41b8f6dc64 | step_mid | raw | mean24 | 0.05 | 0 | 0.99875 | 0.98 | 93.0 |
| 00096f41b8f6dc64 | step_mid | raw | mean24 | 0.005 | 0 | 0.8625 | 0.85875 | 150.0 |
| 00096f41b8f6dc64 | step_mid | raw | mean168 | 0.05 | 0 | 1 | 0.99125 | 61.0 |
| 00096f41b8f6dc64 | step_mid | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 80.0 |
| 00096f41b8f6dc64 | step_mid | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | step_mid | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | step_mid | raw | scan_multiscale | 0.05 | 0 | 1 | 0.9825 | 82.0 |
| 00096f41b8f6dc64 | step_mid | raw | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 94.5 |
| 00096f41b8f6dc64 | step_mid | raw | mosum24 | 0.05 | 0 | 0.12875 | 0.12 | 21.0 |
| 00096f41b8f6dc64 | step_mid | raw | mosum24 | 0.005 | 0 | 0.0375 | 0.0375 | 22.5 |
| 00096f41b8f6dc64 | step_mid | raw | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| 00096f41b8f6dc64 | step_mid | raw | mosum168 | 0.005 | 0 | 0.99625 | 0.99625 | 155.0 |
| 00096f41b8f6dc64 | step_mid | raw | ph_running | 0.05 | 0 | 0.99 | 0.985 | 155.0 |
| 00096f41b8f6dc64 | step_mid | raw | ph_running | 0.005 | 0 | 0.90375 | 0.90375 | 223.0 |
| 00096f41b8f6dc64 | step_mid | raw | clipped_cusum | 0.05 | 0 | 1 | 0.9825 | 80.0 |
| 00096f41b8f6dc64 | step_mid | raw | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 93.0 |
| 00096f41b8f6dc64 | step_mid | hour | cusum025 | 0.05 | 0 | 1 | 0.98 | 79.0 |
| 00096f41b8f6dc64 | step_mid | hour | cusum025 | 0.005 | 0 | 1 | 1.0 | 91.0 |
| 00096f41b8f6dc64 | step_mid | hour | cusum050 | 0.05 | 0 | 1 | 0.98375 | 79.0 |
| 00096f41b8f6dc64 | step_mid | hour | cusum050 | 0.005 | 0 | 1 | 1.0 | 94.0 |
| 00096f41b8f6dc64 | step_mid | hour | ewma005 | 0.05 | 0 | 1 | 0.97 | 83.0 |
| 00096f41b8f6dc64 | step_mid | hour | ewma005 | 0.005 | 0 | 0.96375 | 0.96125 | 136.0 |
| 00096f41b8f6dc64 | step_mid | hour | ewma020 | 0.05 | 0 | 0.7275 | 0.70875 | 180.0 |
| 00096f41b8f6dc64 | step_mid | hour | ewma020 | 0.005 | 0 | 0.115 | 0.11375 | 321.0 |
| 00096f41b8f6dc64 | step_mid | hour | mean24 | 0.05 | 0 | 0.99875 | 0.9825 | 93.0 |
| 00096f41b8f6dc64 | step_mid | hour | mean24 | 0.005 | 0 | 0.8725 | 0.86875 | 146.0 |
| 00096f41b8f6dc64 | step_mid | hour | mean168 | 0.05 | 0 | 1 | 0.99 | 61.0 |
| 00096f41b8f6dc64 | step_mid | hour | mean168 | 0.005 | 0 | 1 | 1.0 | 80.0 |
| 00096f41b8f6dc64 | step_mid | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | step_mid | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | step_mid | hour | scan_multiscale | 0.05 | 0 | 1 | 0.98125 | 81.0 |
| 00096f41b8f6dc64 | step_mid | hour | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 94.0 |
| 00096f41b8f6dc64 | step_mid | hour | mosum24 | 0.05 | 0 | 0.125 | 0.11625 | 21.0 |
| 00096f41b8f6dc64 | step_mid | hour | mosum24 | 0.005 | 0 | 0.04 | 0.04 | 22.0 |
| 00096f41b8f6dc64 | step_mid | hour | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| 00096f41b8f6dc64 | step_mid | hour | mosum168 | 0.005 | 0 | 0.99625 | 0.99625 | 155.0 |
| 00096f41b8f6dc64 | step_mid | hour | ph_running | 0.05 | 0 | 0.98875 | 0.985 | 158.5 |
| 00096f41b8f6dc64 | step_mid | hour | ph_running | 0.005 | 0 | 0.93 | 0.93 | 213.5 |
| 00096f41b8f6dc64 | step_mid | hour | clipped_cusum | 0.05 | 0 | 1 | 0.97875 | 79.0 |
| 00096f41b8f6dc64 | step_mid | hour | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 91.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | cusum025 | 0.05 | 0 | 1 | 0.985 | 39.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | cusum025 | 0.005 | 0 | 1 | 0.99875 | 52.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | cusum050 | 0.05 | 0 | 1 | 0.9875 | 47.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | cusum050 | 0.005 | 0 | 1 | 1.0 | 62.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | ewma005 | 0.05 | 0 | 1 | 0.9825 | 44.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | ewma005 | 0.005 | 0 | 0.99875 | 0.99875 | 82.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | ewma020 | 0.05 | 0 | 0.8075 | 0.79375 | 173.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | ewma020 | 0.005 | 0 | 0.2275 | 0.22375 | 234.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | mean24 | 0.05 | 0 | 0.99875 | 0.985 | 46.5 |
| 00096f41b8f6dc64 | step_mid | fourier_short | mean24 | 0.005 | 0 | 0.9525 | 0.9525 | 118.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | mean168 | 0.05 | 0 | 1 | 0.9925 | 61.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | mean168 | 0.005 | 0 | 1 | 1.0 | 80.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | scan_multiscale | 0.05 | 0 | 1 | 0.98875 | 44.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 64.5 |
| 00096f41b8f6dc64 | step_mid | fourier_short | mosum24 | 0.05 | 0 | 0.21 | 0.19625 | 21.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | mosum24 | 0.005 | 0 | 0.0525 | 0.05125 | 22.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | mosum168 | 0.005 | 0 | 0.99625 | 0.99625 | 155.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | ph_running | 0.05 | 0 | 1 | 1.0 | 62.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | ph_running | 0.005 | 0 | 1 | 1.0 | 102.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | clipped_cusum | 0.05 | 0 | 1 | 0.98375 | 37.0 |
| 00096f41b8f6dc64 | step_mid | fourier_short | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 51.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | cusum025 | 0.05 | 0 | 1 | 0.985 | 39.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | cusum025 | 0.005 | 0 | 1 | 0.99875 | 52.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | cusum050 | 0.05 | 0 | 1 | 0.9875 | 47.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | cusum050 | 0.005 | 0 | 1 | 1.0 | 62.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | ewma005 | 0.05 | 0 | 1 | 0.9825 | 44.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | ewma005 | 0.005 | 0 | 0.99875 | 0.99875 | 82.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | ewma020 | 0.05 | 0 | 0.8075 | 0.79375 | 173.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | ewma020 | 0.005 | 0 | 0.2275 | 0.22375 | 234.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | mean24 | 0.05 | 0 | 0.99875 | 0.985 | 46.5 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | mean24 | 0.005 | 0 | 0.9525 | 0.9525 | 118.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | mean168 | 0.05 | 0 | 1 | 0.9925 | 61.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | mean168 | 0.005 | 0 | 1 | 1.0 | 80.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | scan_multiscale | 0.05 | 0 | 1 | 0.98875 | 44.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 64.5 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | mosum24 | 0.05 | 0 | 0.21 | 0.19625 | 21.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | mosum24 | 0.005 | 0 | 0.0525 | 0.05125 | 22.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | mosum168 | 0.005 | 0 | 0.99625 | 0.99625 | 155.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | ph_running | 0.05 | 0 | 1 | 1.0 | 62.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | ph_running | 0.005 | 0 | 1 | 1.0 | 102.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | clipped_cusum | 0.05 | 0 | 1 | 0.98375 | 37.0 |
| 00096f41b8f6dc64 | step_mid | fourier_covered | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 51.0 |
| 00096f41b8f6dc64 | step_mid | context | cusum025 | 0.05 | 0 | 1 | 0.98 | 38.0 |
| 00096f41b8f6dc64 | step_mid | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 53.0 |
| 00096f41b8f6dc64 | step_mid | context | cusum050 | 0.05 | 0 | 1 | 0.98625 | 46.0 |
| 00096f41b8f6dc64 | step_mid | context | cusum050 | 0.005 | 0 | 1 | 0.99875 | 63.0 |
| 00096f41b8f6dc64 | step_mid | context | ewma005 | 0.05 | 0 | 1 | 0.98375 | 43.0 |
| 00096f41b8f6dc64 | step_mid | context | ewma005 | 0.005 | 0 | 0.9975 | 0.9975 | 78.0 |
| 00096f41b8f6dc64 | step_mid | context | ewma020 | 0.05 | 0 | 0.8225 | 0.80625 | 168.0 |
| 00096f41b8f6dc64 | step_mid | context | ewma020 | 0.005 | 0 | 0.2475 | 0.245 | 237.5 |
| 00096f41b8f6dc64 | step_mid | context | mean24 | 0.05 | 0 | 1 | 0.98625 | 44.0 |
| 00096f41b8f6dc64 | step_mid | context | mean24 | 0.005 | 0 | 0.98 | 0.97875 | 101.0 |
| 00096f41b8f6dc64 | step_mid | context | mean168 | 0.05 | 0 | 1 | 0.9925 | 60.0 |
| 00096f41b8f6dc64 | step_mid | context | mean168 | 0.005 | 0 | 1 | 1.0 | 80.0 |
| 00096f41b8f6dc64 | step_mid | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | step_mid | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | step_mid | context | scan_multiscale | 0.05 | 0 | 1 | 0.98625 | 43.0 |
| 00096f41b8f6dc64 | step_mid | context | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 62.0 |
| 00096f41b8f6dc64 | step_mid | context | mosum24 | 0.05 | 0 | 0.235 | 0.2225 | 21.0 |
| 00096f41b8f6dc64 | step_mid | context | mosum24 | 0.005 | 0 | 0.03125 | 0.03125 | 21.0 |
| 00096f41b8f6dc64 | step_mid | context | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| 00096f41b8f6dc64 | step_mid | context | mosum168 | 0.005 | 0 | 0.99375 | 0.99375 | 155.0 |
| 00096f41b8f6dc64 | step_mid | context | ph_running | 0.05 | 0 | 1 | 1.0 | 61.0 |
| 00096f41b8f6dc64 | step_mid | context | ph_running | 0.005 | 0 | 1 | 1.0 | 95.0 |
| 00096f41b8f6dc64 | step_mid | context | clipped_cusum | 0.05 | 0 | 1 | 0.9825 | 36.0 |
| 00096f41b8f6dc64 | step_mid | context | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 51.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.98125 | 37.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 54.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.98625 | 46.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | cusum050 | 0.005 | 0 | 1 | 0.99875 | 63.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.985 | 42.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | ewma005 | 0.005 | 0 | 0.9975 | 0.9975 | 79.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | ewma020 | 0.05 | 0 | 0.8175 | 0.80125 | 168.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | ewma020 | 0.005 | 0 | 0.245 | 0.2425 | 242.5 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.98875 | 44.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | mean24 | 0.005 | 0 | 0.9725 | 0.9725 | 115.5 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.9925 | 60.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 80.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.98625 | 43.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 62.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | mosum24 | 0.05 | 0 | 0.23 | 0.21875 | 21.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | mosum24 | 0.005 | 0 | 0.03125 | 0.03125 | 21.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | mosum168 | 0.05 | 0 | 0.99875 | 0.99875 | 155.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | mosum168 | 0.005 | 0 | 0.99375 | 0.99375 | 155.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 61.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 96.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.9825 | 36.0 |
| 00096f41b8f6dc64 | step_mid | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 52.0 |
| 00096f41b8f6dc64 | null | raw | cusum025 | 0.05 | 0.052667 | 0.052667 |  |  |
| 00096f41b8f6dc64 | null | raw | cusum025 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 00096f41b8f6dc64 | null | raw | cusum050 | 0.05 | 0.051 | 0.051 |  |  |
| 00096f41b8f6dc64 | null | raw | cusum050 | 0.005 | 0.007 | 0.007 |  |  |
| 00096f41b8f6dc64 | null | raw | ewma005 | 0.05 | 0.049667 | 0.049667 |  |  |
| 00096f41b8f6dc64 | null | raw | ewma005 | 0.005 | 0.0056667 | 0.0056667 |  |  |
| 00096f41b8f6dc64 | null | raw | ewma020 | 0.05 | 0.055667 | 0.055667 |  |  |
| 00096f41b8f6dc64 | null | raw | ewma020 | 0.005 | 0.004 | 0.004 |  |  |
| 00096f41b8f6dc64 | null | raw | mean24 | 0.05 | 0.059333 | 0.059333 |  |  |
| 00096f41b8f6dc64 | null | raw | mean24 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| 00096f41b8f6dc64 | null | raw | mean168 | 0.05 | 0.043333 | 0.043333 |  |  |
| 00096f41b8f6dc64 | null | raw | mean168 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 00096f41b8f6dc64 | null | raw | mean672 | 0.05 | 0.051 | 0.051 |  |  |
| 00096f41b8f6dc64 | null | raw | mean672 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 00096f41b8f6dc64 | null | raw | scan_multiscale | 0.05 | 0.053667 | 0.053667 |  |  |
| 00096f41b8f6dc64 | null | raw | scan_multiscale | 0.005 | 0.006 | 0.006 |  |  |
| 00096f41b8f6dc64 | null | raw | mosum24 | 0.05 | 0.050333 | 0.050333 |  |  |
| 00096f41b8f6dc64 | null | raw | mosum24 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| 00096f41b8f6dc64 | null | raw | mosum168 | 0.05 | 0.051 | 0.051 |  |  |
| 00096f41b8f6dc64 | null | raw | mosum168 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| 00096f41b8f6dc64 | null | raw | ph_running | 0.05 | 0.052 | 0.052 |  |  |
| 00096f41b8f6dc64 | null | raw | ph_running | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 00096f41b8f6dc64 | null | raw | clipped_cusum | 0.05 | 0.053667 | 0.053667 |  |  |
| 00096f41b8f6dc64 | null | raw | clipped_cusum | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 00096f41b8f6dc64 | null | hour | cusum025 | 0.05 | 0.056333 | 0.056333 |  |  |
| 00096f41b8f6dc64 | null | hour | cusum025 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| 00096f41b8f6dc64 | null | hour | cusum050 | 0.05 | 0.046667 | 0.046667 |  |  |
| 00096f41b8f6dc64 | null | hour | cusum050 | 0.005 | 0.006 | 0.006 |  |  |
| 00096f41b8f6dc64 | null | hour | ewma005 | 0.05 | 0.057 | 0.057 |  |  |
| 00096f41b8f6dc64 | null | hour | ewma005 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 00096f41b8f6dc64 | null | hour | ewma020 | 0.05 | 0.051 | 0.051 |  |  |
| 00096f41b8f6dc64 | null | hour | ewma020 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 00096f41b8f6dc64 | null | hour | mean24 | 0.05 | 0.061333 | 0.061333 |  |  |
| 00096f41b8f6dc64 | null | hour | mean24 | 0.005 | 0.0093333 | 0.0093333 |  |  |
| 00096f41b8f6dc64 | null | hour | mean168 | 0.05 | 0.042333 | 0.042333 |  |  |
| 00096f41b8f6dc64 | null | hour | mean168 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 00096f41b8f6dc64 | null | hour | mean672 | 0.05 | 0.051333 | 0.051333 |  |  |
| 00096f41b8f6dc64 | null | hour | mean672 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 00096f41b8f6dc64 | null | hour | scan_multiscale | 0.05 | 0.051667 | 0.051667 |  |  |
| 00096f41b8f6dc64 | null | hour | scan_multiscale | 0.005 | 0.0066667 | 0.0066667 |  |  |
| 00096f41b8f6dc64 | null | hour | mosum24 | 0.05 | 0.05 | 0.05 |  |  |
| 00096f41b8f6dc64 | null | hour | mosum24 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| 00096f41b8f6dc64 | null | hour | mosum168 | 0.05 | 0.051667 | 0.051667 |  |  |
| 00096f41b8f6dc64 | null | hour | mosum168 | 0.005 | 0.0076667 | 0.0076667 |  |  |
| 00096f41b8f6dc64 | null | hour | ph_running | 0.05 | 0.049333 | 0.049333 |  |  |
| 00096f41b8f6dc64 | null | hour | ph_running | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 00096f41b8f6dc64 | null | hour | clipped_cusum | 0.05 | 0.054667 | 0.054667 |  |  |
| 00096f41b8f6dc64 | null | hour | clipped_cusum | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | cusum025 | 0.05 | 0.046667 | 0.046667 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | cusum025 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | cusum050 | 0.05 | 0.048667 | 0.048667 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | cusum050 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | ewma005 | 0.05 | 0.041 | 0.041 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | ewma005 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | ewma020 | 0.05 | 0.043 | 0.043 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | ewma020 | 0.005 | 0.003 | 0.003 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | mean24 | 0.05 | 0.053333 | 0.053333 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | mean24 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | mean168 | 0.05 | 0.041 | 0.041 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | mean168 | 0.005 | 0.003 | 0.003 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | mean672 | 0.05 | 0.052667 | 0.052667 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | mean672 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | scan_multiscale | 0.05 | 0.053667 | 0.053667 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | scan_multiscale | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | mosum24 | 0.05 | 0.060333 | 0.060333 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | mosum24 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | mosum168 | 0.05 | 0.049667 | 0.049667 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | mosum168 | 0.005 | 0.007 | 0.007 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | ph_running | 0.05 | 0.046667 | 0.046667 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | ph_running | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | clipped_cusum | 0.05 | 0.049667 | 0.049667 |  |  |
| 00096f41b8f6dc64 | null | fourier_short | clipped_cusum | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | cusum025 | 0.05 | 0.046667 | 0.046667 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | cusum025 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | cusum050 | 0.05 | 0.048667 | 0.048667 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | cusum050 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | ewma005 | 0.05 | 0.041 | 0.041 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | ewma005 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | ewma020 | 0.05 | 0.043 | 0.043 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | ewma020 | 0.005 | 0.003 | 0.003 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | mean24 | 0.05 | 0.053333 | 0.053333 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | mean24 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | mean168 | 0.05 | 0.041 | 0.041 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | mean168 | 0.005 | 0.003 | 0.003 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | mean672 | 0.05 | 0.052667 | 0.052667 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | mean672 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | scan_multiscale | 0.05 | 0.053667 | 0.053667 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | scan_multiscale | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | mosum24 | 0.05 | 0.060333 | 0.060333 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | mosum24 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | mosum168 | 0.05 | 0.049667 | 0.049667 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | mosum168 | 0.005 | 0.007 | 0.007 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | ph_running | 0.05 | 0.046667 | 0.046667 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | ph_running | 0.005 | 0.0033333 | 0.0033333 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | clipped_cusum | 0.05 | 0.049667 | 0.049667 |  |  |
| 00096f41b8f6dc64 | null | fourier_covered | clipped_cusum | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 00096f41b8f6dc64 | null | context | cusum025 | 0.05 | 0.054333 | 0.054333 |  |  |
| 00096f41b8f6dc64 | null | context | cusum025 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 00096f41b8f6dc64 | null | context | cusum050 | 0.05 | 0.046 | 0.046 |  |  |
| 00096f41b8f6dc64 | null | context | cusum050 | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 00096f41b8f6dc64 | null | context | ewma005 | 0.05 | 0.043667 | 0.043667 |  |  |
| 00096f41b8f6dc64 | null | context | ewma005 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 00096f41b8f6dc64 | null | context | ewma020 | 0.05 | 0.046 | 0.046 |  |  |
| 00096f41b8f6dc64 | null | context | ewma020 | 0.005 | 0.0053333 | 0.0053333 |  |  |
| 00096f41b8f6dc64 | null | context | mean24 | 0.05 | 0.053667 | 0.053667 |  |  |
| 00096f41b8f6dc64 | null | context | mean24 | 0.005 | 0.006 | 0.006 |  |  |
| 00096f41b8f6dc64 | null | context | mean168 | 0.05 | 0.043333 | 0.043333 |  |  |
| 00096f41b8f6dc64 | null | context | mean168 | 0.005 | 0.0023333 | 0.0023333 |  |  |
| 00096f41b8f6dc64 | null | context | mean672 | 0.05 | 0.05 | 0.05 |  |  |
| 00096f41b8f6dc64 | null | context | mean672 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 00096f41b8f6dc64 | null | context | scan_multiscale | 0.05 | 0.051 | 0.051 |  |  |
| 00096f41b8f6dc64 | null | context | scan_multiscale | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 00096f41b8f6dc64 | null | context | mosum24 | 0.05 | 0.066667 | 0.066667 |  |  |
| 00096f41b8f6dc64 | null | context | mosum24 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 00096f41b8f6dc64 | null | context | mosum168 | 0.05 | 0.050333 | 0.050333 |  |  |
| 00096f41b8f6dc64 | null | context | mosum168 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 00096f41b8f6dc64 | null | context | ph_running | 0.05 | 0.049667 | 0.049667 |  |  |
| 00096f41b8f6dc64 | null | context | ph_running | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 00096f41b8f6dc64 | null | context | clipped_cusum | 0.05 | 0.054667 | 0.054667 |  |  |
| 00096f41b8f6dc64 | null | context | clipped_cusum | 0.005 | 0.0046667 | 0.0046667 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | cusum025 | 0.05 | 0.056667 | 0.056667 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | cusum025 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | cusum050 | 0.05 | 0.048 | 0.048 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | cusum050 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | ewma005 | 0.05 | 0.047333 | 0.047333 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | ewma005 | 0.005 | 0.002 | 0.002 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | ewma020 | 0.05 | 0.045 | 0.045 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | ewma020 | 0.005 | 0.005 | 0.005 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | mean24 | 0.05 | 0.053 | 0.053 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | mean24 | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | mean168 | 0.05 | 0.043333 | 0.043333 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | mean168 | 0.005 | 0.002 | 0.002 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | mean672 | 0.05 | 0.050333 | 0.050333 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | mean672 | 0.005 | 0.0043333 | 0.0043333 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | scan_multiscale | 0.05 | 0.047 | 0.047 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | scan_multiscale | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | mosum24 | 0.05 | 0.065 | 0.065 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | mosum24 | 0.005 | 0.0026667 | 0.0026667 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | mosum168 | 0.05 | 0.05 | 0.05 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | mosum168 | 0.005 | 0.0063333 | 0.0063333 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | ph_running | 0.05 | 0.051 | 0.051 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | ph_running | 0.005 | 0.0036667 | 0.0036667 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | clipped_cusum | 0.05 | 0.056333 | 0.056333 |  |  |
| 00096f41b8f6dc64 | null | oracle_profile | clipped_cusum | 0.005 | 0.003 | 0.003 |  |  |
| 00096f41b8f6dc64 | ramp | raw | cusum025 | 0.05 | 0 | 1 | 0.9925 | 222.0 |
| 00096f41b8f6dc64 | ramp | raw | cusum025 | 0.005 | 0 | 1 | 0.99875 | 252.0 |
| 00096f41b8f6dc64 | ramp | raw | cusum050 | 0.05 | 0 | 1 | 0.9925 | 229.0 |
| 00096f41b8f6dc64 | ramp | raw | cusum050 | 0.005 | 0 | 1 | 0.99875 | 261.0 |
| 00096f41b8f6dc64 | ramp | raw | ewma005 | 0.05 | 0 | 1 | 0.99 | 247.0 |
| 00096f41b8f6dc64 | ramp | raw | ewma005 | 0.005 | 0 | 1 | 0.99875 | 312.0 |
| 00096f41b8f6dc64 | ramp | raw | ewma020 | 0.05 | 0 | 0.905 | 0.89 | 381.0 |
| 00096f41b8f6dc64 | ramp | raw | ewma020 | 0.005 | 0 | 0.43 | 0.43 | 459.5 |
| 00096f41b8f6dc64 | ramp | raw | mean24 | 0.05 | 0 | 1 | 0.98875 | 269.0 |
| 00096f41b8f6dc64 | ramp | raw | mean24 | 0.005 | 0 | 0.995 | 0.99375 | 351.0 |
| 00096f41b8f6dc64 | ramp | raw | mean168 | 0.05 | 0 | 1 | 0.99375 | 183.0 |
| 00096f41b8f6dc64 | ramp | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 212.0 |
| 00096f41b8f6dc64 | ramp | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | ramp | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | ramp | raw | scan_multiscale | 0.05 | 0 | 1 | 0.98875 | 222.0 |
| 00096f41b8f6dc64 | ramp | raw | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 255.0 |
| 00096f41b8f6dc64 | ramp | raw | mosum24 | 0.05 | 0 | 0.0775 | 0.065 | 312.5 |
| 00096f41b8f6dc64 | ramp | raw | mosum24 | 0.005 | 0 | 0.00375 | 0.00375 | 123.0 |
| 00096f41b8f6dc64 | ramp | raw | mosum168 | 0.05 | 0 | 1 | 1.0 | 207.0 |
| 00096f41b8f6dc64 | ramp | raw | mosum168 | 0.005 | 0 | 1 | 1.0 | 243.0 |
| 00096f41b8f6dc64 | ramp | raw | ph_running | 0.05 | 0 | 1 | 0.99875 | 311.0 |
| 00096f41b8f6dc64 | ramp | raw | ph_running | 0.005 | 0 | 1 | 1.0 | 353.0 |
| 00096f41b8f6dc64 | ramp | raw | clipped_cusum | 0.05 | 0 | 1 | 0.9925 | 220.0 |
| 00096f41b8f6dc64 | ramp | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 252.5 |
| 00096f41b8f6dc64 | ramp | hour | cusum025 | 0.05 | 0 | 1 | 0.99125 | 217.0 |
| 00096f41b8f6dc64 | ramp | hour | cusum025 | 0.005 | 0 | 1 | 1.0 | 245.5 |
| 00096f41b8f6dc64 | ramp | hour | cusum050 | 0.05 | 0 | 1 | 0.98875 | 225.0 |
| 00096f41b8f6dc64 | ramp | hour | cusum050 | 0.005 | 0 | 1 | 0.99875 | 255.0 |
| 00096f41b8f6dc64 | ramp | hour | ewma005 | 0.05 | 0 | 1 | 0.99 | 245.0 |
| 00096f41b8f6dc64 | ramp | hour | ewma005 | 0.005 | 0 | 1 | 0.99875 | 326.0 |
| 00096f41b8f6dc64 | ramp | hour | ewma020 | 0.05 | 0 | 0.95 | 0.935 | 372.5 |
| 00096f41b8f6dc64 | ramp | hour | ewma020 | 0.005 | 0 | 0.35875 | 0.35875 | 468.0 |
| 00096f41b8f6dc64 | ramp | hour | mean24 | 0.05 | 0 | 1 | 0.98875 | 268.0 |
| 00096f41b8f6dc64 | ramp | hour | mean24 | 0.005 | 0 | 0.99625 | 0.995 | 349.0 |
| 00096f41b8f6dc64 | ramp | hour | mean168 | 0.05 | 0 | 1 | 0.99375 | 182.0 |
| 00096f41b8f6dc64 | ramp | hour | mean168 | 0.005 | 0 | 1 | 1.0 | 212.0 |
| 00096f41b8f6dc64 | ramp | hour | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | ramp | hour | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | ramp | hour | scan_multiscale | 0.05 | 0 | 1 | 0.99125 | 222.0 |
| 00096f41b8f6dc64 | ramp | hour | scan_multiscale | 0.005 | 0 | 1 | 0.99875 | 256.0 |
| 00096f41b8f6dc64 | ramp | hour | mosum24 | 0.05 | 0 | 0.075 | 0.065 | 300.0 |
| 00096f41b8f6dc64 | ramp | hour | mosum24 | 0.005 | 0 | 0.0025 | 0.0025 | 271.0 |
| 00096f41b8f6dc64 | ramp | hour | mosum168 | 0.05 | 0 | 1 | 1.0 | 207.5 |
| 00096f41b8f6dc64 | ramp | hour | mosum168 | 0.005 | 0 | 1 | 1.0 | 243.0 |
| 00096f41b8f6dc64 | ramp | hour | ph_running | 0.05 | 0 | 1 | 1.0 | 310.0 |
| 00096f41b8f6dc64 | ramp | hour | ph_running | 0.005 | 0 | 1 | 1.0 | 348.0 |
| 00096f41b8f6dc64 | ramp | hour | clipped_cusum | 0.05 | 0 | 1 | 0.99625 | 215.0 |
| 00096f41b8f6dc64 | ramp | hour | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 246.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | cusum025 | 0.05 | 0 | 1 | 0.9925 | 191.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | cusum025 | 0.005 | 0 | 1 | 0.99875 | 215.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | cusum050 | 0.05 | 0 | 1 | 0.99375 | 242.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | cusum050 | 0.005 | 0 | 1 | 0.99875 | 269.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | ewma005 | 0.05 | 0 | 1 | 0.99125 | 222.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | ewma005 | 0.005 | 0 | 1 | 1.0 | 287.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | ewma020 | 0.05 | 0 | 0.9925 | 0.98 | 356.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | ewma020 | 0.005 | 0 | 0.64875 | 0.6475 | 461.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | mean24 | 0.05 | 0 | 1 | 0.9925 | 241.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | mean24 | 0.005 | 0 | 1 | 1.0 | 320.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | mean168 | 0.05 | 0 | 1 | 0.99375 | 183.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | mean168 | 0.005 | 0 | 1 | 1.0 | 211.5 |
| 00096f41b8f6dc64 | ramp | fourier_short | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | scan_multiscale | 0.05 | 0 | 1 | 0.9925 | 200.5 |
| 00096f41b8f6dc64 | ramp | fourier_short | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 237.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | mosum24 | 0.05 | 0 | 0.0775 | 0.06125 | 303.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | mosum24 | 0.005 | 0 | 0.005 | 0.005 | 181.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | mosum168 | 0.05 | 0 | 1 | 1.0 | 207.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | mosum168 | 0.005 | 0 | 1 | 1.0 | 244.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | ph_running | 0.05 | 0 | 1 | 1.0 | 201.5 |
| 00096f41b8f6dc64 | ramp | fourier_short | ph_running | 0.005 | 0 | 1 | 1.0 | 247.5 |
| 00096f41b8f6dc64 | ramp | fourier_short | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 191.0 |
| 00096f41b8f6dc64 | ramp | fourier_short | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 213.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | cusum025 | 0.05 | 0 | 1 | 0.9925 | 191.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | cusum025 | 0.005 | 0 | 1 | 0.99875 | 215.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | cusum050 | 0.05 | 0 | 1 | 0.99375 | 242.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | cusum050 | 0.005 | 0 | 1 | 0.99875 | 269.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | ewma005 | 0.05 | 0 | 1 | 0.99125 | 222.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | ewma005 | 0.005 | 0 | 1 | 1.0 | 287.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | ewma020 | 0.05 | 0 | 0.9925 | 0.98 | 356.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | ewma020 | 0.005 | 0 | 0.64875 | 0.6475 | 461.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | mean24 | 0.05 | 0 | 1 | 0.9925 | 241.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | mean24 | 0.005 | 0 | 1 | 1.0 | 320.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | mean168 | 0.05 | 0 | 1 | 0.99375 | 183.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | mean168 | 0.005 | 0 | 1 | 1.0 | 211.5 |
| 00096f41b8f6dc64 | ramp | fourier_covered | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | scan_multiscale | 0.05 | 0 | 1 | 0.9925 | 200.5 |
| 00096f41b8f6dc64 | ramp | fourier_covered | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 237.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | mosum24 | 0.05 | 0 | 0.0775 | 0.06125 | 303.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | mosum24 | 0.005 | 0 | 0.005 | 0.005 | 181.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | mosum168 | 0.05 | 0 | 1 | 1.0 | 207.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | mosum168 | 0.005 | 0 | 1 | 1.0 | 244.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | ph_running | 0.05 | 0 | 1 | 1.0 | 201.5 |
| 00096f41b8f6dc64 | ramp | fourier_covered | ph_running | 0.005 | 0 | 1 | 1.0 | 247.5 |
| 00096f41b8f6dc64 | ramp | fourier_covered | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 191.0 |
| 00096f41b8f6dc64 | ramp | fourier_covered | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 213.0 |
| 00096f41b8f6dc64 | ramp | context | cusum025 | 0.05 | 0 | 1 | 0.9925 | 189.0 |
| 00096f41b8f6dc64 | ramp | context | cusum025 | 0.005 | 0 | 1 | 1.0 | 216.0 |
| 00096f41b8f6dc64 | ramp | context | cusum050 | 0.05 | 0 | 1 | 0.995 | 241.0 |
| 00096f41b8f6dc64 | ramp | context | cusum050 | 0.005 | 0 | 1 | 1.0 | 271.0 |
| 00096f41b8f6dc64 | ramp | context | ewma005 | 0.05 | 0 | 1 | 0.99125 | 219.0 |
| 00096f41b8f6dc64 | ramp | context | ewma005 | 0.005 | 0 | 1 | 1.0 | 281.0 |
| 00096f41b8f6dc64 | ramp | context | ewma020 | 0.05 | 0 | 0.99 | 0.98 | 354.5 |
| 00096f41b8f6dc64 | ramp | context | ewma020 | 0.005 | 0 | 0.68625 | 0.68625 | 455.0 |
| 00096f41b8f6dc64 | ramp | context | mean24 | 0.05 | 0 | 1 | 0.99125 | 239.0 |
| 00096f41b8f6dc64 | ramp | context | mean24 | 0.005 | 0 | 1 | 1.0 | 311.0 |
| 00096f41b8f6dc64 | ramp | context | mean168 | 0.05 | 0 | 1 | 0.9925 | 181.0 |
| 00096f41b8f6dc64 | ramp | context | mean168 | 0.005 | 0 | 1 | 1.0 | 212.0 |
| 00096f41b8f6dc64 | ramp | context | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | ramp | context | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | ramp | context | scan_multiscale | 0.05 | 0 | 1 | 0.9925 | 199.0 |
| 00096f41b8f6dc64 | ramp | context | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 233.0 |
| 00096f41b8f6dc64 | ramp | context | mosum24 | 0.05 | 0 | 0.0875 | 0.06375 | 274.0 |
| 00096f41b8f6dc64 | ramp | context | mosum24 | 0.005 | 0 | 0.005 | 0.005 | 181.5 |
| 00096f41b8f6dc64 | ramp | context | mosum168 | 0.05 | 0 | 1 | 1.0 | 203.5 |
| 00096f41b8f6dc64 | ramp | context | mosum168 | 0.005 | 0 | 1 | 1.0 | 244.0 |
| 00096f41b8f6dc64 | ramp | context | ph_running | 0.05 | 0 | 1 | 1.0 | 198.0 |
| 00096f41b8f6dc64 | ramp | context | ph_running | 0.005 | 0 | 1 | 1.0 | 242.0 |
| 00096f41b8f6dc64 | ramp | context | clipped_cusum | 0.05 | 0 | 1 | 0.99125 | 187.0 |
| 00096f41b8f6dc64 | ramp | context | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 213.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | cusum025 | 0.05 | 0 | 1 | 0.98875 | 188.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | cusum025 | 0.005 | 0 | 1 | 1.0 | 217.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | cusum050 | 0.05 | 0 | 1 | 0.995 | 241.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | cusum050 | 0.005 | 0 | 1 | 1.0 | 269.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | ewma005 | 0.05 | 0 | 1 | 0.9925 | 217.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | ewma005 | 0.005 | 0 | 1 | 1.0 | 283.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | ewma020 | 0.05 | 0 | 0.99125 | 0.98 | 355.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | ewma020 | 0.005 | 0 | 0.68875 | 0.68875 | 454.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | mean24 | 0.05 | 0 | 1 | 0.99 | 239.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | mean24 | 0.005 | 0 | 1 | 1.0 | 320.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | mean168 | 0.05 | 0 | 1 | 0.9925 | 181.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | mean168 | 0.005 | 0 | 1 | 1.0 | 212.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | scan_multiscale | 0.05 | 0 | 1 | 0.9925 | 199.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 233.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | mosum24 | 0.05 | 0 | 0.0875 | 0.0625 | 277.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | mosum24 | 0.005 | 0 | 0.005 | 0.005 | 181.5 |
| 00096f41b8f6dc64 | ramp | oracle_profile | mosum168 | 0.05 | 0 | 1 | 1.0 | 203.5 |
| 00096f41b8f6dc64 | ramp | oracle_profile | mosum168 | 0.005 | 0 | 1 | 1.0 | 244.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | ph_running | 0.05 | 0 | 1 | 1.0 | 198.5 |
| 00096f41b8f6dc64 | ramp | oracle_profile | ph_running | 0.005 | 0 | 1 | 1.0 | 243.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | clipped_cusum | 0.05 | 0 | 1 | 0.9925 | 186.0 |
| 00096f41b8f6dc64 | ramp | oracle_profile | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 215.0 |
