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
| null (06b03e28142787b7) | raw/cusum025 | 0.05 | 0.04885 |  |  |  |
| null (06b03e28142787b7) | raw/cusum025 | 0.005 | 0.00545 |  |  |  |
| null (06b03e28142787b7) | raw/clip3 | 0.05 | 0.049 |  |  |  |
| null (06b03e28142787b7) | raw/clip3 | 0.005 | 0.0053 |  |  |  |
| null (06b03e28142787b7) | raw/mean168 | 0.05 | 0.05205 |  |  |  |
| null (06b03e28142787b7) | raw/mean168 | 0.005 | 0.0054 |  |  |  |
| null (06b03e28142787b7) | x_only/cusum025 | 0.05 | 0.04935 |  |  |  |
| null (06b03e28142787b7) | x_only/cusum025 | 0.005 | 0.005 |  |  |  |
| null (06b03e28142787b7) | x_only/clip3 | 0.05 | 0.04965 |  |  |  |
| null (06b03e28142787b7) | x_only/clip3 | 0.005 | 0.0048 |  |  |  |
| null (06b03e28142787b7) | x_only/mean168 | 0.05 | 0.05085 |  |  |  |
| null (06b03e28142787b7) | x_only/mean168 | 0.005 | 0.00555 |  |  |  |
| null (06b03e28142787b7) | linear_xw/cusum025 | 0.05 | 0.04875 |  |  |  |
| null (06b03e28142787b7) | linear_xw/cusum025 | 0.005 | 0.0049 |  |  |  |
| null (06b03e28142787b7) | linear_xw/clip3 | 0.05 | 0.04915 |  |  |  |
| null (06b03e28142787b7) | linear_xw/clip3 | 0.005 | 0.00465 |  |  |  |
| null (06b03e28142787b7) | linear_xw/mean168 | 0.05 | 0.04615 |  |  |  |
| null (06b03e28142787b7) | linear_xw/mean168 | 0.005 | 0.005 |  |  |  |
| null (06b03e28142787b7) | quadratic_xw/cusum025 | 0.05 | 0.0495 |  |  |  |
| null (06b03e28142787b7) | quadratic_xw/cusum025 | 0.005 | 0.0051 |  |  |  |
| null (06b03e28142787b7) | quadratic_xw/clip3 | 0.05 | 0.04965 |  |  |  |
| null (06b03e28142787b7) | quadratic_xw/clip3 | 0.005 | 0.00505 |  |  |  |
| null (06b03e28142787b7) | quadratic_xw/mean168 | 0.05 | 0.04955 |  |  |  |
| null (06b03e28142787b7) | quadratic_xw/mean168 | 0.005 | 0.00545 |  |  |  |
| null (06b03e28142787b7) | oracle_context/cusum025 | 0.05 | 0.0482 |  |  |  |
| null (06b03e28142787b7) | oracle_context/cusum025 | 0.005 | 0.0045 |  |  |  |
| null (06b03e28142787b7) | oracle_context/clip3 | 0.05 | 0.0483 |  |  |  |
| null (06b03e28142787b7) | oracle_context/clip3 | 0.005 | 0.00415 |  |  |  |
| null (06b03e28142787b7) | oracle_context/mean168 | 0.05 | 0.04905 |  |  |  |
| null (06b03e28142787b7) | oracle_context/mean168 | 0.005 | 0.0044 |  |  |  |
| covariate_shift (06b03e28142787b7) | raw/cusum025 | 0.05 | 0.346875 |  |  |  |
| covariate_shift (06b03e28142787b7) | raw/cusum025 | 0.005 | 0.301125 |  |  |  |
| covariate_shift (06b03e28142787b7) | raw/clip3 | 0.05 | 0.34675 |  |  |  |
| covariate_shift (06b03e28142787b7) | raw/clip3 | 0.005 | 0.29925 |  |  |  |
| covariate_shift (06b03e28142787b7) | raw/mean168 | 0.05 | 0.373125 |  |  |  |
| covariate_shift (06b03e28142787b7) | raw/mean168 | 0.005 | 0.315875 |  |  |  |
| covariate_shift (06b03e28142787b7) | x_only/cusum025 | 0.05 | 0.07475 |  |  |  |
| covariate_shift (06b03e28142787b7) | x_only/cusum025 | 0.005 | 0.01975 |  |  |  |
| covariate_shift (06b03e28142787b7) | x_only/clip3 | 0.05 | 0.075625 |  |  |  |
| covariate_shift (06b03e28142787b7) | x_only/clip3 | 0.005 | 0.0195 |  |  |  |
| covariate_shift (06b03e28142787b7) | x_only/mean168 | 0.05 | 0.080125 |  |  |  |
| covariate_shift (06b03e28142787b7) | x_only/mean168 | 0.005 | 0.021125 |  |  |  |
| covariate_shift (06b03e28142787b7) | linear_xw/cusum025 | 0.05 | 0.068875 |  |  |  |
| covariate_shift (06b03e28142787b7) | linear_xw/cusum025 | 0.005 | 0.014375 |  |  |  |
| covariate_shift (06b03e28142787b7) | linear_xw/clip3 | 0.05 | 0.07 |  |  |  |
| covariate_shift (06b03e28142787b7) | linear_xw/clip3 | 0.005 | 0.014625 |  |  |  |
| covariate_shift (06b03e28142787b7) | linear_xw/mean168 | 0.05 | 0.0695 |  |  |  |
| covariate_shift (06b03e28142787b7) | linear_xw/mean168 | 0.005 | 0.013875 |  |  |  |
| covariate_shift (06b03e28142787b7) | quadratic_xw/cusum025 | 0.05 | 0.120375 |  |  |  |
| covariate_shift (06b03e28142787b7) | quadratic_xw/cusum025 | 0.005 | 0.06375 |  |  |  |
| covariate_shift (06b03e28142787b7) | quadratic_xw/clip3 | 0.05 | 0.1215 |  |  |  |
| covariate_shift (06b03e28142787b7) | quadratic_xw/clip3 | 0.005 | 0.0635 |  |  |  |
| covariate_shift (06b03e28142787b7) | quadratic_xw/mean168 | 0.05 | 0.119125 |  |  |  |
| covariate_shift (06b03e28142787b7) | quadratic_xw/mean168 | 0.005 | 0.053875 |  |  |  |
| covariate_shift (06b03e28142787b7) | oracle_context/cusum025 | 0.05 | 0.05375 |  |  |  |
| covariate_shift (06b03e28142787b7) | oracle_context/cusum025 | 0.005 | 0.00475 |  |  |  |
| covariate_shift (06b03e28142787b7) | oracle_context/clip3 | 0.05 | 0.05425 |  |  |  |
| covariate_shift (06b03e28142787b7) | oracle_context/clip3 | 0.005 | 0.0045 |  |  |  |
| covariate_shift (06b03e28142787b7) | oracle_context/mean168 | 0.05 | 0.05 |  |  |  |
| covariate_shift (06b03e28142787b7) | oracle_context/mean168 | 0.005 | 0.004375 |  |  |  |
| measurement_error (06b03e28142787b7) | raw/cusum025 | 0.05 | 0.051 |  |  |  |
| measurement_error (06b03e28142787b7) | raw/cusum025 | 0.005 | 0.00625 |  |  |  |
| measurement_error (06b03e28142787b7) | raw/clip3 | 0.05 | 0.05075 |  |  |  |
| measurement_error (06b03e28142787b7) | raw/clip3 | 0.005 | 0.006 |  |  |  |
| measurement_error (06b03e28142787b7) | raw/mean168 | 0.05 | 0.05325 |  |  |  |
| measurement_error (06b03e28142787b7) | raw/mean168 | 0.005 | 0.0045 |  |  |  |
| measurement_error (06b03e28142787b7) | x_only/cusum025 | 0.05 | 0.105 |  |  |  |
| measurement_error (06b03e28142787b7) | x_only/cusum025 | 0.005 | 0.01075 |  |  |  |
| measurement_error (06b03e28142787b7) | x_only/clip3 | 0.05 | 0.090875 |  |  |  |
| measurement_error (06b03e28142787b7) | x_only/clip3 | 0.005 | 0.009125 |  |  |  |
| measurement_error (06b03e28142787b7) | x_only/mean168 | 0.05 | 0.089875 |  |  |  |
| measurement_error (06b03e28142787b7) | x_only/mean168 | 0.005 | 0.01175 |  |  |  |
| measurement_error (06b03e28142787b7) | linear_xw/cusum025 | 0.05 | 0.142875 |  |  |  |
| measurement_error (06b03e28142787b7) | linear_xw/cusum025 | 0.005 | 0.02425 |  |  |  |
| measurement_error (06b03e28142787b7) | linear_xw/clip3 | 0.05 | 0.12775 |  |  |  |
| measurement_error (06b03e28142787b7) | linear_xw/clip3 | 0.005 | 0.0195 |  |  |  |
| measurement_error (06b03e28142787b7) | linear_xw/mean168 | 0.05 | 0.10575 |  |  |  |
| measurement_error (06b03e28142787b7) | linear_xw/mean168 | 0.005 | 0.017875 |  |  |  |
| measurement_error (06b03e28142787b7) | quadratic_xw/cusum025 | 0.05 | 0.196625 |  |  |  |
| measurement_error (06b03e28142787b7) | quadratic_xw/cusum025 | 0.005 | 0.063 |  |  |  |
| measurement_error (06b03e28142787b7) | quadratic_xw/clip3 | 0.05 | 0.175875 |  |  |  |
| measurement_error (06b03e28142787b7) | quadratic_xw/clip3 | 0.005 | 0.050875 |  |  |  |
| measurement_error (06b03e28142787b7) | quadratic_xw/mean168 | 0.05 | 0.187125 |  |  |  |
| measurement_error (06b03e28142787b7) | quadratic_xw/mean168 | 0.005 | 0.05975 |  |  |  |
| measurement_error (06b03e28142787b7) | oracle_context/cusum025 | 0.05 | 0.048375 |  |  |  |
| measurement_error (06b03e28142787b7) | oracle_context/cusum025 | 0.005 | 0.005875 |  |  |  |
| measurement_error (06b03e28142787b7) | oracle_context/clip3 | 0.05 | 0.049625 |  |  |  |
| measurement_error (06b03e28142787b7) | oracle_context/clip3 | 0.005 | 0.00575 |  |  |  |
| measurement_error (06b03e28142787b7) | oracle_context/mean168 | 0.05 | 0.0525 |  |  |  |
| measurement_error (06b03e28142787b7) | oracle_context/mean168 | 0.005 | 0.00625 |  |  |  |
| loss_shift (06b03e28142787b7) | raw/cusum025 | 0.05 | 0 | 0.2896666666666667 |  | 401.0 |
| loss_shift (06b03e28142787b7) | raw/cusum025 | 0.005 | 0 | 0.22966666666666666 |  | 450.0 |
| loss_shift (06b03e28142787b7) | raw/clip3 | 0.05 | 0 | 0.2886666666666667 |  | 401.5 |
| loss_shift (06b03e28142787b7) | raw/clip3 | 0.005 | 0 | 0.23166666666666666 |  | 451.0 |
| loss_shift (06b03e28142787b7) | raw/mean168 | 0.05 | 0 | 0.31333333333333335 |  | 171.5 |
| loss_shift (06b03e28142787b7) | raw/mean168 | 0.005 | 0 | 0.239 |  | 273.0 |
| loss_shift (06b03e28142787b7) | x_only/cusum025 | 0.05 | 0 | 0.955 |  | 138.0 |
| loss_shift (06b03e28142787b7) | x_only/cusum025 | 0.005 | 0 | 0.8623333333333333 |  | 222.0 |
| loss_shift (06b03e28142787b7) | x_only/clip3 | 0.05 | 0 | 0.9593333333333334 |  | 137.0 |
| loss_shift (06b03e28142787b7) | x_only/clip3 | 0.005 | 0 | 0.8623333333333333 |  | 215.0 |
| loss_shift (06b03e28142787b7) | x_only/mean168 | 0.05 | 0 | 0.9803333333333333 |  | 122.0 |
| loss_shift (06b03e28142787b7) | x_only/mean168 | 0.005 | 0 | 0.8403333333333334 |  | 164.0 |
| loss_shift (06b03e28142787b7) | linear_xw/cusum025 | 0.05 | 0 | 0.9833333333333333 |  | 90.0 |
| loss_shift (06b03e28142787b7) | linear_xw/cusum025 | 0.005 | 0 | 0.9746666666666667 |  | 138.0 |
| loss_shift (06b03e28142787b7) | linear_xw/clip3 | 0.05 | 0 | 0.984 |  | 87.0 |
| loss_shift (06b03e28142787b7) | linear_xw/clip3 | 0.005 | 0 | 0.974 |  | 134.0 |
| loss_shift (06b03e28142787b7) | linear_xw/mean168 | 0.05 | 0 | 0.996 |  | 110.0 |
| loss_shift (06b03e28142787b7) | linear_xw/mean168 | 0.005 | 0 | 0.975 |  | 143.0 |
| loss_shift (06b03e28142787b7) | quadratic_xw/cusum025 | 0.05 | 0 | 0.946 |  | 120.0 |
| loss_shift (06b03e28142787b7) | quadratic_xw/cusum025 | 0.005 | 0 | 0.6603333333333333 |  | 342.0 |
| loss_shift (06b03e28142787b7) | quadratic_xw/clip3 | 0.05 | 0 | 0.945 |  | 117.0 |
| loss_shift (06b03e28142787b7) | quadratic_xw/clip3 | 0.005 | 0 | 0.6563333333333333 |  | 340.0 |
| loss_shift (06b03e28142787b7) | quadratic_xw/mean168 | 0.05 | 0 | 0.954 |  | 136.0 |
| loss_shift (06b03e28142787b7) | quadratic_xw/mean168 | 0.005 | 0 | 0.43833333333333335 |  | 238.0 |
| loss_shift (06b03e28142787b7) | oracle_context/cusum025 | 0.05 | 0 | 0.9893333333333333 |  | 83.0 |
| loss_shift (06b03e28142787b7) | oracle_context/cusum025 | 0.005 | 0 | 0.9953333333333333 |  | 124.0 |
| loss_shift (06b03e28142787b7) | oracle_context/clip3 | 0.05 | 0 | 0.9893333333333333 |  | 82.0 |
| loss_shift (06b03e28142787b7) | oracle_context/clip3 | 0.005 | 0 | 0.9963333333333333 |  | 121.0 |
| loss_shift (06b03e28142787b7) | oracle_context/mean168 | 0.05 | 0 | 0.9963333333333333 |  | 101.0 |
| loss_shift (06b03e28142787b7) | oracle_context/mean168 | 0.005 | 0 | 0.9993333333333333 |  | 131.0 |
| link_change (06b03e28142787b7) | raw/cusum025 | 0.05 | 0 | 0.321 |  | 364.0 |
| link_change (06b03e28142787b7) | raw/cusum025 | 0.005 | 0 | 0.276 |  | 411.5 |
| link_change (06b03e28142787b7) | raw/clip3 | 0.05 | 0 | 0.32066666666666666 |  | 364.0 |
| link_change (06b03e28142787b7) | raw/clip3 | 0.005 | 0 | 0.275 |  | 413.0 |
| link_change (06b03e28142787b7) | raw/mean168 | 0.05 | 0 | 0.3473333333333333 |  | 145.0 |
| link_change (06b03e28142787b7) | raw/mean168 | 0.005 | 0 | 0.2946666666666667 |  | 179.5 |
| link_change (06b03e28142787b7) | x_only/cusum025 | 0.05 | 0 | 0.8276666666666667 |  | 118.0 |
| link_change (06b03e28142787b7) | x_only/cusum025 | 0.005 | 0 | 0.672 |  | 167.0 |
| link_change (06b03e28142787b7) | x_only/clip3 | 0.05 | 0 | 0.827 |  | 117.0 |
| link_change (06b03e28142787b7) | x_only/clip3 | 0.005 | 0 | 0.672 |  | 164.0 |
| link_change (06b03e28142787b7) | x_only/mean168 | 0.05 | 0 | 0.8906666666666667 |  | 113.0 |
| link_change (06b03e28142787b7) | x_only/mean168 | 0.005 | 0 | 0.666 |  | 141.0 |
| link_change (06b03e28142787b7) | linear_xw/cusum025 | 0.05 | 0 | 0.8863333333333333 |  | 76.0 |
| link_change (06b03e28142787b7) | linear_xw/cusum025 | 0.005 | 0 | 0.8 |  | 109.0 |
| link_change (06b03e28142787b7) | linear_xw/clip3 | 0.05 | 0 | 0.889 |  | 74.0 |
| link_change (06b03e28142787b7) | linear_xw/clip3 | 0.005 | 0 | 0.8026666666666666 |  | 105.0 |
| link_change (06b03e28142787b7) | linear_xw/mean168 | 0.05 | 0 | 0.949 |  | 106.0 |
| link_change (06b03e28142787b7) | linear_xw/mean168 | 0.005 | 0 | 0.8126666666666666 |  | 130.0 |
| link_change (06b03e28142787b7) | quadratic_xw/cusum025 | 0.05 | 0 | 0.7936666666666666 |  | 94.0 |
| link_change (06b03e28142787b7) | quadratic_xw/cusum025 | 0.005 | 0 | 0.5566666666666666 |  | 242.0 |
| link_change (06b03e28142787b7) | quadratic_xw/clip3 | 0.05 | 0 | 0.793 |  | 92.0 |
| link_change (06b03e28142787b7) | quadratic_xw/clip3 | 0.005 | 0 | 0.555 |  | 235.0 |
| link_change (06b03e28142787b7) | quadratic_xw/mean168 | 0.05 | 0 | 0.8213333333333334 |  | 121.0 |
| link_change (06b03e28142787b7) | quadratic_xw/mean168 | 0.005 | 0 | 0.48133333333333334 |  | 162.0 |
| link_change (06b03e28142787b7) | oracle_context/cusum025 | 0.05 | 0 | 0.9143333333333333 |  | 76.0 |
| link_change (06b03e28142787b7) | oracle_context/cusum025 | 0.005 | 0 | 0.8346666666666667 |  | 103.0 |
| link_change (06b03e28142787b7) | oracle_context/clip3 | 0.05 | 0 | 0.9136666666666666 |  | 74.0 |
| link_change (06b03e28142787b7) | oracle_context/clip3 | 0.005 | 0 | 0.8336666666666667 |  | 99.0 |
| link_change (06b03e28142787b7) | oracle_context/mean168 | 0.05 | 0 | 0.973 |  | 99.0 |
| link_change (06b03e28142787b7) | oracle_context/mean168 | 0.005 | 0 | 0.8886666666666667 |  | 123.0 |
| shift_and_covariate (06b03e28142787b7) | raw/cusum025 | 0.05 | 0 | 0.4876666666666667 |  | 285.0 |
| shift_and_covariate (06b03e28142787b7) | raw/cusum025 | 0.005 | 0 | 0.441 |  | 322.0 |
| shift_and_covariate (06b03e28142787b7) | raw/clip3 | 0.05 | 0 | 0.48533333333333334 |  | 287.0 |
| shift_and_covariate (06b03e28142787b7) | raw/clip3 | 0.005 | 0 | 0.44033333333333335 |  | 325.0 |
| shift_and_covariate (06b03e28142787b7) | raw/mean168 | 0.05 | 0 | 0.5256666666666666 |  | 101.0 |
| shift_and_covariate (06b03e28142787b7) | raw/mean168 | 0.005 | 0 | 0.4706666666666667 |  | 117.0 |
| shift_and_covariate (06b03e28142787b7) | x_only/cusum025 | 0.05 | 0 | 0.925 |  | 131.0 |
| shift_and_covariate (06b03e28142787b7) | x_only/cusum025 | 0.005 | 0 | 0.8426666666666667 |  | 213.0 |
| shift_and_covariate (06b03e28142787b7) | x_only/clip3 | 0.05 | 0 | 0.9266666666666666 |  | 130.0 |
| shift_and_covariate (06b03e28142787b7) | x_only/clip3 | 0.005 | 0 | 0.8386666666666667 |  | 209.0 |
| shift_and_covariate (06b03e28142787b7) | x_only/mean168 | 0.05 | 0 | 0.9556666666666667 |  | 121.0 |
| shift_and_covariate (06b03e28142787b7) | x_only/mean168 | 0.005 | 0 | 0.823 |  | 163.0 |
| shift_and_covariate (06b03e28142787b7) | linear_xw/cusum025 | 0.05 | 0 | 0.9773333333333334 |  | 90.0 |
| shift_and_covariate (06b03e28142787b7) | linear_xw/cusum025 | 0.005 | 0 | 0.9633333333333334 |  | 138.0 |
| shift_and_covariate (06b03e28142787b7) | linear_xw/clip3 | 0.05 | 0 | 0.978 |  | 88.0 |
| shift_and_covariate (06b03e28142787b7) | linear_xw/clip3 | 0.005 | 0 | 0.9623333333333334 |  | 133.0 |
| shift_and_covariate (06b03e28142787b7) | linear_xw/mean168 | 0.05 | 0 | 0.9903333333333333 |  | 110.0 |
| shift_and_covariate (06b03e28142787b7) | linear_xw/mean168 | 0.005 | 0 | 0.965 |  | 144.0 |
| shift_and_covariate (06b03e28142787b7) | quadratic_xw/cusum025 | 0.05 | 0 | 0.8653333333333333 |  | 110.5 |
| shift_and_covariate (06b03e28142787b7) | quadratic_xw/cusum025 | 0.005 | 0 | 0.6393333333333333 |  | 322.0 |
| shift_and_covariate (06b03e28142787b7) | quadratic_xw/clip3 | 0.05 | 0 | 0.8646666666666667 |  | 109.0 |
| shift_and_covariate (06b03e28142787b7) | quadratic_xw/clip3 | 0.005 | 0 | 0.6406666666666667 |  | 318.0 |
| shift_and_covariate (06b03e28142787b7) | quadratic_xw/mean168 | 0.05 | 0 | 0.868 |  | 129.0 |
| shift_and_covariate (06b03e28142787b7) | quadratic_xw/mean168 | 0.005 | 0 | 0.44233333333333336 |  | 188.0 |
| shift_and_covariate (06b03e28142787b7) | oracle_context/cusum025 | 0.05 | 0 | 0.99 |  | 85.0 |
| shift_and_covariate (06b03e28142787b7) | oracle_context/cusum025 | 0.005 | 0 | 0.997 |  | 126.0 |
| shift_and_covariate (06b03e28142787b7) | oracle_context/clip3 | 0.05 | 0 | 0.9893333333333333 |  | 82.0 |
| shift_and_covariate (06b03e28142787b7) | oracle_context/clip3 | 0.005 | 0 | 0.9963333333333333 |  | 123.0 |
| shift_and_covariate (06b03e28142787b7) | oracle_context/mean168 | 0.05 | 0 | 0.9966666666666667 |  | 101.0 |
| shift_and_covariate (06b03e28142787b7) | oracle_context/mean168 | 0.005 | 0 | 0.999 |  | 133.0 |
| null (155ff0ae61c09d68) | raw/cusum025 | 0.05 | 0.04695 |  |  |  |
| null (155ff0ae61c09d68) | raw/cusum025 | 0.005 | 0.00475 |  |  |  |
| null (155ff0ae61c09d68) | raw/clip3 | 0.05 | 0.04715 |  |  |  |
| null (155ff0ae61c09d68) | raw/clip3 | 0.005 | 0.00505 |  |  |  |
| null (155ff0ae61c09d68) | raw/mean168 | 0.05 | 0.04955 |  |  |  |
| null (155ff0ae61c09d68) | raw/mean168 | 0.005 | 0.00475 |  |  |  |
| null (155ff0ae61c09d68) | x_only/cusum025 | 0.05 | 0.04925 |  |  |  |
| null (155ff0ae61c09d68) | x_only/cusum025 | 0.005 | 0.00525 |  |  |  |
| null (155ff0ae61c09d68) | x_only/clip3 | 0.05 | 0.0493 |  |  |  |
| null (155ff0ae61c09d68) | x_only/clip3 | 0.005 | 0.005 |  |  |  |
| null (155ff0ae61c09d68) | x_only/mean168 | 0.05 | 0.05015 |  |  |  |
| null (155ff0ae61c09d68) | x_only/mean168 | 0.005 | 0.0049 |  |  |  |
| null (155ff0ae61c09d68) | linear_xw/cusum025 | 0.05 | 0.05045 |  |  |  |
| null (155ff0ae61c09d68) | linear_xw/cusum025 | 0.005 | 0.0044 |  |  |  |
| null (155ff0ae61c09d68) | linear_xw/clip3 | 0.05 | 0.05085 |  |  |  |
| null (155ff0ae61c09d68) | linear_xw/clip3 | 0.005 | 0.0044 |  |  |  |
| null (155ff0ae61c09d68) | linear_xw/mean168 | 0.05 | 0.0503 |  |  |  |
| null (155ff0ae61c09d68) | linear_xw/mean168 | 0.005 | 0.00515 |  |  |  |
| null (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.05 | 0.0493 |  |  |  |
| null (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.005 | 0.00555 |  |  |  |
| null (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.05 | 0.05 |  |  |  |
| null (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.005 | 0.0056 |  |  |  |
| null (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.05 | 0.0488 |  |  |  |
| null (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.005 | 0.0054 |  |  |  |
| null (155ff0ae61c09d68) | oracle_context/cusum025 | 0.05 | 0.05205 |  |  |  |
| null (155ff0ae61c09d68) | oracle_context/cusum025 | 0.005 | 0.0056 |  |  |  |
| null (155ff0ae61c09d68) | oracle_context/clip3 | 0.05 | 0.0511 |  |  |  |
| null (155ff0ae61c09d68) | oracle_context/clip3 | 0.005 | 0.0051 |  |  |  |
| null (155ff0ae61c09d68) | oracle_context/mean168 | 0.05 | 0.0519 |  |  |  |
| null (155ff0ae61c09d68) | oracle_context/mean168 | 0.005 | 0.00545 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | raw/cusum025 | 0.05 | 0.342125 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | raw/cusum025 | 0.005 | 0.31325 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | raw/clip3 | 0.05 | 0.34125 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | raw/clip3 | 0.005 | 0.311375 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | raw/mean168 | 0.05 | 0.38 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | raw/mean168 | 0.005 | 0.34525 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | x_only/cusum025 | 0.05 | 0.375125 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | x_only/cusum025 | 0.005 | 0.32925 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | x_only/clip3 | 0.05 | 0.375375 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | x_only/clip3 | 0.005 | 0.33025 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | x_only/mean168 | 0.05 | 0.366875 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | x_only/mean168 | 0.005 | 0.320875 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | linear_xw/cusum025 | 0.05 | 0.3835 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | linear_xw/cusum025 | 0.005 | 0.34375 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | linear_xw/clip3 | 0.05 | 0.38475 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | linear_xw/clip3 | 0.005 | 0.34525 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | linear_xw/mean168 | 0.05 | 0.37575 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | linear_xw/mean168 | 0.005 | 0.332875 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.05 | 0.1235 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.005 | 0.062375 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.05 | 0.12475 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.005 | 0.06225 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.05 | 0.124 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.005 | 0.052875 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | oracle_context/cusum025 | 0.05 | 0.05 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | oracle_context/cusum025 | 0.005 | 0.0055 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | oracle_context/clip3 | 0.05 | 0.052 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | oracle_context/clip3 | 0.005 | 0.005375 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | oracle_context/mean168 | 0.05 | 0.050375 |  |  |  |
| covariate_shift (155ff0ae61c09d68) | oracle_context/mean168 | 0.005 | 0.00475 |  |  |  |
| measurement_error (155ff0ae61c09d68) | raw/cusum025 | 0.05 | 0.051875 |  |  |  |
| measurement_error (155ff0ae61c09d68) | raw/cusum025 | 0.005 | 0.005375 |  |  |  |
| measurement_error (155ff0ae61c09d68) | raw/clip3 | 0.05 | 0.05225 |  |  |  |
| measurement_error (155ff0ae61c09d68) | raw/clip3 | 0.005 | 0.005125 |  |  |  |
| measurement_error (155ff0ae61c09d68) | raw/mean168 | 0.05 | 0.051875 |  |  |  |
| measurement_error (155ff0ae61c09d68) | raw/mean168 | 0.005 | 0.005125 |  |  |  |
| measurement_error (155ff0ae61c09d68) | x_only/cusum025 | 0.05 | 0.051625 |  |  |  |
| measurement_error (155ff0ae61c09d68) | x_only/cusum025 | 0.005 | 0.0065 |  |  |  |
| measurement_error (155ff0ae61c09d68) | x_only/clip3 | 0.05 | 0.041625 |  |  |  |
| measurement_error (155ff0ae61c09d68) | x_only/clip3 | 0.005 | 0.004875 |  |  |  |
| measurement_error (155ff0ae61c09d68) | x_only/mean168 | 0.05 | 0.067375 |  |  |  |
| measurement_error (155ff0ae61c09d68) | x_only/mean168 | 0.005 | 0.0105 |  |  |  |
| measurement_error (155ff0ae61c09d68) | linear_xw/cusum025 | 0.05 | 0.057375 |  |  |  |
| measurement_error (155ff0ae61c09d68) | linear_xw/cusum025 | 0.005 | 0.00525 |  |  |  |
| measurement_error (155ff0ae61c09d68) | linear_xw/clip3 | 0.05 | 0.043375 |  |  |  |
| measurement_error (155ff0ae61c09d68) | linear_xw/clip3 | 0.005 | 0.003625 |  |  |  |
| measurement_error (155ff0ae61c09d68) | linear_xw/mean168 | 0.05 | 0.07325 |  |  |  |
| measurement_error (155ff0ae61c09d68) | linear_xw/mean168 | 0.005 | 0.012125 |  |  |  |
| measurement_error (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.05 | 0.042375 |  |  |  |
| measurement_error (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.005 | 0.011 |  |  |  |
| measurement_error (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.05 | 0.0395 |  |  |  |
| measurement_error (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.005 | 0.00825 |  |  |  |
| measurement_error (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.05 | 0.028375 |  |  |  |
| measurement_error (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.005 | 0.010375 |  |  |  |
| measurement_error (155ff0ae61c09d68) | oracle_context/cusum025 | 0.05 | 0.056625 |  |  |  |
| measurement_error (155ff0ae61c09d68) | oracle_context/cusum025 | 0.005 | 0.00625 |  |  |  |
| measurement_error (155ff0ae61c09d68) | oracle_context/clip3 | 0.05 | 0.056875 |  |  |  |
| measurement_error (155ff0ae61c09d68) | oracle_context/clip3 | 0.005 | 0.006125 |  |  |  |
| measurement_error (155ff0ae61c09d68) | oracle_context/mean168 | 0.05 | 0.052625 |  |  |  |
| measurement_error (155ff0ae61c09d68) | oracle_context/mean168 | 0.005 | 0.005875 |  |  |  |
| loss_shift (155ff0ae61c09d68) | raw/cusum025 | 0.05 | 0 | 0.19266666666666668 |  | 421.0 |
| loss_shift (155ff0ae61c09d68) | raw/cusum025 | 0.005 | 0 | 0.13166666666666665 |  | 476.0 |
| loss_shift (155ff0ae61c09d68) | raw/clip3 | 0.05 | 0 | 0.19366666666666665 |  | 422.0 |
| loss_shift (155ff0ae61c09d68) | raw/clip3 | 0.005 | 0 | 0.136 |  | 477.0 |
| loss_shift (155ff0ae61c09d68) | raw/mean168 | 0.05 | 0 | 0.206 |  | 216.0 |
| loss_shift (155ff0ae61c09d68) | raw/mean168 | 0.005 | 0 | 0.12933333333333333 |  | 356.0 |
| loss_shift (155ff0ae61c09d68) | x_only/cusum025 | 0.05 | 0 | 0.5676666666666667 |  | 368.0 |
| loss_shift (155ff0ae61c09d68) | x_only/cusum025 | 0.005 | 0 | 0.353 |  | 445.0 |
| loss_shift (155ff0ae61c09d68) | x_only/clip3 | 0.05 | 0 | 0.571 |  | 366.0 |
| loss_shift (155ff0ae61c09d68) | x_only/clip3 | 0.005 | 0 | 0.35433333333333333 |  | 443.0 |
| loss_shift (155ff0ae61c09d68) | x_only/mean168 | 0.05 | 0 | 0.5066666666666667 |  | 242.5 |
| loss_shift (155ff0ae61c09d68) | x_only/mean168 | 0.005 | 0 | 0.2633333333333333 |  | 379.0 |
| loss_shift (155ff0ae61c09d68) | linear_xw/cusum025 | 0.05 | 0 | 0.6183333333333333 |  | 355.0 |
| loss_shift (155ff0ae61c09d68) | linear_xw/cusum025 | 0.005 | 0 | 0.44033333333333335 |  | 431.0 |
| loss_shift (155ff0ae61c09d68) | linear_xw/clip3 | 0.05 | 0 | 0.624 |  | 353.0 |
| loss_shift (155ff0ae61c09d68) | linear_xw/clip3 | 0.005 | 0 | 0.444 |  | 429.0 |
| loss_shift (155ff0ae61c09d68) | linear_xw/mean168 | 0.05 | 0 | 0.5486666666666666 |  | 230.0 |
| loss_shift (155ff0ae61c09d68) | linear_xw/mean168 | 0.005 | 0 | 0.3383333333333333 |  | 366.0 |
| loss_shift (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.05 | 0 | 0.9366666666666666 |  | 120.0 |
| loss_shift (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.005 | 0 | 0.6546666666666666 |  | 343.5 |
| loss_shift (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.05 | 0 | 0.936 |  | 117.0 |
| loss_shift (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.005 | 0 | 0.6623333333333333 |  | 337.0 |
| loss_shift (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.05 | 0 | 0.95 |  | 135.0 |
| loss_shift (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.005 | 0 | 0.41933333333333334 |  | 235.0 |
| loss_shift (155ff0ae61c09d68) | oracle_context/cusum025 | 0.05 | 0 | 0.9873333333333333 |  | 87.0 |
| loss_shift (155ff0ae61c09d68) | oracle_context/cusum025 | 0.005 | 0 | 0.9963333333333333 |  | 125.0 |
| loss_shift (155ff0ae61c09d68) | oracle_context/clip3 | 0.05 | 0 | 0.9866666666666667 |  | 84.0 |
| loss_shift (155ff0ae61c09d68) | oracle_context/clip3 | 0.005 | 0 | 0.996 |  | 123.0 |
| loss_shift (155ff0ae61c09d68) | oracle_context/mean168 | 0.05 | 0 | 0.996 |  | 101.0 |
| loss_shift (155ff0ae61c09d68) | oracle_context/mean168 | 0.005 | 0 | 0.999 |  | 132.0 |
| link_change (155ff0ae61c09d68) | raw/cusum025 | 0.05 | 0 | 0.21033333333333334 |  | 391.0 |
| link_change (155ff0ae61c09d68) | raw/cusum025 | 0.005 | 0 | 0.16 |  | 442.0 |
| link_change (155ff0ae61c09d68) | raw/clip3 | 0.05 | 0 | 0.21166666666666667 |  | 394.0 |
| link_change (155ff0ae61c09d68) | raw/clip3 | 0.005 | 0 | 0.16033333333333333 |  | 443.0 |
| link_change (155ff0ae61c09d68) | raw/mean168 | 0.05 | 0 | 0.22633333333333333 |  | 160.0 |
| link_change (155ff0ae61c09d68) | raw/mean168 | 0.005 | 0 | 0.17166666666666666 |  | 248.0 |
| link_change (155ff0ae61c09d68) | x_only/cusum025 | 0.05 | 0 | 0.611 |  | 363.0 |
| link_change (155ff0ae61c09d68) | x_only/cusum025 | 0.005 | 0 | 0.3616666666666667 |  | 430.0 |
| link_change (155ff0ae61c09d68) | x_only/clip3 | 0.05 | 0 | 0.6136666666666667 |  | 360.0 |
| link_change (155ff0ae61c09d68) | x_only/clip3 | 0.005 | 0 | 0.366 |  | 428.5 |
| link_change (155ff0ae61c09d68) | x_only/mean168 | 0.05 | 0 | 0.5216666666666666 |  | 224.0 |
| link_change (155ff0ae61c09d68) | x_only/mean168 | 0.005 | 0 | 0.286 |  | 331.5 |
| link_change (155ff0ae61c09d68) | linear_xw/cusum025 | 0.05 | 0 | 0.6656666666666666 |  | 356.0 |
| link_change (155ff0ae61c09d68) | linear_xw/cusum025 | 0.005 | 0 | 0.4563333333333333 |  | 427.0 |
| link_change (155ff0ae61c09d68) | linear_xw/clip3 | 0.05 | 0 | 0.6686666666666666 |  | 353.5 |
| link_change (155ff0ae61c09d68) | linear_xw/clip3 | 0.005 | 0 | 0.4603333333333333 |  | 424.0 |
| link_change (155ff0ae61c09d68) | linear_xw/mean168 | 0.05 | 0 | 0.5673333333333334 |  | 215.0 |
| link_change (155ff0ae61c09d68) | linear_xw/mean168 | 0.005 | 0 | 0.3393333333333333 |  | 315.0 |
| link_change (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.05 | 0 | 0.7863333333333333 |  | 97.0 |
| link_change (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.005 | 0 | 0.5543333333333333 |  | 239.0 |
| link_change (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.05 | 0 | 0.788 |  | 94.0 |
| link_change (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.005 | 0 | 0.5573333333333333 |  | 233.0 |
| link_change (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.05 | 0 | 0.807 |  | 122.0 |
| link_change (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.005 | 0 | 0.48333333333333334 |  | 164.0 |
| link_change (155ff0ae61c09d68) | oracle_context/cusum025 | 0.05 | 0 | 0.9103333333333333 |  | 78.0 |
| link_change (155ff0ae61c09d68) | oracle_context/cusum025 | 0.005 | 0 | 0.8376666666666667 |  | 103.0 |
| link_change (155ff0ae61c09d68) | oracle_context/clip3 | 0.05 | 0 | 0.909 |  | 76.0 |
| link_change (155ff0ae61c09d68) | oracle_context/clip3 | 0.005 | 0 | 0.8373333333333334 |  | 101.0 |
| link_change (155ff0ae61c09d68) | oracle_context/mean168 | 0.05 | 0 | 0.9723333333333334 |  | 100.0 |
| link_change (155ff0ae61c09d68) | oracle_context/mean168 | 0.005 | 0 | 0.8973333333333333 |  | 123.0 |
| shift_and_covariate (155ff0ae61c09d68) | raw/cusum025 | 0.05 | 0 | 0.4023333333333333 |  | 241.0 |
| shift_and_covariate (155ff0ae61c09d68) | raw/cusum025 | 0.005 | 0 | 0.37 |  | 275.5 |
| shift_and_covariate (155ff0ae61c09d68) | raw/clip3 | 0.05 | 0 | 0.4 |  | 251.5 |
| shift_and_covariate (155ff0ae61c09d68) | raw/clip3 | 0.005 | 0 | 0.36733333333333335 |  | 288.0 |
| shift_and_covariate (155ff0ae61c09d68) | raw/mean168 | 0.05 | 0 | 0.44233333333333336 |  | 85.0 |
| shift_and_covariate (155ff0ae61c09d68) | raw/mean168 | 0.005 | 0 | 0.408 |  | 98.0 |
| shift_and_covariate (155ff0ae61c09d68) | x_only/cusum025 | 0.05 | 0 | 0.502 |  | 179.0 |
| shift_and_covariate (155ff0ae61c09d68) | x_only/cusum025 | 0.005 | 0 | 0.44266666666666665 |  | 240.0 |
| shift_and_covariate (155ff0ae61c09d68) | x_only/clip3 | 0.05 | 0 | 0.502 |  | 178.0 |
| shift_and_covariate (155ff0ae61c09d68) | x_only/clip3 | 0.005 | 0 | 0.44366666666666665 |  | 241.0 |
| shift_and_covariate (155ff0ae61c09d68) | x_only/mean168 | 0.05 | 0 | 0.4816666666666667 |  | 100.0 |
| shift_and_covariate (155ff0ae61c09d68) | x_only/mean168 | 0.005 | 0 | 0.43 |  | 120.0 |
| shift_and_covariate (155ff0ae61c09d68) | linear_xw/cusum025 | 0.05 | 0 | 0.5156666666666667 |  | 171.0 |
| shift_and_covariate (155ff0ae61c09d68) | linear_xw/cusum025 | 0.005 | 0 | 0.463 |  | 223.0 |
| shift_and_covariate (155ff0ae61c09d68) | linear_xw/clip3 | 0.05 | 0 | 0.5173333333333333 |  | 171.0 |
| shift_and_covariate (155ff0ae61c09d68) | linear_xw/clip3 | 0.005 | 0 | 0.4643333333333333 |  | 223.0 |
| shift_and_covariate (155ff0ae61c09d68) | linear_xw/mean168 | 0.05 | 0 | 0.4886666666666667 |  | 96.0 |
| shift_and_covariate (155ff0ae61c09d68) | linear_xw/mean168 | 0.005 | 0 | 0.442 |  | 114.0 |
| shift_and_covariate (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.05 | 0 | 0.8596666666666667 |  | 111.0 |
| shift_and_covariate (155ff0ae61c09d68) | quadratic_xw/cusum025 | 0.005 | 0 | 0.626 |  | 319.0 |
| shift_and_covariate (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.05 | 0 | 0.86 |  | 107.0 |
| shift_and_covariate (155ff0ae61c09d68) | quadratic_xw/clip3 | 0.005 | 0 | 0.632 |  | 315.0 |
| shift_and_covariate (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.05 | 0 | 0.865 |  | 130.0 |
| shift_and_covariate (155ff0ae61c09d68) | quadratic_xw/mean168 | 0.005 | 0 | 0.427 |  | 187.0 |
| shift_and_covariate (155ff0ae61c09d68) | oracle_context/cusum025 | 0.05 | 0 | 0.987 |  | 84.0 |
| shift_and_covariate (155ff0ae61c09d68) | oracle_context/cusum025 | 0.005 | 0 | 0.996 |  | 122.0 |
| shift_and_covariate (155ff0ae61c09d68) | oracle_context/clip3 | 0.05 | 0 | 0.9876666666666667 |  | 82.0 |
| shift_and_covariate (155ff0ae61c09d68) | oracle_context/clip3 | 0.005 | 0 | 0.995 |  | 120.0 |
| shift_and_covariate (155ff0ae61c09d68) | oracle_context/mean168 | 0.05 | 0 | 0.9953333333333333 |  | 101.0 |
| shift_and_covariate (155ff0ae61c09d68) | oracle_context/mean168 | 0.005 | 0 | 0.999 |  | 130.0 |
| null (a51edf59b7ed0a4c) | raw/cusum025 | 0.05 | 0.04795 |  |  |  |
| null (a51edf59b7ed0a4c) | raw/cusum025 | 0.005 | 0.0055 |  |  |  |
| null (a51edf59b7ed0a4c) | raw/clip3 | 0.05 | 0.0481 |  |  |  |
| null (a51edf59b7ed0a4c) | raw/clip3 | 0.005 | 0.0059 |  |  |  |
| null (a51edf59b7ed0a4c) | raw/mean168 | 0.05 | 0.0519 |  |  |  |
| null (a51edf59b7ed0a4c) | raw/mean168 | 0.005 | 0.00595 |  |  |  |
| null (a51edf59b7ed0a4c) | x_only/cusum025 | 0.05 | 0.0499 |  |  |  |
| null (a51edf59b7ed0a4c) | x_only/cusum025 | 0.005 | 0.006 |  |  |  |
| null (a51edf59b7ed0a4c) | x_only/clip3 | 0.05 | 0.05265 |  |  |  |
| null (a51edf59b7ed0a4c) | x_only/clip3 | 0.005 | 0.00425 |  |  |  |
| null (a51edf59b7ed0a4c) | x_only/mean168 | 0.05 | 0.0512 |  |  |  |
| null (a51edf59b7ed0a4c) | x_only/mean168 | 0.005 | 0.006 |  |  |  |
| null (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.05 | 0.04875 |  |  |  |
| null (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.005 | 0.0059 |  |  |  |
| null (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.05 | 0.04935 |  |  |  |
| null (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.005 | 0.0045 |  |  |  |
| null (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.05 | 0.04985 |  |  |  |
| null (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.005 | 0.0061 |  |  |  |
| null (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.05 | 0.05135 |  |  |  |
| null (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.005 | 0.00515 |  |  |  |
| null (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.05 | 0.0516 |  |  |  |
| null (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.005 | 0.00445 |  |  |  |
| null (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.05 | 0.05005 |  |  |  |
| null (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.005 | 0.0058 |  |  |  |
| null (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.05 | 0.04885 |  |  |  |
| null (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.005 | 0.00595 |  |  |  |
| null (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.05 | 0.04705 |  |  |  |
| null (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.005 | 0.0043 |  |  |  |
| null (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.05 | 0.0492 |  |  |  |
| null (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.005 | 0.00595 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | raw/cusum025 | 0.05 | 0.316875 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | raw/cusum025 | 0.005 | 0.217625 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | raw/clip3 | 0.05 | 0.32175 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | raw/clip3 | 0.005 | 0.24125 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | raw/mean168 | 0.05 | 0.329625 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | raw/mean168 | 0.005 | 0.168375 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | x_only/cusum025 | 0.05 | 0.061375 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | x_only/cusum025 | 0.005 | 0.009875 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | x_only/clip3 | 0.05 | 0.06725 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | x_only/clip3 | 0.005 | 0.017875 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | x_only/mean168 | 0.05 | 0.063875 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | x_only/mean168 | 0.005 | 0.00625 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.05 | 0.054375 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.005 | 0.0065 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.05 | 0.062125 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.005 | 0.0125 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.05 | 0.058125 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.005 | 0.00575 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.05 | 0.131875 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.005 | 0.06375 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.05 | 0.132125 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.005 | 0.075625 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.05 | 0.122375 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.005 | 0.04425 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.05 | 0.04575 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.005 | 0.005125 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.05 | 0.04475 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.005 | 0.0035 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.05 | 0.049875 |  |  |  |
| covariate_shift (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.005 | 0.00475 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | raw/cusum025 | 0.05 | 0.05625 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | raw/cusum025 | 0.005 | 0.007 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | raw/clip3 | 0.05 | 0.05525 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | raw/clip3 | 0.005 | 0.00675 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | raw/mean168 | 0.05 | 0.056 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | raw/mean168 | 0.005 | 0.006875 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | x_only/cusum025 | 0.05 | 0.059 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | x_only/cusum025 | 0.005 | 0.00625 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | x_only/clip3 | 0.05 | 0.068125 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | x_only/clip3 | 0.005 | 0.007 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | x_only/mean168 | 0.05 | 0.062625 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | x_only/mean168 | 0.005 | 0.0075 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.05 | 0.05775 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.005 | 0.005625 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.05 | 0.071125 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.005 | 0.007625 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.05 | 0.064625 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.005 | 0.007125 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.05 | 0.15 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.005 | 0.059375 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.05 | 0.160625 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.005 | 0.060375 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.05 | 0.14725 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.005 | 0.038625 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.05 | 0.0505 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.005 | 0.005 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.05 | 0.050625 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.005 | 0.00525 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.05 | 0.052375 |  |  |  |
| measurement_error (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.005 | 0.005375 |  |  |  |
| loss_shift (a51edf59b7ed0a4c) | raw/cusum025 | 0.05 | 0 | 0.23366666666666666 |  | 414.0 |
| loss_shift (a51edf59b7ed0a4c) | raw/cusum025 | 0.005 | 0 | 0.123 |  | 469.0 |
| loss_shift (a51edf59b7ed0a4c) | raw/clip3 | 0.05 | 0 | 0.24133333333333334 |  | 406.0 |
| loss_shift (a51edf59b7ed0a4c) | raw/clip3 | 0.005 | 0 | 0.144 |  | 461.0 |
| loss_shift (a51edf59b7ed0a4c) | raw/mean168 | 0.05 | 0 | 0.23566666666666666 |  | 230.0 |
| loss_shift (a51edf59b7ed0a4c) | raw/mean168 | 0.005 | 0 | 0.07933333333333334 |  | 377.5 |
| loss_shift (a51edf59b7ed0a4c) | x_only/cusum025 | 0.05 | 0 | 0.574 |  | 270.5 |
| loss_shift (a51edf59b7ed0a4c) | x_only/cusum025 | 0.005 | 0 | 0.20766666666666667 |  | 412.0 |
| loss_shift (a51edf59b7ed0a4c) | x_only/clip3 | 0.05 | 0 | 0.7066666666666667 |  | 200.0 |
| loss_shift (a51edf59b7ed0a4c) | x_only/clip3 | 0.005 | 0 | 0.49166666666666664 |  | 300.0 |
| loss_shift (a51edf59b7ed0a4c) | x_only/mean168 | 0.05 | 0 | 0.587 |  | 208.0 |
| loss_shift (a51edf59b7ed0a4c) | x_only/mean168 | 0.005 | 0 | 0.06533333333333333 |  | 295.0 |
| loss_shift (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.05 | 0 | 0.619 |  | 271.0 |
| loss_shift (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.005 | 0 | 0.23266666666666666 |  | 412.0 |
| loss_shift (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.05 | 0 | 0.765 |  | 177.0 |
| loss_shift (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.005 | 0 | 0.6136666666666667 |  | 263.0 |
| loss_shift (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.05 | 0 | 0.6263333333333333 |  | 204.0 |
| loss_shift (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.005 | 0 | 0.066 |  | 284.5 |
| loss_shift (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.05 | 0 | 0.528 |  | 296.5 |
| loss_shift (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.005 | 0 | 0.14 |  | 427.5 |
| loss_shift (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.05 | 0 | 0.6476666666666666 |  | 219.0 |
| loss_shift (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.005 | 0 | 0.20466666666666666 |  | 410.5 |
| loss_shift (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.05 | 0 | 0.4493333333333333 |  | 224.0 |
| loss_shift (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.005 | 0 | 0.05566666666666667 |  | 322.0 |
| loss_shift (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.05 | 0 | 0.638 |  | 285.0 |
| loss_shift (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.005 | 0 | 0.201 |  | 418.0 |
| loss_shift (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.05 | 0 | 0.8116666666666666 |  | 185.0 |
| loss_shift (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.005 | 0 | 0.6743333333333333 |  | 258.0 |
| loss_shift (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.05 | 0 | 0.6806666666666666 |  | 207.0 |
| loss_shift (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.005 | 0 | 0.062 |  | 277.5 |
| link_change (a51edf59b7ed0a4c) | raw/cusum025 | 0.05 | 0 | 0.282 |  | 384.5 |
| link_change (a51edf59b7ed0a4c) | raw/cusum025 | 0.005 | 0 | 0.17833333333333334 |  | 451.0 |
| link_change (a51edf59b7ed0a4c) | raw/clip3 | 0.05 | 0 | 0.286 |  | 379.0 |
| link_change (a51edf59b7ed0a4c) | raw/clip3 | 0.005 | 0 | 0.201 |  | 442.0 |
| link_change (a51edf59b7ed0a4c) | raw/mean168 | 0.05 | 0 | 0.29433333333333334 |  | 183.0 |
| link_change (a51edf59b7ed0a4c) | raw/mean168 | 0.005 | 0 | 0.12933333333333333 |  | 324.0 |
| link_change (a51edf59b7ed0a4c) | x_only/cusum025 | 0.05 | 0 | 0.5286666666666666 |  | 233.5 |
| link_change (a51edf59b7ed0a4c) | x_only/cusum025 | 0.005 | 0 | 0.291 |  | 377.0 |
| link_change (a51edf59b7ed0a4c) | x_only/clip3 | 0.05 | 0 | 0.6146666666666667 |  | 166.0 |
| link_change (a51edf59b7ed0a4c) | x_only/clip3 | 0.005 | 0 | 0.47 |  | 244.0 |
| link_change (a51edf59b7ed0a4c) | x_only/mean168 | 0.05 | 0 | 0.5433333333333333 |  | 165.0 |
| link_change (a51edf59b7ed0a4c) | x_only/mean168 | 0.005 | 0 | 0.10866666666666666 |  | 301.0 |
| link_change (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.05 | 0 | 0.5583333333333333 |  | 225.0 |
| link_change (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.005 | 0 | 0.32266666666666666 |  | 373.5 |
| link_change (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.05 | 0 | 0.6643333333333333 |  | 141.0 |
| link_change (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.005 | 0 | 0.5406666666666666 |  | 204.0 |
| link_change (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.05 | 0 | 0.5673333333333334 |  | 165.0 |
| link_change (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.005 | 0 | 0.10833333333333334 |  | 281.0 |
| link_change (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.05 | 0 | 0.507 |  | 250.0 |
| link_change (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.005 | 0 | 0.216 |  | 416.0 |
| link_change (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.05 | 0 | 0.579 |  | 174.0 |
| link_change (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.005 | 0 | 0.29933333333333334 |  | 366.0 |
| link_change (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.05 | 0 | 0.458 |  | 181.0 |
| link_change (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.005 | 0 | 0.07266666666666667 |  | 333.5 |
| link_change (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.05 | 0 | 0.5806666666666667 |  | 227.0 |
| link_change (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.005 | 0 | 0.32066666666666666 |  | 373.0 |
| link_change (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.05 | 0 | 0.6973333333333334 |  | 139.5 |
| link_change (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.005 | 0 | 0.5883333333333334 |  | 193.0 |
| link_change (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.05 | 0 | 0.6223333333333333 |  | 163.0 |
| link_change (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.005 | 0 | 0.10433333333333333 |  | 277.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | raw/cusum025 | 0.05 | 0 | 0.456 |  | 301.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | raw/cusum025 | 0.005 | 0 | 0.37733333333333335 |  | 372.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | raw/clip3 | 0.05 | 0 | 0.4646666666666667 |  | 294.5 |
| shift_and_covariate (a51edf59b7ed0a4c) | raw/clip3 | 0.005 | 0 | 0.39666666666666667 |  | 353.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | raw/mean168 | 0.05 | 0 | 0.48733333333333334 |  | 123.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | raw/mean168 | 0.005 | 0 | 0.363 |  | 157.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | x_only/cusum025 | 0.05 | 0 | 0.541 |  | 259.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | x_only/cusum025 | 0.005 | 0 | 0.21566666666666667 |  | 383.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | x_only/clip3 | 0.05 | 0 | 0.6716666666666666 |  | 193.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | x_only/clip3 | 0.005 | 0 | 0.45766666666666667 |  | 280.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | x_only/mean168 | 0.05 | 0 | 0.566 |  | 192.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | x_only/mean168 | 0.005 | 0 | 0.08433333333333333 |  | 276.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.05 | 0 | 0.589 |  | 257.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | linear_xw/cusum025 | 0.005 | 0 | 0.24233333333333335 |  | 381.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.05 | 0 | 0.741 |  | 173.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | linear_xw/clip3 | 0.005 | 0 | 0.578 |  | 250.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.05 | 0 | 0.595 |  | 188.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | linear_xw/mean168 | 0.005 | 0 | 0.08633333333333333 |  | 291.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.05 | 0 | 0.511 |  | 246.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | quadratic_xw/cusum025 | 0.005 | 0 | 0.203 |  | 328.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.05 | 0 | 0.618 |  | 188.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | quadratic_xw/clip3 | 0.005 | 0 | 0.255 |  | 300.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.05 | 0 | 0.457 |  | 168.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | quadratic_xw/mean168 | 0.005 | 0 | 0.12233333333333334 |  | 171.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.05 | 0 | 0.6136666666666667 |  | 281.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | oracle_context/cusum025 | 0.005 | 0 | 0.204 |  | 418.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.05 | 0 | 0.795 |  | 184.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | oracle_context/clip3 | 0.005 | 0 | 0.6583333333333333 |  | 252.0 |
| shift_and_covariate (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.05 | 0 | 0.6653333333333333 |  | 201.5 |
| shift_and_covariate (a51edf59b7ed0a4c) | oracle_context/mean168 | 0.005 | 0 | 0.07 |  | 305.0 |
| null (a5ee41e5e212fcc0) | raw/cusum025 | 0.05 | 0.04925 |  |  |  |
| null (a5ee41e5e212fcc0) | raw/cusum025 | 0.005 | 0.0047 |  |  |  |
| null (a5ee41e5e212fcc0) | raw/clip3 | 0.05 | 0.04785 |  |  |  |
| null (a5ee41e5e212fcc0) | raw/clip3 | 0.005 | 0.0049 |  |  |  |
| null (a5ee41e5e212fcc0) | raw/mean168 | 0.05 | 0.04985 |  |  |  |
| null (a5ee41e5e212fcc0) | raw/mean168 | 0.005 | 0.0053 |  |  |  |
| null (a5ee41e5e212fcc0) | x_only/cusum025 | 0.05 | 0.05225 |  |  |  |
| null (a5ee41e5e212fcc0) | x_only/cusum025 | 0.005 | 0.0055 |  |  |  |
| null (a5ee41e5e212fcc0) | x_only/clip3 | 0.05 | 0.05375 |  |  |  |
| null (a5ee41e5e212fcc0) | x_only/clip3 | 0.005 | 0.0055 |  |  |  |
| null (a5ee41e5e212fcc0) | x_only/mean168 | 0.05 | 0.05315 |  |  |  |
| null (a5ee41e5e212fcc0) | x_only/mean168 | 0.005 | 0.0055 |  |  |  |
| null (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.05 | 0.0528 |  |  |  |
| null (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.005 | 0.00615 |  |  |  |
| null (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.05 | 0.05095 |  |  |  |
| null (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.005 | 0.0061 |  |  |  |
| null (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.05 | 0.05175 |  |  |  |
| null (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.005 | 0.00505 |  |  |  |
| null (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.05 | 0.04965 |  |  |  |
| null (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.005 | 0.0043 |  |  |  |
| null (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.05 | 0.051 |  |  |  |
| null (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.005 | 0.00515 |  |  |  |
| null (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.05 | 0.05005 |  |  |  |
| null (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.005 | 0.00525 |  |  |  |
| null (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.05 | 0.05 |  |  |  |
| null (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.005 | 0.00435 |  |  |  |
| null (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.05 | 0.05115 |  |  |  |
| null (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.005 | 0.0051 |  |  |  |
| null (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.05 | 0.05065 |  |  |  |
| null (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.005 | 0.00435 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | raw/cusum025 | 0.05 | 0.328625 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | raw/cusum025 | 0.005 | 0.2755 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | raw/clip3 | 0.05 | 0.330125 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | raw/clip3 | 0.005 | 0.2825 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | raw/mean168 | 0.05 | 0.362875 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | raw/mean168 | 0.005 | 0.295375 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | x_only/cusum025 | 0.05 | 0.348875 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | x_only/cusum025 | 0.005 | 0.267 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | x_only/clip3 | 0.05 | 0.3585 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | x_only/clip3 | 0.005 | 0.285375 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | x_only/mean168 | 0.05 | 0.336125 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | x_only/mean168 | 0.005 | 0.224125 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.05 | 0.35525 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.005 | 0.280125 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.05 | 0.362875 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.005 | 0.3005 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.05 | 0.3365 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.005 | 0.227625 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.05 | 0.12575 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.005 | 0.057125 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.05 | 0.131375 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.005 | 0.067375 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.05 | 0.116625 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.005 | 0.040625 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.05 | 0.049375 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.005 | 0.00525 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.05 | 0.048375 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.005 | 0.004875 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.05 | 0.048 |  |  |  |
| covariate_shift (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.005 | 0.004875 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | raw/cusum025 | 0.05 | 0.051875 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | raw/cusum025 | 0.005 | 0.00575 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | raw/clip3 | 0.05 | 0.0515 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | raw/clip3 | 0.005 | 0.005625 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | raw/mean168 | 0.05 | 0.056 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | raw/mean168 | 0.005 | 0.005 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | x_only/cusum025 | 0.05 | 0.0555 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | x_only/cusum025 | 0.005 | 0.00625 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | x_only/clip3 | 0.05 | 0.04825 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | x_only/clip3 | 0.005 | 0.003875 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | x_only/mean168 | 0.05 | 0.06125 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | x_only/mean168 | 0.005 | 0.00725 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.05 | 0.05525 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.005 | 0.006375 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.05 | 0.047125 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.005 | 0.0045 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.05 | 0.057375 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.005 | 0.007875 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.05 | 0.053125 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.005 | 0.014875 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.05 | 0.045125 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.005 | 0.012625 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.05 | 0.04625 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.005 | 0.012625 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.05 | 0.05175 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.005 | 0.00625 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.05 | 0.048125 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.005 | 0.004125 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.05 | 0.05175 |  |  |  |
| measurement_error (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.005 | 0.006625 |  |  |  |
| loss_shift (a5ee41e5e212fcc0) | raw/cusum025 | 0.05 | 0 | 0.17066666666666666 |  | 427.0 |
| loss_shift (a5ee41e5e212fcc0) | raw/cusum025 | 0.005 | 0 | 0.07933333333333334 |  | 478.5 |
| loss_shift (a5ee41e5e212fcc0) | raw/clip3 | 0.05 | 0 | 0.17266666666666666 |  | 423.5 |
| loss_shift (a5ee41e5e212fcc0) | raw/clip3 | 0.005 | 0 | 0.08666666666666667 |  | 479.5 |
| loss_shift (a5ee41e5e212fcc0) | raw/mean168 | 0.05 | 0 | 0.179 |  | 239.0 |
| loss_shift (a5ee41e5e212fcc0) | raw/mean168 | 0.005 | 0 | 0.06566666666666666 |  | 393.0 |
| loss_shift (a5ee41e5e212fcc0) | x_only/cusum025 | 0.05 | 0 | 0.45466666666666666 |  | 389.0 |
| loss_shift (a5ee41e5e212fcc0) | x_only/cusum025 | 0.005 | 0 | 0.168 |  | 467.0 |
| loss_shift (a5ee41e5e212fcc0) | x_only/clip3 | 0.05 | 0 | 0.4876666666666667 |  | 374.0 |
| loss_shift (a5ee41e5e212fcc0) | x_only/clip3 | 0.005 | 0 | 0.21166666666666667 |  | 459.0 |
| loss_shift (a5ee41e5e212fcc0) | x_only/mean168 | 0.05 | 0 | 0.36766666666666664 |  | 313.0 |
| loss_shift (a5ee41e5e212fcc0) | x_only/mean168 | 0.005 | 0 | 0.082 |  | 402.0 |
| loss_shift (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.05 | 0 | 0.48333333333333334 |  | 386.5 |
| loss_shift (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.005 | 0 | 0.19433333333333333 |  | 457.0 |
| loss_shift (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.05 | 0 | 0.522 |  | 369.0 |
| loss_shift (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.005 | 0 | 0.2643333333333333 |  | 451.0 |
| loss_shift (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.05 | 0 | 0.37933333333333336 |  | 301.0 |
| loss_shift (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.005 | 0 | 0.08566666666666667 |  | 396.0 |
| loss_shift (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.05 | 0 | 0.521 |  | 301.0 |
| loss_shift (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.005 | 0 | 0.14 |  | 423.5 |
| loss_shift (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.05 | 0 | 0.6406666666666667 |  | 221.0 |
| loss_shift (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.005 | 0 | 0.19833333333333333 |  | 403.0 |
| loss_shift (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.05 | 0 | 0.44333333333333336 |  | 232.0 |
| loss_shift (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.005 | 0 | 0.06333333333333334 |  | 321.0 |
| loss_shift (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.05 | 0 | 0.617 |  | 284.0 |
| loss_shift (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.005 | 0 | 0.19733333333333333 |  | 419.0 |
| loss_shift (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.05 | 0 | 0.804 |  | 181.0 |
| loss_shift (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.005 | 0 | 0.6673333333333333 |  | 259.0 |
| loss_shift (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.05 | 0 | 0.6616666666666666 |  | 202.0 |
| loss_shift (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.005 | 0 | 0.058333333333333334 |  | 316.0 |
| link_change (a5ee41e5e212fcc0) | raw/cusum025 | 0.05 | 0 | 0.19333333333333333 |  | 387.5 |
| link_change (a5ee41e5e212fcc0) | raw/cusum025 | 0.005 | 0 | 0.12033333333333333 |  | 460.0 |
| link_change (a5ee41e5e212fcc0) | raw/clip3 | 0.05 | 0 | 0.19833333333333333 |  | 387.0 |
| link_change (a5ee41e5e212fcc0) | raw/clip3 | 0.005 | 0 | 0.12666666666666668 |  | 453.0 |
| link_change (a5ee41e5e212fcc0) | raw/mean168 | 0.05 | 0 | 0.21766666666666667 |  | 183.0 |
| link_change (a5ee41e5e212fcc0) | raw/mean168 | 0.005 | 0 | 0.10633333333333334 |  | 303.0 |
| link_change (a5ee41e5e212fcc0) | x_only/cusum025 | 0.05 | 0 | 0.46 |  | 374.5 |
| link_change (a5ee41e5e212fcc0) | x_only/cusum025 | 0.005 | 0 | 0.201 |  | 451.0 |
| link_change (a5ee41e5e212fcc0) | x_only/clip3 | 0.05 | 0 | 0.5006666666666667 |  | 359.0 |
| link_change (a5ee41e5e212fcc0) | x_only/clip3 | 0.005 | 0 | 0.238 |  | 440.0 |
| link_change (a5ee41e5e212fcc0) | x_only/mean168 | 0.05 | 0 | 0.383 |  | 268.0 |
| link_change (a5ee41e5e212fcc0) | x_only/mean168 | 0.005 | 0 | 0.104 |  | 386.0 |
| link_change (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.05 | 0 | 0.488 |  | 371.5 |
| link_change (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.005 | 0 | 0.22733333333333333 |  | 447.0 |
| link_change (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.05 | 0 | 0.5363333333333333 |  | 356.0 |
| link_change (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.005 | 0 | 0.2826666666666667 |  | 434.5 |
| link_change (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.05 | 0 | 0.39 |  | 256.5 |
| link_change (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.005 | 0 | 0.112 |  | 376.0 |
| link_change (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.05 | 0 | 0.51 |  | 251.0 |
| link_change (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.005 | 0 | 0.20133333333333334 |  | 405.5 |
| link_change (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.05 | 0 | 0.5826666666666667 |  | 171.0 |
| link_change (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.005 | 0 | 0.2866666666666667 |  | 373.0 |
| link_change (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.05 | 0 | 0.466 |  | 184.0 |
| link_change (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.005 | 0 | 0.07733333333333334 |  | 298.5 |
| link_change (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.05 | 0 | 0.579 |  | 232.0 |
| link_change (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.005 | 0 | 0.29333333333333333 |  | 379.5 |
| link_change (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.05 | 0 | 0.7013333333333334 |  | 145.0 |
| link_change (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.005 | 0 | 0.5886666666666667 |  | 196.0 |
| link_change (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.05 | 0 | 0.6156666666666667 |  | 167.0 |
| link_change (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.005 | 0 | 0.09133333333333334 |  | 252.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | raw/cusum025 | 0.05 | 0 | 0.39966666666666667 |  | 258.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | raw/cusum025 | 0.005 | 0 | 0.344 |  | 306.5 |
| shift_and_covariate (a5ee41e5e212fcc0) | raw/clip3 | 0.05 | 0 | 0.4003333333333333 |  | 255.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | raw/clip3 | 0.005 | 0 | 0.34933333333333333 |  | 304.5 |
| shift_and_covariate (a5ee41e5e212fcc0) | raw/mean168 | 0.05 | 0 | 0.43666666666666665 |  | 95.5 |
| shift_and_covariate (a5ee41e5e212fcc0) | raw/mean168 | 0.005 | 0 | 0.36833333333333335 |  | 117.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | x_only/cusum025 | 0.05 | 0 | 0.48033333333333333 |  | 210.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | x_only/cusum025 | 0.005 | 0 | 0.39166666666666666 |  | 297.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | x_only/clip3 | 0.05 | 0 | 0.48633333333333334 |  | 188.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | x_only/clip3 | 0.005 | 0 | 0.405 |  | 270.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | x_only/mean168 | 0.05 | 0 | 0.4603333333333333 |  | 122.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | x_only/mean168 | 0.005 | 0 | 0.3416666666666667 |  | 154.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.05 | 0 | 0.494 |  | 207.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | linear_xw/cusum025 | 0.005 | 0 | 0.4003333333333333 |  | 288.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.05 | 0 | 0.503 |  | 181.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | linear_xw/clip3 | 0.005 | 0 | 0.4216666666666667 |  | 259.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.05 | 0 | 0.47 |  | 122.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | linear_xw/mean168 | 0.005 | 0 | 0.3473333333333333 |  | 153.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.05 | 0 | 0.5043333333333333 |  | 242.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | quadratic_xw/cusum025 | 0.005 | 0 | 0.19933333333333333 |  | 338.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.05 | 0 | 0.6163333333333333 |  | 185.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | quadratic_xw/clip3 | 0.005 | 0 | 0.24266666666666667 |  | 298.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.05 | 0 | 0.44466666666666665 |  | 165.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | quadratic_xw/mean168 | 0.005 | 0 | 0.11966666666666667 |  | 176.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.05 | 0 | 0.6213333333333333 |  | 277.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | oracle_context/cusum025 | 0.005 | 0 | 0.194 |  | 415.5 |
| shift_and_covariate (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.05 | 0 | 0.8126666666666666 |  | 185.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | oracle_context/clip3 | 0.005 | 0 | 0.6663333333333333 |  | 256.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.05 | 0 | 0.6526666666666666 |  | 198.0 |
| shift_and_covariate (a5ee41e5e212fcc0) | oracle_context/mean168 | 0.005 | 0 | 0.05333333333333334 |  | 279.5 |
