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
| null (925aa12105a69df8) | raw/cusum025/local_only | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | raw/cusum025/dual | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | raw/clip3/local_only | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | raw/clip3/dual | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | raw/mean168/local_only | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | raw/mean168/dual | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | median/cusum025/local_only | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | median/cusum025/dual | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | median/clip3/local_only | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | median/clip3/dual | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | median/mean168/local_only | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | median/mean168/dual | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | pca/cusum025/local_only | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | pca/cusum025/dual | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | pca/clip3/local_only | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | pca/clip3/dual | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | pca/mean168/local_only | 0.05 | 0 |  |  |  |
| null (925aa12105a69df8) | pca/mean168/dual | 0.05 | 0 |  |  |  |
| local10 (925aa12105a69df8) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (925aa12105a69df8) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (925aa12105a69df8) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (925aa12105a69df8) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (925aa12105a69df8) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (925aa12105a69df8) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (925aa12105a69df8) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (925aa12105a69df8) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (925aa12105a69df8) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (925aa12105a69df8) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (925aa12105a69df8) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (925aa12105a69df8) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (925aa12105a69df8) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (925aa12105a69df8) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (925aa12105a69df8) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (925aa12105a69df8) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (925aa12105a69df8) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (925aa12105a69df8) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (925aa12105a69df8) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (925aa12105a69df8) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (925aa12105a69df8) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (925aa12105a69df8) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (925aa12105a69df8) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (925aa12105a69df8) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (925aa12105a69df8) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (925aa12105a69df8) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (925aa12105a69df8) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (925aa12105a69df8) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (925aa12105a69df8) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (925aa12105a69df8) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (925aa12105a69df8) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (925aa12105a69df8) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (925aa12105a69df8) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (925aa12105a69df8) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (925aa12105a69df8) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (925aa12105a69df8) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (925aa12105a69df8) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (925aa12105a69df8) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (925aa12105a69df8) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (925aa12105a69df8) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (925aa12105a69df8) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (925aa12105a69df8) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (925aa12105a69df8) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (925aa12105a69df8) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (925aa12105a69df8) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (925aa12105a69df8) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (925aa12105a69df8) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (925aa12105a69df8) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (925aa12105a69df8) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (925aa12105a69df8) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (925aa12105a69df8) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (925aa12105a69df8) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (925aa12105a69df8) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (925aa12105a69df8) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (925aa12105a69df8) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (925aa12105a69df8) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (925aa12105a69df8) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (925aa12105a69df8) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (925aa12105a69df8) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (925aa12105a69df8) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (925aa12105a69df8) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (925aa12105a69df8) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (925aa12105a69df8) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (925aa12105a69df8) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (925aa12105a69df8) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (925aa12105a69df8) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (925aa12105a69df8) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (925aa12105a69df8) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (925aa12105a69df8) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (925aa12105a69df8) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (925aa12105a69df8) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (925aa12105a69df8) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| null (53552ade092c4153) | raw/cusum025/local_only | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | raw/cusum025/dual | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | raw/clip3/local_only | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | raw/clip3/dual | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | raw/mean168/local_only | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | raw/mean168/dual | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | median/cusum025/local_only | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | median/cusum025/dual | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | median/clip3/local_only | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | median/clip3/dual | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | median/mean168/local_only | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | median/mean168/dual | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | pca/cusum025/local_only | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | pca/cusum025/dual | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | pca/clip3/local_only | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | pca/clip3/dual | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | pca/mean168/local_only | 0.05 | 0 |  |  |  |
| null (53552ade092c4153) | pca/mean168/dual | 0.05 | 0 |  |  |  |
| local10 (53552ade092c4153) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (53552ade092c4153) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (53552ade092c4153) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (53552ade092c4153) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (53552ade092c4153) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (53552ade092c4153) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (53552ade092c4153) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (53552ade092c4153) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (53552ade092c4153) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (53552ade092c4153) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (53552ade092c4153) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (53552ade092c4153) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (53552ade092c4153) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (53552ade092c4153) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (53552ade092c4153) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (53552ade092c4153) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (53552ade092c4153) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (53552ade092c4153) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (53552ade092c4153) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (53552ade092c4153) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (53552ade092c4153) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (53552ade092c4153) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (53552ade092c4153) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (53552ade092c4153) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (53552ade092c4153) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (53552ade092c4153) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (53552ade092c4153) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (53552ade092c4153) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (53552ade092c4153) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (53552ade092c4153) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (53552ade092c4153) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (53552ade092c4153) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (53552ade092c4153) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (53552ade092c4153) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (53552ade092c4153) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (53552ade092c4153) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (53552ade092c4153) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (53552ade092c4153) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (53552ade092c4153) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (53552ade092c4153) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (53552ade092c4153) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (53552ade092c4153) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (53552ade092c4153) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (53552ade092c4153) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (53552ade092c4153) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (53552ade092c4153) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (53552ade092c4153) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (53552ade092c4153) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (53552ade092c4153) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (53552ade092c4153) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (53552ade092c4153) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (53552ade092c4153) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (53552ade092c4153) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (53552ade092c4153) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (53552ade092c4153) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (53552ade092c4153) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (53552ade092c4153) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (53552ade092c4153) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (53552ade092c4153) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (53552ade092c4153) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (53552ade092c4153) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (53552ade092c4153) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (53552ade092c4153) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (53552ade092c4153) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (53552ade092c4153) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (53552ade092c4153) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (53552ade092c4153) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (53552ade092c4153) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (53552ade092c4153) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (53552ade092c4153) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (53552ade092c4153) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (53552ade092c4153) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| null (c8e7477b979853e7) | raw/cusum025/local_only | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | raw/cusum025/dual | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | raw/clip3/local_only | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | raw/clip3/dual | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | raw/mean168/local_only | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | raw/mean168/dual | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | median/cusum025/local_only | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | median/cusum025/dual | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | median/clip3/local_only | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | median/clip3/dual | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | median/mean168/local_only | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | median/mean168/dual | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | pca/cusum025/local_only | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | pca/cusum025/dual | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | pca/clip3/local_only | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | pca/clip3/dual | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | pca/mean168/local_only | 0.05 | 0 |  |  |  |
| null (c8e7477b979853e7) | pca/mean168/dual | 0.05 | 0 |  |  |  |
| local10 (c8e7477b979853e7) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (c8e7477b979853e7) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (c8e7477b979853e7) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (c8e7477b979853e7) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (c8e7477b979853e7) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (c8e7477b979853e7) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (c8e7477b979853e7) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (c8e7477b979853e7) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (c8e7477b979853e7) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (c8e7477b979853e7) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (c8e7477b979853e7) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (c8e7477b979853e7) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (c8e7477b979853e7) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (c8e7477b979853e7) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (c8e7477b979853e7) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (c8e7477b979853e7) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (c8e7477b979853e7) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (c8e7477b979853e7) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (c8e7477b979853e7) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (c8e7477b979853e7) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (c8e7477b979853e7) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (c8e7477b979853e7) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (c8e7477b979853e7) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (c8e7477b979853e7) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (c8e7477b979853e7) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (c8e7477b979853e7) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (c8e7477b979853e7) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (c8e7477b979853e7) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (c8e7477b979853e7) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (c8e7477b979853e7) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (c8e7477b979853e7) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (c8e7477b979853e7) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (c8e7477b979853e7) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (c8e7477b979853e7) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (c8e7477b979853e7) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (c8e7477b979853e7) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (c8e7477b979853e7) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (c8e7477b979853e7) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (c8e7477b979853e7) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (c8e7477b979853e7) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (c8e7477b979853e7) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (c8e7477b979853e7) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (c8e7477b979853e7) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (c8e7477b979853e7) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (c8e7477b979853e7) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (c8e7477b979853e7) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (c8e7477b979853e7) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (c8e7477b979853e7) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (c8e7477b979853e7) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (c8e7477b979853e7) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (c8e7477b979853e7) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (c8e7477b979853e7) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (c8e7477b979853e7) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (c8e7477b979853e7) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (c8e7477b979853e7) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (c8e7477b979853e7) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (c8e7477b979853e7) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (c8e7477b979853e7) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (c8e7477b979853e7) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (c8e7477b979853e7) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (c8e7477b979853e7) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (c8e7477b979853e7) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (c8e7477b979853e7) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (c8e7477b979853e7) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (c8e7477b979853e7) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (c8e7477b979853e7) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (c8e7477b979853e7) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (c8e7477b979853e7) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (c8e7477b979853e7) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (c8e7477b979853e7) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (c8e7477b979853e7) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (c8e7477b979853e7) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| null (eb7774150c8e2b96) | raw/cusum025/local_only | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | raw/cusum025/dual | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | raw/clip3/local_only | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | raw/clip3/dual | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | raw/mean168/local_only | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | raw/mean168/dual | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | median/cusum025/local_only | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | median/cusum025/dual | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | median/clip3/local_only | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | median/clip3/dual | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | median/mean168/local_only | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | median/mean168/dual | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | pca/cusum025/local_only | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | pca/cusum025/dual | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | pca/clip3/local_only | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | pca/clip3/dual | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | pca/mean168/local_only | 0.05 | 0 |  |  |  |
| null (eb7774150c8e2b96) | pca/mean168/dual | 0.05 | 0 |  |  |  |
| local10 (eb7774150c8e2b96) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (eb7774150c8e2b96) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (eb7774150c8e2b96) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (eb7774150c8e2b96) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (eb7774150c8e2b96) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (eb7774150c8e2b96) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (eb7774150c8e2b96) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (eb7774150c8e2b96) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (eb7774150c8e2b96) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (eb7774150c8e2b96) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (eb7774150c8e2b96) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (eb7774150c8e2b96) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (eb7774150c8e2b96) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (eb7774150c8e2b96) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (eb7774150c8e2b96) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (eb7774150c8e2b96) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| local10 (eb7774150c8e2b96) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| local10 (eb7774150c8e2b96) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (eb7774150c8e2b96) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (eb7774150c8e2b96) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (eb7774150c8e2b96) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (eb7774150c8e2b96) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (eb7774150c8e2b96) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (eb7774150c8e2b96) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (eb7774150c8e2b96) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (eb7774150c8e2b96) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (eb7774150c8e2b96) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (eb7774150c8e2b96) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (eb7774150c8e2b96) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (eb7774150c8e2b96) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (eb7774150c8e2b96) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (eb7774150c8e2b96) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (eb7774150c8e2b96) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (eb7774150c8e2b96) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass60 (eb7774150c8e2b96) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass60 (eb7774150c8e2b96) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (eb7774150c8e2b96) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (eb7774150c8e2b96) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (eb7774150c8e2b96) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (eb7774150c8e2b96) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (eb7774150c8e2b96) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (eb7774150c8e2b96) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (eb7774150c8e2b96) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (eb7774150c8e2b96) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (eb7774150c8e2b96) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (eb7774150c8e2b96) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (eb7774150c8e2b96) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (eb7774150c8e2b96) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (eb7774150c8e2b96) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (eb7774150c8e2b96) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (eb7774150c8e2b96) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (eb7774150c8e2b96) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| mass100 (eb7774150c8e2b96) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| mass100 (eb7774150c8e2b96) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (eb7774150c8e2b96) | raw/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (eb7774150c8e2b96) | raw/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (eb7774150c8e2b96) | raw/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (eb7774150c8e2b96) | raw/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (eb7774150c8e2b96) | raw/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (eb7774150c8e2b96) | raw/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (eb7774150c8e2b96) | median/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (eb7774150c8e2b96) | median/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (eb7774150c8e2b96) | median/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (eb7774150c8e2b96) | median/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (eb7774150c8e2b96) | median/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (eb7774150c8e2b96) | median/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (eb7774150c8e2b96) | pca/cusum025/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (eb7774150c8e2b96) | pca/cusum025/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (eb7774150c8e2b96) | pca/clip3/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (eb7774150c8e2b96) | pca/clip3/dual | 0.05 | 0 | 0.0 | 0.0 |  |
| common_pulse (eb7774150c8e2b96) | pca/mean168/local_only | 0.05 | 0 | 0.0 |  |  |
| common_pulse (eb7774150c8e2b96) | pca/mean168/dual | 0.05 | 0 | 0.0 | 0.0 |  |
