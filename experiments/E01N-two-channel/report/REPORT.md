# N: complete numerical summary

Exploratory known-DGP training, not fitted calibration or acceptance of q=0.0005.
Each seed cohort has independent training AND evaluation. Pooled intervals describe evaluation conditional on those two fitted thresholds, not uncertainty across an unlimited number of trained thresholds.
Power comparisons require attained-level review. Pointwise intervals; normal EV intervals can be inaccurate for rare clustered alerts. Zero events do not establish zero risk.
First alarm per channel; detections exclude pre-change alarms. Global alerts are ONE separate decision and never count as detection of all models.
N: V is healthy-model local alerts plus a false global alert if no model changed. Premature alerts are also reported separately and added in mean_V_with_premature.
O: covariate_shift/measurement_error are contextual-null stress tests. Raw unconditional MAE can change under covariate_shift; those alerts are not automatically false for the original target.
Loss through first alarm includes the observation triggering the alarm. Premature alarms consume the decision and cannot be interpreted as successful prevention.

| scene | method | budget | E[V] | found | global found | delay |
|---|---|---:|---:|---:|---:|---:|
| null (925aa12105a69df8) | raw/cusum025/local_only | 0.05 | 0.0489 |  |  |  |
| null (925aa12105a69df8) | raw/cusum025/dual | 0.05 | 0.0497 |  |  |  |
| null (925aa12105a69df8) | raw/clip3/local_only | 0.05 | 0.0501 |  |  |  |
| null (925aa12105a69df8) | raw/clip3/dual | 0.05 | 0.04855 |  |  |  |
| null (925aa12105a69df8) | raw/mean168/local_only | 0.05 | 0.04805 |  |  |  |
| null (925aa12105a69df8) | raw/mean168/dual | 0.05 | 0.04915 |  |  |  |
| null (925aa12105a69df8) | median/cusum025/local_only | 0.05 | 0.04625 |  |  |  |
| null (925aa12105a69df8) | median/cusum025/dual | 0.05 | 0.0471 |  |  |  |
| null (925aa12105a69df8) | median/clip3/local_only | 0.05 | 0.0476 |  |  |  |
| null (925aa12105a69df8) | median/clip3/dual | 0.05 | 0.0468 |  |  |  |
| null (925aa12105a69df8) | median/mean168/local_only | 0.05 | 0.0473 |  |  |  |
| null (925aa12105a69df8) | median/mean168/dual | 0.05 | 0.04725 |  |  |  |
| null (925aa12105a69df8) | pca/cusum025/local_only | 0.05 | 0.0476 |  |  |  |
| null (925aa12105a69df8) | pca/cusum025/dual | 0.05 | 0.04845 |  |  |  |
| null (925aa12105a69df8) | pca/clip3/local_only | 0.05 | 0.04785 |  |  |  |
| null (925aa12105a69df8) | pca/clip3/dual | 0.05 | 0.048 |  |  |  |
| null (925aa12105a69df8) | pca/mean168/local_only | 0.05 | 0.04755 |  |  |  |
| null (925aa12105a69df8) | pca/mean168/dual | 0.05 | 0.0483 |  |  |  |
| local10 (925aa12105a69df8) | raw/cusum025/local_only | 0.05 | 0.043 | 0.9996666666666667 |  | 62.0 |
| local10 (925aa12105a69df8) | raw/cusum025/dual | 0.05 | 0.021 | 0.9996666666666667 | 0.606 | 67.0 |
| local10 (925aa12105a69df8) | raw/clip3/local_only | 0.05 | 0.0426667 | 0.999 |  | 59.0 |
| local10 (925aa12105a69df8) | raw/clip3/dual | 0.05 | 0.023 | 0.9993333333333333 | 0.6046666666666667 | 64.0 |
| local10 (925aa12105a69df8) | raw/mean168/local_only | 0.05 | 0.044 | 0.9943333333333333 |  | 84.0 |
| local10 (925aa12105a69df8) | raw/mean168/dual | 0.05 | 0.0233333 | 0.989 | 0.673 | 89.0 |
| local10 (925aa12105a69df8) | median/cusum025/local_only | 0.05 | 0.0143333 | 0.9986666666666667 |  | 71.0 |
| local10 (925aa12105a69df8) | median/cusum025/dual | 0.05 | 0.00633333 | 0.9993333333333333 | 0.606 | 78.0 |
| local10 (925aa12105a69df8) | median/clip3/local_only | 0.05 | 0.0153333 | 0.999 |  | 67.0 |
| local10 (925aa12105a69df8) | median/clip3/dual | 0.05 | 0.00566667 | 0.9996666666666667 | 0.6046666666666667 | 73.0 |
| local10 (925aa12105a69df8) | median/mean168/local_only | 0.05 | 0.00933333 | 0.9906666666666667 |  | 92.0 |
| local10 (925aa12105a69df8) | median/mean168/dual | 0.05 | 0.00466667 | 0.986 | 0.673 | 97.0 |
| local10 (925aa12105a69df8) | pca/cusum025/local_only | 0.05 | 0.155667 | 0.9863333333333333 |  | 66.0 |
| local10 (925aa12105a69df8) | pca/cusum025/dual | 0.05 | 0.108333 | 0.985 | 0.606 | 73.0 |
| local10 (925aa12105a69df8) | pca/clip3/local_only | 0.05 | 0.160667 | 0.987 |  | 64.0 |
| local10 (925aa12105a69df8) | pca/clip3/dual | 0.05 | 0.112 | 0.9863333333333333 | 0.6046666666666667 | 69.0 |
| local10 (925aa12105a69df8) | pca/mean168/local_only | 0.05 | 0.167 | 0.9733333333333334 |  | 88.0 |
| local10 (925aa12105a69df8) | pca/mean168/dual | 0.05 | 0.116 | 0.9626666666666667 | 0.673 | 93.0 |
| mass60 (925aa12105a69df8) | raw/cusum025/local_only | 0.05 | 0.018 | 0.9992222222222221 |  | 63.0 |
| mass60 (925aa12105a69df8) | raw/cusum025/dual | 0.05 | 0.01 | 0.9992777777777777 | 0.9953333333333333 | 69.0 |
| mass60 (925aa12105a69df8) | raw/clip3/local_only | 0.05 | 0.018 | 0.9991666666666666 |  | 60.0 |
| mass60 (925aa12105a69df8) | raw/clip3/dual | 0.05 | 0.00833333 | 0.9994444444444444 | 0.995 | 65.0 |
| mass60 (925aa12105a69df8) | raw/mean168/local_only | 0.05 | 0.0183333 | 0.9921666666666666 |  | 85.0 |
| mass60 (925aa12105a69df8) | raw/mean168/dual | 0.05 | 0.011 | 0.9855 | 0.9983333333333333 | 90.0 |
| mass60 (925aa12105a69df8) | median/cusum025/local_only | 0.05 | 0.000666667 | 0.5945555555555555 |  | 266.0 |
| mass60 (925aa12105a69df8) | median/cusum025/dual | 0.05 | 0.000666667 | 0.5432777777777777 | 0.9953333333333333 | 285.0 |
| mass60 (925aa12105a69df8) | median/clip3/local_only | 0.05 | 0.001 | 0.5993333333333334 |  | 263.0 |
| mass60 (925aa12105a69df8) | median/clip3/dual | 0.05 | 0.000333333 | 0.548 | 0.995 | 279.0 |
| mass60 (925aa12105a69df8) | median/mean168/local_only | 0.05 | 0.001 | 0.5885 |  | 215.0 |
| mass60 (925aa12105a69df8) | median/mean168/dual | 0.05 | 0.000666667 | 0.5006666666666667 | 0.9983333333333333 | 231.0 |
| mass60 (925aa12105a69df8) | pca/cusum025/local_only | 0.05 | 0.297333 | 0.9582777777777778 |  | 66.0 |
| mass60 (925aa12105a69df8) | pca/cusum025/dual | 0.05 | 0.259 | 0.955388888888889 | 0.9953333333333333 | 72.0 |
| mass60 (925aa12105a69df8) | pca/clip3/local_only | 0.05 | 0.295667 | 0.9595555555555556 |  | 63.0 |
| mass60 (925aa12105a69df8) | pca/clip3/dual | 0.05 | 0.268667 | 0.9574444444444445 | 0.995 | 69.0 |
| mass60 (925aa12105a69df8) | pca/mean168/local_only | 0.05 | 0.295667 | 0.944888888888889 |  | 87.0 |
| mass60 (925aa12105a69df8) | pca/mean168/dual | 0.05 | 0.243667 | 0.9340555555555555 | 0.9983333333333333 | 92.0 |
| mass100 (925aa12105a69df8) | raw/cusum025/local_only | 0.05 | 0 | 0.999 |  | 62.0 |
| mass100 (925aa12105a69df8) | raw/cusum025/dual | 0.05 | 0 | 0.9992666666666667 | 0.995 | 68.0 |
| mass100 (925aa12105a69df8) | raw/clip3/local_only | 0.05 | 0 | 0.9991333333333333 |  | 59.0 |
| mass100 (925aa12105a69df8) | raw/clip3/dual | 0.05 | 0 | 0.9993333333333333 | 0.995 | 65.0 |
| mass100 (925aa12105a69df8) | raw/mean168/local_only | 0.05 | 0 | 0.9915333333333335 |  | 85.0 |
| mass100 (925aa12105a69df8) | raw/mean168/dual | 0.05 | 0 | 0.9838999999999999 | 0.9983333333333333 | 90.0 |
| mass100 (925aa12105a69df8) | median/cusum025/local_only | 0.05 | 0 | 0.004033333333333334 |  | 250.0 |
| mass100 (925aa12105a69df8) | median/cusum025/dual | 0.05 | 0 | 0.0022 | 0.995 | 250.5 |
| mass100 (925aa12105a69df8) | median/clip3/local_only | 0.05 | 0 | 0.0044 |  | 256.0 |
| mass100 (925aa12105a69df8) | median/clip3/dual | 0.05 | 0 | 0.0028333333333333335 | 0.995 | 252.0 |
| mass100 (925aa12105a69df8) | median/mean168/local_only | 0.05 | 0 | 0.0046 |  | 255.5 |
| mass100 (925aa12105a69df8) | median/mean168/dual | 0.05 | 0 | 0.002366666666666667 | 0.9983333333333333 | 239.0 |
| mass100 (925aa12105a69df8) | pca/cusum025/local_only | 0.05 | 0 | 0.9430000000000002 |  | 64.0 |
| mass100 (925aa12105a69df8) | pca/cusum025/dual | 0.05 | 0 | 0.9403333333333334 | 0.995 | 70.0 |
| mass100 (925aa12105a69df8) | pca/clip3/local_only | 0.05 | 0 | 0.9448666666666667 |  | 62.0 |
| mass100 (925aa12105a69df8) | pca/clip3/dual | 0.05 | 0 | 0.9418666666666667 | 0.995 | 67.0 |
| mass100 (925aa12105a69df8) | pca/mean168/local_only | 0.05 | 0 | 0.9307333333333333 |  | 86.0 |
| mass100 (925aa12105a69df8) | pca/mean168/dual | 0.05 | 0 | 0.9208666666666668 | 0.9983333333333333 | 91.0 |
| common_pulse (925aa12105a69df8) | raw/cusum025/local_only | 0.05 | 0 | 0.6279666666666666 |  | 47.0 |
| common_pulse (925aa12105a69df8) | raw/cusum025/dual | 0.05 | 0 | 0.5741999999999999 | 0.9956666666666667 | 50.0 |
| common_pulse (925aa12105a69df8) | raw/clip3/local_only | 0.05 | 0 | 0.6542666666666666 |  | 46.0 |
| common_pulse (925aa12105a69df8) | raw/clip3/dual | 0.05 | 0 | 0.6029666666666667 | 0.9953333333333333 | 49.0 |
| common_pulse (925aa12105a69df8) | raw/mean168/local_only | 0.05 | 0 | 0.5159333333333334 |  | 67.0 |
| common_pulse (925aa12105a69df8) | raw/mean168/dual | 0.05 | 0 | 0.4475 | 0.998 | 69.0 |
| common_pulse (925aa12105a69df8) | median/cusum025/local_only | 0.05 | 0 | 0.0045 |  | 266.0 |
| common_pulse (925aa12105a69df8) | median/cusum025/dual | 0.05 | 0 | 0.002033333333333333 | 0.9956666666666667 | 238.0 |
| common_pulse (925aa12105a69df8) | median/clip3/local_only | 0.05 | 0 | 0.004466666666666667 |  | 261.0 |
| common_pulse (925aa12105a69df8) | median/clip3/dual | 0.05 | 0 | 0.0023666666666666667 | 0.9953333333333333 | 262.0 |
| common_pulse (925aa12105a69df8) | median/mean168/local_only | 0.05 | 0 | 0.004566666666666667 |  | 251.0 |
| common_pulse (925aa12105a69df8) | median/mean168/dual | 0.05 | 0 | 0.0024000000000000002 | 0.998 | 277.0 |
| common_pulse (925aa12105a69df8) | pca/cusum025/local_only | 0.05 | 0 | 0.5705333333333333 |  | 47.0 |
| common_pulse (925aa12105a69df8) | pca/cusum025/dual | 0.05 | 0 | 0.5150333333333333 | 0.9956666666666667 | 50.0 |
| common_pulse (925aa12105a69df8) | pca/clip3/local_only | 0.05 | 0 | 0.5940333333333333 |  | 46.0 |
| common_pulse (925aa12105a69df8) | pca/clip3/dual | 0.05 | 0 | 0.5427333333333334 | 0.9953333333333333 | 49.0 |
| common_pulse (925aa12105a69df8) | pca/mean168/local_only | 0.05 | 0 | 0.476 |  | 66.0 |
| common_pulse (925aa12105a69df8) | pca/mean168/dual | 0.05 | 0 | 0.41280000000000006 | 0.998 | 67.0 |
| null (53552ade092c4153) | raw/cusum025/local_only | 0.05 | 0.0492 |  |  |  |
| null (53552ade092c4153) | raw/cusum025/dual | 0.05 | 0.04775 |  |  |  |
| null (53552ade092c4153) | raw/clip3/local_only | 0.05 | 0.04885 |  |  |  |
| null (53552ade092c4153) | raw/clip3/dual | 0.05 | 0.04885 |  |  |  |
| null (53552ade092c4153) | raw/mean168/local_only | 0.05 | 0.04715 |  |  |  |
| null (53552ade092c4153) | raw/mean168/dual | 0.05 | 0.04705 |  |  |  |
| null (53552ade092c4153) | median/cusum025/local_only | 0.05 | 0.0505 |  |  |  |
| null (53552ade092c4153) | median/cusum025/dual | 0.05 | 0.04845 |  |  |  |
| null (53552ade092c4153) | median/clip3/local_only | 0.05 | 0.04945 |  |  |  |
| null (53552ade092c4153) | median/clip3/dual | 0.05 | 0.04895 |  |  |  |
| null (53552ade092c4153) | median/mean168/local_only | 0.05 | 0.04955 |  |  |  |
| null (53552ade092c4153) | median/mean168/dual | 0.05 | 0.04965 |  |  |  |
| null (53552ade092c4153) | pca/cusum025/local_only | 0.05 | 0.0539 |  |  |  |
| null (53552ade092c4153) | pca/cusum025/dual | 0.05 | 0.0503 |  |  |  |
| null (53552ade092c4153) | pca/clip3/local_only | 0.05 | 0.0557 |  |  |  |
| null (53552ade092c4153) | pca/clip3/dual | 0.05 | 0.0511 |  |  |  |
| null (53552ade092c4153) | pca/mean168/local_only | 0.05 | 0.0552 |  |  |  |
| null (53552ade092c4153) | pca/mean168/dual | 0.05 | 0.0519 |  |  |  |
| local10 (53552ade092c4153) | raw/cusum025/local_only | 0.05 | 0.044 | 0.946 |  | 167.0 |
| local10 (53552ade092c4153) | raw/cusum025/dual | 0.05 | 0.0233333 | 0.9246666666666666 | 0.051333333333333335 | 184.0 |
| local10 (53552ade092c4153) | raw/clip3/local_only | 0.05 | 0.045 | 0.955 |  | 162.0 |
| local10 (53552ade092c4153) | raw/clip3/dual | 0.05 | 0.0253333 | 0.9356666666666666 | 0.05466666666666667 | 179.0 |
| local10 (53552ade092c4153) | raw/mean168/local_only | 0.05 | 0.0393333 | 0.792 |  | 134.0 |
| local10 (53552ade092c4153) | raw/mean168/dual | 0.05 | 0.0216667 | 0.7206666666666667 | 0.04533333333333334 | 137.0 |
| local10 (53552ade092c4153) | median/cusum025/local_only | 0.05 | 0.00933333 | 0.9996666666666667 |  | 51.0 |
| local10 (53552ade092c4153) | median/cusum025/dual | 0.05 | 0.00366667 | 1.0 | 0.051333333333333335 | 56.0 |
| local10 (53552ade092c4153) | median/clip3/local_only | 0.05 | 0.008 | 0.9996666666666667 |  | 50.0 |
| local10 (53552ade092c4153) | median/clip3/dual | 0.05 | 0.00366667 | 1.0 | 0.05466666666666667 | 55.0 |
| local10 (53552ade092c4153) | median/mean168/local_only | 0.05 | 0.00766667 | 0.999 |  | 73.0 |
| local10 (53552ade092c4153) | median/mean168/dual | 0.05 | 0.00366667 | 0.998 | 0.04533333333333334 | 77.0 |
| local10 (53552ade092c4153) | pca/cusum025/local_only | 0.05 | 0.0106667 | 0.999 |  | 36.0 |
| local10 (53552ade092c4153) | pca/cusum025/dual | 0.05 | 0.00566667 | 1.0 | 0.051333333333333335 | 39.0 |
| local10 (53552ade092c4153) | pca/clip3/local_only | 0.05 | 0.0106667 | 0.9996666666666667 |  | 34.0 |
| local10 (53552ade092c4153) | pca/clip3/dual | 0.05 | 0.00533333 | 1.0 | 0.05466666666666667 | 37.0 |
| local10 (53552ade092c4153) | pca/mean168/local_only | 0.05 | 0.00766667 | 1.0 |  | 57.0 |
| local10 (53552ade092c4153) | pca/mean168/dual | 0.05 | 0.00366667 | 1.0 | 0.04533333333333334 | 60.0 |
| mass60 (53552ade092c4153) | raw/cusum025/local_only | 0.05 | 0.0203333 | 0.9493333333333334 |  | 170.0 |
| mass60 (53552ade092c4153) | raw/cusum025/dual | 0.05 | 0.00933333 | 0.9287777777777777 | 0.8946666666666667 | 186.0 |
| mass60 (53552ade092c4153) | raw/clip3/local_only | 0.05 | 0.0216667 | 0.9567777777777778 |  | 165.0 |
| mass60 (53552ade092c4153) | raw/clip3/dual | 0.05 | 0.0103333 | 0.9394444444444445 | 0.9123333333333333 | 181.0 |
| mass60 (53552ade092c4153) | raw/mean168/local_only | 0.05 | 0.0183333 | 0.7867777777777777 |  | 136.0 |
| mass60 (53552ade092c4153) | raw/mean168/dual | 0.05 | 0.008 | 0.7272777777777777 | 0.652 | 141.0 |
| mass60 (53552ade092c4153) | median/cusum025/local_only | 0.05 | 0.000333333 | 0.8567777777777776 |  | 176.0 |
| mass60 (53552ade092c4153) | median/cusum025/dual | 0.05 | 0 | 0.832111111111111 | 0.8946666666666667 | 192.0 |
| mass60 (53552ade092c4153) | median/clip3/local_only | 0.05 | 0.000666667 | 0.8625 |  | 171.0 |
| mass60 (53552ade092c4153) | median/clip3/dual | 0.05 | 0 | 0.8385 | 0.9123333333333333 | 187.0 |
| mass60 (53552ade092c4153) | median/mean168/local_only | 0.05 | 0.001 | 0.7822222222222224 |  | 158.0 |
| mass60 (53552ade092c4153) | median/mean168/dual | 0.05 | 0.000333333 | 0.734111111111111 | 0.652 | 164.0 |
| mass60 (53552ade092c4153) | pca/cusum025/local_only | 0.05 | 0.00166667 | 0.822888888888889 |  | 61.0 |
| mass60 (53552ade092c4153) | pca/cusum025/dual | 0.05 | 0.000666667 | 0.8102777777777777 | 0.8946666666666667 | 65.0 |
| mass60 (53552ade092c4153) | pca/clip3/local_only | 0.05 | 0.00233333 | 0.8246666666666667 |  | 58.0 |
| mass60 (53552ade092c4153) | pca/clip3/dual | 0.05 | 0.000666667 | 0.8122777777777779 | 0.9123333333333333 | 63.0 |
| mass60 (53552ade092c4153) | pca/mean168/local_only | 0.05 | 0.00133333 | 0.7876111111111112 |  | 83.0 |
| mass60 (53552ade092c4153) | pca/mean168/dual | 0.05 | 0.001 | 0.7659444444444443 | 0.652 | 86.0 |
| mass100 (53552ade092c4153) | raw/cusum025/local_only | 0.05 | 0 | 0.9485666666666668 |  | 169.0 |
| mass100 (53552ade092c4153) | raw/cusum025/dual | 0.05 | 0 | 0.9290666666666666 | 0.9973333333333333 | 186.0 |
| mass100 (53552ade092c4153) | raw/clip3/local_only | 0.05 | 0 | 0.9563000000000001 |  | 164.0 |
| mass100 (53552ade092c4153) | raw/clip3/dual | 0.05 | 0 | 0.9388333333333333 | 0.9976666666666667 | 181.0 |
| mass100 (53552ade092c4153) | raw/mean168/local_only | 0.05 | 0 | 0.7827999999999998 |  | 135.0 |
| mass100 (53552ade092c4153) | raw/mean168/dual | 0.05 | 0 | 0.7222999999999998 | 0.9906666666666667 | 140.0 |
| mass100 (53552ade092c4153) | median/cusum025/local_only | 0.05 | 0 | 0.005066666666666667 |  | 271.5 |
| mass100 (53552ade092c4153) | median/cusum025/dual | 0.05 | 0 | 0.0025 | 0.9973333333333333 | 272.0 |
| mass100 (53552ade092c4153) | median/clip3/local_only | 0.05 | 0 | 0.005066666666666666 |  | 269.0 |
| mass100 (53552ade092c4153) | median/clip3/dual | 0.05 | 0 | 0.0027000000000000006 | 0.9976666666666667 | 274.0 |
| mass100 (53552ade092c4153) | median/mean168/local_only | 0.05 | 0 | 0.004766666666666667 |  | 255.0 |
| mass100 (53552ade092c4153) | median/mean168/dual | 0.05 | 0 | 0.0029 | 0.9906666666666667 | 279.0 |
| mass100 (53552ade092c4153) | pca/cusum025/local_only | 0.05 | 0 | 0.4475333333333334 |  | 69.0 |
| mass100 (53552ade092c4153) | pca/cusum025/dual | 0.05 | 0 | 0.4401333333333334 | 0.9973333333333333 | 74.0 |
| mass100 (53552ade092c4153) | pca/clip3/local_only | 0.05 | 0 | 0.4475333333333333 |  | 66.0 |
| mass100 (53552ade092c4153) | pca/clip3/dual | 0.05 | 0 | 0.44020000000000004 | 0.9976666666666667 | 71.0 |
| mass100 (53552ade092c4153) | pca/mean168/local_only | 0.05 | 0 | 0.4524666666666667 |  | 95.0 |
| mass100 (53552ade092c4153) | pca/mean168/dual | 0.05 | 0 | 0.43990000000000007 | 0.9906666666666667 | 99.0 |
| common_pulse (53552ade092c4153) | raw/cusum025/local_only | 0.05 | 0 | 0.16763333333333336 |  | 62.0 |
| common_pulse (53552ade092c4153) | raw/cusum025/dual | 0.05 | 0 | 0.12396666666666666 | 0.163 | 64.0 |
| common_pulse (53552ade092c4153) | raw/clip3/local_only | 0.05 | 0 | 0.175 |  | 62.0 |
| common_pulse (53552ade092c4153) | raw/clip3/dual | 0.05 | 0 | 0.1292 | 0.17333333333333334 | 64.0 |
| common_pulse (53552ade092c4153) | raw/mean168/local_only | 0.05 | 0 | 0.14673333333333335 |  | 72.0 |
| common_pulse (53552ade092c4153) | raw/mean168/dual | 0.05 | 0 | 0.10633333333333334 | 0.16166666666666665 | 74.0 |
| common_pulse (53552ade092c4153) | median/cusum025/local_only | 0.05 | 0 | 0.004666666666666667 |  | 262.5 |
| common_pulse (53552ade092c4153) | median/cusum025/dual | 0.05 | 0 | 0.002466666666666667 | 0.163 | 282.0 |
| common_pulse (53552ade092c4153) | median/clip3/local_only | 0.05 | 0 | 0.0048000000000000004 |  | 265.5 |
| common_pulse (53552ade092c4153) | median/clip3/dual | 0.05 | 0 | 0.002266666666666667 | 0.17333333333333334 | 278.0 |
| common_pulse (53552ade092c4153) | median/mean168/local_only | 0.05 | 0 | 0.005366666666666667 |  | 276.0 |
| common_pulse (53552ade092c4153) | median/mean168/dual | 0.05 | 0 | 0.002466666666666667 | 0.16166666666666665 | 232.5 |
| common_pulse (53552ade092c4153) | pca/cusum025/local_only | 0.05 | 0 | 0.25020000000000003 |  | 45.0 |
| common_pulse (53552ade092c4153) | pca/cusum025/dual | 0.05 | 0 | 0.22940000000000002 | 0.163 | 47.0 |
| common_pulse (53552ade092c4153) | pca/clip3/local_only | 0.05 | 0 | 0.257 |  | 43.0 |
| common_pulse (53552ade092c4153) | pca/clip3/dual | 0.05 | 0 | 0.23813333333333336 | 0.17333333333333334 | 46.0 |
| common_pulse (53552ade092c4153) | pca/mean168/local_only | 0.05 | 0 | 0.20460000000000003 |  | 66.0 |
| common_pulse (53552ade092c4153) | pca/mean168/dual | 0.05 | 0 | 0.17766666666666667 | 0.16166666666666665 | 68.0 |
| null (c8e7477b979853e7) | raw/cusum025/local_only | 0.05 | 0.04755 |  |  |  |
| null (c8e7477b979853e7) | raw/cusum025/dual | 0.05 | 0.0454 |  |  |  |
| null (c8e7477b979853e7) | raw/clip3/local_only | 0.05 | 0.04645 |  |  |  |
| null (c8e7477b979853e7) | raw/clip3/dual | 0.05 | 0.045 |  |  |  |
| null (c8e7477b979853e7) | raw/mean168/local_only | 0.05 | 0.04965 |  |  |  |
| null (c8e7477b979853e7) | raw/mean168/dual | 0.05 | 0.0461 |  |  |  |
| null (c8e7477b979853e7) | median/cusum025/local_only | 0.05 | 0.04825 |  |  |  |
| null (c8e7477b979853e7) | median/cusum025/dual | 0.05 | 0.046 |  |  |  |
| null (c8e7477b979853e7) | median/clip3/local_only | 0.05 | 0.04905 |  |  |  |
| null (c8e7477b979853e7) | median/clip3/dual | 0.05 | 0.0459 |  |  |  |
| null (c8e7477b979853e7) | median/mean168/local_only | 0.05 | 0.0502 |  |  |  |
| null (c8e7477b979853e7) | median/mean168/dual | 0.05 | 0.04755 |  |  |  |
| null (c8e7477b979853e7) | pca/cusum025/local_only | 0.05 | 0.04775 |  |  |  |
| null (c8e7477b979853e7) | pca/cusum025/dual | 0.05 | 0.0455 |  |  |  |
| null (c8e7477b979853e7) | pca/clip3/local_only | 0.05 | 0.04675 |  |  |  |
| null (c8e7477b979853e7) | pca/clip3/dual | 0.05 | 0.0447 |  |  |  |
| null (c8e7477b979853e7) | pca/mean168/local_only | 0.05 | 0.0471 |  |  |  |
| null (c8e7477b979853e7) | pca/mean168/dual | 0.05 | 0.04675 |  |  |  |
| local10 (c8e7477b979853e7) | raw/cusum025/local_only | 0.05 | 0.0373333 | 0.9996666666666667 |  | 72.0 |
| local10 (c8e7477b979853e7) | raw/cusum025/dual | 0.05 | 0.0186667 | 0.9996666666666667 | 0.995 | 78.0 |
| local10 (c8e7477b979853e7) | raw/clip3/local_only | 0.05 | 0.0383333 | 0.9995555555555556 |  | 68.0 |
| local10 (c8e7477b979853e7) | raw/clip3/dual | 0.05 | 0.02 | 0.9997777777777777 | 0.995 | 74.0 |
| local10 (c8e7477b979853e7) | raw/mean168/local_only | 0.05 | 0.0386667 | 0.987 |  | 93.0 |
| local10 (c8e7477b979853e7) | raw/mean168/dual | 0.05 | 0.017 | 0.9797777777777779 | 0.9976666666666667 | 98.0 |
| local10 (c8e7477b979853e7) | median/cusum025/local_only | 0.05 | 0.00766667 | 0.999 |  | 84.0 |
| local10 (c8e7477b979853e7) | median/cusum025/dual | 0.05 | 0.003 | 0.9987777777777777 | 0.995 | 91.0 |
| local10 (c8e7477b979853e7) | median/clip3/local_only | 0.05 | 0.00733333 | 0.9992222222222221 |  | 80.0 |
| local10 (c8e7477b979853e7) | median/clip3/dual | 0.05 | 0.00366667 | 0.9991111111111111 | 0.995 | 87.0 |
| local10 (c8e7477b979853e7) | median/mean168/local_only | 0.05 | 0.00566667 | 0.975 |  | 103.0 |
| local10 (c8e7477b979853e7) | median/mean168/dual | 0.05 | 0.00233333 | 0.9608888888888888 | 0.9976666666666667 | 108.0 |
| local10 (c8e7477b979853e7) | pca/cusum025/local_only | 0.05 | 0.073 | 0.9963333333333333 |  | 73.0 |
| local10 (c8e7477b979853e7) | pca/cusum025/dual | 0.05 | 0.048 | 0.996 | 0.995 | 79.0 |
| local10 (c8e7477b979853e7) | pca/clip3/local_only | 0.05 | 0.074 | 0.9967777777777777 |  | 70.0 |
| local10 (c8e7477b979853e7) | pca/clip3/dual | 0.05 | 0.048 | 0.9962222222222221 | 0.995 | 76.0 |
| local10 (c8e7477b979853e7) | pca/mean168/local_only | 0.05 | 0.074 | 0.9785555555555555 |  | 94.0 |
| local10 (c8e7477b979853e7) | pca/mean168/dual | 0.05 | 0.044 | 0.971 | 0.9976666666666667 | 99.0 |
| mass60 (c8e7477b979853e7) | raw/cusum025/local_only | 0.05 | 0.0163333 | 0.9996851851851852 |  | 72.0 |
| mass60 (c8e7477b979853e7) | raw/cusum025/dual | 0.05 | 0.00766667 | 0.9996851851851852 | 0.9963333333333333 | 78.0 |
| mass60 (c8e7477b979853e7) | raw/clip3/local_only | 0.05 | 0.018 | 0.9997407407407409 |  | 68.0 |
| mass60 (c8e7477b979853e7) | raw/clip3/dual | 0.05 | 0.00933333 | 0.9998148148148149 | 0.996 | 74.0 |
| mass60 (c8e7477b979853e7) | raw/mean168/local_only | 0.05 | 0.018 | 0.987888888888889 |  | 93.0 |
| mass60 (c8e7477b979853e7) | raw/mean168/dual | 0.05 | 0.00866667 | 0.9797407407407409 | 0.999 | 97.0 |
| mass60 (c8e7477b979853e7) | median/cusum025/local_only | 0.05 | 0.00266667 | 0.49812962962962964 |  | 294.0 |
| mass60 (c8e7477b979853e7) | median/cusum025/dual | 0.05 | 0.00266667 | 0.45066666666666666 | 0.9963333333333333 | 310.0 |
| mass60 (c8e7477b979853e7) | median/clip3/local_only | 0.05 | 0.003 | 0.5035370370370371 |  | 290.0 |
| mass60 (c8e7477b979853e7) | median/clip3/dual | 0.05 | 0.002 | 0.4545925925925926 | 0.996 | 304.0 |
| mass60 (c8e7477b979853e7) | median/mean168/local_only | 0.05 | 0.00233333 | 0.4514444444444444 |  | 237.0 |
| mass60 (c8e7477b979853e7) | median/mean168/dual | 0.05 | 0.00166667 | 0.3710185185185185 | 0.999 | 252.0 |
| mass60 (c8e7477b979853e7) | pca/cusum025/local_only | 0.05 | 0.226667 | 0.9885555555555556 |  | 73.0 |
| mass60 (c8e7477b979853e7) | pca/cusum025/dual | 0.05 | 0.186667 | 0.9874259259259259 | 0.9963333333333333 | 80.0 |
| mass60 (c8e7477b979853e7) | pca/clip3/local_only | 0.05 | 0.234 | 0.9891296296296297 |  | 70.0 |
| mass60 (c8e7477b979853e7) | pca/clip3/dual | 0.05 | 0.198 | 0.9884259259259259 | 0.996 | 75.0 |
| mass60 (c8e7477b979853e7) | pca/mean168/local_only | 0.05 | 0.202667 | 0.9706296296296297 |  | 93.0 |
| mass60 (c8e7477b979853e7) | pca/mean168/dual | 0.05 | 0.152667 | 0.9611111111111111 | 0.999 | 98.0 |
| mass100 (c8e7477b979853e7) | raw/cusum025/local_only | 0.05 | 0 | 0.9996444444444444 |  | 72.0 |
| mass100 (c8e7477b979853e7) | raw/cusum025/dual | 0.05 | 0 | 0.9996 | 0.997 | 78.0 |
| mass100 (c8e7477b979853e7) | raw/clip3/local_only | 0.05 | 0 | 0.9996777777777778 |  | 68.0 |
| mass100 (c8e7477b979853e7) | raw/clip3/dual | 0.05 | 0 | 0.9997111111111111 | 0.997 | 74.0 |
| mass100 (c8e7477b979853e7) | raw/mean168/local_only | 0.05 | 0 | 0.9891444444444445 |  | 93.0 |
| mass100 (c8e7477b979853e7) | raw/mean168/dual | 0.05 | 0 | 0.9803444444444446 | 0.9976666666666667 | 97.0 |
| mass100 (c8e7477b979853e7) | median/cusum025/local_only | 0.05 | 0 | 0.0012555555555555558 |  | 292.0 |
| mass100 (c8e7477b979853e7) | median/cusum025/dual | 0.05 | 0 | 0.0006333333333333334 | 0.997 | 258.0 |
| mass100 (c8e7477b979853e7) | median/clip3/local_only | 0.05 | 0 | 0.0013333333333333333 |  | 271.5 |
| mass100 (c8e7477b979853e7) | median/clip3/dual | 0.05 | 0 | 0.0006000000000000001 | 0.997 | 235.5 |
| mass100 (c8e7477b979853e7) | median/mean168/local_only | 0.05 | 0 | 0.0017111111111111112 |  | 244.5 |
| mass100 (c8e7477b979853e7) | median/mean168/dual | 0.05 | 0 | 0.0007999999999999999 | 0.9976666666666667 | 228.0 |
| mass100 (c8e7477b979853e7) | pca/cusum025/local_only | 0.05 | 0 | 0.9821444444444445 |  | 73.0 |
| mass100 (c8e7477b979853e7) | pca/cusum025/dual | 0.05 | 0 | 0.9805666666666666 | 0.997 | 80.0 |
| mass100 (c8e7477b979853e7) | pca/clip3/local_only | 0.05 | 0 | 0.9832222222222222 |  | 70.0 |
| mass100 (c8e7477b979853e7) | pca/clip3/dual | 0.05 | 0 | 0.9817888888888889 | 0.997 | 75.0 |
| mass100 (c8e7477b979853e7) | pca/mean168/local_only | 0.05 | 0 | 0.9652111111111112 |  | 93.0 |
| mass100 (c8e7477b979853e7) | pca/mean168/dual | 0.05 | 0 | 0.9549777777777778 | 0.9976666666666667 | 98.0 |
| common_pulse (c8e7477b979853e7) | raw/cusum025/local_only | 0.05 | 0 | 0.5413777777777777 |  | 52.0 |
| common_pulse (c8e7477b979853e7) | raw/cusum025/dual | 0.05 | 0 | 0.4864 | 0.9966666666666667 | 54.0 |
| common_pulse (c8e7477b979853e7) | raw/clip3/local_only | 0.05 | 0 | 0.5753555555555555 |  | 51.0 |
| common_pulse (c8e7477b979853e7) | raw/clip3/dual | 0.05 | 0 | 0.5230777777777778 | 0.9963333333333333 | 53.0 |
| common_pulse (c8e7477b979853e7) | raw/mean168/local_only | 0.05 | 0 | 0.4086444444444445 |  | 70.0 |
| common_pulse (c8e7477b979853e7) | raw/mean168/dual | 0.05 | 0 | 0.3415333333333333 | 0.999 | 71.0 |
| common_pulse (c8e7477b979853e7) | median/cusum025/local_only | 0.05 | 0 | 0.0013222222222222222 |  | 297.0 |
| common_pulse (c8e7477b979853e7) | median/cusum025/dual | 0.05 | 0 | 0.0006444444444444443 | 0.9966666666666667 | 260.0 |
| common_pulse (c8e7477b979853e7) | median/clip3/local_only | 0.05 | 0 | 0.001388888888888889 |  | 339.0 |
| common_pulse (c8e7477b979853e7) | median/clip3/dual | 0.05 | 0 | 0.0006 | 0.9963333333333333 | 278.0 |
| common_pulse (c8e7477b979853e7) | median/mean168/local_only | 0.05 | 0 | 0.0014555555555555556 |  | 281.0 |
| common_pulse (c8e7477b979853e7) | median/mean168/dual | 0.05 | 0 | 0.0007111111111111113 | 0.999 | 310.0 |
| common_pulse (c8e7477b979853e7) | pca/cusum025/local_only | 0.05 | 0 | 0.5198555555555555 |  | 51.0 |
| common_pulse (c8e7477b979853e7) | pca/cusum025/dual | 0.05 | 0 | 0.46421111111111113 | 0.9966666666666667 | 54.0 |
| common_pulse (c8e7477b979853e7) | pca/clip3/local_only | 0.05 | 0 | 0.5501222222222222 |  | 50.0 |
| common_pulse (c8e7477b979853e7) | pca/clip3/dual | 0.05 | 0 | 0.49933333333333335 | 0.9963333333333333 | 53.0 |
| common_pulse (c8e7477b979853e7) | pca/mean168/local_only | 0.05 | 0 | 0.39666666666666667 |  | 69.0 |
| common_pulse (c8e7477b979853e7) | pca/mean168/dual | 0.05 | 0 | 0.3354333333333333 | 0.999 | 70.0 |
| null (eb7774150c8e2b96) | raw/cusum025/local_only | 0.05 | 0.0494 |  |  |  |
| null (eb7774150c8e2b96) | raw/cusum025/dual | 0.05 | 0.0518 |  |  |  |
| null (eb7774150c8e2b96) | raw/clip3/local_only | 0.05 | 0.04925 |  |  |  |
| null (eb7774150c8e2b96) | raw/clip3/dual | 0.05 | 0.0517 |  |  |  |
| null (eb7774150c8e2b96) | raw/mean168/local_only | 0.05 | 0.04635 |  |  |  |
| null (eb7774150c8e2b96) | raw/mean168/dual | 0.05 | 0.0499 |  |  |  |
| null (eb7774150c8e2b96) | median/cusum025/local_only | 0.05 | 0.04935 |  |  |  |
| null (eb7774150c8e2b96) | median/cusum025/dual | 0.05 | 0.0501 |  |  |  |
| null (eb7774150c8e2b96) | median/clip3/local_only | 0.05 | 0.04805 |  |  |  |
| null (eb7774150c8e2b96) | median/clip3/dual | 0.05 | 0.0501 |  |  |  |
| null (eb7774150c8e2b96) | median/mean168/local_only | 0.05 | 0.04955 |  |  |  |
| null (eb7774150c8e2b96) | median/mean168/dual | 0.05 | 0.0495 |  |  |  |
| null (eb7774150c8e2b96) | pca/cusum025/local_only | 0.05 | 0.0491 |  |  |  |
| null (eb7774150c8e2b96) | pca/cusum025/dual | 0.05 | 0.04935 |  |  |  |
| null (eb7774150c8e2b96) | pca/clip3/local_only | 0.05 | 0.05005 |  |  |  |
| null (eb7774150c8e2b96) | pca/clip3/dual | 0.05 | 0.0501 |  |  |  |
| null (eb7774150c8e2b96) | pca/mean168/local_only | 0.05 | 0.0502 |  |  |  |
| null (eb7774150c8e2b96) | pca/mean168/dual | 0.05 | 0.04985 |  |  |  |
| local10 (eb7774150c8e2b96) | raw/cusum025/local_only | 0.05 | 0.04 | 0.9225555555555555 |  | 197.0 |
| local10 (eb7774150c8e2b96) | raw/cusum025/dual | 0.05 | 0.021 | 0.9034444444444444 | 0.06566666666666666 | 211.0 |
| local10 (eb7774150c8e2b96) | raw/clip3/local_only | 0.05 | 0.0426667 | 0.9323333333333333 |  | 191.0 |
| local10 (eb7774150c8e2b96) | raw/clip3/dual | 0.05 | 0.0193333 | 0.9167777777777778 | 0.06866666666666667 | 205.0 |
| local10 (eb7774150c8e2b96) | raw/mean168/local_only | 0.05 | 0.0416667 | 0.6818888888888889 |  | 145.0 |
| local10 (eb7774150c8e2b96) | raw/mean168/dual | 0.05 | 0.015 | 0.6168888888888888 | 0.052333333333333336 | 148.0 |
| local10 (eb7774150c8e2b96) | median/cusum025/local_only | 0.05 | 0.00833333 | 0.9997777777777777 |  | 58.0 |
| local10 (eb7774150c8e2b96) | median/cusum025/dual | 0.05 | 0.00366667 | 0.9998888888888888 | 0.06566666666666666 | 63.0 |
| local10 (eb7774150c8e2b96) | median/clip3/local_only | 0.05 | 0.00833333 | 0.9997777777777777 |  | 56.0 |
| local10 (eb7774150c8e2b96) | median/clip3/dual | 0.05 | 0.00333333 | 1.0 | 0.06866666666666667 | 61.0 |
| local10 (eb7774150c8e2b96) | median/mean168/local_only | 0.05 | 0.00666667 | 0.9987777777777777 |  | 79.0 |
| local10 (eb7774150c8e2b96) | median/mean168/dual | 0.05 | 0.00366667 | 0.9963333333333333 | 0.052333333333333336 | 83.0 |
| local10 (eb7774150c8e2b96) | pca/cusum025/local_only | 0.05 | 0.011 | 0.9995555555555555 |  | 43.0 |
| local10 (eb7774150c8e2b96) | pca/cusum025/dual | 0.05 | 0.00466667 | 1.0 | 0.06566666666666666 | 47.0 |
| local10 (eb7774150c8e2b96) | pca/clip3/local_only | 0.05 | 0.0106667 | 0.9995555555555556 |  | 41.0 |
| local10 (eb7774150c8e2b96) | pca/clip3/dual | 0.05 | 0.00466667 | 0.9997777777777777 | 0.06866666666666667 | 44.0 |
| local10 (eb7774150c8e2b96) | pca/mean168/local_only | 0.05 | 0.00833333 | 0.9996666666666667 |  | 64.0 |
| local10 (eb7774150c8e2b96) | pca/mean168/dual | 0.05 | 0.002 | 0.9997777777777777 | 0.052333333333333336 | 67.0 |
| mass60 (eb7774150c8e2b96) | raw/cusum025/local_only | 0.05 | 0.00933333 | 0.9302222222222222 |  | 199.0 |
| mass60 (eb7774150c8e2b96) | raw/cusum025/dual | 0.05 | 0.005 | 0.9097037037037038 | 0.8986666666666666 | 215.0 |
| mass60 (eb7774150c8e2b96) | raw/clip3/local_only | 0.05 | 0.0106667 | 0.9409444444444444 |  | 193.0 |
| mass60 (eb7774150c8e2b96) | raw/clip3/dual | 0.05 | 0.00466667 | 0.9227222222222223 | 0.9123333333333333 | 208.0 |
| mass60 (eb7774150c8e2b96) | raw/mean168/local_only | 0.05 | 0.00466667 | 0.6905 |  | 144.0 |
| mass60 (eb7774150c8e2b96) | raw/mean168/dual | 0.05 | 0.002 | 0.624462962962963 | 0.6616666666666666 | 147.0 |
| mass60 (eb7774150c8e2b96) | median/cusum025/local_only | 0.05 | 0.00166667 | 0.8386481481481481 |  | 213.0 |
| mass60 (eb7774150c8e2b96) | median/cusum025/dual | 0.05 | 0.000666667 | 0.8120370370370371 | 0.8986666666666666 | 230.0 |
| mass60 (eb7774150c8e2b96) | median/clip3/local_only | 0.05 | 0.002 | 0.8455185185185186 |  | 208.0 |
| mass60 (eb7774150c8e2b96) | median/clip3/dual | 0.05 | 0.000666667 | 0.82 | 0.9123333333333333 | 224.0 |
| mass60 (eb7774150c8e2b96) | median/mean168/local_only | 0.05 | 0.000666667 | 0.7158703703703703 |  | 175.0 |
| mass60 (eb7774150c8e2b96) | median/mean168/dual | 0.05 | 0.000333333 | 0.6617777777777778 | 0.6616666666666666 | 188.0 |
| mass60 (eb7774150c8e2b96) | pca/cusum025/local_only | 0.05 | 0.00133333 | 0.8058148148148148 |  | 76.0 |
| mass60 (eb7774150c8e2b96) | pca/cusum025/dual | 0.05 | 0.001 | 0.7924814814814815 | 0.8986666666666666 | 82.0 |
| mass60 (eb7774150c8e2b96) | pca/clip3/local_only | 0.05 | 0.00166667 | 0.8108333333333333 |  | 73.0 |
| mass60 (eb7774150c8e2b96) | pca/clip3/dual | 0.05 | 0.001 | 0.7982592592592592 | 0.9123333333333333 | 78.0 |
| mass60 (eb7774150c8e2b96) | pca/mean168/local_only | 0.05 | 0.000666667 | 0.7520555555555555 |  | 94.0 |
| mass60 (eb7774150c8e2b96) | pca/mean168/dual | 0.05 | 0.000666667 | 0.7296666666666667 | 0.6616666666666666 | 97.0 |
| mass100 (eb7774150c8e2b96) | raw/cusum025/local_only | 0.05 | 0 | 0.9246777777777778 |  | 200.0 |
| mass100 (eb7774150c8e2b96) | raw/cusum025/dual | 0.05 | 0 | 0.9041888888888888 | 0.998 | 215.0 |
| mass100 (eb7774150c8e2b96) | raw/clip3/local_only | 0.05 | 0 | 0.9360444444444445 |  | 194.0 |
| mass100 (eb7774150c8e2b96) | raw/clip3/dual | 0.05 | 0 | 0.9177333333333333 | 0.9986666666666667 | 208.0 |
| mass100 (eb7774150c8e2b96) | raw/mean168/local_only | 0.05 | 0 | 0.6889777777777778 |  | 146.0 |
| mass100 (eb7774150c8e2b96) | raw/mean168/dual | 0.05 | 0 | 0.6234888888888889 | 0.991 | 149.0 |
| mass100 (eb7774150c8e2b96) | median/cusum025/local_only | 0.05 | 0 | 0.0017777777777777776 |  | 295.5 |
| mass100 (eb7774150c8e2b96) | median/cusum025/dual | 0.05 | 0 | 0.0008666666666666667 | 0.998 | 301.0 |
| mass100 (eb7774150c8e2b96) | median/clip3/local_only | 0.05 | 0 | 0.0017666666666666666 |  | 276.0 |
| mass100 (eb7774150c8e2b96) | median/clip3/dual | 0.05 | 0 | 0.0008222222222222222 | 0.9986666666666667 | 304.0 |
| mass100 (eb7774150c8e2b96) | median/mean168/local_only | 0.05 | 0 | 0.0014444444444444446 |  | 266.5 |
| mass100 (eb7774150c8e2b96) | median/mean168/dual | 0.05 | 0 | 0.0007777777777777778 | 0.991 | 299.5 |
| mass100 (eb7774150c8e2b96) | pca/cusum025/local_only | 0.05 | 0 | 0.41534444444444446 |  | 84.0 |
| mass100 (eb7774150c8e2b96) | pca/cusum025/dual | 0.05 | 0 | 0.4085111111111111 | 0.998 | 90.0 |
| mass100 (eb7774150c8e2b96) | pca/clip3/local_only | 0.05 | 0 | 0.4157444444444445 |  | 80.0 |
| mass100 (eb7774150c8e2b96) | pca/clip3/dual | 0.05 | 0 | 0.40882222222222225 | 0.9986666666666667 | 86.0 |
| mass100 (eb7774150c8e2b96) | pca/mean168/local_only | 0.05 | 0 | 0.41120000000000007 |  | 106.0 |
| mass100 (eb7774150c8e2b96) | pca/mean168/dual | 0.05 | 0 | 0.3974555555555556 | 0.991 | 110.0 |
| common_pulse (eb7774150c8e2b96) | raw/cusum025/local_only | 0.05 | 0 | 0.08009999999999999 |  | 68.0 |
| common_pulse (eb7774150c8e2b96) | raw/cusum025/dual | 0.05 | 0 | 0.0547 | 0.159 | 69.0 |
| common_pulse (eb7774150c8e2b96) | raw/clip3/local_only | 0.05 | 0 | 0.08454444444444444 |  | 67.0 |
| common_pulse (eb7774150c8e2b96) | raw/clip3/dual | 0.05 | 0 | 0.05747777777777777 | 0.16833333333333333 | 69.0 |
| common_pulse (eb7774150c8e2b96) | raw/mean168/local_only | 0.05 | 0 | 0.07304444444444445 |  | 81.0 |
| common_pulse (eb7774150c8e2b96) | raw/mean168/dual | 0.05 | 0 | 0.04974444444444445 | 0.167 | 84.0 |
| common_pulse (eb7774150c8e2b96) | median/cusum025/local_only | 0.05 | 0 | 0.0013222222222222222 |  | 302.0 |
| common_pulse (eb7774150c8e2b96) | median/cusum025/dual | 0.05 | 0 | 0.0006666666666666666 | 0.159 | 368.5 |
| common_pulse (eb7774150c8e2b96) | median/clip3/local_only | 0.05 | 0 | 0.0013888888888888894 |  | 292.0 |
| common_pulse (eb7774150c8e2b96) | median/clip3/dual | 0.05 | 0 | 0.0007111111111111111 | 0.16833333333333333 | 341.0 |
| common_pulse (eb7774150c8e2b96) | median/mean168/local_only | 0.05 | 0 | 0.0013777777777777777 |  | 263.5 |
| common_pulse (eb7774150c8e2b96) | median/mean168/dual | 0.05 | 0 | 0.0007555555555555555 | 0.167 | 282.5 |
| common_pulse (eb7774150c8e2b96) | pca/cusum025/local_only | 0.05 | 0 | 0.1880111111111111 |  | 51.0 |
| common_pulse (eb7774150c8e2b96) | pca/cusum025/dual | 0.05 | 0 | 0.16787777777777776 | 0.159 | 53.0 |
| common_pulse (eb7774150c8e2b96) | pca/clip3/local_only | 0.05 | 0 | 0.19676666666666665 |  | 50.0 |
| common_pulse (eb7774150c8e2b96) | pca/clip3/dual | 0.05 | 0 | 0.17875555555555556 | 0.16833333333333333 | 52.0 |
| common_pulse (eb7774150c8e2b96) | pca/mean168/local_only | 0.05 | 0 | 0.13371111111111111 |  | 70.0 |
| common_pulse (eb7774150c8e2b96) | pca/mean168/dual | 0.05 | 0 | 0.11285555555555553 | 0.167 | 71.0 |
