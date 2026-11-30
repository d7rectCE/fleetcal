# I: broad screening (complete numerical summary)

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
| f9a24f2cbc322ad3 | scale | raw | cusum025 | 0.05 | 0 | 0.931 | 0.924 | 199.5 |
| f9a24f2cbc322ad3 | scale | raw | cusum025 | 0.005 | 0 | 0.753 | 0.753 | 320.0 |
| f9a24f2cbc322ad3 | scale | raw | cusum050 | 0.05 | 0 | 0.833 | 0.823 | 184.0 |
| f9a24f2cbc322ad3 | scale | raw | cusum050 | 0.005 | 0 | 0.621 | 0.621 | 292.0 |
| f9a24f2cbc322ad3 | scale | raw | ewma005 | 0.05 | 0 | 0.725 | 0.716 | 186.0 |
| f9a24f2cbc322ad3 | scale | raw | ewma005 | 0.005 | 0 | 0.338 | 0.336 | 241.5 |
| f9a24f2cbc322ad3 | scale | raw | ewma020 | 0.05 | 0 | 0.76 | 0.746 | 173.0 |
| f9a24f2cbc322ad3 | scale | raw | ewma020 | 0.005 | 0 | 0.336 | 0.335 | 220.0 |
| f9a24f2cbc322ad3 | scale | raw | mean24 | 0.05 | 0 | 0.645 | 0.635 | 201.0 |
| f9a24f2cbc322ad3 | scale | raw | mean24 | 0.005 | 0 | 0.259 | 0.257 | 241.0 |
| f9a24f2cbc322ad3 | scale | raw | mean168 | 0.05 | 0 | 0.889 | 0.884 | 176.5 |
| f9a24f2cbc322ad3 | scale | raw | mean168 | 0.005 | 0 | 0.538 | 0.538 | 270.0 |
| f9a24f2cbc322ad3 | scale | raw | mean672 | 0.05 | 0 | 0.957 | 0.957 | 491.0 |
| f9a24f2cbc322ad3 | scale | raw | mean672 | 0.005 | 0 | 0.791 | 0.791 | 491.0 |
| f9a24f2cbc322ad3 | scale | raw | scan_multiscale | 0.05 | 0 | 0.786 | 0.776 | 216.5 |
| f9a24f2cbc322ad3 | scale | raw | scan_multiscale | 0.005 | 0 | 0.416 | 0.415 | 298.0 |
| f9a24f2cbc322ad3 | scale | raw | mosum24 | 0.05 | 0 | 0.431 | 0.421 | 208.0 |
| f9a24f2cbc322ad3 | scale | raw | mosum24 | 0.005 | 0 | 0.148 | 0.147 | 217.0 |
| f9a24f2cbc322ad3 | scale | raw | mosum168 | 0.05 | 0 | 0.597 | 0.597 | 170.0 |
| f9a24f2cbc322ad3 | scale | raw | mosum168 | 0.005 | 0 | 0.239 | 0.239 | 179.0 |
| f9a24f2cbc322ad3 | scale | raw | ph_running | 0.05 | 0 | 0.799 | 0.798 | 243.0 |
| f9a24f2cbc322ad3 | scale | raw | ph_running | 0.005 | 0 | 0.548 | 0.548 | 343.0 |
| f9a24f2cbc322ad3 | scale | raw | clipped_cusum | 0.05 | 0 | 0.912 | 0.906 | 220.0 |
| f9a24f2cbc322ad3 | scale | raw | clipped_cusum | 0.005 | 0 | 0.735 | 0.735 | 327.0 |
| f9a24f2cbc322ad3 | ramp | raw | cusum025 | 0.05 | 0 | 0.886 | 0.879 | 413.0 |
| f9a24f2cbc322ad3 | ramp | raw | cusum025 | 0.005 | 0 | 0.486 | 0.486 | 479.0 |
| f9a24f2cbc322ad3 | ramp | raw | cusum050 | 0.05 | 0 | 0.655 | 0.646 | 441.5 |
| f9a24f2cbc322ad3 | ramp | raw | cusum050 | 0.005 | 0 | 0.292 | 0.291 | 479.0 |
| f9a24f2cbc322ad3 | ramp | raw | ewma005 | 0.05 | 0 | 0.25 | 0.24 | 406.5 |
| f9a24f2cbc322ad3 | ramp | raw | ewma005 | 0.005 | 0 | 0.03 | 0.029 | 434.0 |
| f9a24f2cbc322ad3 | ramp | raw | ewma020 | 0.05 | 0 | 0.166 | 0.154 | 388.5 |
| f9a24f2cbc322ad3 | ramp | raw | ewma020 | 0.005 | 0 | 0.015 | 0.015 | 465.0 |
| f9a24f2cbc322ad3 | ramp | raw | mean24 | 0.05 | 0 | 0.172 | 0.161 | 406.0 |
| f9a24f2cbc322ad3 | ramp | raw | mean24 | 0.005 | 0 | 0.012 | 0.012 | 446.0 |
| f9a24f2cbc322ad3 | ramp | raw | mean168 | 0.05 | 0 | 0.797 | 0.79 | 415.0 |
| f9a24f2cbc322ad3 | ramp | raw | mean168 | 0.005 | 0 | 0.247 | 0.247 | 469.0 |
| f9a24f2cbc322ad3 | ramp | raw | mean672 | 0.05 | 0 | 0.879 | 0.879 | 491.0 |
| f9a24f2cbc322ad3 | ramp | raw | mean672 | 0.005 | 0 | 0.505 | 0.505 | 491.0 |
| f9a24f2cbc322ad3 | ramp | raw | scan_multiscale | 0.05 | 0 | 0.478 | 0.465 | 458.0 |
| f9a24f2cbc322ad3 | ramp | raw | scan_multiscale | 0.005 | 0 | 0.078 | 0.077 | 487.0 |
| f9a24f2cbc322ad3 | ramp | raw | mosum24 | 0.05 | 0 | 0.057 | 0.047 | 305.0 |
| f9a24f2cbc322ad3 | ramp | raw | mosum24 | 0.005 | 0 | 0.003 | 0.002 | 493.0 |
| f9a24f2cbc322ad3 | ramp | raw | mosum168 | 0.05 | 0 | 0.292 | 0.292 | 352.5 |
| f9a24f2cbc322ad3 | ramp | raw | mosum168 | 0.005 | 0 | 0.043 | 0.043 | 342.0 |
| f9a24f2cbc322ad3 | ramp | raw | ph_running | 0.05 | 0 | 0.818 | 0.817 | 420.0 |
| f9a24f2cbc322ad3 | ramp | raw | ph_running | 0.005 | 0 | 0.504 | 0.504 | 470.0 |
| f9a24f2cbc322ad3 | ramp | raw | clipped_cusum | 0.05 | 0 | 0.905 | 0.898 | 407.5 |
| f9a24f2cbc322ad3 | ramp | raw | clipped_cusum | 0.005 | 0 | 0.609 | 0.609 | 466.0 |
| f9a24f2cbc322ad3 | step_late | raw | cusum025 | 0.05 | 0 | 0.122 | 0.081 | 85.0 |
| f9a24f2cbc322ad3 | step_late | raw | cusum025 | 0.005 | 0 | 0.009 | 0.005 | 105.0 |
| f9a24f2cbc322ad3 | step_late | raw | cusum050 | 0.05 | 0 | 0.094 | 0.059 | 77.0 |
| f9a24f2cbc322ad3 | step_late | raw | cusum050 | 0.005 | 0 | 0.012 | 0.007 | 87.0 |
| f9a24f2cbc322ad3 | step_late | raw | ewma005 | 0.05 | 0 | 0.077 | 0.044 | 67.0 |
| f9a24f2cbc322ad3 | step_late | raw | ewma005 | 0.005 | 0 | 0.012 | 0.009 | 82.0 |
| f9a24f2cbc322ad3 | step_late | raw | ewma020 | 0.05 | 0 | 0.08 | 0.038 | 57.0 |
| f9a24f2cbc322ad3 | step_late | raw | ewma020 | 0.005 | 0 | 0.004 | 0.002 | 36.0 |
| f9a24f2cbc322ad3 | step_late | raw | mean24 | 0.05 | 0 | 0.07 | 0.036 | 64.0 |
| f9a24f2cbc322ad3 | step_late | raw | mean24 | 0.005 | 0 | 0.004 | 0.002 | 65.0 |
| f9a24f2cbc322ad3 | step_late | raw | mean168 | 0.05 | 0 | 0.107 | 0.068 | 88.0 |
| f9a24f2cbc322ad3 | step_late | raw | mean168 | 0.005 | 0 | 0.01 | 0.005 | 97.0 |
| f9a24f2cbc322ad3 | step_late | raw | mean672 | 0.05 | 0 | 0.118 | 0.118 | 71.0 |
| f9a24f2cbc322ad3 | step_late | raw | mean672 | 0.005 | 0 | 0.01 | 0.01 | 83.5 |
| f9a24f2cbc322ad3 | step_late | raw | scan_multiscale | 0.05 | 0 | 0.077 | 0.044 | 66.0 |
| f9a24f2cbc322ad3 | step_late | raw | scan_multiscale | 0.005 | 0 | 0.006 | 0.004 | 79.5 |
| f9a24f2cbc322ad3 | step_late | raw | mosum24 | 0.05 | 0 | 0.056 | 0.019 | 56.0 |
| f9a24f2cbc322ad3 | step_late | raw | mosum24 | 0.005 | 0 | 0.004 | 0.001 | 10.0 |
| f9a24f2cbc322ad3 | step_late | raw | mosum168 | 0.05 | 0 | 0.113 | 0.08 | 86.0 |
| f9a24f2cbc322ad3 | step_late | raw | mosum168 | 0.005 | 0 | 0.017 | 0.012 | 81.0 |
| f9a24f2cbc322ad3 | step_late | raw | ph_running | 0.05 | 0 | 0.151 | 0.127 | 81.0 |
| f9a24f2cbc322ad3 | step_late | raw | ph_running | 0.005 | 0 | 0.022 | 0.02 | 82.5 |
| f9a24f2cbc322ad3 | step_late | raw | clipped_cusum | 0.05 | 0 | 0.118 | 0.079 | 80.0 |
| f9a24f2cbc322ad3 | step_late | raw | clipped_cusum | 0.005 | 0 | 0.012 | 0.007 | 97.0 |
| f9a24f2cbc322ad3 | repeat | raw | cusum025 | 0.05 | 0 | 0.201 | 0.196 | 291.5 |
| f9a24f2cbc322ad3 | repeat | raw | cusum025 | 0.005 | 0 | 0.036 | 0.036 | 398.0 |
| f9a24f2cbc322ad3 | repeat | raw | cusum050 | 0.05 | 0 | 0.164 | 0.155 | 279.0 |
| f9a24f2cbc322ad3 | repeat | raw | cusum050 | 0.005 | 0 | 0.022 | 0.022 | 262.0 |
| f9a24f2cbc322ad3 | repeat | raw | ewma005 | 0.05 | 0 | 0.124 | 0.114 | 264.5 |
| f9a24f2cbc322ad3 | repeat | raw | ewma005 | 0.005 | 0 | 0.014 | 0.013 | 246.0 |
| f9a24f2cbc322ad3 | repeat | raw | ewma020 | 0.05 | 0 | 0.123 | 0.112 | 259.5 |
| f9a24f2cbc322ad3 | repeat | raw | ewma020 | 0.005 | 0 | 0.01 | 0.009 | 275.0 |
| f9a24f2cbc322ad3 | repeat | raw | mean24 | 0.05 | 0 | 0.111 | 0.103 | 274.0 |
| f9a24f2cbc322ad3 | repeat | raw | mean24 | 0.005 | 0 | 0.01 | 0.008 | 268.0 |
| f9a24f2cbc322ad3 | repeat | raw | mean168 | 0.05 | 0 | 0.18 | 0.18 | 251.0 |
| f9a24f2cbc322ad3 | repeat | raw | mean168 | 0.005 | 0 | 0.019 | 0.019 | 196.0 |
| f9a24f2cbc322ad3 | repeat | raw | mean672 | 0.05 | 0 | 0.287 | 0.287 | 551.0 |
| f9a24f2cbc322ad3 | repeat | raw | mean672 | 0.005 | 0 | 0.067 | 0.067 | 551.0 |
| f9a24f2cbc322ad3 | repeat | raw | scan_multiscale | 0.05 | 0 | 0.118 | 0.109 | 269.0 |
| f9a24f2cbc322ad3 | repeat | raw | scan_multiscale | 0.005 | 0 | 0.015 | 0.013 | 255.0 |
| f9a24f2cbc322ad3 | repeat | raw | mosum24 | 0.05 | 0 | 0.08 | 0.074 | 268.0 |
| f9a24f2cbc322ad3 | repeat | raw | mosum24 | 0.005 | 0 | 0.005 | 0.005 | 257.0 |
| f9a24f2cbc322ad3 | repeat | raw | mosum168 | 0.05 | 0 | 0.06 | 0.06 | 393.0 |
| f9a24f2cbc322ad3 | repeat | raw | mosum168 | 0.005 | 0 | 0.005 | 0.005 | 395.0 |
| f9a24f2cbc322ad3 | repeat | raw | ph_running | 0.05 | 0 | 0.083 | 0.083 | 441.0 |
| f9a24f2cbc322ad3 | repeat | raw | ph_running | 0.005 | 0 | 0.016 | 0.016 | 519.0 |
| f9a24f2cbc322ad3 | repeat | raw | clipped_cusum | 0.05 | 0 | 0.212 | 0.209 | 288.0 |
| f9a24f2cbc322ad3 | repeat | raw | clipped_cusum | 0.005 | 0 | 0.048 | 0.048 | 318.0 |
| f9a24f2cbc322ad3 | pulse | raw | cusum025 | 0.05 | 0 | 0.249 | 0.242 | 75.5 |
| f9a24f2cbc322ad3 | pulse | raw | cusum025 | 0.005 | 0 | 0.024 | 0.024 | 104.0 |
| f9a24f2cbc322ad3 | pulse | raw | cusum050 | 0.05 | 0 | 0.215 | 0.201 | 61.0 |
| f9a24f2cbc322ad3 | pulse | raw | cusum050 | 0.005 | 0 | 0.031 | 0.029 | 67.0 |
| f9a24f2cbc322ad3 | pulse | raw | ewma005 | 0.05 | 0 | 0.14 | 0.13 | 53.0 |
| f9a24f2cbc322ad3 | pulse | raw | ewma005 | 0.005 | 0 | 0.014 | 0.014 | 62.5 |
| f9a24f2cbc322ad3 | pulse | raw | ewma020 | 0.05 | 0 | 0.109 | 0.093 | 61.0 |
| f9a24f2cbc322ad3 | pulse | raw | ewma020 | 0.005 | 0 | 0.007 | 0.007 | 59.0 |
| f9a24f2cbc322ad3 | pulse | raw | mean24 | 0.05 | 0 | 0.098 | 0.087 | 56.0 |
| f9a24f2cbc322ad3 | pulse | raw | mean24 | 0.005 | 0 | 0.01 | 0.009 | 67.0 |
| f9a24f2cbc322ad3 | pulse | raw | mean168 | 0.05 | 0 | 0.242 | 0.234 | 84.5 |
| f9a24f2cbc322ad3 | pulse | raw | mean168 | 0.005 | 0 | 0.033 | 0.031 | 86.0 |
| f9a24f2cbc322ad3 | pulse | raw | mean672 | 0.05 | 0 | 0.178 | 0.178 | 491.0 |
| f9a24f2cbc322ad3 | pulse | raw | mean672 | 0.005 | 0 | 0.021 | 0.021 | 491.0 |
| f9a24f2cbc322ad3 | pulse | raw | scan_multiscale | 0.05 | 0 | 0.144 | 0.134 | 62.0 |
| f9a24f2cbc322ad3 | pulse | raw | scan_multiscale | 0.005 | 0 | 0.017 | 0.016 | 67.5 |
| f9a24f2cbc322ad3 | pulse | raw | mosum24 | 0.05 | 0 | 0.056 | 0.05 | 116.5 |
| f9a24f2cbc322ad3 | pulse | raw | mosum24 | 0.005 | 0 | 0.009 | 0.009 | 71.0 |
| f9a24f2cbc322ad3 | pulse | raw | mosum168 | 0.05 | 0 | 0.116 | 0.116 | 155.0 |
| f9a24f2cbc322ad3 | pulse | raw | mosum168 | 0.005 | 0 | 0.011 | 0.011 | 155.0 |
| f9a24f2cbc322ad3 | pulse | raw | ph_running | 0.05 | 0 | 0.078 | 0.078 | 99.5 |
| f9a24f2cbc322ad3 | pulse | raw | ph_running | 0.005 | 0 | 0.007 | 0.007 | 240.0 |
| f9a24f2cbc322ad3 | pulse | raw | clipped_cusum | 0.05 | 0 | 0.263 | 0.256 | 73.5 |
| f9a24f2cbc322ad3 | pulse | raw | clipped_cusum | 0.005 | 0 | 0.034 | 0.032 | 96.5 |
| f9a24f2cbc322ad3 | step_early | raw | cusum025 | 0.05 | 0 | 0.879 | 0.879 | 331.0 |
| f9a24f2cbc322ad3 | step_early | raw | cusum025 | 0.005 | 0 | 0.569 | 0.569 | 498.0 |
| f9a24f2cbc322ad3 | step_early | raw | cusum050 | 0.05 | 0 | 0.52 | 0.52 | 336.0 |
| f9a24f2cbc322ad3 | step_early | raw | cusum050 | 0.005 | 0 | 0.228 | 0.228 | 464.0 |
| f9a24f2cbc322ad3 | step_early | raw | ewma005 | 0.05 | 0 | 0.255 | 0.255 | 330.0 |
| f9a24f2cbc322ad3 | step_early | raw | ewma005 | 0.005 | 0 | 0.025 | 0.025 | 303.0 |
| f9a24f2cbc322ad3 | step_early | raw | ewma020 | 0.05 | 0 | 0.179 | 0.179 | 275.0 |
| f9a24f2cbc322ad3 | step_early | raw | ewma020 | 0.005 | 0 | 0.019 | 0.019 | 388.0 |
| f9a24f2cbc322ad3 | step_early | raw | mean24 | 0.05 | 0 | 0.175 | 0.175 | 328.0 |
| f9a24f2cbc322ad3 | step_early | raw | mean24 | 0.005 | 0 | 0.015 | 0.015 | 390.0 |
| f9a24f2cbc322ad3 | step_early | raw | mean168 | 0.05 | 0 | 0.671 | 0.671 | 280.0 |
| f9a24f2cbc322ad3 | step_early | raw | mean168 | 0.005 | 0 | 0.156 | 0.156 | 406.0 |
| f9a24f2cbc322ad3 | step_early | raw | mean672 | 0.05 | 0 | 0.991 | 0.991 | 671.0 |
| f9a24f2cbc322ad3 | step_early | raw | mean672 | 0.005 | 0 | 0.834 | 0.834 | 671.0 |
| f9a24f2cbc322ad3 | step_early | raw | scan_multiscale | 0.05 | 0 | 0.525 | 0.525 | 474.0 |
| f9a24f2cbc322ad3 | step_early | raw | scan_multiscale | 0.005 | 0 | 0.125 | 0.125 | 671.0 |
| f9a24f2cbc322ad3 | step_early | raw | mosum24 | 0.05 | 0 | 0.053 | 0.053 | 365.0 |
| f9a24f2cbc322ad3 | step_early | raw | mosum24 | 0.005 | 0 | 0.003 | 0.003 | 404.0 |
| f9a24f2cbc322ad3 | step_early | raw | mosum168 | 0.05 | 0 | 0.04 | 0.04 | 547.0 |
| f9a24f2cbc322ad3 | step_early | raw | mosum168 | 0.005 | 0 | 0.004 | 0.004 | 556.5 |
| f9a24f2cbc322ad3 | step_early | raw | ph_running | 0.05 | 0 | 0.043 | 0.043 | 575.0 |
| f9a24f2cbc322ad3 | step_early | raw | ph_running | 0.005 | 0 | 0.004 | 0.004 | 650.5 |
| f9a24f2cbc322ad3 | step_early | raw | clipped_cusum | 0.05 | 0 | 0.888 | 0.888 | 320.0 |
| f9a24f2cbc322ad3 | step_early | raw | clipped_cusum | 0.005 | 0 | 0.649 | 0.649 | 469.0 |
| f9a24f2cbc322ad3 | null | raw | cusum025 | 0.05 | 0.05475 | 0.05475 |  |  |
| f9a24f2cbc322ad3 | null | raw | cusum025 | 0.005 | 0.00425 | 0.00425 |  |  |
| f9a24f2cbc322ad3 | null | raw | cusum050 | 0.05 | 0.056 | 0.056 |  |  |
| f9a24f2cbc322ad3 | null | raw | cusum050 | 0.005 | 0.004 | 0.004 |  |  |
| f9a24f2cbc322ad3 | null | raw | ewma005 | 0.05 | 0.05575 | 0.05575 |  |  |
| f9a24f2cbc322ad3 | null | raw | ewma005 | 0.005 | 0.003 | 0.003 |  |  |
| f9a24f2cbc322ad3 | null | raw | ewma020 | 0.05 | 0.05725 | 0.05725 |  |  |
| f9a24f2cbc322ad3 | null | raw | ewma020 | 0.005 | 0.00525 | 0.00525 |  |  |
| f9a24f2cbc322ad3 | null | raw | mean24 | 0.05 | 0.052 | 0.052 |  |  |
| f9a24f2cbc322ad3 | null | raw | mean24 | 0.005 | 0.00375 | 0.00375 |  |  |
| f9a24f2cbc322ad3 | null | raw | mean168 | 0.05 | 0.0525 | 0.0525 |  |  |
| f9a24f2cbc322ad3 | null | raw | mean168 | 0.005 | 0.00375 | 0.00375 |  |  |
| f9a24f2cbc322ad3 | null | raw | mean672 | 0.05 | 0.0525 | 0.0525 |  |  |
| f9a24f2cbc322ad3 | null | raw | mean672 | 0.005 | 0.00575 | 0.00575 |  |  |
| f9a24f2cbc322ad3 | null | raw | scan_multiscale | 0.05 | 0.05275 | 0.05275 |  |  |
| f9a24f2cbc322ad3 | null | raw | scan_multiscale | 0.005 | 0.0035 | 0.0035 |  |  |
| f9a24f2cbc322ad3 | null | raw | mosum24 | 0.05 | 0.05125 | 0.05125 |  |  |
| f9a24f2cbc322ad3 | null | raw | mosum24 | 0.005 | 0.0055 | 0.0055 |  |  |
| f9a24f2cbc322ad3 | null | raw | mosum168 | 0.05 | 0.04425 | 0.04425 |  |  |
| f9a24f2cbc322ad3 | null | raw | mosum168 | 0.005 | 0.00375 | 0.00375 |  |  |
| f9a24f2cbc322ad3 | null | raw | ph_running | 0.05 | 0.04325 | 0.04325 |  |  |
| f9a24f2cbc322ad3 | null | raw | ph_running | 0.005 | 0.00575 | 0.00575 |  |  |
| f9a24f2cbc322ad3 | null | raw | clipped_cusum | 0.05 | 0.05525 | 0.05525 |  |  |
| f9a24f2cbc322ad3 | null | raw | clipped_cusum | 0.005 | 0.006 | 0.006 |  |  |
| f9a24f2cbc322ad3 | step_mid | raw | cusum025 | 0.05 | 0 | 0.758 | 0.753 | 284.0 |
| f9a24f2cbc322ad3 | step_mid | raw | cusum025 | 0.005 | 0 | 0.363 | 0.361 | 380.0 |
| f9a24f2cbc322ad3 | step_mid | raw | cusum050 | 0.05 | 0 | 0.44 | 0.431 | 264.0 |
| f9a24f2cbc322ad3 | step_mid | raw | cusum050 | 0.005 | 0 | 0.182 | 0.18 | 330.0 |
| f9a24f2cbc322ad3 | step_mid | raw | ewma005 | 0.05 | 0 | 0.225 | 0.211 | 259.0 |
| f9a24f2cbc322ad3 | step_mid | raw | ewma005 | 0.005 | 0 | 0.03 | 0.029 | 213.0 |
| f9a24f2cbc322ad3 | step_mid | raw | ewma020 | 0.05 | 0 | 0.152 | 0.138 | 243.5 |
| f9a24f2cbc322ad3 | step_mid | raw | ewma020 | 0.005 | 0 | 0.01 | 0.01 | 299.5 |
| f9a24f2cbc322ad3 | step_mid | raw | mean24 | 0.05 | 0 | 0.166 | 0.152 | 266.0 |
| f9a24f2cbc322ad3 | step_mid | raw | mean24 | 0.005 | 0 | 0.017 | 0.016 | 251.0 |
| f9a24f2cbc322ad3 | step_mid | raw | mean168 | 0.05 | 0 | 0.579 | 0.573 | 226.0 |
| f9a24f2cbc322ad3 | step_mid | raw | mean168 | 0.005 | 0 | 0.129 | 0.127 | 265.0 |
| f9a24f2cbc322ad3 | step_mid | raw | mean672 | 0.05 | 0 | 0.889 | 0.889 | 491.0 |
| f9a24f2cbc322ad3 | step_mid | raw | mean672 | 0.005 | 0 | 0.496 | 0.496 | 491.0 |
| f9a24f2cbc322ad3 | step_mid | raw | scan_multiscale | 0.05 | 0 | 0.33 | 0.316 | 309.0 |
| f9a24f2cbc322ad3 | step_mid | raw | scan_multiscale | 0.005 | 0 | 0.055 | 0.054 | 349.5 |
| f9a24f2cbc322ad3 | step_mid | raw | mosum24 | 0.05 | 0 | 0.056 | 0.045 | 206.0 |
| f9a24f2cbc322ad3 | step_mid | raw | mosum24 | 0.005 | 0 | 0.003 | 0.003 | 215.0 |
| f9a24f2cbc322ad3 | step_mid | raw | mosum168 | 0.05 | 0 | 0.215 | 0.215 | 165.0 |
| f9a24f2cbc322ad3 | step_mid | raw | mosum168 | 0.005 | 0 | 0.038 | 0.038 | 177.0 |
| f9a24f2cbc322ad3 | step_mid | raw | ph_running | 0.05 | 0 | 0.532 | 0.531 | 300.0 |
| f9a24f2cbc322ad3 | step_mid | raw | ph_running | 0.005 | 0 | 0.202 | 0.202 | 385.0 |
| f9a24f2cbc322ad3 | step_mid | raw | clipped_cusum | 0.05 | 0 | 0.783 | 0.776 | 273.0 |
| f9a24f2cbc322ad3 | step_mid | raw | clipped_cusum | 0.005 | 0 | 0.453 | 0.452 | 358.0 |
| 3f1b1c5761618ec5 | step_late | raw | cusum025 | 0.05 | 0 | 0.15 | 0.087 | 80.0 |
| 3f1b1c5761618ec5 | step_late | raw | cusum025 | 0.005 | 0 | 0.012 | 0.007 | 71.0 |
| 3f1b1c5761618ec5 | step_late | raw | cusum050 | 0.05 | 0 | 0.116 | 0.064 | 73.0 |
| 3f1b1c5761618ec5 | step_late | raw | cusum050 | 0.005 | 0 | 0.012 | 0.008 | 95.5 |
| 3f1b1c5761618ec5 | step_late | raw | ewma005 | 0.05 | 0 | 0.087 | 0.028 | 57.5 |
| 3f1b1c5761618ec5 | step_late | raw | ewma005 | 0.005 | 0 | 0.007 | 0.002 | 65.0 |
| 3f1b1c5761618ec5 | step_late | raw | ewma020 | 0.05 | 0 | 0.073 | 0.014 | 47.5 |
| 3f1b1c5761618ec5 | step_late | raw | ewma020 | 0.005 | 0 | 0.006 | 0.001 | 117.0 |
| 3f1b1c5761618ec5 | step_late | raw | mean24 | 0.05 | 0 | 0.086 | 0.027 | 51.0 |
| 3f1b1c5761618ec5 | step_late | raw | mean24 | 0.005 | 0 | 0.008 | 0.001 | 118.0 |
| 3f1b1c5761618ec5 | step_late | raw | mean168 | 0.05 | 0 | 0.147 | 0.083 | 87.0 |
| 3f1b1c5761618ec5 | step_late | raw | mean168 | 0.005 | 0 | 0.01 | 0.006 | 87.5 |
| 3f1b1c5761618ec5 | step_late | raw | mean672 | 0.05 | 0 | 0.136 | 0.136 | 71.0 |
| 3f1b1c5761618ec5 | step_late | raw | mean672 | 0.005 | 0 | 0.025 | 0.025 | 77.0 |
| 3f1b1c5761618ec5 | step_late | raw | scan_multiscale | 0.05 | 0 | 0.101 | 0.043 | 68.0 |
| 3f1b1c5761618ec5 | step_late | raw | scan_multiscale | 0.005 | 0 | 0.007 | 0.004 | 72.5 |
| 3f1b1c5761618ec5 | step_late | raw | mosum24 | 0.05 | 0 | 0.075 | 0.016 | 35.0 |
| 3f1b1c5761618ec5 | step_late | raw | mosum24 | 0.005 | 0 | 0.006 | 0.002 | 17.5 |
| 3f1b1c5761618ec5 | step_late | raw | mosum168 | 0.05 | 0 | 0.156 | 0.11 | 79.5 |
| 3f1b1c5761618ec5 | step_late | raw | mosum168 | 0.005 | 0 | 0.017 | 0.015 | 101.0 |
| 3f1b1c5761618ec5 | step_late | raw | ph_running | 0.05 | 0 | 0.171 | 0.132 | 77.5 |
| 3f1b1c5761618ec5 | step_late | raw | ph_running | 0.005 | 0 | 0.018 | 0.015 | 90.0 |
| 3f1b1c5761618ec5 | step_late | raw | clipped_cusum | 0.05 | 0 | 0.179 | 0.117 | 90.0 |
| 3f1b1c5761618ec5 | step_late | raw | clipped_cusum | 0.005 | 0 | 0.022 | 0.016 | 100.5 |
| 3f1b1c5761618ec5 | pulse | raw | cusum025 | 0.05 | 0 | 0.239 | 0.234 | 71.0 |
| 3f1b1c5761618ec5 | pulse | raw | cusum025 | 0.005 | 0 | 0.036 | 0.036 | 160.5 |
| 3f1b1c5761618ec5 | pulse | raw | cusum050 | 0.05 | 0 | 0.202 | 0.193 | 64.0 |
| 3f1b1c5761618ec5 | pulse | raw | cusum050 | 0.005 | 0 | 0.021 | 0.02 | 88.0 |
| 3f1b1c5761618ec5 | pulse | raw | ewma005 | 0.05 | 0 | 0.119 | 0.105 | 60.0 |
| 3f1b1c5761618ec5 | pulse | raw | ewma005 | 0.005 | 0 | 0.011 | 0.009 | 83.0 |
| 3f1b1c5761618ec5 | pulse | raw | ewma020 | 0.05 | 0 | 0.075 | 0.065 | 145.0 |
| 3f1b1c5761618ec5 | pulse | raw | ewma020 | 0.005 | 0 | 0.006 | 0.005 | 85.0 |
| 3f1b1c5761618ec5 | pulse | raw | mean24 | 0.05 | 0 | 0.099 | 0.088 | 60.0 |
| 3f1b1c5761618ec5 | pulse | raw | mean24 | 0.005 | 0 | 0.007 | 0.006 | 129.5 |
| 3f1b1c5761618ec5 | pulse | raw | mean168 | 0.05 | 0 | 0.244 | 0.239 | 78.0 |
| 3f1b1c5761618ec5 | pulse | raw | mean168 | 0.005 | 0 | 0.024 | 0.023 | 89.0 |
| 3f1b1c5761618ec5 | pulse | raw | mean672 | 0.05 | 0 | 0.205 | 0.205 | 491.0 |
| 3f1b1c5761618ec5 | pulse | raw | mean672 | 0.005 | 0 | 0.039 | 0.039 | 491.0 |
| 3f1b1c5761618ec5 | pulse | raw | scan_multiscale | 0.05 | 0 | 0.151 | 0.142 | 68.0 |
| 3f1b1c5761618ec5 | pulse | raw | scan_multiscale | 0.005 | 0 | 0.013 | 0.012 | 90.5 |
| 3f1b1c5761618ec5 | pulse | raw | mosum24 | 0.05 | 0 | 0.07 | 0.061 | 173.0 |
| 3f1b1c5761618ec5 | pulse | raw | mosum24 | 0.005 | 0 | 0.005 | 0.005 | 142.0 |
| 3f1b1c5761618ec5 | pulse | raw | mosum168 | 0.05 | 0 | 0.163 | 0.163 | 155.0 |
| 3f1b1c5761618ec5 | pulse | raw | mosum168 | 0.005 | 0 | 0.021 | 0.021 | 155.0 |
| 3f1b1c5761618ec5 | pulse | raw | ph_running | 0.05 | 0 | 0.107 | 0.107 | 81.0 |
| 3f1b1c5761618ec5 | pulse | raw | ph_running | 0.005 | 0 | 0.01 | 0.01 | 275.0 |
| 3f1b1c5761618ec5 | pulse | raw | clipped_cusum | 0.05 | 0 | 0.334 | 0.33 | 66.0 |
| 3f1b1c5761618ec5 | pulse | raw | clipped_cusum | 0.005 | 0 | 0.045 | 0.045 | 130.0 |
| 3f1b1c5761618ec5 | null | raw | cusum025 | 0.05 | 0.048 | 0.048 |  |  |
| 3f1b1c5761618ec5 | null | raw | cusum025 | 0.005 | 0.00475 | 0.00475 |  |  |
| 3f1b1c5761618ec5 | null | raw | cusum050 | 0.05 | 0.04725 | 0.04725 |  |  |
| 3f1b1c5761618ec5 | null | raw | cusum050 | 0.005 | 0.00425 | 0.00425 |  |  |
| 3f1b1c5761618ec5 | null | raw | ewma005 | 0.05 | 0.049 | 0.049 |  |  |
| 3f1b1c5761618ec5 | null | raw | ewma005 | 0.005 | 0.00525 | 0.00525 |  |  |
| 3f1b1c5761618ec5 | null | raw | ewma020 | 0.05 | 0.0435 | 0.0435 |  |  |
| 3f1b1c5761618ec5 | null | raw | ewma020 | 0.005 | 0.004 | 0.004 |  |  |
| 3f1b1c5761618ec5 | null | raw | mean24 | 0.05 | 0.048 | 0.048 |  |  |
| 3f1b1c5761618ec5 | null | raw | mean24 | 0.005 | 0.0035 | 0.0035 |  |  |
| 3f1b1c5761618ec5 | null | raw | mean168 | 0.05 | 0.052 | 0.052 |  |  |
| 3f1b1c5761618ec5 | null | raw | mean168 | 0.005 | 0.00425 | 0.00425 |  |  |
| 3f1b1c5761618ec5 | null | raw | mean672 | 0.05 | 0.04875 | 0.04875 |  |  |
| 3f1b1c5761618ec5 | null | raw | mean672 | 0.005 | 0.00475 | 0.00475 |  |  |
| 3f1b1c5761618ec5 | null | raw | scan_multiscale | 0.05 | 0.0425 | 0.0425 |  |  |
| 3f1b1c5761618ec5 | null | raw | scan_multiscale | 0.005 | 0.0045 | 0.0045 |  |  |
| 3f1b1c5761618ec5 | null | raw | mosum24 | 0.05 | 0.05 | 0.05 |  |  |
| 3f1b1c5761618ec5 | null | raw | mosum24 | 0.005 | 0.00325 | 0.00325 |  |  |
| 3f1b1c5761618ec5 | null | raw | mosum168 | 0.05 | 0.04975 | 0.04975 |  |  |
| 3f1b1c5761618ec5 | null | raw | mosum168 | 0.005 | 0.0055 | 0.0055 |  |  |
| 3f1b1c5761618ec5 | null | raw | ph_running | 0.05 | 0.04525 | 0.04525 |  |  |
| 3f1b1c5761618ec5 | null | raw | ph_running | 0.005 | 0.00325 | 0.00325 |  |  |
| 3f1b1c5761618ec5 | null | raw | clipped_cusum | 0.05 | 0.0485 | 0.0485 |  |  |
| 3f1b1c5761618ec5 | null | raw | clipped_cusum | 0.005 | 0.0045 | 0.0045 |  |  |
| 3f1b1c5761618ec5 | step_mid | raw | cusum025 | 0.05 | 0 | 0.782 | 0.775 | 296.0 |
| 3f1b1c5761618ec5 | step_mid | raw | cusum025 | 0.005 | 0 | 0.317 | 0.317 | 411.0 |
| 3f1b1c5761618ec5 | step_mid | raw | cusum050 | 0.05 | 0 | 0.357 | 0.348 | 300.5 |
| 3f1b1c5761618ec5 | step_mid | raw | cusum050 | 0.005 | 0 | 0.077 | 0.077 | 384.0 |
| 3f1b1c5761618ec5 | step_mid | raw | ewma005 | 0.05 | 0 | 0.136 | 0.126 | 290.5 |
| 3f1b1c5761618ec5 | step_mid | raw | ewma005 | 0.005 | 0 | 0.006 | 0.005 | 358.0 |
| 3f1b1c5761618ec5 | step_mid | raw | ewma020 | 0.05 | 0 | 0.068 | 0.057 | 270.0 |
| 3f1b1c5761618ec5 | step_mid | raw | ewma020 | 0.005 | 0 | 0.004 | 0.004 | 350.5 |
| 3f1b1c5761618ec5 | step_mid | raw | mean24 | 0.05 | 0 | 0.101 | 0.092 | 283.0 |
| 3f1b1c5761618ec5 | step_mid | raw | mean24 | 0.005 | 0 | 0.006 | 0.006 | 359.0 |
| 3f1b1c5761618ec5 | step_mid | raw | mean168 | 0.05 | 0 | 0.562 | 0.557 | 255.0 |
| 3f1b1c5761618ec5 | step_mid | raw | mean168 | 0.005 | 0 | 0.04 | 0.04 | 306.5 |
| 3f1b1c5761618ec5 | step_mid | raw | mean672 | 0.05 | 0 | 0.939 | 0.939 | 491.0 |
| 3f1b1c5761618ec5 | step_mid | raw | mean672 | 0.005 | 0 | 0.524 | 0.524 | 491.0 |
| 3f1b1c5761618ec5 | step_mid | raw | scan_multiscale | 0.05 | 0 | 0.366 | 0.359 | 341.0 |
| 3f1b1c5761618ec5 | step_mid | raw | scan_multiscale | 0.005 | 0 | 0.02 | 0.02 | 374.5 |
| 3f1b1c5761618ec5 | step_mid | raw | mosum24 | 0.05 | 0 | 0.045 | 0.034 | 268.0 |
| 3f1b1c5761618ec5 | step_mid | raw | mosum24 | 0.005 | 0 | 0.002 | 0.002 | 383.0 |
| 3f1b1c5761618ec5 | step_mid | raw | mosum168 | 0.05 | 0 | 0.215 | 0.215 | 156.0 |
| 3f1b1c5761618ec5 | step_mid | raw | mosum168 | 0.005 | 0 | 0.019 | 0.019 | 158.0 |
| 3f1b1c5761618ec5 | step_mid | raw | ph_running | 0.05 | 0 | 0.6 | 0.6 | 309.0 |
| 3f1b1c5761618ec5 | step_mid | raw | ph_running | 0.005 | 0 | 0.141 | 0.141 | 410.0 |
| 3f1b1c5761618ec5 | step_mid | raw | clipped_cusum | 0.05 | 0 | 0.854 | 0.849 | 263.0 |
| 3f1b1c5761618ec5 | step_mid | raw | clipped_cusum | 0.005 | 0 | 0.524 | 0.524 | 384.0 |
| 3f1b1c5761618ec5 | ramp | raw | cusum025 | 0.05 | 0 | 0.94 | 0.932 | 421.0 |
| 3f1b1c5761618ec5 | ramp | raw | cusum025 | 0.005 | 0 | 0.474 | 0.474 | 491.0 |
| 3f1b1c5761618ec5 | ramp | raw | cusum050 | 0.05 | 0 | 0.69 | 0.678 | 459.5 |
| 3f1b1c5761618ec5 | ramp | raw | cusum050 | 0.005 | 0 | 0.171 | 0.169 | 486.0 |
| 3f1b1c5761618ec5 | ramp | raw | ewma005 | 0.05 | 0 | 0.189 | 0.176 | 422.0 |
| 3f1b1c5761618ec5 | ramp | raw | ewma005 | 0.005 | 0 | 0.025 | 0.021 | 437.0 |
| 3f1b1c5761618ec5 | ramp | raw | ewma020 | 0.05 | 0 | 0.105 | 0.09 | 394.5 |
| 3f1b1c5761618ec5 | ramp | raw | ewma020 | 0.005 | 0 | 0.01 | 0.008 | 357.5 |
| 3f1b1c5761618ec5 | ramp | raw | mean24 | 0.05 | 0 | 0.15 | 0.134 | 393.5 |
| 3f1b1c5761618ec5 | ramp | raw | mean24 | 0.005 | 0 | 0.018 | 0.014 | 452.0 |
| 3f1b1c5761618ec5 | ramp | raw | mean168 | 0.05 | 0 | 0.85 | 0.841 | 428.0 |
| 3f1b1c5761618ec5 | ramp | raw | mean168 | 0.005 | 0 | 0.135 | 0.134 | 476.0 |
| 3f1b1c5761618ec5 | ramp | raw | mean672 | 0.05 | 0 | 0.943 | 0.943 | 491.0 |
| 3f1b1c5761618ec5 | ramp | raw | mean672 | 0.005 | 0 | 0.542 | 0.542 | 491.0 |
| 3f1b1c5761618ec5 | ramp | raw | scan_multiscale | 0.05 | 0 | 0.617 | 0.603 | 474.0 |
| 3f1b1c5761618ec5 | ramp | raw | scan_multiscale | 0.005 | 0 | 0.053 | 0.049 | 481.0 |
| 3f1b1c5761618ec5 | ramp | raw | mosum24 | 0.05 | 0 | 0.062 | 0.044 | 339.0 |
| 3f1b1c5761618ec5 | ramp | raw | mosum24 | 0.005 | 0 | 0.007 | 0.005 | 466.0 |
| 3f1b1c5761618ec5 | ramp | raw | mosum168 | 0.05 | 0 | 0.314 | 0.314 | 357.5 |
| 3f1b1c5761618ec5 | ramp | raw | mosum168 | 0.005 | 0 | 0.03 | 0.03 | 409.5 |
| 3f1b1c5761618ec5 | ramp | raw | ph_running | 0.05 | 0 | 0.888 | 0.887 | 406.0 |
| 3f1b1c5761618ec5 | ramp | raw | ph_running | 0.005 | 0 | 0.47 | 0.47 | 479.0 |
| 3f1b1c5761618ec5 | ramp | raw | clipped_cusum | 0.05 | 0 | 0.983 | 0.977 | 399.0 |
| 3f1b1c5761618ec5 | ramp | raw | clipped_cusum | 0.005 | 0 | 0.738 | 0.738 | 472.5 |
| 3f1b1c5761618ec5 | repeat | raw | cusum025 | 0.05 | 0 | 0.18 | 0.178 | 316.0 |
| 3f1b1c5761618ec5 | repeat | raw | cusum025 | 0.005 | 0 | 0.016 | 0.015 | 449.0 |
| 3f1b1c5761618ec5 | repeat | raw | cusum050 | 0.05 | 0 | 0.123 | 0.119 | 299.0 |
| 3f1b1c5761618ec5 | repeat | raw | cusum050 | 0.005 | 0 | 0.011 | 0.01 | 369.5 |
| 3f1b1c5761618ec5 | repeat | raw | ewma005 | 0.05 | 0 | 0.09 | 0.086 | 279.5 |
| 3f1b1c5761618ec5 | repeat | raw | ewma005 | 0.005 | 0 | 0.01 | 0.009 | 364.0 |
| 3f1b1c5761618ec5 | repeat | raw | ewma020 | 0.05 | 0 | 0.067 | 0.059 | 308.0 |
| 3f1b1c5761618ec5 | repeat | raw | ewma020 | 0.005 | 0 | 0.007 | 0.006 | 321.0 |
| 3f1b1c5761618ec5 | repeat | raw | mean24 | 0.05 | 0 | 0.084 | 0.079 | 294.0 |
| 3f1b1c5761618ec5 | repeat | raw | mean24 | 0.005 | 0 | 0.01 | 0.009 | 345.0 |
| 3f1b1c5761618ec5 | repeat | raw | mean168 | 0.05 | 0 | 0.153 | 0.153 | 289.0 |
| 3f1b1c5761618ec5 | repeat | raw | mean168 | 0.005 | 0 | 0.013 | 0.013 | 317.0 |
| 3f1b1c5761618ec5 | repeat | raw | mean672 | 0.05 | 0 | 0.326 | 0.326 | 551.0 |
| 3f1b1c5761618ec5 | repeat | raw | mean672 | 0.005 | 0 | 0.054 | 0.054 | 551.0 |
| 3f1b1c5761618ec5 | repeat | raw | scan_multiscale | 0.05 | 0 | 0.093 | 0.089 | 285.0 |
| 3f1b1c5761618ec5 | repeat | raw | scan_multiscale | 0.005 | 0 | 0.009 | 0.008 | 368.0 |
| 3f1b1c5761618ec5 | repeat | raw | mosum24 | 0.05 | 0 | 0.061 | 0.057 | 332.0 |
| 3f1b1c5761618ec5 | repeat | raw | mosum24 | 0.005 | 0 | 0.005 | 0.004 | 327.5 |
| 3f1b1c5761618ec5 | repeat | raw | mosum168 | 0.05 | 0 | 0.088 | 0.088 | 380.5 |
| 3f1b1c5761618ec5 | repeat | raw | mosum168 | 0.005 | 0 | 0.01 | 0.01 | 387.5 |
| 3f1b1c5761618ec5 | repeat | raw | ph_running | 0.05 | 0 | 0.09 | 0.09 | 449.0 |
| 3f1b1c5761618ec5 | repeat | raw | ph_running | 0.005 | 0 | 0.006 | 0.006 | 453.0 |
| 3f1b1c5761618ec5 | repeat | raw | clipped_cusum | 0.05 | 0 | 0.22 | 0.218 | 306.5 |
| 3f1b1c5761618ec5 | repeat | raw | clipped_cusum | 0.005 | 0 | 0.032 | 0.032 | 449.0 |
| 3f1b1c5761618ec5 | scale | raw | cusum025 | 0.05 | 0 | 0.895 | 0.882 | 211.0 |
| 3f1b1c5761618ec5 | scale | raw | cusum025 | 0.005 | 0 | 0.626 | 0.626 | 342.0 |
| 3f1b1c5761618ec5 | scale | raw | cusum050 | 0.05 | 0 | 0.732 | 0.719 | 224.0 |
| 3f1b1c5761618ec5 | scale | raw | cusum050 | 0.005 | 0 | 0.37 | 0.37 | 330.0 |
| 3f1b1c5761618ec5 | scale | raw | ewma005 | 0.05 | 0 | 0.509 | 0.494 | 220.5 |
| 3f1b1c5761618ec5 | scale | raw | ewma005 | 0.005 | 0 | 0.09 | 0.089 | 260.0 |
| 3f1b1c5761618ec5 | scale | raw | ewma020 | 0.05 | 0 | 0.415 | 0.399 | 224.0 |
| 3f1b1c5761618ec5 | scale | raw | ewma020 | 0.005 | 0 | 0.066 | 0.065 | 273.0 |
| 3f1b1c5761618ec5 | scale | raw | mean24 | 0.05 | 0 | 0.435 | 0.421 | 229.0 |
| 3f1b1c5761618ec5 | scale | raw | mean24 | 0.005 | 0 | 0.07 | 0.069 | 254.0 |
| 3f1b1c5761618ec5 | scale | raw | mean168 | 0.05 | 0 | 0.84 | 0.831 | 188.0 |
| 3f1b1c5761618ec5 | scale | raw | mean168 | 0.005 | 0 | 0.279 | 0.279 | 277.0 |
| 3f1b1c5761618ec5 | scale | raw | mean672 | 0.05 | 0 | 0.949 | 0.949 | 491.0 |
| 3f1b1c5761618ec5 | scale | raw | mean672 | 0.005 | 0 | 0.723 | 0.723 | 491.0 |
| 3f1b1c5761618ec5 | scale | raw | scan_multiscale | 0.05 | 0 | 0.695 | 0.684 | 253.5 |
| 3f1b1c5761618ec5 | scale | raw | scan_multiscale | 0.005 | 0 | 0.196 | 0.195 | 327.0 |
| 3f1b1c5761618ec5 | scale | raw | mosum24 | 0.05 | 0 | 0.28 | 0.268 | 230.5 |
| 3f1b1c5761618ec5 | scale | raw | mosum24 | 0.005 | 0 | 0.051 | 0.05 | 214.5 |
| 3f1b1c5761618ec5 | scale | raw | mosum168 | 0.05 | 0 | 0.563 | 0.563 | 160.0 |
| 3f1b1c5761618ec5 | scale | raw | mosum168 | 0.005 | 0 | 0.143 | 0.143 | 174.0 |
| 3f1b1c5761618ec5 | scale | raw | ph_running | 0.05 | 0 | 0.762 | 0.762 | 236.5 |
| 3f1b1c5761618ec5 | scale | raw | ph_running | 0.005 | 0 | 0.365 | 0.365 | 357.0 |
| 3f1b1c5761618ec5 | scale | raw | clipped_cusum | 0.05 | 0 | 0.892 | 0.881 | 211.0 |
| 3f1b1c5761618ec5 | scale | raw | clipped_cusum | 0.005 | 0 | 0.664 | 0.664 | 330.0 |
| 3f1b1c5761618ec5 | step_early | raw | cusum025 | 0.05 | 0 | 0.896 | 0.896 | 344.0 |
| 3f1b1c5761618ec5 | step_early | raw | cusum025 | 0.005 | 0 | 0.52 | 0.52 | 513.0 |
| 3f1b1c5761618ec5 | step_early | raw | cusum050 | 0.05 | 0 | 0.445 | 0.445 | 376.0 |
| 3f1b1c5761618ec5 | step_early | raw | cusum050 | 0.005 | 0 | 0.117 | 0.117 | 437.0 |
| 3f1b1c5761618ec5 | step_early | raw | ewma005 | 0.05 | 0 | 0.165 | 0.165 | 344.0 |
| 3f1b1c5761618ec5 | step_early | raw | ewma005 | 0.005 | 0 | 0.015 | 0.015 | 380.0 |
| 3f1b1c5761618ec5 | step_early | raw | ewma020 | 0.05 | 0 | 0.105 | 0.105 | 337.0 |
| 3f1b1c5761618ec5 | step_early | raw | ewma020 | 0.005 | 0 | 0.005 | 0.005 | 386.0 |
| 3f1b1c5761618ec5 | step_early | raw | mean24 | 0.05 | 0 | 0.14 | 0.14 | 353.0 |
| 3f1b1c5761618ec5 | step_early | raw | mean24 | 0.005 | 0 | 0.009 | 0.009 | 373.0 |
| 3f1b1c5761618ec5 | step_early | raw | mean168 | 0.05 | 0 | 0.643 | 0.643 | 308.0 |
| 3f1b1c5761618ec5 | step_early | raw | mean168 | 0.005 | 0 | 0.064 | 0.064 | 375.0 |
| 3f1b1c5761618ec5 | step_early | raw | mean672 | 0.05 | 0 | 0.999 | 0.999 | 671.0 |
| 3f1b1c5761618ec5 | step_early | raw | mean672 | 0.005 | 0 | 0.857 | 0.857 | 671.0 |
| 3f1b1c5761618ec5 | step_early | raw | scan_multiscale | 0.05 | 0 | 0.619 | 0.619 | 549.0 |
| 3f1b1c5761618ec5 | step_early | raw | scan_multiscale | 0.005 | 0 | 0.068 | 0.068 | 671.0 |
| 3f1b1c5761618ec5 | step_early | raw | mosum24 | 0.05 | 0 | 0.051 | 0.051 | 368.0 |
| 3f1b1c5761618ec5 | step_early | raw | mosum24 | 0.005 | 0 | 0.002 | 0.002 | 333.5 |
| 3f1b1c5761618ec5 | step_early | raw | mosum168 | 0.05 | 0 | 0.051 | 0.051 | 488.0 |
| 3f1b1c5761618ec5 | step_early | raw | mosum168 | 0.005 | 0 | 0.007 | 0.007 | 444.0 |
| 3f1b1c5761618ec5 | step_early | raw | ph_running | 0.05 | 0 | 0.049 | 0.049 | 574.0 |
| 3f1b1c5761618ec5 | step_early | raw | ph_running | 0.005 | 0 | 0.002 | 0.002 | 551.5 |
| 3f1b1c5761618ec5 | step_early | raw | clipped_cusum | 0.05 | 0 | 0.937 | 0.937 | 298.0 |
| 3f1b1c5761618ec5 | step_early | raw | clipped_cusum | 0.005 | 0 | 0.714 | 0.714 | 463.5 |
| 7d879bd6ab7922df | ramp | raw | cusum025 | 0.05 | 0 | 0.992 | 0.983 | 396.0 |
| 7d879bd6ab7922df | ramp | raw | cusum025 | 0.005 | 0 | 0.525 | 0.524 | 486.0 |
| 7d879bd6ab7922df | ramp | raw | cusum050 | 0.05 | 0 | 0.827 | 0.812 | 440.0 |
| 7d879bd6ab7922df | ramp | raw | cusum050 | 0.005 | 0 | 0.274 | 0.273 | 490.0 |
| 7d879bd6ab7922df | ramp | raw | ewma005 | 0.05 | 0 | 0.405 | 0.396 | 429.5 |
| 7d879bd6ab7922df | ramp | raw | ewma005 | 0.005 | 0 | 0.078 | 0.076 | 444.0 |
| 7d879bd6ab7922df | ramp | raw | ewma020 | 0.05 | 0 | 0.205 | 0.194 | 408.0 |
| 7d879bd6ab7922df | ramp | raw | ewma020 | 0.005 | 0 | 0.046 | 0.045 | 429.0 |
| 7d879bd6ab7922df | ramp | raw | mean24 | 0.05 | 0 | 0.269 | 0.26 | 433.0 |
| 7d879bd6ab7922df | ramp | raw | mean24 | 0.005 | 0 | 0.045 | 0.045 | 445.0 |
| 7d879bd6ab7922df | ramp | raw | mean168 | 0.05 | 0 | 0.952 | 0.945 | 408.0 |
| 7d879bd6ab7922df | ramp | raw | mean168 | 0.005 | 0 | 0.202 | 0.201 | 482.0 |
| 7d879bd6ab7922df | ramp | raw | mean672 | 0.05 | 0 | 0.987 | 0.987 | 491.0 |
| 7d879bd6ab7922df | ramp | raw | mean672 | 0.005 | 0 | 0.622 | 0.622 | 491.0 |
| 7d879bd6ab7922df | ramp | raw | scan_multiscale | 0.05 | 0 | 0.917 | 0.903 | 438.0 |
| 7d879bd6ab7922df | ramp | raw | scan_multiscale | 0.005 | 0 | 0.259 | 0.257 | 496.0 |
| 7d879bd6ab7922df | ramp | raw | mosum24 | 0.05 | 0 | 0.06 | 0.053 | 235.0 |
| 7d879bd6ab7922df | ramp | raw | mosum24 | 0.005 | 0 | 0.007 | 0.005 | 170.0 |
| 7d879bd6ab7922df | ramp | raw | mosum168 | 0.05 | 0 | 0.359 | 0.359 | 338.0 |
| 7d879bd6ab7922df | ramp | raw | mosum168 | 0.005 | 0 | 0.046 | 0.046 | 329.0 |
| 7d879bd6ab7922df | ramp | raw | ph_running | 0.05 | 0 | 0.957 | 0.957 | 381.0 |
| 7d879bd6ab7922df | ramp | raw | ph_running | 0.005 | 0 | 0.708 | 0.708 | 468.0 |
| 7d879bd6ab7922df | ramp | raw | clipped_cusum | 0.05 | 0 | 0.994 | 0.985 | 390.0 |
| 7d879bd6ab7922df | ramp | raw | clipped_cusum | 0.005 | 0 | 0.587 | 0.586 | 486.0 |
| 7d879bd6ab7922df | null | raw | cusum025 | 0.05 | 0.06275 | 0.06275 |  |  |
| 7d879bd6ab7922df | null | raw | cusum025 | 0.005 | 0.003 | 0.003 |  |  |
| 7d879bd6ab7922df | null | raw | cusum050 | 0.05 | 0.06025 | 0.06025 |  |  |
| 7d879bd6ab7922df | null | raw | cusum050 | 0.005 | 0.00375 | 0.00375 |  |  |
| 7d879bd6ab7922df | null | raw | ewma005 | 0.05 | 0.053 | 0.053 |  |  |
| 7d879bd6ab7922df | null | raw | ewma005 | 0.005 | 0.00675 | 0.00675 |  |  |
| 7d879bd6ab7922df | null | raw | ewma020 | 0.05 | 0.05125 | 0.05125 |  |  |
| 7d879bd6ab7922df | null | raw | ewma020 | 0.005 | 0.0065 | 0.0065 |  |  |
| 7d879bd6ab7922df | null | raw | mean24 | 0.05 | 0.047 | 0.047 |  |  |
| 7d879bd6ab7922df | null | raw | mean24 | 0.005 | 0.0045 | 0.0045 |  |  |
| 7d879bd6ab7922df | null | raw | mean168 | 0.05 | 0.06 | 0.06 |  |  |
| 7d879bd6ab7922df | null | raw | mean168 | 0.005 | 0.00475 | 0.00475 |  |  |
| 7d879bd6ab7922df | null | raw | mean672 | 0.05 | 0.06025 | 0.06025 |  |  |
| 7d879bd6ab7922df | null | raw | mean672 | 0.005 | 0.00325 | 0.00325 |  |  |
| 7d879bd6ab7922df | null | raw | scan_multiscale | 0.05 | 0.0535 | 0.0535 |  |  |
| 7d879bd6ab7922df | null | raw | scan_multiscale | 0.005 | 0.00425 | 0.00425 |  |  |
| 7d879bd6ab7922df | null | raw | mosum24 | 0.05 | 0.046 | 0.046 |  |  |
| 7d879bd6ab7922df | null | raw | mosum24 | 0.005 | 0.00475 | 0.00475 |  |  |
| 7d879bd6ab7922df | null | raw | mosum168 | 0.05 | 0.053 | 0.053 |  |  |
| 7d879bd6ab7922df | null | raw | mosum168 | 0.005 | 0.00425 | 0.00425 |  |  |
| 7d879bd6ab7922df | null | raw | ph_running | 0.05 | 0.055 | 0.055 |  |  |
| 7d879bd6ab7922df | null | raw | ph_running | 0.005 | 0.00475 | 0.00475 |  |  |
| 7d879bd6ab7922df | null | raw | clipped_cusum | 0.05 | 0.06075 | 0.06075 |  |  |
| 7d879bd6ab7922df | null | raw | clipped_cusum | 0.005 | 0.00275 | 0.00275 |  |  |
| 7d879bd6ab7922df | step_late | raw | cusum025 | 0.05 | 0 | 0.144 | 0.096 | 84.5 |
| 7d879bd6ab7922df | step_late | raw | cusum025 | 0.005 | 0 | 0.012 | 0.012 | 83.5 |
| 7d879bd6ab7922df | step_late | raw | cusum050 | 0.05 | 0 | 0.13 | 0.076 | 78.5 |
| 7d879bd6ab7922df | step_late | raw | cusum050 | 0.005 | 0 | 0.012 | 0.011 | 66.0 |
| 7d879bd6ab7922df | step_late | raw | ewma005 | 0.05 | 0 | 0.108 | 0.063 | 72.0 |
| 7d879bd6ab7922df | step_late | raw | ewma005 | 0.005 | 0 | 0.019 | 0.015 | 79.0 |
| 7d879bd6ab7922df | step_late | raw | ewma020 | 0.05 | 0 | 0.073 | 0.039 | 60.0 |
| 7d879bd6ab7922df | step_late | raw | ewma020 | 0.005 | 0 | 0.015 | 0.009 | 86.0 |
| 7d879bd6ab7922df | step_late | raw | mean24 | 0.05 | 0 | 0.091 | 0.054 | 65.5 |
| 7d879bd6ab7922df | step_late | raw | mean24 | 0.005 | 0 | 0.013 | 0.01 | 88.5 |
| 7d879bd6ab7922df | step_late | raw | mean168 | 0.05 | 0 | 0.133 | 0.087 | 92.0 |
| 7d879bd6ab7922df | step_late | raw | mean168 | 0.005 | 0 | 0.012 | 0.01 | 88.0 |
| 7d879bd6ab7922df | step_late | raw | mean672 | 0.05 | 0 | 0.169 | 0.169 | 71.0 |
| 7d879bd6ab7922df | step_late | raw | mean672 | 0.005 | 0 | 0.022 | 0.022 | 74.5 |
| 7d879bd6ab7922df | step_late | raw | scan_multiscale | 0.05 | 0 | 0.12 | 0.068 | 69.0 |
| 7d879bd6ab7922df | step_late | raw | scan_multiscale | 0.005 | 0 | 0.012 | 0.01 | 86.5 |
| 7d879bd6ab7922df | step_late | raw | mosum24 | 0.05 | 0 | 0.052 | 0.017 | 26.0 |
| 7d879bd6ab7922df | step_late | raw | mosum24 | 0.005 | 0 | 0.004 | 0.002 | 13.5 |
| 7d879bd6ab7922df | step_late | raw | mosum168 | 0.05 | 0 | 0.14 | 0.103 | 91.0 |
| 7d879bd6ab7922df | step_late | raw | mosum168 | 0.005 | 0 | 0.019 | 0.016 | 97.5 |
| 7d879bd6ab7922df | step_late | raw | ph_running | 0.05 | 0 | 0.18 | 0.15 | 84.0 |
| 7d879bd6ab7922df | step_late | raw | ph_running | 0.005 | 0 | 0.029 | 0.028 | 85.5 |
| 7d879bd6ab7922df | step_late | raw | clipped_cusum | 0.05 | 0 | 0.145 | 0.097 | 86.0 |
| 7d879bd6ab7922df | step_late | raw | clipped_cusum | 0.005 | 0 | 0.01 | 0.01 | 69.0 |
| 7d879bd6ab7922df | scale | raw | cusum025 | 0.05 | 0 | 0.988 | 0.978 | 172.0 |
| 7d879bd6ab7922df | scale | raw | cusum025 | 0.005 | 0 | 0.792 | 0.792 | 340.5 |
| 7d879bd6ab7922df | scale | raw | cusum050 | 0.05 | 0 | 0.89 | 0.878 | 181.0 |
| 7d879bd6ab7922df | scale | raw | cusum050 | 0.005 | 0 | 0.509 | 0.509 | 320.0 |
| 7d879bd6ab7922df | scale | raw | ewma005 | 0.05 | 0 | 0.773 | 0.755 | 178.0 |
| 7d879bd6ab7922df | scale | raw | ewma005 | 0.005 | 0 | 0.351 | 0.35 | 247.0 |
| 7d879bd6ab7922df | scale | raw | ewma020 | 0.05 | 0 | 0.795 | 0.78 | 162.0 |
| 7d879bd6ab7922df | scale | raw | ewma020 | 0.005 | 0 | 0.491 | 0.488 | 221.0 |
| 7d879bd6ab7922df | scale | raw | mean24 | 0.05 | 0 | 0.681 | 0.669 | 192.0 |
| 7d879bd6ab7922df | scale | raw | mean24 | 0.005 | 0 | 0.291 | 0.29 | 240.5 |
| 7d879bd6ab7922df | scale | raw | mean168 | 0.05 | 0 | 0.944 | 0.936 | 161.0 |
| 7d879bd6ab7922df | scale | raw | mean168 | 0.005 | 0 | 0.372 | 0.372 | 264.5 |
| 7d879bd6ab7922df | scale | raw | mean672 | 0.05 | 0 | 0.996 | 0.996 | 491.0 |
| 7d879bd6ab7922df | scale | raw | mean672 | 0.005 | 0 | 0.899 | 0.899 | 491.0 |
| 7d879bd6ab7922df | scale | raw | scan_multiscale | 0.05 | 0 | 0.936 | 0.919 | 197.0 |
| 7d879bd6ab7922df | scale | raw | scan_multiscale | 0.005 | 0 | 0.489 | 0.488 | 329.0 |
| 7d879bd6ab7922df | scale | raw | mosum24 | 0.05 | 0 | 0.44 | 0.429 | 203.0 |
| 7d879bd6ab7922df | scale | raw | mosum24 | 0.005 | 0 | 0.13 | 0.126 | 220.0 |
| 7d879bd6ab7922df | scale | raw | mosum168 | 0.05 | 0 | 0.679 | 0.679 | 155.0 |
| 7d879bd6ab7922df | scale | raw | mosum168 | 0.005 | 0 | 0.219 | 0.219 | 161.0 |
| 7d879bd6ab7922df | scale | raw | ph_running | 0.05 | 0 | 0.908 | 0.908 | 206.0 |
| 7d879bd6ab7922df | scale | raw | ph_running | 0.005 | 0 | 0.593 | 0.593 | 334.0 |
| 7d879bd6ab7922df | scale | raw | clipped_cusum | 0.05 | 0 | 0.977 | 0.966 | 192.5 |
| 7d879bd6ab7922df | scale | raw | clipped_cusum | 0.005 | 0 | 0.699 | 0.699 | 364.0 |
| 7d879bd6ab7922df | pulse | raw | cusum025 | 0.05 | 0 | 0.292 | 0.278 | 67.5 |
| 7d879bd6ab7922df | pulse | raw | cusum025 | 0.005 | 0 | 0.021 | 0.021 | 239.0 |
| 7d879bd6ab7922df | pulse | raw | cusum050 | 0.05 | 0 | 0.321 | 0.304 | 59.5 |
| 7d879bd6ab7922df | pulse | raw | cusum050 | 0.005 | 0 | 0.018 | 0.018 | 74.0 |
| 7d879bd6ab7922df | pulse | raw | ewma005 | 0.05 | 0 | 0.205 | 0.189 | 50.0 |
| 7d879bd6ab7922df | pulse | raw | ewma005 | 0.005 | 0 | 0.027 | 0.027 | 49.0 |
| 7d879bd6ab7922df | pulse | raw | ewma020 | 0.05 | 0 | 0.134 | 0.117 | 52.0 |
| 7d879bd6ab7922df | pulse | raw | ewma020 | 0.005 | 0 | 0.02 | 0.019 | 35.0 |
| 7d879bd6ab7922df | pulse | raw | mean24 | 0.05 | 0 | 0.153 | 0.139 | 48.0 |
| 7d879bd6ab7922df | pulse | raw | mean24 | 0.005 | 0 | 0.016 | 0.016 | 35.0 |
| 7d879bd6ab7922df | pulse | raw | mean168 | 0.05 | 0 | 0.27 | 0.26 | 78.5 |
| 7d879bd6ab7922df | pulse | raw | mean168 | 0.005 | 0 | 0.016 | 0.016 | 84.0 |
| 7d879bd6ab7922df | pulse | raw | mean672 | 0.05 | 0 | 0.239 | 0.239 | 491.0 |
| 7d879bd6ab7922df | pulse | raw | mean672 | 0.005 | 0 | 0.023 | 0.023 | 491.0 |
| 7d879bd6ab7922df | pulse | raw | scan_multiscale | 0.05 | 0 | 0.287 | 0.273 | 63.0 |
| 7d879bd6ab7922df | pulse | raw | scan_multiscale | 0.005 | 0 | 0.026 | 0.026 | 66.5 |
| 7d879bd6ab7922df | pulse | raw | mosum24 | 0.05 | 0 | 0.084 | 0.074 | 23.0 |
| 7d879bd6ab7922df | pulse | raw | mosum24 | 0.005 | 0 | 0.007 | 0.007 | 31.0 |
| 7d879bd6ab7922df | pulse | raw | mosum168 | 0.05 | 0 | 0.159 | 0.159 | 155.0 |
| 7d879bd6ab7922df | pulse | raw | mosum168 | 0.005 | 0 | 0.016 | 0.016 | 155.0 |
| 7d879bd6ab7922df | pulse | raw | ph_running | 0.05 | 0 | 0.134 | 0.134 | 76.0 |
| 7d879bd6ab7922df | pulse | raw | ph_running | 0.005 | 0 | 0.012 | 0.012 | 397.0 |
| 7d879bd6ab7922df | pulse | raw | clipped_cusum | 0.05 | 0 | 0.311 | 0.3 | 67.0 |
| 7d879bd6ab7922df | pulse | raw | clipped_cusum | 0.005 | 0 | 0.021 | 0.021 | 237.0 |
| 7d879bd6ab7922df | step_mid | raw | cusum025 | 0.05 | 0 | 0.915 | 0.904 | 262.0 |
| 7d879bd6ab7922df | step_mid | raw | cusum025 | 0.005 | 0 | 0.361 | 0.361 | 412.0 |
| 7d879bd6ab7922df | step_mid | raw | cusum050 | 0.05 | 0 | 0.456 | 0.445 | 254.0 |
| 7d879bd6ab7922df | step_mid | raw | cusum050 | 0.005 | 0 | 0.094 | 0.094 | 342.0 |
| 7d879bd6ab7922df | step_mid | raw | ewma005 | 0.05 | 0 | 0.258 | 0.247 | 257.0 |
| 7d879bd6ab7922df | step_mid | raw | ewma005 | 0.005 | 0 | 0.036 | 0.035 | 283.0 |
| 7d879bd6ab7922df | step_mid | raw | ewma020 | 0.05 | 0 | 0.147 | 0.137 | 267.0 |
| 7d879bd6ab7922df | step_mid | raw | ewma020 | 0.005 | 0 | 0.026 | 0.026 | 253.0 |
| 7d879bd6ab7922df | step_mid | raw | mean24 | 0.05 | 0 | 0.194 | 0.187 | 250.0 |
| 7d879bd6ab7922df | step_mid | raw | mean24 | 0.005 | 0 | 0.024 | 0.024 | 243.0 |
| 7d879bd6ab7922df | step_mid | raw | mean168 | 0.05 | 0 | 0.66 | 0.653 | 211.0 |
| 7d879bd6ab7922df | step_mid | raw | mean168 | 0.005 | 0 | 0.066 | 0.066 | 324.5 |
| 7d879bd6ab7922df | step_mid | raw | mean672 | 0.05 | 0 | 0.992 | 0.992 | 491.0 |
| 7d879bd6ab7922df | step_mid | raw | mean672 | 0.005 | 0 | 0.629 | 0.629 | 491.0 |
| 7d879bd6ab7922df | step_mid | raw | scan_multiscale | 0.05 | 0 | 0.673 | 0.666 | 309.0 |
| 7d879bd6ab7922df | step_mid | raw | scan_multiscale | 0.005 | 0 | 0.108 | 0.107 | 390.0 |
| 7d879bd6ab7922df | step_mid | raw | mosum24 | 0.05 | 0 | 0.051 | 0.039 | 140.0 |
| 7d879bd6ab7922df | step_mid | raw | mosum24 | 0.005 | 0 | 0.006 | 0.004 | 73.5 |
| 7d879bd6ab7922df | step_mid | raw | mosum168 | 0.05 | 0 | 0.329 | 0.329 | 156.0 |
| 7d879bd6ab7922df | step_mid | raw | mosum168 | 0.005 | 0 | 0.036 | 0.036 | 158.5 |
| 7d879bd6ab7922df | step_mid | raw | ph_running | 0.05 | 0 | 0.722 | 0.722 | 281.0 |
| 7d879bd6ab7922df | step_mid | raw | ph_running | 0.005 | 0 | 0.243 | 0.243 | 415.0 |
| 7d879bd6ab7922df | step_mid | raw | clipped_cusum | 0.05 | 0 | 0.924 | 0.915 | 256.0 |
| 7d879bd6ab7922df | step_mid | raw | clipped_cusum | 0.005 | 0 | 0.39 | 0.39 | 410.0 |
| 7d879bd6ab7922df | repeat | raw | cusum025 | 0.05 | 0 | 0.183 | 0.181 | 276.0 |
| 7d879bd6ab7922df | repeat | raw | cusum025 | 0.005 | 0 | 0.019 | 0.019 | 283.0 |
| 7d879bd6ab7922df | repeat | raw | cusum050 | 0.05 | 0 | 0.163 | 0.158 | 260.5 |
| 7d879bd6ab7922df | repeat | raw | cusum050 | 0.005 | 0 | 0.014 | 0.013 | 270.0 |
| 7d879bd6ab7922df | repeat | raw | ewma005 | 0.05 | 0 | 0.148 | 0.139 | 265.0 |
| 7d879bd6ab7922df | repeat | raw | ewma005 | 0.005 | 0 | 0.023 | 0.022 | 272.5 |
| 7d879bd6ab7922df | repeat | raw | ewma020 | 0.05 | 0 | 0.101 | 0.094 | 252.5 |
| 7d879bd6ab7922df | repeat | raw | ewma020 | 0.005 | 0 | 0.021 | 0.019 | 286.0 |
| 7d879bd6ab7922df | repeat | raw | mean24 | 0.05 | 0 | 0.127 | 0.12 | 256.0 |
| 7d879bd6ab7922df | repeat | raw | mean24 | 0.005 | 0 | 0.017 | 0.016 | 267.5 |
| 7d879bd6ab7922df | repeat | raw | mean168 | 0.05 | 0 | 0.146 | 0.146 | 257.5 |
| 7d879bd6ab7922df | repeat | raw | mean168 | 0.005 | 0 | 0.013 | 0.013 | 275.0 |
| 7d879bd6ab7922df | repeat | raw | mean672 | 0.05 | 0 | 0.38 | 0.38 | 551.0 |
| 7d879bd6ab7922df | repeat | raw | mean672 | 0.005 | 0 | 0.048 | 0.048 | 551.0 |
| 7d879bd6ab7922df | repeat | raw | scan_multiscale | 0.05 | 0 | 0.153 | 0.148 | 269.5 |
| 7d879bd6ab7922df | repeat | raw | scan_multiscale | 0.005 | 0 | 0.016 | 0.015 | 288.0 |
| 7d879bd6ab7922df | repeat | raw | mosum24 | 0.05 | 0 | 0.107 | 0.103 | 260.0 |
| 7d879bd6ab7922df | repeat | raw | mosum24 | 0.005 | 0 | 0.005 | 0.005 | 502.0 |
| 7d879bd6ab7922df | repeat | raw | mosum168 | 0.05 | 0 | 0.071 | 0.071 | 382.0 |
| 7d879bd6ab7922df | repeat | raw | mosum168 | 0.005 | 0 | 0.007 | 0.007 | 377.0 |
| 7d879bd6ab7922df | repeat | raw | ph_running | 0.05 | 0 | 0.09 | 0.09 | 362.0 |
| 7d879bd6ab7922df | repeat | raw | ph_running | 0.005 | 0 | 0.009 | 0.009 | 405.0 |
| 7d879bd6ab7922df | repeat | raw | clipped_cusum | 0.05 | 0 | 0.187 | 0.185 | 279.0 |
| 7d879bd6ab7922df | repeat | raw | clipped_cusum | 0.005 | 0 | 0.018 | 0.018 | 284.0 |
| 7d879bd6ab7922df | step_early | raw | cusum025 | 0.05 | 0 | 0.956 | 0.956 | 292.0 |
| 7d879bd6ab7922df | step_early | raw | cusum025 | 0.005 | 0 | 0.597 | 0.597 | 528.0 |
| 7d879bd6ab7922df | step_early | raw | cusum050 | 0.05 | 0 | 0.546 | 0.546 | 349.0 |
| 7d879bd6ab7922df | step_early | raw | cusum050 | 0.005 | 0 | 0.163 | 0.163 | 488.0 |
| 7d879bd6ab7922df | step_early | raw | ewma005 | 0.05 | 0 | 0.321 | 0.321 | 333.0 |
| 7d879bd6ab7922df | step_early | raw | ewma005 | 0.005 | 0 | 0.056 | 0.056 | 384.0 |
| 7d879bd6ab7922df | step_early | raw | ewma020 | 0.05 | 0 | 0.203 | 0.203 | 338.0 |
| 7d879bd6ab7922df | step_early | raw | ewma020 | 0.005 | 0 | 0.043 | 0.043 | 343.0 |
| 7d879bd6ab7922df | step_early | raw | mean24 | 0.05 | 0 | 0.233 | 0.233 | 329.0 |
| 7d879bd6ab7922df | step_early | raw | mean24 | 0.005 | 0 | 0.027 | 0.027 | 389.0 |
| 7d879bd6ab7922df | step_early | raw | mean168 | 0.05 | 0 | 0.733 | 0.733 | 281.0 |
| 7d879bd6ab7922df | step_early | raw | mean168 | 0.005 | 0 | 0.099 | 0.099 | 376.0 |
| 7d879bd6ab7922df | step_early | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 671.0 |
| 7d879bd6ab7922df | step_early | raw | mean672 | 0.005 | 0 | 0.928 | 0.928 | 671.0 |
| 7d879bd6ab7922df | step_early | raw | scan_multiscale | 0.05 | 0 | 0.911 | 0.911 | 397.0 |
| 7d879bd6ab7922df | step_early | raw | scan_multiscale | 0.005 | 0 | 0.29 | 0.29 | 671.0 |
| 7d879bd6ab7922df | step_early | raw | mosum24 | 0.05 | 0 | 0.047 | 0.047 | 386.0 |
| 7d879bd6ab7922df | step_early | raw | mosum24 | 0.005 | 0 | 0.003 | 0.003 | 561.0 |
| 7d879bd6ab7922df | step_early | raw | mosum168 | 0.05 | 0 | 0.065 | 0.065 | 522.0 |
| 7d879bd6ab7922df | step_early | raw | mosum168 | 0.005 | 0 | 0.006 | 0.006 | 621.0 |
| 7d879bd6ab7922df | step_early | raw | ph_running | 0.05 | 0 | 0.052 | 0.052 | 549.5 |
| 7d879bd6ab7922df | step_early | raw | ph_running | 0.005 | 0 | 0.008 | 0.008 | 656.0 |
| 7d879bd6ab7922df | step_early | raw | clipped_cusum | 0.05 | 0 | 0.957 | 0.957 | 284.0 |
| 7d879bd6ab7922df | step_early | raw | clipped_cusum | 0.005 | 0 | 0.635 | 0.635 | 520.0 |
| 02b7ff05f2975dd8 | null | raw | cusum025 | 0.05 | 0.05925 | 0.05925 |  |  |
| 02b7ff05f2975dd8 | null | raw | cusum025 | 0.005 | 0.007 | 0.007 |  |  |
| 02b7ff05f2975dd8 | null | raw | cusum050 | 0.05 | 0.06075 | 0.06075 |  |  |
| 02b7ff05f2975dd8 | null | raw | cusum050 | 0.005 | 0.006 | 0.006 |  |  |
| 02b7ff05f2975dd8 | null | raw | ewma005 | 0.05 | 0.0585 | 0.0585 |  |  |
| 02b7ff05f2975dd8 | null | raw | ewma005 | 0.005 | 0.00525 | 0.00525 |  |  |
| 02b7ff05f2975dd8 | null | raw | ewma020 | 0.05 | 0.05925 | 0.05925 |  |  |
| 02b7ff05f2975dd8 | null | raw | ewma020 | 0.005 | 0.006 | 0.006 |  |  |
| 02b7ff05f2975dd8 | null | raw | mean24 | 0.05 | 0.05975 | 0.05975 |  |  |
| 02b7ff05f2975dd8 | null | raw | mean24 | 0.005 | 0.00575 | 0.00575 |  |  |
| 02b7ff05f2975dd8 | null | raw | mean168 | 0.05 | 0.058 | 0.058 |  |  |
| 02b7ff05f2975dd8 | null | raw | mean168 | 0.005 | 0.006 | 0.006 |  |  |
| 02b7ff05f2975dd8 | null | raw | mean672 | 0.05 | 0.059 | 0.059 |  |  |
| 02b7ff05f2975dd8 | null | raw | mean672 | 0.005 | 0.00575 | 0.00575 |  |  |
| 02b7ff05f2975dd8 | null | raw | scan_multiscale | 0.05 | 0.05975 | 0.05975 |  |  |
| 02b7ff05f2975dd8 | null | raw | scan_multiscale | 0.005 | 0.00575 | 0.00575 |  |  |
| 02b7ff05f2975dd8 | null | raw | mosum24 | 0.05 | 0.0625 | 0.0625 |  |  |
| 02b7ff05f2975dd8 | null | raw | mosum24 | 0.005 | 0.00625 | 0.00625 |  |  |
| 02b7ff05f2975dd8 | null | raw | mosum168 | 0.05 | 0.054 | 0.054 |  |  |
| 02b7ff05f2975dd8 | null | raw | mosum168 | 0.005 | 0.005 | 0.005 |  |  |
| 02b7ff05f2975dd8 | null | raw | ph_running | 0.05 | 0.05425 | 0.05425 |  |  |
| 02b7ff05f2975dd8 | null | raw | ph_running | 0.005 | 0.0065 | 0.0065 |  |  |
| 02b7ff05f2975dd8 | null | raw | clipped_cusum | 0.05 | 0.06075 | 0.06075 |  |  |
| 02b7ff05f2975dd8 | null | raw | clipped_cusum | 0.005 | 0.00575 | 0.00575 |  |  |
| 02b7ff05f2975dd8 | step_mid | raw | cusum025 | 0.05 | 0 | 0.992 | 0.978 | 213.0 |
| 02b7ff05f2975dd8 | step_mid | raw | cusum025 | 0.005 | 0 | 0.688 | 0.685 | 398.0 |
| 02b7ff05f2975dd8 | step_mid | raw | cusum050 | 0.05 | 0 | 0.371 | 0.357 | 285.0 |
| 02b7ff05f2975dd8 | step_mid | raw | cusum050 | 0.005 | 0 | 0.035 | 0.032 | 418.5 |
| 02b7ff05f2975dd8 | step_mid | raw | ewma005 | 0.05 | 0 | 0.109 | 0.095 | 229.0 |
| 02b7ff05f2975dd8 | step_mid | raw | ewma005 | 0.005 | 0 | 0.014 | 0.011 | 290.0 |
| 02b7ff05f2975dd8 | step_mid | raw | ewma020 | 0.05 | 0 | 0.065 | 0.054 | 263.5 |
| 02b7ff05f2975dd8 | step_mid | raw | ewma020 | 0.005 | 0 | 0.012 | 0.008 | 207.0 |
| 02b7ff05f2975dd8 | step_mid | raw | mean24 | 0.05 | 0 | 0.11 | 0.096 | 245.5 |
| 02b7ff05f2975dd8 | step_mid | raw | mean24 | 0.005 | 0 | 0.014 | 0.011 | 291.0 |
| 02b7ff05f2975dd8 | step_mid | raw | mean168 | 0.05 | 0 | 0.984 | 0.971 | 153.0 |
| 02b7ff05f2975dd8 | step_mid | raw | mean168 | 0.005 | 0 | 0.149 | 0.147 | 289.0 |
| 02b7ff05f2975dd8 | step_mid | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 02b7ff05f2975dd8 | step_mid | raw | mean672 | 0.005 | 0 | 0.983 | 0.983 | 491.0 |
| 02b7ff05f2975dd8 | step_mid | raw | scan_multiscale | 0.05 | 0 | 0.531 | 0.516 | 353.0 |
| 02b7ff05f2975dd8 | step_mid | raw | scan_multiscale | 0.005 | 0 | 0.014 | 0.011 | 291.0 |
| 02b7ff05f2975dd8 | step_mid | raw | mosum24 | 0.05 | 0 | 0.064 | 0.052 | 275.0 |
| 02b7ff05f2975dd8 | step_mid | raw | mosum24 | 0.005 | 0 | 0.013 | 0.009 | 127.0 |
| 02b7ff05f2975dd8 | step_mid | raw | mosum168 | 0.05 | 0 | 0.587 | 0.587 | 155.0 |
| 02b7ff05f2975dd8 | step_mid | raw | mosum168 | 0.005 | 0 | 0.041 | 0.041 | 156.0 |
| 02b7ff05f2975dd8 | step_mid | raw | ph_running | 0.05 | 0 | 0.904 | 0.894 | 216.0 |
| 02b7ff05f2975dd8 | step_mid | raw | ph_running | 0.005 | 0 | 0.412 | 0.41 | 389.5 |
| 02b7ff05f2975dd8 | step_mid | raw | clipped_cusum | 0.05 | 0 | 0.997 | 0.983 | 111.0 |
| 02b7ff05f2975dd8 | step_mid | raw | clipped_cusum | 0.005 | 0 | 0.995 | 0.994 | 172.0 |
| 02b7ff05f2975dd8 | step_early | raw | cusum025 | 0.05 | 0 | 0.997 | 0.997 | 226.0 |
| 02b7ff05f2975dd8 | step_early | raw | cusum025 | 0.005 | 0 | 0.917 | 0.917 | 450.0 |
| 02b7ff05f2975dd8 | step_early | raw | cusum050 | 0.05 | 0 | 0.461 | 0.461 | 380.0 |
| 02b7ff05f2975dd8 | step_early | raw | cusum050 | 0.005 | 0 | 0.061 | 0.061 | 513.0 |
| 02b7ff05f2975dd8 | step_early | raw | ewma005 | 0.05 | 0 | 0.125 | 0.125 | 340.0 |
| 02b7ff05f2975dd8 | step_early | raw | ewma005 | 0.005 | 0 | 0.008 | 0.008 | 485.5 |
| 02b7ff05f2975dd8 | step_early | raw | ewma020 | 0.05 | 0 | 0.073 | 0.073 | 343.0 |
| 02b7ff05f2975dd8 | step_early | raw | ewma020 | 0.005 | 0 | 0.007 | 0.007 | 373.0 |
| 02b7ff05f2975dd8 | step_early | raw | mean24 | 0.05 | 0 | 0.122 | 0.122 | 322.0 |
| 02b7ff05f2975dd8 | step_early | raw | mean24 | 0.005 | 0 | 0.008 | 0.008 | 486.5 |
| 02b7ff05f2975dd8 | step_early | raw | mean168 | 0.05 | 0 | 0.994 | 0.994 | 167.0 |
| 02b7ff05f2975dd8 | step_early | raw | mean168 | 0.005 | 0 | 0.18 | 0.18 | 370.5 |
| 02b7ff05f2975dd8 | step_early | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 671.0 |
| 02b7ff05f2975dd8 | step_early | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 671.0 |
| 02b7ff05f2975dd8 | step_early | raw | scan_multiscale | 0.05 | 0 | 0.934 | 0.934 | 596.5 |
| 02b7ff05f2975dd8 | step_early | raw | scan_multiscale | 0.005 | 0 | 0.008 | 0.008 | 486.5 |
| 02b7ff05f2975dd8 | step_early | raw | mosum24 | 0.05 | 0 | 0.064 | 0.064 | 397.5 |
| 02b7ff05f2975dd8 | step_early | raw | mosum24 | 0.005 | 0 | 0.006 | 0.006 | 310.5 |
| 02b7ff05f2975dd8 | step_early | raw | mosum168 | 0.05 | 0 | 0.058 | 0.058 | 552.0 |
| 02b7ff05f2975dd8 | step_early | raw | mosum168 | 0.005 | 0 | 0.006 | 0.006 | 386.5 |
| 02b7ff05f2975dd8 | step_early | raw | ph_running | 0.05 | 0 | 0.054 | 0.054 | 521.0 |
| 02b7ff05f2975dd8 | step_early | raw | ph_running | 0.005 | 0 | 0.008 | 0.008 | 464.0 |
| 02b7ff05f2975dd8 | step_early | raw | clipped_cusum | 0.05 | 0 | 1 | 1.0 | 121.5 |
| 02b7ff05f2975dd8 | step_early | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 182.0 |
| 02b7ff05f2975dd8 | repeat | raw | cusum025 | 0.05 | 0 | 0.243 | 0.24 | 280.5 |
| 02b7ff05f2975dd8 | repeat | raw | cusum025 | 0.005 | 0 | 0.016 | 0.015 | 295.0 |
| 02b7ff05f2975dd8 | repeat | raw | cusum050 | 0.05 | 0 | 0.121 | 0.117 | 272.0 |
| 02b7ff05f2975dd8 | repeat | raw | cusum050 | 0.005 | 0 | 0.005 | 0.004 | 465.5 |
| 02b7ff05f2975dd8 | repeat | raw | ewma005 | 0.05 | 0 | 0.07 | 0.066 | 256.0 |
| 02b7ff05f2975dd8 | repeat | raw | ewma005 | 0.005 | 0 | 0.005 | 0.004 | 464.5 |
| 02b7ff05f2975dd8 | repeat | raw | ewma020 | 0.05 | 0 | 0.057 | 0.052 | 245.5 |
| 02b7ff05f2975dd8 | repeat | raw | ewma020 | 0.005 | 0 | 0.005 | 0.004 | 464.0 |
| 02b7ff05f2975dd8 | repeat | raw | mean24 | 0.05 | 0 | 0.087 | 0.082 | 254.5 |
| 02b7ff05f2975dd8 | repeat | raw | mean24 | 0.005 | 0 | 0.004 | 0.003 | 443.0 |
| 02b7ff05f2975dd8 | repeat | raw | mean168 | 0.05 | 0 | 0.313 | 0.313 | 277.0 |
| 02b7ff05f2975dd8 | repeat | raw | mean168 | 0.005 | 0 | 0.013 | 0.013 | 342.0 |
| 02b7ff05f2975dd8 | repeat | raw | mean672 | 0.05 | 0 | 0.639 | 0.639 | 551.0 |
| 02b7ff05f2975dd8 | repeat | raw | mean672 | 0.005 | 0 | 0.107 | 0.107 | 551.0 |
| 02b7ff05f2975dd8 | repeat | raw | scan_multiscale | 0.05 | 0 | 0.095 | 0.09 | 257.0 |
| 02b7ff05f2975dd8 | repeat | raw | scan_multiscale | 0.005 | 0 | 0.004 | 0.003 | 443.0 |
| 02b7ff05f2975dd8 | repeat | raw | mosum24 | 0.05 | 0 | 0.068 | 0.065 | 255.0 |
| 02b7ff05f2975dd8 | repeat | raw | mosum24 | 0.005 | 0 | 0.004 | 0.004 | 466.5 |
| 02b7ff05f2975dd8 | repeat | raw | mosum168 | 0.05 | 0 | 0.125 | 0.125 | 386.0 |
| 02b7ff05f2975dd8 | repeat | raw | mosum168 | 0.005 | 0 | 0.004 | 0.004 | 413.0 |
| 02b7ff05f2975dd8 | repeat | raw | ph_running | 0.05 | 0 | 0.155 | 0.155 | 297.0 |
| 02b7ff05f2975dd8 | repeat | raw | ph_running | 0.005 | 0 | 0.005 | 0.005 | 489.0 |
| 02b7ff05f2975dd8 | repeat | raw | clipped_cusum | 0.05 | 0 | 0.817 | 0.815 | 129.0 |
| 02b7ff05f2975dd8 | repeat | raw | clipped_cusum | 0.005 | 0 | 0.267 | 0.267 | 275.0 |
| 02b7ff05f2975dd8 | scale | raw | cusum025 | 0.05 | 0 | 0.924 | 0.913 | 180.0 |
| 02b7ff05f2975dd8 | scale | raw | cusum025 | 0.005 | 0 | 0.648 | 0.648 | 343.0 |
| 02b7ff05f2975dd8 | scale | raw | cusum050 | 0.05 | 0 | 0.596 | 0.585 | 222.0 |
| 02b7ff05f2975dd8 | scale | raw | cusum050 | 0.005 | 0 | 0.155 | 0.155 | 368.0 |
| 02b7ff05f2975dd8 | scale | raw | ewma005 | 0.05 | 0 | 0.322 | 0.31 | 246.5 |
| 02b7ff05f2975dd8 | scale | raw | ewma005 | 0.005 | 0 | 0.016 | 0.016 | 254.0 |
| 02b7ff05f2975dd8 | scale | raw | ewma020 | 0.05 | 0 | 0.193 | 0.181 | 245.0 |
| 02b7ff05f2975dd8 | scale | raw | ewma020 | 0.005 | 0 | 0.015 | 0.015 | 248.0 |
| 02b7ff05f2975dd8 | scale | raw | mean24 | 0.05 | 0 | 0.333 | 0.32 | 243.0 |
| 02b7ff05f2975dd8 | scale | raw | mean24 | 0.005 | 0 | 0.022 | 0.022 | 255.0 |
| 02b7ff05f2975dd8 | scale | raw | mean168 | 0.05 | 0 | 0.941 | 0.934 | 148.0 |
| 02b7ff05f2975dd8 | scale | raw | mean168 | 0.005 | 0 | 0.377 | 0.377 | 269.0 |
| 02b7ff05f2975dd8 | scale | raw | mean672 | 0.05 | 0 | 0.993 | 0.993 | 491.0 |
| 02b7ff05f2975dd8 | scale | raw | mean672 | 0.005 | 0 | 0.88 | 0.88 | 491.0 |
| 02b7ff05f2975dd8 | scale | raw | scan_multiscale | 0.05 | 0 | 0.593 | 0.58 | 299.0 |
| 02b7ff05f2975dd8 | scale | raw | scan_multiscale | 0.005 | 0 | 0.022 | 0.022 | 255.0 |
| 02b7ff05f2975dd8 | scale | raw | mosum24 | 0.05 | 0 | 0.212 | 0.207 | 250.0 |
| 02b7ff05f2975dd8 | scale | raw | mosum24 | 0.005 | 0 | 0.022 | 0.022 | 254.5 |
| 02b7ff05f2975dd8 | scale | raw | mosum168 | 0.05 | 0 | 0.701 | 0.701 | 155.0 |
| 02b7ff05f2975dd8 | scale | raw | mosum168 | 0.005 | 0 | 0.155 | 0.155 | 163.0 |
| 02b7ff05f2975dd8 | scale | raw | ph_running | 0.05 | 0 | 0.888 | 0.883 | 197.0 |
| 02b7ff05f2975dd8 | scale | raw | ph_running | 0.005 | 0 | 0.501 | 0.501 | 345.0 |
| 02b7ff05f2975dd8 | scale | raw | clipped_cusum | 0.05 | 0 | 0.959 | 0.948 | 116.0 |
| 02b7ff05f2975dd8 | scale | raw | clipped_cusum | 0.005 | 0 | 0.905 | 0.905 | 181.0 |
| 02b7ff05f2975dd8 | ramp | raw | cusum025 | 0.05 | 0 | 1 | 0.988 | 361.0 |
| 02b7ff05f2975dd8 | ramp | raw | cusum025 | 0.005 | 0 | 0.912 | 0.912 | 471.0 |
| 02b7ff05f2975dd8 | ramp | raw | cusum050 | 0.05 | 0 | 0.888 | 0.874 | 458.0 |
| 02b7ff05f2975dd8 | ramp | raw | cusum050 | 0.005 | 0 | 0.121 | 0.121 | 513.0 |
| 02b7ff05f2975dd8 | ramp | raw | ewma005 | 0.05 | 0 | 0.125 | 0.109 | 404.0 |
| 02b7ff05f2975dd8 | ramp | raw | ewma005 | 0.005 | 0 | 0 | 0.0 |  |
| 02b7ff05f2975dd8 | ramp | raw | ewma020 | 0.05 | 0 | 0.07 | 0.054 | 328.5 |
| 02b7ff05f2975dd8 | ramp | raw | ewma020 | 0.005 | 0 | 0 | 0.0 |  |
| 02b7ff05f2975dd8 | ramp | raw | mean24 | 0.05 | 0 | 0.129 | 0.113 | 391.0 |
| 02b7ff05f2975dd8 | ramp | raw | mean24 | 0.005 | 0 | 0.001 | 0.001 | 200.0 |
| 02b7ff05f2975dd8 | ramp | raw | mean168 | 0.05 | 0 | 1 | 0.993 | 326.0 |
| 02b7ff05f2975dd8 | ramp | raw | mean168 | 0.005 | 0 | 0.633 | 0.633 | 485.0 |
| 02b7ff05f2975dd8 | ramp | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 02b7ff05f2975dd8 | ramp | raw | mean672 | 0.005 | 0 | 0.976 | 0.976 | 491.0 |
| 02b7ff05f2975dd8 | ramp | raw | scan_multiscale | 0.05 | 0 | 0.885 | 0.869 | 471.0 |
| 02b7ff05f2975dd8 | ramp | raw | scan_multiscale | 0.005 | 0 | 0.001 | 0.001 | 200.0 |
| 02b7ff05f2975dd8 | ramp | raw | mosum24 | 0.05 | 0 | 0.065 | 0.052 | 327.0 |
| 02b7ff05f2975dd8 | ramp | raw | mosum24 | 0.005 | 0 | 0.001 | 0.0 |  |
| 02b7ff05f2975dd8 | ramp | raw | mosum168 | 0.05 | 0 | 0.625 | 0.625 | 336.0 |
| 02b7ff05f2975dd8 | ramp | raw | mosum168 | 0.005 | 0 | 0.03 | 0.03 | 359.5 |
| 02b7ff05f2975dd8 | ramp | raw | ph_running | 0.05 | 0 | 0.997 | 0.994 | 337.5 |
| 02b7ff05f2975dd8 | ramp | raw | ph_running | 0.005 | 0 | 0.913 | 0.913 | 444.0 |
| 02b7ff05f2975dd8 | ramp | raw | clipped_cusum | 0.05 | 0 | 1 | 0.99 | 295.0 |
| 02b7ff05f2975dd8 | ramp | raw | clipped_cusum | 0.005 | 0 | 1 | 0.999 | 341.0 |
| 02b7ff05f2975dd8 | step_late | raw | cusum025 | 0.05 | 0 | 0.177 | 0.133 | 89.0 |
| 02b7ff05f2975dd8 | step_late | raw | cusum025 | 0.005 | 0 | 0.008 | 0.004 | 90.0 |
| 02b7ff05f2975dd8 | step_late | raw | cusum050 | 0.05 | 0 | 0.085 | 0.041 | 80.0 |
| 02b7ff05f2975dd8 | step_late | raw | cusum050 | 0.005 | 0 | 0.005 | 0.001 | 18.0 |
| 02b7ff05f2975dd8 | step_late | raw | ewma005 | 0.05 | 0 | 0.064 | 0.019 | 63.0 |
| 02b7ff05f2975dd8 | step_late | raw | ewma005 | 0.005 | 0 | 0.005 | 0.001 | 18.0 |
| 02b7ff05f2975dd8 | step_late | raw | ewma020 | 0.05 | 0 | 0.058 | 0.013 | 61.0 |
| 02b7ff05f2975dd8 | step_late | raw | ewma020 | 0.005 | 0 | 0.005 | 0.001 | 18.0 |
| 02b7ff05f2975dd8 | step_late | raw | mean24 | 0.05 | 0 | 0.062 | 0.026 | 60.0 |
| 02b7ff05f2975dd8 | step_late | raw | mean24 | 0.005 | 0 | 0.005 | 0.001 | 18.0 |
| 02b7ff05f2975dd8 | step_late | raw | mean168 | 0.05 | 0 | 0.265 | 0.221 | 99.0 |
| 02b7ff05f2975dd8 | step_late | raw | mean168 | 0.005 | 0 | 0.009 | 0.005 | 71.0 |
| 02b7ff05f2975dd8 | step_late | raw | mean672 | 0.05 | 0 | 0.228 | 0.228 | 71.0 |
| 02b7ff05f2975dd8 | step_late | raw | mean672 | 0.005 | 0 | 0.028 | 0.028 | 92.0 |
| 02b7ff05f2975dd8 | step_late | raw | scan_multiscale | 0.05 | 0 | 0.064 | 0.027 | 64.0 |
| 02b7ff05f2975dd8 | step_late | raw | scan_multiscale | 0.005 | 0 | 0.005 | 0.001 | 18.0 |
| 02b7ff05f2975dd8 | step_late | raw | mosum24 | 0.05 | 0 | 0.059 | 0.018 | 41.0 |
| 02b7ff05f2975dd8 | step_late | raw | mosum24 | 0.005 | 0 | 0.005 | 0.001 | 18.0 |
| 02b7ff05f2975dd8 | step_late | raw | mosum168 | 0.05 | 0 | 0.258 | 0.228 | 94.0 |
| 02b7ff05f2975dd8 | step_late | raw | mosum168 | 0.005 | 0 | 0.006 | 0.005 | 74.0 |
| 02b7ff05f2975dd8 | step_late | raw | ph_running | 0.05 | 0 | 0.325 | 0.287 | 92.0 |
| 02b7ff05f2975dd8 | step_late | raw | ph_running | 0.005 | 0 | 0.017 | 0.013 | 102.0 |
| 02b7ff05f2975dd8 | step_late | raw | clipped_cusum | 0.05 | 0 | 0.551 | 0.517 | 80.0 |
| 02b7ff05f2975dd8 | step_late | raw | clipped_cusum | 0.005 | 0 | 0.223 | 0.219 | 94.0 |
| 02b7ff05f2975dd8 | pulse | raw | cusum025 | 0.05 | 0 | 0.598 | 0.59 | 61.0 |
| 02b7ff05f2975dd8 | pulse | raw | cusum025 | 0.005 | 0 | 0.023 | 0.022 | 110.5 |
| 02b7ff05f2975dd8 | pulse | raw | cusum050 | 0.05 | 0 | 0.333 | 0.322 | 62.0 |
| 02b7ff05f2975dd8 | pulse | raw | cusum050 | 0.005 | 0 | 0.006 | 0.005 | 118.0 |
| 02b7ff05f2975dd8 | pulse | raw | ewma005 | 0.05 | 0 | 0.091 | 0.077 | 106.0 |
| 02b7ff05f2975dd8 | pulse | raw | ewma005 | 0.005 | 0 | 0.003 | 0.002 | 166.5 |
| 02b7ff05f2975dd8 | pulse | raw | ewma020 | 0.05 | 0 | 0.065 | 0.05 | 212.5 |
| 02b7ff05f2975dd8 | pulse | raw | ewma020 | 0.005 | 0 | 0.003 | 0.002 | 165.0 |
| 02b7ff05f2975dd8 | pulse | raw | mean24 | 0.05 | 0 | 0.099 | 0.087 | 71.0 |
| 02b7ff05f2975dd8 | pulse | raw | mean24 | 0.005 | 0 | 0.003 | 0.002 | 167.5 |
| 02b7ff05f2975dd8 | pulse | raw | mean168 | 0.05 | 0 | 0.68 | 0.672 | 67.5 |
| 02b7ff05f2975dd8 | pulse | raw | mean168 | 0.005 | 0 | 0.035 | 0.034 | 93.5 |
| 02b7ff05f2975dd8 | pulse | raw | mean672 | 0.05 | 0 | 0.367 | 0.367 | 491.0 |
| 02b7ff05f2975dd8 | pulse | raw | mean672 | 0.005 | 0 | 0.04 | 0.04 | 491.0 |
| 02b7ff05f2975dd8 | pulse | raw | scan_multiscale | 0.05 | 0 | 0.183 | 0.171 | 68.0 |
| 02b7ff05f2975dd8 | pulse | raw | scan_multiscale | 0.005 | 0 | 0.003 | 0.002 | 167.5 |
| 02b7ff05f2975dd8 | pulse | raw | mosum24 | 0.05 | 0 | 0.072 | 0.062 | 202.5 |
| 02b7ff05f2975dd8 | pulse | raw | mosum24 | 0.005 | 0 | 0.003 | 0.002 | 167.0 |
| 02b7ff05f2975dd8 | pulse | raw | mosum168 | 0.05 | 0 | 0.397 | 0.397 | 155.0 |
| 02b7ff05f2975dd8 | pulse | raw | mosum168 | 0.005 | 0 | 0.026 | 0.026 | 156.5 |
| 02b7ff05f2975dd8 | pulse | raw | ph_running | 0.05 | 0 | 0.386 | 0.383 | 64.0 |
| 02b7ff05f2975dd8 | pulse | raw | ph_running | 0.005 | 0 | 0.013 | 0.012 | 153.5 |
| 02b7ff05f2975dd8 | pulse | raw | clipped_cusum | 0.05 | 0 | 0.999 | 0.988 | 36.0 |
| 02b7ff05f2975dd8 | pulse | raw | clipped_cusum | 0.005 | 0 | 0.903 | 0.903 | 52.0 |
| 86744767f5c4bf7b | null | raw | cusum025 | 0.05 | 0.049 | 0.049 |  |  |
| 86744767f5c4bf7b | null | raw | cusum025 | 0.005 | 0.005 | 0.005 |  |  |
| 86744767f5c4bf7b | null | raw | cusum050 | 0.05 | 0.04725 | 0.04725 |  |  |
| 86744767f5c4bf7b | null | raw | cusum050 | 0.005 | 0.00425 | 0.00425 |  |  |
| 86744767f5c4bf7b | null | raw | ewma005 | 0.05 | 0.0495 | 0.0495 |  |  |
| 86744767f5c4bf7b | null | raw | ewma005 | 0.005 | 0.00525 | 0.00525 |  |  |
| 86744767f5c4bf7b | null | raw | ewma020 | 0.05 | 0.0485 | 0.0485 |  |  |
| 86744767f5c4bf7b | null | raw | ewma020 | 0.005 | 0.007 | 0.007 |  |  |
| 86744767f5c4bf7b | null | raw | mean24 | 0.05 | 0.05175 | 0.05175 |  |  |
| 86744767f5c4bf7b | null | raw | mean24 | 0.005 | 0.00575 | 0.00575 |  |  |
| 86744767f5c4bf7b | null | raw | mean168 | 0.05 | 0.04025 | 0.04025 |  |  |
| 86744767f5c4bf7b | null | raw | mean168 | 0.005 | 0.00325 | 0.00325 |  |  |
| 86744767f5c4bf7b | null | raw | mean672 | 0.05 | 0.04075 | 0.04075 |  |  |
| 86744767f5c4bf7b | null | raw | mean672 | 0.005 | 0.0055 | 0.0055 |  |  |
| 86744767f5c4bf7b | null | raw | scan_multiscale | 0.05 | 0.04925 | 0.04925 |  |  |
| 86744767f5c4bf7b | null | raw | scan_multiscale | 0.005 | 0.00425 | 0.00425 |  |  |
| 86744767f5c4bf7b | null | raw | mosum24 | 0.05 | 0.048 | 0.048 |  |  |
| 86744767f5c4bf7b | null | raw | mosum24 | 0.005 | 0.0085 | 0.0085 |  |  |
| 86744767f5c4bf7b | null | raw | mosum168 | 0.05 | 0.04125 | 0.04125 |  |  |
| 86744767f5c4bf7b | null | raw | mosum168 | 0.005 | 0.00175 | 0.00175 |  |  |
| 86744767f5c4bf7b | null | raw | ph_running | 0.05 | 0.05425 | 0.05425 |  |  |
| 86744767f5c4bf7b | null | raw | ph_running | 0.005 | 0.00575 | 0.00575 |  |  |
| 86744767f5c4bf7b | null | raw | clipped_cusum | 0.05 | 0.04425 | 0.04425 |  |  |
| 86744767f5c4bf7b | null | raw | clipped_cusum | 0.005 | 0.00475 | 0.00475 |  |  |
| 86744767f5c4bf7b | repeat | raw | cusum025 | 0.05 | 0 | 1 | 0.995 | 28.0 |
| 86744767f5c4bf7b | repeat | raw | cusum025 | 0.005 | 0 | 0.988 | 0.987 | 40.0 |
| 86744767f5c4bf7b | repeat | raw | cusum050 | 0.05 | 0 | 0.997 | 0.988 | 30.0 |
| 86744767f5c4bf7b | repeat | raw | cusum050 | 0.005 | 0 | 0.948 | 0.947 | 39.0 |
| 86744767f5c4bf7b | repeat | raw | ewma005 | 0.05 | 0 | 1 | 0.993 | 28.0 |
| 86744767f5c4bf7b | repeat | raw | ewma005 | 0.005 | 0 | 0.941 | 0.94 | 41.0 |
| 86744767f5c4bf7b | repeat | raw | ewma020 | 0.05 | 0 | 0.698 | 0.683 | 249.0 |
| 86744767f5c4bf7b | repeat | raw | ewma020 | 0.005 | 0 | 0.264 | 0.261 | 265.0 |
| 86744767f5c4bf7b | repeat | raw | mean24 | 0.05 | 0 | 1 | 0.99 | 25.0 |
| 86744767f5c4bf7b | repeat | raw | mean24 | 0.005 | 0 | 0.918 | 0.916 | 41.0 |
| 86744767f5c4bf7b | repeat | raw | mean168 | 0.05 | 0 | 0.947 | 0.947 | 71.0 |
| 86744767f5c4bf7b | repeat | raw | mean168 | 0.005 | 0 | 0.657 | 0.657 | 150.0 |
| 86744767f5c4bf7b | repeat | raw | mean672 | 0.05 | 0 | 0.972 | 0.972 | 551.0 |
| 86744767f5c4bf7b | repeat | raw | mean672 | 0.005 | 0 | 0.86 | 0.86 | 551.0 |
| 86744767f5c4bf7b | repeat | raw | scan_multiscale | 0.05 | 0 | 1 | 0.991 | 26.0 |
| 86744767f5c4bf7b | repeat | raw | scan_multiscale | 0.005 | 0 | 0.953 | 0.951 | 45.0 |
| 86744767f5c4bf7b | repeat | raw | mosum24 | 0.05 | 0 | 0.642 | 0.635 | 254.0 |
| 86744767f5c4bf7b | repeat | raw | mosum24 | 0.005 | 0 | 0.341 | 0.339 | 261.0 |
| 86744767f5c4bf7b | repeat | raw | mosum168 | 0.05 | 0 | 0.326 | 0.326 | 383.0 |
| 86744767f5c4bf7b | repeat | raw | mosum168 | 0.005 | 0 | 0.068 | 0.068 | 388.0 |
| 86744767f5c4bf7b | repeat | raw | ph_running | 0.05 | 0 | 0.639 | 0.639 | 70.0 |
| 86744767f5c4bf7b | repeat | raw | ph_running | 0.005 | 0 | 0.108 | 0.108 | 288.0 |
| 86744767f5c4bf7b | repeat | raw | clipped_cusum | 0.05 | 0 | 1 | 0.995 | 27.0 |
| 86744767f5c4bf7b | repeat | raw | clipped_cusum | 0.005 | 0 | 0.996 | 0.996 | 39.0 |
| 86744767f5c4bf7b | scale | raw | cusum025 | 0.05 | 0 | 1 | 0.994 | 30.0 |
| 86744767f5c4bf7b | scale | raw | cusum025 | 0.005 | 0 | 1 | 0.999 | 46.0 |
| 86744767f5c4bf7b | scale | raw | cusum050 | 0.05 | 0 | 1 | 0.99 | 28.0 |
| 86744767f5c4bf7b | scale | raw | cusum050 | 0.005 | 0 | 1 | 0.999 | 42.0 |
| 86744767f5c4bf7b | scale | raw | ewma005 | 0.05 | 0 | 1 | 0.987 | 30.0 |
| 86744767f5c4bf7b | scale | raw | ewma005 | 0.005 | 0 | 1 | 1.0 | 43.0 |
| 86744767f5c4bf7b | scale | raw | ewma020 | 0.05 | 0 | 1 | 0.985 | 36.0 |
| 86744767f5c4bf7b | scale | raw | ewma020 | 0.005 | 0 | 0.998 | 0.996 | 72.0 |
| 86744767f5c4bf7b | scale | raw | mean24 | 0.05 | 0 | 1 | 0.987 | 28.0 |
| 86744767f5c4bf7b | scale | raw | mean24 | 0.005 | 0 | 1 | 1.0 | 48.0 |
| 86744767f5c4bf7b | scale | raw | mean168 | 0.05 | 0 | 1 | 0.998 | 61.0 |
| 86744767f5c4bf7b | scale | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 77.0 |
| 86744767f5c4bf7b | scale | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 86744767f5c4bf7b | scale | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 86744767f5c4bf7b | scale | raw | scan_multiscale | 0.05 | 0 | 1 | 0.989 | 29.0 |
| 86744767f5c4bf7b | scale | raw | scan_multiscale | 0.005 | 0 | 1 | 0.999 | 49.0 |
| 86744767f5c4bf7b | scale | raw | mosum24 | 0.05 | 0 | 0.806 | 0.801 | 64.0 |
| 86744767f5c4bf7b | scale | raw | mosum24 | 0.005 | 0 | 0.506 | 0.506 | 116.5 |
| 86744767f5c4bf7b | scale | raw | mosum168 | 0.05 | 0 | 1 | 1.0 | 155.0 |
| 86744767f5c4bf7b | scale | raw | mosum168 | 0.005 | 0 | 0.994 | 0.994 | 155.0 |
| 86744767f5c4bf7b | scale | raw | ph_running | 0.05 | 0 | 1 | 0.999 | 59.0 |
| 86744767f5c4bf7b | scale | raw | ph_running | 0.005 | 0 | 1 | 1.0 | 95.0 |
| 86744767f5c4bf7b | scale | raw | clipped_cusum | 0.05 | 0 | 1 | 0.993 | 34.0 |
| 86744767f5c4bf7b | scale | raw | clipped_cusum | 0.005 | 0 | 1 | 0.999 | 51.0 |
| 86744767f5c4bf7b | ramp | raw | cusum025 | 0.05 | 0 | 1 | 0.981 | 219.0 |
| 86744767f5c4bf7b | ramp | raw | cusum025 | 0.005 | 0 | 1 | 0.999 | 255.0 |
| 86744767f5c4bf7b | ramp | raw | cusum050 | 0.05 | 0 | 1 | 0.986 | 291.0 |
| 86744767f5c4bf7b | ramp | raw | cusum050 | 0.005 | 0 | 1 | 0.996 | 331.5 |
| 86744767f5c4bf7b | ramp | raw | ewma005 | 0.05 | 0 | 1 | 0.981 | 242.0 |
| 86744767f5c4bf7b | ramp | raw | ewma005 | 0.005 | 0 | 1 | 0.997 | 320.0 |
| 86744767f5c4bf7b | ramp | raw | ewma020 | 0.05 | 0 | 0.954 | 0.941 | 381.0 |
| 86744767f5c4bf7b | ramp | raw | ewma020 | 0.005 | 0 | 0.587 | 0.587 | 462.0 |
| 86744767f5c4bf7b | ramp | raw | mean24 | 0.05 | 0 | 1 | 0.988 | 275.0 |
| 86744767f5c4bf7b | ramp | raw | mean24 | 0.005 | 0 | 1 | 0.997 | 362.0 |
| 86744767f5c4bf7b | ramp | raw | mean168 | 0.05 | 0 | 1 | 0.995 | 208.0 |
| 86744767f5c4bf7b | ramp | raw | mean168 | 0.005 | 0 | 1 | 0.999 | 242.0 |
| 86744767f5c4bf7b | ramp | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 86744767f5c4bf7b | ramp | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 86744767f5c4bf7b | ramp | raw | scan_multiscale | 0.05 | 0 | 1 | 0.984 | 222.5 |
| 86744767f5c4bf7b | ramp | raw | scan_multiscale | 0.005 | 0 | 1 | 0.998 | 265.0 |
| 86744767f5c4bf7b | ramp | raw | mosum24 | 0.05 | 0 | 0.063 | 0.05 | 332.0 |
| 86744767f5c4bf7b | ramp | raw | mosum24 | 0.005 | 0 | 0.009 | 0.007 | 295.0 |
| 86744767f5c4bf7b | ramp | raw | mosum168 | 0.05 | 0 | 0.997 | 0.997 | 250.0 |
| 86744767f5c4bf7b | ramp | raw | mosum168 | 0.005 | 0 | 0.869 | 0.869 | 332.0 |
| 86744767f5c4bf7b | ramp | raw | ph_running | 0.05 | 0 | 1 | 0.999 | 233.0 |
| 86744767f5c4bf7b | ramp | raw | ph_running | 0.005 | 0 | 1 | 1.0 | 290.5 |
| 86744767f5c4bf7b | ramp | raw | clipped_cusum | 0.05 | 0 | 1 | 0.981 | 218.0 |
| 86744767f5c4bf7b | ramp | raw | clipped_cusum | 0.005 | 0 | 1 | 0.999 | 254.0 |
| 86744767f5c4bf7b | step_late | raw | cusum025 | 0.05 | 0 | 0.957 | 0.903 | 51.0 |
| 86744767f5c4bf7b | step_late | raw | cusum025 | 0.005 | 0 | 0.867 | 0.857 | 70.0 |
| 86744767f5c4bf7b | step_late | raw | cusum050 | 0.05 | 0 | 0.663 | 0.617 | 56.0 |
| 86744767f5c4bf7b | step_late | raw | cusum050 | 0.005 | 0 | 0.448 | 0.441 | 67.0 |
| 86744767f5c4bf7b | step_late | raw | ewma005 | 0.05 | 0 | 0.847 | 0.804 | 53.0 |
| 86744767f5c4bf7b | step_late | raw | ewma005 | 0.005 | 0 | 0.493 | 0.484 | 66.0 |
| 86744767f5c4bf7b | step_late | raw | ewma020 | 0.05 | 0 | 0.277 | 0.232 | 57.5 |
| 86744767f5c4bf7b | step_late | raw | ewma020 | 0.005 | 0 | 0.07 | 0.064 | 58.0 |
| 86744767f5c4bf7b | step_late | raw | mean24 | 0.05 | 0 | 0.713 | 0.66 | 50.5 |
| 86744767f5c4bf7b | step_late | raw | mean24 | 0.005 | 0 | 0.307 | 0.299 | 63.0 |
| 86744767f5c4bf7b | step_late | raw | mean168 | 0.05 | 0 | 0.934 | 0.891 | 78.0 |
| 86744767f5c4bf7b | step_late | raw | mean168 | 0.005 | 0 | 0.751 | 0.743 | 92.0 |
| 86744767f5c4bf7b | step_late | raw | mean672 | 0.05 | 0 | 0.528 | 0.528 | 76.0 |
| 86744767f5c4bf7b | step_late | raw | mean672 | 0.005 | 0 | 0.237 | 0.237 | 93.0 |
| 86744767f5c4bf7b | step_late | raw | scan_multiscale | 0.05 | 0 | 0.923 | 0.873 | 58.0 |
| 86744767f5c4bf7b | step_late | raw | scan_multiscale | 0.005 | 0 | 0.698 | 0.69 | 70.0 |
| 86744767f5c4bf7b | step_late | raw | mosum24 | 0.05 | 0 | 0.137 | 0.087 | 21.0 |
| 86744767f5c4bf7b | step_late | raw | mosum24 | 0.005 | 0 | 0.031 | 0.021 | 20.0 |
| 86744767f5c4bf7b | step_late | raw | mosum168 | 0.05 | 0 | 0.715 | 0.686 | 86.0 |
| 86744767f5c4bf7b | step_late | raw | mosum168 | 0.005 | 0 | 0.382 | 0.38 | 101.0 |
| 86744767f5c4bf7b | step_late | raw | ph_running | 0.05 | 0 | 0.94 | 0.897 | 69.0 |
| 86744767f5c4bf7b | step_late | raw | ph_running | 0.005 | 0 | 0.601 | 0.599 | 95.0 |
| 86744767f5c4bf7b | step_late | raw | clipped_cusum | 0.05 | 0 | 0.959 | 0.908 | 49.5 |
| 86744767f5c4bf7b | step_late | raw | clipped_cusum | 0.005 | 0 | 0.871 | 0.862 | 67.5 |
| 86744767f5c4bf7b | step_early | raw | cusum025 | 0.05 | 0 | 1 | 1.0 | 56.0 |
| 86744767f5c4bf7b | step_early | raw | cusum025 | 0.005 | 0 | 1 | 1.0 | 82.0 |
| 86744767f5c4bf7b | step_early | raw | cusum050 | 0.05 | 0 | 0.999 | 0.999 | 95.0 |
| 86744767f5c4bf7b | step_early | raw | cusum050 | 0.005 | 0 | 0.979 | 0.979 | 153.0 |
| 86744767f5c4bf7b | step_early | raw | ewma005 | 0.05 | 0 | 1 | 1.0 | 62.0 |
| 86744767f5c4bf7b | step_early | raw | ewma005 | 0.005 | 0 | 0.989 | 0.989 | 129.0 |
| 86744767f5c4bf7b | step_early | raw | ewma020 | 0.05 | 0 | 0.793 | 0.793 | 242.0 |
| 86744767f5c4bf7b | step_early | raw | ewma020 | 0.005 | 0 | 0.307 | 0.307 | 330.0 |
| 86744767f5c4bf7b | step_early | raw | mean24 | 0.05 | 0 | 1 | 1.0 | 81.0 |
| 86744767f5c4bf7b | step_early | raw | mean24 | 0.005 | 0 | 0.886 | 0.886 | 215.5 |
| 86744767f5c4bf7b | step_early | raw | mean168 | 0.05 | 0 | 1 | 1.0 | 167.0 |
| 86744767f5c4bf7b | step_early | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 167.0 |
| 86744767f5c4bf7b | step_early | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 671.0 |
| 86744767f5c4bf7b | step_early | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 671.0 |
| 86744767f5c4bf7b | step_early | raw | scan_multiscale | 0.05 | 0 | 1 | 1.0 | 71.0 |
| 86744767f5c4bf7b | step_early | raw | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 94.0 |
| 86744767f5c4bf7b | step_early | raw | mosum24 | 0.05 | 0 | 0.041 | 0.041 | 446.0 |
| 86744767f5c4bf7b | step_early | raw | mosum24 | 0.005 | 0 | 0.003 | 0.003 | 322.0 |
| 86744767f5c4bf7b | step_early | raw | mosum168 | 0.05 | 0 | 0.047 | 0.047 | 537.0 |
| 86744767f5c4bf7b | step_early | raw | mosum168 | 0.005 | 0 | 0.001 | 0.001 | 658.0 |
| 86744767f5c4bf7b | step_early | raw | ph_running | 0.05 | 0 | 0.054 | 0.054 | 519.0 |
| 86744767f5c4bf7b | step_early | raw | ph_running | 0.005 | 0 | 0.003 | 0.003 | 520.0 |
| 86744767f5c4bf7b | step_early | raw | clipped_cusum | 0.05 | 0 | 1 | 1.0 | 54.0 |
| 86744767f5c4bf7b | step_early | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 79.0 |
| 86744767f5c4bf7b | step_mid | raw | cusum025 | 0.05 | 0 | 1 | 0.987 | 48.0 |
| 86744767f5c4bf7b | step_mid | raw | cusum025 | 0.005 | 0 | 1 | 0.999 | 74.0 |
| 86744767f5c4bf7b | step_mid | raw | cusum050 | 0.05 | 0 | 0.993 | 0.976 | 89.0 |
| 86744767f5c4bf7b | step_mid | raw | cusum050 | 0.005 | 0 | 0.95 | 0.95 | 137.5 |
| 86744767f5c4bf7b | step_mid | raw | ewma005 | 0.05 | 0 | 1 | 0.986 | 58.0 |
| 86744767f5c4bf7b | step_mid | raw | ewma005 | 0.005 | 0 | 0.964 | 0.964 | 121.0 |
| 86744767f5c4bf7b | step_mid | raw | ewma020 | 0.05 | 0 | 0.703 | 0.689 | 191.0 |
| 86744767f5c4bf7b | step_mid | raw | ewma020 | 0.005 | 0 | 0.245 | 0.243 | 242.0 |
| 86744767f5c4bf7b | step_mid | raw | mean24 | 0.05 | 0 | 0.996 | 0.986 | 79.0 |
| 86744767f5c4bf7b | step_mid | raw | mean24 | 0.005 | 0 | 0.804 | 0.802 | 170.0 |
| 86744767f5c4bf7b | step_mid | raw | mean168 | 0.05 | 0 | 1 | 0.995 | 79.0 |
| 86744767f5c4bf7b | step_mid | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 102.0 |
| 86744767f5c4bf7b | step_mid | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 86744767f5c4bf7b | step_mid | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 86744767f5c4bf7b | step_mid | raw | scan_multiscale | 0.05 | 0 | 1 | 0.991 | 59.0 |
| 86744767f5c4bf7b | step_mid | raw | scan_multiscale | 0.005 | 0 | 1 | 0.999 | 83.0 |
| 86744767f5c4bf7b | step_mid | raw | mosum24 | 0.05 | 0 | 0.126 | 0.114 | 24.0 |
| 86744767f5c4bf7b | step_mid | raw | mosum24 | 0.005 | 0 | 0.025 | 0.023 | 22.0 |
| 86744767f5c4bf7b | step_mid | raw | mosum168 | 0.05 | 0 | 0.986 | 0.986 | 155.0 |
| 86744767f5c4bf7b | step_mid | raw | mosum168 | 0.005 | 0 | 0.883 | 0.883 | 155.0 |
| 86744767f5c4bf7b | step_mid | raw | ph_running | 0.05 | 0 | 1 | 0.999 | 85.0 |
| 86744767f5c4bf7b | step_mid | raw | ph_running | 0.005 | 0 | 0.986 | 0.986 | 148.0 |
| 86744767f5c4bf7b | step_mid | raw | clipped_cusum | 0.05 | 0 | 1 | 0.982 | 48.0 |
| 86744767f5c4bf7b | step_mid | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 71.0 |
| 86744767f5c4bf7b | pulse | raw | cusum025 | 0.05 | 0 | 1 | 0.991 | 19.0 |
| 86744767f5c4bf7b | pulse | raw | cusum025 | 0.005 | 0 | 1 | 1.0 | 27.0 |
| 86744767f5c4bf7b | pulse | raw | cusum050 | 0.05 | 0 | 1 | 0.984 | 17.0 |
| 86744767f5c4bf7b | pulse | raw | cusum050 | 0.005 | 0 | 1 | 0.999 | 23.0 |
| 86744767f5c4bf7b | pulse | raw | ewma005 | 0.05 | 0 | 1 | 0.988 | 18.0 |
| 86744767f5c4bf7b | pulse | raw | ewma005 | 0.005 | 0 | 0.997 | 0.997 | 25.0 |
| 86744767f5c4bf7b | pulse | raw | ewma020 | 0.05 | 0 | 0.821 | 0.806 | 27.0 |
| 86744767f5c4bf7b | pulse | raw | ewma020 | 0.005 | 0 | 0.464 | 0.463 | 34.0 |
| 86744767f5c4bf7b | pulse | raw | mean24 | 0.05 | 0 | 1 | 0.99 | 18.0 |
| 86744767f5c4bf7b | pulse | raw | mean24 | 0.005 | 0 | 0.987 | 0.987 | 22.0 |
| 86744767f5c4bf7b | pulse | raw | mean168 | 0.05 | 0 | 0.999 | 0.993 | 41.0 |
| 86744767f5c4bf7b | pulse | raw | mean168 | 0.005 | 0 | 0.987 | 0.987 | 52.0 |
| 86744767f5c4bf7b | pulse | raw | mean672 | 0.05 | 0 | 0.711 | 0.711 | 491.0 |
| 86744767f5c4bf7b | pulse | raw | mean672 | 0.005 | 0 | 0.403 | 0.403 | 491.0 |
| 86744767f5c4bf7b | pulse | raw | scan_multiscale | 0.05 | 0 | 1 | 0.991 | 19.0 |
| 86744767f5c4bf7b | pulse | raw | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 23.0 |
| 86744767f5c4bf7b | pulse | raw | mosum24 | 0.05 | 0 | 0.621 | 0.603 | 20.0 |
| 86744767f5c4bf7b | pulse | raw | mosum24 | 0.005 | 0 | 0.376 | 0.373 | 20.0 |
| 86744767f5c4bf7b | pulse | raw | mosum168 | 0.05 | 0 | 0.903 | 0.903 | 155.0 |
| 86744767f5c4bf7b | pulse | raw | mosum168 | 0.005 | 0 | 0.671 | 0.671 | 155.0 |
| 86744767f5c4bf7b | pulse | raw | ph_running | 0.05 | 0 | 0.999 | 0.999 | 37.0 |
| 86744767f5c4bf7b | pulse | raw | ph_running | 0.005 | 0 | 0.849 | 0.849 | 56.0 |
| 86744767f5c4bf7b | pulse | raw | clipped_cusum | 0.05 | 0 | 1 | 0.989 | 19.0 |
| 86744767f5c4bf7b | pulse | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 26.0 |
| 2f28e102d5ad0a11 | step_mid | raw | cusum025 | 0.05 | 0 | 1 | 0.985 | 92.0 |
| 2f28e102d5ad0a11 | step_mid | raw | cusum025 | 0.005 | 0 | 1 | 0.998 | 130.0 |
| 2f28e102d5ad0a11 | step_mid | raw | cusum050 | 0.05 | 0 | 0.842 | 0.825 | 184.0 |
| 2f28e102d5ad0a11 | step_mid | raw | cusum050 | 0.005 | 0 | 0.669 | 0.667 | 228.0 |
| 2f28e102d5ad0a11 | step_mid | raw | ewma005 | 0.05 | 0 | 0.811 | 0.797 | 184.0 |
| 2f28e102d5ad0a11 | step_mid | raw | ewma005 | 0.005 | 0 | 0.345 | 0.343 | 257.0 |
| 2f28e102d5ad0a11 | step_mid | raw | ewma020 | 0.05 | 0 | 0.212 | 0.195 | 258.0 |
| 2f28e102d5ad0a11 | step_mid | raw | ewma020 | 0.005 | 0 | 0.036 | 0.033 | 297.0 |
| 2f28e102d5ad0a11 | step_mid | raw | mean24 | 0.05 | 0 | 0.636 | 0.625 | 211.0 |
| 2f28e102d5ad0a11 | step_mid | raw | mean24 | 0.005 | 0 | 0.193 | 0.19 | 278.5 |
| 2f28e102d5ad0a11 | step_mid | raw | mean168 | 0.05 | 0 | 1 | 0.994 | 101.0 |
| 2f28e102d5ad0a11 | step_mid | raw | mean168 | 0.005 | 0 | 0.999 | 0.999 | 134.0 |
| 2f28e102d5ad0a11 | step_mid | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 2f28e102d5ad0a11 | step_mid | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 2f28e102d5ad0a11 | step_mid | raw | scan_multiscale | 0.05 | 0 | 1 | 0.988 | 132.0 |
| 2f28e102d5ad0a11 | step_mid | raw | scan_multiscale | 0.005 | 0 | 1 | 0.997 | 196.0 |
| 2f28e102d5ad0a11 | step_mid | raw | mosum24 | 0.05 | 0 | 0.075 | 0.068 | 134.0 |
| 2f28e102d5ad0a11 | step_mid | raw | mosum24 | 0.005 | 0 | 0.011 | 0.01 | 83.5 |
| 2f28e102d5ad0a11 | step_mid | raw | mosum168 | 0.05 | 0 | 0.892 | 0.892 | 155.0 |
| 2f28e102d5ad0a11 | step_mid | raw | mosum168 | 0.005 | 0 | 0.626 | 0.626 | 155.0 |
| 2f28e102d5ad0a11 | step_mid | raw | ph_running | 0.05 | 0 | 0.988 | 0.988 | 125.0 |
| 2f28e102d5ad0a11 | step_mid | raw | ph_running | 0.005 | 0 | 0.942 | 0.942 | 212.5 |
| 2f28e102d5ad0a11 | step_mid | raw | clipped_cusum | 0.05 | 0 | 1 | 0.989 | 75.0 |
| 2f28e102d5ad0a11 | step_mid | raw | clipped_cusum | 0.005 | 0 | 1 | 0.998 | 112.0 |
| 2f28e102d5ad0a11 | null | raw | cusum025 | 0.05 | 0.04975 | 0.04975 |  |  |
| 2f28e102d5ad0a11 | null | raw | cusum025 | 0.005 | 0.00725 | 0.00725 |  |  |
| 2f28e102d5ad0a11 | null | raw | cusum050 | 0.05 | 0.04875 | 0.04875 |  |  |
| 2f28e102d5ad0a11 | null | raw | cusum050 | 0.005 | 0.00775 | 0.00775 |  |  |
| 2f28e102d5ad0a11 | null | raw | ewma005 | 0.05 | 0.0495 | 0.0495 |  |  |
| 2f28e102d5ad0a11 | null | raw | ewma005 | 0.005 | 0.0075 | 0.0075 |  |  |
| 2f28e102d5ad0a11 | null | raw | ewma020 | 0.05 | 0.054 | 0.054 |  |  |
| 2f28e102d5ad0a11 | null | raw | ewma020 | 0.005 | 0.0065 | 0.0065 |  |  |
| 2f28e102d5ad0a11 | null | raw | mean24 | 0.05 | 0.0505 | 0.0505 |  |  |
| 2f28e102d5ad0a11 | null | raw | mean24 | 0.005 | 0.0065 | 0.0065 |  |  |
| 2f28e102d5ad0a11 | null | raw | mean168 | 0.05 | 0.058 | 0.058 |  |  |
| 2f28e102d5ad0a11 | null | raw | mean168 | 0.005 | 0.005 | 0.005 |  |  |
| 2f28e102d5ad0a11 | null | raw | mean672 | 0.05 | 0.05275 | 0.05275 |  |  |
| 2f28e102d5ad0a11 | null | raw | mean672 | 0.005 | 0.006 | 0.006 |  |  |
| 2f28e102d5ad0a11 | null | raw | scan_multiscale | 0.05 | 0.0495 | 0.0495 |  |  |
| 2f28e102d5ad0a11 | null | raw | scan_multiscale | 0.005 | 0.00625 | 0.00625 |  |  |
| 2f28e102d5ad0a11 | null | raw | mosum24 | 0.05 | 0.0535 | 0.0535 |  |  |
| 2f28e102d5ad0a11 | null | raw | mosum24 | 0.005 | 0.00525 | 0.00525 |  |  |
| 2f28e102d5ad0a11 | null | raw | mosum168 | 0.05 | 0.05925 | 0.05925 |  |  |
| 2f28e102d5ad0a11 | null | raw | mosum168 | 0.005 | 0.004 | 0.004 |  |  |
| 2f28e102d5ad0a11 | null | raw | ph_running | 0.05 | 0.049 | 0.049 |  |  |
| 2f28e102d5ad0a11 | null | raw | ph_running | 0.005 | 0.00375 | 0.00375 |  |  |
| 2f28e102d5ad0a11 | null | raw | clipped_cusum | 0.05 | 0.04725 | 0.04725 |  |  |
| 2f28e102d5ad0a11 | null | raw | clipped_cusum | 0.005 | 0.00425 | 0.00425 |  |  |
| 2f28e102d5ad0a11 | scale | raw | cusum025 | 0.05 | 0 | 1 | 0.991 | 73.0 |
| 2f28e102d5ad0a11 | scale | raw | cusum025 | 0.005 | 0 | 0.999 | 0.996 | 101.5 |
| 2f28e102d5ad0a11 | scale | raw | cusum050 | 0.05 | 0 | 0.984 | 0.968 | 89.0 |
| 2f28e102d5ad0a11 | scale | raw | cusum050 | 0.005 | 0 | 0.935 | 0.931 | 129.0 |
| 2f28e102d5ad0a11 | scale | raw | ewma005 | 0.05 | 0 | 0.989 | 0.975 | 89.0 |
| 2f28e102d5ad0a11 | scale | raw | ewma005 | 0.005 | 0 | 0.87 | 0.866 | 146.0 |
| 2f28e102d5ad0a11 | scale | raw | ewma020 | 0.05 | 0 | 0.858 | 0.844 | 134.0 |
| 2f28e102d5ad0a11 | scale | raw | ewma020 | 0.005 | 0 | 0.505 | 0.504 | 221.5 |
| 2f28e102d5ad0a11 | scale | raw | mean24 | 0.05 | 0 | 0.968 | 0.953 | 98.0 |
| 2f28e102d5ad0a11 | scale | raw | mean24 | 0.005 | 0 | 0.73 | 0.726 | 175.5 |
| 2f28e102d5ad0a11 | scale | raw | mean168 | 0.05 | 0 | 1 | 0.992 | 94.0 |
| 2f28e102d5ad0a11 | scale | raw | mean168 | 0.005 | 0 | 1 | 0.999 | 124.0 |
| 2f28e102d5ad0a11 | scale | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 2f28e102d5ad0a11 | scale | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 2f28e102d5ad0a11 | scale | raw | scan_multiscale | 0.05 | 0 | 1 | 0.987 | 86.0 |
| 2f28e102d5ad0a11 | scale | raw | scan_multiscale | 0.005 | 0 | 0.994 | 0.99 | 145.0 |
| 2f28e102d5ad0a11 | scale | raw | mosum24 | 0.05 | 0 | 0.601 | 0.589 | 166.0 |
| 2f28e102d5ad0a11 | scale | raw | mosum24 | 0.005 | 0 | 0.216 | 0.215 | 204.0 |
| 2f28e102d5ad0a11 | scale | raw | mosum168 | 0.05 | 0 | 0.953 | 0.953 | 155.0 |
| 2f28e102d5ad0a11 | scale | raw | mosum168 | 0.005 | 0 | 0.782 | 0.782 | 155.0 |
| 2f28e102d5ad0a11 | scale | raw | ph_running | 0.05 | 0 | 0.993 | 0.993 | 107.0 |
| 2f28e102d5ad0a11 | scale | raw | ph_running | 0.005 | 0 | 0.96 | 0.96 | 173.0 |
| 2f28e102d5ad0a11 | scale | raw | clipped_cusum | 0.05 | 0 | 0.999 | 0.985 | 70.0 |
| 2f28e102d5ad0a11 | scale | raw | clipped_cusum | 0.005 | 0 | 0.997 | 0.996 | 106.0 |
| 2f28e102d5ad0a11 | ramp | raw | cusum025 | 0.05 | 0 | 1 | 0.994 | 272.5 |
| 2f28e102d5ad0a11 | ramp | raw | cusum025 | 0.005 | 0 | 1 | 0.999 | 310.0 |
| 2f28e102d5ad0a11 | ramp | raw | cusum050 | 0.05 | 0 | 1 | 0.992 | 361.0 |
| 2f28e102d5ad0a11 | ramp | raw | cusum050 | 0.005 | 0 | 1 | 0.999 | 396.0 |
| 2f28e102d5ad0a11 | ramp | raw | ewma005 | 0.05 | 0 | 0.988 | 0.981 | 364.0 |
| 2f28e102d5ad0a11 | ramp | raw | ewma005 | 0.005 | 0 | 0.776 | 0.775 | 441.0 |
| 2f28e102d5ad0a11 | ramp | raw | ewma020 | 0.05 | 0 | 0.298 | 0.29 | 402.5 |
| 2f28e102d5ad0a11 | ramp | raw | ewma020 | 0.005 | 0 | 0.059 | 0.059 | 434.0 |
| 2f28e102d5ad0a11 | ramp | raw | mean24 | 0.05 | 0 | 0.921 | 0.914 | 395.0 |
| 2f28e102d5ad0a11 | ramp | raw | mean24 | 0.005 | 0 | 0.482 | 0.482 | 453.5 |
| 2f28e102d5ad0a11 | ramp | raw | mean168 | 0.05 | 0 | 1 | 0.997 | 242.0 |
| 2f28e102d5ad0a11 | ramp | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 298.0 |
| 2f28e102d5ad0a11 | ramp | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 2f28e102d5ad0a11 | ramp | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 2f28e102d5ad0a11 | ramp | raw | scan_multiscale | 0.05 | 0 | 1 | 0.993 | 300.0 |
| 2f28e102d5ad0a11 | ramp | raw | scan_multiscale | 0.005 | 0 | 1 | 0.999 | 357.0 |
| 2f28e102d5ad0a11 | ramp | raw | mosum24 | 0.05 | 0 | 0.05 | 0.044 | 251.0 |
| 2f28e102d5ad0a11 | ramp | raw | mosum24 | 0.005 | 0 | 0.003 | 0.003 | 244.0 |
| 2f28e102d5ad0a11 | ramp | raw | mosum168 | 0.05 | 0 | 0.956 | 0.956 | 287.0 |
| 2f28e102d5ad0a11 | ramp | raw | mosum168 | 0.005 | 0 | 0.54 | 0.54 | 360.5 |
| 2f28e102d5ad0a11 | ramp | raw | ph_running | 0.05 | 0 | 1 | 1.0 | 273.0 |
| 2f28e102d5ad0a11 | ramp | raw | ph_running | 0.005 | 0 | 1 | 1.0 | 334.0 |
| 2f28e102d5ad0a11 | ramp | raw | clipped_cusum | 0.05 | 0 | 1 | 0.994 | 264.0 |
| 2f28e102d5ad0a11 | ramp | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 301.0 |
| 2f28e102d5ad0a11 | pulse | raw | cusum025 | 0.05 | 0 | 1 | 0.989 | 34.0 |
| 2f28e102d5ad0a11 | pulse | raw | cusum025 | 0.005 | 0 | 0.979 | 0.977 | 46.0 |
| 2f28e102d5ad0a11 | pulse | raw | cusum050 | 0.05 | 0 | 0.977 | 0.965 | 35.0 |
| 2f28e102d5ad0a11 | pulse | raw | cusum050 | 0.005 | 0 | 0.918 | 0.917 | 46.0 |
| 2f28e102d5ad0a11 | pulse | raw | ewma005 | 0.05 | 0 | 0.861 | 0.847 | 38.0 |
| 2f28e102d5ad0a11 | pulse | raw | ewma005 | 0.005 | 0 | 0.514 | 0.513 | 47.0 |
| 2f28e102d5ad0a11 | pulse | raw | ewma020 | 0.05 | 0 | 0.159 | 0.141 | 43.0 |
| 2f28e102d5ad0a11 | pulse | raw | ewma020 | 0.005 | 0 | 0.023 | 0.023 | 34.0 |
| 2f28e102d5ad0a11 | pulse | raw | mean24 | 0.05 | 0 | 0.796 | 0.786 | 29.0 |
| 2f28e102d5ad0a11 | pulse | raw | mean24 | 0.005 | 0 | 0.359 | 0.356 | 41.0 |
| 2f28e102d5ad0a11 | pulse | raw | mean168 | 0.05 | 0 | 0.985 | 0.981 | 52.0 |
| 2f28e102d5ad0a11 | pulse | raw | mean168 | 0.005 | 0 | 0.831 | 0.831 | 65.0 |
| 2f28e102d5ad0a11 | pulse | raw | mean672 | 0.05 | 0 | 0.565 | 0.565 | 491.0 |
| 2f28e102d5ad0a11 | pulse | raw | mean672 | 0.005 | 0 | 0.194 | 0.194 | 491.0 |
| 2f28e102d5ad0a11 | pulse | raw | scan_multiscale | 0.05 | 0 | 0.997 | 0.986 | 39.0 |
| 2f28e102d5ad0a11 | pulse | raw | scan_multiscale | 0.005 | 0 | 0.931 | 0.928 | 56.0 |
| 2f28e102d5ad0a11 | pulse | raw | mosum24 | 0.05 | 0 | 0.29 | 0.279 | 22.0 |
| 2f28e102d5ad0a11 | pulse | raw | mosum24 | 0.005 | 0 | 0.07 | 0.069 | 23.0 |
| 2f28e102d5ad0a11 | pulse | raw | mosum168 | 0.05 | 0 | 0.717 | 0.717 | 155.0 |
| 2f28e102d5ad0a11 | pulse | raw | mosum168 | 0.005 | 0 | 0.361 | 0.361 | 155.0 |
| 2f28e102d5ad0a11 | pulse | raw | ph_running | 0.05 | 0 | 0.9 | 0.9 | 50.0 |
| 2f28e102d5ad0a11 | pulse | raw | ph_running | 0.005 | 0 | 0.367 | 0.367 | 65.0 |
| 2f28e102d5ad0a11 | pulse | raw | clipped_cusum | 0.05 | 0 | 1 | 0.99 | 26.0 |
| 2f28e102d5ad0a11 | pulse | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 37.0 |
| 2f28e102d5ad0a11 | repeat | raw | cusum025 | 0.05 | 0 | 0.906 | 0.903 | 49.0 |
| 2f28e102d5ad0a11 | repeat | raw | cusum025 | 0.005 | 0 | 0.546 | 0.546 | 273.0 |
| 2f28e102d5ad0a11 | repeat | raw | cusum050 | 0.05 | 0 | 0.718 | 0.71 | 254.0 |
| 2f28e102d5ad0a11 | repeat | raw | cusum050 | 0.005 | 0 | 0.406 | 0.406 | 271.5 |
| 2f28e102d5ad0a11 | repeat | raw | ewma005 | 0.05 | 0 | 0.634 | 0.625 | 260.0 |
| 2f28e102d5ad0a11 | repeat | raw | ewma005 | 0.005 | 0 | 0.229 | 0.228 | 272.0 |
| 2f28e102d5ad0a11 | repeat | raw | ewma020 | 0.05 | 0 | 0.141 | 0.13 | 264.0 |
| 2f28e102d5ad0a11 | repeat | raw | ewma020 | 0.005 | 0 | 0.025 | 0.024 | 275.5 |
| 2f28e102d5ad0a11 | repeat | raw | mean24 | 0.05 | 0 | 0.638 | 0.629 | 255.0 |
| 2f28e102d5ad0a11 | repeat | raw | mean24 | 0.005 | 0 | 0.189 | 0.189 | 269.0 |
| 2f28e102d5ad0a11 | repeat | raw | mean168 | 0.05 | 0 | 0.776 | 0.776 | 138.0 |
| 2f28e102d5ad0a11 | repeat | raw | mean168 | 0.005 | 0 | 0.301 | 0.301 | 284.0 |
| 2f28e102d5ad0a11 | repeat | raw | mean672 | 0.05 | 0 | 0.888 | 0.888 | 551.0 |
| 2f28e102d5ad0a11 | repeat | raw | mean672 | 0.005 | 0 | 0.553 | 0.553 | 551.0 |
| 2f28e102d5ad0a11 | repeat | raw | scan_multiscale | 0.05 | 0 | 0.782 | 0.774 | 254.0 |
| 2f28e102d5ad0a11 | repeat | raw | scan_multiscale | 0.005 | 0 | 0.287 | 0.287 | 276.0 |
| 2f28e102d5ad0a11 | repeat | raw | mosum24 | 0.05 | 0 | 0.324 | 0.316 | 259.0 |
| 2f28e102d5ad0a11 | repeat | raw | mosum24 | 0.005 | 0 | 0.071 | 0.071 | 262.0 |
| 2f28e102d5ad0a11 | repeat | raw | mosum168 | 0.05 | 0 | 0.244 | 0.244 | 380.0 |
| 2f28e102d5ad0a11 | repeat | raw | mosum168 | 0.005 | 0 | 0.055 | 0.055 | 382.0 |
| 2f28e102d5ad0a11 | repeat | raw | ph_running | 0.05 | 0 | 0.355 | 0.355 | 283.0 |
| 2f28e102d5ad0a11 | repeat | raw | ph_running | 0.005 | 0 | 0.063 | 0.063 | 499.0 |
| 2f28e102d5ad0a11 | repeat | raw | clipped_cusum | 0.05 | 0 | 0.982 | 0.978 | 40.0 |
| 2f28e102d5ad0a11 | repeat | raw | clipped_cusum | 0.005 | 0 | 0.781 | 0.781 | 266.0 |
| 2f28e102d5ad0a11 | step_early | raw | cusum025 | 0.05 | 0 | 1 | 1.0 | 103.0 |
| 2f28e102d5ad0a11 | step_early | raw | cusum025 | 0.005 | 0 | 1 | 1.0 | 139.0 |
| 2f28e102d5ad0a11 | step_early | raw | cusum050 | 0.05 | 0 | 0.915 | 0.915 | 191.0 |
| 2f28e102d5ad0a11 | step_early | raw | cusum050 | 0.005 | 0 | 0.776 | 0.776 | 269.0 |
| 2f28e102d5ad0a11 | step_early | raw | ewma005 | 0.05 | 0 | 0.888 | 0.888 | 214.0 |
| 2f28e102d5ad0a11 | step_early | raw | ewma005 | 0.005 | 0 | 0.407 | 0.407 | 316.0 |
| 2f28e102d5ad0a11 | step_early | raw | ewma020 | 0.05 | 0 | 0.261 | 0.261 | 342.0 |
| 2f28e102d5ad0a11 | step_early | raw | ewma020 | 0.005 | 0 | 0.04 | 0.04 | 475.5 |
| 2f28e102d5ad0a11 | step_early | raw | mean24 | 0.05 | 0 | 0.745 | 0.745 | 255.0 |
| 2f28e102d5ad0a11 | step_early | raw | mean24 | 0.005 | 0 | 0.217 | 0.217 | 345.0 |
| 2f28e102d5ad0a11 | step_early | raw | mean168 | 0.05 | 0 | 1 | 1.0 | 167.0 |
| 2f28e102d5ad0a11 | step_early | raw | mean168 | 0.005 | 0 | 0.999 | 0.999 | 167.0 |
| 2f28e102d5ad0a11 | step_early | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 671.0 |
| 2f28e102d5ad0a11 | step_early | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 671.0 |
| 2f28e102d5ad0a11 | step_early | raw | scan_multiscale | 0.05 | 0 | 1 | 1.0 | 167.0 |
| 2f28e102d5ad0a11 | step_early | raw | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 197.0 |
| 2f28e102d5ad0a11 | step_early | raw | mosum24 | 0.05 | 0 | 0.055 | 0.055 | 413.0 |
| 2f28e102d5ad0a11 | step_early | raw | mosum24 | 0.005 | 0 | 0.011 | 0.011 | 478.0 |
| 2f28e102d5ad0a11 | step_early | raw | mosum168 | 0.05 | 0 | 0.049 | 0.049 | 503.0 |
| 2f28e102d5ad0a11 | step_early | raw | mosum168 | 0.005 | 0 | 0.004 | 0.004 | 575.0 |
| 2f28e102d5ad0a11 | step_early | raw | ph_running | 0.05 | 0 | 0.035 | 0.035 | 535.0 |
| 2f28e102d5ad0a11 | step_early | raw | ph_running | 0.005 | 0 | 0.004 | 0.004 | 564.0 |
| 2f28e102d5ad0a11 | step_early | raw | clipped_cusum | 0.05 | 0 | 1 | 1.0 | 85.0 |
| 2f28e102d5ad0a11 | step_early | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 119.0 |
| 2f28e102d5ad0a11 | step_late | raw | cusum025 | 0.05 | 0 | 0.689 | 0.655 | 75.0 |
| 2f28e102d5ad0a11 | step_late | raw | cusum025 | 0.005 | 0 | 0.427 | 0.42 | 89.0 |
| 2f28e102d5ad0a11 | step_late | raw | cusum050 | 0.05 | 0 | 0.327 | 0.285 | 70.0 |
| 2f28e102d5ad0a11 | step_late | raw | cusum050 | 0.005 | 0 | 0.158 | 0.154 | 77.0 |
| 2f28e102d5ad0a11 | step_late | raw | ewma005 | 0.05 | 0 | 0.312 | 0.278 | 68.0 |
| 2f28e102d5ad0a11 | step_late | raw | ewma005 | 0.005 | 0 | 0.09 | 0.085 | 72.0 |
| 2f28e102d5ad0a11 | step_late | raw | ewma020 | 0.05 | 0 | 0.082 | 0.045 | 64.0 |
| 2f28e102d5ad0a11 | step_late | raw | ewma020 | 0.005 | 0 | 0.009 | 0.005 | 65.0 |
| 2f28e102d5ad0a11 | step_late | raw | mean24 | 0.05 | 0 | 0.246 | 0.198 | 56.5 |
| 2f28e102d5ad0a11 | step_late | raw | mean24 | 0.005 | 0 | 0.056 | 0.052 | 60.0 |
| 2f28e102d5ad0a11 | step_late | raw | mean168 | 0.05 | 0 | 0.722 | 0.677 | 87.0 |
| 2f28e102d5ad0a11 | step_late | raw | mean168 | 0.005 | 0 | 0.331 | 0.324 | 97.0 |
| 2f28e102d5ad0a11 | step_late | raw | mean672 | 0.05 | 0 | 0.393 | 0.393 | 76.0 |
| 2f28e102d5ad0a11 | step_late | raw | mean672 | 0.005 | 0 | 0.098 | 0.098 | 84.0 |
| 2f28e102d5ad0a11 | step_late | raw | scan_multiscale | 0.05 | 0 | 0.455 | 0.405 | 71.0 |
| 2f28e102d5ad0a11 | step_late | raw | scan_multiscale | 0.005 | 0 | 0.152 | 0.147 | 82.0 |
| 2f28e102d5ad0a11 | step_late | raw | mosum24 | 0.05 | 0 | 0.078 | 0.042 | 23.0 |
| 2f28e102d5ad0a11 | step_late | raw | mosum24 | 0.005 | 0 | 0.008 | 0.007 | 22.0 |
| 2f28e102d5ad0a11 | step_late | raw | mosum168 | 0.05 | 0 | 0.52 | 0.479 | 87.0 |
| 2f28e102d5ad0a11 | step_late | raw | mosum168 | 0.005 | 0 | 0.216 | 0.212 | 100.0 |
| 2f28e102d5ad0a11 | step_late | raw | ph_running | 0.05 | 0 | 0.711 | 0.682 | 81.0 |
| 2f28e102d5ad0a11 | step_late | raw | ph_running | 0.005 | 0 | 0.294 | 0.291 | 92.0 |
| 2f28e102d5ad0a11 | step_late | raw | clipped_cusum | 0.05 | 0 | 0.799 | 0.765 | 67.0 |
| 2f28e102d5ad0a11 | step_late | raw | clipped_cusum | 0.005 | 0 | 0.553 | 0.548 | 84.5 |
| e35220f6a70b61be | step_early | raw | cusum025 | 0.05 | 0 | 1 | 1.0 | 65.0 |
| e35220f6a70b61be | step_early | raw | cusum025 | 0.005 | 0 | 1 | 1.0 | 95.0 |
| e35220f6a70b61be | step_early | raw | cusum050 | 0.05 | 0 | 0.995 | 0.995 | 117.0 |
| e35220f6a70b61be | step_early | raw | cusum050 | 0.005 | 0 | 0.934 | 0.934 | 192.5 |
| e35220f6a70b61be | step_early | raw | ewma005 | 0.05 | 0 | 0.999 | 0.999 | 84.0 |
| e35220f6a70b61be | step_early | raw | ewma005 | 0.005 | 0 | 0.887 | 0.887 | 223.0 |
| e35220f6a70b61be | step_early | raw | ewma020 | 0.05 | 0 | 0.578 | 0.578 | 279.0 |
| e35220f6a70b61be | step_early | raw | ewma020 | 0.005 | 0 | 0.108 | 0.108 | 326.0 |
| e35220f6a70b61be | step_early | raw | mean24 | 0.05 | 0 | 0.989 | 0.989 | 118.0 |
| e35220f6a70b61be | step_early | raw | mean24 | 0.005 | 0 | 0.562 | 0.562 | 285.5 |
| e35220f6a70b61be | step_early | raw | mean168 | 0.05 | 0 | 1 | 1.0 | 167.0 |
| e35220f6a70b61be | step_early | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 167.0 |
| e35220f6a70b61be | step_early | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 671.0 |
| e35220f6a70b61be | step_early | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 671.0 |
| e35220f6a70b61be | step_early | raw | scan_multiscale | 0.05 | 0 | 1 | 1.0 | 73.0 |
| e35220f6a70b61be | step_early | raw | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 165.5 |
| e35220f6a70b61be | step_early | raw | mosum24 | 0.05 | 0 | 0.055 | 0.055 | 387.0 |
| e35220f6a70b61be | step_early | raw | mosum24 | 0.005 | 0 | 0.003 | 0.003 | 325.0 |
| e35220f6a70b61be | step_early | raw | mosum168 | 0.05 | 0 | 0.064 | 0.064 | 493.5 |
| e35220f6a70b61be | step_early | raw | mosum168 | 0.005 | 0 | 0.005 | 0.005 | 605.0 |
| e35220f6a70b61be | step_early | raw | ph_running | 0.05 | 0 | 0.049 | 0.049 | 549.0 |
| e35220f6a70b61be | step_early | raw | ph_running | 0.005 | 0 | 0.002 | 0.002 | 649.0 |
| e35220f6a70b61be | step_early | raw | clipped_cusum | 0.05 | 0 | 1 | 1.0 | 64.0 |
| e35220f6a70b61be | step_early | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 93.0 |
| e35220f6a70b61be | step_mid | raw | cusum025 | 0.05 | 0 | 1 | 0.988 | 60.0 |
| e35220f6a70b61be | step_mid | raw | cusum025 | 0.005 | 0 | 1 | 1.0 | 90.0 |
| e35220f6a70b61be | step_mid | raw | cusum050 | 0.05 | 0 | 0.98 | 0.966 | 113.0 |
| e35220f6a70b61be | step_mid | raw | cusum050 | 0.005 | 0 | 0.871 | 0.871 | 177.0 |
| e35220f6a70b61be | step_mid | raw | ewma005 | 0.05 | 0 | 1 | 0.985 | 79.0 |
| e35220f6a70b61be | step_mid | raw | ewma005 | 0.005 | 0 | 0.795 | 0.795 | 191.0 |
| e35220f6a70b61be | step_mid | raw | ewma020 | 0.05 | 0 | 0.466 | 0.453 | 230.0 |
| e35220f6a70b61be | step_mid | raw | ewma020 | 0.005 | 0 | 0.075 | 0.074 | 286.0 |
| e35220f6a70b61be | step_mid | raw | mean24 | 0.05 | 0 | 0.957 | 0.946 | 118.0 |
| e35220f6a70b61be | step_mid | raw | mean24 | 0.005 | 0 | 0.431 | 0.431 | 236.0 |
| e35220f6a70b61be | step_mid | raw | mean168 | 0.05 | 0 | 1 | 0.994 | 83.0 |
| e35220f6a70b61be | step_mid | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 107.0 |
| e35220f6a70b61be | step_mid | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| e35220f6a70b61be | step_mid | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| e35220f6a70b61be | step_mid | raw | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 69.5 |
| e35220f6a70b61be | step_mid | raw | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 131.0 |
| e35220f6a70b61be | step_mid | raw | mosum24 | 0.05 | 0 | 0.1 | 0.09 | 24.0 |
| e35220f6a70b61be | step_mid | raw | mosum24 | 0.005 | 0 | 0.016 | 0.016 | 23.0 |
| e35220f6a70b61be | step_mid | raw | mosum168 | 0.05 | 0 | 0.974 | 0.974 | 155.0 |
| e35220f6a70b61be | step_mid | raw | mosum168 | 0.005 | 0 | 0.82 | 0.82 | 155.0 |
| e35220f6a70b61be | step_mid | raw | ph_running | 0.05 | 0 | 0.996 | 0.996 | 98.0 |
| e35220f6a70b61be | step_mid | raw | ph_running | 0.005 | 0 | 0.986 | 0.986 | 175.0 |
| e35220f6a70b61be | step_mid | raw | clipped_cusum | 0.05 | 0 | 1 | 0.991 | 60.0 |
| e35220f6a70b61be | step_mid | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 88.0 |
| e35220f6a70b61be | pulse | raw | cusum025 | 0.05 | 0 | 1 | 0.983 | 22.0 |
| e35220f6a70b61be | pulse | raw | cusum025 | 0.005 | 0 | 0.999 | 0.998 | 33.0 |
| e35220f6a70b61be | pulse | raw | cusum050 | 0.05 | 0 | 1 | 0.98 | 22.0 |
| e35220f6a70b61be | pulse | raw | cusum050 | 0.005 | 0 | 0.991 | 0.989 | 31.0 |
| e35220f6a70b61be | pulse | raw | ewma005 | 0.05 | 0 | 1 | 0.98 | 23.0 |
| e35220f6a70b61be | pulse | raw | ewma005 | 0.005 | 0 | 0.961 | 0.961 | 34.0 |
| e35220f6a70b61be | pulse | raw | ewma020 | 0.05 | 0 | 0.562 | 0.541 | 35.0 |
| e35220f6a70b61be | pulse | raw | ewma020 | 0.005 | 0 | 0.117 | 0.114 | 41.5 |
| e35220f6a70b61be | pulse | raw | mean24 | 0.05 | 0 | 0.996 | 0.971 | 21.0 |
| e35220f6a70b61be | pulse | raw | mean24 | 0.005 | 0 | 0.872 | 0.872 | 28.5 |
| e35220f6a70b61be | pulse | raw | mean168 | 0.05 | 0 | 1 | 0.997 | 43.0 |
| e35220f6a70b61be | pulse | raw | mean168 | 0.005 | 0 | 0.98 | 0.98 | 54.0 |
| e35220f6a70b61be | pulse | raw | mean672 | 0.05 | 0 | 0.722 | 0.722 | 491.0 |
| e35220f6a70b61be | pulse | raw | mean672 | 0.005 | 0 | 0.347 | 0.347 | 491.0 |
| e35220f6a70b61be | pulse | raw | scan_multiscale | 0.05 | 0 | 1 | 0.978 | 21.0 |
| e35220f6a70b61be | pulse | raw | scan_multiscale | 0.005 | 0 | 0.996 | 0.996 | 34.0 |
| e35220f6a70b61be | pulse | raw | mosum24 | 0.05 | 0 | 0.51 | 0.496 | 20.0 |
| e35220f6a70b61be | pulse | raw | mosum24 | 0.005 | 0 | 0.188 | 0.187 | 22.0 |
| e35220f6a70b61be | pulse | raw | mosum168 | 0.05 | 0 | 0.86 | 0.86 | 155.0 |
| e35220f6a70b61be | pulse | raw | mosum168 | 0.005 | 0 | 0.593 | 0.593 | 155.0 |
| e35220f6a70b61be | pulse | raw | ph_running | 0.05 | 0 | 0.986 | 0.986 | 42.0 |
| e35220f6a70b61be | pulse | raw | ph_running | 0.005 | 0 | 0.64 | 0.64 | 60.5 |
| e35220f6a70b61be | pulse | raw | clipped_cusum | 0.05 | 0 | 1 | 0.983 | 22.0 |
| e35220f6a70b61be | pulse | raw | clipped_cusum | 0.005 | 0 | 1 | 0.999 | 32.0 |
| e35220f6a70b61be | repeat | raw | cusum025 | 0.05 | 0 | 0.996 | 0.987 | 33.0 |
| e35220f6a70b61be | repeat | raw | cusum025 | 0.005 | 0 | 0.906 | 0.906 | 47.0 |
| e35220f6a70b61be | repeat | raw | cusum050 | 0.05 | 0 | 0.951 | 0.943 | 38.0 |
| e35220f6a70b61be | repeat | raw | cusum050 | 0.005 | 0 | 0.799 | 0.799 | 47.0 |
| e35220f6a70b61be | repeat | raw | ewma005 | 0.05 | 0 | 0.973 | 0.965 | 35.0 |
| e35220f6a70b61be | repeat | raw | ewma005 | 0.005 | 0 | 0.689 | 0.689 | 257.0 |
| e35220f6a70b61be | repeat | raw | ewma020 | 0.05 | 0 | 0.425 | 0.416 | 260.0 |
| e35220f6a70b61be | repeat | raw | ewma020 | 0.005 | 0 | 0.073 | 0.073 | 274.0 |
| e35220f6a70b61be | repeat | raw | mean24 | 0.05 | 0 | 0.951 | 0.947 | 34.0 |
| e35220f6a70b61be | repeat | raw | mean24 | 0.005 | 0 | 0.574 | 0.574 | 263.0 |
| e35220f6a70b61be | repeat | raw | mean168 | 0.05 | 0 | 0.922 | 0.922 | 78.5 |
| e35220f6a70b61be | repeat | raw | mean168 | 0.005 | 0 | 0.623 | 0.623 | 150.0 |
| e35220f6a70b61be | repeat | raw | mean672 | 0.05 | 0 | 0.968 | 0.968 | 551.0 |
| e35220f6a70b61be | repeat | raw | mean672 | 0.005 | 0 | 0.786 | 0.786 | 551.0 |
| e35220f6a70b61be | repeat | raw | scan_multiscale | 0.05 | 0 | 0.983 | 0.979 | 37.0 |
| e35220f6a70b61be | repeat | raw | scan_multiscale | 0.005 | 0 | 0.737 | 0.737 | 262.0 |
| e35220f6a70b61be | repeat | raw | mosum24 | 0.05 | 0 | 0.514 | 0.511 | 257.0 |
| e35220f6a70b61be | repeat | raw | mosum24 | 0.005 | 0 | 0.138 | 0.138 | 264.0 |
| e35220f6a70b61be | repeat | raw | mosum168 | 0.05 | 0 | 0.322 | 0.322 | 380.0 |
| e35220f6a70b61be | repeat | raw | mosum168 | 0.005 | 0 | 0.1 | 0.1 | 383.0 |
| e35220f6a70b61be | repeat | raw | ph_running | 0.05 | 0 | 0.528 | 0.528 | 253.0 |
| e35220f6a70b61be | repeat | raw | ph_running | 0.005 | 0 | 0.078 | 0.078 | 302.5 |
| e35220f6a70b61be | repeat | raw | clipped_cusum | 0.05 | 0 | 0.995 | 0.988 | 32.0 |
| e35220f6a70b61be | repeat | raw | clipped_cusum | 0.005 | 0 | 0.92 | 0.92 | 46.0 |
| e35220f6a70b61be | null | raw | cusum025 | 0.05 | 0.05625 | 0.05625 |  |  |
| e35220f6a70b61be | null | raw | cusum025 | 0.005 | 0.0045 | 0.0045 |  |  |
| e35220f6a70b61be | null | raw | cusum050 | 0.05 | 0.0555 | 0.0555 |  |  |
| e35220f6a70b61be | null | raw | cusum050 | 0.005 | 0.00425 | 0.00425 |  |  |
| e35220f6a70b61be | null | raw | ewma005 | 0.05 | 0.05925 | 0.05925 |  |  |
| e35220f6a70b61be | null | raw | ewma005 | 0.005 | 0.00375 | 0.00375 |  |  |
| e35220f6a70b61be | null | raw | ewma020 | 0.05 | 0.04775 | 0.04775 |  |  |
| e35220f6a70b61be | null | raw | ewma020 | 0.005 | 0.00475 | 0.00475 |  |  |
| e35220f6a70b61be | null | raw | mean24 | 0.05 | 0.05425 | 0.05425 |  |  |
| e35220f6a70b61be | null | raw | mean24 | 0.005 | 0.00375 | 0.00375 |  |  |
| e35220f6a70b61be | null | raw | mean168 | 0.05 | 0.05125 | 0.05125 |  |  |
| e35220f6a70b61be | null | raw | mean168 | 0.005 | 0.00625 | 0.00625 |  |  |
| e35220f6a70b61be | null | raw | mean672 | 0.05 | 0.05275 | 0.05275 |  |  |
| e35220f6a70b61be | null | raw | mean672 | 0.005 | 0.007 | 0.007 |  |  |
| e35220f6a70b61be | null | raw | scan_multiscale | 0.05 | 0.05525 | 0.05525 |  |  |
| e35220f6a70b61be | null | raw | scan_multiscale | 0.005 | 0.0025 | 0.0025 |  |  |
| e35220f6a70b61be | null | raw | mosum24 | 0.05 | 0.04775 | 0.04775 |  |  |
| e35220f6a70b61be | null | raw | mosum24 | 0.005 | 0.003 | 0.003 |  |  |
| e35220f6a70b61be | null | raw | mosum168 | 0.05 | 0.05975 | 0.05975 |  |  |
| e35220f6a70b61be | null | raw | mosum168 | 0.005 | 0.00525 | 0.00525 |  |  |
| e35220f6a70b61be | null | raw | ph_running | 0.05 | 0.04775 | 0.04775 |  |  |
| e35220f6a70b61be | null | raw | ph_running | 0.005 | 0.00225 | 0.00225 |  |  |
| e35220f6a70b61be | null | raw | clipped_cusum | 0.05 | 0.05025 | 0.05025 |  |  |
| e35220f6a70b61be | null | raw | clipped_cusum | 0.005 | 0.0035 | 0.0035 |  |  |
| e35220f6a70b61be | step_late | raw | cusum025 | 0.05 | 0 | 0.919 | 0.869 | 57.0 |
| e35220f6a70b61be | step_late | raw | cusum025 | 0.005 | 0 | 0.721 | 0.717 | 75.0 |
| e35220f6a70b61be | step_late | raw | cusum050 | 0.05 | 0 | 0.52 | 0.473 | 56.0 |
| e35220f6a70b61be | step_late | raw | cusum050 | 0.005 | 0 | 0.303 | 0.298 | 72.0 |
| e35220f6a70b61be | step_late | raw | ewma005 | 0.05 | 0 | 0.677 | 0.627 | 57.0 |
| e35220f6a70b61be | step_late | raw | ewma005 | 0.005 | 0 | 0.249 | 0.246 | 70.0 |
| e35220f6a70b61be | step_late | raw | ewma020 | 0.05 | 0 | 0.166 | 0.125 | 54.0 |
| e35220f6a70b61be | step_late | raw | ewma020 | 0.005 | 0 | 0.018 | 0.014 | 53.5 |
| e35220f6a70b61be | step_late | raw | mean24 | 0.05 | 0 | 0.522 | 0.48 | 54.0 |
| e35220f6a70b61be | step_late | raw | mean24 | 0.005 | 0 | 0.126 | 0.123 | 56.0 |
| e35220f6a70b61be | step_late | raw | mean168 | 0.05 | 0 | 0.901 | 0.857 | 80.0 |
| e35220f6a70b61be | step_late | raw | mean168 | 0.005 | 0 | 0.633 | 0.628 | 92.5 |
| e35220f6a70b61be | step_late | raw | mean672 | 0.05 | 0 | 0.504 | 0.504 | 78.0 |
| e35220f6a70b61be | step_late | raw | mean672 | 0.005 | 0 | 0.18 | 0.18 | 91.5 |
| e35220f6a70b61be | step_late | raw | scan_multiscale | 0.05 | 0 | 0.811 | 0.772 | 63.0 |
| e35220f6a70b61be | step_late | raw | scan_multiscale | 0.005 | 0 | 0.417 | 0.414 | 73.0 |
| e35220f6a70b61be | step_late | raw | mosum24 | 0.05 | 0 | 0.105 | 0.067 | 22.0 |
| e35220f6a70b61be | step_late | raw | mosum24 | 0.005 | 0 | 0.018 | 0.013 | 23.0 |
| e35220f6a70b61be | step_late | raw | mosum168 | 0.05 | 0 | 0.69 | 0.647 | 84.0 |
| e35220f6a70b61be | step_late | raw | mosum168 | 0.005 | 0 | 0.372 | 0.365 | 97.0 |
| e35220f6a70b61be | step_late | raw | ph_running | 0.05 | 0 | 0.887 | 0.848 | 74.0 |
| e35220f6a70b61be | step_late | raw | ph_running | 0.005 | 0 | 0.446 | 0.444 | 97.0 |
| e35220f6a70b61be | step_late | raw | clipped_cusum | 0.05 | 0 | 0.924 | 0.881 | 56.0 |
| e35220f6a70b61be | step_late | raw | clipped_cusum | 0.005 | 0 | 0.73 | 0.726 | 74.0 |
| e35220f6a70b61be | scale | raw | cusum025 | 0.05 | 0 | 1 | 0.984 | 35.0 |
| e35220f6a70b61be | scale | raw | cusum025 | 0.005 | 0 | 1 | 1.0 | 53.0 |
| e35220f6a70b61be | scale | raw | cusum050 | 0.05 | 0 | 1 | 0.98 | 35.0 |
| e35220f6a70b61be | scale | raw | cusum050 | 0.005 | 0 | 1 | 0.999 | 54.0 |
| e35220f6a70b61be | scale | raw | ewma005 | 0.05 | 0 | 1 | 0.982 | 34.0 |
| e35220f6a70b61be | scale | raw | ewma005 | 0.005 | 0 | 1 | 0.996 | 57.0 |
| e35220f6a70b61be | scale | raw | ewma020 | 0.05 | 0 | 1 | 0.988 | 50.0 |
| e35220f6a70b61be | scale | raw | ewma020 | 0.005 | 0 | 0.888 | 0.888 | 135.0 |
| e35220f6a70b61be | scale | raw | mean24 | 0.05 | 0 | 1 | 0.981 | 36.0 |
| e35220f6a70b61be | scale | raw | mean24 | 0.005 | 0 | 0.996 | 0.994 | 69.0 |
| e35220f6a70b61be | scale | raw | mean168 | 0.05 | 0 | 1 | 0.995 | 63.0 |
| e35220f6a70b61be | scale | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 80.0 |
| e35220f6a70b61be | scale | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| e35220f6a70b61be | scale | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| e35220f6a70b61be | scale | raw | scan_multiscale | 0.05 | 0 | 1 | 0.983 | 36.0 |
| e35220f6a70b61be | scale | raw | scan_multiscale | 0.005 | 0 | 1 | 0.999 | 61.0 |
| e35220f6a70b61be | scale | raw | mosum24 | 0.05 | 0 | 0.779 | 0.766 | 85.5 |
| e35220f6a70b61be | scale | raw | mosum24 | 0.005 | 0 | 0.332 | 0.332 | 123.5 |
| e35220f6a70b61be | scale | raw | mosum168 | 0.05 | 0 | 0.999 | 0.999 | 155.0 |
| e35220f6a70b61be | scale | raw | mosum168 | 0.005 | 0 | 0.988 | 0.988 | 155.0 |
| e35220f6a70b61be | scale | raw | ph_running | 0.05 | 0 | 1 | 0.998 | 64.0 |
| e35220f6a70b61be | scale | raw | ph_running | 0.005 | 0 | 1 | 1.0 | 108.0 |
| e35220f6a70b61be | scale | raw | clipped_cusum | 0.05 | 0 | 1 | 0.982 | 40.0 |
| e35220f6a70b61be | scale | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 60.0 |
| e35220f6a70b61be | ramp | raw | cusum025 | 0.05 | 0 | 1 | 0.985 | 239.0 |
| e35220f6a70b61be | ramp | raw | cusum025 | 0.005 | 0 | 1 | 1.0 | 274.0 |
| e35220f6a70b61be | ramp | raw | cusum050 | 0.05 | 0 | 1 | 0.986 | 314.0 |
| e35220f6a70b61be | ramp | raw | cusum050 | 0.005 | 0 | 0.999 | 0.999 | 350.0 |
| e35220f6a70b61be | ramp | raw | ewma005 | 0.05 | 0 | 1 | 0.986 | 272.0 |
| e35220f6a70b61be | ramp | raw | ewma005 | 0.005 | 0 | 0.998 | 0.996 | 362.0 |
| e35220f6a70b61be | ramp | raw | ewma020 | 0.05 | 0 | 0.762 | 0.749 | 414.0 |
| e35220f6a70b61be | ramp | raw | ewma020 | 0.005 | 0 | 0.184 | 0.181 | 463.0 |
| e35220f6a70b61be | ramp | raw | mean24 | 0.05 | 0 | 1 | 0.99 | 310.0 |
| e35220f6a70b61be | ramp | raw | mean24 | 0.005 | 0 | 0.931 | 0.931 | 423.0 |
| e35220f6a70b61be | ramp | raw | mean168 | 0.05 | 0 | 1 | 0.996 | 216.0 |
| e35220f6a70b61be | ramp | raw | mean168 | 0.005 | 0 | 1 | 1.0 | 254.0 |
| e35220f6a70b61be | ramp | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| e35220f6a70b61be | ramp | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| e35220f6a70b61be | ramp | raw | scan_multiscale | 0.05 | 0 | 1 | 0.99 | 250.0 |
| e35220f6a70b61be | ramp | raw | scan_multiscale | 0.005 | 0 | 1 | 1.0 | 296.0 |
| e35220f6a70b61be | ramp | raw | mosum24 | 0.05 | 0 | 0.073 | 0.061 | 256.0 |
| e35220f6a70b61be | ramp | raw | mosum24 | 0.005 | 0 | 0.004 | 0.003 | 250.0 |
| e35220f6a70b61be | ramp | raw | mosum168 | 0.05 | 0 | 0.997 | 0.997 | 253.0 |
| e35220f6a70b61be | ramp | raw | mosum168 | 0.005 | 0 | 0.844 | 0.844 | 321.5 |
| e35220f6a70b61be | ramp | raw | ph_running | 0.05 | 0 | 1 | 1.0 | 243.0 |
| e35220f6a70b61be | ramp | raw | ph_running | 0.005 | 0 | 1 | 1.0 | 305.0 |
| e35220f6a70b61be | ramp | raw | clipped_cusum | 0.05 | 0 | 1 | 0.986 | 239.0 |
| e35220f6a70b61be | ramp | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 273.0 |
| 9114580ba2a12d8d | scale | raw | cusum025 | 0.05 | 0 | 1 | 0.993 | 78.0 |
| 9114580ba2a12d8d | scale | raw | cusum025 | 0.005 | 0 | 0.999 | 0.999 | 122.0 |
| 9114580ba2a12d8d | scale | raw | cusum050 | 0.05 | 0 | 0.998 | 0.99 | 82.5 |
| 9114580ba2a12d8d | scale | raw | cusum050 | 0.005 | 0 | 0.981 | 0.981 | 138.0 |
| 9114580ba2a12d8d | scale | raw | ewma005 | 0.05 | 0 | 0.995 | 0.982 | 92.5 |
| 9114580ba2a12d8d | scale | raw | ewma005 | 0.005 | 0 | 0.825 | 0.825 | 173.0 |
| 9114580ba2a12d8d | scale | raw | ewma020 | 0.05 | 0 | 0.925 | 0.914 | 131.5 |
| 9114580ba2a12d8d | scale | raw | ewma020 | 0.005 | 0 | 0.562 | 0.562 | 203.5 |
| 9114580ba2a12d8d | scale | raw | mean24 | 0.05 | 0 | 0.967 | 0.958 | 112.0 |
| 9114580ba2a12d8d | scale | raw | mean24 | 0.005 | 0 | 0.685 | 0.685 | 213.0 |
| 9114580ba2a12d8d | scale | raw | mean168 | 0.05 | 0 | 1 | 0.999 | 99.0 |
| 9114580ba2a12d8d | scale | raw | mean168 | 0.005 | 0 | 0.995 | 0.995 | 135.0 |
| 9114580ba2a12d8d | scale | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 9114580ba2a12d8d | scale | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 9114580ba2a12d8d | scale | raw | scan_multiscale | 0.05 | 0 | 1 | 0.991 | 91.0 |
| 9114580ba2a12d8d | scale | raw | scan_multiscale | 0.005 | 0 | 0.99 | 0.99 | 160.0 |
| 9114580ba2a12d8d | scale | raw | mosum24 | 0.05 | 0 | 0.602 | 0.588 | 172.5 |
| 9114580ba2a12d8d | scale | raw | mosum24 | 0.005 | 0 | 0.183 | 0.182 | 254.5 |
| 9114580ba2a12d8d | scale | raw | mosum168 | 0.05 | 0 | 0.951 | 0.951 | 155.0 |
| 9114580ba2a12d8d | scale | raw | mosum168 | 0.005 | 0 | 0.726 | 0.726 | 155.0 |
| 9114580ba2a12d8d | scale | raw | ph_running | 0.05 | 0 | 0.996 | 0.996 | 116.0 |
| 9114580ba2a12d8d | scale | raw | ph_running | 0.005 | 0 | 0.96 | 0.96 | 193.0 |
| 9114580ba2a12d8d | scale | raw | clipped_cusum | 0.05 | 0 | 1 | 0.991 | 88.0 |
| 9114580ba2a12d8d | scale | raw | clipped_cusum | 0.005 | 0 | 0.999 | 0.999 | 131.0 |
| 9114580ba2a12d8d | step_mid | raw | cusum025 | 0.05 | 0 | 0.998 | 0.988 | 132.0 |
| 9114580ba2a12d8d | step_mid | raw | cusum025 | 0.005 | 0 | 0.993 | 0.993 | 200.0 |
| 9114580ba2a12d8d | step_mid | raw | cusum050 | 0.05 | 0 | 0.805 | 0.796 | 198.5 |
| 9114580ba2a12d8d | step_mid | raw | cusum050 | 0.005 | 0 | 0.553 | 0.553 | 269.0 |
| 9114580ba2a12d8d | step_mid | raw | ewma005 | 0.05 | 0 | 0.634 | 0.625 | 217.0 |
| 9114580ba2a12d8d | step_mid | raw | ewma005 | 0.005 | 0 | 0.132 | 0.13 | 267.0 |
| 9114580ba2a12d8d | step_mid | raw | ewma020 | 0.05 | 0 | 0.208 | 0.191 | 244.0 |
| 9114580ba2a12d8d | step_mid | raw | ewma020 | 0.005 | 0 | 0.025 | 0.025 | 215.0 |
| 9114580ba2a12d8d | step_mid | raw | mean24 | 0.05 | 0 | 0.441 | 0.433 | 228.0 |
| 9114580ba2a12d8d | step_mid | raw | mean24 | 0.005 | 0 | 0.067 | 0.065 | 230.0 |
| 9114580ba2a12d8d | step_mid | raw | mean168 | 0.05 | 0 | 1 | 0.997 | 130.0 |
| 9114580ba2a12d8d | step_mid | raw | mean168 | 0.005 | 0 | 0.919 | 0.919 | 177.0 |
| 9114580ba2a12d8d | step_mid | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 9114580ba2a12d8d | step_mid | raw | mean672 | 0.005 | 0 | 0.996 | 0.996 | 491.0 |
| 9114580ba2a12d8d | step_mid | raw | scan_multiscale | 0.05 | 0 | 0.994 | 0.985 | 187.0 |
| 9114580ba2a12d8d | step_mid | raw | scan_multiscale | 0.005 | 0 | 0.866 | 0.864 | 311.5 |
| 9114580ba2a12d8d | step_mid | raw | mosum24 | 0.05 | 0 | 0.074 | 0.064 | 154.0 |
| 9114580ba2a12d8d | step_mid | raw | mosum24 | 0.005 | 0 | 0.004 | 0.004 | 21.5 |
| 9114580ba2a12d8d | step_mid | raw | mosum168 | 0.05 | 0 | 0.648 | 0.648 | 155.0 |
| 9114580ba2a12d8d | step_mid | raw | mosum168 | 0.005 | 0 | 0.273 | 0.273 | 158.0 |
| 9114580ba2a12d8d | step_mid | raw | ph_running | 0.05 | 0 | 0.933 | 0.933 | 183.0 |
| 9114580ba2a12d8d | step_mid | raw | ph_running | 0.005 | 0 | 0.754 | 0.754 | 299.0 |
| 9114580ba2a12d8d | step_mid | raw | clipped_cusum | 0.05 | 0 | 0.998 | 0.988 | 123.5 |
| 9114580ba2a12d8d | step_mid | raw | clipped_cusum | 0.005 | 0 | 0.995 | 0.995 | 180.0 |
| 9114580ba2a12d8d | null | raw | cusum025 | 0.05 | 0.0505 | 0.0505 |  |  |
| 9114580ba2a12d8d | null | raw | cusum025 | 0.005 | 0.0045 | 0.0045 |  |  |
| 9114580ba2a12d8d | null | raw | cusum050 | 0.05 | 0.04825 | 0.04825 |  |  |
| 9114580ba2a12d8d | null | raw | cusum050 | 0.005 | 0.0035 | 0.0035 |  |  |
| 9114580ba2a12d8d | null | raw | ewma005 | 0.05 | 0.042 | 0.042 |  |  |
| 9114580ba2a12d8d | null | raw | ewma005 | 0.005 | 0.003 | 0.003 |  |  |
| 9114580ba2a12d8d | null | raw | ewma020 | 0.05 | 0.044 | 0.044 |  |  |
| 9114580ba2a12d8d | null | raw | ewma020 | 0.005 | 0.0015 | 0.0015 |  |  |
| 9114580ba2a12d8d | null | raw | mean24 | 0.05 | 0.0455 | 0.0455 |  |  |
| 9114580ba2a12d8d | null | raw | mean24 | 0.005 | 0.00325 | 0.00325 |  |  |
| 9114580ba2a12d8d | null | raw | mean168 | 0.05 | 0.055 | 0.055 |  |  |
| 9114580ba2a12d8d | null | raw | mean168 | 0.005 | 0.0035 | 0.0035 |  |  |
| 9114580ba2a12d8d | null | raw | mean672 | 0.05 | 0.052 | 0.052 |  |  |
| 9114580ba2a12d8d | null | raw | mean672 | 0.005 | 0.00375 | 0.00375 |  |  |
| 9114580ba2a12d8d | null | raw | scan_multiscale | 0.05 | 0.0455 | 0.0455 |  |  |
| 9114580ba2a12d8d | null | raw | scan_multiscale | 0.005 | 0.0035 | 0.0035 |  |  |
| 9114580ba2a12d8d | null | raw | mosum24 | 0.05 | 0.04375 | 0.04375 |  |  |
| 9114580ba2a12d8d | null | raw | mosum24 | 0.005 | 0.00525 | 0.00525 |  |  |
| 9114580ba2a12d8d | null | raw | mosum168 | 0.05 | 0.0515 | 0.0515 |  |  |
| 9114580ba2a12d8d | null | raw | mosum168 | 0.005 | 0.00325 | 0.00325 |  |  |
| 9114580ba2a12d8d | null | raw | ph_running | 0.05 | 0.055 | 0.055 |  |  |
| 9114580ba2a12d8d | null | raw | ph_running | 0.005 | 0.00475 | 0.00475 |  |  |
| 9114580ba2a12d8d | null | raw | clipped_cusum | 0.05 | 0.0505 | 0.0505 |  |  |
| 9114580ba2a12d8d | null | raw | clipped_cusum | 0.005 | 0.0065 | 0.0065 |  |  |
| 9114580ba2a12d8d | ramp | raw | cusum025 | 0.05 | 0 | 1 | 0.993 | 303.0 |
| 9114580ba2a12d8d | ramp | raw | cusum025 | 0.005 | 0 | 1 | 1.0 | 353.5 |
| 9114580ba2a12d8d | ramp | raw | cusum050 | 0.05 | 0 | 0.992 | 0.985 | 372.0 |
| 9114580ba2a12d8d | ramp | raw | cusum050 | 0.005 | 0 | 0.96 | 0.96 | 426.5 |
| 9114580ba2a12d8d | ramp | raw | ewma005 | 0.05 | 0 | 0.88 | 0.872 | 403.0 |
| 9114580ba2a12d8d | ramp | raw | ewma005 | 0.005 | 0 | 0.33 | 0.329 | 459.0 |
| 9114580ba2a12d8d | ramp | raw | ewma020 | 0.05 | 0 | 0.253 | 0.242 | 407.0 |
| 9114580ba2a12d8d | ramp | raw | ewma020 | 0.005 | 0 | 0.047 | 0.047 | 422.0 |
| 9114580ba2a12d8d | ramp | raw | mean24 | 0.05 | 0 | 0.679 | 0.669 | 414.0 |
| 9114580ba2a12d8d | ramp | raw | mean24 | 0.005 | 0 | 0.156 | 0.156 | 461.0 |
| 9114580ba2a12d8d | ramp | raw | mean168 | 0.05 | 0 | 1 | 0.997 | 286.0 |
| 9114580ba2a12d8d | ramp | raw | mean168 | 0.005 | 0 | 0.999 | 0.999 | 361.0 |
| 9114580ba2a12d8d | ramp | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| 9114580ba2a12d8d | ramp | raw | mean672 | 0.005 | 0 | 0.998 | 0.998 | 491.0 |
| 9114580ba2a12d8d | ramp | raw | scan_multiscale | 0.05 | 0 | 1 | 0.992 | 348.0 |
| 9114580ba2a12d8d | ramp | raw | scan_multiscale | 0.005 | 0 | 0.991 | 0.991 | 419.0 |
| 9114580ba2a12d8d | ramp | raw | mosum24 | 0.05 | 0 | 0.06 | 0.054 | 233.0 |
| 9114580ba2a12d8d | ramp | raw | mosum24 | 0.005 | 0 | 0.002 | 0.002 | 445.0 |
| 9114580ba2a12d8d | ramp | raw | mosum168 | 0.05 | 0 | 0.79 | 0.79 | 329.0 |
| 9114580ba2a12d8d | ramp | raw | mosum168 | 0.005 | 0 | 0.238 | 0.238 | 363.0 |
| 9114580ba2a12d8d | ramp | raw | ph_running | 0.05 | 0 | 0.999 | 0.999 | 314.0 |
| 9114580ba2a12d8d | ramp | raw | ph_running | 0.005 | 0 | 0.988 | 0.988 | 385.0 |
| 9114580ba2a12d8d | ramp | raw | clipped_cusum | 0.05 | 0 | 1 | 0.991 | 299.0 |
| 9114580ba2a12d8d | ramp | raw | clipped_cusum | 0.005 | 0 | 1 | 1.0 | 342.0 |
| 9114580ba2a12d8d | step_early | raw | cusum025 | 0.05 | 0 | 0.999 | 0.999 | 141.0 |
| 9114580ba2a12d8d | step_early | raw | cusum025 | 0.005 | 0 | 0.995 | 0.995 | 208.0 |
| 9114580ba2a12d8d | step_early | raw | cusum050 | 0.05 | 0 | 0.892 | 0.892 | 228.0 |
| 9114580ba2a12d8d | step_early | raw | cusum050 | 0.005 | 0 | 0.653 | 0.653 | 324.0 |
| 9114580ba2a12d8d | step_early | raw | ewma005 | 0.05 | 0 | 0.704 | 0.704 | 270.0 |
| 9114580ba2a12d8d | step_early | raw | ewma005 | 0.005 | 0 | 0.174 | 0.174 | 348.0 |
| 9114580ba2a12d8d | step_early | raw | ewma020 | 0.05 | 0 | 0.259 | 0.259 | 335.0 |
| 9114580ba2a12d8d | step_early | raw | ewma020 | 0.005 | 0 | 0.044 | 0.044 | 309.5 |
| 9114580ba2a12d8d | step_early | raw | mean24 | 0.05 | 0 | 0.511 | 0.511 | 315.0 |
| 9114580ba2a12d8d | step_early | raw | mean24 | 0.005 | 0 | 0.095 | 0.095 | 303.0 |
| 9114580ba2a12d8d | step_early | raw | mean168 | 0.05 | 0 | 1 | 1.0 | 167.0 |
| 9114580ba2a12d8d | step_early | raw | mean168 | 0.005 | 0 | 0.965 | 0.965 | 190.0 |
| 9114580ba2a12d8d | step_early | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 671.0 |
| 9114580ba2a12d8d | step_early | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 671.0 |
| 9114580ba2a12d8d | step_early | raw | scan_multiscale | 0.05 | 0 | 0.999 | 0.999 | 199.0 |
| 9114580ba2a12d8d | step_early | raw | scan_multiscale | 0.005 | 0 | 0.992 | 0.992 | 335.0 |
| 9114580ba2a12d8d | step_early | raw | mosum24 | 0.05 | 0 | 0.057 | 0.057 | 324.0 |
| 9114580ba2a12d8d | step_early | raw | mosum24 | 0.005 | 0 | 0.005 | 0.005 | 330.0 |
| 9114580ba2a12d8d | step_early | raw | mosum168 | 0.05 | 0 | 0.051 | 0.051 | 550.0 |
| 9114580ba2a12d8d | step_early | raw | mosum168 | 0.005 | 0 | 0.004 | 0.004 | 449.0 |
| 9114580ba2a12d8d | step_early | raw | ph_running | 0.05 | 0 | 0.063 | 0.063 | 526.0 |
| 9114580ba2a12d8d | step_early | raw | ph_running | 0.005 | 0 | 0.004 | 0.004 | 591.0 |
| 9114580ba2a12d8d | step_early | raw | clipped_cusum | 0.05 | 0 | 0.999 | 0.999 | 135.0 |
| 9114580ba2a12d8d | step_early | raw | clipped_cusum | 0.005 | 0 | 0.997 | 0.997 | 191.0 |
| 9114580ba2a12d8d | step_late | raw | cusum025 | 0.05 | 0 | 0.448 | 0.412 | 82.0 |
| 9114580ba2a12d8d | step_late | raw | cusum025 | 0.005 | 0 | 0.143 | 0.139 | 99.0 |
| 9114580ba2a12d8d | step_late | raw | cusum050 | 0.05 | 0 | 0.25 | 0.208 | 76.0 |
| 9114580ba2a12d8d | step_late | raw | cusum050 | 0.005 | 0 | 0.072 | 0.07 | 90.0 |
| 9114580ba2a12d8d | step_late | raw | ewma005 | 0.05 | 0 | 0.187 | 0.15 | 72.5 |
| 9114580ba2a12d8d | step_late | raw | ewma005 | 0.005 | 0 | 0.03 | 0.025 | 82.0 |
| 9114580ba2a12d8d | step_late | raw | ewma020 | 0.05 | 0 | 0.087 | 0.044 | 64.5 |
| 9114580ba2a12d8d | step_late | raw | ewma020 | 0.005 | 0 | 0.011 | 0.005 | 90.0 |
| 9114580ba2a12d8d | step_late | raw | mean24 | 0.05 | 0 | 0.133 | 0.104 | 69.5 |
| 9114580ba2a12d8d | step_late | raw | mean24 | 0.005 | 0 | 0.015 | 0.013 | 80.0 |
| 9114580ba2a12d8d | step_late | raw | mean168 | 0.05 | 0 | 0.409 | 0.377 | 93.0 |
| 9114580ba2a12d8d | step_late | raw | mean168 | 0.005 | 0 | 0.108 | 0.106 | 102.0 |
| 9114580ba2a12d8d | step_late | raw | mean672 | 0.05 | 0 | 0.252 | 0.252 | 75.0 |
| 9114580ba2a12d8d | step_late | raw | mean672 | 0.005 | 0 | 0.054 | 0.054 | 91.0 |
| 9114580ba2a12d8d | step_late | raw | scan_multiscale | 0.05 | 0 | 0.234 | 0.203 | 78.0 |
| 9114580ba2a12d8d | step_late | raw | scan_multiscale | 0.005 | 0 | 0.037 | 0.035 | 86.0 |
| 9114580ba2a12d8d | step_late | raw | mosum24 | 0.05 | 0 | 0.054 | 0.029 | 23.0 |
| 9114580ba2a12d8d | step_late | raw | mosum24 | 0.005 | 0 | 0.003 | 0.001 | 32.0 |
| 9114580ba2a12d8d | step_late | raw | mosum168 | 0.05 | 0 | 0.335 | 0.297 | 93.0 |
| 9114580ba2a12d8d | step_late | raw | mosum168 | 0.005 | 0 | 0.069 | 0.066 | 96.0 |
| 9114580ba2a12d8d | step_late | raw | ph_running | 0.05 | 0 | 0.434 | 0.405 | 87.0 |
| 9114580ba2a12d8d | step_late | raw | ph_running | 0.005 | 0 | 0.109 | 0.106 | 98.0 |
| 9114580ba2a12d8d | step_late | raw | clipped_cusum | 0.05 | 0 | 0.478 | 0.445 | 81.0 |
| 9114580ba2a12d8d | step_late | raw | clipped_cusum | 0.005 | 0 | 0.198 | 0.193 | 96.0 |
| 9114580ba2a12d8d | pulse | raw | cusum025 | 0.05 | 0 | 0.933 | 0.929 | 47.0 |
| 9114580ba2a12d8d | pulse | raw | cusum025 | 0.005 | 0 | 0.582 | 0.582 | 61.0 |
| 9114580ba2a12d8d | pulse | raw | cusum050 | 0.05 | 0 | 0.83 | 0.824 | 45.0 |
| 9114580ba2a12d8d | pulse | raw | cusum050 | 0.005 | 0 | 0.51 | 0.509 | 55.0 |
| 9114580ba2a12d8d | pulse | raw | ewma005 | 0.05 | 0 | 0.583 | 0.575 | 45.0 |
| 9114580ba2a12d8d | pulse | raw | ewma005 | 0.005 | 0 | 0.165 | 0.164 | 50.5 |
| 9114580ba2a12d8d | pulse | raw | ewma020 | 0.05 | 0 | 0.164 | 0.151 | 44.0 |
| 9114580ba2a12d8d | pulse | raw | ewma020 | 0.005 | 0 | 0.019 | 0.018 | 43.0 |
| 9114580ba2a12d8d | pulse | raw | mean24 | 0.05 | 0 | 0.426 | 0.42 | 37.0 |
| 9114580ba2a12d8d | pulse | raw | mean24 | 0.005 | 0 | 0.091 | 0.09 | 38.0 |
| 9114580ba2a12d8d | pulse | raw | mean168 | 0.05 | 0 | 0.844 | 0.84 | 62.0 |
| 9114580ba2a12d8d | pulse | raw | mean168 | 0.005 | 0 | 0.406 | 0.406 | 70.0 |
| 9114580ba2a12d8d | pulse | raw | mean672 | 0.05 | 0 | 0.406 | 0.406 | 491.0 |
| 9114580ba2a12d8d | pulse | raw | mean672 | 0.005 | 0 | 0.11 | 0.11 | 491.0 |
| 9114580ba2a12d8d | pulse | raw | scan_multiscale | 0.05 | 0 | 0.831 | 0.826 | 55.0 |
| 9114580ba2a12d8d | pulse | raw | scan_multiscale | 0.005 | 0 | 0.382 | 0.381 | 63.0 |
| 9114580ba2a12d8d | pulse | raw | mosum24 | 0.05 | 0 | 0.148 | 0.136 | 22.0 |
| 9114580ba2a12d8d | pulse | raw | mosum24 | 0.005 | 0 | 0.022 | 0.02 | 23.0 |
| 9114580ba2a12d8d | pulse | raw | mosum168 | 0.05 | 0 | 0.422 | 0.422 | 155.0 |
| 9114580ba2a12d8d | pulse | raw | mosum168 | 0.005 | 0 | 0.121 | 0.121 | 155.0 |
| 9114580ba2a12d8d | pulse | raw | ph_running | 0.05 | 0 | 0.505 | 0.505 | 60.0 |
| 9114580ba2a12d8d | pulse | raw | ph_running | 0.005 | 0 | 0.076 | 0.076 | 68.0 |
| 9114580ba2a12d8d | pulse | raw | clipped_cusum | 0.05 | 0 | 0.956 | 0.951 | 45.0 |
| 9114580ba2a12d8d | pulse | raw | clipped_cusum | 0.005 | 0 | 0.712 | 0.712 | 58.0 |
| 9114580ba2a12d8d | repeat | raw | cusum025 | 0.05 | 0 | 0.637 | 0.631 | 244.0 |
| 9114580ba2a12d8d | repeat | raw | cusum025 | 0.005 | 0 | 0.202 | 0.202 | 286.0 |
| 9114580ba2a12d8d | repeat | raw | cusum050 | 0.05 | 0 | 0.524 | 0.512 | 264.0 |
| 9114580ba2a12d8d | repeat | raw | cusum050 | 0.005 | 0 | 0.143 | 0.142 | 279.0 |
| 9114580ba2a12d8d | repeat | raw | ewma005 | 0.05 | 0 | 0.384 | 0.376 | 268.0 |
| 9114580ba2a12d8d | repeat | raw | ewma005 | 0.005 | 0 | 0.064 | 0.061 | 263.0 |
| 9114580ba2a12d8d | repeat | raw | ewma020 | 0.05 | 0 | 0.145 | 0.136 | 263.5 |
| 9114580ba2a12d8d | repeat | raw | ewma020 | 0.005 | 0 | 0.02 | 0.019 | 251.0 |
| 9114580ba2a12d8d | repeat | raw | mean24 | 0.05 | 0 | 0.335 | 0.324 | 261.0 |
| 9114580ba2a12d8d | repeat | raw | mean24 | 0.005 | 0 | 0.055 | 0.054 | 264.0 |
| 9114580ba2a12d8d | repeat | raw | mean168 | 0.05 | 0 | 0.539 | 0.539 | 163.0 |
| 9114580ba2a12d8d | repeat | raw | mean168 | 0.005 | 0 | 0.109 | 0.109 | 285.0 |
| 9114580ba2a12d8d | repeat | raw | mean672 | 0.05 | 0 | 0.699 | 0.699 | 551.0 |
| 9114580ba2a12d8d | repeat | raw | mean672 | 0.005 | 0 | 0.323 | 0.323 | 551.0 |
| 9114580ba2a12d8d | repeat | raw | scan_multiscale | 0.05 | 0 | 0.459 | 0.447 | 267.0 |
| 9114580ba2a12d8d | repeat | raw | scan_multiscale | 0.005 | 0 | 0.085 | 0.084 | 285.0 |
| 9114580ba2a12d8d | repeat | raw | mosum24 | 0.05 | 0 | 0.181 | 0.176 | 258.5 |
| 9114580ba2a12d8d | repeat | raw | mosum24 | 0.005 | 0 | 0.018 | 0.017 | 265.0 |
| 9114580ba2a12d8d | repeat | raw | mosum168 | 0.05 | 0 | 0.114 | 0.114 | 384.5 |
| 9114580ba2a12d8d | repeat | raw | mosum168 | 0.005 | 0 | 0.012 | 0.012 | 389.5 |
| 9114580ba2a12d8d | repeat | raw | ph_running | 0.05 | 0 | 0.197 | 0.197 | 291.0 |
| 9114580ba2a12d8d | repeat | raw | ph_running | 0.005 | 0 | 0.02 | 0.02 | 515.0 |
| 9114580ba2a12d8d | repeat | raw | clipped_cusum | 0.05 | 0 | 0.693 | 0.687 | 177.0 |
| 9114580ba2a12d8d | repeat | raw | clipped_cusum | 0.005 | 0 | 0.269 | 0.269 | 287.0 |
