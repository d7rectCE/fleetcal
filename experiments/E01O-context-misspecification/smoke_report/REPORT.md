# O: complete numerical summary

Exploratory known-DGP training, not fitted calibration or acceptance of q=0.0005.
Each seed cohort has independent training AND evaluation. Pooled intervals describe evaluation conditional on those two fitted thresholds, not uncertainty across an unlimited number of trained thresholds.
Power comparisons require attained-level review. Pointwise intervals; normal EV intervals can be inaccurate for rare clustered alerts. Zero events do not establish zero risk.
First alarm per channel; detections exclude pre-change alarms. Global alerts are ONE separate decision and never count as detection of all models.
N: V is healthy-model local alerts plus a false global alert if no model changed. Premature alerts are also reported separately and added in mean_V_with_premature.
O: covariate_shift/measurement_error are contextual-null stress tests. Raw unconditional MAE can change under covariate_shift; those alerts are not automatically false for the original target.
Loss through first alarm includes the observation triggering the alarm. Premature alarms consume the decision and cannot be interpreted as successful prevention.

| scene | method | budget | E[V] | found | global found | delay |
|---|---|---:|---:|---:|---:|---:|
| null (06b03e28142787b7) | raw/cusum025 | 0.05 | 0 |  |  |  |
| null (06b03e28142787b7) | raw/cusum025 | 0.005 | 0 |  |  |  |
| null (06b03e28142787b7) | raw/clip3 | 0.05 | 0 |  |  |  |
| null (06b03e28142787b7) | raw/clip3 | 0.005 | 0 |  |  |  |
| null (06b03e28142787b7) | raw/mean168 | 0.05 | 0 |  |  |  |
| null (06b03e28142787b7) | raw/mean168 | 0.005 | 0 |  |  |  |
| null (06b03e28142787b7) | x_only/cusum025 | 0.05 | 0 |  |  |  |
| null (06b03e28142787b7) | x_only/cusum025 | 0.005 | 0 |  |  |  |
| null (06b03e28142787b7) | x_only/clip3 | 0.05 | 0 |  |  |  |
| null (06b03e28142787b7) | x_only/clip3 | 0.005 | 0 |  |  |  |
| null (06b03e28142787b7) | x_only/mean168 | 0.05 | 0 |  |  |  |
| null (06b03e28142787b7) | x_only/mean168 | 0.005 | 0 |  |  |  |
| null (06b03e28142787b7) | linear_xw/cusum025 | 0.05 | 0 |  |  |  |
| null (06b03e28142787b7) | linear_xw/cusum025 | 0.005 | 0 |  |  |  |
| null (06b03e28142787b7) | linear_xw/clip3 | 0.05 | 0 |  |  |  |
| null (06b03e28142787b7) | linear_xw/clip3 | 0.005 | 0 |  |  |  |
| null (06b03e28142787b7) | linear_xw/mean168 | 0.05 | 0 |  |  |  |
| null (06b03e28142787b7) | linear_xw/mean168 | 0.005 | 0 |  |  |  |
| null (06b03e28142787b7) | quadratic_xw/cusum025 | 0.05 | 0 |  |  |  |
| null (06b03e28142787b7) | quadratic_xw/cusum025 | 0.005 | 0 |  |  |  |
| null (06b03e28142787b7) | quadratic_xw/clip3 | 0.05 | 0 |  |  |  |
| null (06b03e28142787b7) | quadratic_xw/clip3 | 0.005 | 0 |  |  |  |
| null (06b03e28142787b7) | quadratic_xw/mean168 | 0.05 | 0 |  |  |  |
| null (06b03e28142787b7) | quadratic_xw/mean168 | 0.005 | 0 |  |  |  |
| null (06b03e28142787b7) | oracle_context/cusum025 | 0.05 | 0 |  |  |  |
| null (06b03e28142787b7) | oracle_context/cusum025 | 0.005 | 0 |  |  |  |
| null (06b03e28142787b7) | oracle_context/clip3 | 0.05 | 0 |  |  |  |
| null (06b03e28142787b7) | oracle_context/clip3 | 0.005 | 0 |  |  |  |
| null (06b03e28142787b7) | oracle_context/mean168 | 0.05 | 0 |  |  |  |
| null (06b03e28142787b7) | oracle_context/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | raw/cusum025 | 0.05 | 0.25 |  |  |  |
| covariate_shift (06b03e28142787b7) | raw/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | raw/clip3 | 0.05 | 0.25 |  |  |  |
| covariate_shift (06b03e28142787b7) | raw/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | raw/mean168 | 0.05 | 0.25 |  |  |  |
| covariate_shift (06b03e28142787b7) | raw/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | x_only/cusum025 | 0.05 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | x_only/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | x_only/clip3 | 0.05 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | x_only/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | x_only/mean168 | 0.05 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | x_only/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | linear_xw/cusum025 | 0.05 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | linear_xw/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | linear_xw/clip3 | 0.05 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | linear_xw/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | linear_xw/mean168 | 0.05 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | linear_xw/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | quadratic_xw/cusum025 | 0.05 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | quadratic_xw/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | quadratic_xw/clip3 | 0.05 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | quadratic_xw/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | quadratic_xw/mean168 | 0.05 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | quadratic_xw/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | oracle_context/cusum025 | 0.05 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | oracle_context/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | oracle_context/clip3 | 0.05 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | oracle_context/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | oracle_context/mean168 | 0.05 | 0 |  |  |  |
| covariate_shift (06b03e28142787b7) | oracle_context/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | raw/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | raw/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | raw/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | raw/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | raw/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | raw/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | x_only/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | x_only/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | x_only/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | x_only/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | x_only/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | x_only/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | linear_xw/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | linear_xw/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | linear_xw/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | linear_xw/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | linear_xw/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | linear_xw/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | quadratic_xw/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | quadratic_xw/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | quadratic_xw/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | quadratic_xw/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | quadratic_xw/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | quadratic_xw/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | oracle_context/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | oracle_context/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | oracle_context/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | oracle_context/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | oracle_context/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (06b03e28142787b7) | oracle_context/mean168 | 0.005 | 0 |  |  |  |
| loss_shift (06b03e28142787b7) | raw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | raw/mean168 | 0.05 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | x_only/cusum025 | 0.05 | 0 | 0.75 |  | 284.0 |
| loss_shift (06b03e28142787b7) | x_only/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | x_only/clip3 | 0.05 | 0 | 0.75 |  | 284.0 |
| loss_shift (06b03e28142787b7) | x_only/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | x_only/mean168 | 0.05 | 0 | 0.75 |  | 172.0 |
| loss_shift (06b03e28142787b7) | x_only/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | linear_xw/cusum025 | 0.05 | 0 | 1.0 |  | 159.0 |
| loss_shift (06b03e28142787b7) | linear_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | linear_xw/clip3 | 0.05 | 0 | 1.0 |  | 136.5 |
| loss_shift (06b03e28142787b7) | linear_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | linear_xw/mean168 | 0.05 | 0 | 1.0 |  | 141.5 |
| loss_shift (06b03e28142787b7) | linear_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | quadratic_xw/cusum025 | 0.05 | 0 | 0.75 |  | 255.0 |
| loss_shift (06b03e28142787b7) | quadratic_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | quadratic_xw/clip3 | 0.05 | 0 | 0.75 |  | 239.0 |
| loss_shift (06b03e28142787b7) | quadratic_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | quadratic_xw/mean168 | 0.05 | 0 | 0.75 |  | 246.0 |
| loss_shift (06b03e28142787b7) | quadratic_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | oracle_context/cusum025 | 0.05 | 0 | 1.0 |  | 111.0 |
| loss_shift (06b03e28142787b7) | oracle_context/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | oracle_context/clip3 | 0.05 | 0 | 1.0 |  | 108.0 |
| loss_shift (06b03e28142787b7) | oracle_context/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (06b03e28142787b7) | oracle_context/mean168 | 0.05 | 0 | 1.0 |  | 132.0 |
| loss_shift (06b03e28142787b7) | oracle_context/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (06b03e28142787b7) | raw/cusum025 | 0.05 | 0 | 0.25 |  | 429.0 |
| link_change (06b03e28142787b7) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (06b03e28142787b7) | raw/clip3 | 0.05 | 0 | 0.25 |  | 431.0 |
| link_change (06b03e28142787b7) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (06b03e28142787b7) | raw/mean168 | 0.05 | 0 | 0.5 |  | 260.5 |
| link_change (06b03e28142787b7) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (06b03e28142787b7) | x_only/cusum025 | 0.05 | 0 | 1.0 |  | 112.5 |
| link_change (06b03e28142787b7) | x_only/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (06b03e28142787b7) | x_only/clip3 | 0.05 | 0 | 1.0 |  | 111.0 |
| link_change (06b03e28142787b7) | x_only/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (06b03e28142787b7) | x_only/mean168 | 0.05 | 0 | 1.0 |  | 127.5 |
| link_change (06b03e28142787b7) | x_only/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (06b03e28142787b7) | linear_xw/cusum025 | 0.05 | 0 | 1.0 |  | 65.5 |
| link_change (06b03e28142787b7) | linear_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (06b03e28142787b7) | linear_xw/clip3 | 0.05 | 0 | 1.0 |  | 48.0 |
| link_change (06b03e28142787b7) | linear_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (06b03e28142787b7) | linear_xw/mean168 | 0.05 | 0 | 1.0 |  | 112.0 |
| link_change (06b03e28142787b7) | linear_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (06b03e28142787b7) | quadratic_xw/cusum025 | 0.05 | 0 | 0.75 |  | 115.0 |
| link_change (06b03e28142787b7) | quadratic_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (06b03e28142787b7) | quadratic_xw/clip3 | 0.05 | 0 | 0.75 |  | 108.0 |
| link_change (06b03e28142787b7) | quadratic_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (06b03e28142787b7) | quadratic_xw/mean168 | 0.05 | 0 | 0.75 |  | 121.0 |
| link_change (06b03e28142787b7) | quadratic_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (06b03e28142787b7) | oracle_context/cusum025 | 0.05 | 0 | 1.0 |  | 50.5 |
| link_change (06b03e28142787b7) | oracle_context/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (06b03e28142787b7) | oracle_context/clip3 | 0.05 | 0 | 1.0 |  | 50.0 |
| link_change (06b03e28142787b7) | oracle_context/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (06b03e28142787b7) | oracle_context/mean168 | 0.05 | 0 | 1.0 |  | 108.5 |
| link_change (06b03e28142787b7) | oracle_context/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | raw/cusum025 | 0.05 | 0 | 1.0 |  | 329.0 |
| shift_and_covariate (06b03e28142787b7) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | raw/clip3 | 0.05 | 0 | 1.0 |  | 332.5 |
| shift_and_covariate (06b03e28142787b7) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | raw/mean168 | 0.05 | 0 | 1.0 |  | 95.0 |
| shift_and_covariate (06b03e28142787b7) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | x_only/cusum025 | 0.05 | 0 | 0.5 |  | 143.5 |
| shift_and_covariate (06b03e28142787b7) | x_only/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | x_only/clip3 | 0.05 | 0 | 0.5 |  | 144.0 |
| shift_and_covariate (06b03e28142787b7) | x_only/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | x_only/mean168 | 0.05 | 0 | 0.5 |  | 126.5 |
| shift_and_covariate (06b03e28142787b7) | x_only/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | linear_xw/cusum025 | 0.05 | 0 | 1.0 |  | 83.5 |
| shift_and_covariate (06b03e28142787b7) | linear_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | linear_xw/clip3 | 0.05 | 0 | 1.0 |  | 78.0 |
| shift_and_covariate (06b03e28142787b7) | linear_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | linear_xw/mean168 | 0.05 | 0 | 1.0 |  | 108.5 |
| shift_and_covariate (06b03e28142787b7) | linear_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | quadratic_xw/cusum025 | 0.05 | 0 | 0.25 |  | 493.0 |
| shift_and_covariate (06b03e28142787b7) | quadratic_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | quadratic_xw/clip3 | 0.05 | 0 | 0.25 |  | 358.0 |
| shift_and_covariate (06b03e28142787b7) | quadratic_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | quadratic_xw/mean168 | 0.05 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | quadratic_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | oracle_context/cusum025 | 0.05 | 0 | 1.0 |  | 72.0 |
| shift_and_covariate (06b03e28142787b7) | oracle_context/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | oracle_context/clip3 | 0.05 | 0 | 1.0 |  | 66.5 |
| shift_and_covariate (06b03e28142787b7) | oracle_context/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (06b03e28142787b7) | oracle_context/mean168 | 0.05 | 0 | 1.0 |  | 93.0 |
| shift_and_covariate (06b03e28142787b7) | oracle_context/mean168 | 0.005 | 0 | 0.0 |  |  |
| null (155ff0ae61c09d68) | raw/cusum025 | 0.05 | 0 |  |  |  |
| null (155ff0ae61c09d68) | raw/cusum025 | 0.005 | 0 |  |  |  |
| null (155ff0ae61c09d68) | raw/clip3 | 0.05 | 0 |  |  |  |
| null (155ff0ae61c09d68) | raw/clip3 | 0.005 | 0 |  |  |  |
| null (155ff0ae61c09d68) | raw/mean168 | 0.05 | 0 |  |  |  |
| null (155ff0ae61c09d68) | raw/mean168 | 0.005 | 0 |  |  |  |
| null (155ff0ae61c09d68) | x_only/cusum025 | 0.05 | 0 |  |  |  |
| null (155ff0ae61c09d68) | x_only/cusum025 | 0.005 | 0 |  |  |  |
| null (155ff0ae61c09d68) | x_only/clip3 | 0.05 | 0 |  |  |  |
| null (155ff0ae61c09d68) | x_only/clip3 | 0.005 | 0 |  |  |  |
| null (155ff0ae61c09d68) | x_only/mean168 | 0.05 | 0 |  |  |  |
| null (155ff0ae61c09d68) | x_only/mean168 | 0.005 | 0 |  |  |  |
| null (155ff0ae61c09d68) | linear_xw/cusum025 | 0.05 | 0 |  |  |  |
| null (155ff0ae61c09d68) | linear_xw/cusum025 | 0.005 | 0 |  |  |  |
| null (155ff0ae61c09d68) | linear_xw/clip3 | 0.05 | 0 |  |  |  |
| null (155ff0ae61c09d68) | linear_xw/clip3 | 0.005 | 0 |  |  |  |
| null (155ff0ae61c09d68) | linear_xw/mean168 | 0.05 | 0 |  |  |  |
| null (155ff0ae61c09d68) | linear_xw/mean168 | 0.005 | 0 |  |  |  |
| null (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.05 | 0 |  |  |  |
| null (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.005 | 0 |  |  |  |
| null (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.05 | 0 |  |  |  |
| null (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.005 | 0 |  |  |  |
| null (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.05 | 0 |  |  |  |
| null (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.005 | 0 |  |  |  |
| null (155ff0ae61c09d68) | oracle_context/cusum025 | 0.05 | 0 |  |  |  |
| null (155ff0ae61c09d68) | oracle_context/cusum025 | 0.005 | 0 |  |  |  |
| null (155ff0ae61c09d68) | oracle_context/clip3 | 0.05 | 0 |  |  |  |
| null (155ff0ae61c09d68) | oracle_context/clip3 | 0.005 | 0 |  |  |  |
| null (155ff0ae61c09d68) | oracle_context/mean168 | 0.05 | 0 |  |  |  |
| null (155ff0ae61c09d68) | oracle_context/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | raw/cusum025 | 0.05 | 0.5 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | raw/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | raw/clip3 | 0.05 | 0.5 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | raw/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | raw/mean168 | 0.05 | 0.5 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | raw/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | x_only/cusum025 | 0.05 | 0.5 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | x_only/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | x_only/clip3 | 0.05 | 0.5 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | x_only/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | x_only/mean168 | 0.05 | 0.75 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | x_only/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | linear_xw/cusum025 | 0.05 | 0.75 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | linear_xw/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | linear_xw/clip3 | 0.05 | 0.75 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | linear_xw/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | linear_xw/mean168 | 0.05 | 0.75 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | linear_xw/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.05 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.05 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.05 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | oracle_context/cusum025 | 0.05 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | oracle_context/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | oracle_context/clip3 | 0.05 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | oracle_context/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | oracle_context/mean168 | 0.05 | 0 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | oracle_context/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | raw/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | raw/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | raw/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | raw/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | raw/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | raw/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | x_only/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | x_only/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | x_only/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | x_only/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | x_only/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | x_only/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | linear_xw/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | linear_xw/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | linear_xw/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | linear_xw/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | linear_xw/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | linear_xw/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | oracle_context/cusum025 | 0.05 | 0.25 |  |  |  |
| measurement_error (155ff0ae61c09d68) | oracle_context/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | oracle_context/clip3 | 0.05 | 0.25 |  |  |  |
| measurement_error (155ff0ae61c09d68) | oracle_context/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (155ff0ae61c09d68) | oracle_context/mean168 | 0.05 | 0.25 |  |  |  |
| measurement_error (155ff0ae61c09d68) | oracle_context/mean168 | 0.005 | 0 |  |  |  |
| loss_shift (155ff0ae61c09d68) | raw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | raw/mean168 | 0.05 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | x_only/cusum025 | 0.05 | 0 | 0.25 |  | 493.0 |
| loss_shift (155ff0ae61c09d68) | x_only/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | x_only/clip3 | 0.05 | 0 | 0.5 |  | 472.5 |
| loss_shift (155ff0ae61c09d68) | x_only/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | x_only/mean168 | 0.05 | 0 | 0.5 |  | 432.5 |
| loss_shift (155ff0ae61c09d68) | x_only/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | linear_xw/cusum025 | 0.05 | 0 | 0.25 |  | 490.0 |
| loss_shift (155ff0ae61c09d68) | linear_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | linear_xw/clip3 | 0.05 | 0 | 0.25 |  | 488.0 |
| loss_shift (155ff0ae61c09d68) | linear_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | linear_xw/mean168 | 0.05 | 0 | 0.25 |  | 488.0 |
| loss_shift (155ff0ae61c09d68) | linear_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.05 | 0 | 0.75 |  | 171.0 |
| loss_shift (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.05 | 0 | 0.75 |  | 171.0 |
| loss_shift (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.05 | 0 | 0.5 |  | 148.5 |
| loss_shift (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | oracle_context/cusum025 | 0.05 | 0 | 1.0 |  | 82.5 |
| loss_shift (155ff0ae61c09d68) | oracle_context/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | oracle_context/clip3 | 0.05 | 0 | 1.0 |  | 80.0 |
| loss_shift (155ff0ae61c09d68) | oracle_context/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (155ff0ae61c09d68) | oracle_context/mean168 | 0.05 | 0 | 1.0 |  | 110.5 |
| loss_shift (155ff0ae61c09d68) | oracle_context/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (155ff0ae61c09d68) | raw/cusum025 | 0.05 | 0 | 0.25 |  | 377.0 |
| link_change (155ff0ae61c09d68) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (155ff0ae61c09d68) | raw/clip3 | 0.05 | 0 | 0.25 |  | 383.0 |
| link_change (155ff0ae61c09d68) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (155ff0ae61c09d68) | raw/mean168 | 0.05 | 0 | 0.25 |  | 245.0 |
| link_change (155ff0ae61c09d68) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (155ff0ae61c09d68) | x_only/cusum025 | 0.05 | 0 | 0.75 |  | 391.0 |
| link_change (155ff0ae61c09d68) | x_only/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (155ff0ae61c09d68) | x_only/clip3 | 0.05 | 0 | 0.75 |  | 388.0 |
| link_change (155ff0ae61c09d68) | x_only/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (155ff0ae61c09d68) | x_only/mean168 | 0.05 | 0 | 0.25 |  | 268.0 |
| link_change (155ff0ae61c09d68) | x_only/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (155ff0ae61c09d68) | linear_xw/cusum025 | 0.05 | 0 | 0.5 |  | 415.5 |
| link_change (155ff0ae61c09d68) | linear_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (155ff0ae61c09d68) | linear_xw/clip3 | 0.05 | 0 | 0.5 |  | 398.5 |
| link_change (155ff0ae61c09d68) | linear_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (155ff0ae61c09d68) | linear_xw/mean168 | 0.05 | 0 | 0.25 |  | 194.0 |
| link_change (155ff0ae61c09d68) | linear_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.05 | 0 | 0.75 |  | 105.0 |
| link_change (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.05 | 0 | 0.75 |  | 87.0 |
| link_change (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.05 | 0 | 0.75 |  | 136.0 |
| link_change (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (155ff0ae61c09d68) | oracle_context/cusum025 | 0.05 | 0 | 0.5 |  | 52.5 |
| link_change (155ff0ae61c09d68) | oracle_context/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (155ff0ae61c09d68) | oracle_context/clip3 | 0.05 | 0 | 0.5 |  | 52.5 |
| link_change (155ff0ae61c09d68) | oracle_context/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (155ff0ae61c09d68) | oracle_context/mean168 | 0.05 | 0 | 0.75 |  | 103.0 |
| link_change (155ff0ae61c09d68) | oracle_context/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (155ff0ae61c09d68) | raw/cusum025 | 0.05 | 0 | 0.25 |  | 168.0 |
| shift_and_covariate (155ff0ae61c09d68) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (155ff0ae61c09d68) | raw/clip3 | 0.05 | 0 | 0.25 |  | 180.0 |
| shift_and_covariate (155ff0ae61c09d68) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (155ff0ae61c09d68) | raw/mean168 | 0.05 | 0 | 0.25 |  | 31.0 |
| shift_and_covariate (155ff0ae61c09d68) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (155ff0ae61c09d68) | x_only/cusum025 | 0.05 | 0 | 0.5 |  | 201.5 |
| shift_and_covariate (155ff0ae61c09d68) | x_only/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (155ff0ae61c09d68) | x_only/clip3 | 0.05 | 0 | 0.5 |  | 199.5 |
| shift_and_covariate (155ff0ae61c09d68) | x_only/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (155ff0ae61c09d68) | x_only/mean168 | 0.05 | 0 | 0.5 |  | 106.5 |
| shift_and_covariate (155ff0ae61c09d68) | x_only/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (155ff0ae61c09d68) | linear_xw/cusum025 | 0.05 | 0 | 0.5 |  | 231.0 |
| shift_and_covariate (155ff0ae61c09d68) | linear_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (155ff0ae61c09d68) | linear_xw/clip3 | 0.05 | 0 | 0.5 |  | 225.5 |
| shift_and_covariate (155ff0ae61c09d68) | linear_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (155ff0ae61c09d68) | linear_xw/mean168 | 0.05 | 0 | 0.5 |  | 112.0 |
| shift_and_covariate (155ff0ae61c09d68) | linear_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.05 | 0 | 0.75 |  | 257.0 |
| shift_and_covariate (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.05 | 0 | 0.75 |  | 260.0 |
| shift_and_covariate (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.05 | 0 | 0.5 |  | 204.5 |
| shift_and_covariate (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (155ff0ae61c09d68) | oracle_context/cusum025 | 0.05 | 0 | 1.0 |  | 100.0 |
| shift_and_covariate (155ff0ae61c09d68) | oracle_context/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (155ff0ae61c09d68) | oracle_context/clip3 | 0.05 | 0 | 1.0 |  | 100.5 |
| shift_and_covariate (155ff0ae61c09d68) | oracle_context/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (155ff0ae61c09d68) | oracle_context/mean168 | 0.05 | 0 | 1.0 |  | 103.0 |
| shift_and_covariate (155ff0ae61c09d68) | oracle_context/mean168 | 0.005 | 0 | 0.0 |  |  |
| null (a51edf59b7ed0a4c) | raw/cusum025 | 0.05 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | raw/cusum025 | 0.005 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | raw/clip3 | 0.05 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | raw/clip3 | 0.005 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | raw/mean168 | 0.05 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | raw/mean168 | 0.005 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | x_only/cusum025 | 0.05 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | x_only/cusum025 | 0.005 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | x_only/clip3 | 0.05 | 0.25 |  |  |  |
| null (a51edf59b7ed0a4c) | x_only/clip3 | 0.005 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | x_only/mean168 | 0.05 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | x_only/mean168 | 0.005 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.05 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.005 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.05 | 0.25 |  |  |  |
| null (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.005 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.05 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.005 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.05 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.005 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.05 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.005 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.05 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.005 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.05 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.005 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.05 | 0.25 |  |  |  |
| null (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.005 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.05 | 0 |  |  |  |
| null (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | raw/cusum025 | 0.05 | 0.25 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | raw/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | raw/clip3 | 0.05 | 0.25 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | raw/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | raw/mean168 | 0.05 | 0.25 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | raw/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | x_only/cusum025 | 0.05 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | x_only/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | x_only/clip3 | 0.05 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | x_only/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | x_only/mean168 | 0.05 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | x_only/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.05 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.05 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.05 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.05 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.05 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.05 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.05 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.05 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.05 | 0 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | raw/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | raw/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | raw/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | raw/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | raw/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | raw/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | x_only/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | x_only/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | x_only/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | x_only/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | x_only/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | x_only/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.005 | 0 |  |  |  |
| loss_shift (a51edf59b7ed0a4c) | raw/cusum025 | 0.05 | 0 | 0.25 |  | 486.0 |
| loss_shift (a51edf59b7ed0a4c) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | raw/clip3 | 0.05 | 0 | 0.25 |  | 452.0 |
| loss_shift (a51edf59b7ed0a4c) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | raw/mean168 | 0.05 | 0 | 0.25 |  | 507.0 |
| loss_shift (a51edf59b7ed0a4c) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | x_only/cusum025 | 0.05 | 0 | 0.25 |  | 525.0 |
| loss_shift (a51edf59b7ed0a4c) | x_only/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | x_only/clip3 | 0.05 | 0 | 1.0 |  | 264.5 |
| loss_shift (a51edf59b7ed0a4c) | x_only/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | x_only/mean168 | 0.05 | 0 | 0.25 |  | 532.0 |
| loss_shift (a51edf59b7ed0a4c) | x_only/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.05 | 0 | 1.0 |  | 231.0 |
| loss_shift (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.05 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.05 | 0 | 0.25 |  | 346.0 |
| loss_shift (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.05 | 0 | 1.0 |  | 218.0 |
| loss_shift (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.05 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.05 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.05 | 0 | 1.0 |  | 235.0 |
| loss_shift (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.05 | 0 | 0.0 |  |  |
| loss_shift (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | raw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | raw/mean168 | 0.05 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | x_only/cusum025 | 0.05 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | x_only/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | x_only/clip3 | 0.05 | 0 | 0.25 |  | 470.0 |
| link_change (a51edf59b7ed0a4c) | x_only/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | x_only/mean168 | 0.05 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | x_only/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.05 | 0 | 0.5 |  | 438.0 |
| link_change (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.05 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.05 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.05 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.05 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.05 | 0 | 0.25 |  | 461.0 |
| link_change (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.05 | 0 | 0.0 |  |  |
| link_change (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a51edf59b7ed0a4c) | raw/cusum025 | 0.05 | 0 | 0.5 |  | 336.5 |
| shift_and_covariate (a51edf59b7ed0a4c) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a51edf59b7ed0a4c) | raw/clip3 | 0.05 | 0 | 0.5 |  | 339.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a51edf59b7ed0a4c) | raw/mean168 | 0.05 | 0 | 0.5 |  | 127.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a51edf59b7ed0a4c) | x_only/cusum025 | 0.05 | 0 | 0.25 |  | 244.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | x_only/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a51edf59b7ed0a4c) | x_only/clip3 | 0.05 | 0 | 0.75 |  | 237.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | x_only/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a51edf59b7ed0a4c) | x_only/mean168 | 0.05 | 0 | 0.5 |  | 256.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | x_only/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.05 | 0 | 0.25 |  | 179.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.05 | 0 | 0.75 |  | 124.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.05 | 0 | 0.5 |  | 275.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.05 | 0 | 0.5 |  | 203.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.05 | 0 | 0.75 |  | 121.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.05 | 0 | 0.5 |  | 140.5 |
| shift_and_covariate (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.05 | 0 | 0.25 |  | 319.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.05 | 0 | 0.75 |  | 162.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.05 | 0 | 0.25 |  | 178.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.005 | 0 | 0.0 |  |  |
| null (a5ee41e5e212fcc0) | raw/cusum025 | 0.05 | 0.25 |  |  |  |
| null (a5ee41e5e212fcc0) | raw/cusum025 | 0.005 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | raw/clip3 | 0.05 | 0.25 |  |  |  |
| null (a5ee41e5e212fcc0) | raw/clip3 | 0.005 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | raw/mean168 | 0.05 | 0.5 |  |  |  |
| null (a5ee41e5e212fcc0) | raw/mean168 | 0.005 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | x_only/cusum025 | 0.05 | 0.25 |  |  |  |
| null (a5ee41e5e212fcc0) | x_only/cusum025 | 0.005 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | x_only/clip3 | 0.05 | 0.25 |  |  |  |
| null (a5ee41e5e212fcc0) | x_only/clip3 | 0.005 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | x_only/mean168 | 0.05 | 0.25 |  |  |  |
| null (a5ee41e5e212fcc0) | x_only/mean168 | 0.005 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.05 | 0.25 |  |  |  |
| null (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.005 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.05 | 0.5 |  |  |  |
| null (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.005 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.05 | 0.25 |  |  |  |
| null (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.005 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.05 | 0.5 |  |  |  |
| null (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.005 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.05 | 0.25 |  |  |  |
| null (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.005 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.05 | 0.25 |  |  |  |
| null (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.005 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.05 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.005 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.05 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.005 | 0 |  |  |  |
| null (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.05 | 0.25 |  |  |  |
| null (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | raw/cusum025 | 0.05 | 0.25 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | raw/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | raw/clip3 | 0.05 | 0.25 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | raw/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | raw/mean168 | 0.05 | 0.25 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | raw/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | x_only/cusum025 | 0.05 | 0.5 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | x_only/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | x_only/clip3 | 0.05 | 0.5 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | x_only/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | x_only/mean168 | 0.05 | 0.5 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | x_only/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.05 | 0.5 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.05 | 0.5 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.05 | 0.5 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.05 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.05 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.05 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.005 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.05 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.005 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.05 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.005 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.05 | 0 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | raw/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | raw/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | raw/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | raw/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | raw/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | raw/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | x_only/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | x_only/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | x_only/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | x_only/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | x_only/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | x_only/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.005 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.05 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.005 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.05 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.005 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.05 | 0 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.005 | 0 |  |  |  |
| loss_shift (a5ee41e5e212fcc0) | raw/cusum025 | 0.05 | 0 | 0.5 |  | 448.5 |
| loss_shift (a5ee41e5e212fcc0) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a5ee41e5e212fcc0) | raw/clip3 | 0.05 | 0 | 0.5 |  | 448.5 |
| loss_shift (a5ee41e5e212fcc0) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a5ee41e5e212fcc0) | raw/mean168 | 0.05 | 0 | 0.5 |  | 283.5 |
| loss_shift (a5ee41e5e212fcc0) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a5ee41e5e212fcc0) | x_only/cusum025 | 0.05 | 0 | 0.5 |  | 435.5 |
| loss_shift (a5ee41e5e212fcc0) | x_only/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a5ee41e5e212fcc0) | x_only/clip3 | 0.05 | 0 | 0.5 |  | 433.0 |
| loss_shift (a5ee41e5e212fcc0) | x_only/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a5ee41e5e212fcc0) | x_only/mean168 | 0.05 | 0 | 0.5 |  | 365.5 |
| loss_shift (a5ee41e5e212fcc0) | x_only/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.05 | 0 | 0.5 |  | 420.0 |
| loss_shift (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.05 | 0 | 0.75 |  | 465.0 |
| loss_shift (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.05 | 0 | 0.5 |  | 433.5 |
| loss_shift (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.05 | 0 | 0.25 |  | 511.0 |
| loss_shift (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.05 | 0 | 0.5 |  | 298.5 |
| loss_shift (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.05 | 0 | 0.25 |  | 517.0 |
| loss_shift (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.05 | 0 | 0.5 |  | 443.5 |
| loss_shift (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.05 | 0 | 1.0 |  | 343.0 |
| loss_shift (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.005 | 0 | 0.0 |  |  |
| loss_shift (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.05 | 0 | 0.5 |  | 357.5 |
| loss_shift (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | raw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | raw/mean168 | 0.05 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | x_only/cusum025 | 0.05 | 0 | 0.75 |  | 399.0 |
| link_change (a5ee41e5e212fcc0) | x_only/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | x_only/clip3 | 0.05 | 0 | 0.75 |  | 395.0 |
| link_change (a5ee41e5e212fcc0) | x_only/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | x_only/mean168 | 0.05 | 0 | 0.75 |  | 219.0 |
| link_change (a5ee41e5e212fcc0) | x_only/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.05 | 0 | 0.75 |  | 297.0 |
| link_change (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.05 | 0 | 0.75 |  | 265.0 |
| link_change (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.05 | 0 | 0.5 |  | 196.0 |
| link_change (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.05 | 0 | 0.5 |  | 182.5 |
| link_change (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.05 | 0 | 0.75 |  | 67.0 |
| link_change (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.05 | 0 | 0.75 |  | 133.0 |
| link_change (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.05 | 0 | 0.5 |  | 388.5 |
| link_change (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.005 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.05 | 0 | 0.75 |  | 181.0 |
| link_change (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.005 | 0 | 0.0 |  |  |
| link_change (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.05 | 0 | 0.75 |  | 209.0 |
| link_change (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a5ee41e5e212fcc0) | raw/cusum025 | 0.05 | 0 | 0.75 |  | 238.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a5ee41e5e212fcc0) | raw/clip3 | 0.05 | 0 | 0.75 |  | 258.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a5ee41e5e212fcc0) | raw/mean168 | 0.05 | 0 | 0.75 |  | 66.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a5ee41e5e212fcc0) | x_only/cusum025 | 0.05 | 0 | 0.75 |  | 152.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | x_only/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a5ee41e5e212fcc0) | x_only/clip3 | 0.05 | 0 | 0.75 |  | 149.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | x_only/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a5ee41e5e212fcc0) | x_only/mean168 | 0.05 | 0 | 0.75 |  | 80.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | x_only/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.05 | 0 | 0.75 |  | 124.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.05 | 0 | 0.75 |  | 122.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.05 | 0 | 0.75 |  | 76.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.05 | 0 | 1.0 |  | 187.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.05 | 0 | 1.0 |  | 142.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.05 | 0 | 0.75 |  | 91.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.05 | 0 | 1.0 |  | 280.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.05 | 0 | 0.75 |  | 80.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.005 | 0 | 0.0 |  |  |
| shift_and_covariate (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.05 | 0 | 0.75 |  | 96.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.005 | 0 | 0.0 |  |  |
