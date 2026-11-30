# K: broad screening (complete numerical summary)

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
| 9bcd06795b05ba17 | local10 | raw | cusum025 | 0.05 | 0.46 | 0.9925 | 0.9675 | 93.0 |
| 9bcd06795b05ba17 | local10 | raw | cusum025 | 0.005 | 0.06 | 0.95 | 0.9475 | 134.0 |
| 9bcd06795b05ba17 | local10 | raw | cusum050 | 0.05 | 0.45 | 0.8825 | 0.795 | 146.5 |
| 9bcd06795b05ba17 | local10 | raw | cusum050 | 0.005 | 0.055 | 0.655 | 0.63 | 222.0 |
| 9bcd06795b05ba17 | local10 | raw | ewma005 | 0.05 | 0.44 | 0.84 | 0.7075 | 121.0 |
| 9bcd06795b05ba17 | local10 | raw | ewma005 | 0.005 | 0.06 | 0.435 | 0.405 | 205.5 |
| 9bcd06795b05ba17 | local10 | raw | ewma020 | 0.05 | 0.4375 | 0.55 | 0.3075 | 253.0 |
| 9bcd06795b05ba17 | local10 | raw | ewma020 | 0.005 | 0.0625 | 0.12 | 0.06 | 253.5 |
| 9bcd06795b05ba17 | local10 | raw | mean24 | 0.05 | 0.42 | 0.7625 | 0.62 | 154.0 |
| 9bcd06795b05ba17 | local10 | raw | mean24 | 0.005 | 0.04 | 0.27 | 0.2375 | 238.0 |
| 9bcd06795b05ba17 | local10 | raw | mean168 | 0.05 | 0.4875 | 0.985 | 0.9525 | 104.0 |
| 9bcd06795b05ba17 | local10 | raw | mean168 | 0.005 | 0.0625 | 0.8925 | 0.885 | 128.5 |
| 9bcd06795b05ba17 | local10 | raw | mean672 | 0.05 | 0.47 | 0.995 | 0.995 | 491.0 |
| 9bcd06795b05ba17 | local10 | raw | mean672 | 0.005 | 0.0625 | 0.9675 | 0.9675 | 491.0 |
| 9bcd06795b05ba17 | local10 | raw | scan_multiscale | 0.05 | 0.4425 | 0.9575 | 0.9175 | 121.0 |
| 9bcd06795b05ba17 | local10 | raw | scan_multiscale | 0.005 | 0.045 | 0.8375 | 0.8325 | 165.0 |
| 9bcd06795b05ba17 | local10 | raw | mosum24 | 0.05 | 0.435 | 0.43 | 0.07 | 76.0 |
| 9bcd06795b05ba17 | local10 | raw | mosum24 | 0.005 | 0.0425 | 0.0475 | 0.005 | 264.5 |
| 9bcd06795b05ba17 | local10 | raw | mosum168 | 0.05 | 0.5 | 0.86 | 0.7375 | 155.0 |
| 9bcd06795b05ba17 | local10 | raw | mosum168 | 0.005 | 0.04 | 0.53 | 0.5125 | 155.0 |
| 9bcd06795b05ba17 | local10 | raw | ph_running | 0.05 | 0.4425 | 0.945 | 0.915 | 128.0 |
| 9bcd06795b05ba17 | local10 | raw | ph_running | 0.005 | 0.03 | 0.8 | 0.7875 | 205.0 |
| 9bcd06795b05ba17 | local10 | raw | clipped_cusum | 0.05 | 0.475 | 0.99 | 0.975 | 88.0 |
| 9bcd06795b05ba17 | local10 | raw | clipped_cusum | 0.005 | 0.06 | 0.95 | 0.9475 | 132.0 |
| 9bcd06795b05ba17 | local10 | median | cusum025 | 0.05 | 0.27 | 0.9675 | 0.9475 | 107.0 |
| 9bcd06795b05ba17 | local10 | median | cusum025 | 0.005 | 0.0325 | 0.9125 | 0.9125 | 156.0 |
| 9bcd06795b05ba17 | local10 | median | cusum050 | 0.05 | 0.305 | 0.8425 | 0.755 | 174.0 |
| 9bcd06795b05ba17 | local10 | median | cusum050 | 0.005 | 0.04 | 0.505 | 0.4825 | 237.0 |
| 9bcd06795b05ba17 | local10 | median | ewma005 | 0.05 | 0.3 | 0.8025 | 0.6925 | 138.0 |
| 9bcd06795b05ba17 | local10 | median | ewma005 | 0.005 | 0.0375 | 0.3475 | 0.325 | 215.5 |
| 9bcd06795b05ba17 | local10 | median | ewma020 | 0.05 | 0.345 | 0.4925 | 0.2675 | 261.0 |
| 9bcd06795b05ba17 | local10 | median | ewma020 | 0.005 | 0.035 | 0.085 | 0.0475 | 229.0 |
| 9bcd06795b05ba17 | local10 | median | mean24 | 0.05 | 0.2775 | 0.705 | 0.5775 | 176.0 |
| 9bcd06795b05ba17 | local10 | median | mean24 | 0.005 | 0.0325 | 0.2275 | 0.1925 | 249.0 |
| 9bcd06795b05ba17 | local10 | median | mean168 | 0.05 | 0.215 | 0.97 | 0.955 | 114.0 |
| 9bcd06795b05ba17 | local10 | median | mean168 | 0.005 | 0.0275 | 0.865 | 0.8625 | 142.0 |
| 9bcd06795b05ba17 | local10 | median | mean672 | 0.05 | 0.0975 | 0.9925 | 0.9925 | 491.0 |
| 9bcd06795b05ba17 | local10 | median | mean672 | 0.005 | 0.0025 | 0.955 | 0.955 | 491.0 |
| 9bcd06795b05ba17 | local10 | median | scan_multiscale | 0.05 | 0.26 | 0.92 | 0.8925 | 141.0 |
| 9bcd06795b05ba17 | local10 | median | scan_multiscale | 0.005 | 0.0275 | 0.795 | 0.785 | 200.5 |
| 9bcd06795b05ba17 | local10 | median | mosum24 | 0.05 | 0.39 | 0.3775 | 0.07 | 173.5 |
| 9bcd06795b05ba17 | local10 | median | mosum24 | 0.005 | 0.0275 | 0.045 | 0.0125 | 262.0 |
| 9bcd06795b05ba17 | local10 | median | mosum168 | 0.05 | 0.375 | 0.8 | 0.7 | 155.0 |
| 9bcd06795b05ba17 | local10 | median | mosum168 | 0.005 | 0.0425 | 0.435 | 0.4075 | 155.0 |
| 9bcd06795b05ba17 | local10 | median | ph_running | 0.05 | 0.2075 | 0.9025 | 0.8875 | 148.0 |
| 9bcd06795b05ba17 | local10 | median | ph_running | 0.005 | 0.005 | 0.7225 | 0.72 | 239.0 |
| 9bcd06795b05ba17 | local10 | median | clipped_cusum | 0.05 | 0.28 | 0.9775 | 0.9625 | 105.0 |
| 9bcd06795b05ba17 | local10 | median | clipped_cusum | 0.005 | 0.03 | 0.9275 | 0.9275 | 148.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | cusum025 | 0.05 | 0.29 | 0.9825 | 0.96 | 103.5 |
| 9bcd06795b05ba17 | local10 | leave_one_out | cusum025 | 0.005 | 0.025 | 0.93 | 0.93 | 150.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | cusum050 | 0.05 | 0.305 | 0.855 | 0.76 | 171.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | cusum050 | 0.005 | 0.0375 | 0.5275 | 0.505 | 231.5 |
| 9bcd06795b05ba17 | local10 | leave_one_out | ewma005 | 0.05 | 0.285 | 0.8075 | 0.7125 | 133.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | ewma005 | 0.005 | 0.0325 | 0.37 | 0.355 | 222.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | ewma020 | 0.05 | 0.325 | 0.4825 | 0.2825 | 259.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | ewma020 | 0.005 | 0.04 | 0.09 | 0.0475 | 228.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | mean24 | 0.05 | 0.2975 | 0.725 | 0.5925 | 178.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | mean24 | 0.005 | 0.04 | 0.255 | 0.2125 | 246.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | mean168 | 0.05 | 0.2275 | 0.97 | 0.9575 | 110.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | mean168 | 0.005 | 0.0225 | 0.88 | 0.8775 | 140.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | mean672 | 0.05 | 0.1075 | 0.995 | 0.995 | 491.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | mean672 | 0.005 | 0.0025 | 0.9675 | 0.9675 | 491.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | scan_multiscale | 0.05 | 0.2725 | 0.94 | 0.9175 | 133.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | scan_multiscale | 0.005 | 0.03 | 0.8325 | 0.82 | 181.5 |
| 9bcd06795b05ba17 | local10 | leave_one_out | mosum24 | 0.05 | 0.39 | 0.3625 | 0.06 | 189.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | mosum24 | 0.005 | 0.035 | 0.055 | 0.015 | 144.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | mosum168 | 0.05 | 0.4 | 0.815 | 0.7375 | 155.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | mosum168 | 0.005 | 0.045 | 0.455 | 0.425 | 155.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | ph_running | 0.05 | 0.18 | 0.915 | 0.9 | 146.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | ph_running | 0.005 | 0.005 | 0.7325 | 0.73 | 243.5 |
| 9bcd06795b05ba17 | local10 | leave_one_out | clipped_cusum | 0.05 | 0.2875 | 0.98 | 0.97 | 102.0 |
| 9bcd06795b05ba17 | local10 | leave_one_out | clipped_cusum | 0.005 | 0.025 | 0.94 | 0.94 | 147.5 |
| 9bcd06795b05ba17 | local10 | pca_fixed | cusum025 | 0.05 | 0.585 | 0.97 | 0.94 | 94.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | cusum025 | 0.005 | 0.09 | 0.91 | 0.9075 | 141.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | cusum050 | 0.05 | 0.455 | 0.84 | 0.7525 | 155.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | cusum050 | 0.005 | 0.06 | 0.6225 | 0.5975 | 234.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | ewma005 | 0.05 | 0.455 | 0.805 | 0.6725 | 122.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | ewma005 | 0.005 | 0.0625 | 0.395 | 0.36 | 234.5 |
| 9bcd06795b05ba17 | local10 | pca_fixed | ewma020 | 0.05 | 0.45 | 0.5425 | 0.2775 | 267.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | ewma020 | 0.005 | 0.0425 | 0.0925 | 0.0525 | 239.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | mean24 | 0.05 | 0.4625 | 0.755 | 0.595 | 148.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | mean24 | 0.005 | 0.0475 | 0.25 | 0.21 | 251.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | mean168 | 0.05 | 0.67 | 0.9725 | 0.9425 | 110.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | mean168 | 0.005 | 0.11 | 0.8625 | 0.85 | 137.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | mean672 | 0.05 | 0.725 | 0.985 | 0.9725 | 491.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | mean672 | 0.005 | 0.1225 | 0.9425 | 0.9425 | 491.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | scan_multiscale | 0.05 | 0.5175 | 0.9475 | 0.89 | 124.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | scan_multiscale | 0.005 | 0.055 | 0.825 | 0.815 | 175.5 |
| 9bcd06795b05ba17 | local10 | pca_fixed | mosum24 | 0.05 | 0.4525 | 0.415 | 0.0625 | 176.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | mosum24 | 0.005 | 0.0375 | 0.045 | 0.005 | 133.5 |
| 9bcd06795b05ba17 | local10 | pca_fixed | mosum168 | 0.05 | 0.49 | 0.8225 | 0.705 | 155.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | mosum168 | 0.005 | 0.0725 | 0.505 | 0.475 | 155.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | ph_running | 0.05 | 0.5275 | 0.935 | 0.8925 | 142.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | ph_running | 0.005 | 0.0575 | 0.77 | 0.74 | 226.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | clipped_cusum | 0.05 | 0.5825 | 0.97 | 0.945 | 87.0 |
| 9bcd06795b05ba17 | local10 | pca_fixed | clipped_cusum | 0.005 | 0.09 | 0.9225 | 0.92 | 136.5 |
| 9bcd06795b05ba17 | mass60 | raw | cusum025 | 0.05 | 0.1625 | 1 | 0.9808333333333334 | 96.0 |
| 9bcd06795b05ba17 | mass60 | raw | cusum025 | 0.005 | 0.01 | 1 | 0.96125 | 138.0 |
| 9bcd06795b05ba17 | mass60 | raw | cusum050 | 0.05 | 0.19 | 1 | 0.8325 | 157.0 |
| 9bcd06795b05ba17 | mass60 | raw | cusum050 | 0.005 | 0.0075 | 1 | 0.6595833333333333 | 222.0 |
| 9bcd06795b05ba17 | mass60 | raw | ewma005 | 0.05 | 0.1575 | 1 | 0.7475 | 127.0 |
| 9bcd06795b05ba17 | mass60 | raw | ewma005 | 0.005 | 0.005 | 0.97 | 0.41166666666666674 | 195.0 |
| 9bcd06795b05ba17 | mass60 | raw | ewma020 | 0.05 | 0.22 | 0.955 | 0.31916666666666665 | 231.0 |
| 9bcd06795b05ba17 | mass60 | raw | ewma020 | 0.005 | 0.0225 | 0.3325 | 0.05999999999999999 | 261.0 |
| 9bcd06795b05ba17 | mass60 | raw | mean24 | 0.05 | 0.155 | 1 | 0.62375 | 154.0 |
| 9bcd06795b05ba17 | mass60 | raw | mean24 | 0.005 | 0.01 | 0.8475 | 0.24 | 225.5 |
| 9bcd06795b05ba17 | mass60 | raw | mean168 | 0.05 | 0.2 | 1 | 0.9720833333333334 | 106.0 |
| 9bcd06795b05ba17 | mass60 | raw | mean168 | 0.005 | 0.005 | 1 | 0.8854166666666667 | 133.0 |
| 9bcd06795b05ba17 | mass60 | raw | mean672 | 0.05 | 0.165 | 1 | 0.9966666666666666 | 491.0 |
| 9bcd06795b05ba17 | mass60 | raw | mean672 | 0.005 | 0.0175 | 1 | 0.9775 | 491.0 |
| 9bcd06795b05ba17 | mass60 | raw | scan_multiscale | 0.05 | 0.1475 | 1 | 0.9254166666666667 | 124.0 |
| 9bcd06795b05ba17 | mass60 | raw | scan_multiscale | 0.005 | 0.01 | 1 | 0.8225 | 166.0 |
| 9bcd06795b05ba17 | mass60 | raw | mosum24 | 0.05 | 0.175 | 0.4875 | 0.06791666666666667 | 51.0 |
| 9bcd06795b05ba17 | mass60 | raw | mosum24 | 0.005 | 0.015 | 0.0825 | 0.010416666666666664 | 92.0 |
| 9bcd06795b05ba17 | mass60 | raw | mosum168 | 0.05 | 0.2 | 1 | 0.78875 | 155.0 |
| 9bcd06795b05ba17 | mass60 | raw | mosum168 | 0.005 | 0.01 | 0.995 | 0.5120833333333333 | 155.0 |
| 9bcd06795b05ba17 | mass60 | raw | ph_running | 0.05 | 0.18 | 1 | 0.9391666666666666 | 130.0 |
| 9bcd06795b05ba17 | mass60 | raw | ph_running | 0.005 | 0.015 | 1 | 0.82375 | 210.0 |
| 9bcd06795b05ba17 | mass60 | raw | clipped_cusum | 0.05 | 0.16 | 1 | 0.9820833333333334 | 92.0 |
| 9bcd06795b05ba17 | mass60 | raw | clipped_cusum | 0.005 | 0.0075 | 1 | 0.96625 | 134.0 |
| 9bcd06795b05ba17 | mass60 | median | cusum025 | 0.05 | 0.05 | 0.96 | 0.40083333333333326 | 257.0 |
| 9bcd06795b05ba17 | mass60 | median | cusum025 | 0.005 | 0.005 | 0.7 | 0.16666666666666663 | 326.0 |
| 9bcd06795b05ba17 | mass60 | median | cusum050 | 0.05 | 0.08 | 0.705 | 0.15625 | 246.0 |
| 9bcd06795b05ba17 | mass60 | median | cusum050 | 0.005 | 0.0025 | 0.1725 | 0.028749999999999994 | 269.0 |
| 9bcd06795b05ba17 | mass60 | median | ewma005 | 0.05 | 0.06 | 0.7975 | 0.2033333333333333 | 253.5 |
| 9bcd06795b05ba17 | mass60 | median | ewma005 | 0.005 | 0.0025 | 0.19 | 0.0325 | 245.5 |
| 9bcd06795b05ba17 | mass60 | median | ewma020 | 0.05 | 0.105 | 0.535 | 0.09125 | 263.0 |
| 9bcd06795b05ba17 | mass60 | median | ewma020 | 0.005 | 0.0075 | 0.075 | 0.010416666666666664 | 301.0 |
| 9bcd06795b05ba17 | mass60 | median | mean24 | 0.05 | 0.065 | 0.6925 | 0.14708333333333334 | 241.0 |
| 9bcd06795b05ba17 | mass60 | median | mean24 | 0.005 | 0 | 0.155 | 0.024583333333333332 | 254.0 |
| 9bcd06795b05ba17 | mass60 | median | mean168 | 0.05 | 0.0325 | 0.995 | 0.57375 | 225.0 |
| 9bcd06795b05ba17 | mass60 | median | mean168 | 0.005 | 0.0025 | 0.83 | 0.23916666666666664 | 278.5 |
| 9bcd06795b05ba17 | mass60 | median | mean672 | 0.05 | 0 | 1 | 0.7408333333333332 | 491.0 |
| 9bcd06795b05ba17 | mass60 | median | mean672 | 0.005 | 0 | 0.975 | 0.4120833333333333 | 491.0 |
| 9bcd06795b05ba17 | mass60 | median | scan_multiscale | 0.05 | 0.07 | 0.9475 | 0.365 | 311.0 |
| 9bcd06795b05ba17 | mass60 | median | scan_multiscale | 0.005 | 0 | 0.58 | 0.12333333333333332 | 379.5 |
| 9bcd06795b05ba17 | mass60 | median | mosum24 | 0.05 | 0.185 | 0.425 | 0.04791666666666666 | 224.0 |
| 9bcd06795b05ba17 | mass60 | median | mosum24 | 0.005 | 0.0175 | 0.05 | 0.0045833333333333325 | 319.0 |
| 9bcd06795b05ba17 | mass60 | median | mosum168 | 0.05 | 0.125 | 0.7775 | 0.205 | 172.0 |
| 9bcd06795b05ba17 | mass60 | median | mosum168 | 0.005 | 0.01 | 0.215 | 0.03583333333333333 | 169.0 |
| 9bcd06795b05ba17 | mass60 | median | ph_running | 0.05 | 0.0025 | 0.9675 | 0.3833333333333333 | 282.5 |
| 9bcd06795b05ba17 | mass60 | median | ph_running | 0.005 | 0 | 0.55 | 0.1225 | 378.5 |
| 9bcd06795b05ba17 | mass60 | median | clipped_cusum | 0.05 | 0.06 | 0.945 | 0.39291666666666664 | 255.0 |
| 9bcd06795b05ba17 | mass60 | median | clipped_cusum | 0.005 | 0.005 | 0.705 | 0.16875 | 313.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | cusum025 | 0.05 | 0.04 | 0.965 | 0.4154166666666667 | 259.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | cusum025 | 0.005 | 0.005 | 0.7175 | 0.17708333333333337 | 323.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | cusum050 | 0.05 | 0.075 | 0.6975 | 0.16083333333333333 | 250.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | cusum050 | 0.005 | 0.0025 | 0.1975 | 0.0325 | 308.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | ewma005 | 0.05 | 0.055 | 0.8125 | 0.2175 | 259.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | ewma005 | 0.005 | 0.0025 | 0.205 | 0.03458333333333333 | 257.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | ewma020 | 0.05 | 0.1 | 0.5475 | 0.09625 | 274.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | ewma020 | 0.005 | 0.0025 | 0.085 | 0.0125 | 325.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | mean24 | 0.05 | 0.065 | 0.7225 | 0.1575 | 250.5 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | mean24 | 0.005 | 0.0025 | 0.1775 | 0.028333333333333332 | 269.5 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | mean168 | 0.05 | 0.03 | 0.995 | 0.5875 | 221.5 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | mean168 | 0.005 | 0.0025 | 0.855 | 0.2520833333333333 | 284.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | mean672 | 0.05 | 0 | 1 | 0.75125 | 491.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | mean672 | 0.005 | 0 | 0.9825 | 0.43125 | 491.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | scan_multiscale | 0.05 | 0.0675 | 0.965 | 0.3904166666666667 | 306.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | scan_multiscale | 0.005 | 0.0025 | 0.625 | 0.1408333333333333 | 361.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | mosum24 | 0.05 | 0.185 | 0.4175 | 0.0475 | 228.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | mosum24 | 0.005 | 0.0175 | 0.06 | 0.005416666666666666 | 319.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | mosum168 | 0.05 | 0.135 | 0.8 | 0.21041666666666664 | 172.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | mosum168 | 0.005 | 0.015 | 0.2475 | 0.04166666666666666 | 168.5 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | ph_running | 0.05 | 0.0025 | 0.9675 | 0.3825 | 281.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | ph_running | 0.005 | 0 | 0.55 | 0.12 | 385.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | clipped_cusum | 0.05 | 0.0475 | 0.96 | 0.41541666666666666 | 258.0 |
| 9bcd06795b05ba17 | mass60 | leave_one_out | clipped_cusum | 0.005 | 0.005 | 0.6975 | 0.17541666666666664 | 317.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | cusum025 | 0.05 | 0.33 | 1 | 0.9233333333333335 | 95.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | cusum025 | 0.005 | 0.1 | 1 | 0.8820833333333333 | 139.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | cusum050 | 0.05 | 0.27 | 1 | 0.7616666666666667 | 145.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | cusum050 | 0.005 | 0.04 | 0.9975 | 0.6120833333333333 | 196.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | ewma005 | 0.05 | 0.23 | 1 | 0.7016666666666667 | 124.5 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | ewma005 | 0.005 | 0.0325 | 0.955 | 0.3691666666666667 | 193.5 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | ewma020 | 0.05 | 0.2325 | 0.955 | 0.3225 | 233.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | ewma020 | 0.005 | 0.02 | 0.2925 | 0.05208333333333332 | 256.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | mean24 | 0.05 | 0.2375 | 1 | 0.5908333333333333 | 155.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | mean24 | 0.005 | 0.0175 | 0.805 | 0.21999999999999997 | 227.5 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | mean168 | 0.05 | 0.435 | 1 | 0.9241666666666667 | 108.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | mean168 | 0.005 | 0.1175 | 1 | 0.8304166666666666 | 134.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | mean672 | 0.05 | 0.54 | 1 | 0.9566666666666667 | 491.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | mean672 | 0.005 | 0.2 | 1 | 0.91375 | 491.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | scan_multiscale | 0.05 | 0.3325 | 1 | 0.8754166666666667 | 126.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | scan_multiscale | 0.005 | 0.065 | 1 | 0.7758333333333334 | 167.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | mosum24 | 0.05 | 0.1925 | 0.4675 | 0.06416666666666666 | 80.5 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | mosum24 | 0.005 | 0.0175 | 0.085 | 0.010833333333333332 | 56.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | mosum168 | 0.05 | 0.2825 | 1 | 0.70875 | 155.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | mosum168 | 0.005 | 0.0375 | 0.9825 | 0.45875 | 155.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | ph_running | 0.05 | 0.375 | 1 | 0.8870833333333334 | 139.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | ph_running | 0.005 | 0.115 | 1 | 0.7391666666666665 | 218.5 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | clipped_cusum | 0.05 | 0.355 | 1 | 0.925 | 92.0 |
| 9bcd06795b05ba17 | mass60 | pca_fixed | clipped_cusum | 0.005 | 0.1025 | 1 | 0.88625 | 134.0 |
| 9bcd06795b05ba17 | mass100 | raw | cusum025 | 0.05 | 0 | 1 | 0.97625 | 91.0 |
| 9bcd06795b05ba17 | mass100 | raw | cusum025 | 0.005 | 0 | 1 | 0.96125 | 134.0 |
| 9bcd06795b05ba17 | mass100 | raw | cusum050 | 0.05 | 0 | 1 | 0.81875 | 152.0 |
| 9bcd06795b05ba17 | mass100 | raw | cusum050 | 0.005 | 0 | 1 | 0.6555 | 217.0 |
| 9bcd06795b05ba17 | mass100 | raw | ewma005 | 0.05 | 0 | 1 | 0.7390000000000001 | 124.0 |
| 9bcd06795b05ba17 | mass100 | raw | ewma005 | 0.005 | 0 | 1 | 0.431 | 206.5 |
| 9bcd06795b05ba17 | mass100 | raw | ewma020 | 0.05 | 0 | 0.9925 | 0.318 | 232.0 |
| 9bcd06795b05ba17 | mass100 | raw | ewma020 | 0.005 | 0 | 0.4825 | 0.06175 | 259.0 |
| 9bcd06795b05ba17 | mass100 | raw | mean24 | 0.05 | 0 | 1 | 0.6219999999999999 | 152.0 |
| 9bcd06795b05ba17 | mass100 | raw | mean24 | 0.005 | 0 | 0.9625 | 0.25275 | 236.0 |
| 9bcd06795b05ba17 | mass100 | raw | mean168 | 0.05 | 0 | 1 | 0.9715 | 105.0 |
| 9bcd06795b05ba17 | mass100 | raw | mean168 | 0.005 | 0 | 1 | 0.8845000000000002 | 131.0 |
| 9bcd06795b05ba17 | mass100 | raw | mean672 | 0.05 | 0 | 1 | 0.998 | 491.0 |
| 9bcd06795b05ba17 | mass100 | raw | mean672 | 0.005 | 0 | 1 | 0.9752500000000001 | 491.0 |
| 9bcd06795b05ba17 | mass100 | raw | scan_multiscale | 0.05 | 0 | 1 | 0.9215000000000001 | 120.0 |
| 9bcd06795b05ba17 | mass100 | raw | scan_multiscale | 0.005 | 0 | 1 | 0.82625 | 163.0 |
| 9bcd06795b05ba17 | mass100 | raw | mosum24 | 0.05 | 0 | 0.6 | 0.07975 | 37.0 |
| 9bcd06795b05ba17 | mass100 | raw | mosum24 | 0.005 | 0 | 0.1 | 0.01 | 26.5 |
| 9bcd06795b05ba17 | mass100 | raw | mosum168 | 0.05 | 0 | 1 | 0.789 | 155.0 |
| 9bcd06795b05ba17 | mass100 | raw | mosum168 | 0.005 | 0 | 1 | 0.5307499999999999 | 155.0 |
| 9bcd06795b05ba17 | mass100 | raw | ph_running | 0.05 | 0 | 1 | 0.9377500000000001 | 130.0 |
| 9bcd06795b05ba17 | mass100 | raw | ph_running | 0.005 | 0 | 1 | 0.81 | 208.0 |
| 9bcd06795b05ba17 | mass100 | raw | clipped_cusum | 0.05 | 0 | 1 | 0.9797500000000001 | 87.0 |
| 9bcd06795b05ba17 | mass100 | raw | clipped_cusum | 0.005 | 0 | 1 | 0.96575 | 129.0 |
| 9bcd06795b05ba17 | mass100 | median | cusum025 | 0.05 | 0 | 0.4625 | 0.04574999999999999 | 267.0 |
| 9bcd06795b05ba17 | mass100 | median | cusum025 | 0.005 | 0 | 0.0325 | 0.0025 | 439.0 |
| 9bcd06795b05ba17 | mass100 | median | cusum050 | 0.05 | 0 | 0.4175 | 0.04125 | 263.0 |
| 9bcd06795b05ba17 | mass100 | median | cusum050 | 0.005 | 0 | 0.045 | 0.0035000000000000005 | 307.0 |
| 9bcd06795b05ba17 | mass100 | median | ewma005 | 0.05 | 0 | 0.3875 | 0.0395 | 253.0 |
| 9bcd06795b05ba17 | mass100 | median | ewma005 | 0.005 | 0 | 0.04 | 0.0032500000000000003 | 378.0 |
| 9bcd06795b05ba17 | mass100 | median | ewma020 | 0.05 | 0 | 0.39 | 0.0385 | 279.0 |
| 9bcd06795b05ba17 | mass100 | median | ewma020 | 0.005 | 0 | 0.0575 | 0.004750000000000001 | 226.0 |
| 9bcd06795b05ba17 | mass100 | median | mean24 | 0.05 | 0 | 0.3775 | 0.03725 | 290.0 |
| 9bcd06795b05ba17 | mass100 | median | mean24 | 0.005 | 0 | 0.05 | 0.00375 | 279.0 |
| 9bcd06795b05ba17 | mass100 | median | mean168 | 0.05 | 0 | 0.4325 | 0.04875 | 265.0 |
| 9bcd06795b05ba17 | mass100 | median | mean168 | 0.005 | 0 | 0.0475 | 0.004750000000000001 | 173.0 |
| 9bcd06795b05ba17 | mass100 | median | mean672 | 0.05 | 0 | 0.3725 | 0.04275 | 491.0 |
| 9bcd06795b05ba17 | mass100 | median | mean672 | 0.005 | 0 | 0.04 | 0.004 | 491.0 |
| 9bcd06795b05ba17 | mass100 | median | scan_multiscale | 0.05 | 0 | 0.3925 | 0.03975 | 283.0 |
| 9bcd06795b05ba17 | mass100 | median | scan_multiscale | 0.005 | 0 | 0.045 | 0.0035000000000000005 | 292.5 |
| 9bcd06795b05ba17 | mass100 | median | mosum24 | 0.05 | 0 | 0.4025 | 0.04050000000000001 | 300.0 |
| 9bcd06795b05ba17 | mass100 | median | mosum24 | 0.005 | 0 | 0.05 | 0.00475 | 326.0 |
| 9bcd06795b05ba17 | mass100 | median | mosum168 | 0.05 | 0 | 0.3975 | 0.049 | 338.0 |
| 9bcd06795b05ba17 | mass100 | median | mosum168 | 0.005 | 0 | 0.0725 | 0.0075 | 377.0 |
| 9bcd06795b05ba17 | mass100 | median | ph_running | 0.05 | 0 | 0.435 | 0.0525 | 346.0 |
| 9bcd06795b05ba17 | mass100 | median | ph_running | 0.005 | 0 | 0.055 | 0.00575 | 484.0 |
| 9bcd06795b05ba17 | mass100 | median | clipped_cusum | 0.05 | 0 | 0.4325 | 0.044 | 269.0 |
| 9bcd06795b05ba17 | mass100 | median | clipped_cusum | 0.005 | 0 | 0.0475 | 0.00375 | 296.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | cusum025 | 0.05 | 0 | 0.465 | 0.04575 | 277.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | cusum025 | 0.005 | 0 | 0.04 | 0.0034999999999999996 | 427.5 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | cusum050 | 0.05 | 0 | 0.4025 | 0.04 | 262.5 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | cusum050 | 0.005 | 0 | 0.055 | 0.004 | 331.5 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | ewma005 | 0.05 | 0 | 0.405 | 0.040999999999999995 | 252.5 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | ewma005 | 0.005 | 0 | 0.035 | 0.0030000000000000005 | 294.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | ewma020 | 0.05 | 0 | 0.3925 | 0.0395 | 273.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | ewma020 | 0.005 | 0 | 0.055 | 0.00425 | 223.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | mean24 | 0.05 | 0 | 0.365 | 0.035250000000000004 | 267.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | mean24 | 0.005 | 0 | 0.06 | 0.00425 | 279.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | mean168 | 0.05 | 0 | 0.4425 | 0.049 | 258.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | mean168 | 0.005 | 0 | 0.0475 | 0.0045000000000000005 | 148.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | mean672 | 0.05 | 0 | 0.39 | 0.045 | 491.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | mean672 | 0.005 | 0 | 0.0425 | 0.00425 | 491.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | scan_multiscale | 0.05 | 0 | 0.3925 | 0.0385 | 276.5 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | scan_multiscale | 0.005 | 0 | 0.055 | 0.00425 | 279.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | mosum24 | 0.05 | 0 | 0.4 | 0.04025 | 297.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | mosum24 | 0.005 | 0 | 0.06 | 0.00525 | 327.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | mosum168 | 0.05 | 0 | 0.3925 | 0.05075 | 338.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | mosum168 | 0.005 | 0 | 0.085 | 0.00875 | 342.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | ph_running | 0.05 | 0 | 0.435 | 0.05199999999999999 | 347.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | ph_running | 0.005 | 0 | 0.0525 | 0.0055000000000000005 | 475.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | clipped_cusum | 0.05 | 0 | 0.4475 | 0.04475 | 266.0 |
| 9bcd06795b05ba17 | mass100 | leave_one_out | clipped_cusum | 0.005 | 0 | 0.035 | 0.0032500000000000003 | 417.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | cusum025 | 0.05 | 0 | 1 | 0.9080000000000001 | 90.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | cusum025 | 0.005 | 0 | 1 | 0.8715 | 130.5 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | cusum050 | 0.05 | 0 | 1 | 0.7597499999999999 | 135.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | cusum050 | 0.005 | 0 | 1 | 0.617 | 187.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | ewma005 | 0.05 | 0 | 1 | 0.6992499999999998 | 122.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | ewma005 | 0.005 | 0 | 0.995 | 0.38299999999999995 | 192.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | ewma020 | 0.05 | 0 | 0.995 | 0.32675 | 219.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | ewma020 | 0.005 | 0 | 0.475 | 0.06074999999999999 | 271.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | mean24 | 0.05 | 0 | 1 | 0.5875 | 145.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | mean24 | 0.005 | 0 | 0.9575 | 0.23925000000000002 | 217.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | mean168 | 0.05 | 0 | 1 | 0.91875 | 106.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | mean168 | 0.005 | 0 | 1 | 0.8197500000000001 | 132.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | mean672 | 0.05 | 0 | 1 | 0.95025 | 491.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | mean672 | 0.005 | 0 | 1 | 0.9092500000000001 | 491.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | scan_multiscale | 0.05 | 0 | 1 | 0.871 | 120.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | scan_multiscale | 0.005 | 0 | 1 | 0.77375 | 162.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | mosum24 | 0.05 | 0 | 0.5725 | 0.07675 | 34.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | mosum24 | 0.005 | 0 | 0.1275 | 0.01275 | 24.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | mosum168 | 0.05 | 0 | 1 | 0.721 | 155.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | mosum168 | 0.005 | 0 | 0.9975 | 0.48224999999999996 | 155.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | ph_running | 0.05 | 0 | 1 | 0.8615 | 134.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | ph_running | 0.005 | 0 | 1 | 0.7182499999999998 | 214.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | clipped_cusum | 0.05 | 0 | 1 | 0.9095 | 87.0 |
| 9bcd06795b05ba17 | mass100 | pca_fixed | clipped_cusum | 0.005 | 0 | 1 | 0.8807500000000001 | 127.0 |
| 9bcd06795b05ba17 | null | raw | cusum025 | 0.05 | 0.5025 | 0.4045 |  |  |
| 9bcd06795b05ba17 | null | raw | cusum025 | 0.005 | 0.0545 | 0.0545 |  |  |
| 9bcd06795b05ba17 | null | raw | cusum050 | 0.05 | 0.492 | 0.4 |  |  |
| 9bcd06795b05ba17 | null | raw | cusum050 | 0.005 | 0.0515 | 0.05 |  |  |
| 9bcd06795b05ba17 | null | raw | ewma005 | 0.05 | 0.4715 | 0.3775 |  |  |
| 9bcd06795b05ba17 | null | raw | ewma005 | 0.005 | 0.048 | 0.048 |  |  |
| 9bcd06795b05ba17 | null | raw | ewma020 | 0.05 | 0.503 | 0.405 |  |  |
| 9bcd06795b05ba17 | null | raw | ewma020 | 0.005 | 0.071 | 0.0705 |  |  |
| 9bcd06795b05ba17 | null | raw | mean24 | 0.05 | 0.4675 | 0.383 |  |  |
| 9bcd06795b05ba17 | null | raw | mean24 | 0.005 | 0.048 | 0.0455 |  |  |
| 9bcd06795b05ba17 | null | raw | mean168 | 0.05 | 0.5265 | 0.4095 |  |  |
| 9bcd06795b05ba17 | null | raw | mean168 | 0.005 | 0.051 | 0.05 |  |  |
| 9bcd06795b05ba17 | null | raw | mean672 | 0.05 | 0.4805 | 0.379 |  |  |
| 9bcd06795b05ba17 | null | raw | mean672 | 0.005 | 0.0475 | 0.0465 |  |  |
| 9bcd06795b05ba17 | null | raw | scan_multiscale | 0.05 | 0.476 | 0.391 |  |  |
| 9bcd06795b05ba17 | null | raw | scan_multiscale | 0.005 | 0.0465 | 0.044 |  |  |
| 9bcd06795b05ba17 | null | raw | mosum24 | 0.05 | 0.4945 | 0.3925 |  |  |
| 9bcd06795b05ba17 | null | raw | mosum24 | 0.005 | 0.048 | 0.0475 |  |  |
| 9bcd06795b05ba17 | null | raw | mosum168 | 0.05 | 0.498 | 0.3985 |  |  |
| 9bcd06795b05ba17 | null | raw | mosum168 | 0.005 | 0.041 | 0.0405 |  |  |
| 9bcd06795b05ba17 | null | raw | ph_running | 0.05 | 0.5185 | 0.411 |  |  |
| 9bcd06795b05ba17 | null | raw | ph_running | 0.005 | 0.038 | 0.038 |  |  |
| 9bcd06795b05ba17 | null | raw | clipped_cusum | 0.05 | 0.4935 | 0.398 |  |  |
| 9bcd06795b05ba17 | null | raw | clipped_cusum | 0.005 | 0.054 | 0.0535 |  |  |
| 9bcd06795b05ba17 | null | median | cusum025 | 0.05 | 0.489 | 0.4005 |  |  |
| 9bcd06795b05ba17 | null | median | cusum025 | 0.005 | 0.053 | 0.0515 |  |  |
| 9bcd06795b05ba17 | null | median | cusum050 | 0.05 | 0.503 | 0.401 |  |  |
| 9bcd06795b05ba17 | null | median | cusum050 | 0.005 | 0.0445 | 0.044 |  |  |
| 9bcd06795b05ba17 | null | median | ewma005 | 0.05 | 0.489 | 0.3965 |  |  |
| 9bcd06795b05ba17 | null | median | ewma005 | 0.005 | 0.052 | 0.052 |  |  |
| 9bcd06795b05ba17 | null | median | ewma020 | 0.05 | 0.5065 | 0.413 |  |  |
| 9bcd06795b05ba17 | null | median | ewma020 | 0.005 | 0.058 | 0.056 |  |  |
| 9bcd06795b05ba17 | null | median | mean24 | 0.05 | 0.464 | 0.3855 |  |  |
| 9bcd06795b05ba17 | null | median | mean24 | 0.005 | 0.0455 | 0.0455 |  |  |
| 9bcd06795b05ba17 | null | median | mean168 | 0.05 | 0.5195 | 0.4195 |  |  |
| 9bcd06795b05ba17 | null | median | mean168 | 0.005 | 0.0575 | 0.057 |  |  |
| 9bcd06795b05ba17 | null | median | mean672 | 0.05 | 0.484 | 0.4125 |  |  |
| 9bcd06795b05ba17 | null | median | mean672 | 0.005 | 0.0505 | 0.0505 |  |  |
| 9bcd06795b05ba17 | null | median | scan_multiscale | 0.05 | 0.468 | 0.388 |  |  |
| 9bcd06795b05ba17 | null | median | scan_multiscale | 0.005 | 0.0435 | 0.0435 |  |  |
| 9bcd06795b05ba17 | null | median | mosum24 | 0.05 | 0.5 | 0.4025 |  |  |
| 9bcd06795b05ba17 | null | median | mosum24 | 0.005 | 0.046 | 0.044 |  |  |
| 9bcd06795b05ba17 | null | median | mosum168 | 0.05 | 0.5065 | 0.407 |  |  |
| 9bcd06795b05ba17 | null | median | mosum168 | 0.005 | 0.053 | 0.053 |  |  |
| 9bcd06795b05ba17 | null | median | ph_running | 0.05 | 0.516 | 0.4215 |  |  |
| 9bcd06795b05ba17 | null | median | ph_running | 0.005 | 0.046 | 0.0445 |  |  |
| 9bcd06795b05ba17 | null | median | clipped_cusum | 0.05 | 0.4855 | 0.405 |  |  |
| 9bcd06795b05ba17 | null | median | clipped_cusum | 0.005 | 0.0565 | 0.055 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | cusum025 | 0.05 | 0.5015 | 0.4115 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | cusum025 | 0.005 | 0.0565 | 0.0545 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | cusum050 | 0.05 | 0.508 | 0.4075 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | cusum050 | 0.005 | 0.0485 | 0.0485 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | ewma005 | 0.05 | 0.492 | 0.3965 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | ewma005 | 0.005 | 0.0475 | 0.0475 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | ewma020 | 0.05 | 0.5075 | 0.4095 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | ewma020 | 0.005 | 0.063 | 0.0605 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | mean24 | 0.05 | 0.4775 | 0.3905 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | mean24 | 0.005 | 0.052 | 0.0505 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | mean168 | 0.05 | 0.5215 | 0.424 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | mean168 | 0.005 | 0.058 | 0.0565 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | mean672 | 0.05 | 0.4855 | 0.4135 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | mean672 | 0.005 | 0.0545 | 0.0545 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | scan_multiscale | 0.05 | 0.4825 | 0.3935 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | scan_multiscale | 0.005 | 0.048 | 0.0475 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | mosum24 | 0.05 | 0.489 | 0.392 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | mosum24 | 0.005 | 0.0535 | 0.0515 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | mosum168 | 0.05 | 0.518 | 0.412 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | mosum168 | 0.005 | 0.057 | 0.057 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | ph_running | 0.05 | 0.5055 | 0.414 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | ph_running | 0.005 | 0.0425 | 0.042 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | clipped_cusum | 0.05 | 0.4945 | 0.4135 |  |  |
| 9bcd06795b05ba17 | null | leave_one_out | clipped_cusum | 0.005 | 0.054 | 0.0525 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | cusum025 | 0.05 | 0.486 | 0.3905 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | cusum025 | 0.005 | 0.058 | 0.056 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | cusum050 | 0.05 | 0.482 | 0.3875 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | cusum050 | 0.005 | 0.0565 | 0.0535 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | ewma005 | 0.05 | 0.459 | 0.367 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | ewma005 | 0.005 | 0.047 | 0.0465 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | ewma020 | 0.05 | 0.5055 | 0.409 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | ewma020 | 0.005 | 0.057 | 0.056 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | mean24 | 0.05 | 0.4715 | 0.383 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | mean24 | 0.005 | 0.0535 | 0.051 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | mean168 | 0.05 | 0.5315 | 0.4125 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | mean168 | 0.005 | 0.054 | 0.0525 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | mean672 | 0.05 | 0.4985 | 0.3865 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | mean672 | 0.005 | 0.042 | 0.0415 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | scan_multiscale | 0.05 | 0.4755 | 0.3895 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | scan_multiscale | 0.005 | 0.051 | 0.048 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | mosum24 | 0.05 | 0.461 | 0.3745 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | mosum24 | 0.005 | 0.0525 | 0.0515 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | mosum168 | 0.05 | 0.484 | 0.3805 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | mosum168 | 0.005 | 0.0465 | 0.045 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | ph_running | 0.05 | 0.505 | 0.4035 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | ph_running | 0.005 | 0.0495 | 0.048 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | clipped_cusum | 0.05 | 0.4925 | 0.3935 |  |  |
| 9bcd06795b05ba17 | null | pca_fixed | clipped_cusum | 0.005 | 0.06 | 0.058 |  |  |
| 9bcd06795b05ba17 | common_event | raw | cusum025 | 0.05 | 0 | 1 | 0.8860000000000001 | 31.0 |
| 9bcd06795b05ba17 | common_event | raw | cusum025 | 0.005 | 0 | 1 | 0.74925 | 41.0 |
| 9bcd06795b05ba17 | common_event | raw | cusum050 | 0.05 | 0 | 1 | 0.8415 | 31.0 |
| 9bcd06795b05ba17 | common_event | raw | cusum050 | 0.005 | 0 | 1 | 0.7177500000000001 | 38.0 |
| 9bcd06795b05ba17 | common_event | raw | ewma005 | 0.05 | 0 | 1 | 0.736 | 29.0 |
| 9bcd06795b05ba17 | common_event | raw | ewma005 | 0.005 | 0 | 1 | 0.5399999999999999 | 36.5 |
| 9bcd06795b05ba17 | common_event | raw | ewma020 | 0.05 | 0 | 0.995 | 0.33074999999999993 | 37.0 |
| 9bcd06795b05ba17 | common_event | raw | ewma020 | 0.005 | 0 | 0.6575 | 0.09449999999999999 | 42.0 |
| 9bcd06795b05ba17 | common_event | raw | mean24 | 0.05 | 0 | 1 | 0.672 | 23.0 |
| 9bcd06795b05ba17 | common_event | raw | mean24 | 0.005 | 0 | 1 | 0.447 | 30.0 |
| 9bcd06795b05ba17 | common_event | raw | mean168 | 0.05 | 0 | 1 | 0.8605000000000002 | 50.0 |
| 9bcd06795b05ba17 | common_event | raw | mean168 | 0.005 | 0 | 1 | 0.68125 | 60.0 |
| 9bcd06795b05ba17 | common_event | raw | mean672 | 0.05 | 0 | 1 | 0.5265000000000001 | 491.0 |
| 9bcd06795b05ba17 | common_event | raw | mean672 | 0.005 | 0 | 0.895 | 0.20725000000000002 | 491.0 |
| 9bcd06795b05ba17 | common_event | raw | scan_multiscale | 0.05 | 0 | 1 | 0.82225 | 27.0 |
| 9bcd06795b05ba17 | common_event | raw | scan_multiscale | 0.005 | 0 | 1 | 0.6869999999999998 | 46.0 |
| 9bcd06795b05ba17 | common_event | raw | mosum24 | 0.05 | 0 | 0.99 | 0.2905 | 20.0 |
| 9bcd06795b05ba17 | common_event | raw | mosum24 | 0.005 | 0 | 0.7 | 0.10650000000000003 | 22.0 |
| 9bcd06795b05ba17 | common_event | raw | mosum168 | 0.05 | 0 | 1 | 0.61225 | 155.0 |
| 9bcd06795b05ba17 | common_event | raw | mosum168 | 0.005 | 0 | 0.9925 | 0.32125 | 155.0 |
| 9bcd06795b05ba17 | common_event | raw | ph_running | 0.05 | 0 | 1 | 0.72125 | 47.0 |
| 9bcd06795b05ba17 | common_event | raw | ph_running | 0.005 | 0 | 0.995 | 0.35725 | 60.0 |
| 9bcd06795b05ba17 | common_event | raw | clipped_cusum | 0.05 | 0 | 1 | 0.8985000000000001 | 30.0 |
| 9bcd06795b05ba17 | common_event | raw | clipped_cusum | 0.005 | 0 | 1 | 0.777 | 40.0 |
| 9bcd06795b05ba17 | common_event | median | cusum025 | 0.05 | 0 | 0.4075 | 0.03625 | 269.0 |
| 9bcd06795b05ba17 | common_event | median | cusum025 | 0.005 | 0 | 0.05 | 0.004750000000000001 | 192.0 |
| 9bcd06795b05ba17 | common_event | median | cusum050 | 0.05 | 0 | 0.425 | 0.03825 | 229.0 |
| 9bcd06795b05ba17 | common_event | median | cusum050 | 0.005 | 0 | 0.045 | 0.0030000000000000005 | 182.5 |
| 9bcd06795b05ba17 | common_event | median | ewma005 | 0.05 | 0 | 0.365 | 0.033249999999999995 | 258.0 |
| 9bcd06795b05ba17 | common_event | median | ewma005 | 0.005 | 0 | 0.055 | 0.004750000000000001 | 425.0 |
| 9bcd06795b05ba17 | common_event | median | ewma020 | 0.05 | 0 | 0.3575 | 0.035250000000000004 | 280.0 |
| 9bcd06795b05ba17 | common_event | median | ewma020 | 0.005 | 0 | 0.0825 | 0.006750000000000001 | 231.0 |
| 9bcd06795b05ba17 | common_event | median | mean24 | 0.05 | 0 | 0.37 | 0.03375 | 233.0 |
| 9bcd06795b05ba17 | common_event | median | mean24 | 0.005 | 0 | 0.0525 | 0.0030000000000000005 | 148.0 |
| 9bcd06795b05ba17 | common_event | median | mean168 | 0.05 | 0 | 0.4075 | 0.0475 | 279.0 |
| 9bcd06795b05ba17 | common_event | median | mean168 | 0.005 | 0 | 0.0675 | 0.006750000000000001 | 220.0 |
| 9bcd06795b05ba17 | common_event | median | mean672 | 0.05 | 0 | 0.405 | 0.047 | 491.0 |
| 9bcd06795b05ba17 | common_event | median | mean672 | 0.005 | 0 | 0.045 | 0.0045000000000000005 | 491.0 |
| 9bcd06795b05ba17 | common_event | median | scan_multiscale | 0.05 | 0 | 0.3775 | 0.035 | 232.0 |
| 9bcd06795b05ba17 | common_event | median | scan_multiscale | 0.005 | 0 | 0.0475 | 0.0027500000000000003 | 159.0 |
| 9bcd06795b05ba17 | common_event | median | mosum24 | 0.05 | 0 | 0.3775 | 0.03375 | 269.0 |
| 9bcd06795b05ba17 | common_event | median | mosum24 | 0.005 | 0 | 0.0425 | 0.0027500000000000003 | 300.0 |
| 9bcd06795b05ba17 | common_event | median | mosum168 | 0.05 | 0 | 0.4025 | 0.052000000000000005 | 343.0 |
| 9bcd06795b05ba17 | common_event | median | mosum168 | 0.005 | 0 | 0.04 | 0.00425 | 347.0 |
| 9bcd06795b05ba17 | common_event | median | ph_running | 0.05 | 0 | 0.46 | 0.0575 | 374.0 |
| 9bcd06795b05ba17 | common_event | median | ph_running | 0.005 | 0 | 0.055 | 0.0055000000000000005 | 450.0 |
| 9bcd06795b05ba17 | common_event | median | clipped_cusum | 0.05 | 0 | 0.415 | 0.0365 | 289.0 |
| 9bcd06795b05ba17 | common_event | median | clipped_cusum | 0.005 | 0 | 0.0475 | 0.0045000000000000005 | 181.5 |
| 9bcd06795b05ba17 | common_event | leave_one_out | cusum025 | 0.05 | 0 | 0.415 | 0.038000000000000006 | 268.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | cusum025 | 0.005 | 0 | 0.0525 | 0.004750000000000001 | 192.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | cusum050 | 0.05 | 0 | 0.41 | 0.037250000000000005 | 223.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | cusum050 | 0.005 | 0 | 0.0525 | 0.00375 | 161.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | ewma005 | 0.05 | 0 | 0.39 | 0.03625 | 265.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | ewma005 | 0.005 | 0 | 0.0525 | 0.0045000000000000005 | 324.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | ewma020 | 0.05 | 0 | 0.3775 | 0.036750000000000005 | 289.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | ewma020 | 0.005 | 0 | 0.0775 | 0.00575 | 222.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | mean24 | 0.05 | 0 | 0.3825 | 0.036 | 253.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | mean24 | 0.005 | 0 | 0.05 | 0.0032500000000000003 | 159.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | mean168 | 0.05 | 0 | 0.4175 | 0.04925000000000001 | 271.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | mean168 | 0.005 | 0 | 0.0725 | 0.007250000000000001 | 222.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | mean672 | 0.05 | 0 | 0.4175 | 0.04875 | 491.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | mean672 | 0.005 | 0 | 0.055 | 0.0055000000000000005 | 492.5 |
| 9bcd06795b05ba17 | common_event | leave_one_out | scan_multiscale | 0.05 | 0 | 0.3975 | 0.03725 | 236.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | scan_multiscale | 0.005 | 0 | 0.0475 | 0.0027500000000000003 | 203.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | mosum24 | 0.05 | 0 | 0.385 | 0.0345 | 268.5 |
| 9bcd06795b05ba17 | common_event | leave_one_out | mosum24 | 0.005 | 0 | 0.05 | 0.0035000000000000005 | 340.5 |
| 9bcd06795b05ba17 | common_event | leave_one_out | mosum168 | 0.05 | 0 | 0.405 | 0.05225 | 340.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | mosum168 | 0.005 | 0 | 0.0375 | 0.00425 | 345.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | ph_running | 0.05 | 0 | 0.43 | 0.0535 | 369.5 |
| 9bcd06795b05ba17 | common_event | leave_one_out | ph_running | 0.005 | 0 | 0.0525 | 0.00525 | 470.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | clipped_cusum | 0.05 | 0 | 0.4075 | 0.03725 | 289.0 |
| 9bcd06795b05ba17 | common_event | leave_one_out | clipped_cusum | 0.005 | 0 | 0.055 | 0.00475 | 195.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | cusum025 | 0.05 | 0 | 1 | 0.8260000000000001 | 31.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | cusum025 | 0.005 | 0 | 1 | 0.6922499999999999 | 41.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | cusum050 | 0.05 | 0 | 1 | 0.76875 | 29.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | cusum050 | 0.005 | 0 | 1 | 0.6585000000000001 | 37.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | ewma005 | 0.05 | 0 | 1 | 0.6972499999999999 | 28.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | ewma005 | 0.005 | 0 | 0.9975 | 0.49449999999999994 | 36.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | ewma020 | 0.05 | 0 | 0.9925 | 0.335 | 34.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | ewma020 | 0.005 | 0 | 0.6875 | 0.10000000000000002 | 39.5 |
| 9bcd06795b05ba17 | common_event | pca_fixed | mean24 | 0.05 | 0 | 1 | 0.64 | 23.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | mean24 | 0.005 | 0 | 1 | 0.4125 | 28.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | mean168 | 0.05 | 0 | 1 | 0.7997500000000001 | 50.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | mean168 | 0.005 | 0 | 1 | 0.62475 | 60.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | mean672 | 0.05 | 0 | 0.9975 | 0.49825 | 491.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | mean672 | 0.005 | 0 | 0.9 | 0.19825000000000004 | 491.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | scan_multiscale | 0.05 | 0 | 1 | 0.7755000000000001 | 27.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | scan_multiscale | 0.005 | 0 | 1 | 0.6375000000000001 | 45.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | mosum24 | 0.05 | 0 | 0.9725 | 0.26775000000000004 | 20.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | mosum24 | 0.005 | 0 | 0.685 | 0.10250000000000002 | 21.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | mosum168 | 0.05 | 0 | 1 | 0.555 | 155.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | mosum168 | 0.005 | 0 | 0.985 | 0.3055 | 155.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | ph_running | 0.05 | 0 | 1 | 0.65125 | 48.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | ph_running | 0.005 | 0 | 0.99 | 0.30375 | 59.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | clipped_cusum | 0.05 | 0 | 1 | 0.8390000000000001 | 30.0 |
| 9bcd06795b05ba17 | common_event | pca_fixed | clipped_cusum | 0.005 | 0 | 1 | 0.7130000000000001 | 39.0 |
| 5d8d1a9efe536431 | mass100 | raw | cusum025 | 0.0166667 | 0 | 1 | 0.82875 | 280.0 |
| 5d8d1a9efe536431 | mass100 | raw | cusum025 | 0.00166667 | 0 | 0.9975 | 0.5599166666666666 | 361.0 |
| 5d8d1a9efe536431 | mass100 | raw | cusum050 | 0.0166667 | 0 | 0.8325 | 0.40425 | 303.0 |
| 5d8d1a9efe536431 | mass100 | raw | cusum050 | 0.00166667 | 0 | 0.565 | 0.19041666666666665 | 362.0 |
| 5d8d1a9efe536431 | mass100 | raw | ewma005 | 0.0166667 | 0 | 0.5575 | 0.12766666666666668 | 248.0 |
| 5d8d1a9efe536431 | mass100 | raw | ewma005 | 0.00166667 | 0 | 0.1125 | 0.008166666666666666 | 269.5 |
| 5d8d1a9efe536431 | mass100 | raw | ewma020 | 0.0166667 | 0 | 0.3875 | 0.055 | 223.5 |
| 5d8d1a9efe536431 | mass100 | raw | ewma020 | 0.00166667 | 0 | 0.055 | 0.0030833333333333333 | 222.0 |
| 5d8d1a9efe536431 | mass100 | raw | mean24 | 0.0166667 | 0 | 0.35 | 0.07533333333333334 | 225.0 |
| 5d8d1a9efe536431 | mass100 | raw | mean24 | 0.00166667 | 0 | 0.0675 | 0.004833333333333334 | 224.0 |
| 5d8d1a9efe536431 | mass100 | raw | mean168 | 0.0166667 | 0 | 1 | 0.58375 | 222.0 |
| 5d8d1a9efe536431 | mass100 | raw | mean168 | 0.00166667 | 0 | 0.84 | 0.2456666666666667 | 277.0 |
| 5d8d1a9efe536431 | mass100 | raw | mean672 | 0.0166667 | 0 | 1 | 0.905 | 491.0 |
| 5d8d1a9efe536431 | mass100 | raw | mean672 | 0.00166667 | 0 | 1 | 0.58775 | 491.0 |
| 5d8d1a9efe536431 | mass100 | raw | scan_multiscale | 0.0166667 | 0 | 0.9975 | 0.42841666666666667 | 330.0 |
| 5d8d1a9efe536431 | mass100 | raw | scan_multiscale | 0.00166667 | 0 | 0.855 | 0.15466666666666667 | 366.5 |
| 5d8d1a9efe536431 | mass100 | raw | mosum24 | 0.0166667 | 0 | 0.105 | 0.008416666666666666 | 224.0 |
| 5d8d1a9efe536431 | mass100 | raw | mosum24 | 0.00166667 | 0 | 0.005 | 0.0003333333333333333 | 225.0 |
| 5d8d1a9efe536431 | mass100 | raw | mosum168 | 0.0166667 | 0 | 0.705 | 0.184 | 157.0 |
| 5d8d1a9efe536431 | mass100 | raw | mosum168 | 0.00166667 | 0 | 0.3225 | 0.04683333333333334 | 162.0 |
| 5d8d1a9efe536431 | mass100 | raw | ph_running | 0.0166667 | 0 | 0.9325 | 0.5206666666666667 | 320.0 |
| 5d8d1a9efe536431 | mass100 | raw | ph_running | 0.00166667 | 0 | 0.83 | 0.2853333333333333 | 381.0 |
| 5d8d1a9efe536431 | mass100 | raw | clipped_cusum | 0.0166667 | 0 | 1 | 0.8454166666666666 | 275.0 |
| 5d8d1a9efe536431 | mass100 | raw | clipped_cusum | 0.00166667 | 0 | 0.9975 | 0.58225 | 357.0 |
| 5d8d1a9efe536431 | mass100 | median | cusum025 | 0.0166667 | 0 | 0.6025 | 0.03758333333333333 | 327.0 |
| 5d8d1a9efe536431 | mass100 | median | cusum025 | 0.00166667 | 0 | 0.1575 | 0.00625 | 387.0 |
| 5d8d1a9efe536431 | mass100 | median | cusum050 | 0.0166667 | 0 | 0.445 | 0.01833333333333333 | 287.5 |
| 5d8d1a9efe536431 | mass100 | median | cusum050 | 0.00166667 | 0 | 0.0775 | 0.002416666666666667 | 246.0 |
| 5d8d1a9efe536431 | mass100 | median | ewma005 | 0.0166667 | 0 | 0.4 | 0.013999999999999999 | 284.0 |
| 5d8d1a9efe536431 | mass100 | median | ewma005 | 0.00166667 | 0 | 0.0425 | 0.0011666666666666668 | 277.5 |
| 5d8d1a9efe536431 | mass100 | median | ewma020 | 0.0166667 | 0 | 0.3925 | 0.012083333333333335 | 265.0 |
| 5d8d1a9efe536431 | mass100 | median | ewma020 | 0.00166667 | 0 | 0.03 | 0.0009166666666666668 | 249.0 |
| 5d8d1a9efe536431 | mass100 | median | mean24 | 0.0166667 | 0 | 0.37 | 0.013000000000000001 | 297.5 |
| 5d8d1a9efe536431 | mass100 | median | mean24 | 0.00166667 | 0 | 0.0275 | 0.0008333333333333334 | 307.5 |
| 5d8d1a9efe536431 | mass100 | median | mean168 | 0.0166667 | 0 | 0.6075 | 0.03766666666666667 | 295.0 |
| 5d8d1a9efe536431 | mass100 | median | mean168 | 0.00166667 | 0 | 0.08 | 0.002833333333333333 | 297.5 |
| 5d8d1a9efe536431 | mass100 | median | mean672 | 0.0166667 | 0 | 0.75 | 0.063 | 491.0 |
| 5d8d1a9efe536431 | mass100 | median | mean672 | 0.00166667 | 0 | 0.19 | 0.007916666666666666 | 493.0 |
| 5d8d1a9efe536431 | mass100 | median | scan_multiscale | 0.0166667 | 0 | 0.4025 | 0.015666666666666666 | 313.0 |
| 5d8d1a9efe536431 | mass100 | median | scan_multiscale | 0.00166667 | 0 | 0.025 | 0.0008333333333333334 | 254.0 |
| 5d8d1a9efe536431 | mass100 | median | mosum24 | 0.0166667 | 0 | 0.3075 | 0.009833333333333335 | 289.0 |
| 5d8d1a9efe536431 | mass100 | median | mosum24 | 0.00166667 | 0 | 0.02 | 0.0006666666666666666 | 211.0 |
| 5d8d1a9efe536431 | mass100 | median | mosum168 | 0.0166667 | 0 | 0.3725 | 0.018500000000000003 | 284.5 |
| 5d8d1a9efe536431 | mass100 | median | mosum168 | 0.00166667 | 0 | 0.0375 | 0.0014166666666666666 | 338.0 |
| 5d8d1a9efe536431 | mass100 | median | ph_running | 0.0166667 | 0 | 0.49 | 0.031166666666666665 | 396.0 |
| 5d8d1a9efe536431 | mass100 | median | ph_running | 0.00166667 | 0 | 0.105 | 0.004583333333333333 | 468.0 |
| 5d8d1a9efe536431 | mass100 | median | clipped_cusum | 0.0166667 | 0 | 0.6225 | 0.03958333333333333 | 330.0 |
| 5d8d1a9efe536431 | mass100 | median | clipped_cusum | 0.00166667 | 0 | 0.16 | 0.006833333333333334 | 368.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | cusum025 | 0.0166667 | 0 | 0.6 | 0.03908333333333333 | 334.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | cusum025 | 0.00166667 | 0 | 0.165 | 0.0069166666666666664 | 384.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | cusum050 | 0.0166667 | 0 | 0.46 | 0.018833333333333334 | 291.5 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | cusum050 | 0.00166667 | 0 | 0.0825 | 0.002583333333333333 | 280.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | ewma005 | 0.0166667 | 0 | 0.3925 | 0.013666666666666666 | 303.5 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | ewma005 | 0.00166667 | 0 | 0.0425 | 0.0011666666666666668 | 277.5 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | ewma020 | 0.0166667 | 0 | 0.39 | 0.012083333333333335 | 272.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | ewma020 | 0.00166667 | 0 | 0.0325 | 0.001 | 294.5 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | mean24 | 0.0166667 | 0 | 0.375 | 0.013416666666666667 | 305.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | mean24 | 0.00166667 | 0 | 0.03 | 0.0009166666666666668 | 243.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | mean168 | 0.0166667 | 0 | 0.5925 | 0.037333333333333336 | 301.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | mean168 | 0.00166667 | 0 | 0.0875 | 0.0031666666666666666 | 259.5 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | mean672 | 0.0166667 | 0 | 0.7475 | 0.065 | 491.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | mean672 | 0.00166667 | 0 | 0.19 | 0.008 | 491.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | scan_multiscale | 0.0166667 | 0 | 0.425 | 0.017166666666666667 | 305.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | scan_multiscale | 0.00166667 | 0 | 0.03 | 0.001 | 302.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | mosum24 | 0.0166667 | 0 | 0.315 | 0.01 | 310.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | mosum24 | 0.00166667 | 0 | 0.02 | 0.0006666666666666666 | 211.5 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | mosum168 | 0.0166667 | 0 | 0.3625 | 0.018666666666666668 | 299.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | mosum168 | 0.00166667 | 0 | 0.045 | 0.0016666666666666666 | 307.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | ph_running | 0.0166667 | 0 | 0.48 | 0.03141666666666667 | 395.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | ph_running | 0.00166667 | 0 | 0.105 | 0.004916666666666667 | 468.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | clipped_cusum | 0.0166667 | 0 | 0.6325 | 0.041416666666666664 | 330.0 |
| 5d8d1a9efe536431 | mass100 | leave_one_out | clipped_cusum | 0.00166667 | 0 | 0.165 | 0.007416666666666667 | 345.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | cusum025 | 0.0166667 | 0 | 0.9875 | 0.11449999999999999 | 260.5 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | cusum025 | 0.00166667 | 0 | 0.8875 | 0.05875 | 299.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | cusum050 | 0.0166667 | 0 | 0.755 | 0.03925 | 288.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | cusum050 | 0.00166667 | 0 | 0.195 | 0.006833333333333334 | 293.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | ewma005 | 0.0166667 | 0 | 0.8725 | 0.05833333333333333 | 274.5 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | ewma005 | 0.00166667 | 0 | 0.2175 | 0.007833333333333333 | 280.5 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | ewma020 | 0.0166667 | 0 | 0.515 | 0.02033333333333333 | 309.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | ewma020 | 0.00166667 | 0 | 0.07 | 0.0022500000000000003 | 306.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | mean24 | 0.0166667 | 0 | 0.7725 | 0.04324999999999999 | 280.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | mean24 | 0.00166667 | 0 | 0.1225 | 0.00425 | 264.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | mean168 | 0.0166667 | 0 | 1 | 0.17325 | 240.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | mean168 | 0.00166667 | 0 | 0.95 | 0.07575 | 283.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | mean672 | 0.0166667 | 0 | 1 | 0.2340833333333333 | 491.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | mean672 | 0.00166667 | 0 | 1 | 0.13758333333333334 | 491.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | scan_multiscale | 0.0166667 | 0 | 0.9975 | 0.13825 | 313.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | scan_multiscale | 0.00166667 | 0 | 0.9075 | 0.05975 | 358.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | mosum24 | 0.0166667 | 0 | 0.385 | 0.012583333333333334 | 243.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | mosum24 | 0.00166667 | 0 | 0.05 | 0.00125 | 138.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | mosum168 | 0.0166667 | 0 | 0.85 | 0.058499999999999996 | 170.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | mosum168 | 0.00166667 | 0 | 0.2925 | 0.011583333333333334 | 166.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | ph_running | 0.0166667 | 0 | 0.99 | 0.11441666666666667 | 306.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | ph_running | 0.00166667 | 0 | 0.7425 | 0.03841666666666666 | 397.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | clipped_cusum | 0.0166667 | 0 | 0.9925 | 0.11566666666666667 | 256.0 |
| 5d8d1a9efe536431 | mass100 | pca_fixed | clipped_cusum | 0.00166667 | 0 | 0.8925 | 0.058166666666666665 | 291.5 |
| 5d8d1a9efe536431 | common_event | raw | cusum025 | 0.0166667 | 0 | 0.8825 | 0.24400000000000002 | 64.0 |
| 5d8d1a9efe536431 | common_event | raw | cusum025 | 0.00166667 | 0 | 0.3425 | 0.052333333333333336 | 73.0 |
| 5d8d1a9efe536431 | common_event | raw | cusum050 | 0.0166667 | 0 | 0.855 | 0.23525 | 58.0 |
| 5d8d1a9efe536431 | common_event | raw | cusum050 | 0.00166667 | 0 | 0.3775 | 0.06191666666666666 | 65.0 |
| 5d8d1a9efe536431 | common_event | raw | ewma005 | 0.0166667 | 0 | 0.5875 | 0.12900000000000003 | 49.0 |
| 5d8d1a9efe536431 | common_event | raw | ewma005 | 0.00166667 | 0 | 0.175 | 0.025083333333333332 | 49.0 |
| 5d8d1a9efe536431 | common_event | raw | ewma020 | 0.0166667 | 0 | 0.3625 | 0.05383333333333334 | 46.0 |
| 5d8d1a9efe536431 | common_event | raw | ewma020 | 0.00166667 | 0 | 0.0825 | 0.011166666666666668 | 36.0 |
| 5d8d1a9efe536431 | common_event | raw | mean24 | 0.0166667 | 0 | 0.4075 | 0.08008333333333333 | 46.0 |
| 5d8d1a9efe536431 | common_event | raw | mean24 | 0.00166667 | 0 | 0.105 | 0.01825 | 48.0 |
| 5d8d1a9efe536431 | common_event | raw | mean168 | 0.0166667 | 0 | 0.7875 | 0.2275 | 77.0 |
| 5d8d1a9efe536431 | common_event | raw | mean168 | 0.00166667 | 0 | 0.3475 | 0.0665 | 92.5 |
| 5d8d1a9efe536431 | common_event | raw | mean672 | 0.0166667 | 0 | 0.3975 | 0.10783333333333335 | 491.0 |
| 5d8d1a9efe536431 | common_event | raw | mean672 | 0.00166667 | 0 | 0.085 | 0.010083333333333333 | 491.0 |
| 5d8d1a9efe536431 | common_event | raw | scan_multiscale | 0.0166667 | 0 | 0.7925 | 0.17483333333333334 | 61.0 |
| 5d8d1a9efe536431 | common_event | raw | scan_multiscale | 0.00166667 | 0 | 0.335 | 0.04425 | 62.0 |
| 5d8d1a9efe536431 | common_event | raw | mosum24 | 0.0166667 | 0 | 0.1975 | 0.02783333333333333 | 31.0 |
| 5d8d1a9efe536431 | common_event | raw | mosum24 | 0.00166667 | 0 | 0.05 | 0.005750000000000001 | 33.0 |
| 5d8d1a9efe536431 | common_event | raw | mosum168 | 0.0166667 | 0 | 0.47 | 0.10183333333333333 | 155.0 |
| 5d8d1a9efe536431 | common_event | raw | mosum168 | 0.00166667 | 0 | 0.17 | 0.02958333333333333 | 155.0 |
| 5d8d1a9efe536431 | common_event | raw | ph_running | 0.0166667 | 0 | 0.3925 | 0.063 | 70.0 |
| 5d8d1a9efe536431 | common_event | raw | ph_running | 0.00166667 | 0 | 0.0725 | 0.00575 | 71.0 |
| 5d8d1a9efe536431 | common_event | raw | clipped_cusum | 0.0166667 | 0 | 0.91 | 0.2585 | 64.0 |
| 5d8d1a9efe536431 | common_event | raw | clipped_cusum | 0.00166667 | 0 | 0.3525 | 0.05283333333333333 | 73.0 |
| 5d8d1a9efe536431 | common_event | median | cusum025 | 0.0166667 | 0 | 0.385 | 0.01725 | 155.0 |
| 5d8d1a9efe536431 | common_event | median | cusum025 | 0.00166667 | 0 | 0.0425 | 0.0016666666666666666 | 162.5 |
| 5d8d1a9efe536431 | common_event | median | cusum050 | 0.0166667 | 0 | 0.4075 | 0.016166666666666666 | 124.5 |
| 5d8d1a9efe536431 | common_event | median | cusum050 | 0.00166667 | 0 | 0.0575 | 0.0022500000000000003 | 78.0 |
| 5d8d1a9efe536431 | common_event | median | ewma005 | 0.0166667 | 0 | 0.3825 | 0.013500000000000002 | 152.5 |
| 5d8d1a9efe536431 | common_event | median | ewma005 | 0.00166667 | 0 | 0.045 | 0.0015000000000000002 | 105.0 |
| 5d8d1a9efe536431 | common_event | median | ewma020 | 0.0166667 | 0 | 0.41 | 0.013083333333333334 | 250.0 |
| 5d8d1a9efe536431 | common_event | median | ewma020 | 0.00166667 | 0 | 0.0375 | 0.001 | 303.5 |
| 5d8d1a9efe536431 | common_event | median | mean24 | 0.0166667 | 0 | 0.395 | 0.014416666666666666 | 201.0 |
| 5d8d1a9efe536431 | common_event | median | mean24 | 0.00166667 | 0 | 0.0525 | 0.0015833333333333333 | 154.0 |
| 5d8d1a9efe536431 | common_event | median | mean168 | 0.0166667 | 0 | 0.405 | 0.018250000000000002 | 154.0 |
| 5d8d1a9efe536431 | common_event | median | mean168 | 0.00166667 | 0 | 0.0525 | 0.0018333333333333335 | 166.5 |
| 5d8d1a9efe536431 | common_event | median | mean672 | 0.0166667 | 0 | 0.3525 | 0.018000000000000002 | 491.0 |
| 5d8d1a9efe536431 | common_event | median | mean672 | 0.00166667 | 0 | 0.0375 | 0.0013333333333333333 | 491.0 |
| 5d8d1a9efe536431 | common_event | median | scan_multiscale | 0.0166667 | 0 | 0.3725 | 0.014833333333333334 | 179.0 |
| 5d8d1a9efe536431 | common_event | median | scan_multiscale | 0.00166667 | 0 | 0.0475 | 0.0016666666666666668 | 91.5 |
| 5d8d1a9efe536431 | common_event | median | mosum24 | 0.0166667 | 0 | 0.33 | 0.01375 | 181.0 |
| 5d8d1a9efe536431 | common_event | median | mosum24 | 0.00166667 | 0 | 0.0475 | 0.0016666666666666668 | 164.5 |
| 5d8d1a9efe536431 | common_event | median | mosum168 | 0.0166667 | 0 | 0.4425 | 0.03141666666666667 | 294.0 |
| 5d8d1a9efe536431 | common_event | median | mosum168 | 0.00166667 | 0 | 0.0675 | 0.003916666666666667 | 295.0 |
| 5d8d1a9efe536431 | common_event | median | ph_running | 0.0166667 | 0 | 0.34 | 0.022000000000000002 | 411.0 |
| 5d8d1a9efe536431 | common_event | median | ph_running | 0.00166667 | 0 | 0.05 | 0.0023333333333333335 | 425.5 |
| 5d8d1a9efe536431 | common_event | median | clipped_cusum | 0.0166667 | 0 | 0.3975 | 0.017333333333333333 | 153.5 |
| 5d8d1a9efe536431 | common_event | median | clipped_cusum | 0.00166667 | 0 | 0.0425 | 0.0016666666666666668 | 135.5 |
| 5d8d1a9efe536431 | common_event | leave_one_out | cusum025 | 0.0166667 | 0 | 0.395 | 0.017666666666666667 | 156.5 |
| 5d8d1a9efe536431 | common_event | leave_one_out | cusum025 | 0.00166667 | 0 | 0.0475 | 0.0018333333333333335 | 224.0 |
| 5d8d1a9efe536431 | common_event | leave_one_out | cusum050 | 0.0166667 | 0 | 0.3975 | 0.015833333333333335 | 111.0 |
| 5d8d1a9efe536431 | common_event | leave_one_out | cusum050 | 0.00166667 | 0 | 0.055 | 0.0023333333333333335 | 75.5 |
| 5d8d1a9efe536431 | common_event | leave_one_out | ewma005 | 0.0166667 | 0 | 0.3875 | 0.013666666666666667 | 152.5 |
| 5d8d1a9efe536431 | common_event | leave_one_out | ewma005 | 0.00166667 | 0 | 0.045 | 0.0015000000000000002 | 105.0 |
| 5d8d1a9efe536431 | common_event | leave_one_out | ewma020 | 0.0166667 | 0 | 0.395 | 0.012833333333333332 | 250.0 |
| 5d8d1a9efe536431 | common_event | leave_one_out | ewma020 | 0.00166667 | 0 | 0.04 | 0.0010833333333333333 | 265.0 |
| 5d8d1a9efe536431 | common_event | leave_one_out | mean24 | 0.0166667 | 0 | 0.3975 | 0.014333333333333333 | 203.5 |
| 5d8d1a9efe536431 | common_event | leave_one_out | mean24 | 0.00166667 | 0 | 0.0525 | 0.0016666666666666668 | 141.5 |
| 5d8d1a9efe536431 | common_event | leave_one_out | mean168 | 0.0166667 | 0 | 0.39 | 0.018000000000000002 | 154.5 |
| 5d8d1a9efe536431 | common_event | leave_one_out | mean168 | 0.00166667 | 0 | 0.055 | 0.0020833333333333333 | 175.0 |
| 5d8d1a9efe536431 | common_event | leave_one_out | mean672 | 0.0166667 | 0 | 0.3425 | 0.017833333333333333 | 491.0 |
| 5d8d1a9efe536431 | common_event | leave_one_out | mean672 | 0.00166667 | 0 | 0.0375 | 0.0014166666666666666 | 491.0 |
| 5d8d1a9efe536431 | common_event | leave_one_out | scan_multiscale | 0.0166667 | 0 | 0.3875 | 0.01575 | 165.0 |
| 5d8d1a9efe536431 | common_event | leave_one_out | scan_multiscale | 0.00166667 | 0 | 0.05 | 0.0018333333333333335 | 61.5 |
| 5d8d1a9efe536431 | common_event | leave_one_out | mosum24 | 0.0166667 | 0 | 0.3175 | 0.013083333333333334 | 181.0 |
| 5d8d1a9efe536431 | common_event | leave_one_out | mosum24 | 0.00166667 | 0 | 0.045 | 0.0015833333333333333 | 178.0 |
| 5d8d1a9efe536431 | common_event | leave_one_out | mosum168 | 0.0166667 | 0 | 0.4425 | 0.03125 | 293.0 |
| 5d8d1a9efe536431 | common_event | leave_one_out | mosum168 | 0.00166667 | 0 | 0.0675 | 0.004166666666666667 | 294.5 |
| 5d8d1a9efe536431 | common_event | leave_one_out | ph_running | 0.0166667 | 0 | 0.3425 | 0.022333333333333334 | 412.5 |
| 5d8d1a9efe536431 | common_event | leave_one_out | ph_running | 0.00166667 | 0 | 0.0525 | 0.002583333333333333 | 419.0 |
| 5d8d1a9efe536431 | common_event | leave_one_out | clipped_cusum | 0.0166667 | 0 | 0.41 | 0.018583333333333334 | 154.0 |
| 5d8d1a9efe536431 | common_event | leave_one_out | clipped_cusum | 0.00166667 | 0 | 0.05 | 0.002 | 136.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | cusum025 | 0.0166667 | 0 | 0.9825 | 0.08633333333333333 | 60.5 |
| 5d8d1a9efe536431 | common_event | pca_fixed | cusum025 | 0.00166667 | 0 | 0.65 | 0.029999999999999995 | 64.5 |
| 5d8d1a9efe536431 | common_event | pca_fixed | cusum050 | 0.0166667 | 0 | 0.7625 | 0.03941666666666666 | 60.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | cusum050 | 0.00166667 | 0 | 0.3275 | 0.0115 | 54.5 |
| 5d8d1a9efe536431 | common_event | pca_fixed | ewma005 | 0.0166667 | 0 | 0.8075 | 0.04833333333333334 | 59.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | ewma005 | 0.00166667 | 0 | 0.2925 | 0.0105 | 58.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | ewma020 | 0.0166667 | 0 | 0.48 | 0.018 | 168.5 |
| 5d8d1a9efe536431 | common_event | pca_fixed | ewma020 | 0.00166667 | 0 | 0.075 | 0.0022500000000000003 | 118.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | mean24 | 0.0166667 | 0 | 0.7425 | 0.03875 | 57.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | mean24 | 0.00166667 | 0 | 0.18 | 0.006166666666666667 | 50.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | mean168 | 0.0166667 | 0 | 0.9325 | 0.07191666666666667 | 90.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | mean168 | 0.00166667 | 0 | 0.4075 | 0.016749999999999998 | 102.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | mean672 | 0.0166667 | 0 | 0.665 | 0.034916666666666665 | 491.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | mean672 | 0.00166667 | 0 | 0.135 | 0.005 | 491.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | scan_multiscale | 0.0166667 | 0 | 0.9475 | 0.068 | 64.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | scan_multiscale | 0.00166667 | 0 | 0.42 | 0.01641666666666667 | 66.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | mosum24 | 0.0166667 | 0 | 0.4475 | 0.016833333333333332 | 156.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | mosum24 | 0.00166667 | 0 | 0.0725 | 0.002166666666666667 | 28.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | mosum168 | 0.0166667 | 0 | 0.645 | 0.03574999999999999 | 166.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | mosum168 | 0.00166667 | 0 | 0.12 | 0.004166666666666667 | 158.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | ph_running | 0.0166667 | 0 | 0.6625 | 0.034249999999999996 | 156.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | ph_running | 0.00166667 | 0 | 0.0625 | 0.00225 | 294.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | clipped_cusum | 0.0166667 | 0 | 0.98 | 0.09183333333333334 | 59.0 |
| 5d8d1a9efe536431 | common_event | pca_fixed | clipped_cusum | 0.00166667 | 0 | 0.7075 | 0.034249999999999996 | 63.0 |
| 5d8d1a9efe536431 | mass60 | raw | cusum025 | 0.0166667 | 0.095 | 0.995 | 0.8259722222222223 | 278.0 |
| 5d8d1a9efe536431 | mass60 | raw | cusum025 | 0.00166667 | 0.0025 | 0.98 | 0.5477777777777778 | 371.0 |
| 5d8d1a9efe536431 | mass60 | raw | cusum050 | 0.0166667 | 0.1 | 0.7725 | 0.38069444444444445 | 300.0 |
| 5d8d1a9efe536431 | mass60 | raw | cusum050 | 0.00166667 | 0 | 0.4775 | 0.16069444444444442 | 370.0 |
| 5d8d1a9efe536431 | mass60 | raw | ewma005 | 0.0166667 | 0.09 | 0.46 | 0.10805555555555556 | 254.0 |
| 5d8d1a9efe536431 | mass60 | raw | ewma005 | 0.00166667 | 0.005 | 0.0375 | 0.006388888888888888 | 221.0 |
| 5d8d1a9efe536431 | mass60 | raw | ewma020 | 0.0166667 | 0.1275 | 0.325 | 0.053888888888888896 | 214.0 |
| 5d8d1a9efe536431 | mass60 | raw | ewma020 | 0.00166667 | 0.015 | 0.0375 | 0.0038888888888888888 | 144.5 |
| 5d8d1a9efe536431 | mass60 | raw | mean24 | 0.0166667 | 0.09 | 0.29 | 0.06347222222222222 | 230.0 |
| 5d8d1a9efe536431 | mass60 | raw | mean24 | 0.00166667 | 0.02 | 0.0275 | 0.006111111111111111 | 146.5 |
| 5d8d1a9efe536431 | mass60 | raw | mean168 | 0.0166667 | 0.135 | 0.99 | 0.5929166666666668 | 225.0 |
| 5d8d1a9efe536431 | mass60 | raw | mean168 | 0.00166667 | 0.005 | 0.8025 | 0.23152777777777778 | 285.0 |
| 5d8d1a9efe536431 | mass60 | raw | mean672 | 0.0166667 | 0.12 | 1 | 0.8976388888888889 | 491.0 |
| 5d8d1a9efe536431 | mass60 | raw | mean672 | 0.00166667 | 0 | 0.9875 | 0.5677777777777778 | 491.0 |
| 5d8d1a9efe536431 | mass60 | raw | scan_multiscale | 0.0166667 | 0.075 | 0.97 | 0.4056944444444444 | 328.0 |
| 5d8d1a9efe536431 | mass60 | raw | scan_multiscale | 0.00166667 | 0.0125 | 0.735 | 0.14805555555555555 | 387.0 |
| 5d8d1a9efe536431 | mass60 | raw | mosum24 | 0.0166667 | 0.1425 | 0.0975 | 0.012638888888888889 | 144.0 |
| 5d8d1a9efe536431 | mass60 | raw | mosum24 | 0.00166667 | 0.04 | 0.015 | 0.002777777777777778 | 147.0 |
| 5d8d1a9efe536431 | mass60 | raw | mosum168 | 0.0166667 | 0.175 | 0.66 | 0.18875 | 160.0 |
| 5d8d1a9efe536431 | mass60 | raw | mosum168 | 0.00166667 | 0.0125 | 0.2725 | 0.04569444444444445 | 161.0 |
| 5d8d1a9efe536431 | mass60 | raw | ph_running | 0.0166667 | 0.16 | 0.93 | 0.5388888888888889 | 310.0 |
| 5d8d1a9efe536431 | mass60 | raw | ph_running | 0.00166667 | 0.0275 | 0.755 | 0.30666666666666664 | 371.0 |
| 5d8d1a9efe536431 | mass60 | raw | clipped_cusum | 0.0166667 | 0.1075 | 0.9975 | 0.8415277777777779 | 271.0 |
| 5d8d1a9efe536431 | mass60 | raw | clipped_cusum | 0.00166667 | 0.0025 | 0.9825 | 0.5705555555555556 | 365.0 |
| 5d8d1a9efe536431 | mass60 | median | cusum025 | 0.0166667 | 0.03 | 1 | 0.5586111111111112 | 248.0 |
| 5d8d1a9efe536431 | mass60 | median | cusum025 | 0.00166667 | 0 | 1 | 0.3965277777777778 | 333.0 |
| 5d8d1a9efe536431 | mass60 | median | cusum050 | 0.0166667 | 0.0425 | 0.9875 | 0.23236111111111113 | 261.0 |
| 5d8d1a9efe536431 | mass60 | median | cusum050 | 0.00166667 | 0.0025 | 0.7925 | 0.0948611111111111 | 320.0 |
| 5d8d1a9efe536431 | mass60 | median | ewma005 | 0.0166667 | 0.04 | 0.92 | 0.135 | 265.5 |
| 5d8d1a9efe536431 | mass60 | median | ewma005 | 0.00166667 | 0.0075 | 0.315 | 0.020416666666666666 | 264.0 |
| 5d8d1a9efe536431 | mass60 | median | ewma020 | 0.0166667 | 0.065 | 0.6225 | 0.045 | 267.0 |
| 5d8d1a9efe536431 | mass60 | median | ewma020 | 0.00166667 | 0.005 | 0.095 | 0.005138888888888888 | 294.0 |
| 5d8d1a9efe536431 | mass60 | median | mean24 | 0.0166667 | 0.06 | 0.845 | 0.09152777777777779 | 271.0 |
| 5d8d1a9efe536431 | mass60 | median | mean24 | 0.00166667 | 0.005 | 0.1875 | 0.011944444444444445 | 260.5 |
| 5d8d1a9efe536431 | mass60 | median | mean168 | 0.0166667 | 0.015 | 1 | 0.5518055555555555 | 216.0 |
| 5d8d1a9efe536431 | mass60 | median | mean168 | 0.00166667 | 0.0025 | 0.9975 | 0.26319444444444445 | 264.0 |
| 5d8d1a9efe536431 | mass60 | median | mean672 | 0.0166667 | 0 | 1 | 0.6836111111111112 | 491.0 |
| 5d8d1a9efe536431 | mass60 | median | mean672 | 0.00166667 | 0 | 1 | 0.4591666666666667 | 491.0 |
| 5d8d1a9efe536431 | mass60 | median | scan_multiscale | 0.0166667 | 0.045 | 1 | 0.44375 | 322.0 |
| 5d8d1a9efe536431 | mass60 | median | scan_multiscale | 0.00166667 | 0.005 | 0.95 | 0.16972222222222222 | 379.0 |
| 5d8d1a9efe536431 | mass60 | median | mosum24 | 0.0166667 | 0.2075 | 0.3775 | 0.016666666666666666 | 201.0 |
| 5d8d1a9efe536431 | mass60 | median | mosum24 | 0.00166667 | 0.01 | 0.0375 | 0.0011111111111111111 | 260.5 |
| 5d8d1a9efe536431 | mass60 | median | mosum168 | 0.0166667 | 0.125 | 0.97 | 0.17194444444444446 | 162.0 |
| 5d8d1a9efe536431 | mass60 | median | mosum168 | 0.00166667 | 0.0175 | 0.55 | 0.04083333333333334 | 162.0 |
| 5d8d1a9efe536431 | mass60 | median | ph_running | 0.0166667 | 0 | 1 | 0.38263888888888886 | 296.0 |
| 5d8d1a9efe536431 | mass60 | median | ph_running | 0.00166667 | 0 | 0.96 | 0.1748611111111111 | 361.0 |
| 5d8d1a9efe536431 | mass60 | median | clipped_cusum | 0.0166667 | 0.02 | 1 | 0.565 | 243.0 |
| 5d8d1a9efe536431 | mass60 | median | clipped_cusum | 0.00166667 | 0 | 1 | 0.40402777777777776 | 326.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | cusum025 | 0.0166667 | 0.02 | 1 | 0.5658333333333333 | 246.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | cusum025 | 0.00166667 | 0 | 1 | 0.4033333333333334 | 328.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | cusum050 | 0.0166667 | 0.045 | 0.9875 | 0.23972222222222223 | 260.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | cusum050 | 0.00166667 | 0.0025 | 0.805 | 0.09833333333333334 | 313.5 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | ewma005 | 0.0166667 | 0.04 | 0.92 | 0.13777777777777778 | 264.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | ewma005 | 0.00166667 | 0.0025 | 0.3125 | 0.020555555555555553 | 266.5 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | ewma020 | 0.0166667 | 0.0625 | 0.61 | 0.045277777777777785 | 269.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | ewma020 | 0.00166667 | 0.005 | 0.1025 | 0.005555555555555556 | 280.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | mean24 | 0.0166667 | 0.0625 | 0.825 | 0.09083333333333332 | 268.5 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | mean24 | 0.00166667 | 0.005 | 0.1925 | 0.012361111111111111 | 252.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | mean168 | 0.0166667 | 0.0125 | 1 | 0.5576388888888889 | 214.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | mean168 | 0.00166667 | 0.0025 | 0.9975 | 0.2713888888888889 | 264.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | mean672 | 0.0166667 | 0 | 1 | 0.68125 | 491.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | mean672 | 0.00166667 | 0 | 1 | 0.46638888888888885 | 491.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | scan_multiscale | 0.0166667 | 0.0475 | 1 | 0.4609722222222223 | 319.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | scan_multiscale | 0.00166667 | 0.005 | 0.9675 | 0.19166666666666665 | 375.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | mosum24 | 0.0166667 | 0.2075 | 0.37 | 0.01625 | 199.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | mosum24 | 0.00166667 | 0.01 | 0.0325 | 0.0008333333333333333 | 192.5 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | mosum168 | 0.0166667 | 0.1225 | 0.9675 | 0.17277777777777778 | 161.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | mosum168 | 0.00166667 | 0.015 | 0.555 | 0.04305555555555556 | 162.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | ph_running | 0.0166667 | 0 | 1 | 0.38375 | 296.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | ph_running | 0.00166667 | 0 | 0.96 | 0.17444444444444443 | 368.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | clipped_cusum | 0.0166667 | 0.0175 | 1 | 0.5727777777777778 | 240.0 |
| 5d8d1a9efe536431 | mass60 | leave_one_out | clipped_cusum | 0.00166667 | 0 | 1 | 0.41763888888888884 | 321.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | cusum025 | 0.0166667 | 0.0225 | 1 | 0.8294444444444445 | 191.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | cusum025 | 0.00166667 | 0.0025 | 1 | 0.6929166666666667 | 255.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | cusum050 | 0.0166667 | 0.045 | 1 | 0.3481944444444444 | 247.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | cusum050 | 0.00166667 | 0.005 | 0.9025 | 0.14555555555555555 | 278.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | ewma005 | 0.0166667 | 0.0375 | 0.9975 | 0.3377777777777778 | 226.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | ewma005 | 0.00166667 | 0.005 | 0.7575 | 0.085 | 264.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | ewma020 | 0.0166667 | 0.0625 | 0.78 | 0.07430555555555557 | 272.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | ewma020 | 0.00166667 | 0.0075 | 0.1875 | 0.010416666666666664 | 276.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | mean24 | 0.0166667 | 0.0375 | 0.99 | 0.22958333333333333 | 236.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | mean24 | 0.00166667 | 0.0025 | 0.4575 | 0.035694444444444445 | 253.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | mean168 | 0.0166667 | 0.0175 | 1 | 0.8272222222222223 | 158.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | mean168 | 0.00166667 | 0 | 1 | 0.5934722222222223 | 192.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | mean672 | 0.0166667 | 0 | 1 | 0.93875 | 491.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | mean672 | 0.00166667 | 0 | 1 | 0.7897222222222223 | 491.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | scan_multiscale | 0.0166667 | 0.035 | 1 | 0.7188888888888889 | 231.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | scan_multiscale | 0.00166667 | 0.0025 | 1 | 0.49680555555555556 | 300.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | mosum24 | 0.0166667 | 0.195 | 0.455 | 0.02 | 81.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | mosum24 | 0.00166667 | 0.02 | 0.0725 | 0.002361111111111111 | 103.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | mosum168 | 0.0166667 | 0.0925 | 1 | 0.37875 | 156.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | mosum168 | 0.00166667 | 0.01 | 0.905 | 0.14277777777777778 | 160.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | ph_running | 0.0166667 | 0 | 1 | 0.6736111111111112 | 241.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | ph_running | 0.00166667 | 0 | 1 | 0.4079166666666667 | 328.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | clipped_cusum | 0.0166667 | 0.0175 | 1 | 0.8359722222222223 | 186.0 |
| 5d8d1a9efe536431 | mass60 | pca_fixed | clipped_cusum | 0.00166667 | 0.005 | 1 | 0.6956944444444446 | 249.0 |
| 5d8d1a9efe536431 | local10 | raw | cusum025 | 0.0166667 | 0.715 | 0.9575 | 0.8325 | 282.0 |
| 5d8d1a9efe536431 | local10 | raw | cusum025 | 0.00166667 | 0.025 | 0.775 | 0.54 | 353.5 |
| 5d8d1a9efe536431 | local10 | raw | cusum050 | 0.0166667 | 0.3825 | 0.595 | 0.4258333333333333 | 285.0 |
| 5d8d1a9efe536431 | local10 | raw | cusum050 | 0.00166667 | 0.01 | 0.325 | 0.2025 | 348.0 |
| 5d8d1a9efe536431 | local10 | raw | ewma005 | 0.0166667 | 0.365 | 0.2725 | 0.14583333333333331 | 255.0 |
| 5d8d1a9efe536431 | local10 | raw | ewma005 | 0.00166667 | 0.01 | 0.0325 | 0.014166666666666666 | 365.0 |
| 5d8d1a9efe536431 | local10 | raw | ewma020 | 0.0166667 | 0.28 | 0.1825 | 0.05 | 279.0 |
| 5d8d1a9efe536431 | local10 | raw | ewma020 | 0.00166667 | 0.0125 | 0.015 | 0.0025 | 410.0 |
| 5d8d1a9efe536431 | local10 | raw | mean24 | 0.0166667 | 0.3275 | 0.1475 | 0.08083333333333333 | 266.0 |
| 5d8d1a9efe536431 | local10 | raw | mean24 | 0.00166667 | 0.015 | 0.025 | 0.0125 | 257.0 |
| 5d8d1a9efe536431 | local10 | raw | mean168 | 0.0166667 | 0.6675 | 0.8225 | 0.5866666666666667 | 222.0 |
| 5d8d1a9efe536431 | local10 | raw | mean168 | 0.00166667 | 0.05 | 0.4675 | 0.2791666666666666 | 284.0 |
| 5d8d1a9efe536431 | local10 | raw | mean672 | 0.0166667 | 0.5825 | 0.9875 | 0.9033333333333333 | 491.0 |
| 5d8d1a9efe536431 | local10 | raw | mean672 | 0.00166667 | 0.0425 | 0.8125 | 0.5633333333333332 | 491.0 |
| 5d8d1a9efe536431 | local10 | raw | scan_multiscale | 0.0166667 | 0.2925 | 0.6725 | 0.4258333333333333 | 323.0 |
| 5d8d1a9efe536431 | local10 | raw | scan_multiscale | 0.00166667 | 0.01 | 0.37 | 0.175 | 363.5 |
| 5d8d1a9efe536431 | local10 | raw | mosum24 | 0.0166667 | 0.3275 | 0.09 | 0.017499999999999998 | 39.0 |
| 5d8d1a9efe536431 | local10 | raw | mosum24 | 0.00166667 | 0.045 | 0.01 | 0.0016666666666666666 | 150.0 |
| 5d8d1a9efe536431 | local10 | raw | mosum168 | 0.0166667 | 0.61 | 0.3925 | 0.20166666666666663 | 160.0 |
| 5d8d1a9efe536431 | local10 | raw | mosum168 | 0.00166667 | 0.035 | 0.1025 | 0.045 | 158.5 |
| 5d8d1a9efe536431 | local10 | raw | ph_running | 0.0166667 | 0.4775 | 0.7475 | 0.5583333333333332 | 315.5 |
| 5d8d1a9efe536431 | local10 | raw | ph_running | 0.00166667 | 0.0275 | 0.51 | 0.3233333333333333 | 380.0 |
| 5d8d1a9efe536431 | local10 | raw | clipped_cusum | 0.0166667 | 0.7125 | 0.9625 | 0.8483333333333333 | 276.5 |
| 5d8d1a9efe536431 | local10 | raw | clipped_cusum | 0.00166667 | 0.035 | 0.805 | 0.575 | 353.5 |
| 5d8d1a9efe536431 | local10 | median | cusum025 | 0.0166667 | 0.1725 | 1 | 0.9916666666666666 | 92.0 |
| 5d8d1a9efe536431 | local10 | median | cusum025 | 0.00166667 | 0.01 | 1 | 0.9808333333333334 | 133.0 |
| 5d8d1a9efe536431 | local10 | median | cusum050 | 0.0166667 | 0.2425 | 1 | 0.9758333333333333 | 106.0 |
| 5d8d1a9efe536431 | local10 | median | cusum050 | 0.00166667 | 0.0125 | 1 | 0.9258333333333333 | 153.0 |
| 5d8d1a9efe536431 | local10 | median | ewma005 | 0.0166667 | 0.245 | 0.9975 | 0.8233333333333333 | 152.0 |
| 5d8d1a9efe536431 | local10 | median | ewma005 | 0.00166667 | 0.015 | 0.8 | 0.42916666666666664 | 225.0 |
| 5d8d1a9efe536431 | local10 | median | ewma020 | 0.0166667 | 0.335 | 0.675 | 0.2366666666666667 | 244.5 |
| 5d8d1a9efe536431 | local10 | median | ewma020 | 0.00166667 | 0.03 | 0.1275 | 0.034166666666666665 | 261.0 |
| 5d8d1a9efe536431 | local10 | median | mean24 | 0.0166667 | 0.225 | 0.975 | 0.65 | 189.5 |
| 5d8d1a9efe536431 | local10 | median | mean24 | 0.00166667 | 0.0175 | 0.4775 | 0.18333333333333332 | 236.0 |
| 5d8d1a9efe536431 | local10 | median | mean168 | 0.0166667 | 0.1275 | 1 | 0.9866666666666666 | 110.0 |
| 5d8d1a9efe536431 | local10 | median | mean168 | 0.00166667 | 0.0075 | 1 | 0.945 | 135.0 |
| 5d8d1a9efe536431 | local10 | median | mean672 | 0.0166667 | 0.065 | 1 | 0.9883333333333333 | 491.0 |
| 5d8d1a9efe536431 | local10 | median | mean672 | 0.00166667 | 0 | 1 | 0.9608333333333334 | 491.0 |
| 5d8d1a9efe536431 | local10 | median | scan_multiscale | 0.0166667 | 0.195 | 1 | 0.9866666666666666 | 123.0 |
| 5d8d1a9efe536431 | local10 | median | scan_multiscale | 0.00166667 | 0.0125 | 1 | 0.9616666666666666 | 164.0 |
| 5d8d1a9efe536431 | local10 | median | mosum24 | 0.0166667 | 0.3875 | 0.3825 | 0.04083333333333333 | 37.0 |
| 5d8d1a9efe536431 | local10 | median | mosum24 | 0.00166667 | 0.02 | 0.0375 | 0.006666666666666666 | 228.0 |
| 5d8d1a9efe536431 | local10 | median | mosum168 | 0.0166667 | 0.3725 | 0.9825 | 0.7208333333333334 | 155.0 |
| 5d8d1a9efe536431 | local10 | median | mosum168 | 0.00166667 | 0.05 | 0.9 | 0.5066666666666666 | 155.0 |
| 5d8d1a9efe536431 | local10 | median | ph_running | 0.0166667 | 0.1 | 1 | 0.8716666666666666 | 162.0 |
| 5d8d1a9efe536431 | local10 | median | ph_running | 0.00166667 | 0.0025 | 0.985 | 0.7141666666666666 | 230.0 |
| 5d8d1a9efe536431 | local10 | median | clipped_cusum | 0.0166667 | 0.1725 | 1 | 0.9916666666666666 | 88.0 |
| 5d8d1a9efe536431 | local10 | median | clipped_cusum | 0.00166667 | 0.0125 | 1 | 0.9816666666666666 | 128.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | cusum025 | 0.0166667 | 0.1525 | 1 | 0.9916666666666666 | 92.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | cusum025 | 0.00166667 | 0.0075 | 1 | 0.98 | 132.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | cusum050 | 0.0166667 | 0.245 | 1 | 0.9766666666666666 | 104.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | cusum050 | 0.00166667 | 0.01 | 1 | 0.925 | 152.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | ewma005 | 0.0166667 | 0.25 | 0.9975 | 0.8258333333333333 | 149.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | ewma005 | 0.00166667 | 0.0125 | 0.7975 | 0.4308333333333333 | 227.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | ewma020 | 0.0166667 | 0.3175 | 0.675 | 0.2425 | 247.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | ewma020 | 0.00166667 | 0.025 | 0.1225 | 0.03416666666666666 | 250.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | mean24 | 0.0166667 | 0.2275 | 0.98 | 0.655 | 191.5 |
| 5d8d1a9efe536431 | local10 | leave_one_out | mean24 | 0.00166667 | 0.0175 | 0.4875 | 0.18916666666666668 | 242.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | mean168 | 0.0166667 | 0.1375 | 1 | 0.9866666666666666 | 110.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | mean168 | 0.00166667 | 0.01 | 1 | 0.9416666666666665 | 134.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | mean672 | 0.0166667 | 0.0675 | 1 | 0.9883333333333333 | 491.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | mean672 | 0.00166667 | 0 | 1 | 0.9583333333333333 | 491.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | scan_multiscale | 0.0166667 | 0.1975 | 1 | 0.9866666666666666 | 122.5 |
| 5d8d1a9efe536431 | local10 | leave_one_out | scan_multiscale | 0.00166667 | 0.0125 | 1 | 0.9608333333333333 | 162.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | mosum24 | 0.0166667 | 0.3825 | 0.375 | 0.04166666666666666 | 40.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | mosum24 | 0.00166667 | 0.0225 | 0.04 | 0.006666666666666666 | 228.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | mosum168 | 0.0166667 | 0.365 | 0.98 | 0.7175 | 155.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | mosum168 | 0.00166667 | 0.05 | 0.9025 | 0.5041666666666667 | 155.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | ph_running | 0.0166667 | 0.105 | 1 | 0.8675 | 162.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | ph_running | 0.00166667 | 0.0025 | 0.985 | 0.7133333333333333 | 233.5 |
| 5d8d1a9efe536431 | local10 | leave_one_out | clipped_cusum | 0.0166667 | 0.165 | 1 | 0.9933333333333333 | 88.0 |
| 5d8d1a9efe536431 | local10 | leave_one_out | clipped_cusum | 0.00166667 | 0.0125 | 1 | 0.9808333333333333 | 128.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | cusum025 | 0.0166667 | 0.1725 | 1 | 0.9966666666666666 | 69.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | cusum025 | 0.00166667 | 0.01 | 1 | 1.0 | 99.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | cusum050 | 0.0166667 | 0.2575 | 1 | 0.9908333333333332 | 90.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | cusum050 | 0.00166667 | 0.0225 | 1 | 0.9891666666666665 | 126.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | ewma005 | 0.0166667 | 0.3 | 1 | 0.9075 | 113.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | ewma005 | 0.00166667 | 0.025 | 0.915 | 0.5558333333333334 | 210.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | ewma020 | 0.0166667 | 0.3625 | 0.745 | 0.2766666666666666 | 232.5 |
| 5d8d1a9efe536431 | local10 | pca_fixed | ewma020 | 0.00166667 | 0.045 | 0.1875 | 0.04833333333333333 | 264.5 |
| 5d8d1a9efe536431 | local10 | pca_fixed | mean24 | 0.0166667 | 0.2725 | 0.9875 | 0.735 | 156.5 |
| 5d8d1a9efe536431 | local10 | pca_fixed | mean24 | 0.00166667 | 0.0175 | 0.5775 | 0.24666666666666665 | 227.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | mean168 | 0.0166667 | 0.1225 | 1 | 0.9983333333333334 | 91.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | mean168 | 0.00166667 | 0.01 | 1 | 0.9975 | 112.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | mean672 | 0.0166667 | 0.05 | 1 | 1.0 | 491.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | mean672 | 0.00166667 | 0.005 | 1 | 1.0 | 491.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | scan_multiscale | 0.0166667 | 0.265 | 1 | 0.99 | 82.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | scan_multiscale | 0.00166667 | 0.0175 | 1 | 0.9966666666666666 | 143.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | mosum24 | 0.0166667 | 0.4325 | 0.455 | 0.0525 | 23.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | mosum24 | 0.00166667 | 0.035 | 0.06 | 0.009166666666666667 | 25.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | mosum168 | 0.0166667 | 0.3575 | 1 | 0.9583333333333335 | 155.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | mosum168 | 0.00166667 | 0.025 | 0.9875 | 0.8241666666666666 | 155.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | ph_running | 0.0166667 | 0.135 | 1 | 0.9966666666666666 | 116.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | ph_running | 0.00166667 | 0.0025 | 1 | 0.9816666666666666 | 183.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | clipped_cusum | 0.0166667 | 0.1625 | 1 | 0.995 | 66.0 |
| 5d8d1a9efe536431 | local10 | pca_fixed | clipped_cusum | 0.00166667 | 0.0075 | 1 | 0.9991666666666668 | 95.0 |
| 5d8d1a9efe536431 | null | raw | cusum025 | 0.0166667 | 0.422 | 0.0635 |  |  |
| 5d8d1a9efe536431 | null | raw | cusum025 | 0.00166667 | 0.0335 | 0.005 |  |  |
| 5d8d1a9efe536431 | null | raw | cusum050 | 0.0166667 | 0.353 | 0.057 |  |  |
| 5d8d1a9efe536431 | null | raw | cusum050 | 0.00166667 | 0.015 | 0.0045 |  |  |
| 5d8d1a9efe536431 | null | raw | ewma005 | 0.0166667 | 0.3695 | 0.067 |  |  |
| 5d8d1a9efe536431 | null | raw | ewma005 | 0.00166667 | 0.017 | 0.0055 |  |  |
| 5d8d1a9efe536431 | null | raw | ewma020 | 0.0166667 | 0.3585 | 0.1155 |  |  |
| 5d8d1a9efe536431 | null | raw | ewma020 | 0.00166667 | 0.017 | 0.0105 |  |  |
| 5d8d1a9efe536431 | null | raw | mean24 | 0.0166667 | 0.319 | 0.0615 |  |  |
| 5d8d1a9efe536431 | null | raw | mean24 | 0.00166667 | 0.029 | 0.0065 |  |  |
| 5d8d1a9efe536431 | null | raw | mean168 | 0.0166667 | 0.423 | 0.066 |  |  |
| 5d8d1a9efe536431 | null | raw | mean168 | 0.00166667 | 0.022 | 0.008 |  |  |
| 5d8d1a9efe536431 | null | raw | mean672 | 0.0166667 | 0.4285 | 0.0745 |  |  |
| 5d8d1a9efe536431 | null | raw | mean672 | 0.00166667 | 0.0295 | 0.004 |  |  |
| 5d8d1a9efe536431 | null | raw | scan_multiscale | 0.0166667 | 0.2955 | 0.056 |  |  |
| 5d8d1a9efe536431 | null | raw | scan_multiscale | 0.00166667 | 0.019 | 0.0035 |  |  |
| 5d8d1a9efe536431 | null | raw | mosum24 | 0.0166667 | 0.3065 | 0.0865 |  |  |
| 5d8d1a9efe536431 | null | raw | mosum24 | 0.00166667 | 0.0315 | 0.012 |  |  |
| 5d8d1a9efe536431 | null | raw | mosum168 | 0.0166667 | 0.3165 | 0.0805 |  |  |
| 5d8d1a9efe536431 | null | raw | mosum168 | 0.00166667 | 0.0185 | 0.0085 |  |  |
| 5d8d1a9efe536431 | null | raw | ph_running | 0.0166667 | 0.426 | 0.0735 |  |  |
| 5d8d1a9efe536431 | null | raw | ph_running | 0.00166667 | 0.0595 | 0.0135 |  |  |
| 5d8d1a9efe536431 | null | raw | clipped_cusum | 0.0166667 | 0.447 | 0.065 |  |  |
| 5d8d1a9efe536431 | null | raw | clipped_cusum | 0.00166667 | 0.0315 | 0.0055 |  |  |
| 5d8d1a9efe536431 | null | median | cusum025 | 0.0166667 | 0.476 | 0.347 |  |  |
| 5d8d1a9efe536431 | null | median | cusum025 | 0.00166667 | 0.0605 | 0.0575 |  |  |
| 5d8d1a9efe536431 | null | median | cusum050 | 0.0166667 | 0.4915 | 0.388 |  |  |
| 5d8d1a9efe536431 | null | median | cusum050 | 0.00166667 | 0.045 | 0.0435 |  |  |
| 5d8d1a9efe536431 | null | median | ewma005 | 0.0166667 | 0.5115 | 0.408 |  |  |
| 5d8d1a9efe536431 | null | median | ewma005 | 0.00166667 | 0.0525 | 0.0515 |  |  |
| 5d8d1a9efe536431 | null | median | ewma020 | 0.0166667 | 0.517 | 0.406 |  |  |
| 5d8d1a9efe536431 | null | median | ewma020 | 0.00166667 | 0.0445 | 0.0435 |  |  |
| 5d8d1a9efe536431 | null | median | mean24 | 0.0166667 | 0.507 | 0.4055 |  |  |
| 5d8d1a9efe536431 | null | median | mean24 | 0.00166667 | 0.0485 | 0.0485 |  |  |
| 5d8d1a9efe536431 | null | median | mean168 | 0.0166667 | 0.513 | 0.363 |  |  |
| 5d8d1a9efe536431 | null | median | mean168 | 0.00166667 | 0.047 | 0.0435 |  |  |
| 5d8d1a9efe536431 | null | median | mean672 | 0.0166667 | 0.4945 | 0.3275 |  |  |
| 5d8d1a9efe536431 | null | median | mean672 | 0.00166667 | 0.0405 | 0.034 |  |  |
| 5d8d1a9efe536431 | null | median | scan_multiscale | 0.0166667 | 0.511 | 0.375 |  |  |
| 5d8d1a9efe536431 | null | median | scan_multiscale | 0.00166667 | 0.046 | 0.0435 |  |  |
| 5d8d1a9efe536431 | null | median | mosum24 | 0.0166667 | 0.449 | 0.319 |  |  |
| 5d8d1a9efe536431 | null | median | mosum24 | 0.00166667 | 0.037 | 0.0355 |  |  |
| 5d8d1a9efe536431 | null | median | mosum168 | 0.0166667 | 0.459 | 0.3125 |  |  |
| 5d8d1a9efe536431 | null | median | mosum168 | 0.00166667 | 0.042 | 0.037 |  |  |
| 5d8d1a9efe536431 | null | median | ph_running | 0.0166667 | 0.4405 | 0.2885 |  |  |
| 5d8d1a9efe536431 | null | median | ph_running | 0.00166667 | 0.0335 | 0.025 |  |  |
| 5d8d1a9efe536431 | null | median | clipped_cusum | 0.0166667 | 0.5005 | 0.3625 |  |  |
| 5d8d1a9efe536431 | null | median | clipped_cusum | 0.00166667 | 0.0545 | 0.05 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | cusum025 | 0.0166667 | 0.478 | 0.3485 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | cusum025 | 0.00166667 | 0.06 | 0.056 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | cusum050 | 0.0166667 | 0.489 | 0.382 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | cusum050 | 0.00166667 | 0.0455 | 0.044 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | ewma005 | 0.0166667 | 0.51 | 0.4015 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | ewma005 | 0.00166667 | 0.051 | 0.05 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | ewma020 | 0.0166667 | 0.521 | 0.41 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | ewma020 | 0.00166667 | 0.047 | 0.046 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | mean24 | 0.0166667 | 0.5075 | 0.405 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | mean24 | 0.00166667 | 0.05 | 0.0495 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | mean168 | 0.0166667 | 0.524 | 0.37 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | mean168 | 0.00166667 | 0.0455 | 0.0425 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | mean672 | 0.0166667 | 0.488 | 0.3225 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | mean672 | 0.00166667 | 0.0395 | 0.033 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | scan_multiscale | 0.0166667 | 0.512 | 0.379 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | scan_multiscale | 0.00166667 | 0.047 | 0.044 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | mosum24 | 0.0166667 | 0.448 | 0.3175 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | mosum24 | 0.00166667 | 0.0355 | 0.0345 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | mosum168 | 0.0166667 | 0.4615 | 0.3115 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | mosum168 | 0.00166667 | 0.0435 | 0.038 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | ph_running | 0.0166667 | 0.4455 | 0.2835 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | ph_running | 0.00166667 | 0.0335 | 0.025 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | clipped_cusum | 0.0166667 | 0.499 | 0.36 |  |  |
| 5d8d1a9efe536431 | null | leave_one_out | clipped_cusum | 0.00166667 | 0.059 | 0.054 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | cusum025 | 0.0166667 | 0.5025 | 0.402 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | cusum025 | 0.00166667 | 0.049 | 0.048 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | cusum050 | 0.0166667 | 0.5 | 0.3935 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | cusum050 | 0.00166667 | 0.0445 | 0.0435 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | ewma005 | 0.0166667 | 0.506 | 0.4115 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | ewma005 | 0.00166667 | 0.0515 | 0.0495 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | ewma020 | 0.0166667 | 0.5165 | 0.408 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | ewma020 | 0.00166667 | 0.0565 | 0.054 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | mean24 | 0.0166667 | 0.53 | 0.4205 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | mean24 | 0.00166667 | 0.039 | 0.039 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | mean168 | 0.0166667 | 0.4865 | 0.3945 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | mean168 | 0.00166667 | 0.054 | 0.0535 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | mean672 | 0.0166667 | 0.514 | 0.418 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | mean672 | 0.00166667 | 0.0535 | 0.051 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | scan_multiscale | 0.0166667 | 0.5185 | 0.404 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | scan_multiscale | 0.00166667 | 0.043 | 0.0425 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | mosum24 | 0.0166667 | 0.5095 | 0.4145 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | mosum24 | 0.00166667 | 0.049 | 0.0485 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | mosum168 | 0.0166667 | 0.502 | 0.4005 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | mosum168 | 0.00166667 | 0.0435 | 0.0425 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | ph_running | 0.0166667 | 0.491 | 0.39 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | ph_running | 0.00166667 | 0.0385 | 0.038 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | clipped_cusum | 0.0166667 | 0.502 | 0.399 |  |  |
| 5d8d1a9efe536431 | null | pca_fixed | clipped_cusum | 0.00166667 | 0.045 | 0.044 |  |  |
| 1c13cb964572ee40 | null | raw | cusum025 | 0.0166667 | 0.3995 | 0.038 |  |  |
| 1c13cb964572ee40 | null | raw | cusum025 | 0.00166667 | 0.0545 | 0.0065 |  |  |
| 1c13cb964572ee40 | null | raw | cusum050 | 0.0166667 | 0.4245 | 0.0375 |  |  |
| 1c13cb964572ee40 | null | raw | cusum050 | 0.00166667 | 0.028 | 0.0055 |  |  |
| 1c13cb964572ee40 | null | raw | ewma005 | 0.0166667 | 0.499 | 0.0435 |  |  |
| 1c13cb964572ee40 | null | raw | ewma005 | 0.00166667 | 0.055 | 0.0075 |  |  |
| 1c13cb964572ee40 | null | raw | ewma020 | 0.0166667 | 0.5565 | 0.0855 |  |  |
| 1c13cb964572ee40 | null | raw | ewma020 | 0.00166667 | 0.0565 | 0.0095 |  |  |
| 1c13cb964572ee40 | null | raw | mean24 | 0.0166667 | 0.52 | 0.046 |  |  |
| 1c13cb964572ee40 | null | raw | mean24 | 0.00166667 | 0.053 | 0.0075 |  |  |
| 1c13cb964572ee40 | null | raw | mean168 | 0.0166667 | 0.333 | 0.0375 |  |  |
| 1c13cb964572ee40 | null | raw | mean168 | 0.00166667 | 0.031 | 0.006 |  |  |
| 1c13cb964572ee40 | null | raw | mean672 | 0.0166667 | 0.392 | 0.041 |  |  |
| 1c13cb964572ee40 | null | raw | mean672 | 0.00166667 | 0.0455 | 0.0055 |  |  |
| 1c13cb964572ee40 | null | raw | scan_multiscale | 0.0166667 | 0.5375 | 0.0455 |  |  |
| 1c13cb964572ee40 | null | raw | scan_multiscale | 0.00166667 | 0.035 | 0.006 |  |  |
| 1c13cb964572ee40 | null | raw | mosum24 | 0.0166667 | 0.4985 | 0.063 |  |  |
| 1c13cb964572ee40 | null | raw | mosum24 | 0.00166667 | 0.033 | 0.01 |  |  |
| 1c13cb964572ee40 | null | raw | mosum168 | 0.0166667 | 0.4105 | 0.0515 |  |  |
| 1c13cb964572ee40 | null | raw | mosum168 | 0.00166667 | 0.071 | 0.0085 |  |  |
| 1c13cb964572ee40 | null | raw | ph_running | 0.0166667 | 0.5535 | 0.0685 |  |  |
| 1c13cb964572ee40 | null | raw | ph_running | 0.00166667 | 0.0585 | 0.0105 |  |  |
| 1c13cb964572ee40 | null | raw | clipped_cusum | 0.0166667 | 0.377 | 0.035 |  |  |
| 1c13cb964572ee40 | null | raw | clipped_cusum | 0.00166667 | 0.05 | 0.006 |  |  |
| 1c13cb964572ee40 | null | median | cusum025 | 0.0166667 | 0.491 | 0.3965 |  |  |
| 1c13cb964572ee40 | null | median | cusum025 | 0.00166667 | 0.0345 | 0.0345 |  |  |
| 1c13cb964572ee40 | null | median | cusum050 | 0.0166667 | 0.486 | 0.391 |  |  |
| 1c13cb964572ee40 | null | median | cusum050 | 0.00166667 | 0.042 | 0.0415 |  |  |
| 1c13cb964572ee40 | null | median | ewma005 | 0.0166667 | 0.533 | 0.423 |  |  |
| 1c13cb964572ee40 | null | median | ewma005 | 0.00166667 | 0.036 | 0.036 |  |  |
| 1c13cb964572ee40 | null | median | ewma020 | 0.0166667 | 0.479 | 0.3725 |  |  |
| 1c13cb964572ee40 | null | median | ewma020 | 0.00166667 | 0.056 | 0.0555 |  |  |
| 1c13cb964572ee40 | null | median | mean24 | 0.0166667 | 0.4805 | 0.384 |  |  |
| 1c13cb964572ee40 | null | median | mean24 | 0.00166667 | 0.0445 | 0.044 |  |  |
| 1c13cb964572ee40 | null | median | mean168 | 0.0166667 | 0.5445 | 0.4265 |  |  |
| 1c13cb964572ee40 | null | median | mean168 | 0.00166667 | 0.0405 | 0.04 |  |  |
| 1c13cb964572ee40 | null | median | mean672 | 0.0166667 | 0.474 | 0.392 |  |  |
| 1c13cb964572ee40 | null | median | mean672 | 0.00166667 | 0.0465 | 0.0455 |  |  |
| 1c13cb964572ee40 | null | median | scan_multiscale | 0.0166667 | 0.4965 | 0.392 |  |  |
| 1c13cb964572ee40 | null | median | scan_multiscale | 0.00166667 | 0.036 | 0.0355 |  |  |
| 1c13cb964572ee40 | null | median | mosum24 | 0.0166667 | 0.47 | 0.3825 |  |  |
| 1c13cb964572ee40 | null | median | mosum24 | 0.00166667 | 0.0435 | 0.0425 |  |  |
| 1c13cb964572ee40 | null | median | mosum168 | 0.0166667 | 0.5315 | 0.414 |  |  |
| 1c13cb964572ee40 | null | median | mosum168 | 0.00166667 | 0.0485 | 0.047 |  |  |
| 1c13cb964572ee40 | null | median | ph_running | 0.0166667 | 0.479 | 0.381 |  |  |
| 1c13cb964572ee40 | null | median | ph_running | 0.00166667 | 0.042 | 0.0415 |  |  |
| 1c13cb964572ee40 | null | median | clipped_cusum | 0.0166667 | 0.487 | 0.3905 |  |  |
| 1c13cb964572ee40 | null | median | clipped_cusum | 0.00166667 | 0.044 | 0.043 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | cusum025 | 0.0166667 | 0.488 | 0.394 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | cusum025 | 0.00166667 | 0.0355 | 0.0355 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | cusum050 | 0.0166667 | 0.4855 | 0.392 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | cusum050 | 0.00166667 | 0.0425 | 0.042 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | ewma005 | 0.0166667 | 0.5275 | 0.4185 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | ewma005 | 0.00166667 | 0.035 | 0.035 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | ewma020 | 0.0166667 | 0.4835 | 0.377 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | ewma020 | 0.00166667 | 0.058 | 0.057 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | mean24 | 0.0166667 | 0.4695 | 0.3775 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | mean24 | 0.00166667 | 0.0465 | 0.046 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | mean168 | 0.0166667 | 0.5335 | 0.4195 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | mean168 | 0.00166667 | 0.0435 | 0.0425 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | mean672 | 0.0166667 | 0.477 | 0.392 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | mean672 | 0.00166667 | 0.0435 | 0.0425 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | scan_multiscale | 0.0166667 | 0.4925 | 0.3905 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | scan_multiscale | 0.00166667 | 0.035 | 0.035 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | mosum24 | 0.0166667 | 0.4575 | 0.3745 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | mosum24 | 0.00166667 | 0.0455 | 0.0445 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | mosum168 | 0.0166667 | 0.522 | 0.411 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | mosum168 | 0.00166667 | 0.0465 | 0.0455 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | ph_running | 0.0166667 | 0.479 | 0.3855 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | ph_running | 0.00166667 | 0.0435 | 0.043 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | clipped_cusum | 0.0166667 | 0.4795 | 0.388 |  |  |
| 1c13cb964572ee40 | null | leave_one_out | clipped_cusum | 0.00166667 | 0.043 | 0.0425 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | cusum025 | 0.0166667 | 0.4865 | 0.387 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | cusum025 | 0.00166667 | 0.036 | 0.036 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | cusum050 | 0.0166667 | 0.4775 | 0.388 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | cusum050 | 0.00166667 | 0.0455 | 0.0445 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | ewma005 | 0.0166667 | 0.5375 | 0.427 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | ewma005 | 0.00166667 | 0.038 | 0.037 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | ewma020 | 0.0166667 | 0.461 | 0.365 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | ewma020 | 0.00166667 | 0.0625 | 0.0605 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | mean24 | 0.0166667 | 0.4745 | 0.3835 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | mean24 | 0.00166667 | 0.043 | 0.042 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | mean168 | 0.0166667 | 0.5275 | 0.4225 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | mean168 | 0.00166667 | 0.0385 | 0.0385 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | mean672 | 0.0166667 | 0.473 | 0.397 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | mean672 | 0.00166667 | 0.0495 | 0.0485 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | scan_multiscale | 0.0166667 | 0.484 | 0.387 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | scan_multiscale | 0.00166667 | 0.0405 | 0.039 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | mosum24 | 0.0166667 | 0.4505 | 0.3695 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | mosum24 | 0.00166667 | 0.04 | 0.0395 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | mosum168 | 0.0166667 | 0.496 | 0.395 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | mosum168 | 0.00166667 | 0.0425 | 0.0415 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | ph_running | 0.0166667 | 0.4635 | 0.3815 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | ph_running | 0.00166667 | 0.0445 | 0.044 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | clipped_cusum | 0.0166667 | 0.4855 | 0.387 |  |  |
| 1c13cb964572ee40 | null | pca_fixed | clipped_cusum | 0.00166667 | 0.042 | 0.0415 |  |  |
| 1c13cb964572ee40 | common_event | raw | cusum025 | 0.0166667 | 0 | 0.3675 | 0.18358333333333335 | 73.0 |
| 1c13cb964572ee40 | common_event | raw | cusum025 | 0.00166667 | 0 | 0.1025 | 0.02125 | 190.0 |
| 1c13cb964572ee40 | common_event | raw | cusum050 | 0.0166667 | 0 | 0.3575 | 0.17058333333333334 | 64.0 |
| 1c13cb964572ee40 | common_event | raw | cusum050 | 0.00166667 | 0 | 0.0825 | 0.023333333333333334 | 67.0 |
| 1c13cb964572ee40 | common_event | raw | ewma005 | 0.0166667 | 0 | 0.2225 | 0.08958333333333333 | 55.0 |
| 1c13cb964572ee40 | common_event | raw | ewma005 | 0.00166667 | 0 | 0.0325 | 0.012416666666666666 | 42.0 |
| 1c13cb964572ee40 | common_event | raw | ewma020 | 0.0166667 | 0 | 0.23 | 0.050583333333333334 | 52.0 |
| 1c13cb964572ee40 | common_event | raw | ewma020 | 0.00166667 | 0 | 0.035 | 0.007833333333333333 | 55.0 |
| 1c13cb964572ee40 | common_event | raw | mean24 | 0.0166667 | 0 | 0.1575 | 0.059500000000000004 | 60.0 |
| 1c13cb964572ee40 | common_event | raw | mean24 | 0.00166667 | 0 | 0.025 | 0.01125 | 44.0 |
| 1c13cb964572ee40 | common_event | raw | mean168 | 0.0166667 | 0 | 0.38 | 0.16991666666666666 | 78.0 |
| 1c13cb964572ee40 | common_event | raw | mean168 | 0.00166667 | 0 | 0.105 | 0.033666666666666664 | 93.0 |
| 1c13cb964572ee40 | common_event | raw | mean672 | 0.0166667 | 0 | 0.2375 | 0.11716666666666667 | 491.0 |
| 1c13cb964572ee40 | common_event | raw | mean672 | 0.00166667 | 0 | 0.0725 | 0.018250000000000002 | 491.0 |
| 1c13cb964572ee40 | common_event | raw | scan_multiscale | 0.0166667 | 0 | 0.265 | 0.11350000000000002 | 65.0 |
| 1c13cb964572ee40 | common_event | raw | scan_multiscale | 0.00166667 | 0 | 0.0425 | 0.014500000000000002 | 64.0 |
| 1c13cb964572ee40 | common_event | raw | mosum24 | 0.0166667 | 0 | 0.0825 | 0.021583333333333333 | 157.0 |
| 1c13cb964572ee40 | common_event | raw | mosum24 | 0.00166667 | 0 | 0.0225 | 0.0051666666666666675 | 22.0 |
| 1c13cb964572ee40 | common_event | raw | mosum168 | 0.0166667 | 0 | 0.2225 | 0.08425 | 155.0 |
| 1c13cb964572ee40 | common_event | raw | mosum168 | 0.00166667 | 0 | 0.0725 | 0.013999999999999999 | 155.0 |
| 1c13cb964572ee40 | common_event | raw | ph_running | 0.0166667 | 0 | 0.17 | 0.056999999999999995 | 74.0 |
| 1c13cb964572ee40 | common_event | raw | ph_running | 0.00166667 | 0 | 0.0225 | 0.0020833333333333333 | 287.0 |
| 1c13cb964572ee40 | common_event | raw | clipped_cusum | 0.0166667 | 0 | 0.3775 | 0.18658333333333332 | 74.0 |
| 1c13cb964572ee40 | common_event | raw | clipped_cusum | 0.00166667 | 0 | 0.1 | 0.018916666666666665 | 198.0 |
| 1c13cb964572ee40 | common_event | median | cusum025 | 0.0166667 | 0 | 0.425 | 0.014499999999999999 | 248.5 |
| 1c13cb964572ee40 | common_event | median | cusum025 | 0.00166667 | 0 | 0.04 | 0.0008333333333333334 | 286.0 |
| 1c13cb964572ee40 | common_event | median | cusum050 | 0.0166667 | 0 | 0.39 | 0.012916666666666665 | 255.0 |
| 1c13cb964572ee40 | common_event | median | cusum050 | 0.00166667 | 0 | 0.0425 | 0.0010833333333333333 | 257.0 |
| 1c13cb964572ee40 | common_event | median | ewma005 | 0.0166667 | 0 | 0.395 | 0.013000000000000001 | 250.0 |
| 1c13cb964572ee40 | common_event | median | ewma005 | 0.00166667 | 0 | 0.02 | 0.0005 | 306.5 |
| 1c13cb964572ee40 | common_event | median | ewma020 | 0.0166667 | 0 | 0.39 | 0.01275 | 234.0 |
| 1c13cb964572ee40 | common_event | median | ewma020 | 0.00166667 | 0 | 0.0525 | 0.0015000000000000002 | 235.0 |
| 1c13cb964572ee40 | common_event | median | mean24 | 0.0166667 | 0 | 0.3925 | 0.0125 | 245.0 |
| 1c13cb964572ee40 | common_event | median | mean24 | 0.00166667 | 0 | 0.045 | 0.00125 | 268.0 |
| 1c13cb964572ee40 | common_event | median | mean168 | 0.0166667 | 0 | 0.43 | 0.016083333333333335 | 264.0 |
| 1c13cb964572ee40 | common_event | median | mean168 | 0.00166667 | 0 | 0.035 | 0.001 | 384.5 |
| 1c13cb964572ee40 | common_event | median | mean672 | 0.0166667 | 0 | 0.3675 | 0.014583333333333332 | 491.0 |
| 1c13cb964572ee40 | common_event | median | mean672 | 0.00166667 | 0 | 0.04 | 0.0013333333333333335 | 494.5 |
| 1c13cb964572ee40 | common_event | median | scan_multiscale | 0.0166667 | 0 | 0.3975 | 0.013000000000000001 | 242.5 |
| 1c13cb964572ee40 | common_event | median | scan_multiscale | 0.00166667 | 0 | 0.035 | 0.001 | 266.0 |
| 1c13cb964572ee40 | common_event | median | mosum24 | 0.0166667 | 0 | 0.41 | 0.014083333333333331 | 292.0 |
| 1c13cb964572ee40 | common_event | median | mosum24 | 0.00166667 | 0 | 0.05 | 0.0014166666666666666 | 259.0 |
| 1c13cb964572ee40 | common_event | median | mosum168 | 0.0166667 | 0 | 0.4475 | 0.019 | 329.5 |
| 1c13cb964572ee40 | common_event | median | mosum168 | 0.00166667 | 0 | 0.035 | 0.0011666666666666668 | 279.0 |
| 1c13cb964572ee40 | common_event | median | ph_running | 0.0166667 | 0 | 0.405 | 0.016583333333333335 | 374.0 |
| 1c13cb964572ee40 | common_event | median | ph_running | 0.00166667 | 0 | 0.035 | 0.00125 | 446.0 |
| 1c13cb964572ee40 | common_event | median | clipped_cusum | 0.0166667 | 0 | 0.4175 | 0.013833333333333333 | 256.5 |
| 1c13cb964572ee40 | common_event | median | clipped_cusum | 0.00166667 | 0 | 0.0375 | 0.0008333333333333334 | 335.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | cusum025 | 0.0166667 | 0 | 0.4225 | 0.014499999999999999 | 250.5 |
| 1c13cb964572ee40 | common_event | leave_one_out | cusum025 | 0.00166667 | 0 | 0.04 | 0.0008333333333333334 | 286.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | cusum050 | 0.0166667 | 0 | 0.385 | 0.012333333333333333 | 251.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | cusum050 | 0.00166667 | 0 | 0.0475 | 0.0011666666666666668 | 308.5 |
| 1c13cb964572ee40 | common_event | leave_one_out | ewma005 | 0.0166667 | 0 | 0.385 | 0.012666666666666666 | 250.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | ewma005 | 0.00166667 | 0 | 0.025 | 0.0005833333333333334 | 254.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | ewma020 | 0.0166667 | 0 | 0.3975 | 0.012833333333333334 | 230.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | ewma020 | 0.00166667 | 0 | 0.05 | 0.0014166666666666666 | 248.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | mean24 | 0.0166667 | 0 | 0.3825 | 0.011666666666666665 | 247.5 |
| 1c13cb964572ee40 | common_event | leave_one_out | mean24 | 0.00166667 | 0 | 0.0375 | 0.001 | 244.5 |
| 1c13cb964572ee40 | common_event | leave_one_out | mean168 | 0.0166667 | 0 | 0.415 | 0.01591666666666667 | 263.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | mean168 | 0.00166667 | 0 | 0.0375 | 0.0010833333333333333 | 382.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | mean672 | 0.0166667 | 0 | 0.385 | 0.0155 | 491.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | mean672 | 0.00166667 | 0 | 0.04 | 0.0013333333333333335 | 492.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | scan_multiscale | 0.0166667 | 0 | 0.4025 | 0.012833333333333332 | 247.5 |
| 1c13cb964572ee40 | common_event | leave_one_out | scan_multiscale | 0.00166667 | 0 | 0.0325 | 0.0009166666666666668 | 262.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | mosum24 | 0.0166667 | 0 | 0.415 | 0.014000000000000002 | 286.5 |
| 1c13cb964572ee40 | common_event | leave_one_out | mosum24 | 0.00166667 | 0 | 0.04 | 0.0010833333333333333 | 259.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | mosum168 | 0.0166667 | 0 | 0.4425 | 0.018833333333333334 | 332.5 |
| 1c13cb964572ee40 | common_event | leave_one_out | mosum168 | 0.00166667 | 0 | 0.0325 | 0.0010833333333333333 | 273.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | ph_running | 0.0166667 | 0 | 0.41 | 0.016666666666666666 | 376.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | ph_running | 0.00166667 | 0 | 0.04 | 0.0014166666666666666 | 426.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | clipped_cusum | 0.0166667 | 0 | 0.4375 | 0.014583333333333335 | 258.0 |
| 1c13cb964572ee40 | common_event | leave_one_out | clipped_cusum | 0.00166667 | 0 | 0.04 | 0.0009166666666666668 | 309.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | cusum025 | 0.0166667 | 0 | 0.405 | 0.013916666666666666 | 256.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | cusum025 | 0.00166667 | 0 | 0.0375 | 0.0009166666666666668 | 311.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | cusum050 | 0.0166667 | 0 | 0.3675 | 0.011916666666666666 | 254.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | cusum050 | 0.00166667 | 0 | 0.0375 | 0.0009166666666666668 | 228.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | ewma005 | 0.0166667 | 0 | 0.3925 | 0.012833333333333332 | 253.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | ewma005 | 0.00166667 | 0 | 0.0275 | 0.0006666666666666666 | 247.5 |
| 1c13cb964572ee40 | common_event | pca_fixed | ewma020 | 0.0166667 | 0 | 0.385 | 0.012333333333333333 | 245.5 |
| 1c13cb964572ee40 | common_event | pca_fixed | ewma020 | 0.00166667 | 0 | 0.0475 | 0.0013333333333333333 | 235.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | mean24 | 0.0166667 | 0 | 0.395 | 0.0115 | 255.5 |
| 1c13cb964572ee40 | common_event | pca_fixed | mean24 | 0.00166667 | 0 | 0.025 | 0.0006666666666666666 | 264.5 |
| 1c13cb964572ee40 | common_event | pca_fixed | mean168 | 0.0166667 | 0 | 0.4025 | 0.014916666666666667 | 293.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | mean168 | 0.00166667 | 0 | 0.035 | 0.001 | 383.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | mean672 | 0.0166667 | 0 | 0.3625 | 0.014416666666666666 | 491.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | mean672 | 0.00166667 | 0 | 0.0525 | 0.0017500000000000003 | 491.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | scan_multiscale | 0.0166667 | 0 | 0.3975 | 0.012333333333333333 | 258.5 |
| 1c13cb964572ee40 | common_event | pca_fixed | scan_multiscale | 0.00166667 | 0 | 0.0225 | 0.0006666666666666668 | 318.5 |
| 1c13cb964572ee40 | common_event | pca_fixed | mosum24 | 0.0166667 | 0 | 0.41 | 0.01375 | 283.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | mosum24 | 0.00166667 | 0 | 0.0325 | 0.001 | 355.5 |
| 1c13cb964572ee40 | common_event | pca_fixed | mosum168 | 0.0166667 | 0 | 0.4375 | 0.018166666666666668 | 329.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | mosum168 | 0.00166667 | 0 | 0.0375 | 0.00125 | 249.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | ph_running | 0.0166667 | 0 | 0.4375 | 0.017416666666666667 | 378.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | ph_running | 0.00166667 | 0 | 0.04 | 0.0013333333333333335 | 430.5 |
| 1c13cb964572ee40 | common_event | pca_fixed | clipped_cusum | 0.0166667 | 0 | 0.405 | 0.01325 | 273.0 |
| 1c13cb964572ee40 | common_event | pca_fixed | clipped_cusum | 0.00166667 | 0 | 0.045 | 0.0011666666666666668 | 334.5 |
| 1c13cb964572ee40 | local10 | raw | cusum025 | 0.0166667 | 0.3725 | 0.88 | 0.8041666666666667 | 303.0 |
| 1c13cb964572ee40 | local10 | raw | cusum025 | 0.00166667 | 0.0125 | 0.6475 | 0.5508333333333333 | 383.0 |
| 1c13cb964572ee40 | local10 | raw | cusum050 | 0.0166667 | 0.3575 | 0.495 | 0.3891666666666667 | 314.0 |
| 1c13cb964572ee40 | local10 | raw | cusum050 | 0.00166667 | 0.0275 | 0.2175 | 0.15833333333333335 | 377.5 |
| 1c13cb964572ee40 | local10 | raw | ewma005 | 0.0166667 | 0.4325 | 0.185 | 0.1125 | 331.0 |
| 1c13cb964572ee40 | local10 | raw | ewma005 | 0.00166667 | 0.0175 | 0.025 | 0.0125 | 420.0 |
| 1c13cb964572ee40 | local10 | raw | ewma020 | 0.0166667 | 0.4075 | 0.13 | 0.065 | 307.5 |
| 1c13cb964572ee40 | local10 | raw | ewma020 | 0.00166667 | 0.0275 | 0.005 | 0.003333333333333333 | 334.0 |
| 1c13cb964572ee40 | local10 | raw | mean24 | 0.0166667 | 0.52 | 0.1275 | 0.07916666666666666 | 341.0 |
| 1c13cb964572ee40 | local10 | raw | mean24 | 0.00166667 | 0.0075 | 0.0175 | 0.008333333333333333 | 336.5 |
| 1c13cb964572ee40 | local10 | raw | mean168 | 0.0166667 | 0.3175 | 0.5925 | 0.5016666666666667 | 267.0 |
| 1c13cb964572ee40 | local10 | raw | mean168 | 0.00166667 | 0.0125 | 0.2375 | 0.15749999999999997 | 276.0 |
| 1c13cb964572ee40 | local10 | raw | mean672 | 0.0166667 | 0.3575 | 0.9525 | 0.8991666666666666 | 491.0 |
| 1c13cb964572ee40 | local10 | raw | mean672 | 0.00166667 | 0.005 | 0.695 | 0.5975 | 491.0 |
| 1c13cb964572ee40 | local10 | raw | scan_multiscale | 0.0166667 | 0.495 | 0.5 | 0.38583333333333336 | 351.0 |
| 1c13cb964572ee40 | local10 | raw | scan_multiscale | 0.00166667 | 0.005 | 0.0775 | 0.05083333333333333 | 456.0 |
| 1c13cb964572ee40 | local10 | raw | mosum24 | 0.0166667 | 0.4825 | 0.0775 | 0.016666666666666666 | 322.0 |
| 1c13cb964572ee40 | local10 | raw | mosum24 | 0.00166667 | 0.0225 | 0.0075 | 0.0 |  |
| 1c13cb964572ee40 | local10 | raw | mosum168 | 0.0166667 | 0.2825 | 0.255 | 0.16833333333333333 | 162.0 |
| 1c13cb964572ee40 | local10 | raw | mosum168 | 0.00166667 | 0.07 | 0.0575 | 0.03583333333333333 | 164.0 |
| 1c13cb964572ee40 | local10 | raw | ph_running | 0.0166667 | 0.615 | 0.6125 | 0.49916666666666665 | 324.0 |
| 1c13cb964572ee40 | local10 | raw | ph_running | 0.00166667 | 0.04 | 0.315 | 0.23083333333333333 | 385.0 |
| 1c13cb964572ee40 | local10 | raw | clipped_cusum | 0.0166667 | 0.375 | 0.8925 | 0.8166666666666665 | 299.0 |
| 1c13cb964572ee40 | local10 | raw | clipped_cusum | 0.00166667 | 0.0225 | 0.6625 | 0.5683333333333332 | 377.0 |
| 1c13cb964572ee40 | local10 | median | cusum025 | 0.0166667 | 0.165 | 1 | 0.9975 | 43.0 |
| 1c13cb964572ee40 | local10 | median | cusum025 | 0.00166667 | 0.015 | 1 | 1.0 | 62.0 |
| 1c13cb964572ee40 | local10 | median | cusum050 | 0.0166667 | 0.24 | 1 | 0.9966666666666666 | 52.0 |
| 1c13cb964572ee40 | local10 | median | cusum050 | 0.00166667 | 0.0125 | 1 | 0.9991666666666668 | 75.0 |
| 1c13cb964572ee40 | local10 | median | ewma005 | 0.0166667 | 0.205 | 1 | 0.9975 | 52.0 |
| 1c13cb964572ee40 | local10 | median | ewma005 | 0.00166667 | 0.01 | 1 | 0.9775 | 111.0 |
| 1c13cb964572ee40 | local10 | median | ewma020 | 0.0166667 | 0.27 | 0.915 | 0.5383333333333333 | 221.5 |
| 1c13cb964572ee40 | local10 | median | ewma020 | 0.00166667 | 0.0225 | 0.4225 | 0.15166666666666664 | 258.5 |
| 1c13cb964572ee40 | local10 | median | mean24 | 0.0166667 | 0.205 | 1 | 0.9941666666666665 | 65.0 |
| 1c13cb964572ee40 | local10 | median | mean24 | 0.00166667 | 0.015 | 0.9975 | 0.8333333333333333 | 166.0 |
| 1c13cb964572ee40 | local10 | median | mean168 | 0.0166667 | 0.0825 | 1 | 0.9991666666666668 | 70.0 |
| 1c13cb964572ee40 | local10 | median | mean168 | 0.00166667 | 0.0075 | 1 | 1.0 | 89.0 |
| 1c13cb964572ee40 | local10 | median | mean672 | 0.0166667 | 0.0075 | 1 | 1.0 | 491.0 |
| 1c13cb964572ee40 | local10 | median | mean672 | 0.00166667 | 0 | 1 | 1.0 | 491.0 |
| 1c13cb964572ee40 | local10 | median | scan_multiscale | 0.0166667 | 0.19 | 1 | 0.9975 | 53.0 |
| 1c13cb964572ee40 | local10 | median | scan_multiscale | 0.00166667 | 0.0125 | 1 | 1.0 | 70.0 |
| 1c13cb964572ee40 | local10 | median | mosum24 | 0.0166667 | 0.3525 | 0.52 | 0.1075 | 22.0 |
| 1c13cb964572ee40 | local10 | median | mosum24 | 0.00166667 | 0.015 | 0.095 | 0.028333333333333332 | 23.0 |
| 1c13cb964572ee40 | local10 | median | mosum168 | 0.0166667 | 0.3225 | 1 | 0.9991666666666665 | 155.0 |
| 1c13cb964572ee40 | local10 | median | mosum168 | 0.00166667 | 0.0325 | 1 | 0.9816666666666667 | 155.0 |
| 1c13cb964572ee40 | local10 | median | ph_running | 0.0166667 | 0.045 | 1 | 1.0 | 81.0 |
| 1c13cb964572ee40 | local10 | median | ph_running | 0.00166667 | 0 | 1 | 1.0 | 126.0 |
| 1c13cb964572ee40 | local10 | median | clipped_cusum | 0.0166667 | 0.1575 | 1 | 0.9975 | 42.0 |
| 1c13cb964572ee40 | local10 | median | clipped_cusum | 0.00166667 | 0.01 | 1 | 1.0 | 58.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | cusum025 | 0.0166667 | 0.1625 | 1 | 0.9975 | 43.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | cusum025 | 0.00166667 | 0.0125 | 1 | 1.0 | 61.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | cusum050 | 0.0166667 | 0.235 | 1 | 0.9966666666666666 | 51.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | cusum050 | 0.00166667 | 0.015 | 1 | 0.9991666666666668 | 72.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | ewma005 | 0.0166667 | 0.2 | 1 | 0.9983333333333334 | 51.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | ewma005 | 0.00166667 | 0.0075 | 1 | 0.9825 | 106.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | ewma020 | 0.0166667 | 0.28 | 0.9275 | 0.555 | 218.5 |
| 1c13cb964572ee40 | local10 | leave_one_out | ewma020 | 0.00166667 | 0.0225 | 0.4325 | 0.15666666666666665 | 254.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | mean24 | 0.0166667 | 0.2125 | 1 | 0.995 | 62.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | mean24 | 0.00166667 | 0.02 | 0.9975 | 0.8533333333333333 | 159.5 |
| 1c13cb964572ee40 | local10 | leave_one_out | mean168 | 0.0166667 | 0.095 | 1 | 0.9991666666666668 | 69.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | mean168 | 0.00166667 | 0.0075 | 1 | 1.0 | 88.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | mean672 | 0.0166667 | 0.0075 | 1 | 1.0 | 491.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | mean672 | 0.00166667 | 0 | 1 | 1.0 | 491.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | scan_multiscale | 0.0166667 | 0.1875 | 1 | 0.9966666666666667 | 52.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | scan_multiscale | 0.00166667 | 0.015 | 1 | 1.0 | 69.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | mosum24 | 0.0166667 | 0.3675 | 0.4925 | 0.09666666666666666 | 21.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | mosum24 | 0.00166667 | 0.0175 | 0.095 | 0.0275 | 23.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | mosum168 | 0.0166667 | 0.32 | 1 | 0.9991666666666665 | 155.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | mosum168 | 0.00166667 | 0.0325 | 1 | 0.985 | 155.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | ph_running | 0.0166667 | 0.0375 | 1 | 1.0 | 80.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | ph_running | 0.00166667 | 0 | 1 | 1.0 | 125.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | clipped_cusum | 0.0166667 | 0.1575 | 1 | 0.9975 | 41.0 |
| 1c13cb964572ee40 | local10 | leave_one_out | clipped_cusum | 0.00166667 | 0.01 | 1 | 1.0 | 57.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | cusum025 | 0.0166667 | 0.19 | 1 | 0.9966666666666666 | 42.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | cusum025 | 0.00166667 | 0.015 | 1 | 1.0 | 59.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | cusum050 | 0.0166667 | 0.2425 | 1 | 0.9966666666666666 | 49.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | cusum050 | 0.00166667 | 0.02 | 1 | 1.0 | 68.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | ewma005 | 0.0166667 | 0.21 | 1 | 0.9975 | 49.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | ewma005 | 0.00166667 | 0.0075 | 1 | 0.9833333333333333 | 101.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | ewma020 | 0.0166667 | 0.285 | 0.925 | 0.56 | 216.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | ewma020 | 0.00166667 | 0.0275 | 0.44 | 0.15916666666666665 | 247.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | mean24 | 0.0166667 | 0.2225 | 1 | 0.9941666666666665 | 60.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | mean24 | 0.00166667 | 0.0125 | 1 | 0.8633333333333334 | 153.5 |
| 1c13cb964572ee40 | local10 | pca_fixed | mean168 | 0.0166667 | 0.0925 | 1 | 0.9991666666666668 | 69.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | mean168 | 0.00166667 | 0.0025 | 1 | 1.0 | 87.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | mean672 | 0.0166667 | 0.01 | 1 | 1.0 | 491.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | mean672 | 0.00166667 | 0 | 1 | 1.0 | 491.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | scan_multiscale | 0.0166667 | 0.21 | 1 | 0.9975 | 52.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | scan_multiscale | 0.00166667 | 0.01 | 1 | 1.0 | 67.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | mosum24 | 0.0166667 | 0.3675 | 0.5 | 0.10333333333333332 | 21.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | mosum24 | 0.00166667 | 0.02 | 0.0975 | 0.02666666666666666 | 22.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | mosum168 | 0.0166667 | 0.325 | 1 | 0.9991666666666665 | 155.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | mosum168 | 0.00166667 | 0.03 | 1 | 0.9908333333333332 | 155.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | ph_running | 0.0166667 | 0.06 | 1 | 1.0 | 79.5 |
| 1c13cb964572ee40 | local10 | pca_fixed | ph_running | 0.00166667 | 0 | 1 | 1.0 | 120.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | clipped_cusum | 0.0166667 | 0.1775 | 1 | 0.9966666666666666 | 40.0 |
| 1c13cb964572ee40 | local10 | pca_fixed | clipped_cusum | 0.00166667 | 0.0075 | 1 | 0.9991666666666668 | 57.0 |
| 1c13cb964572ee40 | mass60 | raw | cusum025 | 0.0166667 | 0.2375 | 0.95 | 0.8152777777777778 | 308.0 |
| 1c13cb964572ee40 | mass60 | raw | cusum025 | 0.00166667 | 0.035 | 0.7625 | 0.5179166666666667 | 377.0 |
| 1c13cb964572ee40 | mass60 | raw | cusum050 | 0.0166667 | 0.265 | 0.565 | 0.35444444444444445 | 285.5 |
| 1c13cb964572ee40 | mass60 | raw | cusum050 | 0.00166667 | 0.025 | 0.285 | 0.15374999999999997 | 370.0 |
| 1c13cb964572ee40 | mass60 | raw | ewma005 | 0.0166667 | 0.175 | 0.2625 | 0.12208333333333332 | 243.0 |
| 1c13cb964572ee40 | mass60 | raw | ewma005 | 0.00166667 | 0 | 0.0325 | 0.008194444444444443 | 369.0 |
| 1c13cb964572ee40 | mass60 | raw | ewma020 | 0.0166667 | 0.21 | 0.2675 | 0.07527777777777776 | 235.5 |
| 1c13cb964572ee40 | mass60 | raw | ewma020 | 0.00166667 | 0 | 0.025 | 0.002916666666666667 | 322.0 |
| 1c13cb964572ee40 | mass60 | raw | mean24 | 0.0166667 | 0.225 | 0.22 | 0.08763888888888889 | 241.0 |
| 1c13cb964572ee40 | mass60 | raw | mean24 | 0.00166667 | 0.0025 | 0.0175 | 0.005833333333333334 | 415.0 |
| 1c13cb964572ee40 | mass60 | raw | mean168 | 0.0166667 | 0.2575 | 0.705 | 0.47125 | 244.0 |
| 1c13cb964572ee40 | mass60 | raw | mean168 | 0.00166667 | 0.0675 | 0.3175 | 0.16263888888888886 | 278.0 |
| 1c13cb964572ee40 | mass60 | raw | mean672 | 0.0166667 | 0.2225 | 0.98 | 0.9184722222222222 | 491.0 |
| 1c13cb964572ee40 | mass60 | raw | mean672 | 0.00166667 | 0.05 | 0.8075 | 0.5884722222222222 | 491.0 |
| 1c13cb964572ee40 | mass60 | raw | scan_multiscale | 0.0166667 | 0.29 | 0.57 | 0.34625 | 335.0 |
| 1c13cb964572ee40 | mass60 | raw | scan_multiscale | 0.00166667 | 0.0025 | 0.165 | 0.06166666666666666 | 450.5 |
| 1c13cb964572ee40 | mass60 | raw | mosum24 | 0.0166667 | 0.2075 | 0.09 | 0.020555555555555553 | 249.0 |
| 1c13cb964572ee40 | mass60 | raw | mosum24 | 0.00166667 | 0.015 | 0.0125 | 0.0018055555555555555 | 253.0 |
| 1c13cb964572ee40 | mass60 | raw | mosum168 | 0.0166667 | 0.2725 | 0.3475 | 0.16847222222222222 | 162.0 |
| 1c13cb964572ee40 | mass60 | raw | mosum168 | 0.00166667 | 0.0275 | 0.115 | 0.041944444444444444 | 163.0 |
| 1c13cb964572ee40 | mass60 | raw | ph_running | 0.0166667 | 0.225 | 0.735 | 0.5393055555555556 | 330.0 |
| 1c13cb964572ee40 | mass60 | raw | ph_running | 0.00166667 | 0.0075 | 0.48 | 0.24541666666666664 | 403.0 |
| 1c13cb964572ee40 | mass60 | raw | clipped_cusum | 0.0166667 | 0.2325 | 0.9525 | 0.8270833333333333 | 303.0 |
| 1c13cb964572ee40 | mass60 | raw | clipped_cusum | 0.00166667 | 0.035 | 0.7875 | 0.5398611111111111 | 375.0 |
| 1c13cb964572ee40 | mass60 | median | cusum025 | 0.0166667 | 0.04 | 1 | 0.8223611111111111 | 203.0 |
| 1c13cb964572ee40 | mass60 | median | cusum025 | 0.00166667 | 0.0025 | 1 | 0.6351388888888888 | 276.0 |
| 1c13cb964572ee40 | mass60 | median | cusum050 | 0.0166667 | 0.04 | 0.995 | 0.24583333333333335 | 265.0 |
| 1c13cb964572ee40 | mass60 | median | cusum050 | 0.00166667 | 0.005 | 0.7475 | 0.07097222222222223 | 292.0 |
| 1c13cb964572ee40 | mass60 | median | ewma005 | 0.0166667 | 0.0425 | 1 | 0.3790277777777778 | 253.0 |
| 1c13cb964572ee40 | mass60 | median | ewma005 | 0.00166667 | 0.0025 | 0.6775 | 0.05916666666666668 | 284.0 |
| 1c13cb964572ee40 | mass60 | median | ewma020 | 0.0166667 | 0.04 | 0.755 | 0.07138888888888889 | 269.0 |
| 1c13cb964572ee40 | mass60 | median | ewma020 | 0.00166667 | 0.0025 | 0.1625 | 0.009583333333333334 | 257.0 |
| 1c13cb964572ee40 | mass60 | median | mean24 | 0.0166667 | 0.05 | 0.985 | 0.23722222222222222 | 264.0 |
| 1c13cb964572ee40 | mass60 | median | mean24 | 0.00166667 | 0.01 | 0.515 | 0.03902777777777778 | 259.0 |
| 1c13cb964572ee40 | mass60 | median | mean168 | 0.0166667 | 0.0225 | 1 | 0.9565277777777779 | 163.0 |
| 1c13cb964572ee40 | mass60 | median | mean168 | 0.00166667 | 0 | 1 | 0.6891666666666666 | 228.0 |
| 1c13cb964572ee40 | mass60 | median | mean672 | 0.0166667 | 0 | 1 | 0.99375 | 491.0 |
| 1c13cb964572ee40 | mass60 | median | mean672 | 0.00166667 | 0 | 1 | 0.926388888888889 | 491.0 |
| 1c13cb964572ee40 | mass60 | median | scan_multiscale | 0.0166667 | 0.0475 | 1 | 0.9111111111111111 | 261.0 |
| 1c13cb964572ee40 | mass60 | median | scan_multiscale | 0.00166667 | 0.005 | 1 | 0.6575 | 330.0 |
| 1c13cb964572ee40 | mass60 | median | mosum24 | 0.0166667 | 0.1675 | 0.455 | 0.020972222222222222 | 87.0 |
| 1c13cb964572ee40 | mass60 | median | mosum24 | 0.00166667 | 0.01 | 0.055 | 0.0022222222222222222 | 165.5 |
| 1c13cb964572ee40 | mass60 | median | mosum168 | 0.0166667 | 0.13 | 1 | 0.35763888888888895 | 159.0 |
| 1c13cb964572ee40 | mass60 | median | mosum168 | 0.00166667 | 0.0125 | 0.8825 | 0.10583333333333333 | 161.0 |
| 1c13cb964572ee40 | mass60 | median | ph_running | 0.0166667 | 0 | 1 | 0.68125 | 249.0 |
| 1c13cb964572ee40 | mass60 | median | ph_running | 0.00166667 | 0 | 1 | 0.3680555555555556 | 346.0 |
| 1c13cb964572ee40 | mass60 | median | clipped_cusum | 0.0166667 | 0.04 | 1 | 0.8181944444444444 | 200.0 |
| 1c13cb964572ee40 | mass60 | median | clipped_cusum | 0.00166667 | 0.005 | 1 | 0.6383333333333333 | 270.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | cusum025 | 0.0166667 | 0.04 | 1 | 0.8273611111111111 | 200.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | cusum025 | 0.00166667 | 0.0025 | 1 | 0.6438888888888888 | 274.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | cusum050 | 0.0166667 | 0.04 | 0.995 | 0.2513888888888889 | 265.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | cusum050 | 0.00166667 | 0.0075 | 0.7525 | 0.07138888888888889 | 291.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | ewma005 | 0.0166667 | 0.04 | 1 | 0.38625 | 253.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | ewma005 | 0.00166667 | 0.005 | 0.7 | 0.06333333333333334 | 285.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | ewma020 | 0.0166667 | 0.0375 | 0.755 | 0.07208333333333333 | 268.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | ewma020 | 0.00166667 | 0.0025 | 0.1775 | 0.010555555555555556 | 231.5 |
| 1c13cb964572ee40 | mass60 | leave_one_out | mean24 | 0.0166667 | 0.0475 | 0.985 | 0.2423611111111111 | 261.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | mean24 | 0.00166667 | 0.01 | 0.505 | 0.03875000000000001 | 256.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | mean168 | 0.0166667 | 0.0225 | 1 | 0.9591666666666667 | 162.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | mean168 | 0.00166667 | 0 | 1 | 0.7018055555555557 | 226.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | mean672 | 0.0166667 | 0 | 1 | 0.9941666666666665 | 491.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | mean672 | 0.00166667 | 0 | 1 | 0.928888888888889 | 491.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | scan_multiscale | 0.0166667 | 0.05 | 1 | 0.9184722222222222 | 255.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | scan_multiscale | 0.00166667 | 0.005 | 1 | 0.6740277777777777 | 328.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | mosum24 | 0.0166667 | 0.1525 | 0.4375 | 0.020277777777777777 | 80.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | mosum24 | 0.00166667 | 0.01 | 0.04 | 0.001388888888888889 | 165.5 |
| 1c13cb964572ee40 | mass60 | leave_one_out | mosum168 | 0.0166667 | 0.1275 | 1 | 0.3568055555555556 | 159.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | mosum168 | 0.00166667 | 0.015 | 0.875 | 0.1075 | 161.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | ph_running | 0.0166667 | 0 | 1 | 0.6852777777777778 | 249.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | ph_running | 0.00166667 | 0 | 1 | 0.37083333333333335 | 346.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | clipped_cusum | 0.0166667 | 0.04 | 1 | 0.8266666666666667 | 197.0 |
| 1c13cb964572ee40 | mass60 | leave_one_out | clipped_cusum | 0.00166667 | 0.005 | 1 | 0.6476388888888889 | 269.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | cusum025 | 0.0166667 | 0.0475 | 1 | 0.9355555555555556 | 170.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | cusum025 | 0.00166667 | 0 | 1 | 0.8269444444444446 | 243.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | cusum050 | 0.0166667 | 0.0425 | 1 | 0.3429166666666667 | 250.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | cusum050 | 0.00166667 | 0.005 | 0.9275 | 0.12680555555555556 | 289.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | ewma005 | 0.0166667 | 0.0425 | 1 | 0.5019444444444444 | 239.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | ewma005 | 0.00166667 | 0.0025 | 0.875 | 0.10569444444444445 | 284.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | ewma020 | 0.0166667 | 0.0375 | 0.8275 | 0.08638888888888889 | 273.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | ewma020 | 0.00166667 | 0.005 | 0.2325 | 0.014166666666666666 | 232.5 |
| 1c13cb964572ee40 | mass60 | pca_fixed | mean24 | 0.0166667 | 0.04 | 1 | 0.31569444444444444 | 253.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | mean24 | 0.00166667 | 0.0075 | 0.655 | 0.05888888888888889 | 268.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | mean168 | 0.0166667 | 0.0225 | 1 | 0.9883333333333334 | 148.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | mean168 | 0.00166667 | 0 | 1 | 0.8413888888888889 | 194.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | mean672 | 0.0166667 | 0 | 1 | 0.9990277777777777 | 491.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | mean672 | 0.00166667 | 0 | 1 | 0.9790277777777777 | 491.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | scan_multiscale | 0.0166667 | 0.0425 | 1 | 0.97375 | 206.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | scan_multiscale | 0.00166667 | 0.0075 | 1 | 0.8498611111111112 | 307.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | mosum24 | 0.0166667 | 0.1675 | 0.4675 | 0.022222222222222223 | 80.5 |
| 1c13cb964572ee40 | mass60 | pca_fixed | mosum24 | 0.00166667 | 0.01 | 0.0575 | 0.0025 | 23.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | mosum168 | 0.0166667 | 0.1375 | 1 | 0.46305555555555555 | 156.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | mosum168 | 0.00166667 | 0.01 | 0.9775 | 0.16444444444444442 | 160.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | ph_running | 0.0166667 | 0 | 1 | 0.79375 | 225.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | ph_running | 0.00166667 | 0 | 1 | 0.5173611111111112 | 324.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | clipped_cusum | 0.0166667 | 0.0375 | 1 | 0.9352777777777778 | 168.0 |
| 1c13cb964572ee40 | mass60 | pca_fixed | clipped_cusum | 0.00166667 | 0.0025 | 1 | 0.8223611111111111 | 238.0 |
| 1c13cb964572ee40 | mass100 | raw | cusum025 | 0.0166667 | 0 | 0.965 | 0.8059999999999999 | 309.0 |
| 1c13cb964572ee40 | mass100 | raw | cusum025 | 0.00166667 | 0 | 0.775 | 0.5503333333333333 | 384.0 |
| 1c13cb964572ee40 | mass100 | raw | cusum050 | 0.0166667 | 0 | 0.5875 | 0.369 | 313.0 |
| 1c13cb964572ee40 | mass100 | raw | cusum050 | 0.00166667 | 0 | 0.3325 | 0.14891666666666667 | 379.0 |
| 1c13cb964572ee40 | mass100 | raw | ewma005 | 0.0166667 | 0 | 0.2675 | 0.1115 | 296.5 |
| 1c13cb964572ee40 | mass100 | raw | ewma005 | 0.00166667 | 0 | 0.05 | 0.0175 | 239.5 |
| 1c13cb964572ee40 | mass100 | raw | ewma020 | 0.0166667 | 0 | 0.2675 | 0.068 | 232.0 |
| 1c13cb964572ee40 | mass100 | raw | ewma020 | 0.00166667 | 0 | 0.0325 | 0.00875 | 249.0 |
| 1c13cb964572ee40 | mass100 | raw | mean24 | 0.0166667 | 0 | 0.21 | 0.08116666666666666 | 252.0 |
| 1c13cb964572ee40 | mass100 | raw | mean24 | 0.00166667 | 0 | 0.04 | 0.013750000000000002 | 235.0 |
| 1c13cb964572ee40 | mass100 | raw | mean168 | 0.0166667 | 0 | 0.7475 | 0.4900833333333333 | 271.0 |
| 1c13cb964572ee40 | mass100 | raw | mean168 | 0.00166667 | 0 | 0.33 | 0.15025 | 310.0 |
| 1c13cb964572ee40 | mass100 | raw | mean672 | 0.0166667 | 0 | 0.985 | 0.9115833333333333 | 491.0 |
| 1c13cb964572ee40 | mass100 | raw | mean672 | 0.00166667 | 0 | 0.8225 | 0.5905 | 491.0 |
| 1c13cb964572ee40 | mass100 | raw | scan_multiscale | 0.0166667 | 0 | 0.62 | 0.3586666666666667 | 356.0 |
| 1c13cb964572ee40 | mass100 | raw | scan_multiscale | 0.00166667 | 0 | 0.1825 | 0.07158333333333333 | 416.0 |
| 1c13cb964572ee40 | mass100 | raw | mosum24 | 0.0166667 | 0 | 0.0775 | 0.018500000000000003 | 227.0 |
| 1c13cb964572ee40 | mass100 | raw | mosum24 | 0.00166667 | 0 | 0.01 | 0.0016666666666666666 | 396.0 |
| 1c13cb964572ee40 | mass100 | raw | mosum168 | 0.0166667 | 0 | 0.3925 | 0.1741666666666667 | 158.0 |
| 1c13cb964572ee40 | mass100 | raw | mosum168 | 0.00166667 | 0 | 0.135 | 0.04116666666666667 | 159.5 |
| 1c13cb964572ee40 | mass100 | raw | ph_running | 0.0166667 | 0 | 0.7675 | 0.5450833333333334 | 311.0 |
| 1c13cb964572ee40 | mass100 | raw | ph_running | 0.00166667 | 0 | 0.5125 | 0.2684166666666667 | 396.0 |
| 1c13cb964572ee40 | mass100 | raw | clipped_cusum | 0.0166667 | 0 | 0.9675 | 0.8184166666666667 | 305.0 |
| 1c13cb964572ee40 | mass100 | raw | clipped_cusum | 0.00166667 | 0 | 0.795 | 0.5718333333333334 | 380.0 |
| 1c13cb964572ee40 | mass100 | median | cusum025 | 0.0166667 | 0 | 0.395 | 0.012666666666666666 | 247.5 |
| 1c13cb964572ee40 | mass100 | median | cusum025 | 0.00166667 | 0 | 0.0225 | 0.0005833333333333334 | 190.0 |
| 1c13cb964572ee40 | mass100 | median | cusum050 | 0.0166667 | 0 | 0.3975 | 0.013166666666666667 | 256.5 |
| 1c13cb964572ee40 | mass100 | median | cusum050 | 0.00166667 | 0 | 0.0425 | 0.0011666666666666668 | 227.0 |
| 1c13cb964572ee40 | mass100 | median | ewma005 | 0.0166667 | 0 | 0.4425 | 0.013999999999999999 | 255.5 |
| 1c13cb964572ee40 | mass100 | median | ewma005 | 0.00166667 | 0 | 0.045 | 0.001 | 304.0 |
| 1c13cb964572ee40 | mass100 | median | ewma020 | 0.0166667 | 0 | 0.3675 | 0.011583333333333334 | 291.0 |
| 1c13cb964572ee40 | mass100 | median | ewma020 | 0.00166667 | 0 | 0.065 | 0.0015000000000000002 | 227.5 |
| 1c13cb964572ee40 | mass100 | median | mean24 | 0.0166667 | 0 | 0.415 | 0.013999999999999999 | 249.5 |
| 1c13cb964572ee40 | mass100 | median | mean24 | 0.00166667 | 0 | 0.0475 | 0.0011666666666666668 | 245.0 |
| 1c13cb964572ee40 | mass100 | median | mean168 | 0.0166667 | 0 | 0.3875 | 0.014083333333333331 | 273.0 |
| 1c13cb964572ee40 | mass100 | median | mean168 | 0.00166667 | 0 | 0.055 | 0.0015833333333333335 | 271.0 |
| 1c13cb964572ee40 | mass100 | median | mean672 | 0.0166667 | 0 | 0.3425 | 0.013500000000000002 | 491.0 |
| 1c13cb964572ee40 | mass100 | median | mean672 | 0.00166667 | 0 | 0.035 | 0.0011666666666666668 | 491.5 |
| 1c13cb964572ee40 | mass100 | median | scan_multiscale | 0.0166667 | 0 | 0.41 | 0.013916666666666667 | 259.0 |
| 1c13cb964572ee40 | mass100 | median | scan_multiscale | 0.00166667 | 0 | 0.0375 | 0.001 | 249.0 |
| 1c13cb964572ee40 | mass100 | median | mosum24 | 0.0166667 | 0 | 0.405 | 0.014333333333333333 | 287.0 |
| 1c13cb964572ee40 | mass100 | median | mosum24 | 0.00166667 | 0 | 0.0575 | 0.0015000000000000002 | 198.0 |
| 1c13cb964572ee40 | mass100 | median | mosum168 | 0.0166667 | 0 | 0.3675 | 0.014666666666666668 | 363.5 |
| 1c13cb964572ee40 | mass100 | median | mosum168 | 0.00166667 | 0 | 0.0375 | 0.00125 | 392.0 |
| 1c13cb964572ee40 | mass100 | median | ph_running | 0.0166667 | 0 | 0.3325 | 0.013500000000000002 | 362.5 |
| 1c13cb964572ee40 | mass100 | median | ph_running | 0.00166667 | 0 | 0.0275 | 0.0009166666666666668 | 404.0 |
| 1c13cb964572ee40 | mass100 | median | clipped_cusum | 0.0166667 | 0 | 0.39 | 0.012750000000000001 | 312.0 |
| 1c13cb964572ee40 | mass100 | median | clipped_cusum | 0.00166667 | 0 | 0.0225 | 0.0005833333333333334 | 377.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | cusum025 | 0.0166667 | 0 | 0.395 | 0.012916666666666667 | 251.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | cusum025 | 0.00166667 | 0 | 0.0225 | 0.0006666666666666666 | 174.5 |
| 1c13cb964572ee40 | mass100 | leave_one_out | cusum050 | 0.0166667 | 0 | 0.4 | 0.013416666666666665 | 254.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | cusum050 | 0.00166667 | 0 | 0.0425 | 0.0011666666666666668 | 227.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | ewma005 | 0.0166667 | 0 | 0.4325 | 0.013916666666666666 | 265.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | ewma005 | 0.00166667 | 0 | 0.045 | 0.001 | 304.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | ewma020 | 0.0166667 | 0 | 0.38 | 0.011833333333333333 | 272.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | ewma020 | 0.00166667 | 0 | 0.065 | 0.0014166666666666666 | 215.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | mean24 | 0.0166667 | 0 | 0.4125 | 0.014166666666666666 | 252.5 |
| 1c13cb964572ee40 | mass100 | leave_one_out | mean24 | 0.00166667 | 0 | 0.0475 | 0.0011666666666666668 | 298.5 |
| 1c13cb964572ee40 | mass100 | leave_one_out | mean168 | 0.0166667 | 0 | 0.3825 | 0.01425 | 273.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | mean168 | 0.00166667 | 0 | 0.0525 | 0.0015000000000000002 | 325.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | mean672 | 0.0166667 | 0 | 0.3525 | 0.014083333333333331 | 491.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | mean672 | 0.00166667 | 0 | 0.0325 | 0.0010833333333333333 | 492.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | scan_multiscale | 0.0166667 | 0 | 0.425 | 0.014750000000000001 | 259.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | scan_multiscale | 0.00166667 | 0 | 0.035 | 0.001 | 249.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | mosum24 | 0.0166667 | 0 | 0.4275 | 0.014666666666666668 | 290.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | mosum24 | 0.00166667 | 0 | 0.0575 | 0.0015000000000000002 | 154.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | mosum168 | 0.0166667 | 0 | 0.36 | 0.014499999999999999 | 364.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | mosum168 | 0.00166667 | 0 | 0.045 | 0.0015000000000000002 | 427.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | ph_running | 0.0166667 | 0 | 0.33 | 0.013416666666666667 | 352.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | ph_running | 0.00166667 | 0 | 0.0275 | 0.0009166666666666668 | 404.0 |
| 1c13cb964572ee40 | mass100 | leave_one_out | clipped_cusum | 0.0166667 | 0 | 0.395 | 0.013166666666666669 | 301.5 |
| 1c13cb964572ee40 | mass100 | leave_one_out | clipped_cusum | 0.00166667 | 0 | 0.0225 | 0.0006666666666666666 | 366.5 |
| 1c13cb964572ee40 | mass100 | pca_fixed | cusum025 | 0.0166667 | 0 | 0.4175 | 0.013916666666666666 | 249.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | cusum025 | 0.00166667 | 0 | 0.02 | 0.0005833333333333334 | 200.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | cusum050 | 0.0166667 | 0 | 0.395 | 0.013333333333333332 | 284.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | cusum050 | 0.00166667 | 0 | 0.05 | 0.0013333333333333333 | 202.5 |
| 1c13cb964572ee40 | mass100 | pca_fixed | ewma005 | 0.0166667 | 0 | 0.4425 | 0.014083333333333335 | 247.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | ewma005 | 0.00166667 | 0 | 0.0475 | 0.0010833333333333333 | 263.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | ewma020 | 0.0166667 | 0 | 0.3875 | 0.012083333333333335 | 273.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | ewma020 | 0.00166667 | 0 | 0.0675 | 0.0015833333333333333 | 283.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | mean24 | 0.0166667 | 0 | 0.39 | 0.01325 | 310.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | mean24 | 0.00166667 | 0 | 0.045 | 0.0010833333333333333 | 264.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | mean168 | 0.0166667 | 0 | 0.38 | 0.014916666666666667 | 288.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | mean168 | 0.00166667 | 0 | 0.0475 | 0.0013333333333333335 | 298.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | mean672 | 0.0166667 | 0 | 0.38 | 0.014416666666666666 | 491.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | mean672 | 0.00166667 | 0 | 0.04 | 0.0013333333333333335 | 495.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | scan_multiscale | 0.0166667 | 0 | 0.4075 | 0.013666666666666667 | 272.5 |
| 1c13cb964572ee40 | mass100 | pca_fixed | scan_multiscale | 0.00166667 | 0 | 0.04 | 0.0010833333333333335 | 234.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | mosum24 | 0.0166667 | 0 | 0.4275 | 0.014416666666666666 | 290.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | mosum24 | 0.00166667 | 0 | 0.0525 | 0.0014166666666666666 | 192.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | mosum168 | 0.0166667 | 0 | 0.3725 | 0.015416666666666665 | 359.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | mosum168 | 0.00166667 | 0 | 0.035 | 0.0011666666666666668 | 417.5 |
| 1c13cb964572ee40 | mass100 | pca_fixed | ph_running | 0.0166667 | 0 | 0.3425 | 0.013583333333333331 | 366.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | ph_running | 0.00166667 | 0 | 0.0325 | 0.0010833333333333333 | 394.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | clipped_cusum | 0.0166667 | 0 | 0.4025 | 0.013666666666666667 | 253.0 |
| 1c13cb964572ee40 | mass100 | pca_fixed | clipped_cusum | 0.00166667 | 0 | 0.02 | 0.0005 | 410.5 |
| 95b8284725cf1201 | common_event | raw | cusum025 | 0.0166667 | 0 | 1 | 0.8449166666666668 | 36.0 |
| 95b8284725cf1201 | common_event | raw | cusum025 | 0.00166667 | 0 | 1 | 0.6757499999999999 | 45.0 |
| 95b8284725cf1201 | common_event | raw | cusum050 | 0.0166667 | 0 | 1 | 0.8036666666666668 | 34.0 |
| 95b8284725cf1201 | common_event | raw | cusum050 | 0.00166667 | 0 | 1 | 0.64925 | 42.0 |
| 95b8284725cf1201 | common_event | raw | ewma005 | 0.0166667 | 0 | 1 | 0.6501666666666666 | 33.0 |
| 95b8284725cf1201 | common_event | raw | ewma005 | 0.00166667 | 0 | 1 | 0.41166666666666674 | 40.0 |
| 95b8284725cf1201 | common_event | raw | ewma020 | 0.0166667 | 0 | 0.995 | 0.16649999999999998 | 38.0 |
| 95b8284725cf1201 | common_event | raw | ewma020 | 0.00166667 | 0 | 0.665 | 0.03308333333333333 | 39.0 |
| 95b8284725cf1201 | common_event | raw | mean24 | 0.0166667 | 0 | 1 | 0.5695833333333332 | 26.0 |
| 95b8284725cf1201 | common_event | raw | mean24 | 0.00166667 | 0 | 1 | 0.30725 | 32.0 |
| 95b8284725cf1201 | common_event | raw | mean168 | 0.0166667 | 0 | 1 | 0.79525 | 57.0 |
| 95b8284725cf1201 | common_event | raw | mean168 | 0.00166667 | 0 | 1 | 0.5970833333333333 | 65.0 |
| 95b8284725cf1201 | common_event | raw | mean672 | 0.0166667 | 0 | 1 | 0.35241666666666666 | 491.0 |
| 95b8284725cf1201 | common_event | raw | mean672 | 0.00166667 | 0 | 0.9525 | 0.10008333333333333 | 491.0 |
| 95b8284725cf1201 | common_event | raw | scan_multiscale | 0.0166667 | 0 | 1 | 0.769 | 36.0 |
| 95b8284725cf1201 | common_event | raw | scan_multiscale | 0.00166667 | 0 | 1 | 0.5890833333333333 | 52.0 |
| 95b8284725cf1201 | common_event | raw | mosum24 | 0.0166667 | 0 | 0.9975 | 0.1771666666666667 | 21.0 |
| 95b8284725cf1201 | common_event | raw | mosum24 | 0.00166667 | 0 | 0.8425 | 0.055999999999999994 | 22.0 |
| 95b8284725cf1201 | common_event | raw | mosum168 | 0.0166667 | 0 | 1 | 0.4745833333333333 | 155.0 |
| 95b8284725cf1201 | common_event | raw | mosum168 | 0.00166667 | 0 | 1 | 0.23916666666666664 | 155.0 |
| 95b8284725cf1201 | common_event | raw | ph_running | 0.0166667 | 0 | 1 | 0.5559999999999999 | 55.0 |
| 95b8284725cf1201 | common_event | raw | ph_running | 0.00166667 | 0 | 0.9975 | 0.18516666666666665 | 64.0 |
| 95b8284725cf1201 | common_event | raw | clipped_cusum | 0.0166667 | 0 | 1 | 0.8653333333333335 | 35.0 |
| 95b8284725cf1201 | common_event | raw | clipped_cusum | 0.00166667 | 0 | 1 | 0.7095 | 44.0 |
| 95b8284725cf1201 | common_event | median | cusum025 | 0.0166667 | 0 | 0.3175 | 0.011000000000000001 | 258.5 |
| 95b8284725cf1201 | common_event | median | cusum025 | 0.00166667 | 0 | 0.035 | 0.0011666666666666668 | 248.0 |
| 95b8284725cf1201 | common_event | median | cusum050 | 0.0166667 | 0 | 0.3875 | 0.011749999999999998 | 258.0 |
| 95b8284725cf1201 | common_event | median | cusum050 | 0.00166667 | 0 | 0.02 | 0.0005833333333333334 | 244.0 |
| 95b8284725cf1201 | common_event | median | ewma005 | 0.0166667 | 0 | 0.3175 | 0.009416666666666667 | 279.0 |
| 95b8284725cf1201 | common_event | median | ewma005 | 0.00166667 | 0 | 0.035 | 0.0009166666666666668 | 295.0 |
| 95b8284725cf1201 | common_event | median | ewma020 | 0.0166667 | 0 | 0.36 | 0.011333333333333332 | 305.5 |
| 95b8284725cf1201 | common_event | median | ewma020 | 0.00166667 | 0 | 0.035 | 0.0009166666666666668 | 418.0 |
| 95b8284725cf1201 | common_event | median | mean24 | 0.0166667 | 0 | 0.36 | 0.011000000000000001 | 278.0 |
| 95b8284725cf1201 | common_event | median | mean24 | 0.00166667 | 0 | 0.02 | 0.0005 | 248.0 |
| 95b8284725cf1201 | common_event | median | mean168 | 0.0166667 | 0 | 0.355 | 0.013916666666666667 | 279.0 |
| 95b8284725cf1201 | common_event | median | mean168 | 0.00166667 | 0 | 0.0375 | 0.0011666666666666668 | 295.5 |
| 95b8284725cf1201 | common_event | median | mean672 | 0.0166667 | 0 | 0.3675 | 0.015666666666666666 | 491.0 |
| 95b8284725cf1201 | common_event | median | mean672 | 0.00166667 | 0 | 0.0225 | 0.00075 | 493.0 |
| 95b8284725cf1201 | common_event | median | scan_multiscale | 0.0166667 | 0 | 0.3625 | 0.011416666666666665 | 264.0 |
| 95b8284725cf1201 | common_event | median | scan_multiscale | 0.00166667 | 0 | 0.0175 | 0.00041666666666666664 | 222.0 |
| 95b8284725cf1201 | common_event | median | mosum24 | 0.0166667 | 0 | 0.385 | 0.011916666666666666 | 267.0 |
| 95b8284725cf1201 | common_event | median | mosum24 | 0.00166667 | 0 | 0.0475 | 0.0010833333333333333 | 281.0 |
| 95b8284725cf1201 | common_event | median | mosum168 | 0.0166667 | 0 | 0.35 | 0.014416666666666666 | 314.0 |
| 95b8284725cf1201 | common_event | median | mosum168 | 0.00166667 | 0 | 0.0675 | 0.0022500000000000003 | 320.0 |
| 95b8284725cf1201 | common_event | median | ph_running | 0.0166667 | 0 | 0.35 | 0.015 | 366.0 |
| 95b8284725cf1201 | common_event | median | ph_running | 0.00166667 | 0 | 0.0475 | 0.0017499999999999998 | 418.0 |
| 95b8284725cf1201 | common_event | median | clipped_cusum | 0.0166667 | 0 | 0.325 | 0.011583333333333333 | 255.0 |
| 95b8284725cf1201 | common_event | median | clipped_cusum | 0.00166667 | 0 | 0.0225 | 0.0006666666666666668 | 207.0 |
| 95b8284725cf1201 | common_event | leave_one_out | cusum025 | 0.0166667 | 0 | 0.3175 | 0.010833333333333335 | 261.0 |
| 95b8284725cf1201 | common_event | leave_one_out | cusum025 | 0.00166667 | 0 | 0.0325 | 0.0011666666666666668 | 244.5 |
| 95b8284725cf1201 | common_event | leave_one_out | cusum050 | 0.0166667 | 0 | 0.3775 | 0.011333333333333332 | 253.5 |
| 95b8284725cf1201 | common_event | leave_one_out | cusum050 | 0.00166667 | 0 | 0.02 | 0.0005833333333333334 | 244.0 |
| 95b8284725cf1201 | common_event | leave_one_out | ewma005 | 0.0166667 | 0 | 0.33 | 0.009833333333333335 | 269.5 |
| 95b8284725cf1201 | common_event | leave_one_out | ewma005 | 0.00166667 | 0 | 0.035 | 0.0009166666666666668 | 295.0 |
| 95b8284725cf1201 | common_event | leave_one_out | ewma020 | 0.0166667 | 0 | 0.3525 | 0.011166666666666667 | 314.0 |
| 95b8284725cf1201 | common_event | leave_one_out | ewma020 | 0.00166667 | 0 | 0.0325 | 0.0008333333333333334 | 421.0 |
| 95b8284725cf1201 | common_event | leave_one_out | mean24 | 0.0166667 | 0 | 0.3625 | 0.011166666666666667 | 281.5 |
| 95b8284725cf1201 | common_event | leave_one_out | mean24 | 0.00166667 | 0 | 0.02 | 0.0005 | 248.0 |
| 95b8284725cf1201 | common_event | leave_one_out | mean168 | 0.0166667 | 0 | 0.3525 | 0.01375 | 278.0 |
| 95b8284725cf1201 | common_event | leave_one_out | mean168 | 0.00166667 | 0 | 0.0375 | 0.0011666666666666668 | 295.5 |
| 95b8284725cf1201 | common_event | leave_one_out | mean672 | 0.0166667 | 0 | 0.35 | 0.014916666666666667 | 491.0 |
| 95b8284725cf1201 | common_event | leave_one_out | mean672 | 0.00166667 | 0 | 0.02 | 0.0006666666666666666 | 493.5 |
| 95b8284725cf1201 | common_event | leave_one_out | scan_multiscale | 0.0166667 | 0 | 0.3575 | 0.011583333333333333 | 264.0 |
| 95b8284725cf1201 | common_event | leave_one_out | scan_multiscale | 0.00166667 | 0 | 0.015 | 0.0003333333333333333 | 346.0 |
| 95b8284725cf1201 | common_event | leave_one_out | mosum24 | 0.0166667 | 0 | 0.38 | 0.011583333333333333 | 273.0 |
| 95b8284725cf1201 | common_event | leave_one_out | mosum24 | 0.00166667 | 0 | 0.05 | 0.00125 | 284.0 |
| 95b8284725cf1201 | common_event | leave_one_out | mosum168 | 0.0166667 | 0 | 0.35 | 0.014249999999999999 | 303.0 |
| 95b8284725cf1201 | common_event | leave_one_out | mosum168 | 0.00166667 | 0 | 0.0725 | 0.002416666666666667 | 320.0 |
| 95b8284725cf1201 | common_event | leave_one_out | ph_running | 0.0166667 | 0 | 0.3675 | 0.015666666666666666 | 360.5 |
| 95b8284725cf1201 | common_event | leave_one_out | ph_running | 0.00166667 | 0 | 0.055 | 0.0019166666666666668 | 425.0 |
| 95b8284725cf1201 | common_event | leave_one_out | clipped_cusum | 0.0166667 | 0 | 0.325 | 0.011916666666666666 | 263.0 |
| 95b8284725cf1201 | common_event | leave_one_out | clipped_cusum | 0.00166667 | 0 | 0.03 | 0.0009166666666666668 | 213.0 |
| 95b8284725cf1201 | common_event | pca_fixed | cusum025 | 0.0166667 | 0 | 1 | 0.8161666666666667 | 36.0 |
| 95b8284725cf1201 | common_event | pca_fixed | cusum025 | 0.00166667 | 0 | 1 | 0.65275 | 45.0 |
| 95b8284725cf1201 | common_event | pca_fixed | cusum050 | 0.0166667 | 0 | 1 | 0.7665000000000001 | 34.0 |
| 95b8284725cf1201 | common_event | pca_fixed | cusum050 | 0.00166667 | 0 | 1 | 0.6260833333333333 | 41.0 |
| 95b8284725cf1201 | common_event | pca_fixed | ewma005 | 0.0166667 | 0 | 1 | 0.6311666666666667 | 32.0 |
| 95b8284725cf1201 | common_event | pca_fixed | ewma005 | 0.00166667 | 0 | 1 | 0.4084166666666667 | 39.0 |
| 95b8284725cf1201 | common_event | pca_fixed | ewma020 | 0.0166667 | 0 | 0.995 | 0.17308333333333334 | 37.0 |
| 95b8284725cf1201 | common_event | pca_fixed | ewma020 | 0.00166667 | 0 | 0.6975 | 0.038 | 37.0 |
| 95b8284725cf1201 | common_event | pca_fixed | mean24 | 0.0166667 | 0 | 1 | 0.5535 | 25.0 |
| 95b8284725cf1201 | common_event | pca_fixed | mean24 | 0.00166667 | 0 | 1 | 0.30166666666666664 | 30.0 |
| 95b8284725cf1201 | common_event | pca_fixed | mean168 | 0.0166667 | 0 | 1 | 0.7652500000000001 | 56.0 |
| 95b8284725cf1201 | common_event | pca_fixed | mean168 | 0.00166667 | 0 | 1 | 0.5703333333333332 | 64.0 |
| 95b8284725cf1201 | common_event | pca_fixed | mean672 | 0.0166667 | 0 | 1 | 0.3460833333333333 | 491.0 |
| 95b8284725cf1201 | common_event | pca_fixed | mean672 | 0.00166667 | 0 | 0.94 | 0.10166666666666666 | 491.0 |
| 95b8284725cf1201 | common_event | pca_fixed | scan_multiscale | 0.0166667 | 0 | 1 | 0.7418333333333333 | 35.0 |
| 95b8284725cf1201 | common_event | pca_fixed | scan_multiscale | 0.00166667 | 0 | 1 | 0.5722499999999999 | 51.0 |
| 95b8284725cf1201 | common_event | pca_fixed | mosum24 | 0.0166667 | 0 | 0.9975 | 0.18166666666666664 | 21.0 |
| 95b8284725cf1201 | common_event | pca_fixed | mosum24 | 0.00166667 | 0 | 0.8525 | 0.06125 | 21.0 |
| 95b8284725cf1201 | common_event | pca_fixed | mosum168 | 0.0166667 | 0 | 1 | 0.45524999999999993 | 155.0 |
| 95b8284725cf1201 | common_event | pca_fixed | mosum168 | 0.00166667 | 0 | 1 | 0.24141666666666667 | 155.0 |
| 95b8284725cf1201 | common_event | pca_fixed | ph_running | 0.0166667 | 0 | 1 | 0.5239166666666667 | 55.0 |
| 95b8284725cf1201 | common_event | pca_fixed | ph_running | 0.00166667 | 0 | 0.9975 | 0.166 | 63.0 |
| 95b8284725cf1201 | common_event | pca_fixed | clipped_cusum | 0.0166667 | 0 | 1 | 0.8330833333333335 | 35.0 |
| 95b8284725cf1201 | common_event | pca_fixed | clipped_cusum | 0.00166667 | 0 | 1 | 0.6842500000000001 | 44.0 |
| 95b8284725cf1201 | mass60 | raw | cusum025 | 0.0166667 | 0.1825 | 1 | 0.9833333333333334 | 114.0 |
| 95b8284725cf1201 | mass60 | raw | cusum025 | 0.00166667 | 0.01 | 1 | 0.9477777777777778 | 157.0 |
| 95b8284725cf1201 | mass60 | raw | cusum050 | 0.0166667 | 0.215 | 1 | 0.765 | 183.0 |
| 95b8284725cf1201 | mass60 | raw | cusum050 | 0.00166667 | 0.01 | 1 | 0.5672222222222222 | 244.0 |
| 95b8284725cf1201 | mass60 | raw | ewma005 | 0.0166667 | 0.2125 | 1 | 0.6034722222222223 | 164.0 |
| 95b8284725cf1201 | mass60 | raw | ewma005 | 0.00166667 | 0.015 | 0.995 | 0.26152777777777775 | 238.0 |
| 95b8284725cf1201 | mass60 | raw | ewma020 | 0.0166667 | 0.1875 | 0.9475 | 0.145 | 263.5 |
| 95b8284725cf1201 | mass60 | raw | ewma020 | 0.00166667 | 0.0225 | 0.355 | 0.021527777777777778 | 308.0 |
| 95b8284725cf1201 | mass60 | raw | mean24 | 0.0166667 | 0.2 | 1 | 0.4545833333333333 | 197.0 |
| 95b8284725cf1201 | mass60 | raw | mean24 | 0.00166667 | 0.015 | 0.9425 | 0.13083333333333336 | 261.0 |
| 95b8284725cf1201 | mass60 | raw | mean168 | 0.0166667 | 0.185 | 1 | 0.9568055555555556 | 120.0 |
| 95b8284725cf1201 | mass60 | raw | mean168 | 0.00166667 | 0.015 | 1 | 0.8466666666666669 | 143.0 |
| 95b8284725cf1201 | mass60 | raw | mean672 | 0.0166667 | 0.1875 | 1 | 0.9956944444444444 | 491.0 |
| 95b8284725cf1201 | mass60 | raw | mean672 | 0.00166667 | 0.015 | 1 | 0.9548611111111112 | 491.0 |
| 95b8284725cf1201 | mass60 | raw | scan_multiscale | 0.0166667 | 0.1925 | 1 | 0.9038888888888889 | 147.0 |
| 95b8284725cf1201 | mass60 | raw | scan_multiscale | 0.00166667 | 0.015 | 1 | 0.7723611111111112 | 199.0 |
| 95b8284725cf1201 | mass60 | raw | mosum24 | 0.0166667 | 0.21 | 0.5425 | 0.028333333333333335 | 33.5 |
| 95b8284725cf1201 | mass60 | raw | mosum24 | 0.00166667 | 0.035 | 0.0775 | 0.0025 | 26.5 |
| 95b8284725cf1201 | mass60 | raw | mosum168 | 0.0166667 | 0.215 | 1 | 0.6713888888888888 | 155.0 |
| 95b8284725cf1201 | mass60 | raw | mosum168 | 0.00166667 | 0.025 | 1 | 0.42875 | 155.0 |
| 95b8284725cf1201 | mass60 | raw | ph_running | 0.0166667 | 0.1975 | 1 | 0.9015277777777778 | 171.0 |
| 95b8284725cf1201 | mass60 | raw | ph_running | 0.00166667 | 0.0075 | 1 | 0.7558333333333332 | 249.0 |
| 95b8284725cf1201 | mass60 | raw | clipped_cusum | 0.0166667 | 0.19 | 1 | 0.9855555555555557 | 108.0 |
| 95b8284725cf1201 | mass60 | raw | clipped_cusum | 0.00166667 | 0.0075 | 1 | 0.9541666666666667 | 152.0 |
| 95b8284725cf1201 | mass60 | median | cusum025 | 0.0166667 | 0.0575 | 0.9925 | 0.2513888888888889 | 284.0 |
| 95b8284725cf1201 | mass60 | median | cusum025 | 0.00166667 | 0.0025 | 0.83 | 0.09402777777777778 | 337.0 |
| 95b8284725cf1201 | mass60 | median | cusum050 | 0.0166667 | 0.0575 | 0.7825 | 0.07847222222222222 | 285.0 |
| 95b8284725cf1201 | mass60 | median | cusum050 | 0.00166667 | 0.0075 | 0.22 | 0.013194444444444444 | 329.0 |
| 95b8284725cf1201 | mass60 | median | ewma005 | 0.0166667 | 0.0525 | 0.8575 | 0.09069444444444447 | 277.0 |
| 95b8284725cf1201 | mass60 | median | ewma005 | 0.00166667 | 0.0025 | 0.1875 | 0.010833333333333332 | 330.0 |
| 95b8284725cf1201 | mass60 | median | ewma020 | 0.0166667 | 0.0775 | 0.54 | 0.03430555555555556 | 280.0 |
| 95b8284725cf1201 | mass60 | median | ewma020 | 0.00166667 | 0.0125 | 0.07 | 0.0029166666666666664 | 330.0 |
| 95b8284725cf1201 | mass60 | median | mean24 | 0.0166667 | 0.07 | 0.7525 | 0.06763888888888889 | 298.0 |
| 95b8284725cf1201 | mass60 | median | mean24 | 0.00166667 | 0.01 | 0.14 | 0.007083333333333333 | 318.0 |
| 95b8284725cf1201 | mass60 | median | mean168 | 0.0166667 | 0.035 | 1 | 0.35972222222222217 | 262.5 |
| 95b8284725cf1201 | mass60 | median | mean168 | 0.00166667 | 0.005 | 0.8775 | 0.11388888888888889 | 304.5 |
| 95b8284725cf1201 | mass60 | median | mean672 | 0.0166667 | 0 | 1 | 0.5866666666666667 | 491.0 |
| 95b8284725cf1201 | mass60 | median | mean672 | 0.00166667 | 0 | 0.9975 | 0.24416666666666673 | 491.0 |
| 95b8284725cf1201 | mass60 | median | scan_multiscale | 0.0166667 | 0.065 | 0.995 | 0.21694444444444444 | 338.0 |
| 95b8284725cf1201 | mass60 | median | scan_multiscale | 0.00166667 | 0.0075 | 0.6075 | 0.052638888888888895 | 395.0 |
| 95b8284725cf1201 | mass60 | median | mosum24 | 0.0166667 | 0.1925 | 0.405 | 0.018472222222222223 | 289.0 |
| 95b8284725cf1201 | mass60 | median | mosum24 | 0.00166667 | 0.03 | 0.06 | 0.001388888888888889 | 377.5 |
| 95b8284725cf1201 | mass60 | median | mosum168 | 0.0166667 | 0.11 | 0.845 | 0.09166666666666667 | 170.5 |
| 95b8284725cf1201 | mass60 | median | mosum168 | 0.00166667 | 0.0175 | 0.29 | 0.017638888888888888 | 174.0 |
| 95b8284725cf1201 | mass60 | median | ph_running | 0.0166667 | 0.0025 | 0.9925 | 0.24125 | 322.0 |
| 95b8284725cf1201 | mass60 | median | ph_running | 0.00166667 | 0 | 0.745 | 0.07236111111111113 | 403.0 |
| 95b8284725cf1201 | mass60 | median | clipped_cusum | 0.0166667 | 0.045 | 0.995 | 0.25527777777777777 | 281.5 |
| 95b8284725cf1201 | mass60 | median | clipped_cusum | 0.00166667 | 0.0025 | 0.815 | 0.08861111111111111 | 332.5 |
| 95b8284725cf1201 | mass60 | leave_one_out | cusum025 | 0.0166667 | 0.0525 | 0.9925 | 0.2544444444444444 | 285.5 |
| 95b8284725cf1201 | mass60 | leave_one_out | cusum025 | 0.00166667 | 0.0025 | 0.835 | 0.09527777777777778 | 340.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | cusum050 | 0.0166667 | 0.06 | 0.7975 | 0.08152777777777778 | 283.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | cusum050 | 0.00166667 | 0.005 | 0.2225 | 0.01347222222222222 | 329.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | ewma005 | 0.0166667 | 0.0525 | 0.86 | 0.09291666666666668 | 277.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | ewma005 | 0.00166667 | 0.0025 | 0.1925 | 0.011388888888888888 | 345.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | ewma020 | 0.0166667 | 0.075 | 0.5475 | 0.03458333333333333 | 284.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | ewma020 | 0.00166667 | 0.0125 | 0.0725 | 0.003194444444444444 | 313.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | mean24 | 0.0166667 | 0.07 | 0.7525 | 0.06916666666666667 | 300.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | mean24 | 0.00166667 | 0.01 | 0.1375 | 0.006944444444444444 | 322.5 |
| 95b8284725cf1201 | mass60 | leave_one_out | mean168 | 0.0166667 | 0.0325 | 1 | 0.3630555555555555 | 260.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | mean168 | 0.00166667 | 0.005 | 0.88 | 0.11513888888888889 | 305.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | mean672 | 0.0166667 | 0 | 1 | 0.5880555555555556 | 491.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | mean672 | 0.00166667 | 0 | 0.9975 | 0.2479166666666667 | 491.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | scan_multiscale | 0.0166667 | 0.0625 | 0.9925 | 0.2263888888888889 | 337.5 |
| 95b8284725cf1201 | mass60 | leave_one_out | scan_multiscale | 0.00166667 | 0.0075 | 0.6125 | 0.05500000000000001 | 389.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | mosum24 | 0.0166667 | 0.205 | 0.415 | 0.018333333333333333 | 292.5 |
| 95b8284725cf1201 | mass60 | leave_one_out | mosum24 | 0.00166667 | 0.03 | 0.06 | 0.001388888888888889 | 377.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | mosum168 | 0.0166667 | 0.11 | 0.85 | 0.09361111111111113 | 171.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | mosum168 | 0.00166667 | 0.0175 | 0.295 | 0.018055555555555557 | 174.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | ph_running | 0.0166667 | 0.0025 | 0.9925 | 0.24069444444444443 | 322.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | ph_running | 0.00166667 | 0 | 0.76 | 0.07416666666666667 | 399.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | clipped_cusum | 0.0166667 | 0.045 | 0.995 | 0.25819444444444445 | 282.0 |
| 95b8284725cf1201 | mass60 | leave_one_out | clipped_cusum | 0.00166667 | 0.0025 | 0.82 | 0.0913888888888889 | 337.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | cusum025 | 0.0166667 | 0.33 | 1 | 0.96375 | 113.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | cusum025 | 0.00166667 | 0.065 | 1 | 0.9231944444444445 | 156.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | cusum050 | 0.0166667 | 0.24 | 1 | 0.7452777777777777 | 178.5 |
| 95b8284725cf1201 | mass60 | pca_fixed | cusum050 | 0.00166667 | 0.02 | 1 | 0.5643055555555556 | 231.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | ewma005 | 0.0166667 | 0.2425 | 1 | 0.5948611111111111 | 162.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | ewma005 | 0.00166667 | 0.0225 | 1 | 0.26375 | 236.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | ewma020 | 0.0166667 | 0.2125 | 0.96 | 0.14680555555555558 | 265.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | ewma020 | 0.00166667 | 0.025 | 0.35 | 0.020972222222222222 | 308.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | mean24 | 0.0166667 | 0.2125 | 1 | 0.4491666666666667 | 195.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | mean24 | 0.00166667 | 0.0175 | 0.9275 | 0.12916666666666668 | 259.5 |
| 95b8284725cf1201 | mass60 | pca_fixed | mean168 | 0.0166667 | 0.3425 | 1 | 0.9426388888888888 | 121.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | mean168 | 0.00166667 | 0.055 | 1 | 0.8316666666666667 | 144.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | mean672 | 0.0166667 | 0.43 | 1 | 0.9840277777777777 | 491.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | mean672 | 0.00166667 | 0.09 | 1 | 0.9356944444444444 | 491.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | scan_multiscale | 0.0166667 | 0.26 | 1 | 0.8936111111111111 | 149.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | scan_multiscale | 0.00166667 | 0.03 | 1 | 0.7633333333333334 | 201.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | mosum24 | 0.0166667 | 0.22 | 0.535 | 0.026944444444444448 | 54.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | mosum24 | 0.00166667 | 0.04 | 0.0875 | 0.002777777777777778 | 30.5 |
| 95b8284725cf1201 | mass60 | pca_fixed | mosum168 | 0.0166667 | 0.25 | 1 | 0.6534722222222221 | 155.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | mosum168 | 0.00166667 | 0.0375 | 1 | 0.4125 | 155.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | ph_running | 0.0166667 | 0.3225 | 1 | 0.8806944444444446 | 173.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | ph_running | 0.00166667 | 0.0525 | 1 | 0.7319444444444444 | 258.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | clipped_cusum | 0.0166667 | 0.335 | 1 | 0.9661111111111111 | 109.0 |
| 95b8284725cf1201 | mass60 | pca_fixed | clipped_cusum | 0.00166667 | 0.0575 | 1 | 0.9297222222222223 | 150.0 |
| 95b8284725cf1201 | local10 | raw | cusum025 | 0.0166667 | 0.44 | 1 | 0.98 | 112.0 |
| 95b8284725cf1201 | local10 | raw | cusum025 | 0.00166667 | 0.0425 | 1 | 0.95 | 155.0 |
| 95b8284725cf1201 | local10 | raw | cusum050 | 0.0166667 | 0.4675 | 0.9975 | 0.7766666666666666 | 188.0 |
| 95b8284725cf1201 | local10 | raw | cusum050 | 0.00166667 | 0.0425 | 0.9425 | 0.5808333333333333 | 248.0 |
| 95b8284725cf1201 | local10 | raw | ewma005 | 0.0166667 | 0.47 | 0.9625 | 0.6075 | 180.0 |
| 95b8284725cf1201 | local10 | raw | ewma005 | 0.00166667 | 0.0575 | 0.6025 | 0.26 | 239.0 |
| 95b8284725cf1201 | local10 | raw | ewma020 | 0.0166667 | 0.4825 | 0.61 | 0.15083333333333332 | 252.0 |
| 95b8284725cf1201 | local10 | raw | ewma020 | 0.00166667 | 0.055 | 0.11 | 0.02083333333333333 | 298.0 |
| 95b8284725cf1201 | local10 | raw | mean24 | 0.0166667 | 0.455 | 0.9075 | 0.45416666666666666 | 210.0 |
| 95b8284725cf1201 | local10 | raw | mean24 | 0.00166667 | 0.05 | 0.36 | 0.125 | 233.0 |
| 95b8284725cf1201 | local10 | raw | mean168 | 0.0166667 | 0.4475 | 1 | 0.9575 | 122.0 |
| 95b8284725cf1201 | local10 | raw | mean168 | 0.00166667 | 0.045 | 1 | 0.8566666666666666 | 143.0 |
| 95b8284725cf1201 | local10 | raw | mean672 | 0.0166667 | 0.46 | 1 | 0.9941666666666665 | 491.0 |
| 95b8284725cf1201 | local10 | raw | mean672 | 0.00166667 | 0.0525 | 1 | 0.9641666666666666 | 491.0 |
| 95b8284725cf1201 | local10 | raw | scan_multiscale | 0.0166667 | 0.455 | 1 | 0.9216666666666665 | 150.0 |
| 95b8284725cf1201 | local10 | raw | scan_multiscale | 0.00166667 | 0.0475 | 0.99 | 0.7783333333333333 | 190.0 |
| 95b8284725cf1201 | local10 | raw | mosum24 | 0.0166667 | 0.425 | 0.4075 | 0.03 | 30.5 |
| 95b8284725cf1201 | local10 | raw | mosum24 | 0.00166667 | 0.0375 | 0.0425 | 0.0025 | 23.0 |
| 95b8284725cf1201 | local10 | raw | mosum168 | 0.0166667 | 0.4175 | 0.985 | 0.6808333333333334 | 155.0 |
| 95b8284725cf1201 | local10 | raw | mosum168 | 0.00166667 | 0.0325 | 0.8425 | 0.4333333333333333 | 155.0 |
| 95b8284725cf1201 | local10 | raw | ph_running | 0.0166667 | 0.43 | 1 | 0.9066666666666666 | 170.0 |
| 95b8284725cf1201 | local10 | raw | ph_running | 0.00166667 | 0.05 | 1 | 0.7625 | 250.0 |
| 95b8284725cf1201 | local10 | raw | clipped_cusum | 0.0166667 | 0.435 | 1 | 0.9825 | 108.0 |
| 95b8284725cf1201 | local10 | raw | clipped_cusum | 0.00166667 | 0.0275 | 1 | 0.9583333333333335 | 150.5 |
| 95b8284725cf1201 | local10 | median | cusum025 | 0.0166667 | 0.225 | 1 | 0.965 | 132.5 |
| 95b8284725cf1201 | local10 | median | cusum025 | 0.00166667 | 0.0175 | 1 | 0.9158333333333333 | 186.0 |
| 95b8284725cf1201 | local10 | median | cusum050 | 0.0166667 | 0.3275 | 0.9775 | 0.64 | 212.5 |
| 95b8284725cf1201 | local10 | median | cusum050 | 0.00166667 | 0.03 | 0.745 | 0.3658333333333333 | 279.0 |
| 95b8284725cf1201 | local10 | median | ewma005 | 0.0166667 | 0.3125 | 0.9225 | 0.5266666666666667 | 196.0 |
| 95b8284725cf1201 | local10 | median | ewma005 | 0.00166667 | 0.0275 | 0.4175 | 0.16666666666666663 | 262.5 |
| 95b8284725cf1201 | local10 | median | ewma020 | 0.0166667 | 0.375 | 0.5425 | 0.1225 | 272.0 |
| 95b8284725cf1201 | local10 | median | ewma020 | 0.00166667 | 0.04 | 0.0775 | 0.013333333333333332 | 270.5 |
| 95b8284725cf1201 | local10 | median | mean24 | 0.0166667 | 0.325 | 0.835 | 0.37583333333333335 | 227.0 |
| 95b8284725cf1201 | local10 | median | mean24 | 0.00166667 | 0.0275 | 0.2675 | 0.08916666666666664 | 243.0 |
| 95b8284725cf1201 | local10 | median | mean168 | 0.0166667 | 0.155 | 1 | 0.9366666666666665 | 132.0 |
| 95b8284725cf1201 | local10 | median | mean168 | 0.00166667 | 0.0125 | 0.9875 | 0.7966666666666665 | 154.5 |
| 95b8284725cf1201 | local10 | median | mean672 | 0.0166667 | 0.1 | 1 | 0.9866666666666667 | 491.0 |
| 95b8284725cf1201 | local10 | median | mean672 | 0.00166667 | 0.0025 | 1 | 0.9375 | 491.0 |
| 95b8284725cf1201 | local10 | median | scan_multiscale | 0.0166667 | 0.295 | 1 | 0.8716666666666666 | 163.0 |
| 95b8284725cf1201 | local10 | median | scan_multiscale | 0.00166667 | 0.0225 | 0.98 | 0.7116666666666666 | 246.5 |
| 95b8284725cf1201 | local10 | median | mosum24 | 0.0166667 | 0.4425 | 0.425 | 0.02583333333333333 | 112.0 |
| 95b8284725cf1201 | local10 | median | mosum24 | 0.00166667 | 0.035 | 0.04 | 0.0016666666666666666 | 17.5 |
| 95b8284725cf1201 | local10 | median | mosum168 | 0.0166667 | 0.395 | 0.965 | 0.5866666666666667 | 155.0 |
| 95b8284725cf1201 | local10 | median | mosum168 | 0.00166667 | 0.025 | 0.72 | 0.32916666666666666 | 155.0 |
| 95b8284725cf1201 | local10 | median | ph_running | 0.0166667 | 0.17 | 1 | 0.8583333333333333 | 189.0 |
| 95b8284725cf1201 | local10 | median | ph_running | 0.00166667 | 0.0125 | 0.98 | 0.6841666666666667 | 282.0 |
| 95b8284725cf1201 | local10 | median | clipped_cusum | 0.0166667 | 0.2275 | 1 | 0.965 | 127.5 |
| 95b8284725cf1201 | local10 | median | clipped_cusum | 0.00166667 | 0.0125 | 1 | 0.9241666666666666 | 179.0 |
| 95b8284725cf1201 | local10 | leave_one_out | cusum025 | 0.0166667 | 0.215 | 1 | 0.9658333333333333 | 130.0 |
| 95b8284725cf1201 | local10 | leave_one_out | cusum025 | 0.00166667 | 0.0125 | 1 | 0.9208333333333333 | 180.0 |
| 95b8284725cf1201 | local10 | leave_one_out | cusum050 | 0.0166667 | 0.31 | 0.98 | 0.6433333333333334 | 208.0 |
| 95b8284725cf1201 | local10 | leave_one_out | cusum050 | 0.00166667 | 0.03 | 0.7675 | 0.38083333333333336 | 278.0 |
| 95b8284725cf1201 | local10 | leave_one_out | ewma005 | 0.0166667 | 0.31 | 0.93 | 0.5366666666666667 | 198.0 |
| 95b8284725cf1201 | local10 | leave_one_out | ewma005 | 0.00166667 | 0.03 | 0.44 | 0.1758333333333333 | 250.0 |
| 95b8284725cf1201 | local10 | leave_one_out | ewma020 | 0.0166667 | 0.355 | 0.535 | 0.12749999999999997 | 271.0 |
| 95b8284725cf1201 | local10 | leave_one_out | ewma020 | 0.00166667 | 0.0425 | 0.08 | 0.013333333333333332 | 270.5 |
| 95b8284725cf1201 | local10 | leave_one_out | mean24 | 0.0166667 | 0.3325 | 0.84 | 0.3833333333333333 | 220.5 |
| 95b8284725cf1201 | local10 | leave_one_out | mean24 | 0.00166667 | 0.0325 | 0.275 | 0.09166666666666666 | 242.0 |
| 95b8284725cf1201 | local10 | leave_one_out | mean168 | 0.0166667 | 0.15 | 1 | 0.9408333333333333 | 131.0 |
| 95b8284725cf1201 | local10 | leave_one_out | mean168 | 0.00166667 | 0.0125 | 0.9875 | 0.8066666666666665 | 154.0 |
| 95b8284725cf1201 | local10 | leave_one_out | mean672 | 0.0166667 | 0.095 | 1 | 0.9875 | 491.0 |
| 95b8284725cf1201 | local10 | leave_one_out | mean672 | 0.00166667 | 0.0025 | 1 | 0.9425 | 491.0 |
| 95b8284725cf1201 | local10 | leave_one_out | scan_multiscale | 0.0166667 | 0.3 | 1 | 0.8783333333333332 | 161.0 |
| 95b8284725cf1201 | local10 | leave_one_out | scan_multiscale | 0.00166667 | 0.0225 | 0.98 | 0.7258333333333333 | 244.0 |
| 95b8284725cf1201 | local10 | leave_one_out | mosum24 | 0.0166667 | 0.455 | 0.4225 | 0.024999999999999994 | 119.0 |
| 95b8284725cf1201 | local10 | leave_one_out | mosum24 | 0.00166667 | 0.035 | 0.04 | 0.0016666666666666666 | 17.5 |
| 95b8284725cf1201 | local10 | leave_one_out | mosum168 | 0.0166667 | 0.4 | 0.9675 | 0.595 | 155.0 |
| 95b8284725cf1201 | local10 | leave_one_out | mosum168 | 0.00166667 | 0.02 | 0.745 | 0.34083333333333327 | 156.0 |
| 95b8284725cf1201 | local10 | leave_one_out | ph_running | 0.0166667 | 0.165 | 1 | 0.8633333333333332 | 189.5 |
| 95b8284725cf1201 | local10 | leave_one_out | ph_running | 0.00166667 | 0.015 | 0.9775 | 0.6841666666666667 | 278.0 |
| 95b8284725cf1201 | local10 | leave_one_out | clipped_cusum | 0.0166667 | 0.22 | 1 | 0.9675 | 126.0 |
| 95b8284725cf1201 | local10 | leave_one_out | clipped_cusum | 0.00166667 | 0.01 | 1 | 0.9283333333333332 | 176.0 |
| 95b8284725cf1201 | local10 | pca_fixed | cusum025 | 0.0166667 | 0.5125 | 1 | 0.9683333333333334 | 114.0 |
| 95b8284725cf1201 | local10 | pca_fixed | cusum025 | 0.00166667 | 0.0575 | 1 | 0.9358333333333332 | 156.0 |
| 95b8284725cf1201 | local10 | pca_fixed | cusum050 | 0.0166667 | 0.4975 | 1 | 0.77 | 188.0 |
| 95b8284725cf1201 | local10 | pca_fixed | cusum050 | 0.00166667 | 0.035 | 0.935 | 0.5783333333333334 | 252.5 |
| 95b8284725cf1201 | local10 | pca_fixed | ewma005 | 0.0166667 | 0.485 | 0.9675 | 0.6133333333333334 | 176.5 |
| 95b8284725cf1201 | local10 | pca_fixed | ewma005 | 0.00166667 | 0.065 | 0.6125 | 0.27416666666666667 | 239.0 |
| 95b8284725cf1201 | local10 | pca_fixed | ewma020 | 0.0166667 | 0.4875 | 0.635 | 0.14666666666666667 | 249.0 |
| 95b8284725cf1201 | local10 | pca_fixed | ewma020 | 0.00166667 | 0.0525 | 0.0975 | 0.016666666666666666 | 304.0 |
| 95b8284725cf1201 | local10 | pca_fixed | mean24 | 0.0166667 | 0.465 | 0.8975 | 0.4483333333333333 | 207.0 |
| 95b8284725cf1201 | local10 | pca_fixed | mean24 | 0.00166667 | 0.04 | 0.3475 | 0.12333333333333332 | 215.0 |
| 95b8284725cf1201 | local10 | pca_fixed | mean168 | 0.0166667 | 0.4825 | 1 | 0.9475 | 123.0 |
| 95b8284725cf1201 | local10 | pca_fixed | mean168 | 0.00166667 | 0.0575 | 0.9975 | 0.85 | 146.0 |
| 95b8284725cf1201 | local10 | pca_fixed | mean672 | 0.0166667 | 0.5275 | 1 | 0.99 | 491.0 |
| 95b8284725cf1201 | local10 | pca_fixed | mean672 | 0.00166667 | 0.0725 | 1 | 0.9483333333333335 | 491.0 |
| 95b8284725cf1201 | local10 | pca_fixed | scan_multiscale | 0.0166667 | 0.475 | 0.9975 | 0.9066666666666666 | 152.0 |
| 95b8284725cf1201 | local10 | pca_fixed | scan_multiscale | 0.00166667 | 0.04 | 0.9875 | 0.7741666666666666 | 197.0 |
| 95b8284725cf1201 | local10 | pca_fixed | mosum24 | 0.0166667 | 0.46 | 0.41 | 0.028333333333333332 | 36.0 |
| 95b8284725cf1201 | local10 | pca_fixed | mosum24 | 0.00166667 | 0.05 | 0.06 | 0.0025 | 22.0 |
| 95b8284725cf1201 | local10 | pca_fixed | mosum168 | 0.0166667 | 0.4575 | 0.9825 | 0.6666666666666665 | 155.0 |
| 95b8284725cf1201 | local10 | pca_fixed | mosum168 | 0.00166667 | 0.04 | 0.8275 | 0.41916666666666663 | 155.0 |
| 95b8284725cf1201 | local10 | pca_fixed | ph_running | 0.0166667 | 0.465 | 1 | 0.89 | 173.5 |
| 95b8284725cf1201 | local10 | pca_fixed | ph_running | 0.00166667 | 0.055 | 0.9925 | 0.7391666666666665 | 260.0 |
| 95b8284725cf1201 | local10 | pca_fixed | clipped_cusum | 0.0166667 | 0.47 | 1 | 0.9725 | 110.0 |
| 95b8284725cf1201 | local10 | pca_fixed | clipped_cusum | 0.00166667 | 0.04 | 1 | 0.9416666666666665 | 150.0 |
| 95b8284725cf1201 | mass100 | raw | cusum025 | 0.0166667 | 0 | 1 | 0.97875 | 114.0 |
| 95b8284725cf1201 | mass100 | raw | cusum025 | 0.00166667 | 0 | 1 | 0.9411666666666667 | 158.0 |
| 95b8284725cf1201 | mass100 | raw | cusum050 | 0.0166667 | 0 | 1 | 0.7614166666666669 | 188.0 |
| 95b8284725cf1201 | mass100 | raw | cusum050 | 0.00166667 | 0 | 1 | 0.5616666666666666 | 248.0 |
| 95b8284725cf1201 | mass100 | raw | ewma005 | 0.0166667 | 0 | 1 | 0.5894999999999999 | 166.0 |
| 95b8284725cf1201 | mass100 | raw | ewma005 | 0.00166667 | 0 | 1 | 0.23983333333333334 | 229.0 |
| 95b8284725cf1201 | mass100 | raw | ewma020 | 0.0166667 | 0 | 0.995 | 0.13416666666666668 | 254.0 |
| 95b8284725cf1201 | mass100 | raw | ewma020 | 0.00166667 | 0 | 0.415 | 0.01775 | 242.0 |
| 95b8284725cf1201 | mass100 | raw | mean24 | 0.0166667 | 0 | 1 | 0.43616666666666665 | 197.0 |
| 95b8284725cf1201 | mass100 | raw | mean24 | 0.00166667 | 0 | 0.99 | 0.12025000000000001 | 247.0 |
| 95b8284725cf1201 | mass100 | raw | mean168 | 0.0166667 | 0 | 1 | 0.9530833333333334 | 121.0 |
| 95b8284725cf1201 | mass100 | raw | mean168 | 0.00166667 | 0 | 1 | 0.8439166666666668 | 144.0 |
| 95b8284725cf1201 | mass100 | raw | mean672 | 0.0166667 | 0 | 1 | 0.9934166666666667 | 491.0 |
| 95b8284725cf1201 | mass100 | raw | mean672 | 0.00166667 | 0 | 1 | 0.9495833333333334 | 491.0 |
| 95b8284725cf1201 | mass100 | raw | scan_multiscale | 0.0166667 | 0 | 1 | 0.9011666666666669 | 149.0 |
| 95b8284725cf1201 | mass100 | raw | scan_multiscale | 0.00166667 | 0 | 1 | 0.7663333333333333 | 203.0 |
| 95b8284725cf1201 | mass100 | raw | mosum24 | 0.0166667 | 0 | 0.6225 | 0.028583333333333336 | 30.0 |
| 95b8284725cf1201 | mass100 | raw | mosum24 | 0.00166667 | 0 | 0.11 | 0.004083333333333334 | 25.0 |
| 95b8284725cf1201 | mass100 | raw | mosum168 | 0.0166667 | 0 | 1 | 0.6759166666666667 | 155.0 |
| 95b8284725cf1201 | mass100 | raw | mosum168 | 0.00166667 | 0 | 1 | 0.42274999999999996 | 155.0 |
| 95b8284725cf1201 | mass100 | raw | ph_running | 0.0166667 | 0 | 1 | 0.8940000000000002 | 170.0 |
| 95b8284725cf1201 | mass100 | raw | ph_running | 0.00166667 | 0 | 1 | 0.7473333333333335 | 251.0 |
| 95b8284725cf1201 | mass100 | raw | clipped_cusum | 0.0166667 | 0 | 1 | 0.9805000000000001 | 109.0 |
| 95b8284725cf1201 | mass100 | raw | clipped_cusum | 0.00166667 | 0 | 1 | 0.9461666666666667 | 152.0 |
| 95b8284725cf1201 | mass100 | median | cusum025 | 0.0166667 | 0 | 0.3275 | 0.011500000000000002 | 242.5 |
| 95b8284725cf1201 | mass100 | median | cusum025 | 0.00166667 | 0 | 0.0275 | 0.0009166666666666668 | 256.0 |
| 95b8284725cf1201 | mass100 | median | cusum050 | 0.0166667 | 0 | 0.3575 | 0.01191666666666667 | 276.0 |
| 95b8284725cf1201 | mass100 | median | cusum050 | 0.00166667 | 0 | 0.035 | 0.0010833333333333335 | 260.0 |
| 95b8284725cf1201 | mass100 | median | ewma005 | 0.0166667 | 0 | 0.35 | 0.011416666666666669 | 294.0 |
| 95b8284725cf1201 | mass100 | median | ewma005 | 0.00166667 | 0 | 0.0425 | 0.00125 | 260.0 |
| 95b8284725cf1201 | mass100 | median | ewma020 | 0.0166667 | 0 | 0.355 | 0.011000000000000001 | 243.0 |
| 95b8284725cf1201 | mass100 | median | ewma020 | 0.00166667 | 0 | 0.02 | 0.0005833333333333334 | 243.0 |
| 95b8284725cf1201 | mass100 | median | mean24 | 0.0166667 | 0 | 0.3825 | 0.013250000000000001 | 263.0 |
| 95b8284725cf1201 | mass100 | median | mean24 | 0.00166667 | 0 | 0.025 | 0.00075 | 233.0 |
| 95b8284725cf1201 | mass100 | median | mean168 | 0.0166667 | 0 | 0.3275 | 0.01225 | 254.0 |
| 95b8284725cf1201 | mass100 | median | mean168 | 0.00166667 | 0 | 0.03 | 0.001 | 359.0 |
| 95b8284725cf1201 | mass100 | median | mean672 | 0.0166667 | 0 | 0.3025 | 0.012333333333333333 | 491.0 |
| 95b8284725cf1201 | mass100 | median | mean672 | 0.00166667 | 0 | 0.03 | 0.001 | 497.0 |
| 95b8284725cf1201 | mass100 | median | scan_multiscale | 0.0166667 | 0 | 0.385 | 0.013333333333333334 | 265.0 |
| 95b8284725cf1201 | mass100 | median | scan_multiscale | 0.00166667 | 0 | 0.02 | 0.0005833333333333334 | 233.0 |
| 95b8284725cf1201 | mass100 | median | mosum24 | 0.0166667 | 0 | 0.4075 | 0.014416666666666666 | 299.0 |
| 95b8284725cf1201 | mass100 | median | mosum24 | 0.00166667 | 0 | 0.0425 | 0.0014166666666666666 | 243.0 |
| 95b8284725cf1201 | mass100 | median | mosum168 | 0.0166667 | 0 | 0.4225 | 0.017416666666666667 | 353.0 |
| 95b8284725cf1201 | mass100 | median | mosum168 | 0.00166667 | 0 | 0.06 | 0.002 | 324.5 |
| 95b8284725cf1201 | mass100 | median | ph_running | 0.0166667 | 0 | 0.3925 | 0.01625 | 401.0 |
| 95b8284725cf1201 | mass100 | median | ph_running | 0.00166667 | 0 | 0.0525 | 0.0017500000000000003 | 434.0 |
| 95b8284725cf1201 | mass100 | median | clipped_cusum | 0.0166667 | 0 | 0.33 | 0.011583333333333333 | 269.0 |
| 95b8284725cf1201 | mass100 | median | clipped_cusum | 0.00166667 | 0 | 0.035 | 0.0011666666666666668 | 239.5 |
| 95b8284725cf1201 | mass100 | leave_one_out | cusum025 | 0.0166667 | 0 | 0.3275 | 0.011666666666666667 | 242.5 |
| 95b8284725cf1201 | mass100 | leave_one_out | cusum025 | 0.00166667 | 0 | 0.03 | 0.0009166666666666668 | 256.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | cusum050 | 0.0166667 | 0 | 0.3625 | 0.012166666666666668 | 259.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | cusum050 | 0.00166667 | 0 | 0.035 | 0.0010833333333333333 | 247.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | ewma005 | 0.0166667 | 0 | 0.3375 | 0.011333333333333332 | 292.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | ewma005 | 0.00166667 | 0 | 0.0425 | 0.00125 | 260.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | ewma020 | 0.0166667 | 0 | 0.36 | 0.011083333333333334 | 242.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | ewma020 | 0.00166667 | 0 | 0.025 | 0.0007500000000000001 | 243.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | mean24 | 0.0166667 | 0 | 0.39 | 0.013416666666666667 | 271.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | mean24 | 0.00166667 | 0 | 0.0275 | 0.0008333333333333334 | 238.5 |
| 95b8284725cf1201 | mass100 | leave_one_out | mean168 | 0.0166667 | 0 | 0.325 | 0.01225 | 241.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | mean168 | 0.00166667 | 0 | 0.0375 | 0.00125 | 345.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | mean672 | 0.0166667 | 0 | 0.31 | 0.0125 | 491.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | mean672 | 0.00166667 | 0 | 0.0275 | 0.0009166666666666668 | 501.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | scan_multiscale | 0.0166667 | 0 | 0.385 | 0.013250000000000001 | 271.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | scan_multiscale | 0.00166667 | 0 | 0.02 | 0.0005833333333333334 | 233.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | mosum24 | 0.0166667 | 0 | 0.415 | 0.014249999999999999 | 299.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | mosum24 | 0.00166667 | 0 | 0.04 | 0.0013333333333333335 | 294.5 |
| 95b8284725cf1201 | mass100 | leave_one_out | mosum168 | 0.0166667 | 0 | 0.4225 | 0.017333333333333333 | 350.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | mosum168 | 0.00166667 | 0 | 0.06 | 0.002 | 324.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | ph_running | 0.0166667 | 0 | 0.395 | 0.016416666666666666 | 405.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | ph_running | 0.00166667 | 0 | 0.0525 | 0.0017500000000000003 | 428.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | clipped_cusum | 0.0166667 | 0 | 0.3475 | 0.011916666666666666 | 260.0 |
| 95b8284725cf1201 | mass100 | leave_one_out | clipped_cusum | 0.00166667 | 0 | 0.035 | 0.0010833333333333333 | 242.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | cusum025 | 0.0166667 | 0 | 1 | 0.9481666666666668 | 112.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | cusum025 | 0.00166667 | 0 | 1 | 0.904666666666667 | 157.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | cusum050 | 0.0166667 | 0 | 1 | 0.7310833333333333 | 174.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | cusum050 | 0.00166667 | 0 | 1 | 0.5566666666666666 | 226.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | ewma005 | 0.0166667 | 0 | 1 | 0.5756666666666667 | 158.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | ewma005 | 0.00166667 | 0 | 1 | 0.25183333333333335 | 220.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | ewma020 | 0.0166667 | 0 | 0.995 | 0.13816666666666666 | 254.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | ewma020 | 0.00166667 | 0 | 0.42 | 0.018500000000000003 | 238.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | mean24 | 0.0166667 | 0 | 1 | 0.42533333333333334 | 186.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | mean24 | 0.00166667 | 0 | 0.985 | 0.12475 | 239.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | mean168 | 0.0166667 | 0 | 1 | 0.9296666666666666 | 121.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | mean168 | 0.00166667 | 0 | 1 | 0.8165833333333333 | 144.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | mean672 | 0.0166667 | 0 | 1 | 0.9742500000000001 | 491.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | mean672 | 0.00166667 | 0 | 1 | 0.9206666666666667 | 491.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | scan_multiscale | 0.0166667 | 0 | 1 | 0.8785833333333335 | 149.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | scan_multiscale | 0.00166667 | 0 | 1 | 0.7499166666666668 | 198.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | mosum24 | 0.0166667 | 0 | 0.65 | 0.02958333333333333 | 28.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | mosum24 | 0.00166667 | 0 | 0.11 | 0.004166666666666667 | 25.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | mosum168 | 0.0166667 | 0 | 1 | 0.6461666666666666 | 155.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | mosum168 | 0.00166667 | 0 | 1 | 0.40549999999999997 | 155.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | ph_running | 0.0166667 | 0 | 1 | 0.8623333333333335 | 171.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | ph_running | 0.00166667 | 0 | 1 | 0.7090833333333333 | 254.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | clipped_cusum | 0.0166667 | 0 | 1 | 0.9503333333333334 | 108.0 |
| 95b8284725cf1201 | mass100 | pca_fixed | clipped_cusum | 0.00166667 | 0 | 1 | 0.9103333333333334 | 151.0 |
| 95b8284725cf1201 | null | raw | cusum025 | 0.0166667 | 0.496 | 0.39 |  |  |
| 95b8284725cf1201 | null | raw | cusum025 | 0.00166667 | 0.0455 | 0.044 |  |  |
| 95b8284725cf1201 | null | raw | cusum050 | 0.0166667 | 0.5215 | 0.4115 |  |  |
| 95b8284725cf1201 | null | raw | cusum050 | 0.00166667 | 0.0405 | 0.04 |  |  |
| 95b8284725cf1201 | null | raw | ewma005 | 0.0166667 | 0.4855 | 0.3885 |  |  |
| 95b8284725cf1201 | null | raw | ewma005 | 0.00166667 | 0.037 | 0.037 |  |  |
| 95b8284725cf1201 | null | raw | ewma020 | 0.0166667 | 0.478 | 0.3755 |  |  |
| 95b8284725cf1201 | null | raw | ewma020 | 0.00166667 | 0.0465 | 0.0455 |  |  |
| 95b8284725cf1201 | null | raw | mean24 | 0.0166667 | 0.488 | 0.3885 |  |  |
| 95b8284725cf1201 | null | raw | mean24 | 0.00166667 | 0.038 | 0.0375 |  |  |
| 95b8284725cf1201 | null | raw | mean168 | 0.0166667 | 0.4875 | 0.3955 |  |  |
| 95b8284725cf1201 | null | raw | mean168 | 0.00166667 | 0.0485 | 0.047 |  |  |
| 95b8284725cf1201 | null | raw | mean672 | 0.0166667 | 0.495 | 0.3865 |  |  |
| 95b8284725cf1201 | null | raw | mean672 | 0.00166667 | 0.038 | 0.037 |  |  |
| 95b8284725cf1201 | null | raw | scan_multiscale | 0.0166667 | 0.485 | 0.3865 |  |  |
| 95b8284725cf1201 | null | raw | scan_multiscale | 0.00166667 | 0.039 | 0.0385 |  |  |
| 95b8284725cf1201 | null | raw | mosum24 | 0.0166667 | 0.452 | 0.368 |  |  |
| 95b8284725cf1201 | null | raw | mosum24 | 0.00166667 | 0.044 | 0.0435 |  |  |
| 95b8284725cf1201 | null | raw | mosum168 | 0.0166667 | 0.4355 | 0.352 |  |  |
| 95b8284725cf1201 | null | raw | mosum168 | 0.00166667 | 0.044 | 0.044 |  |  |
| 95b8284725cf1201 | null | raw | ph_running | 0.0166667 | 0.483 | 0.388 |  |  |
| 95b8284725cf1201 | null | raw | ph_running | 0.00166667 | 0.0485 | 0.0475 |  |  |
| 95b8284725cf1201 | null | raw | clipped_cusum | 0.0166667 | 0.511 | 0.401 |  |  |
| 95b8284725cf1201 | null | raw | clipped_cusum | 0.00166667 | 0.042 | 0.0405 |  |  |
| 95b8284725cf1201 | null | median | cusum025 | 0.0166667 | 0.4905 | 0.396 |  |  |
| 95b8284725cf1201 | null | median | cusum025 | 0.00166667 | 0.0435 | 0.042 |  |  |
| 95b8284725cf1201 | null | median | cusum050 | 0.0166667 | 0.5055 | 0.4045 |  |  |
| 95b8284725cf1201 | null | median | cusum050 | 0.00166667 | 0.042 | 0.0415 |  |  |
| 95b8284725cf1201 | null | median | ewma005 | 0.0166667 | 0.471 | 0.379 |  |  |
| 95b8284725cf1201 | null | median | ewma005 | 0.00166667 | 0.0345 | 0.0335 |  |  |
| 95b8284725cf1201 | null | median | ewma020 | 0.0166667 | 0.4855 | 0.3795 |  |  |
| 95b8284725cf1201 | null | median | ewma020 | 0.00166667 | 0.0345 | 0.0345 |  |  |
| 95b8284725cf1201 | null | median | mean24 | 0.0166667 | 0.491 | 0.39 |  |  |
| 95b8284725cf1201 | null | median | mean24 | 0.00166667 | 0.0465 | 0.046 |  |  |
| 95b8284725cf1201 | null | median | mean168 | 0.0166667 | 0.476 | 0.392 |  |  |
| 95b8284725cf1201 | null | median | mean168 | 0.00166667 | 0.048 | 0.046 |  |  |
| 95b8284725cf1201 | null | median | mean672 | 0.0166667 | 0.505 | 0.407 |  |  |
| 95b8284725cf1201 | null | median | mean672 | 0.00166667 | 0.0315 | 0.0315 |  |  |
| 95b8284725cf1201 | null | median | scan_multiscale | 0.0166667 | 0.4815 | 0.3885 |  |  |
| 95b8284725cf1201 | null | median | scan_multiscale | 0.00166667 | 0.041 | 0.0405 |  |  |
| 95b8284725cf1201 | null | median | mosum24 | 0.0166667 | 0.4685 | 0.3775 |  |  |
| 95b8284725cf1201 | null | median | mosum24 | 0.00166667 | 0.0475 | 0.0475 |  |  |
| 95b8284725cf1201 | null | median | mosum168 | 0.0166667 | 0.473 | 0.383 |  |  |
| 95b8284725cf1201 | null | median | mosum168 | 0.00166667 | 0.0425 | 0.0415 |  |  |
| 95b8284725cf1201 | null | median | ph_running | 0.0166667 | 0.494 | 0.397 |  |  |
| 95b8284725cf1201 | null | median | ph_running | 0.00166667 | 0.0515 | 0.05 |  |  |
| 95b8284725cf1201 | null | median | clipped_cusum | 0.0166667 | 0.501 | 0.395 |  |  |
| 95b8284725cf1201 | null | median | clipped_cusum | 0.00166667 | 0.047 | 0.0455 |  |  |
| 95b8284725cf1201 | null | leave_one_out | cusum025 | 0.0166667 | 0.472 | 0.384 |  |  |
| 95b8284725cf1201 | null | leave_one_out | cusum025 | 0.00166667 | 0.042 | 0.0405 |  |  |
| 95b8284725cf1201 | null | leave_one_out | cusum050 | 0.0166667 | 0.506 | 0.404 |  |  |
| 95b8284725cf1201 | null | leave_one_out | cusum050 | 0.00166667 | 0.0415 | 0.0405 |  |  |
| 95b8284725cf1201 | null | leave_one_out | ewma005 | 0.0166667 | 0.4645 | 0.373 |  |  |
| 95b8284725cf1201 | null | leave_one_out | ewma005 | 0.00166667 | 0.034 | 0.0335 |  |  |
| 95b8284725cf1201 | null | leave_one_out | ewma020 | 0.0166667 | 0.48 | 0.3765 |  |  |
| 95b8284725cf1201 | null | leave_one_out | ewma020 | 0.00166667 | 0.0345 | 0.0345 |  |  |
| 95b8284725cf1201 | null | leave_one_out | mean24 | 0.0166667 | 0.4885 | 0.3905 |  |  |
| 95b8284725cf1201 | null | leave_one_out | mean24 | 0.00166667 | 0.045 | 0.0445 |  |  |
| 95b8284725cf1201 | null | leave_one_out | mean168 | 0.0166667 | 0.469 | 0.392 |  |  |
| 95b8284725cf1201 | null | leave_one_out | mean168 | 0.00166667 | 0.048 | 0.046 |  |  |
| 95b8284725cf1201 | null | leave_one_out | mean672 | 0.0166667 | 0.492 | 0.398 |  |  |
| 95b8284725cf1201 | null | leave_one_out | mean672 | 0.00166667 | 0.0335 | 0.033 |  |  |
| 95b8284725cf1201 | null | leave_one_out | scan_multiscale | 0.0166667 | 0.485 | 0.3895 |  |  |
| 95b8284725cf1201 | null | leave_one_out | scan_multiscale | 0.00166667 | 0.039 | 0.0385 |  |  |
| 95b8284725cf1201 | null | leave_one_out | mosum24 | 0.0166667 | 0.475 | 0.381 |  |  |
| 95b8284725cf1201 | null | leave_one_out | mosum24 | 0.00166667 | 0.047 | 0.0465 |  |  |
| 95b8284725cf1201 | null | leave_one_out | mosum168 | 0.0166667 | 0.4735 | 0.379 |  |  |
| 95b8284725cf1201 | null | leave_one_out | mosum168 | 0.00166667 | 0.044 | 0.043 |  |  |
| 95b8284725cf1201 | null | leave_one_out | ph_running | 0.0166667 | 0.4905 | 0.3925 |  |  |
| 95b8284725cf1201 | null | leave_one_out | ph_running | 0.00166667 | 0.0505 | 0.049 |  |  |
| 95b8284725cf1201 | null | leave_one_out | clipped_cusum | 0.0166667 | 0.4985 | 0.391 |  |  |
| 95b8284725cf1201 | null | leave_one_out | clipped_cusum | 0.00166667 | 0.046 | 0.0445 |  |  |
| 95b8284725cf1201 | null | pca_fixed | cusum025 | 0.0166667 | 0.52 | 0.407 |  |  |
| 95b8284725cf1201 | null | pca_fixed | cusum025 | 0.00166667 | 0.045 | 0.0435 |  |  |
| 95b8284725cf1201 | null | pca_fixed | cusum050 | 0.0166667 | 0.5255 | 0.4195 |  |  |
| 95b8284725cf1201 | null | pca_fixed | cusum050 | 0.00166667 | 0.0385 | 0.0385 |  |  |
| 95b8284725cf1201 | null | pca_fixed | ewma005 | 0.0166667 | 0.484 | 0.389 |  |  |
| 95b8284725cf1201 | null | pca_fixed | ewma005 | 0.00166667 | 0.0375 | 0.0365 |  |  |
| 95b8284725cf1201 | null | pca_fixed | ewma020 | 0.0166667 | 0.489 | 0.3825 |  |  |
| 95b8284725cf1201 | null | pca_fixed | ewma020 | 0.00166667 | 0.045 | 0.045 |  |  |
| 95b8284725cf1201 | null | pca_fixed | mean24 | 0.0166667 | 0.4795 | 0.3905 |  |  |
| 95b8284725cf1201 | null | pca_fixed | mean24 | 0.00166667 | 0.039 | 0.038 |  |  |
| 95b8284725cf1201 | null | pca_fixed | mean168 | 0.0166667 | 0.482 | 0.39 |  |  |
| 95b8284725cf1201 | null | pca_fixed | mean168 | 0.00166667 | 0.043 | 0.0425 |  |  |
| 95b8284725cf1201 | null | pca_fixed | mean672 | 0.0166667 | 0.483 | 0.38 |  |  |
| 95b8284725cf1201 | null | pca_fixed | mean672 | 0.00166667 | 0.041 | 0.0395 |  |  |
| 95b8284725cf1201 | null | pca_fixed | scan_multiscale | 0.0166667 | 0.475 | 0.382 |  |  |
| 95b8284725cf1201 | null | pca_fixed | scan_multiscale | 0.00166667 | 0.038 | 0.0375 |  |  |
| 95b8284725cf1201 | null | pca_fixed | mosum24 | 0.0166667 | 0.462 | 0.3775 |  |  |
| 95b8284725cf1201 | null | pca_fixed | mosum24 | 0.00166667 | 0.046 | 0.045 |  |  |
| 95b8284725cf1201 | null | pca_fixed | mosum168 | 0.0166667 | 0.466 | 0.3685 |  |  |
| 95b8284725cf1201 | null | pca_fixed | mosum168 | 0.00166667 | 0.0425 | 0.042 |  |  |
| 95b8284725cf1201 | null | pca_fixed | ph_running | 0.0166667 | 0.4765 | 0.388 |  |  |
| 95b8284725cf1201 | null | pca_fixed | ph_running | 0.00166667 | 0.0455 | 0.045 |  |  |
| 95b8284725cf1201 | null | pca_fixed | clipped_cusum | 0.0166667 | 0.5035 | 0.397 |  |  |
| 95b8284725cf1201 | null | pca_fixed | clipped_cusum | 0.00166667 | 0.0455 | 0.0445 |  |  |
| f98193bacafe2bb5 | null | raw | cusum025 | 0.0166667 | 0.4915 | 0.383 |  |  |
| f98193bacafe2bb5 | null | raw | cusum025 | 0.00166667 | 0.047 | 0.045 |  |  |
| f98193bacafe2bb5 | null | raw | cusum050 | 0.0166667 | 0.4985 | 0.3905 |  |  |
| f98193bacafe2bb5 | null | raw | cusum050 | 0.00166667 | 0.0415 | 0.041 |  |  |
| f98193bacafe2bb5 | null | raw | ewma005 | 0.0166667 | 0.4885 | 0.3905 |  |  |
| f98193bacafe2bb5 | null | raw | ewma005 | 0.00166667 | 0.053 | 0.052 |  |  |
| f98193bacafe2bb5 | null | raw | ewma020 | 0.0166667 | 0.493 | 0.3875 |  |  |
| f98193bacafe2bb5 | null | raw | ewma020 | 0.00166667 | 0.053 | 0.0525 |  |  |
| f98193bacafe2bb5 | null | raw | mean24 | 0.0166667 | 0.5135 | 0.402 |  |  |
| f98193bacafe2bb5 | null | raw | mean24 | 0.00166667 | 0.0395 | 0.0395 |  |  |
| f98193bacafe2bb5 | null | raw | mean168 | 0.0166667 | 0.5165 | 0.404 |  |  |
| f98193bacafe2bb5 | null | raw | mean168 | 0.00166667 | 0.053 | 0.0505 |  |  |
| f98193bacafe2bb5 | null | raw | mean672 | 0.0166667 | 0.515 | 0.404 |  |  |
| f98193bacafe2bb5 | null | raw | mean672 | 0.00166667 | 0.0395 | 0.0385 |  |  |
| f98193bacafe2bb5 | null | raw | scan_multiscale | 0.0166667 | 0.513 | 0.3985 |  |  |
| f98193bacafe2bb5 | null | raw | scan_multiscale | 0.00166667 | 0.037 | 0.037 |  |  |
| f98193bacafe2bb5 | null | raw | mosum24 | 0.0166667 | 0.511 | 0.4065 |  |  |
| f98193bacafe2bb5 | null | raw | mosum24 | 0.00166667 | 0.053 | 0.053 |  |  |
| f98193bacafe2bb5 | null | raw | mosum168 | 0.0166667 | 0.4965 | 0.3945 |  |  |
| f98193bacafe2bb5 | null | raw | mosum168 | 0.00166667 | 0.051 | 0.0495 |  |  |
| f98193bacafe2bb5 | null | raw | ph_running | 0.0166667 | 0.517 | 0.405 |  |  |
| f98193bacafe2bb5 | null | raw | ph_running | 0.00166667 | 0.054 | 0.053 |  |  |
| f98193bacafe2bb5 | null | raw | clipped_cusum | 0.0166667 | 0.4925 | 0.3825 |  |  |
| f98193bacafe2bb5 | null | raw | clipped_cusum | 0.00166667 | 0.047 | 0.045 |  |  |
| f98193bacafe2bb5 | null | median | cusum025 | 0.0166667 | 0.507 | 0.395 |  |  |
| f98193bacafe2bb5 | null | median | cusum025 | 0.00166667 | 0.0455 | 0.0435 |  |  |
| f98193bacafe2bb5 | null | median | cusum050 | 0.0166667 | 0.5045 | 0.3885 |  |  |
| f98193bacafe2bb5 | null | median | cusum050 | 0.00166667 | 0.045 | 0.044 |  |  |
| f98193bacafe2bb5 | null | median | ewma005 | 0.0166667 | 0.5285 | 0.4195 |  |  |
| f98193bacafe2bb5 | null | median | ewma005 | 0.00166667 | 0.047 | 0.046 |  |  |
| f98193bacafe2bb5 | null | median | ewma020 | 0.0166667 | 0.494 | 0.387 |  |  |
| f98193bacafe2bb5 | null | median | ewma020 | 0.00166667 | 0.0485 | 0.0475 |  |  |
| f98193bacafe2bb5 | null | median | mean24 | 0.0166667 | 0.535 | 0.4145 |  |  |
| f98193bacafe2bb5 | null | median | mean24 | 0.00166667 | 0.0365 | 0.0365 |  |  |
| f98193bacafe2bb5 | null | median | mean168 | 0.0166667 | 0.4955 | 0.401 |  |  |
| f98193bacafe2bb5 | null | median | mean168 | 0.00166667 | 0.0495 | 0.0485 |  |  |
| f98193bacafe2bb5 | null | median | mean672 | 0.0166667 | 0.4855 | 0.393 |  |  |
| f98193bacafe2bb5 | null | median | mean672 | 0.00166667 | 0.0385 | 0.0375 |  |  |
| f98193bacafe2bb5 | null | median | scan_multiscale | 0.0166667 | 0.5305 | 0.406 |  |  |
| f98193bacafe2bb5 | null | median | scan_multiscale | 0.00166667 | 0.031 | 0.031 |  |  |
| f98193bacafe2bb5 | null | median | mosum24 | 0.0166667 | 0.523 | 0.4095 |  |  |
| f98193bacafe2bb5 | null | median | mosum24 | 0.00166667 | 0.046 | 0.046 |  |  |
| f98193bacafe2bb5 | null | median | mosum168 | 0.0166667 | 0.4935 | 0.3875 |  |  |
| f98193bacafe2bb5 | null | median | mosum168 | 0.00166667 | 0.041 | 0.04 |  |  |
| f98193bacafe2bb5 | null | median | ph_running | 0.0166667 | 0.524 | 0.4195 |  |  |
| f98193bacafe2bb5 | null | median | ph_running | 0.00166667 | 0.056 | 0.0555 |  |  |
| f98193bacafe2bb5 | null | median | clipped_cusum | 0.0166667 | 0.5125 | 0.3965 |  |  |
| f98193bacafe2bb5 | null | median | clipped_cusum | 0.00166667 | 0.0375 | 0.037 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | cusum025 | 0.0166667 | 0.5065 | 0.3915 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | cusum025 | 0.00166667 | 0.041 | 0.039 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | cusum050 | 0.0166667 | 0.504 | 0.3915 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | cusum050 | 0.00166667 | 0.0465 | 0.046 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | ewma005 | 0.0166667 | 0.5305 | 0.4185 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | ewma005 | 0.00166667 | 0.051 | 0.05 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | ewma020 | 0.0166667 | 0.492 | 0.3835 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | ewma020 | 0.00166667 | 0.049 | 0.048 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | mean24 | 0.0166667 | 0.541 | 0.419 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | mean24 | 0.00166667 | 0.033 | 0.033 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | mean168 | 0.0166667 | 0.4995 | 0.4035 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | mean168 | 0.00166667 | 0.0485 | 0.0465 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | mean672 | 0.0166667 | 0.483 | 0.393 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | mean672 | 0.00166667 | 0.036 | 0.0355 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | scan_multiscale | 0.0166667 | 0.5375 | 0.4075 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | scan_multiscale | 0.00166667 | 0.03 | 0.03 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | mosum24 | 0.0166667 | 0.517 | 0.4075 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | mosum24 | 0.00166667 | 0.045 | 0.045 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | mosum168 | 0.0166667 | 0.487 | 0.389 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | mosum168 | 0.00166667 | 0.04 | 0.039 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | ph_running | 0.0166667 | 0.5265 | 0.417 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | ph_running | 0.00166667 | 0.057 | 0.056 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | clipped_cusum | 0.0166667 | 0.5115 | 0.398 |  |  |
| f98193bacafe2bb5 | null | leave_one_out | clipped_cusum | 0.00166667 | 0.039 | 0.0385 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | cusum025 | 0.0166667 | 0.502 | 0.391 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | cusum025 | 0.00166667 | 0.0505 | 0.049 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | cusum050 | 0.0166667 | 0.496 | 0.3895 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | cusum050 | 0.00166667 | 0.048 | 0.0475 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | ewma005 | 0.0166667 | 0.48 | 0.382 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | ewma005 | 0.00166667 | 0.053 | 0.052 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | ewma020 | 0.0166667 | 0.491 | 0.3875 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | ewma020 | 0.00166667 | 0.048 | 0.0475 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | mean24 | 0.0166667 | 0.5195 | 0.402 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | mean24 | 0.00166667 | 0.0355 | 0.0345 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | mean168 | 0.0166667 | 0.529 | 0.4105 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | mean168 | 0.00166667 | 0.0635 | 0.06 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | mean672 | 0.0166667 | 0.503 | 0.393 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | mean672 | 0.00166667 | 0.04 | 0.039 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | scan_multiscale | 0.0166667 | 0.519 | 0.4005 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | scan_multiscale | 0.00166667 | 0.032 | 0.032 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | mosum24 | 0.0166667 | 0.5115 | 0.398 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | mosum24 | 0.00166667 | 0.057 | 0.0565 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | mosum168 | 0.0166667 | 0.49 | 0.3885 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | mosum168 | 0.00166667 | 0.0425 | 0.042 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | ph_running | 0.0166667 | 0.5135 | 0.402 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | ph_running | 0.00166667 | 0.056 | 0.054 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | clipped_cusum | 0.0166667 | 0.503 | 0.391 |  |  |
| f98193bacafe2bb5 | null | pca_fixed | clipped_cusum | 0.00166667 | 0.0475 | 0.0455 |  |  |
| f98193bacafe2bb5 | mass100 | raw | cusum025 | 0.0166667 | 0 | 1 | 0.9956666666666666 | 75.0 |
| f98193bacafe2bb5 | mass100 | raw | cusum025 | 0.00166667 | 0 | 1 | 0.9996666666666667 | 108.0 |
| f98193bacafe2bb5 | mass100 | raw | cusum050 | 0.0166667 | 0 | 1 | 0.9239166666666668 | 142.0 |
| f98193bacafe2bb5 | mass100 | raw | cusum050 | 0.00166667 | 0 | 1 | 0.7845833333333334 | 203.0 |
| f98193bacafe2bb5 | mass100 | raw | ewma005 | 0.0166667 | 0 | 1 | 0.9481666666666666 | 132.0 |
| f98193bacafe2bb5 | mass100 | raw | ewma005 | 0.00166667 | 0 | 1 | 0.5456666666666666 | 230.0 |
| f98193bacafe2bb5 | mass100 | raw | ewma020 | 0.0166667 | 0 | 0.9975 | 0.22266666666666665 | 257.0 |
| f98193bacafe2bb5 | mass100 | raw | ewma020 | 0.00166667 | 0 | 0.6525 | 0.03208333333333333 | 279.0 |
| f98193bacafe2bb5 | mass100 | raw | mean24 | 0.0166667 | 0 | 1 | 0.7896666666666667 | 172.0 |
| f98193bacafe2bb5 | mass100 | raw | mean24 | 0.00166667 | 0 | 1 | 0.24225000000000002 | 250.0 |
| f98193bacafe2bb5 | mass100 | raw | mean168 | 0.0166667 | 0 | 1 | 0.9986666666666667 | 98.0 |
| f98193bacafe2bb5 | mass100 | raw | mean168 | 0.00166667 | 0 | 1 | 0.9997499999999999 | 123.0 |
| f98193bacafe2bb5 | mass100 | raw | mean672 | 0.0166667 | 0 | 1 | 1.0 | 491.0 |
| f98193bacafe2bb5 | mass100 | raw | mean672 | 0.00166667 | 0 | 1 | 1.0 | 491.0 |
| f98193bacafe2bb5 | mass100 | raw | scan_multiscale | 0.0166667 | 0 | 1 | 0.9959166666666667 | 93.0 |
| f98193bacafe2bb5 | mass100 | raw | scan_multiscale | 0.00166667 | 0 | 1 | 0.9997499999999999 | 148.0 |
| f98193bacafe2bb5 | mass100 | raw | mosum24 | 0.0166667 | 0 | 0.7425 | 0.04066666666666666 | 24.0 |
| f98193bacafe2bb5 | mass100 | raw | mosum24 | 0.00166667 | 0 | 0.1675 | 0.005833333333333334 | 24.0 |
| f98193bacafe2bb5 | mass100 | raw | mosum168 | 0.0166667 | 0 | 1 | 0.9166666666666669 | 155.0 |
| f98193bacafe2bb5 | mass100 | raw | mosum168 | 0.00166667 | 0 | 1 | 0.7127500000000001 | 155.0 |
| f98193bacafe2bb5 | mass100 | raw | ph_running | 0.0166667 | 0 | 1 | 0.9941666666666668 | 127.0 |
| f98193bacafe2bb5 | mass100 | raw | ph_running | 0.00166667 | 0 | 1 | 0.9660000000000001 | 196.0 |
| f98193bacafe2bb5 | mass100 | raw | clipped_cusum | 0.0166667 | 0 | 1 | 0.9958333333333332 | 73.0 |
| f98193bacafe2bb5 | mass100 | raw | clipped_cusum | 0.00166667 | 0 | 1 | 0.9996666666666667 | 104.0 |
| f98193bacafe2bb5 | mass100 | median | cusum025 | 0.0166667 | 0 | 0.3725 | 0.0115 | 225.5 |
| f98193bacafe2bb5 | mass100 | median | cusum025 | 0.00166667 | 0 | 0.0425 | 0.0011666666666666668 | 258.0 |
| f98193bacafe2bb5 | mass100 | median | cusum050 | 0.0166667 | 0 | 0.3975 | 0.011666666666666665 | 285.5 |
| f98193bacafe2bb5 | mass100 | median | cusum050 | 0.00166667 | 0 | 0.0525 | 0.0013333333333333335 | 270.0 |
| f98193bacafe2bb5 | mass100 | median | ewma005 | 0.0166667 | 0 | 0.36 | 0.011333333333333332 | 214.5 |
| f98193bacafe2bb5 | mass100 | median | ewma005 | 0.00166667 | 0 | 0.0375 | 0.0009166666666666668 | 272.0 |
| f98193bacafe2bb5 | mass100 | median | ewma020 | 0.0166667 | 0 | 0.3625 | 0.010833333333333332 | 256.0 |
| f98193bacafe2bb5 | mass100 | median | ewma020 | 0.00166667 | 0 | 0.06 | 0.0011666666666666668 | 221.5 |
| f98193bacafe2bb5 | mass100 | median | mean24 | 0.0166667 | 0 | 0.455 | 0.014333333333333333 | 239.5 |
| f98193bacafe2bb5 | mass100 | median | mean24 | 0.00166667 | 0 | 0.0325 | 0.0009166666666666668 | 287.0 |
| f98193bacafe2bb5 | mass100 | median | mean168 | 0.0166667 | 0 | 0.325 | 0.011833333333333333 | 230.5 |
| f98193bacafe2bb5 | mass100 | median | mean168 | 0.00166667 | 0 | 0.0425 | 0.00125 | 258.0 |
| f98193bacafe2bb5 | mass100 | median | mean672 | 0.0166667 | 0 | 0.3275 | 0.013166666666666667 | 491.0 |
| f98193bacafe2bb5 | mass100 | median | mean672 | 0.00166667 | 0 | 0.03 | 0.0010833333333333333 | 491.0 |
| f98193bacafe2bb5 | mass100 | median | scan_multiscale | 0.0166667 | 0 | 0.43 | 0.013666666666666667 | 237.5 |
| f98193bacafe2bb5 | mass100 | median | scan_multiscale | 0.00166667 | 0 | 0.035 | 0.001 | 288.0 |
| f98193bacafe2bb5 | mass100 | median | mosum24 | 0.0166667 | 0 | 0.4225 | 0.013833333333333333 | 248.0 |
| f98193bacafe2bb5 | mass100 | median | mosum24 | 0.00166667 | 0 | 0.045 | 0.00125 | 278.0 |
| f98193bacafe2bb5 | mass100 | median | mosum168 | 0.0166667 | 0 | 0.4025 | 0.01633333333333333 | 326.5 |
| f98193bacafe2bb5 | mass100 | median | mosum168 | 0.00166667 | 0 | 0.055 | 0.0018333333333333335 | 287.5 |
| f98193bacafe2bb5 | mass100 | median | ph_running | 0.0166667 | 0 | 0.385 | 0.01641666666666667 | 358.0 |
| f98193bacafe2bb5 | mass100 | median | ph_running | 0.00166667 | 0 | 0.055 | 0.0018333333333333333 | 370.5 |
| f98193bacafe2bb5 | mass100 | median | clipped_cusum | 0.0166667 | 0 | 0.39 | 0.013333333333333334 | 234.5 |
| f98193bacafe2bb5 | mass100 | median | clipped_cusum | 0.00166667 | 0 | 0.045 | 0.0011666666666666668 | 259.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | cusum025 | 0.0166667 | 0 | 0.38 | 0.011833333333333333 | 240.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | cusum025 | 0.00166667 | 0 | 0.045 | 0.0011666666666666668 | 258.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | cusum050 | 0.0166667 | 0 | 0.4075 | 0.01191666666666667 | 251.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | cusum050 | 0.00166667 | 0 | 0.0525 | 0.00125 | 247.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | ewma005 | 0.0166667 | 0 | 0.36 | 0.011083333333333334 | 217.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | ewma005 | 0.00166667 | 0 | 0.045 | 0.0010833333333333333 | 251.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | ewma020 | 0.0166667 | 0 | 0.35 | 0.010249999999999999 | 250.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | ewma020 | 0.00166667 | 0 | 0.065 | 0.0013333333333333333 | 285.5 |
| f98193bacafe2bb5 | mass100 | leave_one_out | mean24 | 0.0166667 | 0 | 0.455 | 0.014166666666666668 | 230.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | mean24 | 0.00166667 | 0 | 0.03 | 0.0008333333333333334 | 282.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | mean168 | 0.0166667 | 0 | 0.33 | 0.012166666666666668 | 230.5 |
| f98193bacafe2bb5 | mass100 | leave_one_out | mean168 | 0.00166667 | 0 | 0.0425 | 0.00125 | 258.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | mean672 | 0.0166667 | 0 | 0.3425 | 0.013666666666666667 | 491.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | mean672 | 0.00166667 | 0 | 0.025 | 0.0009166666666666668 | 491.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | scan_multiscale | 0.0166667 | 0 | 0.43 | 0.013583333333333334 | 242.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | scan_multiscale | 0.00166667 | 0 | 0.0325 | 0.0009166666666666668 | 292.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | mosum24 | 0.0166667 | 0 | 0.43 | 0.014166666666666668 | 243.5 |
| f98193bacafe2bb5 | mass100 | leave_one_out | mosum24 | 0.00166667 | 0 | 0.0375 | 0.001 | 353.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | mosum168 | 0.0166667 | 0 | 0.4025 | 0.016416666666666666 | 333.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | mosum168 | 0.00166667 | 0 | 0.0525 | 0.0018333333333333335 | 307.5 |
| f98193bacafe2bb5 | mass100 | leave_one_out | ph_running | 0.0166667 | 0 | 0.385 | 0.0165 | 355.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | ph_running | 0.00166667 | 0 | 0.055 | 0.0018333333333333333 | 405.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | clipped_cusum | 0.0166667 | 0 | 0.3925 | 0.013250000000000001 | 244.0 |
| f98193bacafe2bb5 | mass100 | leave_one_out | clipped_cusum | 0.00166667 | 0 | 0.045 | 0.0011666666666666668 | 259.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | cusum025 | 0.0166667 | 0 | 1 | 0.9811666666666667 | 75.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | cusum025 | 0.00166667 | 0 | 1 | 0.9754999999999999 | 106.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | cusum050 | 0.0166667 | 0 | 1 | 0.8560833333333333 | 129.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | cusum050 | 0.00166667 | 0 | 1 | 0.7191666666666667 | 175.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | ewma005 | 0.0166667 | 0 | 1 | 0.8945000000000002 | 121.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | ewma005 | 0.00166667 | 0 | 1 | 0.5384166666666667 | 206.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | ewma020 | 0.0166667 | 0 | 1 | 0.23233333333333334 | 254.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | ewma020 | 0.00166667 | 0 | 0.685 | 0.03458333333333333 | 278.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | mean24 | 0.0166667 | 0 | 1 | 0.7580833333333333 | 157.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | mean24 | 0.00166667 | 0 | 1 | 0.26183333333333336 | 237.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | mean168 | 0.0166667 | 0 | 1 | 0.99 | 98.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | mean168 | 0.00166667 | 0 | 1 | 0.9786666666666668 | 121.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | mean672 | 0.0166667 | 0 | 1 | 0.9945 | 491.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | mean672 | 0.00166667 | 0 | 1 | 0.9895000000000002 | 491.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | scan_multiscale | 0.0166667 | 0 | 1 | 0.9842500000000001 | 93.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | scan_multiscale | 0.00166667 | 0 | 1 | 0.9754999999999999 | 147.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | mosum24 | 0.0166667 | 0 | 0.765 | 0.04650000000000001 | 24.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | mosum24 | 0.00166667 | 0 | 0.2075 | 0.006833333333333334 | 24.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | mosum168 | 0.0166667 | 0 | 1 | 0.8640000000000001 | 155.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | mosum168 | 0.00166667 | 0 | 1 | 0.6630000000000001 | 155.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | ph_running | 0.0166667 | 0 | 1 | 0.9671666666666667 | 128.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | ph_running | 0.00166667 | 0 | 1 | 0.9085833333333333 | 197.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | clipped_cusum | 0.0166667 | 0 | 1 | 0.9813333333333334 | 73.0 |
| f98193bacafe2bb5 | mass100 | pca_fixed | clipped_cusum | 0.00166667 | 0 | 1 | 0.9754166666666667 | 103.0 |
| f98193bacafe2bb5 | common_event | raw | cusum025 | 0.0166667 | 0 | 1 | 0.9965833333333333 | 27.0 |
| f98193bacafe2bb5 | common_event | raw | cusum025 | 0.00166667 | 0 | 1 | 0.9975833333333334 | 38.0 |
| f98193bacafe2bb5 | common_event | raw | cusum050 | 0.0166667 | 0 | 1 | 0.99275 | 26.0 |
| f98193bacafe2bb5 | common_event | raw | cusum050 | 0.00166667 | 0 | 1 | 0.9844166666666667 | 35.0 |
| f98193bacafe2bb5 | common_event | raw | ewma005 | 0.0166667 | 0 | 1 | 0.9868333333333333 | 27.0 |
| f98193bacafe2bb5 | common_event | raw | ewma005 | 0.00166667 | 0 | 1 | 0.8779166666666669 | 38.0 |
| f98193bacafe2bb5 | common_event | raw | ewma020 | 0.0166667 | 0 | 1 | 0.3188333333333333 | 38.0 |
| f98193bacafe2bb5 | common_event | raw | ewma020 | 0.00166667 | 0 | 0.89 | 0.07241666666666666 | 40.0 |
| f98193bacafe2bb5 | common_event | raw | mean24 | 0.0166667 | 0 | 1 | 0.9627500000000001 | 23.0 |
| f98193bacafe2bb5 | common_event | raw | mean24 | 0.00166667 | 0 | 1 | 0.7000833333333333 | 32.0 |
| f98193bacafe2bb5 | common_event | raw | mean168 | 0.0166667 | 0 | 1 | 0.992 | 50.0 |
| f98193bacafe2bb5 | common_event | raw | mean168 | 0.00166667 | 0 | 1 | 0.9329166666666668 | 61.0 |
| f98193bacafe2bb5 | common_event | raw | mean672 | 0.0166667 | 0 | 1 | 0.5225 | 491.0 |
| f98193bacafe2bb5 | common_event | raw | mean672 | 0.00166667 | 0 | 0.995 | 0.18116666666666667 | 491.0 |
| f98193bacafe2bb5 | common_event | raw | scan_multiscale | 0.0166667 | 0 | 1 | 0.996 | 23.0 |
| f98193bacafe2bb5 | common_event | raw | scan_multiscale | 0.00166667 | 0 | 1 | 0.9944166666666666 | 44.0 |
| f98193bacafe2bb5 | common_event | raw | mosum24 | 0.0166667 | 0 | 1 | 0.3453333333333333 | 21.0 |
| f98193bacafe2bb5 | common_event | raw | mosum24 | 0.00166667 | 0 | 0.9775 | 0.12925 | 21.0 |
| f98193bacafe2bb5 | common_event | raw | mosum168 | 0.0166667 | 0 | 1 | 0.7423333333333333 | 155.0 |
| f98193bacafe2bb5 | common_event | raw | mosum168 | 0.00166667 | 0 | 1 | 0.4589999999999999 | 155.0 |
| f98193bacafe2bb5 | common_event | raw | ph_running | 0.0166667 | 0 | 1 | 0.9217500000000001 | 51.0 |
| f98193bacafe2bb5 | common_event | raw | ph_running | 0.00166667 | 0 | 1 | 0.4643333333333333 | 63.0 |
| f98193bacafe2bb5 | common_event | raw | clipped_cusum | 0.0166667 | 0 | 1 | 0.99625 | 26.0 |
| f98193bacafe2bb5 | common_event | raw | clipped_cusum | 0.00166667 | 0 | 1 | 0.9989166666666668 | 37.0 |
| f98193bacafe2bb5 | common_event | median | cusum025 | 0.0166667 | 0 | 0.385 | 0.012583333333333334 | 250.0 |
| f98193bacafe2bb5 | common_event | median | cusum025 | 0.00166667 | 0 | 0.0325 | 0.0009166666666666668 | 384.0 |
| f98193bacafe2bb5 | common_event | median | cusum050 | 0.0166667 | 0 | 0.4375 | 0.014416666666666666 | 235.0 |
| f98193bacafe2bb5 | common_event | median | cusum050 | 0.00166667 | 0 | 0.04 | 0.001 | 312.5 |
| f98193bacafe2bb5 | common_event | median | ewma005 | 0.0166667 | 0 | 0.4075 | 0.014750000000000001 | 248.0 |
| f98193bacafe2bb5 | common_event | median | ewma005 | 0.00166667 | 0 | 0.0375 | 0.001 | 275.5 |
| f98193bacafe2bb5 | common_event | median | ewma020 | 0.0166667 | 0 | 0.4175 | 0.014083333333333331 | 233.0 |
| f98193bacafe2bb5 | common_event | median | ewma020 | 0.00166667 | 0 | 0.07 | 0.0015000000000000002 | 181.5 |
| f98193bacafe2bb5 | common_event | median | mean24 | 0.0166667 | 0 | 0.44 | 0.015166666666666667 | 267.0 |
| f98193bacafe2bb5 | common_event | median | mean24 | 0.00166667 | 0 | 0.045 | 0.00125 | 258.0 |
| f98193bacafe2bb5 | common_event | median | mean168 | 0.0166667 | 0 | 0.36 | 0.013333333333333334 | 303.5 |
| f98193bacafe2bb5 | common_event | median | mean168 | 0.00166667 | 0 | 0.05 | 0.0015000000000000002 | 333.0 |
| f98193bacafe2bb5 | common_event | median | mean672 | 0.0166667 | 0 | 0.3575 | 0.013416666666666665 | 491.0 |
| f98193bacafe2bb5 | common_event | median | mean672 | 0.00166667 | 0 | 0.025 | 0.0008333333333333333 | 499.5 |
| f98193bacafe2bb5 | common_event | median | scan_multiscale | 0.0166667 | 0 | 0.435 | 0.015500000000000003 | 279.0 |
| f98193bacafe2bb5 | common_event | median | scan_multiscale | 0.00166667 | 0 | 0.035 | 0.0009166666666666668 | 285.0 |
| f98193bacafe2bb5 | common_event | median | mosum24 | 0.0166667 | 0 | 0.3775 | 0.013333333333333334 | 269.0 |
| f98193bacafe2bb5 | common_event | median | mosum24 | 0.00166667 | 0 | 0.035 | 0.0008333333333333334 | 207.0 |
| f98193bacafe2bb5 | common_event | median | mosum168 | 0.0166667 | 0 | 0.4 | 0.0165 | 331.5 |
| f98193bacafe2bb5 | common_event | median | mosum168 | 0.00166667 | 0 | 0.03 | 0.001 | 297.5 |
| f98193bacafe2bb5 | common_event | median | ph_running | 0.0166667 | 0 | 0.46 | 0.01875 | 364.0 |
| f98193bacafe2bb5 | common_event | median | ph_running | 0.00166667 | 0 | 0.06 | 0.0020833333333333333 | 457.0 |
| f98193bacafe2bb5 | common_event | median | clipped_cusum | 0.0166667 | 0 | 0.385 | 0.0125 | 248.0 |
| f98193bacafe2bb5 | common_event | median | clipped_cusum | 0.00166667 | 0 | 0.0425 | 0.00125 | 344.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | cusum025 | 0.0166667 | 0 | 0.38 | 0.012583333333333334 | 246.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | cusum025 | 0.00166667 | 0 | 0.035 | 0.001 | 362.5 |
| f98193bacafe2bb5 | common_event | leave_one_out | cusum050 | 0.0166667 | 0 | 0.45 | 0.014666666666666668 | 236.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | cusum050 | 0.00166667 | 0 | 0.04 | 0.001 | 313.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | ewma005 | 0.0166667 | 0 | 0.4125 | 0.014499999999999999 | 249.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | ewma005 | 0.00166667 | 0 | 0.0375 | 0.0009166666666666668 | 278.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | ewma020 | 0.0166667 | 0 | 0.415 | 0.013666666666666667 | 232.5 |
| f98193bacafe2bb5 | common_event | leave_one_out | ewma020 | 0.00166667 | 0 | 0.0725 | 0.0016666666666666668 | 181.5 |
| f98193bacafe2bb5 | common_event | leave_one_out | mean24 | 0.0166667 | 0 | 0.43 | 0.014583333333333335 | 270.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | mean24 | 0.00166667 | 0 | 0.04 | 0.0010833333333333333 | 258.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | mean168 | 0.0166667 | 0 | 0.3475 | 0.013500000000000002 | 297.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | mean168 | 0.00166667 | 0 | 0.0525 | 0.0015833333333333335 | 343.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | mean672 | 0.0166667 | 0 | 0.355 | 0.013250000000000001 | 491.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | mean672 | 0.00166667 | 0 | 0.025 | 0.0008333333333333333 | 499.5 |
| f98193bacafe2bb5 | common_event | leave_one_out | scan_multiscale | 0.0166667 | 0 | 0.4375 | 0.015333333333333334 | 273.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | scan_multiscale | 0.00166667 | 0 | 0.0375 | 0.001 | 301.5 |
| f98193bacafe2bb5 | common_event | leave_one_out | mosum24 | 0.0166667 | 0 | 0.375 | 0.013666666666666667 | 269.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | mosum24 | 0.00166667 | 0 | 0.0325 | 0.0008333333333333334 | 207.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | mosum168 | 0.0166667 | 0 | 0.4 | 0.016416666666666666 | 331.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | mosum168 | 0.00166667 | 0 | 0.0225 | 0.0007500000000000001 | 259.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | ph_running | 0.0166667 | 0 | 0.4475 | 0.018333333333333333 | 363.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | ph_running | 0.00166667 | 0 | 0.0525 | 0.0018333333333333335 | 462.5 |
| f98193bacafe2bb5 | common_event | leave_one_out | clipped_cusum | 0.0166667 | 0 | 0.37 | 0.0125 | 248.0 |
| f98193bacafe2bb5 | common_event | leave_one_out | clipped_cusum | 0.00166667 | 0 | 0.045 | 0.0013333333333333335 | 344.5 |
| f98193bacafe2bb5 | common_event | pca_fixed | cusum025 | 0.0166667 | 0 | 1 | 0.9738333333333334 | 27.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | cusum025 | 0.00166667 | 0 | 1 | 0.9479166666666667 | 37.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | cusum050 | 0.0166667 | 0 | 1 | 0.93975 | 25.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | cusum050 | 0.00166667 | 0 | 1 | 0.905 | 33.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | ewma005 | 0.0166667 | 0 | 1 | 0.9341666666666667 | 27.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | ewma005 | 0.00166667 | 0 | 1 | 0.7949166666666667 | 36.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | ewma020 | 0.0166667 | 0 | 1 | 0.3416666666666666 | 35.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | ewma020 | 0.00166667 | 0 | 0.9475 | 0.08991666666666666 | 38.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | mean24 | 0.0166667 | 0 | 1 | 0.8950000000000001 | 22.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | mean24 | 0.00166667 | 0 | 1 | 0.6444166666666666 | 30.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | mean168 | 0.0166667 | 0 | 1 | 0.9520000000000002 | 49.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | mean168 | 0.00166667 | 0 | 1 | 0.8653333333333335 | 59.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | mean672 | 0.0166667 | 0 | 1 | 0.5116666666666667 | 491.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | mean672 | 0.00166667 | 0 | 1 | 0.18691666666666668 | 491.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | scan_multiscale | 0.0166667 | 0 | 1 | 0.9660000000000001 | 23.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | scan_multiscale | 0.00166667 | 0 | 1 | 0.92625 | 42.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | mosum24 | 0.0166667 | 0 | 1 | 0.3515833333333333 | 20.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | mosum24 | 0.00166667 | 0 | 0.995 | 0.153 | 21.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | mosum168 | 0.0166667 | 0 | 1 | 0.691 | 155.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | mosum168 | 0.00166667 | 0 | 1 | 0.44199999999999995 | 155.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | ph_running | 0.0166667 | 0 | 1 | 0.8434166666666667 | 50.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | ph_running | 0.00166667 | 0 | 1 | 0.42674999999999996 | 61.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | clipped_cusum | 0.0166667 | 0 | 1 | 0.975 | 26.0 |
| f98193bacafe2bb5 | common_event | pca_fixed | clipped_cusum | 0.00166667 | 0 | 1 | 0.9534166666666667 | 36.0 |
| f98193bacafe2bb5 | local10 | raw | cusum025 | 0.0166667 | 0.465 | 1 | 0.995 | 74.0 |
| f98193bacafe2bb5 | local10 | raw | cusum025 | 0.00166667 | 0.0325 | 1 | 0.9991666666666665 | 107.0 |
| f98193bacafe2bb5 | local10 | raw | cusum050 | 0.0166667 | 0.435 | 1 | 0.9241666666666666 | 142.0 |
| f98193bacafe2bb5 | local10 | raw | cusum050 | 0.00166667 | 0.0375 | 0.995 | 0.7883333333333333 | 193.5 |
| f98193bacafe2bb5 | local10 | raw | ewma005 | 0.0166667 | 0.475 | 1 | 0.9449999999999998 | 132.5 |
| f98193bacafe2bb5 | local10 | raw | ewma005 | 0.00166667 | 0.0325 | 0.9225 | 0.5508333333333333 | 227.0 |
| f98193bacafe2bb5 | local10 | raw | ewma020 | 0.0166667 | 0.465 | 0.715 | 0.22583333333333333 | 263.0 |
| f98193bacafe2bb5 | local10 | raw | ewma020 | 0.00166667 | 0.0575 | 0.15 | 0.0325 | 270.0 |
| f98193bacafe2bb5 | local10 | raw | mean24 | 0.0166667 | 0.5 | 1 | 0.8058333333333334 | 172.0 |
| f98193bacafe2bb5 | local10 | raw | mean24 | 0.00166667 | 0.0325 | 0.5725 | 0.2408333333333333 | 243.0 |
| f98193bacafe2bb5 | local10 | raw | mean168 | 0.0166667 | 0.4175 | 1 | 0.9983333333333333 | 98.0 |
| f98193bacafe2bb5 | local10 | raw | mean168 | 0.00166667 | 0.035 | 1 | 0.9991666666666665 | 123.0 |
| f98193bacafe2bb5 | local10 | raw | mean672 | 0.0166667 | 0.44 | 1 | 1.0 | 491.0 |
| f98193bacafe2bb5 | local10 | raw | mean672 | 0.00166667 | 0.0275 | 1 | 1.0 | 491.0 |
| f98193bacafe2bb5 | local10 | raw | scan_multiscale | 0.0166667 | 0.5125 | 1 | 0.9941666666666668 | 91.0 |
| f98193bacafe2bb5 | local10 | raw | scan_multiscale | 0.00166667 | 0.03 | 1 | 0.9991666666666665 | 148.0 |
| f98193bacafe2bb5 | local10 | raw | mosum24 | 0.0166667 | 0.5575 | 0.52 | 0.0475 | 23.0 |
| f98193bacafe2bb5 | local10 | raw | mosum24 | 0.00166667 | 0.0375 | 0.06 | 0.006666666666666666 | 25.0 |
| f98193bacafe2bb5 | local10 | raw | mosum168 | 0.0166667 | 0.3975 | 1 | 0.9166666666666665 | 155.0 |
| f98193bacafe2bb5 | local10 | raw | mosum168 | 0.00166667 | 0.0325 | 0.99 | 0.7366666666666667 | 155.0 |
| f98193bacafe2bb5 | local10 | raw | ph_running | 0.0166667 | 0.495 | 1 | 0.995 | 125.0 |
| f98193bacafe2bb5 | local10 | raw | ph_running | 0.00166667 | 0.0525 | 1 | 0.9725 | 191.0 |
| f98193bacafe2bb5 | local10 | raw | clipped_cusum | 0.0166667 | 0.455 | 1 | 0.995 | 72.0 |
| f98193bacafe2bb5 | local10 | raw | clipped_cusum | 0.00166667 | 0.04 | 1 | 0.9983333333333333 | 103.0 |
| f98193bacafe2bb5 | local10 | median | cusum025 | 0.0166667 | 0.21 | 1 | 0.9975 | 90.0 |
| f98193bacafe2bb5 | local10 | median | cusum025 | 0.00166667 | 0.01 | 1 | 0.9975 | 129.0 |
| f98193bacafe2bb5 | local10 | median | cusum050 | 0.0166667 | 0.2975 | 1 | 0.7991666666666667 | 177.0 |
| f98193bacafe2bb5 | local10 | median | cusum050 | 0.00166667 | 0.0175 | 0.9225 | 0.5466666666666666 | 230.5 |
| f98193bacafe2bb5 | local10 | median | ewma005 | 0.0166667 | 0.2825 | 1 | 0.8741666666666665 | 157.0 |
| f98193bacafe2bb5 | local10 | median | ewma005 | 0.00166667 | 0.02 | 0.8 | 0.4058333333333334 | 240.0 |
| f98193bacafe2bb5 | local10 | median | ewma020 | 0.0166667 | 0.36 | 0.645 | 0.18333333333333335 | 271.5 |
| f98193bacafe2bb5 | local10 | median | ewma020 | 0.00166667 | 0.03 | 0.115 | 0.029166666666666664 | 250.0 |
| f98193bacafe2bb5 | local10 | median | mean24 | 0.0166667 | 0.31 | 0.98 | 0.6808333333333333 | 192.0 |
| f98193bacafe2bb5 | local10 | median | mean24 | 0.00166667 | 0.0225 | 0.44 | 0.17 | 249.0 |
| f98193bacafe2bb5 | local10 | median | mean168 | 0.0166667 | 0.1175 | 1 | 0.9991666666666665 | 107.0 |
| f98193bacafe2bb5 | local10 | median | mean168 | 0.00166667 | 0.0025 | 1 | 0.9975 | 137.0 |
| f98193bacafe2bb5 | local10 | median | mean672 | 0.0166667 | 0.035 | 1 | 1.0 | 491.0 |
| f98193bacafe2bb5 | local10 | median | mean672 | 0.00166667 | 0.0025 | 1 | 1.0 | 491.0 |
| f98193bacafe2bb5 | local10 | median | scan_multiscale | 0.0166667 | 0.26 | 1 | 0.9966666666666667 | 122.0 |
| f98193bacafe2bb5 | local10 | median | scan_multiscale | 0.00166667 | 0.01 | 1 | 0.9975 | 167.0 |
| f98193bacafe2bb5 | local10 | median | mosum24 | 0.0166667 | 0.5025 | 0.4675 | 0.03833333333333333 | 24.0 |
| f98193bacafe2bb5 | local10 | median | mosum24 | 0.00166667 | 0.03 | 0.0475 | 0.005833333333333333 | 34.0 |
| f98193bacafe2bb5 | local10 | median | mosum168 | 0.0166667 | 0.3325 | 1 | 0.835 | 155.0 |
| f98193bacafe2bb5 | local10 | median | mosum168 | 0.00166667 | 0.015 | 0.9125 | 0.5616666666666666 | 155.0 |
| f98193bacafe2bb5 | local10 | median | ph_running | 0.0166667 | 0.145 | 1 | 0.9858333333333333 | 148.0 |
| f98193bacafe2bb5 | local10 | median | ph_running | 0.00166667 | 0.01 | 1 | 0.9116666666666667 | 231.0 |
| f98193bacafe2bb5 | local10 | median | clipped_cusum | 0.0166667 | 0.2225 | 1 | 0.995 | 86.0 |
| f98193bacafe2bb5 | local10 | median | clipped_cusum | 0.00166667 | 0.0025 | 1 | 0.9983333333333333 | 125.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | cusum025 | 0.0166667 | 0.2175 | 1 | 0.9966666666666667 | 88.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | cusum025 | 0.00166667 | 0.005 | 1 | 0.9975 | 127.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | cusum050 | 0.0166667 | 0.3075 | 1 | 0.8166666666666665 | 175.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | cusum050 | 0.00166667 | 0.0175 | 0.925 | 0.5566666666666666 | 228.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | ewma005 | 0.0166667 | 0.2775 | 1 | 0.8891666666666665 | 154.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | ewma005 | 0.00166667 | 0.0175 | 0.82 | 0.4266666666666667 | 231.5 |
| f98193bacafe2bb5 | local10 | leave_one_out | ewma020 | 0.0166667 | 0.35 | 0.6525 | 0.18833333333333332 | 271.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | ewma020 | 0.00166667 | 0.03 | 0.12 | 0.032499999999999994 | 248.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | mean24 | 0.0166667 | 0.3 | 0.985 | 0.6875 | 190.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | mean24 | 0.00166667 | 0.0175 | 0.4275 | 0.1675 | 249.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | mean168 | 0.0166667 | 0.1175 | 1 | 0.9991666666666665 | 106.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | mean168 | 0.00166667 | 0.0025 | 1 | 0.9975 | 136.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | mean672 | 0.0166667 | 0.035 | 1 | 1.0 | 491.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | mean672 | 0.00166667 | 0.0025 | 1 | 1.0 | 491.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | scan_multiscale | 0.0166667 | 0.25 | 1 | 0.9958333333333335 | 118.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | scan_multiscale | 0.00166667 | 0.01 | 1 | 0.9975 | 164.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | mosum24 | 0.0166667 | 0.5225 | 0.47 | 0.03583333333333333 | 23.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | mosum24 | 0.00166667 | 0.0325 | 0.0425 | 0.004166666666666667 | 26.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | mosum168 | 0.0166667 | 0.325 | 1 | 0.8375 | 155.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | mosum168 | 0.00166667 | 0.015 | 0.9125 | 0.5633333333333334 | 155.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | ph_running | 0.0166667 | 0.1375 | 1 | 0.9858333333333333 | 147.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | ph_running | 0.00166667 | 0.01 | 1 | 0.9116666666666666 | 229.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | clipped_cusum | 0.0166667 | 0.22 | 1 | 0.995 | 85.0 |
| f98193bacafe2bb5 | local10 | leave_one_out | clipped_cusum | 0.00166667 | 0.0025 | 1 | 0.9975 | 123.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | cusum025 | 0.0166667 | 0.515 | 1 | 0.995 | 76.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | cusum025 | 0.00166667 | 0.045 | 1 | 0.9975 | 107.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | cusum050 | 0.0166667 | 0.4575 | 1 | 0.9058333333333332 | 144.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | cusum050 | 0.00166667 | 0.04 | 0.9825 | 0.7566666666666666 | 192.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | ewma005 | 0.0166667 | 0.5 | 1 | 0.9299999999999998 | 134.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | ewma005 | 0.00166667 | 0.04 | 0.9175 | 0.5441666666666667 | 218.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | ewma020 | 0.0166667 | 0.4725 | 0.7175 | 0.2175 | 267.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | ewma020 | 0.00166667 | 0.05 | 0.1525 | 0.03666666666666667 | 280.5 |
| f98193bacafe2bb5 | local10 | pca_fixed | mean24 | 0.0166667 | 0.5325 | 0.9975 | 0.7883333333333333 | 171.5 |
| f98193bacafe2bb5 | local10 | pca_fixed | mean24 | 0.00166667 | 0.035 | 0.5775 | 0.23583333333333337 | 237.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | mean168 | 0.0166667 | 0.5675 | 1 | 0.9983333333333333 | 99.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | mean168 | 0.00166667 | 0.06 | 1 | 0.9975 | 123.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | mean672 | 0.0166667 | 0.65 | 1 | 1.0 | 491.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | mean672 | 0.00166667 | 0.06 | 1 | 1.0 | 491.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | scan_multiscale | 0.0166667 | 0.5475 | 1 | 0.9941666666666668 | 94.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | scan_multiscale | 0.00166667 | 0.035 | 1 | 0.9975 | 150.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | mosum24 | 0.0166667 | 0.5425 | 0.49 | 0.0475 | 24.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | mosum24 | 0.00166667 | 0.05 | 0.0675 | 0.005833333333333333 | 21.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | mosum168 | 0.0166667 | 0.4175 | 0.9975 | 0.9025 | 155.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | mosum168 | 0.00166667 | 0.03 | 0.9825 | 0.7083333333333333 | 155.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | ph_running | 0.0166667 | 0.5725 | 1 | 0.9933333333333334 | 128.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | ph_running | 0.00166667 | 0.065 | 1 | 0.9558333333333333 | 198.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | clipped_cusum | 0.0166667 | 0.49 | 1 | 0.9933333333333334 | 73.0 |
| f98193bacafe2bb5 | local10 | pca_fixed | clipped_cusum | 0.00166667 | 0.045 | 1 | 0.9975 | 104.0 |
| f98193bacafe2bb5 | mass60 | raw | cusum025 | 0.0166667 | 0.1625 | 1 | 0.9973611111111111 | 75.0 |
| f98193bacafe2bb5 | mass60 | raw | cusum025 | 0.00166667 | 0.0125 | 1 | 0.9995833333333334 | 107.0 |
| f98193bacafe2bb5 | mass60 | raw | cusum050 | 0.0166667 | 0.21 | 1 | 0.9279166666666668 | 142.0 |
| f98193bacafe2bb5 | mass60 | raw | cusum050 | 0.00166667 | 0.0125 | 1 | 0.795 | 196.0 |
| f98193bacafe2bb5 | mass60 | raw | ewma005 | 0.0166667 | 0.205 | 1 | 0.9506944444444446 | 129.0 |
| f98193bacafe2bb5 | mass60 | raw | ewma005 | 0.00166667 | 0.015 | 1 | 0.5556944444444444 | 224.0 |
| f98193bacafe2bb5 | mass60 | raw | ewma020 | 0.0166667 | 0.2 | 0.9925 | 0.2286111111111111 | 242.0 |
| f98193bacafe2bb5 | mass60 | raw | ewma020 | 0.00166667 | 0.0175 | 0.5225 | 0.03888888888888889 | 251.5 |
| f98193bacafe2bb5 | mass60 | raw | mean24 | 0.0166667 | 0.2325 | 1 | 0.8020833333333335 | 167.0 |
| f98193bacafe2bb5 | mass60 | raw | mean24 | 0.00166667 | 0.0125 | 0.9975 | 0.25569444444444445 | 245.0 |
| f98193bacafe2bb5 | mass60 | raw | mean168 | 0.0166667 | 0.215 | 1 | 0.9990277777777777 | 97.0 |
| f98193bacafe2bb5 | mass60 | raw | mean168 | 0.00166667 | 0.005 | 1 | 0.9998611111111111 | 122.0 |
| f98193bacafe2bb5 | mass60 | raw | mean672 | 0.0166667 | 0.215 | 1 | 1.0 | 491.0 |
| f98193bacafe2bb5 | mass60 | raw | mean672 | 0.00166667 | 0.015 | 1 | 1.0 | 491.0 |
| f98193bacafe2bb5 | mass60 | raw | scan_multiscale | 0.0166667 | 0.2175 | 1 | 0.9965277777777777 | 92.0 |
| f98193bacafe2bb5 | mass60 | raw | scan_multiscale | 0.00166667 | 0.0075 | 1 | 0.9994444444444445 | 148.0 |
| f98193bacafe2bb5 | mass60 | raw | mosum24 | 0.0166667 | 0.205 | 0.69 | 0.04055555555555555 | 24.0 |
| f98193bacafe2bb5 | mass60 | raw | mosum24 | 0.00166667 | 0.03 | 0.16 | 0.007361111111111111 | 23.0 |
| f98193bacafe2bb5 | mass60 | raw | mosum168 | 0.0166667 | 0.2025 | 1 | 0.9175000000000001 | 155.0 |
| f98193bacafe2bb5 | mass60 | raw | mosum168 | 0.00166667 | 0.03 | 1 | 0.7147222222222223 | 155.0 |
| f98193bacafe2bb5 | mass60 | raw | ph_running | 0.0166667 | 0.2175 | 1 | 0.9948611111111112 | 126.0 |
| f98193bacafe2bb5 | mass60 | raw | ph_running | 0.00166667 | 0.0225 | 1 | 0.9669444444444446 | 197.0 |
| f98193bacafe2bb5 | mass60 | raw | clipped_cusum | 0.0166667 | 0.1725 | 1 | 0.9979166666666666 | 73.0 |
| f98193bacafe2bb5 | mass60 | raw | clipped_cusum | 0.00166667 | 0.01 | 1 | 0.9995833333333334 | 104.0 |
| f98193bacafe2bb5 | mass60 | median | cusum025 | 0.0166667 | 0.0275 | 1 | 0.3595833333333333 | 268.0 |
| f98193bacafe2bb5 | mass60 | median | cusum025 | 0.00166667 | 0 | 0.9475 | 0.1488888888888889 | 307.5 |
| f98193bacafe2bb5 | mass60 | median | cusum050 | 0.0166667 | 0.05 | 0.865 | 0.09680555555555558 | 258.0 |
| f98193bacafe2bb5 | mass60 | median | cusum050 | 0.00166667 | 0.0025 | 0.2425 | 0.014722222222222222 | 257.5 |
| f98193bacafe2bb5 | mass60 | median | ewma005 | 0.0166667 | 0.0525 | 0.945 | 0.14930555555555558 | 270.0 |
| f98193bacafe2bb5 | mass60 | median | ewma005 | 0.00166667 | 0 | 0.365 | 0.022361111111111106 | 294.0 |
| f98193bacafe2bb5 | mass60 | median | ewma020 | 0.0166667 | 0.055 | 0.6275 | 0.044027777777777784 | 280.0 |
| f98193bacafe2bb5 | mass60 | median | ewma020 | 0.00166667 | 0 | 0.095 | 0.005138888888888888 | 356.0 |
| f98193bacafe2bb5 | mass60 | median | mean24 | 0.0166667 | 0.045 | 0.8825 | 0.10416666666666669 | 260.5 |
| f98193bacafe2bb5 | mass60 | median | mean24 | 0.00166667 | 0 | 0.1625 | 0.009444444444444445 | 259.5 |
| f98193bacafe2bb5 | mass60 | median | mean168 | 0.0166667 | 0.015 | 1 | 0.6030555555555556 | 247.0 |
| f98193bacafe2bb5 | mass60 | median | mean168 | 0.00166667 | 0 | 0.9925 | 0.22111111111111115 | 293.0 |
| f98193bacafe2bb5 | mass60 | median | mean672 | 0.0166667 | 0 | 1 | 0.8159722222222223 | 491.0 |
| f98193bacafe2bb5 | mass60 | median | mean672 | 0.00166667 | 0 | 1 | 0.46375 | 491.0 |
| f98193bacafe2bb5 | mass60 | median | scan_multiscale | 0.0166667 | 0.04 | 1 | 0.4415277777777778 | 334.0 |
| f98193bacafe2bb5 | mass60 | median | scan_multiscale | 0.00166667 | 0 | 0.9025 | 0.12083333333333333 | 393.5 |
| f98193bacafe2bb5 | mass60 | median | mosum24 | 0.0166667 | 0.175 | 0.4275 | 0.015972222222222224 | 222.0 |
| f98193bacafe2bb5 | mass60 | median | mosum24 | 0.00166667 | 0.0225 | 0.06 | 0.0016666666666666666 | 283.0 |
| f98193bacafe2bb5 | mass60 | median | mosum168 | 0.0166667 | 0.1325 | 0.9725 | 0.1388888888888889 | 167.0 |
| f98193bacafe2bb5 | mass60 | median | mosum168 | 0.00166667 | 0.015 | 0.4225 | 0.028194444444444446 | 169.0 |
| f98193bacafe2bb5 | mass60 | median | ph_running | 0.0166667 | 0 | 1 | 0.3516666666666666 | 310.0 |
| f98193bacafe2bb5 | mass60 | median | ph_running | 0.00166667 | 0 | 0.9075 | 0.11583333333333334 | 382.5 |
| f98193bacafe2bb5 | mass60 | median | clipped_cusum | 0.0166667 | 0.04 | 1 | 0.3566666666666667 | 267.0 |
| f98193bacafe2bb5 | mass60 | median | clipped_cusum | 0.00166667 | 0 | 0.945 | 0.14236111111111113 | 305.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | cusum025 | 0.0166667 | 0.025 | 1 | 0.365 | 268.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | cusum025 | 0.00166667 | 0 | 0.955 | 0.1501388888888889 | 306.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | cusum050 | 0.0166667 | 0.055 | 0.8775 | 0.09902777777777778 | 261.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | cusum050 | 0.00166667 | 0.0025 | 0.2475 | 0.014722222222222223 | 257.5 |
| f98193bacafe2bb5 | mass60 | leave_one_out | ewma005 | 0.0166667 | 0.0475 | 0.9525 | 0.15347222222222223 | 270.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | ewma005 | 0.00166667 | 0 | 0.375 | 0.02361111111111111 | 294.5 |
| f98193bacafe2bb5 | mass60 | leave_one_out | ewma020 | 0.0166667 | 0.055 | 0.6175 | 0.044305555555555556 | 275.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | ewma020 | 0.00166667 | 0 | 0.1075 | 0.005555555555555556 | 345.5 |
| f98193bacafe2bb5 | mass60 | leave_one_out | mean24 | 0.0166667 | 0.05 | 0.8875 | 0.10569444444444445 | 256.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | mean24 | 0.00166667 | 0 | 0.17 | 0.00986111111111111 | 262.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | mean168 | 0.0166667 | 0.015 | 1 | 0.6097222222222222 | 244.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | mean168 | 0.00166667 | 0 | 0.995 | 0.22569444444444442 | 294.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | mean672 | 0.0166667 | 0 | 1 | 0.8181944444444446 | 491.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | mean672 | 0.00166667 | 0 | 1 | 0.46916666666666673 | 491.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | scan_multiscale | 0.0166667 | 0.0375 | 1 | 0.4552777777777778 | 333.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | scan_multiscale | 0.00166667 | 0 | 0.925 | 0.13444444444444448 | 393.5 |
| f98193bacafe2bb5 | mass60 | leave_one_out | mosum24 | 0.0166667 | 0.185 | 0.4325 | 0.016666666666666666 | 254.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | mosum24 | 0.00166667 | 0.025 | 0.0625 | 0.0016666666666666666 | 283.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | mosum168 | 0.0166667 | 0.1325 | 0.965 | 0.13819444444444445 | 167.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | mosum168 | 0.00166667 | 0.015 | 0.4075 | 0.02736111111111111 | 168.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | ph_running | 0.0166667 | 0 | 1 | 0.3506944444444444 | 309.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | ph_running | 0.00166667 | 0 | 0.91 | 0.11597222222222223 | 380.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | clipped_cusum | 0.0166667 | 0.0375 | 1 | 0.3665277777777778 | 267.0 |
| f98193bacafe2bb5 | mass60 | leave_one_out | clipped_cusum | 0.00166667 | 0.0025 | 0.945 | 0.14861111111111114 | 305.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | cusum025 | 0.0166667 | 0.385 | 1 | 0.9833333333333334 | 75.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | cusum025 | 0.00166667 | 0.115 | 1 | 0.9784722222222223 | 106.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | cusum050 | 0.0166667 | 0.2575 | 1 | 0.8755555555555555 | 131.5 |
| f98193bacafe2bb5 | mass60 | pca_fixed | cusum050 | 0.00166667 | 0.0375 | 1 | 0.7423611111111111 | 178.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | ewma005 | 0.0166667 | 0.2925 | 1 | 0.9105555555555557 | 124.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | ewma005 | 0.00166667 | 0.025 | 1 | 0.5501388888888888 | 209.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | ewma020 | 0.0166667 | 0.22 | 0.995 | 0.23444444444444443 | 240.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | ewma020 | 0.00166667 | 0.02 | 0.5425 | 0.03930555555555555 | 251.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | mean24 | 0.0166667 | 0.2775 | 1 | 0.7743055555555556 | 158.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | mean24 | 0.00166667 | 0.02 | 1 | 0.25916666666666666 | 236.5 |
| f98193bacafe2bb5 | mass60 | pca_fixed | mean168 | 0.0166667 | 0.6 | 1 | 0.9918055555555556 | 98.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | mean168 | 0.00166667 | 0.1475 | 1 | 0.9808333333333334 | 120.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | mean672 | 0.0166667 | 0.7675 | 1 | 0.9963888888888889 | 491.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | mean672 | 0.00166667 | 0.275 | 1 | 0.9904166666666666 | 491.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | scan_multiscale | 0.0166667 | 0.46 | 1 | 0.9870833333333334 | 91.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | scan_multiscale | 0.00166667 | 0.0875 | 1 | 0.9793055555555555 | 148.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | mosum24 | 0.0166667 | 0.215 | 0.67 | 0.042777777777777776 | 24.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | mosum24 | 0.00166667 | 0.045 | 0.1825 | 0.008055555555555555 | 23.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | mosum168 | 0.0166667 | 0.3025 | 1 | 0.8694444444444445 | 155.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | mosum168 | 0.00166667 | 0.07 | 1 | 0.6684722222222221 | 155.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | ph_running | 0.0166667 | 0.485 | 1 | 0.9744444444444446 | 128.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | ph_running | 0.00166667 | 0.095 | 1 | 0.9216666666666669 | 199.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | clipped_cusum | 0.0166667 | 0.3975 | 1 | 0.9841666666666667 | 72.0 |
| f98193bacafe2bb5 | mass60 | pca_fixed | clipped_cusum | 0.00166667 | 0.105 | 1 | 0.9786111111111111 | 103.0 |
| 8734d80d40798f99 | local10 | raw | cusum025 | 0.05 | 0.5025 | 0.925 | 0.915 | 231.0 |
| 8734d80d40798f99 | local10 | raw | cusum025 | 0.005 | 0.0725 | 0.7675 | 0.7675 | 329.0 |
| 8734d80d40798f99 | local10 | raw | cusum050 | 0.05 | 0.48 | 0.5675 | 0.55 | 276.0 |
| 8734d80d40798f99 | local10 | raw | cusum050 | 0.005 | 0.0575 | 0.3125 | 0.3125 | 310.0 |
| 8734d80d40798f99 | local10 | raw | ewma005 | 0.05 | 0.5225 | 0.31 | 0.2875 | 278.0 |
| 8734d80d40798f99 | local10 | raw | ewma005 | 0.005 | 0.045 | 0.0625 | 0.06 | 340.5 |
| 8734d80d40798f99 | local10 | raw | ewma020 | 0.05 | 0.605 | 0.24 | 0.1725 | 268.0 |
| 8734d80d40798f99 | local10 | raw | ewma020 | 0.005 | 0.0575 | 0.0425 | 0.0225 | 283.0 |
| 8734d80d40798f99 | local10 | raw | mean24 | 0.05 | 0.6 | 0.24 | 0.1975 | 296.0 |
| 8734d80d40798f99 | local10 | raw | mean24 | 0.005 | 0.0775 | 0.035 | 0.0325 | 191.0 |
| 8734d80d40798f99 | local10 | raw | mean168 | 0.05 | 0.515 | 0.8375 | 0.83 | 202.0 |
| 8734d80d40798f99 | local10 | raw | mean168 | 0.005 | 0.0975 | 0.4175 | 0.415 | 290.5 |
| 8734d80d40798f99 | local10 | raw | mean672 | 0.05 | 0.53 | 0.985 | 0.985 | 491.0 |
| 8734d80d40798f99 | local10 | raw | mean672 | 0.005 | 0.06 | 0.84 | 0.84 | 491.0 |
| 8734d80d40798f99 | local10 | raw | scan_multiscale | 0.05 | 0.58 | 0.635 | 0.6175 | 323.0 |
| 8734d80d40798f99 | local10 | raw | scan_multiscale | 0.005 | 0.065 | 0.2125 | 0.2125 | 391.0 |
| 8734d80d40798f99 | local10 | raw | mosum24 | 0.05 | 0.6475 | 0.16 | 0.055 | 264.0 |
| 8734d80d40798f99 | local10 | raw | mosum24 | 0.005 | 0.115 | 0.0375 | 0.0125 | 160.0 |
| 8734d80d40798f99 | local10 | raw | mosum168 | 0.05 | 0.505 | 0.3875 | 0.3375 | 158.0 |
| 8734d80d40798f99 | local10 | raw | mosum168 | 0.005 | 0.0725 | 0.0975 | 0.0925 | 158.0 |
| 8734d80d40798f99 | local10 | raw | ph_running | 0.05 | 0.555 | 0.7275 | 0.7275 | 262.0 |
| 8734d80d40798f99 | local10 | raw | ph_running | 0.005 | 0.04 | 0.38 | 0.38 | 361.0 |
| 8734d80d40798f99 | local10 | raw | clipped_cusum | 0.05 | 0.4975 | 0.935 | 0.925 | 225.0 |
| 8734d80d40798f99 | local10 | raw | clipped_cusum | 0.005 | 0.07 | 0.79 | 0.79 | 321.0 |
| 8734d80d40798f99 | local10 | median | cusum025 | 0.05 | 0.215 | 1 | 0.9925 | 35.0 |
| 8734d80d40798f99 | local10 | median | cusum025 | 0.005 | 0.01 | 1 | 0.995 | 51.0 |
| 8734d80d40798f99 | local10 | median | cusum050 | 0.05 | 0.3325 | 1 | 0.9825 | 42.0 |
| 8734d80d40798f99 | local10 | median | cusum050 | 0.005 | 0.02 | 1 | 0.9975 | 60.0 |
| 8734d80d40798f99 | local10 | median | ewma005 | 0.05 | 0.2125 | 1 | 0.9875 | 39.0 |
| 8734d80d40798f99 | local10 | median | ewma005 | 0.005 | 0.0125 | 1 | 0.9975 | 72.0 |
| 8734d80d40798f99 | local10 | median | ewma020 | 0.05 | 0.2925 | 0.875 | 0.825 | 152.0 |
| 8734d80d40798f99 | local10 | median | ewma020 | 0.005 | 0.0275 | 0.32 | 0.2975 | 258.0 |
| 8734d80d40798f99 | local10 | median | mean24 | 0.05 | 0.265 | 1 | 0.9875 | 41.0 |
| 8734d80d40798f99 | local10 | median | mean24 | 0.005 | 0.0225 | 0.985 | 0.9825 | 98.0 |
| 8734d80d40798f99 | local10 | median | mean168 | 0.05 | 0.125 | 1 | 0.9925 | 61.0 |
| 8734d80d40798f99 | local10 | median | mean168 | 0.005 | 0.005 | 1 | 1.0 | 79.0 |
| 8734d80d40798f99 | local10 | median | mean672 | 0.05 | 0.015 | 1 | 1.0 | 491.0 |
| 8734d80d40798f99 | local10 | median | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 8734d80d40798f99 | local10 | median | scan_multiscale | 0.05 | 0.235 | 1 | 0.9875 | 41.0 |
| 8734d80d40798f99 | local10 | median | scan_multiscale | 0.005 | 0.0225 | 1 | 0.9975 | 61.0 |
| 8734d80d40798f99 | local10 | median | mosum24 | 0.05 | 0.465 | 0.52 | 0.28 | 23.0 |
| 8734d80d40798f99 | local10 | median | mosum24 | 0.005 | 0.0425 | 0.085 | 0.0425 | 25.0 |
| 8734d80d40798f99 | local10 | median | mosum168 | 0.05 | 0.3425 | 1 | 1.0 | 155.0 |
| 8734d80d40798f99 | local10 | median | mosum168 | 0.005 | 0.0325 | 0.9975 | 0.9975 | 155.0 |
| 8734d80d40798f99 | local10 | median | ph_running | 0.05 | 0.105 | 1 | 0.9975 | 61.0 |
| 8734d80d40798f99 | local10 | median | ph_running | 0.005 | 0.01 | 1 | 1.0 | 97.0 |
| 8734d80d40798f99 | local10 | median | clipped_cusum | 0.05 | 0.21 | 1 | 0.99 | 34.0 |
| 8734d80d40798f99 | local10 | median | clipped_cusum | 0.005 | 0.015 | 1 | 0.9975 | 49.0 |
| 8734d80d40798f99 | local10 | leave_one_out | cusum025 | 0.05 | 0.2075 | 1 | 0.9925 | 33.0 |
| 8734d80d40798f99 | local10 | leave_one_out | cusum025 | 0.005 | 0.0175 | 1 | 0.995 | 49.0 |
| 8734d80d40798f99 | local10 | leave_one_out | cusum050 | 0.05 | 0.315 | 1 | 0.9875 | 39.0 |
| 8734d80d40798f99 | local10 | leave_one_out | cusum050 | 0.005 | 0.02 | 1 | 0.9975 | 58.0 |
| 8734d80d40798f99 | local10 | leave_one_out | ewma005 | 0.05 | 0.215 | 1 | 0.9875 | 38.0 |
| 8734d80d40798f99 | local10 | leave_one_out | ewma005 | 0.005 | 0.02 | 1 | 0.9975 | 65.0 |
| 8734d80d40798f99 | local10 | leave_one_out | ewma020 | 0.05 | 0.3025 | 0.8875 | 0.8475 | 137.0 |
| 8734d80d40798f99 | local10 | leave_one_out | ewma020 | 0.005 | 0.03 | 0.3275 | 0.3025 | 248.0 |
| 8734d80d40798f99 | local10 | leave_one_out | mean24 | 0.05 | 0.2525 | 1 | 0.9875 | 38.0 |
| 8734d80d40798f99 | local10 | leave_one_out | mean24 | 0.005 | 0.02 | 0.995 | 0.9925 | 91.0 |
| 8734d80d40798f99 | local10 | leave_one_out | mean168 | 0.05 | 0.1225 | 1 | 0.9925 | 59.0 |
| 8734d80d40798f99 | local10 | leave_one_out | mean168 | 0.005 | 0.005 | 1 | 1.0 | 76.5 |
| 8734d80d40798f99 | local10 | leave_one_out | mean672 | 0.05 | 0.0125 | 1 | 1.0 | 491.0 |
| 8734d80d40798f99 | local10 | leave_one_out | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| 8734d80d40798f99 | local10 | leave_one_out | scan_multiscale | 0.05 | 0.2375 | 1 | 0.9875 | 37.0 |
| 8734d80d40798f99 | local10 | leave_one_out | scan_multiscale | 0.005 | 0.02 | 1 | 0.9975 | 59.0 |
| 8734d80d40798f99 | local10 | leave_one_out | mosum24 | 0.05 | 0.5125 | 0.54 | 0.255 | 22.0 |
| 8734d80d40798f99 | local10 | leave_one_out | mosum24 | 0.005 | 0.055 | 0.1025 | 0.0475 | 25.0 |
| 8734d80d40798f99 | local10 | leave_one_out | mosum168 | 0.05 | 0.3275 | 1 | 1.0 | 155.0 |
| 8734d80d40798f99 | local10 | leave_one_out | mosum168 | 0.005 | 0.0375 | 0.9975 | 0.9975 | 155.0 |
| 8734d80d40798f99 | local10 | leave_one_out | ph_running | 0.05 | 0.1025 | 1 | 0.995 | 61.0 |
| 8734d80d40798f99 | local10 | leave_one_out | ph_running | 0.005 | 0 | 1 | 1.0 | 97.0 |
| 8734d80d40798f99 | local10 | leave_one_out | clipped_cusum | 0.05 | 0.2125 | 1 | 0.99 | 33.0 |
| 8734d80d40798f99 | local10 | leave_one_out | clipped_cusum | 0.005 | 0.0175 | 1 | 0.9975 | 48.0 |
| 8734d80d40798f99 | local10 | pca_fixed | cusum025 | 0.05 | 0.1925 | 1 | 0.99 | 34.0 |
| 8734d80d40798f99 | local10 | pca_fixed | cusum025 | 0.005 | 0.0125 | 1 | 0.9975 | 49.0 |
| 8734d80d40798f99 | local10 | pca_fixed | cusum050 | 0.05 | 0.285 | 1 | 0.9875 | 39.0 |
| 8734d80d40798f99 | local10 | pca_fixed | cusum050 | 0.005 | 0.0225 | 1 | 0.9975 | 57.0 |
| 8734d80d40798f99 | local10 | pca_fixed | ewma005 | 0.05 | 0.2225 | 1 | 0.9875 | 38.0 |
| 8734d80d40798f99 | local10 | pca_fixed | ewma005 | 0.005 | 0.0275 | 1 | 0.9975 | 64.0 |
| 8734d80d40798f99 | local10 | pca_fixed | ewma020 | 0.05 | 0.3 | 0.905 | 0.8675 | 137.0 |
| 8734d80d40798f99 | local10 | pca_fixed | ewma020 | 0.005 | 0.03 | 0.33 | 0.3075 | 260.0 |
| 8734d80d40798f99 | local10 | pca_fixed | mean24 | 0.05 | 0.2675 | 1 | 0.99 | 36.0 |
| 8734d80d40798f99 | local10 | pca_fixed | mean24 | 0.005 | 0.0225 | 0.9925 | 0.99 | 90.0 |
| 8734d80d40798f99 | local10 | pca_fixed | mean168 | 0.05 | 0.14 | 1 | 0.995 | 57.5 |
| 8734d80d40798f99 | local10 | pca_fixed | mean168 | 0.005 | 0.0125 | 1 | 1.0 | 75.0 |
| 8734d80d40798f99 | local10 | pca_fixed | mean672 | 0.05 | 0.015 | 1 | 1.0 | 491.0 |
| 8734d80d40798f99 | local10 | pca_fixed | mean672 | 0.005 | 0.0025 | 1 | 1.0 | 491.0 |
| 8734d80d40798f99 | local10 | pca_fixed | scan_multiscale | 0.05 | 0.25 | 1 | 0.99 | 36.0 |
| 8734d80d40798f99 | local10 | pca_fixed | scan_multiscale | 0.005 | 0.02 | 1 | 0.9975 | 58.0 |
| 8734d80d40798f99 | local10 | pca_fixed | mosum24 | 0.05 | 0.47 | 0.51 | 0.2425 | 22.0 |
| 8734d80d40798f99 | local10 | pca_fixed | mosum24 | 0.005 | 0.0575 | 0.1075 | 0.0525 | 23.0 |
| 8734d80d40798f99 | local10 | pca_fixed | mosum168 | 0.05 | 0.3375 | 1 | 1.0 | 155.0 |
| 8734d80d40798f99 | local10 | pca_fixed | mosum168 | 0.005 | 0.03 | 1 | 1.0 | 155.0 |
| 8734d80d40798f99 | local10 | pca_fixed | ph_running | 0.05 | 0.115 | 1 | 0.9975 | 60.0 |
| 8734d80d40798f99 | local10 | pca_fixed | ph_running | 0.005 | 0.0075 | 1 | 1.0 | 92.0 |
| 8734d80d40798f99 | local10 | pca_fixed | clipped_cusum | 0.05 | 0.1975 | 1 | 0.9925 | 32.0 |
| 8734d80d40798f99 | local10 | pca_fixed | clipped_cusum | 0.005 | 0.0175 | 1 | 1.0 | 47.0 |
| 8734d80d40798f99 | common_event | raw | cusum025 | 0.05 | 0 | 0.55 | 0.3625 | 63.0 |
| 8734d80d40798f99 | common_event | raw | cusum025 | 0.005 | 0 | 0.195 | 0.08375 | 81.0 |
| 8734d80d40798f99 | common_event | raw | cusum050 | 0.05 | 0 | 0.465 | 0.29074999999999995 | 58.0 |
| 8734d80d40798f99 | common_event | raw | cusum050 | 0.005 | 0 | 0.15 | 0.08725 | 64.0 |
| 8734d80d40798f99 | common_event | raw | ewma005 | 0.05 | 0 | 0.3 | 0.17275 | 52.0 |
| 8734d80d40798f99 | common_event | raw | ewma005 | 0.005 | 0 | 0.0625 | 0.035 | 56.0 |
| 8734d80d40798f99 | common_event | raw | ewma020 | 0.05 | 0 | 0.2575 | 0.1025 | 55.0 |
| 8734d80d40798f99 | common_event | raw | ewma020 | 0.005 | 0 | 0.0375 | 0.00825 | 56.0 |
| 8734d80d40798f99 | common_event | raw | mean24 | 0.05 | 0 | 0.2375 | 0.1255 | 56.0 |
| 8734d80d40798f99 | common_event | raw | mean24 | 0.005 | 0 | 0.0375 | 0.021 | 60.0 |
| 8734d80d40798f99 | common_event | raw | mean168 | 0.05 | 0 | 0.5375 | 0.35875 | 71.0 |
| 8734d80d40798f99 | common_event | raw | mean168 | 0.005 | 0 | 0.1825 | 0.09775 | 85.0 |
| 8734d80d40798f99 | common_event | raw | mean672 | 0.05 | 0 | 0.36 | 0.22450000000000003 | 491.0 |
| 8734d80d40798f99 | common_event | raw | mean672 | 0.005 | 0 | 0.0975 | 0.0425 | 491.0 |
| 8734d80d40798f99 | common_event | raw | scan_multiscale | 0.05 | 0 | 0.37 | 0.21050000000000002 | 62.0 |
| 8734d80d40798f99 | common_event | raw | scan_multiscale | 0.005 | 0 | 0.09 | 0.04800000000000001 | 62.0 |
| 8734d80d40798f99 | common_event | raw | mosum24 | 0.05 | 0 | 0.15 | 0.04924999999999999 | 184.0 |
| 8734d80d40798f99 | common_event | raw | mosum24 | 0.005 | 0 | 0.015 | 0.003500000000000001 | 285.0 |
| 8734d80d40798f99 | common_event | raw | mosum168 | 0.05 | 0 | 0.33 | 0.1825 | 155.0 |
| 8734d80d40798f99 | common_event | raw | mosum168 | 0.005 | 0 | 0.1025 | 0.042249999999999996 | 155.0 |
| 8734d80d40798f99 | common_event | raw | ph_running | 0.05 | 0 | 0.36 | 0.17300000000000001 | 71.0 |
| 8734d80d40798f99 | common_event | raw | ph_running | 0.005 | 0 | 0.03 | 0.009750000000000002 | 75.0 |
| 8734d80d40798f99 | common_event | raw | clipped_cusum | 0.05 | 0 | 0.56 | 0.37825000000000003 | 63.0 |
| 8734d80d40798f99 | common_event | raw | clipped_cusum | 0.005 | 0 | 0.2075 | 0.09824999999999999 | 80.0 |
| 8734d80d40798f99 | common_event | median | cusum025 | 0.05 | 0 | 0.395 | 0.0385 | 263.0 |
| 8734d80d40798f99 | common_event | median | cusum025 | 0.005 | 0 | 0.0325 | 0.0025 | 340.5 |
| 8734d80d40798f99 | common_event | median | cusum050 | 0.05 | 0 | 0.415 | 0.043250000000000004 | 297.0 |
| 8734d80d40798f99 | common_event | median | cusum050 | 0.005 | 0 | 0.0425 | 0.0032500000000000007 | 366.0 |
| 8734d80d40798f99 | common_event | median | ewma005 | 0.05 | 0 | 0.4025 | 0.03925 | 280.0 |
| 8734d80d40798f99 | common_event | median | ewma005 | 0.005 | 0 | 0.04 | 0.0034999999999999996 | 356.5 |
| 8734d80d40798f99 | common_event | median | ewma020 | 0.05 | 0 | 0.415 | 0.04050000000000001 | 283.0 |
| 8734d80d40798f99 | common_event | median | ewma020 | 0.005 | 0 | 0.04 | 0.0034999999999999996 | 261.5 |
| 8734d80d40798f99 | common_event | median | mean24 | 0.05 | 0 | 0.4225 | 0.0395 | 285.0 |
| 8734d80d40798f99 | common_event | median | mean24 | 0.005 | 0 | 0.0375 | 0.0027500000000000003 | 373.0 |
| 8734d80d40798f99 | common_event | median | mean168 | 0.05 | 0 | 0.4175 | 0.043250000000000004 | 213.0 |
| 8734d80d40798f99 | common_event | median | mean168 | 0.005 | 0 | 0.045 | 0.004 | 240.0 |
| 8734d80d40798f99 | common_event | median | mean672 | 0.05 | 0 | 0.385 | 0.045 | 491.0 |
| 8734d80d40798f99 | common_event | median | mean672 | 0.005 | 0 | 0.04 | 0.004 | 491.0 |
| 8734d80d40798f99 | common_event | median | scan_multiscale | 0.05 | 0 | 0.4125 | 0.03775 | 284.0 |
| 8734d80d40798f99 | common_event | median | scan_multiscale | 0.005 | 0 | 0.0375 | 0.0032500000000000003 | 374.0 |
| 8734d80d40798f99 | common_event | median | mosum24 | 0.05 | 0 | 0.3975 | 0.03925 | 286.0 |
| 8734d80d40798f99 | common_event | median | mosum24 | 0.005 | 0 | 0.0325 | 0.0030000000000000005 | 321.5 |
| 8734d80d40798f99 | common_event | median | mosum168 | 0.05 | 0 | 0.4025 | 0.049749999999999996 | 345.0 |
| 8734d80d40798f99 | common_event | median | mosum168 | 0.005 | 0 | 0.06 | 0.006000000000000001 | 389.0 |
| 8734d80d40798f99 | common_event | median | ph_running | 0.05 | 0 | 0.44 | 0.053 | 331.0 |
| 8734d80d40798f99 | common_event | median | ph_running | 0.005 | 0 | 0.0775 | 0.007750000000000002 | 369.0 |
| 8734d80d40798f99 | common_event | median | clipped_cusum | 0.05 | 0 | 0.39 | 0.0385 | 281.0 |
| 8734d80d40798f99 | common_event | median | clipped_cusum | 0.005 | 0 | 0.03 | 0.0025 | 297.5 |
| 8734d80d40798f99 | common_event | leave_one_out | cusum025 | 0.05 | 0 | 0.415 | 0.03975 | 256.0 |
| 8734d80d40798f99 | common_event | leave_one_out | cusum025 | 0.005 | 0 | 0.035 | 0.003 | 206.5 |
| 8734d80d40798f99 | common_event | leave_one_out | cusum050 | 0.05 | 0 | 0.4225 | 0.0435 | 282.0 |
| 8734d80d40798f99 | common_event | leave_one_out | cusum050 | 0.005 | 0 | 0.0425 | 0.0035000000000000005 | 371.5 |
| 8734d80d40798f99 | common_event | leave_one_out | ewma005 | 0.05 | 0 | 0.4075 | 0.04125 | 278.0 |
| 8734d80d40798f99 | common_event | leave_one_out | ewma005 | 0.005 | 0 | 0.0375 | 0.0030000000000000005 | 300.0 |
| 8734d80d40798f99 | common_event | leave_one_out | ewma020 | 0.05 | 0 | 0.4 | 0.04 | 272.0 |
| 8734d80d40798f99 | common_event | leave_one_out | ewma020 | 0.005 | 0 | 0.0375 | 0.0035000000000000005 | 261.5 |
| 8734d80d40798f99 | common_event | leave_one_out | mean24 | 0.05 | 0 | 0.4375 | 0.0395 | 293.5 |
| 8734d80d40798f99 | common_event | leave_one_out | mean24 | 0.005 | 0 | 0.0375 | 0.0032500000000000003 | 323.0 |
| 8734d80d40798f99 | common_event | leave_one_out | mean168 | 0.05 | 0 | 0.425 | 0.044250000000000005 | 218.0 |
| 8734d80d40798f99 | common_event | leave_one_out | mean168 | 0.005 | 0 | 0.0425 | 0.00375 | 235.0 |
| 8734d80d40798f99 | common_event | leave_one_out | mean672 | 0.05 | 0 | 0.3725 | 0.04324999999999999 | 491.0 |
| 8734d80d40798f99 | common_event | leave_one_out | mean672 | 0.005 | 0 | 0.0425 | 0.0045000000000000005 | 491.5 |
| 8734d80d40798f99 | common_event | leave_one_out | scan_multiscale | 0.05 | 0 | 0.4025 | 0.037000000000000005 | 300.0 |
| 8734d80d40798f99 | common_event | leave_one_out | scan_multiscale | 0.005 | 0 | 0.0325 | 0.0027500000000000003 | 345.0 |
| 8734d80d40798f99 | common_event | leave_one_out | mosum24 | 0.05 | 0 | 0.3875 | 0.03675 | 286.0 |
| 8734d80d40798f99 | common_event | leave_one_out | mosum24 | 0.005 | 0 | 0.0475 | 0.00425 | 271.0 |
| 8734d80d40798f99 | common_event | leave_one_out | mosum168 | 0.05 | 0 | 0.395 | 0.04875 | 321.0 |
| 8734d80d40798f99 | common_event | leave_one_out | mosum168 | 0.005 | 0 | 0.0525 | 0.00525 | 402.0 |
| 8734d80d40798f99 | common_event | leave_one_out | ph_running | 0.05 | 0 | 0.46 | 0.054000000000000006 | 324.0 |
| 8734d80d40798f99 | common_event | leave_one_out | ph_running | 0.005 | 0 | 0.0725 | 0.007250000000000001 | 403.0 |
| 8734d80d40798f99 | common_event | leave_one_out | clipped_cusum | 0.05 | 0 | 0.4 | 0.038 | 255.5 |
| 8734d80d40798f99 | common_event | leave_one_out | clipped_cusum | 0.005 | 0 | 0.035 | 0.003 | 201.0 |
| 8734d80d40798f99 | common_event | pca_fixed | cusum025 | 0.05 | 0 | 0.405 | 0.03925 | 265.0 |
| 8734d80d40798f99 | common_event | pca_fixed | cusum025 | 0.005 | 0 | 0.03 | 0.0022500000000000003 | 335.0 |
| 8734d80d40798f99 | common_event | pca_fixed | cusum050 | 0.05 | 0 | 0.4075 | 0.0375 | 270.5 |
| 8734d80d40798f99 | common_event | pca_fixed | cusum050 | 0.005 | 0 | 0.0425 | 0.0030000000000000005 | 318.0 |
| 8734d80d40798f99 | common_event | pca_fixed | ewma005 | 0.05 | 0 | 0.425 | 0.04100000000000001 | 311.5 |
| 8734d80d40798f99 | common_event | pca_fixed | ewma005 | 0.005 | 0 | 0.05 | 0.004 | 290.0 |
| 8734d80d40798f99 | common_event | pca_fixed | ewma020 | 0.05 | 0 | 0.415 | 0.040749999999999995 | 297.0 |
| 8734d80d40798f99 | common_event | pca_fixed | ewma020 | 0.005 | 0 | 0.035 | 0.0035000000000000005 | 319.0 |
| 8734d80d40798f99 | common_event | pca_fixed | mean24 | 0.05 | 0 | 0.4175 | 0.03899999999999999 | 309.0 |
| 8734d80d40798f99 | common_event | pca_fixed | mean24 | 0.005 | 0 | 0.045 | 0.0030000000000000005 | 412.5 |
| 8734d80d40798f99 | common_event | pca_fixed | mean168 | 0.05 | 0 | 0.4125 | 0.043 | 222.0 |
| 8734d80d40798f99 | common_event | pca_fixed | mean168 | 0.005 | 0 | 0.0325 | 0.0032500000000000003 | 241.0 |
| 8734d80d40798f99 | common_event | pca_fixed | mean672 | 0.05 | 0 | 0.3975 | 0.044000000000000004 | 491.0 |
| 8734d80d40798f99 | common_event | pca_fixed | mean672 | 0.005 | 0 | 0.045 | 0.004750000000000001 | 498.0 |
| 8734d80d40798f99 | common_event | pca_fixed | scan_multiscale | 0.05 | 0 | 0.41 | 0.03775 | 290.0 |
| 8734d80d40798f99 | common_event | pca_fixed | scan_multiscale | 0.005 | 0 | 0.0425 | 0.0027500000000000003 | 393.0 |
| 8734d80d40798f99 | common_event | pca_fixed | mosum24 | 0.05 | 0 | 0.39 | 0.04 | 283.0 |
| 8734d80d40798f99 | common_event | pca_fixed | mosum24 | 0.005 | 0 | 0.05 | 0.0045000000000000005 | 321.0 |
| 8734d80d40798f99 | common_event | pca_fixed | mosum168 | 0.05 | 0 | 0.41 | 0.05125 | 346.0 |
| 8734d80d40798f99 | common_event | pca_fixed | mosum168 | 0.005 | 0 | 0.05 | 0.00525 | 418.0 |
| 8734d80d40798f99 | common_event | pca_fixed | ph_running | 0.05 | 0 | 0.4725 | 0.05474999999999999 | 325.0 |
| 8734d80d40798f99 | common_event | pca_fixed | ph_running | 0.005 | 0 | 0.0625 | 0.006250000000000001 | 387.0 |
| 8734d80d40798f99 | common_event | pca_fixed | clipped_cusum | 0.05 | 0 | 0.39 | 0.03775 | 289.0 |
| 8734d80d40798f99 | common_event | pca_fixed | clipped_cusum | 0.005 | 0 | 0.0325 | 0.0025 | 302.5 |
| 8734d80d40798f99 | null | raw | cusum025 | 0.05 | 0.6195 | 0.115 |  |  |
| 8734d80d40798f99 | null | raw | cusum025 | 0.005 | 0.087 | 0.0175 |  |  |
| 8734d80d40798f99 | null | raw | cusum050 | 0.05 | 0.6005 | 0.111 |  |  |
| 8734d80d40798f99 | null | raw | cusum050 | 0.005 | 0.0975 | 0.02 |  |  |
| 8734d80d40798f99 | null | raw | ewma005 | 0.05 | 0.571 | 0.114 |  |  |
| 8734d80d40798f99 | null | raw | ewma005 | 0.005 | 0.075 | 0.0155 |  |  |
| 8734d80d40798f99 | null | raw | ewma020 | 0.05 | 0.4505 | 0.1285 |  |  |
| 8734d80d40798f99 | null | raw | ewma020 | 0.005 | 0.0715 | 0.019 |  |  |
| 8734d80d40798f99 | null | raw | mean24 | 0.05 | 0.6155 | 0.119 |  |  |
| 8734d80d40798f99 | null | raw | mean24 | 0.005 | 0.0825 | 0.018 |  |  |
| 8734d80d40798f99 | null | raw | mean168 | 0.05 | 0.605 | 0.11 |  |  |
| 8734d80d40798f99 | null | raw | mean168 | 0.005 | 0.1015 | 0.0205 |  |  |
| 8734d80d40798f99 | null | raw | mean672 | 0.05 | 0.504 | 0.1035 |  |  |
| 8734d80d40798f99 | null | raw | mean672 | 0.005 | 0.0665 | 0.017 |  |  |
| 8734d80d40798f99 | null | raw | scan_multiscale | 0.05 | 0.6335 | 0.1165 |  |  |
| 8734d80d40798f99 | null | raw | scan_multiscale | 0.005 | 0.0925 | 0.0205 |  |  |
| 8734d80d40798f99 | null | raw | mosum24 | 0.05 | 0.6315 | 0.164 |  |  |
| 8734d80d40798f99 | null | raw | mosum24 | 0.005 | 0.0965 | 0.024 |  |  |
| 8734d80d40798f99 | null | raw | mosum168 | 0.05 | 0.6505 | 0.145 |  |  |
| 8734d80d40798f99 | null | raw | mosum168 | 0.005 | 0.064 | 0.0195 |  |  |
| 8734d80d40798f99 | null | raw | ph_running | 0.05 | 0.6525 | 0.1355 |  |  |
| 8734d80d40798f99 | null | raw | ph_running | 0.005 | 0.056 | 0.016 |  |  |
| 8734d80d40798f99 | null | raw | clipped_cusum | 0.05 | 0.616 | 0.1185 |  |  |
| 8734d80d40798f99 | null | raw | clipped_cusum | 0.005 | 0.095 | 0.019 |  |  |
| 8734d80d40798f99 | null | median | cusum025 | 0.05 | 0.4895 | 0.396 |  |  |
| 8734d80d40798f99 | null | median | cusum025 | 0.005 | 0.045 | 0.045 |  |  |
| 8734d80d40798f99 | null | median | cusum050 | 0.05 | 0.498 | 0.394 |  |  |
| 8734d80d40798f99 | null | median | cusum050 | 0.005 | 0.0495 | 0.049 |  |  |
| 8734d80d40798f99 | null | median | ewma005 | 0.05 | 0.488 | 0.3855 |  |  |
| 8734d80d40798f99 | null | median | ewma005 | 0.005 | 0.059 | 0.0585 |  |  |
| 8734d80d40798f99 | null | median | ewma020 | 0.05 | 0.493 | 0.3915 |  |  |
| 8734d80d40798f99 | null | median | ewma020 | 0.005 | 0.0425 | 0.042 |  |  |
| 8734d80d40798f99 | null | median | mean24 | 0.05 | 0.5045 | 0.4025 |  |  |
| 8734d80d40798f99 | null | median | mean24 | 0.005 | 0.05 | 0.05 |  |  |
| 8734d80d40798f99 | null | median | mean168 | 0.05 | 0.528 | 0.4305 |  |  |
| 8734d80d40798f99 | null | median | mean168 | 0.005 | 0.039 | 0.0385 |  |  |
| 8734d80d40798f99 | null | median | mean672 | 0.05 | 0.482 | 0.413 |  |  |
| 8734d80d40798f99 | null | median | mean672 | 0.005 | 0.0485 | 0.048 |  |  |
| 8734d80d40798f99 | null | median | scan_multiscale | 0.05 | 0.5075 | 0.406 |  |  |
| 8734d80d40798f99 | null | median | scan_multiscale | 0.005 | 0.0475 | 0.0475 |  |  |
| 8734d80d40798f99 | null | median | mosum24 | 0.05 | 0.5305 | 0.4215 |  |  |
| 8734d80d40798f99 | null | median | mosum24 | 0.005 | 0.042 | 0.042 |  |  |
| 8734d80d40798f99 | null | median | mosum168 | 0.05 | 0.5285 | 0.424 |  |  |
| 8734d80d40798f99 | null | median | mosum168 | 0.005 | 0.0535 | 0.0515 |  |  |
| 8734d80d40798f99 | null | median | ph_running | 0.05 | 0.537 | 0.4375 |  |  |
| 8734d80d40798f99 | null | median | ph_running | 0.005 | 0.055 | 0.0545 |  |  |
| 8734d80d40798f99 | null | median | clipped_cusum | 0.05 | 0.499 | 0.404 |  |  |
| 8734d80d40798f99 | null | median | clipped_cusum | 0.005 | 0.0425 | 0.0425 |  |  |
| 8734d80d40798f99 | null | leave_one_out | cusum025 | 0.05 | 0.5025 | 0.406 |  |  |
| 8734d80d40798f99 | null | leave_one_out | cusum025 | 0.005 | 0.0445 | 0.0445 |  |  |
| 8734d80d40798f99 | null | leave_one_out | cusum050 | 0.05 | 0.5025 | 0.398 |  |  |
| 8734d80d40798f99 | null | leave_one_out | cusum050 | 0.005 | 0.0465 | 0.0455 |  |  |
| 8734d80d40798f99 | null | leave_one_out | ewma005 | 0.05 | 0.4935 | 0.398 |  |  |
| 8734d80d40798f99 | null | leave_one_out | ewma005 | 0.005 | 0.0605 | 0.059 |  |  |
| 8734d80d40798f99 | null | leave_one_out | ewma020 | 0.05 | 0.4935 | 0.3905 |  |  |
| 8734d80d40798f99 | null | leave_one_out | ewma020 | 0.005 | 0.0355 | 0.0355 |  |  |
| 8734d80d40798f99 | null | leave_one_out | mean24 | 0.05 | 0.516 | 0.4125 |  |  |
| 8734d80d40798f99 | null | leave_one_out | mean24 | 0.005 | 0.051 | 0.051 |  |  |
| 8734d80d40798f99 | null | leave_one_out | mean168 | 0.05 | 0.5415 | 0.4375 |  |  |
| 8734d80d40798f99 | null | leave_one_out | mean168 | 0.005 | 0.042 | 0.0415 |  |  |
| 8734d80d40798f99 | null | leave_one_out | mean672 | 0.05 | 0.485 | 0.417 |  |  |
| 8734d80d40798f99 | null | leave_one_out | mean672 | 0.005 | 0.0515 | 0.051 |  |  |
| 8734d80d40798f99 | null | leave_one_out | scan_multiscale | 0.05 | 0.5005 | 0.3955 |  |  |
| 8734d80d40798f99 | null | leave_one_out | scan_multiscale | 0.005 | 0.049 | 0.049 |  |  |
| 8734d80d40798f99 | null | leave_one_out | mosum24 | 0.05 | 0.5295 | 0.4205 |  |  |
| 8734d80d40798f99 | null | leave_one_out | mosum24 | 0.005 | 0.0465 | 0.046 |  |  |
| 8734d80d40798f99 | null | leave_one_out | mosum168 | 0.05 | 0.531 | 0.4225 |  |  |
| 8734d80d40798f99 | null | leave_one_out | mosum168 | 0.005 | 0.055 | 0.0535 |  |  |
| 8734d80d40798f99 | null | leave_one_out | ph_running | 0.05 | 0.5285 | 0.4315 |  |  |
| 8734d80d40798f99 | null | leave_one_out | ph_running | 0.005 | 0.0575 | 0.057 |  |  |
| 8734d80d40798f99 | null | leave_one_out | clipped_cusum | 0.05 | 0.503 | 0.407 |  |  |
| 8734d80d40798f99 | null | leave_one_out | clipped_cusum | 0.005 | 0.0475 | 0.0475 |  |  |
| 8734d80d40798f99 | null | pca_fixed | cusum025 | 0.05 | 0.4845 | 0.396 |  |  |
| 8734d80d40798f99 | null | pca_fixed | cusum025 | 0.005 | 0.038 | 0.0375 |  |  |
| 8734d80d40798f99 | null | pca_fixed | cusum050 | 0.05 | 0.4985 | 0.4 |  |  |
| 8734d80d40798f99 | null | pca_fixed | cusum050 | 0.005 | 0.047 | 0.046 |  |  |
| 8734d80d40798f99 | null | pca_fixed | ewma005 | 0.05 | 0.4715 | 0.387 |  |  |
| 8734d80d40798f99 | null | pca_fixed | ewma005 | 0.005 | 0.0565 | 0.0555 |  |  |
| 8734d80d40798f99 | null | pca_fixed | ewma020 | 0.05 | 0.472 | 0.3805 |  |  |
| 8734d80d40798f99 | null | pca_fixed | ewma020 | 0.005 | 0.0385 | 0.038 |  |  |
| 8734d80d40798f99 | null | pca_fixed | mean24 | 0.05 | 0.5065 | 0.404 |  |  |
| 8734d80d40798f99 | null | pca_fixed | mean24 | 0.005 | 0.048 | 0.0475 |  |  |
| 8734d80d40798f99 | null | pca_fixed | mean168 | 0.05 | 0.537 | 0.443 |  |  |
| 8734d80d40798f99 | null | pca_fixed | mean168 | 0.005 | 0.0425 | 0.0425 |  |  |
| 8734d80d40798f99 | null | pca_fixed | mean672 | 0.05 | 0.492 | 0.4365 |  |  |
| 8734d80d40798f99 | null | pca_fixed | mean672 | 0.005 | 0.0525 | 0.0525 |  |  |
| 8734d80d40798f99 | null | pca_fixed | scan_multiscale | 0.05 | 0.5045 | 0.4085 |  |  |
| 8734d80d40798f99 | null | pca_fixed | scan_multiscale | 0.005 | 0.05 | 0.0485 |  |  |
| 8734d80d40798f99 | null | pca_fixed | mosum24 | 0.05 | 0.5065 | 0.397 |  |  |
| 8734d80d40798f99 | null | pca_fixed | mosum24 | 0.005 | 0.0475 | 0.046 |  |  |
| 8734d80d40798f99 | null | pca_fixed | mosum168 | 0.05 | 0.539 | 0.424 |  |  |
| 8734d80d40798f99 | null | pca_fixed | mosum168 | 0.005 | 0.051 | 0.049 |  |  |
| 8734d80d40798f99 | null | pca_fixed | ph_running | 0.05 | 0.5305 | 0.443 |  |  |
| 8734d80d40798f99 | null | pca_fixed | ph_running | 0.005 | 0.057 | 0.056 |  |  |
| 8734d80d40798f99 | null | pca_fixed | clipped_cusum | 0.05 | 0.515 | 0.417 |  |  |
| 8734d80d40798f99 | null | pca_fixed | clipped_cusum | 0.005 | 0.0415 | 0.0405 |  |  |
| 8734d80d40798f99 | mass60 | raw | cusum025 | 0.05 | 0.235 | 0.9475 | 0.8858333333333333 | 213.0 |
| 8734d80d40798f99 | mass60 | raw | cusum025 | 0.005 | 0.055 | 0.84 | 0.7233333333333334 | 323.5 |
| 8734d80d40798f99 | mass60 | raw | cusum050 | 0.05 | 0.2575 | 0.6975 | 0.5279166666666666 | 233.0 |
| 8734d80d40798f99 | mass60 | raw | cusum050 | 0.005 | 0.0225 | 0.435 | 0.2925 | 286.5 |
| 8734d80d40798f99 | mass60 | raw | ewma005 | 0.05 | 0.28 | 0.4275 | 0.26708333333333334 | 231.0 |
| 8734d80d40798f99 | mass60 | raw | ewma005 | 0.005 | 0.025 | 0.0875 | 0.05333333333333334 | 249.0 |
| 8734d80d40798f99 | mass60 | raw | ewma020 | 0.05 | 0.2375 | 0.3275 | 0.15125 | 242.0 |
| 8734d80d40798f99 | mass60 | raw | ewma020 | 0.005 | 0.0375 | 0.0675 | 0.022916666666666665 | 239.0 |
| 8734d80d40798f99 | mass60 | raw | mean24 | 0.05 | 0.3025 | 0.34 | 0.18541666666666665 | 232.0 |
| 8734d80d40798f99 | mass60 | raw | mean24 | 0.005 | 0.0375 | 0.065 | 0.03875 | 209.0 |
| 8734d80d40798f99 | mass60 | raw | mean168 | 0.05 | 0.2425 | 0.9 | 0.8154166666666666 | 177.0 |
| 8734d80d40798f99 | mass60 | raw | mean168 | 0.005 | 0.06 | 0.5475 | 0.3841666666666667 | 247.0 |
| 8734d80d40798f99 | mass60 | raw | mean672 | 0.05 | 0.2575 | 0.9875 | 0.96375 | 491.0 |
| 8734d80d40798f99 | mass60 | raw | mean672 | 0.005 | 0.03 | 0.9025 | 0.8075 | 491.0 |
| 8734d80d40798f99 | mass60 | raw | scan_multiscale | 0.05 | 0.295 | 0.7275 | 0.58125 | 305.0 |
| 8734d80d40798f99 | mass60 | raw | scan_multiscale | 0.005 | 0.0275 | 0.34 | 0.21625 | 347.0 |
| 8734d80d40798f99 | mass60 | raw | mosum24 | 0.05 | 0.2375 | 0.1525 | 0.04375 | 201.0 |
| 8734d80d40798f99 | mass60 | raw | mosum24 | 0.005 | 0.06 | 0.0325 | 0.010416666666666664 | 203.0 |
| 8734d80d40798f99 | mass60 | raw | mosum168 | 0.05 | 0.245 | 0.5625 | 0.37916666666666665 | 155.0 |
| 8734d80d40798f99 | mass60 | raw | mosum168 | 0.005 | 0.0475 | 0.175 | 0.09541666666666666 | 159.0 |
| 8734d80d40798f99 | mass60 | raw | ph_running | 0.05 | 0.2275 | 0.835 | 0.695 | 241.5 |
| 8734d80d40798f99 | mass60 | raw | ph_running | 0.005 | 0.0175 | 0.515 | 0.36875 | 369.0 |
| 8734d80d40798f99 | mass60 | raw | clipped_cusum | 0.05 | 0.225 | 0.945 | 0.8883333333333333 | 205.5 |
| 8734d80d40798f99 | mass60 | raw | clipped_cusum | 0.005 | 0.055 | 0.8625 | 0.7479166666666667 | 310.0 |
| 8734d80d40798f99 | mass60 | median | cusum025 | 0.05 | 0.02 | 1 | 0.8979166666666667 | 166.0 |
| 8734d80d40798f99 | mass60 | median | cusum025 | 0.005 | 0 | 1 | 0.7491666666666668 | 239.0 |
| 8734d80d40798f99 | mass60 | median | cusum050 | 0.05 | 0.0375 | 0.965 | 0.4054166666666667 | 230.0 |
| 8734d80d40798f99 | mass60 | median | cusum050 | 0.005 | 0.0025 | 0.5775 | 0.13583333333333333 | 285.5 |
| 8734d80d40798f99 | mass60 | median | ewma005 | 0.05 | 0.04 | 1 | 0.6320833333333333 | 201.0 |
| 8734d80d40798f99 | mass60 | median | ewma005 | 0.005 | 0.0025 | 0.69 | 0.17875 | 280.0 |
| 8734d80d40798f99 | mass60 | median | ewma020 | 0.05 | 0.0525 | 0.7775 | 0.19291666666666665 | 242.0 |
| 8734d80d40798f99 | mass60 | median | ewma020 | 0.005 | 0.0075 | 0.115 | 0.019999999999999997 | 312.5 |
| 8734d80d40798f99 | mass60 | median | mean24 | 0.05 | 0.0425 | 0.9825 | 0.46583333333333327 | 215.5 |
| 8734d80d40798f99 | mass60 | median | mean24 | 0.005 | 0 | 0.4825 | 0.10125 | 284.0 |
| 8734d80d40798f99 | mass60 | median | mean168 | 0.05 | 0.015 | 1 | 0.9875 | 140.0 |
| 8734d80d40798f99 | mass60 | median | mean168 | 0.005 | 0 | 1 | 0.8570833333333334 | 193.0 |
| 8734d80d40798f99 | mass60 | median | mean672 | 0.05 | 0 | 1 | 0.9979166666666667 | 491.0 |
| 8734d80d40798f99 | mass60 | median | mean672 | 0.005 | 0 | 1 | 0.9708333333333334 | 491.0 |
| 8734d80d40798f99 | mass60 | median | scan_multiscale | 0.05 | 0.04 | 1 | 0.95875 | 188.0 |
| 8734d80d40798f99 | mass60 | median | scan_multiscale | 0.005 | 0 | 1 | 0.825 | 303.0 |
| 8734d80d40798f99 | mass60 | median | mosum24 | 0.05 | 0.1825 | 0.4575 | 0.06208333333333333 | 141.0 |
| 8734d80d40798f99 | mass60 | median | mosum24 | 0.005 | 0.015 | 0.05 | 0.005416666666666666 | 200.0 |
| 8734d80d40798f99 | mass60 | median | mosum168 | 0.05 | 0.1025 | 0.9975 | 0.55 | 157.0 |
| 8734d80d40798f99 | mass60 | median | mosum168 | 0.005 | 0.0075 | 0.845 | 0.22333333333333333 | 161.0 |
| 8734d80d40798f99 | mass60 | median | ph_running | 0.05 | 0.0025 | 1 | 0.8254166666666666 | 183.0 |
| 8734d80d40798f99 | mass60 | median | ph_running | 0.005 | 0 | 1 | 0.5725 | 292.5 |
| 8734d80d40798f99 | mass60 | median | clipped_cusum | 0.05 | 0.025 | 1 | 0.8970833333333335 | 162.0 |
| 8734d80d40798f99 | mass60 | median | clipped_cusum | 0.005 | 0 | 1 | 0.7379166666666666 | 234.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | cusum025 | 0.05 | 0.03 | 1 | 0.9125 | 157.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | cusum025 | 0.005 | 0 | 1 | 0.7641666666666665 | 231.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | cusum050 | 0.05 | 0.035 | 0.975 | 0.42791666666666667 | 222.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | cusum050 | 0.005 | 0 | 0.585 | 0.1425 | 278.5 |
| 8734d80d40798f99 | mass60 | leave_one_out | ewma005 | 0.05 | 0.0375 | 1 | 0.6683333333333334 | 194.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | ewma005 | 0.005 | 0 | 0.725 | 0.19958333333333333 | 271.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | ewma020 | 0.05 | 0.05 | 0.77 | 0.1991666666666667 | 244.5 |
| 8734d80d40798f99 | mass60 | leave_one_out | ewma020 | 0.005 | 0.0075 | 0.125 | 0.02125 | 315.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | mean24 | 0.05 | 0.035 | 0.9875 | 0.4958333333333333 | 215.5 |
| 8734d80d40798f99 | mass60 | leave_one_out | mean24 | 0.005 | 0 | 0.4825 | 0.10458333333333333 | 276.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | mean168 | 0.05 | 0.01 | 1 | 0.98875 | 138.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | mean168 | 0.005 | 0 | 1 | 0.8741666666666665 | 190.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | mean672 | 0.05 | 0 | 1 | 0.9979166666666667 | 491.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | mean672 | 0.005 | 0 | 1 | 0.9758333333333334 | 491.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | scan_multiscale | 0.05 | 0.03 | 1 | 0.9675 | 180.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | scan_multiscale | 0.005 | 0 | 1 | 0.8654166666666667 | 292.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | mosum24 | 0.05 | 0.185 | 0.43 | 0.05583333333333332 | 142.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | mosum24 | 0.005 | 0.02 | 0.0575 | 0.004999999999999999 | 68.5 |
| 8734d80d40798f99 | mass60 | leave_one_out | mosum168 | 0.05 | 0.095 | 0.9975 | 0.5554166666666667 | 156.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | mosum168 | 0.005 | 0.005 | 0.8575 | 0.22458333333333336 | 161.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | ph_running | 0.05 | 0.0025 | 1 | 0.82875 | 181.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | ph_running | 0.005 | 0 | 1 | 0.5675 | 289.5 |
| 8734d80d40798f99 | mass60 | leave_one_out | clipped_cusum | 0.05 | 0.03 | 1 | 0.91 | 152.0 |
| 8734d80d40798f99 | mass60 | leave_one_out | clipped_cusum | 0.005 | 0 | 1 | 0.7666666666666666 | 227.5 |
| 8734d80d40798f99 | mass60 | pca_fixed | cusum025 | 0.05 | 0.0325 | 1 | 0.9658333333333334 | 122.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | cusum025 | 0.005 | 0 | 1 | 0.9166666666666669 | 192.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | cusum050 | 0.05 | 0.04 | 0.9975 | 0.57875 | 201.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | cusum050 | 0.005 | 0.0025 | 0.84 | 0.2529166666666666 | 260.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | ewma005 | 0.05 | 0.0375 | 1 | 0.7891666666666667 | 176.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | ewma005 | 0.005 | 0 | 0.9175 | 0.30624999999999997 | 247.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | ewma020 | 0.05 | 0.0475 | 0.86 | 0.2520833333333333 | 247.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | ewma020 | 0.005 | 0.0075 | 0.17 | 0.03041666666666666 | 269.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | mean24 | 0.05 | 0.0425 | 0.995 | 0.6 | 190.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | mean24 | 0.005 | 0 | 0.6575 | 0.1625 | 254.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | mean168 | 0.05 | 0.015 | 1 | 0.9933333333333334 | 122.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | mean168 | 0.005 | 0 | 1 | 0.9595833333333335 | 161.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | mean672 | 0.05 | 0 | 1 | 0.9995833333333334 | 491.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | mean672 | 0.005 | 0 | 1 | 0.9945833333333333 | 491.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | scan_multiscale | 0.05 | 0.035 | 1 | 0.98375 | 150.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | scan_multiscale | 0.005 | 0 | 1 | 0.9558333333333334 | 238.5 |
| 8734d80d40798f99 | mass60 | pca_fixed | mosum24 | 0.05 | 0.175 | 0.475 | 0.06374999999999999 | 110.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | mosum24 | 0.005 | 0.0225 | 0.0775 | 0.007916666666666666 | 158.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | mosum168 | 0.05 | 0.1075 | 1 | 0.6829166666666666 | 155.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | mosum168 | 0.005 | 0.0075 | 0.98 | 0.3308333333333333 | 158.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | ph_running | 0.05 | 0 | 1 | 0.9054166666666668 | 160.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | ph_running | 0.005 | 0 | 1 | 0.7145833333333335 | 257.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | clipped_cusum | 0.05 | 0.0325 | 1 | 0.9654166666666667 | 120.0 |
| 8734d80d40798f99 | mass60 | pca_fixed | clipped_cusum | 0.005 | 0 | 1 | 0.91625 | 185.0 |
| 8734d80d40798f99 | mass100 | raw | cusum025 | 0.05 | 0 | 0.9825 | 0.9259999999999999 | 237.0 |
| 8734d80d40798f99 | mass100 | raw | cusum025 | 0.005 | 0 | 0.9025 | 0.7765000000000001 | 335.0 |
| 8734d80d40798f99 | mass100 | raw | cusum050 | 0.05 | 0 | 0.7675 | 0.57875 | 255.0 |
| 8734d80d40798f99 | mass100 | raw | cusum050 | 0.005 | 0 | 0.505 | 0.33625 | 341.0 |
| 8734d80d40798f99 | mass100 | raw | ewma005 | 0.05 | 0 | 0.5175 | 0.32549999999999996 | 260.0 |
| 8734d80d40798f99 | mass100 | raw | ewma005 | 0.005 | 0 | 0.1275 | 0.0635 | 234.0 |
| 8734d80d40798f99 | mass100 | raw | ewma020 | 0.05 | 0 | 0.45 | 0.18450000000000003 | 245.0 |
| 8734d80d40798f99 | mass100 | raw | ewma020 | 0.005 | 0 | 0.06 | 0.022249999999999995 | 178.0 |
| 8734d80d40798f99 | mass100 | raw | mean24 | 0.05 | 0 | 0.4175 | 0.24575 | 265.0 |
| 8734d80d40798f99 | mass100 | raw | mean24 | 0.005 | 0 | 0.095 | 0.045250000000000005 | 183.0 |
| 8734d80d40798f99 | mass100 | raw | mean168 | 0.05 | 0 | 0.955 | 0.8515 | 198.0 |
| 8734d80d40798f99 | mass100 | raw | mean168 | 0.005 | 0 | 0.635 | 0.42674999999999996 | 274.0 |
| 8734d80d40798f99 | mass100 | raw | mean672 | 0.05 | 0 | 1 | 0.9890000000000001 | 491.0 |
| 8734d80d40798f99 | mass100 | raw | mean672 | 0.005 | 0 | 0.9475 | 0.8504999999999999 | 491.0 |
| 8734d80d40798f99 | mass100 | raw | scan_multiscale | 0.05 | 0 | 0.8275 | 0.63825 | 323.0 |
| 8734d80d40798f99 | mass100 | raw | scan_multiscale | 0.005 | 0 | 0.39 | 0.2525 | 397.5 |
| 8734d80d40798f99 | mass100 | raw | mosum24 | 0.05 | 0 | 0.1825 | 0.07775 | 176.0 |
| 8734d80d40798f99 | mass100 | raw | mosum24 | 0.005 | 0 | 0.04 | 0.013999999999999999 | 146.0 |
| 8734d80d40798f99 | mass100 | raw | mosum168 | 0.05 | 0 | 0.6025 | 0.3845 | 156.5 |
| 8734d80d40798f99 | mass100 | raw | mosum168 | 0.005 | 0 | 0.215 | 0.1185 | 163.0 |
| 8734d80d40798f99 | mass100 | raw | ph_running | 0.05 | 0 | 0.865 | 0.7325 | 262.0 |
| 8734d80d40798f99 | mass100 | raw | ph_running | 0.005 | 0 | 0.59 | 0.40299999999999997 | 381.0 |
| 8734d80d40798f99 | mass100 | raw | clipped_cusum | 0.05 | 0 | 0.9825 | 0.93025 | 233.0 |
| 8734d80d40798f99 | mass100 | raw | clipped_cusum | 0.005 | 0 | 0.9175 | 0.8027500000000001 | 330.0 |
| 8734d80d40798f99 | mass100 | median | cusum025 | 0.05 | 0 | 0.375 | 0.0365 | 295.5 |
| 8734d80d40798f99 | mass100 | median | cusum025 | 0.005 | 0 | 0.05 | 0.004 | 169.0 |
| 8734d80d40798f99 | mass100 | median | cusum050 | 0.05 | 0 | 0.38 | 0.038 | 286.5 |
| 8734d80d40798f99 | mass100 | median | cusum050 | 0.005 | 0 | 0.055 | 0.00375 | 369.0 |
| 8734d80d40798f99 | mass100 | median | ewma005 | 0.05 | 0 | 0.3725 | 0.033 | 286.5 |
| 8734d80d40798f99 | mass100 | median | ewma005 | 0.005 | 0 | 0.055 | 0.00425 | 369.0 |
| 8734d80d40798f99 | mass100 | median | ewma020 | 0.05 | 0 | 0.4325 | 0.037250000000000005 | 287.0 |
| 8734d80d40798f99 | mass100 | median | ewma020 | 0.005 | 0 | 0.0525 | 0.00425 | 355.0 |
| 8734d80d40798f99 | mass100 | median | mean24 | 0.05 | 0 | 0.38 | 0.035 | 285.5 |
| 8734d80d40798f99 | mass100 | median | mean24 | 0.005 | 0 | 0.06 | 0.0045000000000000005 | 362.5 |
| 8734d80d40798f99 | mass100 | median | mean168 | 0.05 | 0 | 0.41 | 0.044500000000000005 | 248.0 |
| 8734d80d40798f99 | mass100 | median | mean168 | 0.005 | 0 | 0.05 | 0.0045000000000000005 | 162.5 |
| 8734d80d40798f99 | mass100 | median | mean672 | 0.05 | 0 | 0.3725 | 0.04324999999999999 | 491.0 |
| 8734d80d40798f99 | mass100 | median | mean672 | 0.005 | 0 | 0.0375 | 0.00375 | 491.0 |
| 8734d80d40798f99 | mass100 | median | scan_multiscale | 0.05 | 0 | 0.36 | 0.034 | 287.0 |
| 8734d80d40798f99 | mass100 | median | scan_multiscale | 0.005 | 0 | 0.055 | 0.0045000000000000005 | 247.5 |
| 8734d80d40798f99 | mass100 | median | mosum24 | 0.05 | 0 | 0.4 | 0.037750000000000006 | 283.0 |
| 8734d80d40798f99 | mass100 | median | mosum24 | 0.005 | 0 | 0.055 | 0.004 | 291.5 |
| 8734d80d40798f99 | mass100 | median | mosum168 | 0.05 | 0 | 0.3775 | 0.0455 | 335.5 |
| 8734d80d40798f99 | mass100 | median | mosum168 | 0.005 | 0 | 0.0425 | 0.00425 | 359.0 |
| 8734d80d40798f99 | mass100 | median | ph_running | 0.05 | 0 | 0.415 | 0.05025 | 319.0 |
| 8734d80d40798f99 | mass100 | median | ph_running | 0.005 | 0 | 0.04 | 0.004 | 380.5 |
| 8734d80d40798f99 | mass100 | median | clipped_cusum | 0.05 | 0 | 0.385 | 0.035 | 299.5 |
| 8734d80d40798f99 | mass100 | median | clipped_cusum | 0.005 | 0 | 0.0475 | 0.0037500000000000007 | 160.0 |
| 8734d80d40798f99 | mass100 | leave_one_out | cusum025 | 0.05 | 0 | 0.385 | 0.037000000000000005 | 298.0 |
| 8734d80d40798f99 | mass100 | leave_one_out | cusum025 | 0.005 | 0 | 0.05 | 0.004 | 148.5 |
| 8734d80d40798f99 | mass100 | leave_one_out | cusum050 | 0.05 | 0 | 0.3775 | 0.0355 | 286.5 |
| 8734d80d40798f99 | mass100 | leave_one_out | cusum050 | 0.005 | 0 | 0.0525 | 0.00375 | 369.0 |
| 8734d80d40798f99 | mass100 | leave_one_out | ewma005 | 0.05 | 0 | 0.3725 | 0.034 | 256.0 |
| 8734d80d40798f99 | mass100 | leave_one_out | ewma005 | 0.005 | 0 | 0.065 | 0.005 | 338.5 |
| 8734d80d40798f99 | mass100 | leave_one_out | ewma020 | 0.05 | 0 | 0.42 | 0.03675 | 315.0 |
| 8734d80d40798f99 | mass100 | leave_one_out | ewma020 | 0.005 | 0 | 0.0525 | 0.00425 | 269.0 |
| 8734d80d40798f99 | mass100 | leave_one_out | mean24 | 0.05 | 0 | 0.395 | 0.03675 | 286.0 |
| 8734d80d40798f99 | mass100 | leave_one_out | mean24 | 0.005 | 0 | 0.06 | 0.00425 | 406.0 |
| 8734d80d40798f99 | mass100 | leave_one_out | mean168 | 0.05 | 0 | 0.3925 | 0.04300000000000001 | 249.0 |
| 8734d80d40798f99 | mass100 | leave_one_out | mean168 | 0.005 | 0 | 0.0575 | 0.0055000000000000005 | 180.5 |
| 8734d80d40798f99 | mass100 | leave_one_out | mean672 | 0.05 | 0 | 0.395 | 0.04675 | 491.0 |
| 8734d80d40798f99 | mass100 | leave_one_out | mean672 | 0.005 | 0 | 0.035 | 0.00375 | 491.0 |
| 8734d80d40798f99 | mass100 | leave_one_out | scan_multiscale | 0.05 | 0 | 0.375 | 0.036 | 296.5 |
| 8734d80d40798f99 | mass100 | leave_one_out | scan_multiscale | 0.005 | 0 | 0.055 | 0.004 | 247.5 |
| 8734d80d40798f99 | mass100 | leave_one_out | mosum24 | 0.05 | 0 | 0.4125 | 0.04 | 295.5 |
| 8734d80d40798f99 | mass100 | leave_one_out | mosum24 | 0.005 | 0 | 0.045 | 0.0032500000000000003 | 322.0 |
| 8734d80d40798f99 | mass100 | leave_one_out | mosum168 | 0.05 | 0 | 0.37 | 0.044250000000000005 | 320.0 |
| 8734d80d40798f99 | mass100 | leave_one_out | mosum168 | 0.005 | 0 | 0.04 | 0.004 | 365.5 |
| 8734d80d40798f99 | mass100 | leave_one_out | ph_running | 0.05 | 0 | 0.415 | 0.05025 | 312.0 |
| 8734d80d40798f99 | mass100 | leave_one_out | ph_running | 0.005 | 0 | 0.04 | 0.004 | 349.5 |
| 8734d80d40798f99 | mass100 | leave_one_out | clipped_cusum | 0.05 | 0 | 0.3825 | 0.03625 | 300.0 |
| 8734d80d40798f99 | mass100 | leave_one_out | clipped_cusum | 0.005 | 0 | 0.0525 | 0.00375 | 121.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | cusum025 | 0.05 | 0 | 0.3925 | 0.036750000000000005 | 259.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | cusum025 | 0.005 | 0 | 0.05 | 0.004 | 179.5 |
| 8734d80d40798f99 | mass100 | pca_fixed | cusum050 | 0.05 | 0 | 0.405 | 0.039749999999999994 | 268.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | cusum050 | 0.005 | 0 | 0.065 | 0.004 | 304.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | ewma005 | 0.05 | 0 | 0.375 | 0.037000000000000005 | 244.5 |
| 8734d80d40798f99 | mass100 | pca_fixed | ewma005 | 0.005 | 0 | 0.065 | 0.00525 | 369.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | ewma020 | 0.05 | 0 | 0.4125 | 0.035750000000000004 | 281.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | ewma020 | 0.005 | 0 | 0.055 | 0.0045000000000000005 | 275.5 |
| 8734d80d40798f99 | mass100 | pca_fixed | mean24 | 0.05 | 0 | 0.4 | 0.036750000000000005 | 285.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | mean24 | 0.005 | 0 | 0.0525 | 0.0035000000000000005 | 397.5 |
| 8734d80d40798f99 | mass100 | pca_fixed | mean168 | 0.05 | 0 | 0.41 | 0.044250000000000005 | 262.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | mean168 | 0.005 | 0 | 0.05 | 0.0045000000000000005 | 162.5 |
| 8734d80d40798f99 | mass100 | pca_fixed | mean672 | 0.05 | 0 | 0.405 | 0.04524999999999999 | 491.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | mean672 | 0.005 | 0 | 0.04 | 0.004 | 496.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | scan_multiscale | 0.05 | 0 | 0.39 | 0.0345 | 291.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | scan_multiscale | 0.005 | 0 | 0.0625 | 0.00425 | 324.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | mosum24 | 0.05 | 0 | 0.385 | 0.03725 | 299.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | mosum24 | 0.005 | 0 | 0.06 | 0.004750000000000001 | 308.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | mosum168 | 0.05 | 0 | 0.3975 | 0.047 | 341.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | mosum168 | 0.005 | 0 | 0.0375 | 0.00375 | 373.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | ph_running | 0.05 | 0 | 0.4325 | 0.050499999999999996 | 336.5 |
| 8734d80d40798f99 | mass100 | pca_fixed | ph_running | 0.005 | 0 | 0.0525 | 0.00525 | 367.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | clipped_cusum | 0.05 | 0 | 0.4225 | 0.0405 | 298.0 |
| 8734d80d40798f99 | mass100 | pca_fixed | clipped_cusum | 0.005 | 0 | 0.0575 | 0.00425 | 173.0 |
| d8e77e7286619d40 | common_event | raw | cusum025 | 0.05 | 0 | 1 | 0.98875 | 22.0 |
| d8e77e7286619d40 | common_event | raw | cusum025 | 0.005 | 0 | 1 | 0.9995 | 32.0 |
| d8e77e7286619d40 | common_event | raw | cusum050 | 0.05 | 0 | 1 | 0.98625 | 21.0 |
| d8e77e7286619d40 | common_event | raw | cusum050 | 0.005 | 0 | 1 | 0.9940000000000001 | 30.0 |
| d8e77e7286619d40 | common_event | raw | ewma005 | 0.05 | 0 | 1 | 0.9865 | 22.0 |
| d8e77e7286619d40 | common_event | raw | ewma005 | 0.005 | 0 | 1 | 0.9615 | 31.0 |
| d8e77e7286619d40 | common_event | raw | ewma020 | 0.05 | 0 | 1 | 0.5732499999999999 | 33.0 |
| d8e77e7286619d40 | common_event | raw | ewma020 | 0.005 | 0 | 0.8325 | 0.16725 | 40.0 |
| d8e77e7286619d40 | common_event | raw | mean24 | 0.05 | 0 | 1 | 0.9835 | 20.0 |
| d8e77e7286619d40 | common_event | raw | mean24 | 0.005 | 0 | 1 | 0.8860000000000001 | 25.5 |
| d8e77e7286619d40 | common_event | raw | mean168 | 0.05 | 0 | 1 | 0.9952500000000001 | 43.0 |
| d8e77e7286619d40 | common_event | raw | mean168 | 0.005 | 0 | 1 | 0.9742500000000001 | 55.0 |
| d8e77e7286619d40 | common_event | raw | mean672 | 0.05 | 0 | 1 | 0.71175 | 491.0 |
| d8e77e7286619d40 | common_event | raw | mean672 | 0.005 | 0 | 0.9875 | 0.32774999999999993 | 491.0 |
| d8e77e7286619d40 | common_event | raw | scan_multiscale | 0.05 | 0 | 1 | 0.988 | 21.0 |
| d8e77e7286619d40 | common_event | raw | scan_multiscale | 0.005 | 0 | 1 | 0.9982499999999999 | 29.0 |
| d8e77e7286619d40 | common_event | raw | mosum24 | 0.05 | 0 | 1 | 0.5215 | 20.0 |
| d8e77e7286619d40 | common_event | raw | mosum24 | 0.005 | 0 | 0.9425 | 0.2325 | 21.0 |
| d8e77e7286619d40 | common_event | raw | mosum168 | 0.05 | 0 | 1 | 0.8582500000000001 | 155.0 |
| d8e77e7286619d40 | common_event | raw | mosum168 | 0.005 | 0 | 0.9975 | 0.61275 | 155.0 |
| d8e77e7286619d40 | common_event | raw | ph_running | 0.05 | 0 | 1 | 0.9902500000000001 | 41.0 |
| d8e77e7286619d40 | common_event | raw | ph_running | 0.005 | 0 | 1 | 0.6992500000000001 | 59.0 |
| d8e77e7286619d40 | common_event | raw | clipped_cusum | 0.05 | 0 | 1 | 0.9882500000000001 | 22.0 |
| d8e77e7286619d40 | common_event | raw | clipped_cusum | 0.005 | 0 | 1 | 0.99875 | 31.0 |
| d8e77e7286619d40 | common_event | median | cusum025 | 0.05 | 0 | 0.4125 | 0.03875 | 303.0 |
| d8e77e7286619d40 | common_event | median | cusum025 | 0.005 | 0 | 0.0575 | 0.00525 | 227.0 |
| d8e77e7286619d40 | common_event | median | cusum050 | 0.05 | 0 | 0.4075 | 0.042249999999999996 | 289.0 |
| d8e77e7286619d40 | common_event | median | cusum050 | 0.005 | 0 | 0.045 | 0.0045000000000000005 | 337.0 |
| d8e77e7286619d40 | common_event | median | ewma005 | 0.05 | 0 | 0.4125 | 0.04125 | 268.0 |
| d8e77e7286619d40 | common_event | median | ewma005 | 0.005 | 0 | 0.06 | 0.00475 | 331.0 |
| d8e77e7286619d40 | common_event | median | ewma020 | 0.05 | 0 | 0.4 | 0.0395 | 278.0 |
| d8e77e7286619d40 | common_event | median | ewma020 | 0.005 | 0 | 0.05 | 0.004750000000000001 | 325.0 |
| d8e77e7286619d40 | common_event | median | mean24 | 0.05 | 0 | 0.395 | 0.037500000000000006 | 312.0 |
| d8e77e7286619d40 | common_event | median | mean24 | 0.005 | 0 | 0.055 | 0.0055000000000000005 | 253.0 |
| d8e77e7286619d40 | common_event | median | mean168 | 0.05 | 0 | 0.4025 | 0.044 | 264.0 |
| d8e77e7286619d40 | common_event | median | mean168 | 0.005 | 0 | 0.05 | 0.00475 | 327.0 |
| d8e77e7286619d40 | common_event | median | mean672 | 0.05 | 0 | 0.425 | 0.05 | 491.0 |
| d8e77e7286619d40 | common_event | median | mean672 | 0.005 | 0 | 0.045 | 0.0045000000000000005 | 491.0 |
| d8e77e7286619d40 | common_event | median | scan_multiscale | 0.05 | 0 | 0.42 | 0.04075 | 319.0 |
| d8e77e7286619d40 | common_event | median | scan_multiscale | 0.005 | 0 | 0.0475 | 0.00475 | 167.0 |
| d8e77e7286619d40 | common_event | median | mosum24 | 0.05 | 0 | 0.3975 | 0.0395 | 260.0 |
| d8e77e7286619d40 | common_event | median | mosum24 | 0.005 | 0 | 0.0475 | 0.004 | 232.0 |
| d8e77e7286619d40 | common_event | median | mosum168 | 0.05 | 0 | 0.41 | 0.051500000000000004 | 360.5 |
| d8e77e7286619d40 | common_event | median | mosum168 | 0.005 | 0 | 0.0725 | 0.007250000000000001 | 369.0 |
| d8e77e7286619d40 | common_event | median | ph_running | 0.05 | 0 | 0.395 | 0.0475 | 316.0 |
| d8e77e7286619d40 | common_event | median | ph_running | 0.005 | 0 | 0.05 | 0.005 | 367.0 |
| d8e77e7286619d40 | common_event | median | clipped_cusum | 0.05 | 0 | 0.42 | 0.04075 | 303.0 |
| d8e77e7286619d40 | common_event | median | clipped_cusum | 0.005 | 0 | 0.055 | 0.004750000000000001 | 309.0 |
| d8e77e7286619d40 | common_event | leave_one_out | cusum025 | 0.05 | 0 | 0.41 | 0.03925 | 285.0 |
| d8e77e7286619d40 | common_event | leave_one_out | cusum025 | 0.005 | 0 | 0.055 | 0.004750000000000001 | 162.0 |
| d8e77e7286619d40 | common_event | leave_one_out | cusum050 | 0.05 | 0 | 0.415 | 0.04200000000000001 | 300.0 |
| d8e77e7286619d40 | common_event | leave_one_out | cusum050 | 0.005 | 0 | 0.0575 | 0.00525 | 294.0 |
| d8e77e7286619d40 | common_event | leave_one_out | ewma005 | 0.05 | 0 | 0.395 | 0.0385 | 283.0 |
| d8e77e7286619d40 | common_event | leave_one_out | ewma005 | 0.005 | 0 | 0.055 | 0.00425 | 294.0 |
| d8e77e7286619d40 | common_event | leave_one_out | ewma020 | 0.05 | 0 | 0.4125 | 0.043 | 278.0 |
| d8e77e7286619d40 | common_event | leave_one_out | ewma020 | 0.005 | 0 | 0.045 | 0.0045000000000000005 | 261.5 |
| d8e77e7286619d40 | common_event | leave_one_out | mean24 | 0.05 | 0 | 0.4125 | 0.0405 | 314.5 |
| d8e77e7286619d40 | common_event | leave_one_out | mean24 | 0.005 | 0 | 0.055 | 0.00525 | 187.0 |
| d8e77e7286619d40 | common_event | leave_one_out | mean168 | 0.05 | 0 | 0.4025 | 0.04475 | 249.0 |
| d8e77e7286619d40 | common_event | leave_one_out | mean168 | 0.005 | 0 | 0.05 | 0.00475 | 325.0 |
| d8e77e7286619d40 | common_event | leave_one_out | mean672 | 0.05 | 0 | 0.43 | 0.049249999999999995 | 491.0 |
| d8e77e7286619d40 | common_event | leave_one_out | mean672 | 0.005 | 0 | 0.0425 | 0.00425 | 491.0 |
| d8e77e7286619d40 | common_event | leave_one_out | scan_multiscale | 0.05 | 0 | 0.405 | 0.0385 | 327.5 |
| d8e77e7286619d40 | common_event | leave_one_out | scan_multiscale | 0.005 | 0 | 0.0525 | 0.005 | 177.5 |
| d8e77e7286619d40 | common_event | leave_one_out | mosum24 | 0.05 | 0 | 0.3825 | 0.0395 | 265.0 |
| d8e77e7286619d40 | common_event | leave_one_out | mosum24 | 0.005 | 0 | 0.04 | 0.0032500000000000007 | 160.0 |
| d8e77e7286619d40 | common_event | leave_one_out | mosum168 | 0.05 | 0 | 0.41 | 0.050499999999999996 | 352.5 |
| d8e77e7286619d40 | common_event | leave_one_out | mosum168 | 0.005 | 0 | 0.065 | 0.0065000000000000014 | 361.5 |
| d8e77e7286619d40 | common_event | leave_one_out | ph_running | 0.05 | 0 | 0.3825 | 0.04724999999999999 | 316.0 |
| d8e77e7286619d40 | common_event | leave_one_out | ph_running | 0.005 | 0 | 0.04 | 0.004 | 348.5 |
| d8e77e7286619d40 | common_event | leave_one_out | clipped_cusum | 0.05 | 0 | 0.4225 | 0.040999999999999995 | 303.5 |
| d8e77e7286619d40 | common_event | leave_one_out | clipped_cusum | 0.005 | 0 | 0.05 | 0.00425 | 162.0 |
| d8e77e7286619d40 | common_event | pca_fixed | cusum025 | 0.05 | 0 | 1 | 0.922 | 22.0 |
| d8e77e7286619d40 | common_event | pca_fixed | cusum025 | 0.005 | 0 | 1 | 0.9 | 31.0 |
| d8e77e7286619d40 | common_event | pca_fixed | cusum050 | 0.05 | 0 | 1 | 0.88625 | 20.0 |
| d8e77e7286619d40 | common_event | pca_fixed | cusum050 | 0.005 | 0 | 1 | 0.8539999999999999 | 28.0 |
| d8e77e7286619d40 | common_event | pca_fixed | ewma005 | 0.05 | 0 | 1 | 0.8965000000000001 | 21.0 |
| d8e77e7286619d40 | common_event | pca_fixed | ewma005 | 0.005 | 0 | 1 | 0.8247500000000001 | 28.0 |
| d8e77e7286619d40 | common_event | pca_fixed | ewma020 | 0.05 | 0 | 1 | 0.5595 | 28.0 |
| d8e77e7286619d40 | common_event | pca_fixed | ewma020 | 0.005 | 0 | 0.95 | 0.22575000000000003 | 35.0 |
| d8e77e7286619d40 | common_event | pca_fixed | mean24 | 0.05 | 0 | 1 | 0.8759999999999999 | 20.0 |
| d8e77e7286619d40 | common_event | pca_fixed | mean24 | 0.005 | 0 | 1 | 0.7545000000000001 | 23.0 |
| d8e77e7286619d40 | common_event | pca_fixed | mean168 | 0.05 | 0 | 1 | 0.919 | 42.0 |
| d8e77e7286619d40 | common_event | pca_fixed | mean168 | 0.005 | 0 | 1 | 0.8490000000000001 | 54.0 |
| d8e77e7286619d40 | common_event | pca_fixed | mean672 | 0.05 | 0 | 1 | 0.6627500000000001 | 491.0 |
| d8e77e7286619d40 | common_event | pca_fixed | mean672 | 0.005 | 0 | 0.9875 | 0.33875 | 491.0 |
| d8e77e7286619d40 | common_event | pca_fixed | scan_multiscale | 0.05 | 0 | 1 | 0.91525 | 20.0 |
| d8e77e7286619d40 | common_event | pca_fixed | scan_multiscale | 0.005 | 0 | 1 | 0.88775 | 26.0 |
| d8e77e7286619d40 | common_event | pca_fixed | mosum24 | 0.05 | 0 | 1 | 0.49450000000000005 | 20.0 |
| d8e77e7286619d40 | common_event | pca_fixed | mosum24 | 0.005 | 0 | 0.9675 | 0.2615 | 21.0 |
| d8e77e7286619d40 | common_event | pca_fixed | mosum168 | 0.05 | 0 | 1 | 0.7567499999999999 | 155.0 |
| d8e77e7286619d40 | common_event | pca_fixed | mosum168 | 0.005 | 0 | 1 | 0.5525 | 155.0 |
| d8e77e7286619d40 | common_event | pca_fixed | ph_running | 0.05 | 0 | 1 | 0.8732500000000002 | 40.0 |
| d8e77e7286619d40 | common_event | pca_fixed | ph_running | 0.005 | 0 | 1 | 0.58675 | 56.0 |
| d8e77e7286619d40 | common_event | pca_fixed | clipped_cusum | 0.05 | 0 | 1 | 0.9245 | 21.0 |
| d8e77e7286619d40 | common_event | pca_fixed | clipped_cusum | 0.005 | 0 | 1 | 0.9057499999999998 | 30.0 |
| d8e77e7286619d40 | null | raw | cusum025 | 0.05 | 0.518 | 0.4085 |  |  |
| d8e77e7286619d40 | null | raw | cusum025 | 0.005 | 0.0635 | 0.0625 |  |  |
| d8e77e7286619d40 | null | raw | cusum050 | 0.05 | 0.542 | 0.4225 |  |  |
| d8e77e7286619d40 | null | raw | cusum050 | 0.005 | 0.0535 | 0.0525 |  |  |
| d8e77e7286619d40 | null | raw | ewma005 | 0.05 | 0.536 | 0.4295 |  |  |
| d8e77e7286619d40 | null | raw | ewma005 | 0.005 | 0.0615 | 0.0605 |  |  |
| d8e77e7286619d40 | null | raw | ewma020 | 0.05 | 0.5515 | 0.4405 |  |  |
| d8e77e7286619d40 | null | raw | ewma020 | 0.005 | 0.056 | 0.0545 |  |  |
| d8e77e7286619d40 | null | raw | mean24 | 0.05 | 0.5265 | 0.411 |  |  |
| d8e77e7286619d40 | null | raw | mean24 | 0.005 | 0.05 | 0.049 |  |  |
| d8e77e7286619d40 | null | raw | mean168 | 0.05 | 0.5065 | 0.407 |  |  |
| d8e77e7286619d40 | null | raw | mean168 | 0.005 | 0.052 | 0.0505 |  |  |
| d8e77e7286619d40 | null | raw | mean672 | 0.05 | 0.5055 | 0.4025 |  |  |
| d8e77e7286619d40 | null | raw | mean672 | 0.005 | 0.0435 | 0.0435 |  |  |
| d8e77e7286619d40 | null | raw | scan_multiscale | 0.05 | 0.5215 | 0.4105 |  |  |
| d8e77e7286619d40 | null | raw | scan_multiscale | 0.005 | 0.0585 | 0.0575 |  |  |
| d8e77e7286619d40 | null | raw | mosum24 | 0.05 | 0.485 | 0.3935 |  |  |
| d8e77e7286619d40 | null | raw | mosum24 | 0.005 | 0.0505 | 0.048 |  |  |
| d8e77e7286619d40 | null | raw | mosum168 | 0.05 | 0.4885 | 0.3925 |  |  |
| d8e77e7286619d40 | null | raw | mosum168 | 0.005 | 0.0515 | 0.0515 |  |  |
| d8e77e7286619d40 | null | raw | ph_running | 0.05 | 0.501 | 0.408 |  |  |
| d8e77e7286619d40 | null | raw | ph_running | 0.005 | 0.0435 | 0.043 |  |  |
| d8e77e7286619d40 | null | raw | clipped_cusum | 0.05 | 0.5225 | 0.4075 |  |  |
| d8e77e7286619d40 | null | raw | clipped_cusum | 0.005 | 0.0625 | 0.062 |  |  |
| d8e77e7286619d40 | null | median | cusum025 | 0.05 | 0.529 | 0.427 |  |  |
| d8e77e7286619d40 | null | median | cusum025 | 0.005 | 0.0555 | 0.055 |  |  |
| d8e77e7286619d40 | null | median | cusum050 | 0.05 | 0.5345 | 0.427 |  |  |
| d8e77e7286619d40 | null | median | cusum050 | 0.005 | 0.0515 | 0.05 |  |  |
| d8e77e7286619d40 | null | median | ewma005 | 0.05 | 0.5355 | 0.4255 |  |  |
| d8e77e7286619d40 | null | median | ewma005 | 0.005 | 0.0585 | 0.0585 |  |  |
| d8e77e7286619d40 | null | median | ewma020 | 0.05 | 0.5225 | 0.427 |  |  |
| d8e77e7286619d40 | null | median | ewma020 | 0.005 | 0.064 | 0.0625 |  |  |
| d8e77e7286619d40 | null | median | mean24 | 0.05 | 0.507 | 0.4 |  |  |
| d8e77e7286619d40 | null | median | mean24 | 0.005 | 0.054 | 0.054 |  |  |
| d8e77e7286619d40 | null | median | mean168 | 0.05 | 0.5105 | 0.414 |  |  |
| d8e77e7286619d40 | null | median | mean168 | 0.005 | 0.064 | 0.063 |  |  |
| d8e77e7286619d40 | null | median | mean672 | 0.05 | 0.515 | 0.432 |  |  |
| d8e77e7286619d40 | null | median | mean672 | 0.005 | 0.047 | 0.0465 |  |  |
| d8e77e7286619d40 | null | median | scan_multiscale | 0.05 | 0.5205 | 0.4055 |  |  |
| d8e77e7286619d40 | null | median | scan_multiscale | 0.005 | 0.058 | 0.0575 |  |  |
| d8e77e7286619d40 | null | median | mosum24 | 0.05 | 0.4935 | 0.391 |  |  |
| d8e77e7286619d40 | null | median | mosum24 | 0.005 | 0.056 | 0.054 |  |  |
| d8e77e7286619d40 | null | median | mosum168 | 0.05 | 0.4965 | 0.3855 |  |  |
| d8e77e7286619d40 | null | median | mosum168 | 0.005 | 0.055 | 0.0545 |  |  |
| d8e77e7286619d40 | null | median | ph_running | 0.05 | 0.488 | 0.4 |  |  |
| d8e77e7286619d40 | null | median | ph_running | 0.005 | 0.0495 | 0.049 |  |  |
| d8e77e7286619d40 | null | median | clipped_cusum | 0.05 | 0.5155 | 0.4195 |  |  |
| d8e77e7286619d40 | null | median | clipped_cusum | 0.005 | 0.056 | 0.055 |  |  |
| d8e77e7286619d40 | null | leave_one_out | cusum025 | 0.05 | 0.52 | 0.416 |  |  |
| d8e77e7286619d40 | null | leave_one_out | cusum025 | 0.005 | 0.058 | 0.057 |  |  |
| d8e77e7286619d40 | null | leave_one_out | cusum050 | 0.05 | 0.544 | 0.4335 |  |  |
| d8e77e7286619d40 | null | leave_one_out | cusum050 | 0.005 | 0.0485 | 0.0475 |  |  |
| d8e77e7286619d40 | null | leave_one_out | ewma005 | 0.05 | 0.541 | 0.431 |  |  |
| d8e77e7286619d40 | null | leave_one_out | ewma005 | 0.005 | 0.058 | 0.057 |  |  |
| d8e77e7286619d40 | null | leave_one_out | ewma020 | 0.05 | 0.539 | 0.4375 |  |  |
| d8e77e7286619d40 | null | leave_one_out | ewma020 | 0.005 | 0.0615 | 0.0605 |  |  |
| d8e77e7286619d40 | null | leave_one_out | mean24 | 0.05 | 0.51 | 0.4035 |  |  |
| d8e77e7286619d40 | null | leave_one_out | mean24 | 0.005 | 0.055 | 0.0545 |  |  |
| d8e77e7286619d40 | null | leave_one_out | mean168 | 0.05 | 0.5035 | 0.412 |  |  |
| d8e77e7286619d40 | null | leave_one_out | mean168 | 0.005 | 0.065 | 0.0625 |  |  |
| d8e77e7286619d40 | null | leave_one_out | mean672 | 0.05 | 0.5075 | 0.425 |  |  |
| d8e77e7286619d40 | null | leave_one_out | mean672 | 0.005 | 0.0505 | 0.0495 |  |  |
| d8e77e7286619d40 | null | leave_one_out | scan_multiscale | 0.05 | 0.496 | 0.3965 |  |  |
| d8e77e7286619d40 | null | leave_one_out | scan_multiscale | 0.005 | 0.056 | 0.056 |  |  |
| d8e77e7286619d40 | null | leave_one_out | mosum24 | 0.05 | 0.4915 | 0.3925 |  |  |
| d8e77e7286619d40 | null | leave_one_out | mosum24 | 0.005 | 0.056 | 0.0545 |  |  |
| d8e77e7286619d40 | null | leave_one_out | mosum168 | 0.05 | 0.5045 | 0.396 |  |  |
| d8e77e7286619d40 | null | leave_one_out | mosum168 | 0.005 | 0.057 | 0.056 |  |  |
| d8e77e7286619d40 | null | leave_one_out | ph_running | 0.05 | 0.4805 | 0.3945 |  |  |
| d8e77e7286619d40 | null | leave_one_out | ph_running | 0.005 | 0.049 | 0.048 |  |  |
| d8e77e7286619d40 | null | leave_one_out | clipped_cusum | 0.05 | 0.5065 | 0.4105 |  |  |
| d8e77e7286619d40 | null | leave_one_out | clipped_cusum | 0.005 | 0.057 | 0.0565 |  |  |
| d8e77e7286619d40 | null | pca_fixed | cusum025 | 0.05 | 0.5135 | 0.408 |  |  |
| d8e77e7286619d40 | null | pca_fixed | cusum025 | 0.005 | 0.0605 | 0.0605 |  |  |
| d8e77e7286619d40 | null | pca_fixed | cusum050 | 0.05 | 0.5585 | 0.442 |  |  |
| d8e77e7286619d40 | null | pca_fixed | cusum050 | 0.005 | 0.0585 | 0.058 |  |  |
| d8e77e7286619d40 | null | pca_fixed | ewma005 | 0.05 | 0.525 | 0.42 |  |  |
| d8e77e7286619d40 | null | pca_fixed | ewma005 | 0.005 | 0.0685 | 0.0685 |  |  |
| d8e77e7286619d40 | null | pca_fixed | ewma020 | 0.05 | 0.527 | 0.429 |  |  |
| d8e77e7286619d40 | null | pca_fixed | ewma020 | 0.005 | 0.0605 | 0.059 |  |  |
| d8e77e7286619d40 | null | pca_fixed | mean24 | 0.05 | 0.5065 | 0.404 |  |  |
| d8e77e7286619d40 | null | pca_fixed | mean24 | 0.005 | 0.052 | 0.051 |  |  |
| d8e77e7286619d40 | null | pca_fixed | mean168 | 0.05 | 0.515 | 0.4065 |  |  |
| d8e77e7286619d40 | null | pca_fixed | mean168 | 0.005 | 0.043 | 0.0425 |  |  |
| d8e77e7286619d40 | null | pca_fixed | mean672 | 0.05 | 0.509 | 0.402 |  |  |
| d8e77e7286619d40 | null | pca_fixed | mean672 | 0.005 | 0.048 | 0.0475 |  |  |
| d8e77e7286619d40 | null | pca_fixed | scan_multiscale | 0.05 | 0.522 | 0.415 |  |  |
| d8e77e7286619d40 | null | pca_fixed | scan_multiscale | 0.005 | 0.0575 | 0.056 |  |  |
| d8e77e7286619d40 | null | pca_fixed | mosum24 | 0.05 | 0.4985 | 0.3905 |  |  |
| d8e77e7286619d40 | null | pca_fixed | mosum24 | 0.005 | 0.048 | 0.0475 |  |  |
| d8e77e7286619d40 | null | pca_fixed | mosum168 | 0.05 | 0.5105 | 0.41 |  |  |
| d8e77e7286619d40 | null | pca_fixed | mosum168 | 0.005 | 0.053 | 0.0525 |  |  |
| d8e77e7286619d40 | null | pca_fixed | ph_running | 0.05 | 0.5025 | 0.4065 |  |  |
| d8e77e7286619d40 | null | pca_fixed | ph_running | 0.005 | 0.0435 | 0.0425 |  |  |
| d8e77e7286619d40 | null | pca_fixed | clipped_cusum | 0.05 | 0.506 | 0.4025 |  |  |
| d8e77e7286619d40 | null | pca_fixed | clipped_cusum | 0.005 | 0.0545 | 0.0545 |  |  |
| d8e77e7286619d40 | mass60 | raw | cusum025 | 0.05 | 0.22 | 1 | 0.9916666666666667 | 62.0 |
| d8e77e7286619d40 | mass60 | raw | cusum025 | 0.005 | 0.0125 | 1 | 0.9991666666666668 | 89.0 |
| d8e77e7286619d40 | mass60 | raw | cusum050 | 0.05 | 0.2225 | 1 | 0.9658333333333334 | 112.0 |
| d8e77e7286619d40 | mass60 | raw | cusum050 | 0.005 | 0.025 | 1 | 0.8675 | 176.0 |
| d8e77e7286619d40 | mass60 | raw | ewma005 | 0.05 | 0.1975 | 1 | 0.9870833333333334 | 89.0 |
| d8e77e7286619d40 | mass60 | raw | ewma005 | 0.005 | 0.015 | 1 | 0.8195833333333334 | 183.0 |
| d8e77e7286619d40 | mass60 | raw | ewma020 | 0.05 | 0.25 | 0.99 | 0.48791666666666667 | 229.0 |
| d8e77e7286619d40 | mass60 | raw | ewma020 | 0.005 | 0.0225 | 0.435 | 0.09 | 257.5 |
| d8e77e7286619d40 | mass60 | raw | mean24 | 0.05 | 0.1975 | 1 | 0.9516666666666667 | 115.0 |
| d8e77e7286619d40 | mass60 | raw | mean24 | 0.005 | 0.015 | 0.99 | 0.5120833333333333 | 230.0 |
| d8e77e7286619d40 | mass60 | raw | mean168 | 0.05 | 0.185 | 1 | 0.995 | 85.0 |
| d8e77e7286619d40 | mass60 | raw | mean168 | 0.005 | 0.0125 | 1 | 1.0 | 111.0 |
| d8e77e7286619d40 | mass60 | raw | mean672 | 0.05 | 0.185 | 1 | 1.0 | 491.0 |
| d8e77e7286619d40 | mass60 | raw | mean672 | 0.005 | 0.0175 | 1 | 1.0 | 491.0 |
| d8e77e7286619d40 | mass60 | raw | scan_multiscale | 0.05 | 0.1975 | 1 | 0.9908333333333335 | 71.0 |
| d8e77e7286619d40 | mass60 | raw | scan_multiscale | 0.005 | 0.0175 | 1 | 0.9983333333333334 | 123.0 |
| d8e77e7286619d40 | mass60 | raw | mosum24 | 0.05 | 0.22 | 0.595 | 0.09708333333333333 | 25.0 |
| d8e77e7286619d40 | mass60 | raw | mosum24 | 0.005 | 0.0225 | 0.1225 | 0.017499999999999998 | 22.0 |
| d8e77e7286619d40 | mass60 | raw | mosum168 | 0.05 | 0.2 | 1 | 0.96625 | 155.0 |
| d8e77e7286619d40 | mass60 | raw | mosum168 | 0.005 | 0.015 | 1 | 0.84 | 155.0 |
| d8e77e7286619d40 | mass60 | raw | ph_running | 0.05 | 0.2525 | 1 | 0.9983333333333333 | 97.0 |
| d8e77e7286619d40 | mass60 | raw | ph_running | 0.005 | 0.02 | 1 | 0.985 | 164.0 |
| d8e77e7286619d40 | mass60 | raw | clipped_cusum | 0.05 | 0.185 | 1 | 0.9908333333333335 | 60.0 |
| d8e77e7286619d40 | mass60 | raw | clipped_cusum | 0.005 | 0.0075 | 1 | 0.9995833333333334 | 88.0 |
| d8e77e7286619d40 | mass60 | median | cusum025 | 0.05 | 0.0375 | 0.9925 | 0.5175 | 246.5 |
| d8e77e7286619d40 | mass60 | median | cusum025 | 0.005 | 0.0025 | 0.835 | 0.23125 | 287.0 |
| d8e77e7286619d40 | mass60 | median | cusum050 | 0.05 | 0.0775 | 0.7675 | 0.19625 | 266.0 |
| d8e77e7286619d40 | mass60 | median | cusum050 | 0.005 | 0.0075 | 0.2175 | 0.03791666666666666 | 307.0 |
| d8e77e7286619d40 | mass60 | median | ewma005 | 0.05 | 0.0475 | 0.93 | 0.345 | 254.0 |
| d8e77e7286619d40 | mass60 | median | ewma005 | 0.005 | 0 | 0.3625 | 0.06791666666666667 | 266.0 |
| d8e77e7286619d40 | mass60 | median | ewma020 | 0.05 | 0.08 | 0.57 | 0.10791666666666666 | 263.0 |
| d8e77e7286619d40 | mass60 | median | ewma020 | 0.005 | 0.0075 | 0.0925 | 0.014166666666666666 | 279.0 |
| d8e77e7286619d40 | mass60 | median | mean24 | 0.05 | 0.045 | 0.8325 | 0.24291666666666664 | 277.0 |
| d8e77e7286619d40 | mass60 | median | mean24 | 0.005 | 0.0075 | 0.1975 | 0.0325 | 313.5 |
| d8e77e7286619d40 | mass60 | median | mean168 | 0.05 | 0.0225 | 1 | 0.8133333333333335 | 201.5 |
| d8e77e7286619d40 | mass60 | median | mean168 | 0.005 | 0 | 0.9625 | 0.41625 | 273.0 |
| d8e77e7286619d40 | mass60 | median | mean672 | 0.05 | 0 | 1 | 0.9258333333333333 | 491.0 |
| d8e77e7286619d40 | mass60 | median | mean672 | 0.005 | 0 | 1 | 0.6545833333333333 | 491.0 |
| d8e77e7286619d40 | mass60 | median | scan_multiscale | 0.05 | 0.0425 | 1 | 0.63125 | 298.0 |
| d8e77e7286619d40 | mass60 | median | scan_multiscale | 0.005 | 0.0075 | 0.89 | 0.26375 | 359.0 |
| d8e77e7286619d40 | mass60 | median | mosum24 | 0.05 | 0.225 | 0.4 | 0.0425 | 234.5 |
| d8e77e7286619d40 | mass60 | median | mosum24 | 0.005 | 0.0275 | 0.06 | 0.005416666666666666 | 251.0 |
| d8e77e7286619d40 | mass60 | median | mosum168 | 0.05 | 0.13 | 0.8775 | 0.25916666666666666 | 164.0 |
| d8e77e7286619d40 | mass60 | median | mosum168 | 0.005 | 0.005 | 0.34 | 0.06291666666666666 | 168.0 |
| d8e77e7286619d40 | mass60 | median | ph_running | 0.05 | 0.0025 | 0.9925 | 0.5058333333333332 | 252.0 |
| d8e77e7286619d40 | mass60 | median | ph_running | 0.005 | 0 | 0.7675 | 0.2058333333333333 | 352.0 |
| d8e77e7286619d40 | mass60 | median | clipped_cusum | 0.05 | 0.03 | 0.99 | 0.51875 | 239.0 |
| d8e77e7286619d40 | mass60 | median | clipped_cusum | 0.005 | 0.0025 | 0.8275 | 0.22458333333333333 | 289.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | cusum025 | 0.05 | 0.0375 | 0.99 | 0.53875 | 243.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | cusum025 | 0.005 | 0.0025 | 0.8675 | 0.25208333333333327 | 291.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | cusum050 | 0.05 | 0.08 | 0.8175 | 0.21375 | 272.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | cusum050 | 0.005 | 0.005 | 0.2375 | 0.04041666666666667 | 330.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | ewma005 | 0.05 | 0.0425 | 0.9425 | 0.3575 | 243.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | ewma005 | 0.005 | 0 | 0.38 | 0.07125 | 275.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | ewma020 | 0.05 | 0.0775 | 0.6075 | 0.12458333333333332 | 258.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | ewma020 | 0.005 | 0.01 | 0.095 | 0.015 | 280.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | mean24 | 0.05 | 0.05 | 0.8525 | 0.2579166666666666 | 274.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | mean24 | 0.005 | 0.01 | 0.2175 | 0.034999999999999996 | 311.5 |
| d8e77e7286619d40 | mass60 | leave_one_out | mean168 | 0.05 | 0.0225 | 1 | 0.825 | 199.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | mean168 | 0.005 | 0 | 0.9775 | 0.43458333333333327 | 273.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | mean672 | 0.05 | 0 | 1 | 0.9291666666666668 | 491.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | mean672 | 0.005 | 0 | 1 | 0.6654166666666668 | 491.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | scan_multiscale | 0.05 | 0.0425 | 1 | 0.6608333333333334 | 296.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | scan_multiscale | 0.005 | 0.0075 | 0.9425 | 0.3108333333333333 | 347.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | mosum24 | 0.05 | 0.2025 | 0.4 | 0.04458333333333333 | 215.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | mosum24 | 0.005 | 0.035 | 0.0775 | 0.007083333333333333 | 159.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | mosum168 | 0.05 | 0.1325 | 0.885 | 0.2658333333333333 | 164.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | mosum168 | 0.005 | 0.01 | 0.37 | 0.06666666666666667 | 166.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | ph_running | 0.05 | 0.0025 | 0.9975 | 0.5066666666666666 | 251.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | ph_running | 0.005 | 0 | 0.77 | 0.20125 | 350.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | clipped_cusum | 0.05 | 0.0325 | 0.99 | 0.54 | 237.0 |
| d8e77e7286619d40 | mass60 | leave_one_out | clipped_cusum | 0.005 | 0.0025 | 0.86 | 0.24541666666666664 | 285.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | cusum025 | 0.05 | 0.4875 | 1 | 0.9608333333333334 | 63.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | cusum025 | 0.005 | 0.185 | 1 | 0.955 | 90.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | cusum050 | 0.05 | 0.37 | 1 | 0.8704166666666667 | 102.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | cusum050 | 0.005 | 0.0775 | 0.995 | 0.745 | 146.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | ewma005 | 0.05 | 0.3875 | 1 | 0.9333333333333332 | 83.5 |
| d8e77e7286619d40 | mass60 | pca_fixed | ewma005 | 0.005 | 0.08 | 1 | 0.7383333333333333 | 152.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | ewma020 | 0.05 | 0.2525 | 0.985 | 0.475 | 219.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | ewma020 | 0.005 | 0.0325 | 0.46 | 0.09208333333333332 | 267.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | mean24 | 0.05 | 0.345 | 1 | 0.8720833333333334 | 104.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | mean24 | 0.005 | 0.05 | 0.9825 | 0.49291666666666667 | 198.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | mean168 | 0.05 | 0.585 | 1 | 0.9720833333333334 | 87.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | mean168 | 0.005 | 0.2325 | 1 | 0.9625 | 113.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | mean672 | 0.05 | 0.6925 | 1 | 0.98125 | 491.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | mean672 | 0.005 | 0.3475 | 1 | 0.97375 | 491.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | scan_multiscale | 0.05 | 0.49 | 1 | 0.9670833333333334 | 71.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | scan_multiscale | 0.005 | 0.215 | 1 | 0.9566666666666667 | 123.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | mosum24 | 0.05 | 0.22 | 0.5725 | 0.09833333333333333 | 24.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | mosum24 | 0.005 | 0.03 | 0.1275 | 0.017499999999999998 | 22.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | mosum168 | 0.05 | 0.345 | 1 | 0.8883333333333334 | 155.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | mosum168 | 0.005 | 0.085 | 1 | 0.7404166666666667 | 155.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | ph_running | 0.05 | 0.505 | 1 | 0.955 | 99.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | ph_running | 0.005 | 0.1875 | 1 | 0.9045833333333334 | 168.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | clipped_cusum | 0.05 | 0.475 | 1 | 0.9608333333333334 | 61.0 |
| d8e77e7286619d40 | mass60 | pca_fixed | clipped_cusum | 0.005 | 0.1925 | 1 | 0.955 | 88.0 |
| d8e77e7286619d40 | local10 | raw | cusum025 | 0.05 | 0.475 | 1 | 0.9925 | 61.0 |
| d8e77e7286619d40 | local10 | raw | cusum025 | 0.005 | 0.055 | 1 | 1.0 | 89.0 |
| d8e77e7286619d40 | local10 | raw | cusum050 | 0.05 | 0.525 | 0.99 | 0.98 | 115.0 |
| d8e77e7286619d40 | local10 | raw | cusum050 | 0.005 | 0.0525 | 0.875 | 0.8725 | 160.0 |
| d8e77e7286619d40 | local10 | raw | ewma005 | 0.05 | 0.4925 | 0.995 | 0.9875 | 81.0 |
| d8e77e7286619d40 | local10 | raw | ewma005 | 0.005 | 0.0475 | 0.8475 | 0.8425 | 169.0 |
| d8e77e7286619d40 | local10 | raw | ewma020 | 0.05 | 0.51 | 0.6975 | 0.48 | 213.5 |
| d8e77e7286619d40 | local10 | raw | ewma020 | 0.005 | 0.0525 | 0.1575 | 0.1075 | 260.0 |
| d8e77e7286619d40 | local10 | raw | mean24 | 0.05 | 0.465 | 0.97 | 0.9475 | 103.0 |
| d8e77e7286619d40 | local10 | raw | mean24 | 0.005 | 0.0425 | 0.5725 | 0.55 | 215.5 |
| d8e77e7286619d40 | local10 | raw | mean168 | 0.05 | 0.4775 | 1 | 0.9975 | 85.0 |
| d8e77e7286619d40 | local10 | raw | mean168 | 0.005 | 0.05 | 1 | 1.0 | 110.0 |
| d8e77e7286619d40 | local10 | raw | mean672 | 0.05 | 0.435 | 1 | 1.0 | 491.0 |
| d8e77e7286619d40 | local10 | raw | mean672 | 0.005 | 0.055 | 1 | 1.0 | 491.0 |
| d8e77e7286619d40 | local10 | raw | scan_multiscale | 0.05 | 0.475 | 1 | 0.9925 | 69.0 |
| d8e77e7286619d40 | local10 | raw | scan_multiscale | 0.005 | 0.0475 | 1 | 1.0 | 123.0 |
| d8e77e7286619d40 | local10 | raw | mosum24 | 0.05 | 0.455 | 0.41 | 0.095 | 22.0 |
| d8e77e7286619d40 | local10 | raw | mosum24 | 0.005 | 0.05 | 0.0675 | 0.02 | 23.0 |
| d8e77e7286619d40 | local10 | raw | mosum168 | 0.05 | 0.465 | 0.98 | 0.97 | 155.0 |
| d8e77e7286619d40 | local10 | raw | mosum168 | 0.005 | 0.0525 | 0.8825 | 0.875 | 155.0 |
| d8e77e7286619d40 | local10 | raw | ph_running | 0.05 | 0.4525 | 1 | 0.9975 | 95.0 |
| d8e77e7286619d40 | local10 | raw | ph_running | 0.005 | 0.0425 | 0.98 | 0.98 | 163.0 |
| d8e77e7286619d40 | local10 | raw | clipped_cusum | 0.05 | 0.48 | 1 | 0.9875 | 59.0 |
| d8e77e7286619d40 | local10 | raw | clipped_cusum | 0.005 | 0.055 | 1 | 1.0 | 85.0 |
| d8e77e7286619d40 | local10 | median | cusum025 | 0.05 | 0.2825 | 1 | 0.9875 | 70.0 |
| d8e77e7286619d40 | local10 | median | cusum025 | 0.005 | 0.0125 | 1 | 1.0 | 102.5 |
| d8e77e7286619d40 | local10 | median | cusum050 | 0.05 | 0.3475 | 0.9475 | 0.935 | 122.0 |
| d8e77e7286619d40 | local10 | median | cusum050 | 0.005 | 0.0425 | 0.7525 | 0.7425 | 192.0 |
| d8e77e7286619d40 | local10 | median | ewma005 | 0.05 | 0.2725 | 0.995 | 0.98 | 89.5 |
| d8e77e7286619d40 | local10 | median | ewma005 | 0.005 | 0.0375 | 0.7375 | 0.725 | 182.5 |
| d8e77e7286619d40 | local10 | median | ewma020 | 0.05 | 0.375 | 0.6375 | 0.4425 | 229.0 |
| d8e77e7286619d40 | local10 | median | ewma020 | 0.005 | 0.04 | 0.135 | 0.0975 | 214.0 |
| d8e77e7286619d40 | local10 | median | mean24 | 0.05 | 0.3225 | 0.945 | 0.9225 | 119.0 |
| d8e77e7286619d40 | local10 | median | mean24 | 0.005 | 0.0425 | 0.4825 | 0.455 | 227.0 |
| d8e77e7286619d40 | local10 | median | mean168 | 0.05 | 0.1325 | 1 | 1.0 | 91.0 |
| d8e77e7286619d40 | local10 | median | mean168 | 0.005 | 0.01 | 1 | 1.0 | 119.0 |
| d8e77e7286619d40 | local10 | median | mean672 | 0.05 | 0.0675 | 1 | 1.0 | 491.0 |
| d8e77e7286619d40 | local10 | median | mean672 | 0.005 | 0.01 | 1 | 1.0 | 491.0 |
| d8e77e7286619d40 | local10 | median | scan_multiscale | 0.05 | 0.2875 | 1 | 0.9925 | 80.0 |
| d8e77e7286619d40 | local10 | median | scan_multiscale | 0.005 | 0.04 | 1 | 1.0 | 136.5 |
| d8e77e7286619d40 | local10 | median | mosum24 | 0.05 | 0.475 | 0.455 | 0.095 | 27.0 |
| d8e77e7286619d40 | local10 | median | mosum24 | 0.005 | 0.0475 | 0.065 | 0.0175 | 22.0 |
| d8e77e7286619d40 | local10 | median | mosum168 | 0.05 | 0.3575 | 0.9625 | 0.935 | 155.0 |
| d8e77e7286619d40 | local10 | median | mosum168 | 0.005 | 0.025 | 0.765 | 0.7575 | 155.0 |
| d8e77e7286619d40 | local10 | median | ph_running | 0.05 | 0.14 | 1 | 0.995 | 107.0 |
| d8e77e7286619d40 | local10 | median | ph_running | 0.005 | 0.005 | 0.9525 | 0.9525 | 184.0 |
| d8e77e7286619d40 | local10 | median | clipped_cusum | 0.05 | 0.245 | 1 | 0.9875 | 67.0 |
| d8e77e7286619d40 | local10 | median | clipped_cusum | 0.005 | 0.02 | 1 | 1.0 | 100.5 |
| d8e77e7286619d40 | local10 | leave_one_out | cusum025 | 0.05 | 0.25 | 1 | 0.985 | 65.5 |
| d8e77e7286619d40 | local10 | leave_one_out | cusum025 | 0.005 | 0.0125 | 1 | 1.0 | 96.0 |
| d8e77e7286619d40 | local10 | leave_one_out | cusum050 | 0.05 | 0.3475 | 0.955 | 0.9425 | 119.0 |
| d8e77e7286619d40 | local10 | leave_one_out | cusum050 | 0.005 | 0.04 | 0.7725 | 0.765 | 181.0 |
| d8e77e7286619d40 | local10 | leave_one_out | ewma005 | 0.05 | 0.285 | 0.9975 | 0.9825 | 87.0 |
| d8e77e7286619d40 | local10 | leave_one_out | ewma005 | 0.005 | 0.03 | 0.78 | 0.77 | 171.5 |
| d8e77e7286619d40 | local10 | leave_one_out | ewma020 | 0.05 | 0.39 | 0.6625 | 0.4675 | 229.0 |
| d8e77e7286619d40 | local10 | leave_one_out | ewma020 | 0.005 | 0.045 | 0.145 | 0.105 | 248.5 |
| d8e77e7286619d40 | local10 | leave_one_out | mean24 | 0.05 | 0.3025 | 0.9525 | 0.925 | 107.0 |
| d8e77e7286619d40 | local10 | leave_one_out | mean24 | 0.005 | 0.035 | 0.515 | 0.49 | 212.0 |
| d8e77e7286619d40 | local10 | leave_one_out | mean168 | 0.05 | 0.1175 | 1 | 1.0 | 90.0 |
| d8e77e7286619d40 | local10 | leave_one_out | mean168 | 0.005 | 0.0125 | 1 | 1.0 | 115.0 |
| d8e77e7286619d40 | local10 | leave_one_out | mean672 | 0.05 | 0.06 | 1 | 1.0 | 491.0 |
| d8e77e7286619d40 | local10 | leave_one_out | mean672 | 0.005 | 0.01 | 1 | 1.0 | 491.0 |
| d8e77e7286619d40 | local10 | leave_one_out | scan_multiscale | 0.05 | 0.27 | 1 | 0.99 | 74.5 |
| d8e77e7286619d40 | local10 | leave_one_out | scan_multiscale | 0.005 | 0.0275 | 1 | 1.0 | 125.5 |
| d8e77e7286619d40 | local10 | leave_one_out | mosum24 | 0.05 | 0.4525 | 0.4475 | 0.08 | 25.0 |
| d8e77e7286619d40 | local10 | leave_one_out | mosum24 | 0.005 | 0.05 | 0.07 | 0.02 | 19.5 |
| d8e77e7286619d40 | local10 | leave_one_out | mosum168 | 0.05 | 0.365 | 0.9625 | 0.9475 | 155.0 |
| d8e77e7286619d40 | local10 | leave_one_out | mosum168 | 0.005 | 0.03 | 0.77 | 0.7625 | 155.0 |
| d8e77e7286619d40 | local10 | leave_one_out | ph_running | 0.05 | 0.1625 | 1 | 0.9975 | 107.0 |
| d8e77e7286619d40 | local10 | leave_one_out | ph_running | 0.005 | 0.005 | 0.9525 | 0.9525 | 180.0 |
| d8e77e7286619d40 | local10 | leave_one_out | clipped_cusum | 0.05 | 0.2275 | 1 | 0.9875 | 65.0 |
| d8e77e7286619d40 | local10 | leave_one_out | clipped_cusum | 0.005 | 0.0175 | 1 | 1.0 | 96.0 |
| d8e77e7286619d40 | local10 | pca_fixed | cusum025 | 0.05 | 0.58 | 1 | 0.99 | 64.0 |
| d8e77e7286619d40 | local10 | pca_fixed | cusum025 | 0.005 | 0.075 | 0.9975 | 0.9975 | 92.0 |
| d8e77e7286619d40 | local10 | pca_fixed | cusum050 | 0.05 | 0.535 | 0.9675 | 0.94 | 114.0 |
| d8e77e7286619d40 | local10 | pca_fixed | cusum050 | 0.005 | 0.0525 | 0.805 | 0.8025 | 156.0 |
| d8e77e7286619d40 | local10 | pca_fixed | ewma005 | 0.05 | 0.5525 | 0.9775 | 0.965 | 81.0 |
| d8e77e7286619d40 | local10 | pca_fixed | ewma005 | 0.005 | 0.0675 | 0.8025 | 0.795 | 170.0 |
| d8e77e7286619d40 | local10 | pca_fixed | ewma020 | 0.05 | 0.485 | 0.685 | 0.4675 | 212.0 |
| d8e77e7286619d40 | local10 | pca_fixed | ewma020 | 0.005 | 0.045 | 0.14 | 0.1 | 221.5 |
| d8e77e7286619d40 | local10 | pca_fixed | mean24 | 0.05 | 0.4725 | 0.935 | 0.9025 | 102.0 |
| d8e77e7286619d40 | local10 | pca_fixed | mean24 | 0.005 | 0.0425 | 0.5175 | 0.495 | 200.5 |
| d8e77e7286619d40 | local10 | pca_fixed | mean168 | 0.05 | 0.67 | 1 | 0.995 | 88.0 |
| d8e77e7286619d40 | local10 | pca_fixed | mean168 | 0.005 | 0.115 | 1 | 1.0 | 114.0 |
| d8e77e7286619d40 | local10 | pca_fixed | mean672 | 0.05 | 0.7775 | 1 | 1.0 | 491.0 |
| d8e77e7286619d40 | local10 | pca_fixed | mean672 | 0.005 | 0.2025 | 1 | 1.0 | 491.0 |
| d8e77e7286619d40 | local10 | pca_fixed | scan_multiscale | 0.05 | 0.585 | 1 | 0.995 | 71.0 |
| d8e77e7286619d40 | local10 | pca_fixed | scan_multiscale | 0.005 | 0.0775 | 1 | 1.0 | 125.0 |
| d8e77e7286619d40 | local10 | pca_fixed | mosum24 | 0.05 | 0.44 | 0.415 | 0.0825 | 24.0 |
| d8e77e7286619d40 | local10 | pca_fixed | mosum24 | 0.005 | 0.0325 | 0.0475 | 0.0175 | 27.0 |
| d8e77e7286619d40 | local10 | pca_fixed | mosum168 | 0.05 | 0.52 | 0.9675 | 0.9525 | 155.0 |
| d8e77e7286619d40 | local10 | pca_fixed | mosum168 | 0.005 | 0.0575 | 0.7975 | 0.7925 | 155.0 |
| d8e77e7286619d40 | local10 | pca_fixed | ph_running | 0.05 | 0.5925 | 0.995 | 0.99 | 99.0 |
| d8e77e7286619d40 | local10 | pca_fixed | ph_running | 0.005 | 0.0775 | 0.9575 | 0.9575 | 175.0 |
| d8e77e7286619d40 | local10 | pca_fixed | clipped_cusum | 0.05 | 0.605 | 1 | 0.99 | 62.0 |
| d8e77e7286619d40 | local10 | pca_fixed | clipped_cusum | 0.005 | 0.0725 | 0.995 | 0.995 | 89.0 |
| d8e77e7286619d40 | mass100 | raw | cusum025 | 0.05 | 0 | 1 | 0.9840000000000001 | 61.0 |
| d8e77e7286619d40 | mass100 | raw | cusum025 | 0.005 | 0 | 1 | 0.99875 | 89.0 |
| d8e77e7286619d40 | mass100 | raw | cusum050 | 0.05 | 0 | 1 | 0.9570000000000002 | 112.0 |
| d8e77e7286619d40 | mass100 | raw | cusum050 | 0.005 | 0 | 1 | 0.8707500000000001 | 172.0 |
| d8e77e7286619d40 | mass100 | raw | ewma005 | 0.05 | 0 | 1 | 0.98075 | 84.0 |
| d8e77e7286619d40 | mass100 | raw | ewma005 | 0.005 | 0 | 1 | 0.8240000000000001 | 178.0 |
| d8e77e7286619d40 | mass100 | raw | ewma020 | 0.05 | 0 | 0.9975 | 0.49224999999999997 | 225.0 |
| d8e77e7286619d40 | mass100 | raw | ewma020 | 0.005 | 0 | 0.6375 | 0.09774999999999999 | 276.0 |
| d8e77e7286619d40 | mass100 | raw | mean24 | 0.05 | 0 | 1 | 0.9475 | 114.0 |
| d8e77e7286619d40 | mass100 | raw | mean24 | 0.005 | 0 | 1 | 0.52925 | 223.0 |
| d8e77e7286619d40 | mass100 | raw | mean168 | 0.05 | 0 | 1 | 0.9930000000000001 | 84.0 |
| d8e77e7286619d40 | mass100 | raw | mean168 | 0.005 | 0 | 1 | 0.9992500000000001 | 110.0 |
| d8e77e7286619d40 | mass100 | raw | mean672 | 0.05 | 0 | 1 | 1.0 | 491.0 |
| d8e77e7286619d40 | mass100 | raw | mean672 | 0.005 | 0 | 1 | 1.0 | 491.0 |
| d8e77e7286619d40 | mass100 | raw | scan_multiscale | 0.05 | 0 | 1 | 0.9844999999999999 | 69.0 |
| d8e77e7286619d40 | mass100 | raw | scan_multiscale | 0.005 | 0 | 1 | 0.9984999999999999 | 122.0 |
| d8e77e7286619d40 | mass100 | raw | mosum24 | 0.05 | 0 | 0.6725 | 0.09824999999999999 | 25.0 |
| d8e77e7286619d40 | mass100 | raw | mosum24 | 0.005 | 0 | 0.185 | 0.019500000000000003 | 23.0 |
| d8e77e7286619d40 | mass100 | raw | mosum168 | 0.05 | 0 | 1 | 0.96 | 155.0 |
| d8e77e7286619d40 | mass100 | raw | mosum168 | 0.005 | 0 | 1 | 0.8382500000000002 | 155.0 |
| d8e77e7286619d40 | mass100 | raw | ph_running | 0.05 | 0 | 1 | 0.9964999999999999 | 96.0 |
| d8e77e7286619d40 | mass100 | raw | ph_running | 0.005 | 0 | 1 | 0.9805000000000001 | 166.0 |
| d8e77e7286619d40 | mass100 | raw | clipped_cusum | 0.05 | 0 | 1 | 0.9852500000000001 | 58.0 |
| d8e77e7286619d40 | mass100 | raw | clipped_cusum | 0.005 | 0 | 1 | 0.9975 | 86.0 |
| d8e77e7286619d40 | mass100 | median | cusum025 | 0.05 | 0 | 0.45 | 0.03975 | 277.0 |
| d8e77e7286619d40 | mass100 | median | cusum025 | 0.005 | 0 | 0.045 | 0.0035000000000000005 | 261.0 |
| d8e77e7286619d40 | mass100 | median | cusum050 | 0.05 | 0 | 0.4425 | 0.04075 | 272.0 |
| d8e77e7286619d40 | mass100 | median | cusum050 | 0.005 | 0 | 0.045 | 0.0030000000000000005 | 212.0 |
| d8e77e7286619d40 | mass100 | median | ewma005 | 0.05 | 0 | 0.44 | 0.040999999999999995 | 271.0 |
| d8e77e7286619d40 | mass100 | median | ewma005 | 0.005 | 0 | 0.04 | 0.0027500000000000003 | 235.0 |
| d8e77e7286619d40 | mass100 | median | ewma020 | 0.05 | 0 | 0.4075 | 0.038 | 314.5 |
| d8e77e7286619d40 | mass100 | median | ewma020 | 0.005 | 0 | 0.0575 | 0.004 | 327.0 |
| d8e77e7286619d40 | mass100 | median | mean24 | 0.05 | 0 | 0.47 | 0.03925 | 258.0 |
| d8e77e7286619d40 | mass100 | median | mean24 | 0.005 | 0 | 0.0675 | 0.005 | 312.0 |
| d8e77e7286619d40 | mass100 | median | mean168 | 0.05 | 0 | 0.4075 | 0.043 | 235.5 |
| d8e77e7286619d40 | mass100 | median | mean168 | 0.005 | 0 | 0.0575 | 0.005 | 325.0 |
| d8e77e7286619d40 | mass100 | median | mean672 | 0.05 | 0 | 0.365 | 0.04275 | 491.0 |
| d8e77e7286619d40 | mass100 | median | mean672 | 0.005 | 0 | 0.045 | 0.004750000000000001 | 491.0 |
| d8e77e7286619d40 | mass100 | median | scan_multiscale | 0.05 | 0 | 0.48 | 0.04175000000000001 | 273.0 |
| d8e77e7286619d40 | mass100 | median | scan_multiscale | 0.005 | 0 | 0.065 | 0.004750000000000001 | 311.0 |
| d8e77e7286619d40 | mass100 | median | mosum24 | 0.05 | 0 | 0.4275 | 0.042249999999999996 | 297.0 |
| d8e77e7286619d40 | mass100 | median | mosum24 | 0.005 | 0 | 0.0575 | 0.0045000000000000005 | 344.5 |
| d8e77e7286619d40 | mass100 | median | mosum168 | 0.05 | 0 | 0.405 | 0.052000000000000005 | 346.0 |
| d8e77e7286619d40 | mass100 | median | mosum168 | 0.005 | 0 | 0.06 | 0.006750000000000001 | 325.0 |
| d8e77e7286619d40 | mass100 | median | ph_running | 0.05 | 0 | 0.445 | 0.05324999999999999 | 329.0 |
| d8e77e7286619d40 | mass100 | median | ph_running | 0.005 | 0 | 0.055 | 0.00625 | 401.0 |
| d8e77e7286619d40 | mass100 | median | clipped_cusum | 0.05 | 0 | 0.435 | 0.04125 | 252.0 |
| d8e77e7286619d40 | mass100 | median | clipped_cusum | 0.005 | 0 | 0.05 | 0.0032500000000000003 | 307.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | cusum025 | 0.05 | 0 | 0.425 | 0.03725 | 280.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | cusum025 | 0.005 | 0 | 0.055 | 0.00375 | 309.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | cusum050 | 0.05 | 0 | 0.4575 | 0.040999999999999995 | 288.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | cusum050 | 0.005 | 0 | 0.0425 | 0.0027500000000000003 | 237.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | ewma005 | 0.05 | 0 | 0.42 | 0.0385 | 278.5 |
| d8e77e7286619d40 | mass100 | leave_one_out | ewma005 | 0.005 | 0 | 0.045 | 0.0030000000000000005 | 183.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | ewma020 | 0.05 | 0 | 0.3925 | 0.03675 | 315.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | ewma020 | 0.005 | 0 | 0.0425 | 0.0030000000000000005 | 283.5 |
| d8e77e7286619d40 | mass100 | leave_one_out | mean24 | 0.05 | 0 | 0.4775 | 0.0415 | 279.5 |
| d8e77e7286619d40 | mass100 | leave_one_out | mean24 | 0.005 | 0 | 0.07 | 0.00525 | 309.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | mean168 | 0.05 | 0 | 0.3925 | 0.040999999999999995 | 226.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | mean168 | 0.005 | 0 | 0.0575 | 0.005 | 329.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | mean672 | 0.05 | 0 | 0.37 | 0.042249999999999996 | 491.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | mean672 | 0.005 | 0 | 0.04 | 0.00425 | 497.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | scan_multiscale | 0.05 | 0 | 0.4575 | 0.04 | 293.5 |
| d8e77e7286619d40 | mass100 | leave_one_out | scan_multiscale | 0.005 | 0 | 0.0675 | 0.005 | 310.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | mosum24 | 0.05 | 0 | 0.405 | 0.03725 | 300.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | mosum24 | 0.005 | 0 | 0.05 | 0.0034999999999999996 | 323.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | mosum168 | 0.05 | 0 | 0.4225 | 0.0535 | 334.5 |
| d8e77e7286619d40 | mass100 | leave_one_out | mosum168 | 0.005 | 0 | 0.0725 | 0.008 | 294.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | ph_running | 0.05 | 0 | 0.4425 | 0.0525 | 325.5 |
| d8e77e7286619d40 | mass100 | leave_one_out | ph_running | 0.005 | 0 | 0.0525 | 0.006000000000000001 | 420.0 |
| d8e77e7286619d40 | mass100 | leave_one_out | clipped_cusum | 0.05 | 0 | 0.43 | 0.0385 | 278.5 |
| d8e77e7286619d40 | mass100 | leave_one_out | clipped_cusum | 0.005 | 0 | 0.0525 | 0.003 | 292.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | cusum025 | 0.05 | 0 | 1 | 0.914 | 59.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | cusum025 | 0.005 | 0 | 1 | 0.90325 | 85.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | cusum050 | 0.05 | 0 | 1 | 0.82075 | 93.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | cusum050 | 0.005 | 0 | 0.9975 | 0.7134999999999999 | 128.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | ewma005 | 0.05 | 0 | 1 | 0.8725000000000002 | 76.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | ewma005 | 0.005 | 0 | 1 | 0.7090000000000001 | 138.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | ewma020 | 0.05 | 0 | 1 | 0.48200000000000004 | 207.5 |
| d8e77e7286619d40 | mass100 | pca_fixed | ewma020 | 0.005 | 0 | 0.74 | 0.11825000000000001 | 260.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | mean24 | 0.05 | 0 | 1 | 0.81975 | 95.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | mean24 | 0.005 | 0 | 0.9975 | 0.51375 | 186.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | mean168 | 0.05 | 0 | 1 | 0.9427500000000001 | 85.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | mean168 | 0.005 | 0 | 1 | 0.9157499999999998 | 110.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | mean672 | 0.05 | 0 | 1 | 0.9545000000000001 | 491.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | mean672 | 0.005 | 0 | 1 | 0.9380000000000002 | 491.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | scan_multiscale | 0.05 | 0 | 1 | 0.9242500000000001 | 69.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | scan_multiscale | 0.005 | 0 | 1 | 0.9107500000000001 | 116.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | mosum24 | 0.05 | 0 | 0.715 | 0.10875 | 23.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | mosum24 | 0.005 | 0 | 0.2375 | 0.024249999999999997 | 23.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | mosum168 | 0.05 | 0 | 1 | 0.8434999999999999 | 155.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | mosum168 | 0.005 | 0 | 1 | 0.6990000000000001 | 155.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | ph_running | 0.05 | 0 | 1 | 0.91625 | 96.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | ph_running | 0.005 | 0 | 1 | 0.8522500000000001 | 164.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | clipped_cusum | 0.05 | 0 | 1 | 0.9135 | 58.0 |
| d8e77e7286619d40 | mass100 | pca_fixed | clipped_cusum | 0.005 | 0 | 1 | 0.90225 | 83.0 |
| c55fd493bcd26662 | common_event | raw | cusum025 | 0.05 | 0 | 0.98 | 0.48025000000000007 | 58.0 |
| c55fd493bcd26662 | common_event | raw | cusum025 | 0.005 | 0 | 0.5825 | 0.14 | 67.0 |
| c55fd493bcd26662 | common_event | raw | cusum050 | 0.05 | 0 | 0.9325 | 0.4355 | 52.5 |
| c55fd493bcd26662 | common_event | raw | cusum050 | 0.005 | 0 | 0.6325 | 0.1585 | 59.0 |
| c55fd493bcd26662 | common_event | raw | ewma005 | 0.05 | 0 | 0.785 | 0.29300000000000004 | 48.0 |
| c55fd493bcd26662 | common_event | raw | ewma005 | 0.005 | 0 | 0.35 | 0.07475000000000001 | 49.0 |
| c55fd493bcd26662 | common_event | raw | ewma020 | 0.05 | 0 | 0.5225 | 0.149 | 46.0 |
| c55fd493bcd26662 | common_event | raw | ewma020 | 0.005 | 0 | 0.11 | 0.025250000000000005 | 47.0 |
| c55fd493bcd26662 | common_event | raw | mean24 | 0.05 | 0 | 0.61 | 0.21225000000000002 | 45.0 |
| c55fd493bcd26662 | common_event | raw | mean24 | 0.005 | 0 | 0.1775 | 0.038500000000000006 | 45.0 |
| c55fd493bcd26662 | common_event | raw | mean168 | 0.05 | 0 | 0.8975 | 0.4445 | 69.0 |
| c55fd493bcd26662 | common_event | raw | mean168 | 0.005 | 0 | 0.405 | 0.1105 | 75.0 |
| c55fd493bcd26662 | common_event | raw | mean672 | 0.05 | 0 | 0.5725 | 0.25725000000000003 | 491.0 |
| c55fd493bcd26662 | common_event | raw | mean672 | 0.005 | 0 | 0.1475 | 0.05 | 491.0 |
| c55fd493bcd26662 | common_event | raw | scan_multiscale | 0.05 | 0 | 0.9225 | 0.38075000000000003 | 57.0 |
| c55fd493bcd26662 | common_event | raw | scan_multiscale | 0.005 | 0 | 0.5375 | 0.115 | 63.0 |
| c55fd493bcd26662 | common_event | raw | mosum24 | 0.05 | 0 | 0.3275 | 0.0935 | 25.0 |
| c55fd493bcd26662 | common_event | raw | mosum24 | 0.005 | 0 | 0.06 | 0.0115 | 22.0 |
| c55fd493bcd26662 | common_event | raw | mosum168 | 0.05 | 0 | 0.6125 | 0.2465 | 155.0 |
| c55fd493bcd26662 | common_event | raw | mosum168 | 0.005 | 0 | 0.2225 | 0.04449999999999999 | 155.0 |
| c55fd493bcd26662 | common_event | raw | ph_running | 0.05 | 0 | 0.68 | 0.23525 | 66.0 |
| c55fd493bcd26662 | common_event | raw | ph_running | 0.005 | 0 | 0.155 | 0.025249999999999998 | 67.0 |
| c55fd493bcd26662 | common_event | raw | clipped_cusum | 0.05 | 0 | 0.9825 | 0.488 | 58.0 |
| c55fd493bcd26662 | common_event | raw | clipped_cusum | 0.005 | 0 | 0.5775 | 0.14350000000000002 | 68.0 |
| c55fd493bcd26662 | common_event | median | cusum025 | 0.05 | 0 | 0.4475 | 0.0565 | 239.0 |
| c55fd493bcd26662 | common_event | median | cusum025 | 0.005 | 0 | 0.065 | 0.00625 | 188.0 |
| c55fd493bcd26662 | common_event | median | cusum050 | 0.05 | 0 | 0.465 | 0.05025 | 219.0 |
| c55fd493bcd26662 | common_event | median | cusum050 | 0.005 | 0 | 0.065 | 0.005750000000000001 | 76.0 |
| c55fd493bcd26662 | common_event | median | ewma005 | 0.05 | 0 | 0.445 | 0.04675000000000001 | 253.0 |
| c55fd493bcd26662 | common_event | median | ewma005 | 0.005 | 0 | 0.0525 | 0.004 | 173.5 |
| c55fd493bcd26662 | common_event | median | ewma020 | 0.05 | 0 | 0.435 | 0.03825 | 249.0 |
| c55fd493bcd26662 | common_event | median | ewma020 | 0.005 | 0 | 0.0675 | 0.0055000000000000005 | 139.5 |
| c55fd493bcd26662 | common_event | median | mean24 | 0.05 | 0 | 0.46 | 0.04375 | 234.0 |
| c55fd493bcd26662 | common_event | median | mean24 | 0.005 | 0 | 0.0575 | 0.004750000000000001 | 204.0 |
| c55fd493bcd26662 | common_event | median | mean168 | 0.05 | 0 | 0.45 | 0.06 | 181.5 |
| c55fd493bcd26662 | common_event | median | mean168 | 0.005 | 0 | 0.08 | 0.008 | 144.5 |
| c55fd493bcd26662 | common_event | median | mean672 | 0.05 | 0 | 0.3625 | 0.049 | 491.0 |
| c55fd493bcd26662 | common_event | median | mean672 | 0.005 | 0 | 0.045 | 0.0045000000000000005 | 494.5 |
| c55fd493bcd26662 | common_event | median | scan_multiscale | 0.05 | 0 | 0.45 | 0.04775 | 252.0 |
| c55fd493bcd26662 | common_event | median | scan_multiscale | 0.005 | 0 | 0.06 | 0.005 | 239.5 |
| c55fd493bcd26662 | common_event | median | mosum24 | 0.05 | 0 | 0.39 | 0.04575 | 178.0 |
| c55fd493bcd26662 | common_event | median | mosum24 | 0.005 | 0 | 0.0675 | 0.0072499999999999995 | 162.0 |
| c55fd493bcd26662 | common_event | median | mosum168 | 0.05 | 0 | 0.5075 | 0.084 | 275.0 |
| c55fd493bcd26662 | common_event | median | mosum168 | 0.005 | 0 | 0.09 | 0.0105 | 263.5 |
| c55fd493bcd26662 | common_event | median | ph_running | 0.05 | 0 | 0.4475 | 0.0715 | 353.5 |
| c55fd493bcd26662 | common_event | median | ph_running | 0.005 | 0 | 0.06 | 0.007250000000000001 | 350.0 |
| c55fd493bcd26662 | common_event | median | clipped_cusum | 0.05 | 0 | 0.44 | 0.055 | 231.0 |
| c55fd493bcd26662 | common_event | median | clipped_cusum | 0.005 | 0 | 0.075 | 0.0072499999999999995 | 238.0 |
| c55fd493bcd26662 | common_event | leave_one_out | cusum025 | 0.05 | 0 | 0.4325 | 0.0565 | 213.0 |
| c55fd493bcd26662 | common_event | leave_one_out | cusum025 | 0.005 | 0 | 0.075 | 0.007000000000000001 | 189.0 |
| c55fd493bcd26662 | common_event | leave_one_out | cusum050 | 0.05 | 0 | 0.4875 | 0.055249999999999994 | 219.0 |
| c55fd493bcd26662 | common_event | leave_one_out | cusum050 | 0.005 | 0 | 0.07 | 0.006 | 92.5 |
| c55fd493bcd26662 | common_event | leave_one_out | ewma005 | 0.05 | 0 | 0.45 | 0.046 | 249.0 |
| c55fd493bcd26662 | common_event | leave_one_out | ewma005 | 0.005 | 0 | 0.055 | 0.00425 | 201.0 |
| c55fd493bcd26662 | common_event | leave_one_out | ewma020 | 0.05 | 0 | 0.4425 | 0.0405 | 234.5 |
| c55fd493bcd26662 | common_event | leave_one_out | ewma020 | 0.005 | 0 | 0.0575 | 0.0045000000000000005 | 152.5 |
| c55fd493bcd26662 | common_event | leave_one_out | mean24 | 0.05 | 0 | 0.44 | 0.043250000000000004 | 231.0 |
| c55fd493bcd26662 | common_event | leave_one_out | mean24 | 0.005 | 0 | 0.0575 | 0.00475 | 145.0 |
| c55fd493bcd26662 | common_event | leave_one_out | mean168 | 0.05 | 0 | 0.4625 | 0.064 | 172.0 |
| c55fd493bcd26662 | common_event | leave_one_out | mean168 | 0.005 | 0 | 0.0775 | 0.00775 | 140.0 |
| c55fd493bcd26662 | common_event | leave_one_out | mean672 | 0.05 | 0 | 0.3675 | 0.05050000000000001 | 491.0 |
| c55fd493bcd26662 | common_event | leave_one_out | mean672 | 0.005 | 0 | 0.0325 | 0.0034999999999999996 | 491.0 |
| c55fd493bcd26662 | common_event | leave_one_out | scan_multiscale | 0.05 | 0 | 0.42 | 0.046 | 248.5 |
| c55fd493bcd26662 | common_event | leave_one_out | scan_multiscale | 0.005 | 0 | 0.055 | 0.005 | 279.5 |
| c55fd493bcd26662 | common_event | leave_one_out | mosum24 | 0.05 | 0 | 0.3875 | 0.04625 | 170.0 |
| c55fd493bcd26662 | common_event | leave_one_out | mosum24 | 0.005 | 0 | 0.0575 | 0.006500000000000001 | 186.5 |
| c55fd493bcd26662 | common_event | leave_one_out | mosum168 | 0.05 | 0 | 0.5175 | 0.09000000000000002 | 274.5 |
| c55fd493bcd26662 | common_event | leave_one_out | mosum168 | 0.005 | 0 | 0.085 | 0.009250000000000001 | 263.0 |
| c55fd493bcd26662 | common_event | leave_one_out | ph_running | 0.05 | 0 | 0.4575 | 0.07325 | 347.0 |
| c55fd493bcd26662 | common_event | leave_one_out | ph_running | 0.005 | 0 | 0.0575 | 0.0072499999999999995 | 335.0 |
| c55fd493bcd26662 | common_event | leave_one_out | clipped_cusum | 0.05 | 0 | 0.4375 | 0.0565 | 206.0 |
| c55fd493bcd26662 | common_event | leave_one_out | clipped_cusum | 0.005 | 0 | 0.0675 | 0.00625 | 162.0 |
| c55fd493bcd26662 | common_event | pca_fixed | cusum025 | 0.05 | 0 | 0.92 | 0.16425 | 57.0 |
| c55fd493bcd26662 | common_event | pca_fixed | cusum025 | 0.005 | 0 | 0.58 | 0.07175 | 60.0 |
| c55fd493bcd26662 | common_event | pca_fixed | cusum050 | 0.05 | 0 | 0.725 | 0.10175000000000001 | 58.0 |
| c55fd493bcd26662 | common_event | pca_fixed | cusum050 | 0.005 | 0 | 0.36 | 0.037750000000000006 | 54.0 |
| c55fd493bcd26662 | common_event | pca_fixed | ewma005 | 0.05 | 0 | 0.8325 | 0.128 | 56.0 |
| c55fd493bcd26662 | common_event | pca_fixed | ewma005 | 0.005 | 0 | 0.315 | 0.0345 | 52.0 |
| c55fd493bcd26662 | common_event | pca_fixed | ewma020 | 0.05 | 0 | 0.575 | 0.065 | 119.5 |
| c55fd493bcd26662 | common_event | pca_fixed | ewma020 | 0.005 | 0 | 0.09 | 0.008 | 129.0 |
| c55fd493bcd26662 | common_event | pca_fixed | mean24 | 0.05 | 0 | 0.79 | 0.1075 | 56.0 |
| c55fd493bcd26662 | common_event | pca_fixed | mean24 | 0.005 | 0 | 0.235 | 0.02375 | 49.0 |
| c55fd493bcd26662 | common_event | pca_fixed | mean168 | 0.05 | 0 | 0.8875 | 0.16024999999999998 | 84.0 |
| c55fd493bcd26662 | common_event | pca_fixed | mean168 | 0.005 | 0 | 0.4825 | 0.057249999999999995 | 82.0 |
| c55fd493bcd26662 | common_event | pca_fixed | mean672 | 0.05 | 0 | 0.675 | 0.099 | 491.0 |
| c55fd493bcd26662 | common_event | pca_fixed | mean672 | 0.005 | 0 | 0.1775 | 0.01875 | 491.0 |
| c55fd493bcd26662 | common_event | pca_fixed | scan_multiscale | 0.05 | 0 | 0.9025 | 0.1505 | 61.0 |
| c55fd493bcd26662 | common_event | pca_fixed | scan_multiscale | 0.005 | 0 | 0.45 | 0.05025 | 61.0 |
| c55fd493bcd26662 | common_event | pca_fixed | mosum24 | 0.05 | 0 | 0.465 | 0.049749999999999996 | 171.0 |
| c55fd493bcd26662 | common_event | pca_fixed | mosum24 | 0.005 | 0 | 0.0775 | 0.006999999999999999 | 70.0 |
| c55fd493bcd26662 | common_event | pca_fixed | mosum168 | 0.05 | 0 | 0.655 | 0.09300000000000001 | 168.0 |
| c55fd493bcd26662 | common_event | pca_fixed | mosum168 | 0.005 | 0 | 0.1775 | 0.018500000000000003 | 159.5 |
| c55fd493bcd26662 | common_event | pca_fixed | ph_running | 0.05 | 0 | 0.7225 | 0.10550000000000001 | 77.5 |
| c55fd493bcd26662 | common_event | pca_fixed | ph_running | 0.005 | 0 | 0.1325 | 0.01375 | 99.0 |
| c55fd493bcd26662 | common_event | pca_fixed | clipped_cusum | 0.05 | 0 | 0.935 | 0.16675 | 56.0 |
| c55fd493bcd26662 | common_event | pca_fixed | clipped_cusum | 0.005 | 0 | 0.69 | 0.086 | 59.0 |
| c55fd493bcd26662 | local10 | raw | cusum025 | 0.05 | 0.4025 | 0.925 | 0.92 | 229.0 |
| c55fd493bcd26662 | local10 | raw | cusum025 | 0.005 | 0.045 | 0.7425 | 0.7425 | 339.0 |
| c55fd493bcd26662 | local10 | raw | cusum050 | 0.05 | 0.465 | 0.565 | 0.5475 | 233.0 |
| c55fd493bcd26662 | local10 | raw | cusum050 | 0.005 | 0.0725 | 0.29 | 0.2875 | 318.0 |
| c55fd493bcd26662 | local10 | raw | ewma005 | 0.05 | 0.5125 | 0.35 | 0.325 | 268.5 |
| c55fd493bcd26662 | local10 | raw | ewma005 | 0.005 | 0.08 | 0.07 | 0.065 | 340.5 |
| c55fd493bcd26662 | local10 | raw | ewma020 | 0.05 | 0.525 | 0.2825 | 0.1575 | 266.0 |
| c55fd493bcd26662 | local10 | raw | ewma020 | 0.005 | 0.025 | 0.0375 | 0.0275 | 449.0 |
| c55fd493bcd26662 | local10 | raw | mean24 | 0.05 | 0.505 | 0.245 | 0.195 | 295.0 |
| c55fd493bcd26662 | local10 | raw | mean24 | 0.005 | 0.0725 | 0.0475 | 0.0375 | 389.0 |
| c55fd493bcd26662 | local10 | raw | mean168 | 0.05 | 0.385 | 0.825 | 0.82 | 178.5 |
| c55fd493bcd26662 | local10 | raw | mean168 | 0.005 | 0.0125 | 0.31 | 0.3075 | 249.0 |
| c55fd493bcd26662 | local10 | raw | mean672 | 0.05 | 0.395 | 0.97 | 0.97 | 491.0 |
| c55fd493bcd26662 | local10 | raw | mean672 | 0.005 | 0.015 | 0.795 | 0.795 | 491.0 |
| c55fd493bcd26662 | local10 | raw | scan_multiscale | 0.05 | 0.4775 | 0.6775 | 0.67 | 294.5 |
| c55fd493bcd26662 | local10 | raw | scan_multiscale | 0.005 | 0.075 | 0.29 | 0.285 | 350.0 |
| c55fd493bcd26662 | local10 | raw | mosum24 | 0.05 | 0.4225 | 0.1825 | 0.035 | 318.5 |
| c55fd493bcd26662 | local10 | raw | mosum24 | 0.005 | 0.0525 | 0.015 | 0.0 |  |
| c55fd493bcd26662 | local10 | raw | mosum168 | 0.05 | 0.39 | 0.4025 | 0.3625 | 156.0 |
| c55fd493bcd26662 | local10 | raw | mosum168 | 0.005 | 0.01 | 0.075 | 0.0725 | 155.0 |
| c55fd493bcd26662 | local10 | raw | ph_running | 0.05 | 0.4775 | 0.7175 | 0.7175 | 247.0 |
| c55fd493bcd26662 | local10 | raw | ph_running | 0.005 | 0.07 | 0.385 | 0.385 | 369.0 |
| c55fd493bcd26662 | local10 | raw | clipped_cusum | 0.05 | 0.385 | 0.9325 | 0.9275 | 226.0 |
| c55fd493bcd26662 | local10 | raw | clipped_cusum | 0.005 | 0.045 | 0.745 | 0.745 | 323.5 |
| c55fd493bcd26662 | local10 | median | cusum025 | 0.05 | 0.2475 | 1 | 0.9875 | 72.0 |
| c55fd493bcd26662 | local10 | median | cusum025 | 0.005 | 0.005 | 0.995 | 0.995 | 111.5 |
| c55fd493bcd26662 | local10 | median | cusum050 | 0.05 | 0.3 | 0.995 | 0.965 | 78.0 |
| c55fd493bcd26662 | local10 | median | cusum050 | 0.005 | 0.015 | 0.955 | 0.9525 | 125.0 |
| c55fd493bcd26662 | local10 | median | ewma005 | 0.05 | 0.3 | 0.965 | 0.935 | 92.5 |
| c55fd493bcd26662 | local10 | median | ewma005 | 0.005 | 0.015 | 0.6325 | 0.6275 | 184.0 |
| c55fd493bcd26662 | local10 | median | ewma020 | 0.05 | 0.325 | 0.68 | 0.5425 | 238.0 |
| c55fd493bcd26662 | local10 | median | ewma020 | 0.005 | 0.04 | 0.1475 | 0.115 | 270.5 |
| c55fd493bcd26662 | local10 | median | mean24 | 0.05 | 0.27 | 0.8975 | 0.8425 | 112.0 |
| c55fd493bcd26662 | local10 | median | mean24 | 0.005 | 0.0175 | 0.455 | 0.445 | 240.0 |
| c55fd493bcd26662 | local10 | median | mean168 | 0.05 | 0.1875 | 0.9975 | 0.99 | 91.5 |
| c55fd493bcd26662 | local10 | median | mean168 | 0.005 | 0.0125 | 0.97 | 0.9675 | 120.0 |
| c55fd493bcd26662 | local10 | median | mean672 | 0.05 | 0.095 | 0.9975 | 0.9975 | 491.0 |
| c55fd493bcd26662 | local10 | median | mean672 | 0.005 | 0.0125 | 0.9825 | 0.9775 | 491.0 |
| c55fd493bcd26662 | local10 | median | scan_multiscale | 0.05 | 0.2475 | 0.9975 | 0.98 | 80.5 |
| c55fd493bcd26662 | local10 | median | scan_multiscale | 0.005 | 0.015 | 0.9775 | 0.9725 | 145.0 |
| c55fd493bcd26662 | local10 | median | mosum24 | 0.05 | 0.455 | 0.4 | 0.1175 | 48.0 |
| c55fd493bcd26662 | local10 | median | mosum24 | 0.005 | 0.04 | 0.04 | 0.0075 | 425.0 |
| c55fd493bcd26662 | local10 | median | mosum168 | 0.05 | 0.3075 | 0.8675 | 0.82 | 155.0 |
| c55fd493bcd26662 | local10 | median | mosum168 | 0.005 | 0.015 | 0.5975 | 0.5925 | 155.0 |
| c55fd493bcd26662 | local10 | median | ph_running | 0.05 | 0.205 | 0.95 | 0.9225 | 117.0 |
| c55fd493bcd26662 | local10 | median | ph_running | 0.005 | 0.0175 | 0.8325 | 0.8225 | 195.0 |
| c55fd493bcd26662 | local10 | median | clipped_cusum | 0.05 | 0.2325 | 1 | 0.9875 | 71.0 |
| c55fd493bcd26662 | local10 | median | clipped_cusum | 0.005 | 0.01 | 0.9925 | 0.9925 | 110.0 |
| c55fd493bcd26662 | local10 | leave_one_out | cusum025 | 0.05 | 0.2325 | 1 | 0.9875 | 72.0 |
| c55fd493bcd26662 | local10 | leave_one_out | cusum025 | 0.005 | 0.0075 | 0.9925 | 0.9925 | 112.0 |
| c55fd493bcd26662 | local10 | leave_one_out | cusum050 | 0.05 | 0.3175 | 0.995 | 0.975 | 80.0 |
| c55fd493bcd26662 | local10 | leave_one_out | cusum050 | 0.005 | 0.015 | 0.9575 | 0.955 | 126.0 |
| c55fd493bcd26662 | local10 | leave_one_out | ewma005 | 0.05 | 0.2775 | 0.9625 | 0.9225 | 87.0 |
| c55fd493bcd26662 | local10 | leave_one_out | ewma005 | 0.005 | 0.0175 | 0.6325 | 0.625 | 162.5 |
| c55fd493bcd26662 | local10 | leave_one_out | ewma020 | 0.05 | 0.3375 | 0.6775 | 0.5375 | 225.0 |
| c55fd493bcd26662 | local10 | leave_one_out | ewma020 | 0.005 | 0.0325 | 0.1525 | 0.125 | 272.5 |
| c55fd493bcd26662 | local10 | leave_one_out | mean24 | 0.05 | 0.29 | 0.8925 | 0.8425 | 114.0 |
| c55fd493bcd26662 | local10 | leave_one_out | mean24 | 0.005 | 0.0275 | 0.465 | 0.45 | 227.5 |
| c55fd493bcd26662 | local10 | leave_one_out | mean168 | 0.05 | 0.1975 | 0.9975 | 0.99 | 93.0 |
| c55fd493bcd26662 | local10 | leave_one_out | mean168 | 0.005 | 0.015 | 0.9675 | 0.965 | 124.0 |
| c55fd493bcd26662 | local10 | leave_one_out | mean672 | 0.05 | 0.09 | 0.9975 | 0.9975 | 491.0 |
| c55fd493bcd26662 | local10 | leave_one_out | mean672 | 0.005 | 0.0075 | 0.975 | 0.9725 | 491.0 |
| c55fd493bcd26662 | local10 | leave_one_out | scan_multiscale | 0.05 | 0.2525 | 1 | 0.98 | 79.5 |
| c55fd493bcd26662 | local10 | leave_one_out | scan_multiscale | 0.005 | 0.015 | 0.9775 | 0.9725 | 141.0 |
| c55fd493bcd26662 | local10 | leave_one_out | mosum24 | 0.05 | 0.4975 | 0.4175 | 0.105 | 22.5 |
| c55fd493bcd26662 | local10 | leave_one_out | mosum24 | 0.005 | 0.045 | 0.0475 | 0.01 | 222.5 |
| c55fd493bcd26662 | local10 | leave_one_out | mosum168 | 0.05 | 0.29 | 0.8525 | 0.8 | 155.0 |
| c55fd493bcd26662 | local10 | leave_one_out | mosum168 | 0.005 | 0.0125 | 0.565 | 0.56 | 155.0 |
| c55fd493bcd26662 | local10 | leave_one_out | ph_running | 0.05 | 0.2025 | 0.95 | 0.9125 | 122.0 |
| c55fd493bcd26662 | local10 | leave_one_out | ph_running | 0.005 | 0.0225 | 0.82 | 0.81 | 194.0 |
| c55fd493bcd26662 | local10 | leave_one_out | clipped_cusum | 0.05 | 0.2325 | 1 | 0.99 | 71.0 |
| c55fd493bcd26662 | local10 | leave_one_out | clipped_cusum | 0.005 | 0.0075 | 0.9925 | 0.9925 | 110.0 |
| c55fd493bcd26662 | local10 | pca_fixed | cusum025 | 0.05 | 0.2125 | 1 | 0.99 | 55.0 |
| c55fd493bcd26662 | local10 | pca_fixed | cusum025 | 0.005 | 0.015 | 1 | 1.0 | 78.5 |
| c55fd493bcd26662 | local10 | pca_fixed | cusum050 | 0.05 | 0.32 | 1 | 0.9775 | 65.0 |
| c55fd493bcd26662 | local10 | pca_fixed | cusum050 | 0.005 | 0.025 | 0.995 | 0.995 | 93.0 |
| c55fd493bcd26662 | local10 | pca_fixed | ewma005 | 0.05 | 0.255 | 0.9875 | 0.965 | 73.0 |
| c55fd493bcd26662 | local10 | pca_fixed | ewma005 | 0.005 | 0.0225 | 0.8075 | 0.8075 | 154.0 |
| c55fd493bcd26662 | local10 | pca_fixed | ewma020 | 0.05 | 0.3725 | 0.7325 | 0.5925 | 210.0 |
| c55fd493bcd26662 | local10 | pca_fixed | ewma020 | 0.005 | 0.0475 | 0.17 | 0.13 | 271.5 |
| c55fd493bcd26662 | local10 | pca_fixed | mean24 | 0.05 | 0.3125 | 0.9475 | 0.9175 | 95.0 |
| c55fd493bcd26662 | local10 | pca_fixed | mean24 | 0.005 | 0.0275 | 0.5875 | 0.5775 | 206.0 |
| c55fd493bcd26662 | local10 | pca_fixed | mean168 | 0.05 | 0.1875 | 1 | 0.995 | 76.0 |
| c55fd493bcd26662 | local10 | pca_fixed | mean168 | 0.005 | 0.0125 | 1 | 1.0 | 100.5 |
| c55fd493bcd26662 | local10 | pca_fixed | mean672 | 0.05 | 0.1175 | 1 | 1.0 | 491.0 |
| c55fd493bcd26662 | local10 | pca_fixed | mean672 | 0.005 | 0.0075 | 1 | 1.0 | 491.0 |
| c55fd493bcd26662 | local10 | pca_fixed | scan_multiscale | 0.05 | 0.28 | 1 | 0.98 | 63.0 |
| c55fd493bcd26662 | local10 | pca_fixed | scan_multiscale | 0.005 | 0.025 | 1 | 0.9975 | 98.0 |
| c55fd493bcd26662 | local10 | pca_fixed | mosum24 | 0.05 | 0.4375 | 0.4375 | 0.1 | 21.0 |
| c55fd493bcd26662 | local10 | pca_fixed | mosum24 | 0.005 | 0.0425 | 0.0575 | 0.015 | 24.0 |
| c55fd493bcd26662 | local10 | pca_fixed | mosum168 | 0.05 | 0.3225 | 0.985 | 0.9825 | 155.0 |
| c55fd493bcd26662 | local10 | pca_fixed | mosum168 | 0.005 | 0.03 | 0.8975 | 0.8975 | 155.0 |
| c55fd493bcd26662 | local10 | pca_fixed | ph_running | 0.05 | 0.1625 | 1 | 1.0 | 88.0 |
| c55fd493bcd26662 | local10 | pca_fixed | ph_running | 0.005 | 0.01 | 0.9925 | 0.9925 | 141.0 |
| c55fd493bcd26662 | local10 | pca_fixed | clipped_cusum | 0.05 | 0.1925 | 1 | 0.9925 | 53.0 |
| c55fd493bcd26662 | local10 | pca_fixed | clipped_cusum | 0.005 | 0.02 | 1 | 1.0 | 76.0 |
| c55fd493bcd26662 | null | raw | cusum025 | 0.05 | 0.526 | 0.1365 |  |  |
| c55fd493bcd26662 | null | raw | cusum025 | 0.005 | 0.059 | 0.0185 |  |  |
| c55fd493bcd26662 | null | raw | cusum050 | 0.05 | 0.4995 | 0.1345 |  |  |
| c55fd493bcd26662 | null | raw | cusum050 | 0.005 | 0.057 | 0.0215 |  |  |
| c55fd493bcd26662 | null | raw | ewma005 | 0.05 | 0.536 | 0.1465 |  |  |
| c55fd493bcd26662 | null | raw | ewma005 | 0.005 | 0.0575 | 0.024 |  |  |
| c55fd493bcd26662 | null | raw | ewma020 | 0.05 | 0.5545 | 0.2015 |  |  |
| c55fd493bcd26662 | null | raw | ewma020 | 0.005 | 0.0425 | 0.0235 |  |  |
| c55fd493bcd26662 | null | raw | mean24 | 0.05 | 0.562 | 0.148 |  |  |
| c55fd493bcd26662 | null | raw | mean24 | 0.005 | 0.042 | 0.0215 |  |  |
| c55fd493bcd26662 | null | raw | mean168 | 0.05 | 0.5445 | 0.1365 |  |  |
| c55fd493bcd26662 | null | raw | mean168 | 0.005 | 0.0425 | 0.012 |  |  |
| c55fd493bcd26662 | null | raw | mean672 | 0.05 | 0.544 | 0.137 |  |  |
| c55fd493bcd26662 | null | raw | mean672 | 0.005 | 0.065 | 0.0215 |  |  |
| c55fd493bcd26662 | null | raw | scan_multiscale | 0.05 | 0.5715 | 0.1435 |  |  |
| c55fd493bcd26662 | null | raw | scan_multiscale | 0.005 | 0.044 | 0.021 |  |  |
| c55fd493bcd26662 | null | raw | mosum24 | 0.05 | 0.516 | 0.1805 |  |  |
| c55fd493bcd26662 | null | raw | mosum24 | 0.005 | 0.033 | 0.018 |  |  |
| c55fd493bcd26662 | null | raw | mosum168 | 0.05 | 0.557 | 0.162 |  |  |
| c55fd493bcd26662 | null | raw | mosum168 | 0.005 | 0.0415 | 0.0165 |  |  |
| c55fd493bcd26662 | null | raw | ph_running | 0.05 | 0.5165 | 0.1525 |  |  |
| c55fd493bcd26662 | null | raw | ph_running | 0.005 | 0.046 | 0.018 |  |  |
| c55fd493bcd26662 | null | raw | clipped_cusum | 0.05 | 0.5135 | 0.134 |  |  |
| c55fd493bcd26662 | null | raw | clipped_cusum | 0.005 | 0.0585 | 0.0175 |  |  |
| c55fd493bcd26662 | null | median | cusum025 | 0.05 | 0.492 | 0.381 |  |  |
| c55fd493bcd26662 | null | median | cusum025 | 0.005 | 0.049 | 0.046 |  |  |
| c55fd493bcd26662 | null | median | cusum050 | 0.05 | 0.493 | 0.3915 |  |  |
| c55fd493bcd26662 | null | median | cusum050 | 0.005 | 0.0455 | 0.043 |  |  |
| c55fd493bcd26662 | null | median | ewma005 | 0.05 | 0.501 | 0.3985 |  |  |
| c55fd493bcd26662 | null | median | ewma005 | 0.005 | 0.052 | 0.05 |  |  |
| c55fd493bcd26662 | null | median | ewma020 | 0.05 | 0.5025 | 0.4065 |  |  |
| c55fd493bcd26662 | null | median | ewma020 | 0.005 | 0.0585 | 0.056 |  |  |
| c55fd493bcd26662 | null | median | mean24 | 0.05 | 0.482 | 0.388 |  |  |
| c55fd493bcd26662 | null | median | mean24 | 0.005 | 0.047 | 0.0465 |  |  |
| c55fd493bcd26662 | null | median | mean168 | 0.05 | 0.4745 | 0.3585 |  |  |
| c55fd493bcd26662 | null | median | mean168 | 0.005 | 0.035 | 0.0325 |  |  |
| c55fd493bcd26662 | null | median | mean672 | 0.05 | 0.474 | 0.3635 |  |  |
| c55fd493bcd26662 | null | median | mean672 | 0.005 | 0.0415 | 0.0385 |  |  |
| c55fd493bcd26662 | null | median | scan_multiscale | 0.05 | 0.476 | 0.3815 |  |  |
| c55fd493bcd26662 | null | median | scan_multiscale | 0.005 | 0.0455 | 0.0445 |  |  |
| c55fd493bcd26662 | null | median | mosum24 | 0.05 | 0.536 | 0.3845 |  |  |
| c55fd493bcd26662 | null | median | mosum24 | 0.005 | 0.051 | 0.048 |  |  |
| c55fd493bcd26662 | null | median | mosum168 | 0.05 | 0.4735 | 0.341 |  |  |
| c55fd493bcd26662 | null | median | mosum168 | 0.005 | 0.037 | 0.0345 |  |  |
| c55fd493bcd26662 | null | median | ph_running | 0.05 | 0.524 | 0.377 |  |  |
| c55fd493bcd26662 | null | median | ph_running | 0.005 | 0.0445 | 0.0385 |  |  |
| c55fd493bcd26662 | null | median | clipped_cusum | 0.05 | 0.5005 | 0.387 |  |  |
| c55fd493bcd26662 | null | median | clipped_cusum | 0.005 | 0.0465 | 0.043 |  |  |
| c55fd493bcd26662 | null | leave_one_out | cusum025 | 0.05 | 0.482 | 0.368 |  |  |
| c55fd493bcd26662 | null | leave_one_out | cusum025 | 0.005 | 0.0475 | 0.0445 |  |  |
| c55fd493bcd26662 | null | leave_one_out | cusum050 | 0.05 | 0.4945 | 0.3905 |  |  |
| c55fd493bcd26662 | null | leave_one_out | cusum050 | 0.005 | 0.0425 | 0.041 |  |  |
| c55fd493bcd26662 | null | leave_one_out | ewma005 | 0.05 | 0.511 | 0.4085 |  |  |
| c55fd493bcd26662 | null | leave_one_out | ewma005 | 0.005 | 0.0545 | 0.0525 |  |  |
| c55fd493bcd26662 | null | leave_one_out | ewma020 | 0.05 | 0.521 | 0.412 |  |  |
| c55fd493bcd26662 | null | leave_one_out | ewma020 | 0.005 | 0.0565 | 0.0545 |  |  |
| c55fd493bcd26662 | null | leave_one_out | mean24 | 0.05 | 0.47 | 0.374 |  |  |
| c55fd493bcd26662 | null | leave_one_out | mean24 | 0.005 | 0.0515 | 0.051 |  |  |
| c55fd493bcd26662 | null | leave_one_out | mean168 | 0.05 | 0.487 | 0.361 |  |  |
| c55fd493bcd26662 | null | leave_one_out | mean168 | 0.005 | 0.037 | 0.034 |  |  |
| c55fd493bcd26662 | null | leave_one_out | mean672 | 0.05 | 0.47 | 0.347 |  |  |
| c55fd493bcd26662 | null | leave_one_out | mean672 | 0.005 | 0.0365 | 0.0335 |  |  |
| c55fd493bcd26662 | null | leave_one_out | scan_multiscale | 0.05 | 0.4825 | 0.3765 |  |  |
| c55fd493bcd26662 | null | leave_one_out | scan_multiscale | 0.005 | 0.0445 | 0.0435 |  |  |
| c55fd493bcd26662 | null | leave_one_out | mosum24 | 0.05 | 0.533 | 0.367 |  |  |
| c55fd493bcd26662 | null | leave_one_out | mosum24 | 0.005 | 0.0535 | 0.0475 |  |  |
| c55fd493bcd26662 | null | leave_one_out | mosum168 | 0.05 | 0.4545 | 0.32 |  |  |
| c55fd493bcd26662 | null | leave_one_out | mosum168 | 0.005 | 0.033 | 0.0315 |  |  |
| c55fd493bcd26662 | null | leave_one_out | ph_running | 0.05 | 0.5205 | 0.366 |  |  |
| c55fd493bcd26662 | null | leave_one_out | ph_running | 0.005 | 0.0415 | 0.035 |  |  |
| c55fd493bcd26662 | null | leave_one_out | clipped_cusum | 0.05 | 0.4915 | 0.3745 |  |  |
| c55fd493bcd26662 | null | leave_one_out | clipped_cusum | 0.005 | 0.046 | 0.0425 |  |  |
| c55fd493bcd26662 | null | pca_fixed | cusum025 | 0.05 | 0.521 | 0.4255 |  |  |
| c55fd493bcd26662 | null | pca_fixed | cusum025 | 0.005 | 0.054 | 0.0535 |  |  |
| c55fd493bcd26662 | null | pca_fixed | cusum050 | 0.05 | 0.532 | 0.428 |  |  |
| c55fd493bcd26662 | null | pca_fixed | cusum050 | 0.005 | 0.06 | 0.058 |  |  |
| c55fd493bcd26662 | null | pca_fixed | ewma005 | 0.05 | 0.53 | 0.423 |  |  |
| c55fd493bcd26662 | null | pca_fixed | ewma005 | 0.005 | 0.065 | 0.0625 |  |  |
| c55fd493bcd26662 | null | pca_fixed | ewma020 | 0.05 | 0.556 | 0.444 |  |  |
| c55fd493bcd26662 | null | pca_fixed | ewma020 | 0.005 | 0.065 | 0.0625 |  |  |
| c55fd493bcd26662 | null | pca_fixed | mean24 | 0.05 | 0.5525 | 0.4435 |  |  |
| c55fd493bcd26662 | null | pca_fixed | mean24 | 0.005 | 0.0595 | 0.0585 |  |  |
| c55fd493bcd26662 | null | pca_fixed | mean168 | 0.05 | 0.51 | 0.43 |  |  |
| c55fd493bcd26662 | null | pca_fixed | mean168 | 0.005 | 0.0465 | 0.0455 |  |  |
| c55fd493bcd26662 | null | pca_fixed | mean672 | 0.05 | 0.4965 | 0.4175 |  |  |
| c55fd493bcd26662 | null | pca_fixed | mean672 | 0.005 | 0.0505 | 0.05 |  |  |
| c55fd493bcd26662 | null | pca_fixed | scan_multiscale | 0.05 | 0.5595 | 0.4435 |  |  |
| c55fd493bcd26662 | null | pca_fixed | scan_multiscale | 0.005 | 0.0665 | 0.064 |  |  |
| c55fd493bcd26662 | null | pca_fixed | mosum24 | 0.05 | 0.5155 | 0.405 |  |  |
| c55fd493bcd26662 | null | pca_fixed | mosum24 | 0.005 | 0.0575 | 0.055 |  |  |
| c55fd493bcd26662 | null | pca_fixed | mosum168 | 0.05 | 0.5185 | 0.4055 |  |  |
| c55fd493bcd26662 | null | pca_fixed | mosum168 | 0.005 | 0.046 | 0.044 |  |  |
| c55fd493bcd26662 | null | pca_fixed | ph_running | 0.05 | 0.5205 | 0.422 |  |  |
| c55fd493bcd26662 | null | pca_fixed | ph_running | 0.005 | 0.06 | 0.0575 |  |  |
| c55fd493bcd26662 | null | pca_fixed | clipped_cusum | 0.05 | 0.5135 | 0.4175 |  |  |
| c55fd493bcd26662 | null | pca_fixed | clipped_cusum | 0.005 | 0.052 | 0.0515 |  |  |
| c55fd493bcd26662 | mass60 | raw | cusum025 | 0.05 | 0.2125 | 0.9925 | 0.8841666666666665 | 217.0 |
| c55fd493bcd26662 | mass60 | raw | cusum025 | 0.005 | 0.025 | 0.9625 | 0.68875 | 320.0 |
| c55fd493bcd26662 | mass60 | raw | cusum050 | 0.05 | 0.1975 | 0.8275 | 0.5583333333333332 | 253.0 |
| c55fd493bcd26662 | mass60 | raw | cusum050 | 0.005 | 0.0175 | 0.575 | 0.2816666666666666 | 321.5 |
| c55fd493bcd26662 | mass60 | raw | ewma005 | 0.05 | 0.2 | 0.645 | 0.3079166666666666 | 244.0 |
| c55fd493bcd26662 | mass60 | raw | ewma005 | 0.005 | 0.0175 | 0.185 | 0.05416666666666666 | 273.0 |
| c55fd493bcd26662 | mass60 | raw | ewma020 | 0.05 | 0.21 | 0.495 | 0.1745833333333333 | 242.0 |
| c55fd493bcd26662 | mass60 | raw | ewma020 | 0.005 | 0.0225 | 0.0975 | 0.024583333333333332 | 295.0 |
| c55fd493bcd26662 | mass60 | raw | mean24 | 0.05 | 0.2225 | 0.51 | 0.2175 | 243.5 |
| c55fd493bcd26662 | mass60 | raw | mean24 | 0.005 | 0.01 | 0.0625 | 0.0225 | 242.5 |
| c55fd493bcd26662 | mass60 | raw | mean168 | 0.05 | 0.1975 | 0.985 | 0.7908333333333334 | 172.5 |
| c55fd493bcd26662 | mass60 | raw | mean168 | 0.005 | 0.0075 | 0.785 | 0.33 | 259.0 |
| c55fd493bcd26662 | mass60 | raw | mean672 | 0.05 | 0.16 | 1 | 0.9679166666666665 | 491.0 |
| c55fd493bcd26662 | mass60 | raw | mean672 | 0.005 | 0.01 | 0.985 | 0.7770833333333335 | 491.0 |
| c55fd493bcd26662 | mass60 | raw | scan_multiscale | 0.05 | 0.2425 | 0.9575 | 0.64125 | 284.0 |
| c55fd493bcd26662 | mass60 | raw | scan_multiscale | 0.005 | 0.015 | 0.74 | 0.28291666666666665 | 332.0 |
| c55fd493bcd26662 | mass60 | raw | mosum24 | 0.05 | 0.19 | 0.2 | 0.04958333333333333 | 138.0 |
| c55fd493bcd26662 | mass60 | raw | mosum24 | 0.005 | 0.0075 | 0.0175 | 0.0008333333333333333 | 11.5 |
| c55fd493bcd26662 | mass60 | raw | mosum168 | 0.05 | 0.1875 | 0.7125 | 0.35875 | 155.0 |
| c55fd493bcd26662 | mass60 | raw | mosum168 | 0.005 | 0.0075 | 0.31 | 0.09 | 158.5 |
| c55fd493bcd26662 | mass60 | raw | ph_running | 0.05 | 0.2125 | 0.9475 | 0.7 | 245.0 |
| c55fd493bcd26662 | mass60 | raw | ph_running | 0.005 | 0.0225 | 0.7425 | 0.3825 | 344.5 |
| c55fd493bcd26662 | mass60 | raw | clipped_cusum | 0.05 | 0.2 | 0.9925 | 0.8883333333333334 | 215.5 |
| c55fd493bcd26662 | mass60 | raw | clipped_cusum | 0.005 | 0.0325 | 0.965 | 0.7133333333333333 | 317.0 |
| c55fd493bcd26662 | mass60 | median | cusum025 | 0.05 | 0.0575 | 1 | 0.64125 | 203.0 |
| c55fd493bcd26662 | mass60 | median | cusum025 | 0.005 | 0.0075 | 0.97 | 0.44958333333333333 | 290.0 |
| c55fd493bcd26662 | mass60 | median | cusum050 | 0.05 | 0.08 | 0.94 | 0.34875 | 227.0 |
| c55fd493bcd26662 | mass60 | median | cusum050 | 0.005 | 0.0025 | 0.61 | 0.15166666666666667 | 284.0 |
| c55fd493bcd26662 | mass60 | median | ewma005 | 0.05 | 0.09 | 0.9025 | 0.30416666666666664 | 228.0 |
| c55fd493bcd26662 | mass60 | median | ewma005 | 0.005 | 0.0075 | 0.2675 | 0.04958333333333333 | 270.0 |
| c55fd493bcd26662 | mass60 | median | ewma020 | 0.05 | 0.09 | 0.6025 | 0.12333333333333332 | 226.0 |
| c55fd493bcd26662 | mass60 | median | ewma020 | 0.005 | 0.005 | 0.1025 | 0.016666666666666666 | 213.5 |
| c55fd493bcd26662 | mass60 | median | mean24 | 0.05 | 0.085 | 0.7875 | 0.21083333333333332 | 233.5 |
| c55fd493bcd26662 | mass60 | median | mean24 | 0.005 | 0.0075 | 0.205 | 0.03375 | 247.0 |
| c55fd493bcd26662 | mass60 | median | mean168 | 0.05 | 0.0425 | 1 | 0.68 | 173.0 |
| c55fd493bcd26662 | mass60 | median | mean168 | 0.005 | 0.01 | 0.9575 | 0.3491666666666666 | 241.5 |
| c55fd493bcd26662 | mass60 | median | mean672 | 0.05 | 0 | 1 | 0.7516666666666666 | 491.0 |
| c55fd493bcd26662 | mass60 | median | mean672 | 0.005 | 0 | 0.9975 | 0.5645833333333333 | 491.0 |
| c55fd493bcd26662 | mass60 | median | scan_multiscale | 0.05 | 0.08 | 0.9975 | 0.5716666666666667 | 274.0 |
| c55fd493bcd26662 | mass60 | median | scan_multiscale | 0.005 | 0.0075 | 0.8375 | 0.2825 | 328.0 |
| c55fd493bcd26662 | mass60 | median | mosum24 | 0.05 | 0.19 | 0.4 | 0.04833333333333333 | 226.5 |
| c55fd493bcd26662 | mass60 | median | mosum24 | 0.005 | 0.015 | 0.0375 | 0.00375 | 218.0 |
| c55fd493bcd26662 | mass60 | median | mosum168 | 0.05 | 0.12 | 0.885 | 0.29375 | 160.0 |
| c55fd493bcd26662 | mass60 | median | mosum168 | 0.005 | 0.0125 | 0.415 | 0.08375 | 160.0 |
| c55fd493bcd26662 | mass60 | median | ph_running | 0.05 | 0.01 | 0.995 | 0.5041666666666667 | 238.0 |
| c55fd493bcd26662 | mass60 | median | ph_running | 0.005 | 0 | 0.8575 | 0.255 | 333.0 |
| c55fd493bcd26662 | mass60 | median | clipped_cusum | 0.05 | 0.0525 | 1 | 0.6395833333333334 | 197.0 |
| c55fd493bcd26662 | mass60 | median | clipped_cusum | 0.005 | 0.01 | 0.975 | 0.45833333333333326 | 280.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | cusum025 | 0.05 | 0.0575 | 1 | 0.6533333333333334 | 196.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | cusum025 | 0.005 | 0.005 | 0.985 | 0.4770833333333333 | 281.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | cusum050 | 0.05 | 0.0925 | 0.95 | 0.3741666666666667 | 226.5 |
| c55fd493bcd26662 | mass60 | leave_one_out | cusum050 | 0.005 | 0.0025 | 0.615 | 0.16375 | 285.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | ewma005 | 0.05 | 0.09 | 0.9175 | 0.32625 | 231.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | ewma005 | 0.005 | 0.01 | 0.3175 | 0.06041666666666666 | 262.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | ewma020 | 0.05 | 0.0775 | 0.635 | 0.13625 | 249.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | ewma020 | 0.005 | 0.0075 | 0.1 | 0.01625 | 230.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | mean24 | 0.05 | 0.0825 | 0.8125 | 0.23125 | 243.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | mean24 | 0.005 | 0.0075 | 0.2225 | 0.03958333333333333 | 275.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | mean168 | 0.05 | 0.0425 | 1 | 0.6891666666666667 | 170.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | mean168 | 0.005 | 0.0075 | 0.9575 | 0.36875 | 237.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | mean672 | 0.05 | 0 | 1 | 0.7429166666666666 | 491.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | mean672 | 0.005 | 0 | 0.9975 | 0.5620833333333334 | 491.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | scan_multiscale | 0.05 | 0.085 | 1 | 0.6045833333333334 | 264.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | scan_multiscale | 0.005 | 0.005 | 0.905 | 0.3275 | 327.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | mosum24 | 0.05 | 0.195 | 0.39 | 0.04625 | 215.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | mosum24 | 0.005 | 0.0175 | 0.0375 | 0.003333333333333333 | 220.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | mosum168 | 0.05 | 0.145 | 0.885 | 0.295 | 159.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | mosum168 | 0.005 | 0.0125 | 0.415 | 0.08541666666666665 | 159.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | ph_running | 0.05 | 0.0075 | 1 | 0.5083333333333333 | 237.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | ph_running | 0.005 | 0 | 0.8575 | 0.26249999999999996 | 332.0 |
| c55fd493bcd26662 | mass60 | leave_one_out | clipped_cusum | 0.05 | 0.05 | 1 | 0.6541666666666666 | 190.5 |
| c55fd493bcd26662 | mass60 | leave_one_out | clipped_cusum | 0.005 | 0.005 | 0.9875 | 0.48625 | 279.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | cusum025 | 0.05 | 0.045 | 0.9975 | 0.8383333333333334 | 136.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | cusum025 | 0.005 | 0.005 | 0.985 | 0.7316666666666666 | 193.5 |
| c55fd493bcd26662 | mass60 | pca_fixed | cusum050 | 0.05 | 0.0625 | 0.97 | 0.5325 | 208.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | cusum050 | 0.005 | 0.01 | 0.77 | 0.2920833333333333 | 254.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | ewma005 | 0.05 | 0.07 | 0.96 | 0.54625 | 172.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | ewma005 | 0.005 | 0.0125 | 0.7325 | 0.21625 | 251.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | ewma020 | 0.05 | 0.085 | 0.77 | 0.20666666666666664 | 219.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | ewma020 | 0.005 | 0.0025 | 0.195 | 0.032916666666666664 | 272.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | mean24 | 0.05 | 0.07 | 0.9425 | 0.4408333333333333 | 202.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | mean24 | 0.005 | 0.01 | 0.505 | 0.11125 | 259.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | mean168 | 0.05 | 0.03 | 1 | 0.8691666666666668 | 136.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | mean168 | 0.005 | 0.005 | 0.98 | 0.67625 | 162.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | mean672 | 0.05 | 0 | 1 | 0.935 | 491.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | mean672 | 0.005 | 0 | 0.9975 | 0.8108333333333333 | 491.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | scan_multiscale | 0.05 | 0.07 | 1 | 0.7816666666666667 | 163.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | scan_multiscale | 0.005 | 0.0125 | 0.97 | 0.6258333333333332 | 242.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | mosum24 | 0.05 | 0.17 | 0.4775 | 0.065 | 157.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | mosum24 | 0.005 | 0.02 | 0.0675 | 0.007083333333333333 | 175.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | mosum168 | 0.05 | 0.1425 | 0.97 | 0.53375 | 155.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | mosum168 | 0.005 | 0.01 | 0.7375 | 0.2475 | 155.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | ph_running | 0.05 | 0.005 | 1 | 0.7620833333333334 | 181.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | ph_running | 0.005 | 0 | 0.9575 | 0.5333333333333333 | 269.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | clipped_cusum | 0.05 | 0.0475 | 0.9975 | 0.84125 | 135.0 |
| c55fd493bcd26662 | mass60 | pca_fixed | clipped_cusum | 0.005 | 0.0075 | 0.9825 | 0.7375 | 189.0 |
| c55fd493bcd26662 | mass100 | raw | cusum025 | 0.05 | 0 | 1 | 0.8817499999999999 | 223.0 |
| c55fd493bcd26662 | mass100 | raw | cusum025 | 0.005 | 0 | 0.9875 | 0.67025 | 308.0 |
| c55fd493bcd26662 | mass100 | raw | cusum050 | 0.05 | 0 | 0.8425 | 0.5425 | 245.0 |
| c55fd493bcd26662 | mass100 | raw | cusum050 | 0.005 | 0 | 0.615 | 0.29175 | 309.0 |
| c55fd493bcd26662 | mass100 | raw | ewma005 | 0.05 | 0 | 0.7575 | 0.31425000000000003 | 249.0 |
| c55fd493bcd26662 | mass100 | raw | ewma005 | 0.005 | 0 | 0.23 | 0.055749999999999994 | 250.0 |
| c55fd493bcd26662 | mass100 | raw | ewma020 | 0.05 | 0 | 0.565 | 0.17575000000000002 | 250.0 |
| c55fd493bcd26662 | mass100 | raw | ewma020 | 0.005 | 0 | 0.1125 | 0.02075 | 244.0 |
| c55fd493bcd26662 | mass100 | raw | mean24 | 0.05 | 0 | 0.5575 | 0.214 | 249.0 |
| c55fd493bcd26662 | mass100 | raw | mean24 | 0.005 | 0 | 0.11 | 0.030750000000000003 | 243.0 |
| c55fd493bcd26662 | mass100 | raw | mean168 | 0.05 | 0 | 0.9975 | 0.7709999999999999 | 173.5 |
| c55fd493bcd26662 | mass100 | raw | mean168 | 0.005 | 0 | 0.84 | 0.33 | 253.5 |
| c55fd493bcd26662 | mass100 | raw | mean672 | 0.05 | 0 | 1 | 0.96575 | 491.0 |
| c55fd493bcd26662 | mass100 | raw | mean672 | 0.005 | 0 | 1 | 0.7765000000000001 | 491.0 |
| c55fd493bcd26662 | mass100 | raw | scan_multiscale | 0.05 | 0 | 0.995 | 0.635 | 277.0 |
| c55fd493bcd26662 | mass100 | raw | scan_multiscale | 0.005 | 0 | 0.89 | 0.28925 | 323.0 |
| c55fd493bcd26662 | mass100 | raw | mosum24 | 0.05 | 0 | 0.17 | 0.03875 | 228.0 |
| c55fd493bcd26662 | mass100 | raw | mosum24 | 0.005 | 0 | 0.02 | 0.0045 | 87.0 |
| c55fd493bcd26662 | mass100 | raw | mosum168 | 0.05 | 0 | 0.77 | 0.35924999999999996 | 156.0 |
| c55fd493bcd26662 | mass100 | raw | mosum168 | 0.005 | 0 | 0.41 | 0.094 | 157.0 |
| c55fd493bcd26662 | mass100 | raw | ph_running | 0.05 | 0 | 0.965 | 0.7142500000000002 | 249.0 |
| c55fd493bcd26662 | mass100 | raw | ph_running | 0.005 | 0 | 0.83 | 0.38075000000000003 | 331.0 |
| c55fd493bcd26662 | mass100 | raw | clipped_cusum | 0.05 | 0 | 0.9975 | 0.8859999999999999 | 221.0 |
| c55fd493bcd26662 | mass100 | raw | clipped_cusum | 0.005 | 0 | 0.9875 | 0.6915 | 305.0 |
| c55fd493bcd26662 | mass100 | median | cusum025 | 0.05 | 0 | 0.5175 | 0.07225 | 303.0 |
| c55fd493bcd26662 | mass100 | median | cusum025 | 0.005 | 0 | 0.115 | 0.011500000000000002 | 341.5 |
| c55fd493bcd26662 | mass100 | median | cusum050 | 0.05 | 0 | 0.3825 | 0.0385 | 280.5 |
| c55fd493bcd26662 | mass100 | median | cusum050 | 0.005 | 0 | 0.065 | 0.005250000000000001 | 304.0 |
| c55fd493bcd26662 | mass100 | median | ewma005 | 0.05 | 0 | 0.3925 | 0.0385 | 258.0 |
| c55fd493bcd26662 | mass100 | median | ewma005 | 0.005 | 0 | 0.045 | 0.0027500000000000003 | 207.0 |
| c55fd493bcd26662 | mass100 | median | ewma020 | 0.05 | 0 | 0.3625 | 0.0325 | 253.5 |
| c55fd493bcd26662 | mass100 | median | ewma020 | 0.005 | 0 | 0.05 | 0.0034999999999999996 | 280.5 |
| c55fd493bcd26662 | mass100 | median | mean24 | 0.05 | 0 | 0.3575 | 0.03375 | 254.0 |
| c55fd493bcd26662 | mass100 | median | mean24 | 0.005 | 0 | 0.05 | 0.0032500000000000003 | 250.0 |
| c55fd493bcd26662 | mass100 | median | mean168 | 0.05 | 0 | 0.545 | 0.08074999999999999 | 266.0 |
| c55fd493bcd26662 | mass100 | median | mean168 | 0.005 | 0 | 0.09 | 0.00875 | 271.0 |
| c55fd493bcd26662 | mass100 | median | mean672 | 0.05 | 0 | 0.73 | 0.128 | 491.0 |
| c55fd493bcd26662 | mass100 | median | mean672 | 0.005 | 0 | 0.2025 | 0.024000000000000004 | 491.0 |
| c55fd493bcd26662 | mass100 | median | scan_multiscale | 0.05 | 0 | 0.3625 | 0.03900000000000001 | 268.5 |
| c55fd493bcd26662 | mass100 | median | scan_multiscale | 0.005 | 0 | 0.05 | 0.00375 | 343.0 |
| c55fd493bcd26662 | mass100 | median | mosum24 | 0.05 | 0 | 0.3575 | 0.035750000000000004 | 253.0 |
| c55fd493bcd26662 | mass100 | median | mosum24 | 0.005 | 0 | 0.03 | 0.0027500000000000003 | 75.0 |
| c55fd493bcd26662 | mass100 | median | mosum168 | 0.05 | 0 | 0.3575 | 0.04825 | 262.0 |
| c55fd493bcd26662 | mass100 | median | mosum168 | 0.005 | 0 | 0.0325 | 0.0032500000000000003 | 200.0 |
| c55fd493bcd26662 | mass100 | median | ph_running | 0.05 | 0 | 0.51 | 0.07775 | 319.0 |
| c55fd493bcd26662 | mass100 | median | ph_running | 0.005 | 0 | 0.1175 | 0.013000000000000001 | 411.5 |
| c55fd493bcd26662 | mass100 | median | clipped_cusum | 0.05 | 0 | 0.5275 | 0.0735 | 293.0 |
| c55fd493bcd26662 | mass100 | median | clipped_cusum | 0.005 | 0 | 0.1275 | 0.01325 | 328.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | cusum025 | 0.05 | 0 | 0.525 | 0.079 | 307.5 |
| c55fd493bcd26662 | mass100 | leave_one_out | cusum025 | 0.005 | 0 | 0.1175 | 0.01325 | 306.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | cusum050 | 0.05 | 0 | 0.42 | 0.044500000000000005 | 276.5 |
| c55fd493bcd26662 | mass100 | leave_one_out | cusum050 | 0.005 | 0 | 0.075 | 0.00625 | 285.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | ewma005 | 0.05 | 0 | 0.405 | 0.0415 | 273.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | ewma005 | 0.005 | 0 | 0.0425 | 0.003 | 210.5 |
| c55fd493bcd26662 | mass100 | leave_one_out | ewma020 | 0.05 | 0 | 0.375 | 0.0365 | 266.5 |
| c55fd493bcd26662 | mass100 | leave_one_out | ewma020 | 0.005 | 0 | 0.0425 | 0.0027500000000000003 | 289.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | mean24 | 0.05 | 0 | 0.36 | 0.0345 | 257.5 |
| c55fd493bcd26662 | mass100 | leave_one_out | mean24 | 0.005 | 0 | 0.055 | 0.00425 | 195.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | mean168 | 0.05 | 0 | 0.5625 | 0.08574999999999999 | 282.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | mean168 | 0.005 | 0 | 0.085 | 0.00875 | 287.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | mean672 | 0.05 | 0 | 0.7475 | 0.1405 | 491.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | mean672 | 0.005 | 0 | 0.2 | 0.024250000000000004 | 491.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | scan_multiscale | 0.05 | 0 | 0.39 | 0.04449999999999999 | 290.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | scan_multiscale | 0.005 | 0 | 0.045 | 0.004 | 291.5 |
| c55fd493bcd26662 | mass100 | leave_one_out | mosum24 | 0.05 | 0 | 0.3525 | 0.0375 | 268.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | mosum24 | 0.005 | 0 | 0.03 | 0.0027500000000000003 | 262.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | mosum168 | 0.05 | 0 | 0.3525 | 0.051500000000000004 | 264.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | mosum168 | 0.005 | 0 | 0.0325 | 0.0032500000000000007 | 239.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | ph_running | 0.05 | 0 | 0.5325 | 0.087 | 338.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | ph_running | 0.005 | 0 | 0.135 | 0.014500000000000002 | 405.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | clipped_cusum | 0.05 | 0 | 0.54 | 0.08125 | 309.0 |
| c55fd493bcd26662 | mass100 | leave_one_out | clipped_cusum | 0.005 | 0 | 0.135 | 0.014750000000000001 | 327.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | cusum025 | 0.05 | 0 | 0.9725 | 0.196 | 231.5 |
| c55fd493bcd26662 | mass100 | pca_fixed | cusum025 | 0.005 | 0 | 0.7425 | 0.1 | 286.5 |
| c55fd493bcd26662 | mass100 | pca_fixed | cusum050 | 0.05 | 0 | 0.7175 | 0.09475 | 257.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | cusum050 | 0.005 | 0 | 0.2325 | 0.024250000000000004 | 281.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | ewma005 | 0.05 | 0 | 0.8475 | 0.14025 | 244.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | ewma005 | 0.005 | 0 | 0.285 | 0.03025 | 283.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | ewma020 | 0.05 | 0 | 0.61 | 0.07100000000000001 | 279.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | ewma020 | 0.005 | 0 | 0.1075 | 0.00875 | 280.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | mean24 | 0.05 | 0 | 0.7725 | 0.11 | 258.5 |
| c55fd493bcd26662 | mass100 | pca_fixed | mean24 | 0.005 | 0 | 0.195 | 0.01875 | 257.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | mean168 | 0.05 | 0 | 1 | 0.275 | 192.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | mean168 | 0.005 | 0 | 0.9225 | 0.14325000000000002 | 236.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | mean672 | 0.05 | 0 | 1 | 0.31675 | 491.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | mean672 | 0.005 | 0 | 0.985 | 0.21225000000000002 | 491.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | scan_multiscale | 0.05 | 0 | 0.995 | 0.22375 | 264.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | scan_multiscale | 0.005 | 0 | 0.83 | 0.11275 | 318.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | mosum24 | 0.05 | 0 | 0.47 | 0.04625 | 254.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | mosum24 | 0.005 | 0 | 0.0575 | 0.00525 | 154.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | mosum168 | 0.05 | 0 | 0.81 | 0.12650000000000003 | 172.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | mosum168 | 0.005 | 0 | 0.2425 | 0.025750000000000002 | 161.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | ph_running | 0.05 | 0 | 0.9625 | 0.20700000000000002 | 262.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | ph_running | 0.005 | 0 | 0.6725 | 0.08574999999999999 | 327.0 |
| c55fd493bcd26662 | mass100 | pca_fixed | clipped_cusum | 0.05 | 0 | 0.97 | 0.19400000000000003 | 234.5 |
| c55fd493bcd26662 | mass100 | pca_fixed | clipped_cusum | 0.005 | 0 | 0.7625 | 0.10225000000000001 | 264.0 |
