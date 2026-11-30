# M: complete numerical summary

Exploratory known-DGP training, not fitted calibration or acceptance of q=0.0005.
Each seed cohort has independent training AND evaluation. Pooled intervals describe evaluation conditional on those two fitted thresholds, not uncertainty across an unlimited number of trained thresholds.
Power comparisons require attained-level review. Pointwise intervals; normal EV intervals can be inaccurate for rare clustered alerts. Zero events do not establish zero risk.
First alarm per channel; detections exclude pre-change alarms. Global alerts are ONE separate decision and never count as detection of all models.
N: V is healthy-model local alerts plus a false global alert if no model changed. Premature alerts are also reported separately and added in mean_V_with_premature.
O: covariate_shift/measurement_error are contextual-null stress tests. Raw unconditional MAE can change under covariate_shift; those alerts are not automatically false for the original target.
Loss through first alarm includes the observation triggering the alarm. Premature alarms consume the decision and cannot be interpreted as successful prevention.

| scene | method | budget | E[V] | found | global found | delay |
|---|---|---:|---:|---:|---:|---:|
| null (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/clip15 | 0.05 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/clip15 | 0.005 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/clip3 | 0.05 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/clip3 | 0.005 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/clip6 | 0.05 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/clip6 | 0.005 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/mean168 | 0.05 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/mean168 | 0.005 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/mean672 | 0.05 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/mean672 | 0.005 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 |  |  |  |
| null (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 |  |  |  |
| dense_010 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 0.25 |  | 182.0 |
| dense_010 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 0.25 |  | 182.0 |
| dense_010 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 0.5 |  | 493.5 |
| dense_010 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 0.25 |  | 181.0 |
| dense_010 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_010 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 0.25 |  | 174.0 |
| dense_010 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| dense_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| dense_025 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 1.0 |  | 136.0 |
| dense_025 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 1.0 |  | 96.5 |
| dense_025 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 1.0 |  | 115.0 |
| dense_025 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 1.0 |  | 136.0 |
| dense_025 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 1.0 |  | 139.0 |
| dense_025 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 1.0 |  | 491.0 |
| dense_025 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 1.0 |  | 120.5 |
| dense_025 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_025 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 0.0 |  |  |
| dense_025 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| dense_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 0.5 |  | 339.0 |
| sparse27_010 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 0.5 |  | 360.5 |
| sparse27_010 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 0.5 |  | 339.0 |
| sparse27_010 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 0.5 |  | 383.5 |
| sparse27_010 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 0.5 |  | 491.0 |
| sparse27_010 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 0.5 |  | 341.0 |
| sparse27_010 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 187.5 |
| sparse27_010 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 1.0 |  | 89.5 |
| sparse27_025 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 0.5 |  | 382.5 |
| sparse27_025 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 0.5 |  | 267.5 |
| sparse27_025 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 1.0 |  | 97.0 |
| sparse27_025 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 1.0 |  | 102.0 |
| sparse27_025 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 1.0 |  | 491.0 |
| sparse27_025 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 1.0 |  | 87.0 |
| sparse27_025 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 19.5 |
| sparse27_025 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse27_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 1.0 |  | 49.0 |
| sparse5_010 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 0.25 |  | 308.0 |
| sparse5_010 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 0.25 |  | 310.0 |
| sparse5_010 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 0.25 |  | 309.0 |
| sparse5_010 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 0.5 |  | 250.5 |
| sparse5_010 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 0.75 |  | 491.0 |
| sparse5_010 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 1.0 |  | 36.0 |
| sparse5_010 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 33.5 |
| sparse5_010 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 1.0 |  | 92.5 |
| sparse5_025 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| sparse5_025 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| sparse5_025 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 0.0 |  |  |
| sparse5_025 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 1.0 |  | 130.5 |
| sparse5_025 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 1.0 |  | 491.0 |
| sparse5_025 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 1.0 |  | 92.5 |
| sparse5_025 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 92.5 |
| sparse5_025 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse5_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 1.0 |  | 320.5 |
| burst5_010 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 0.25 |  | 306.0 |
| burst5_010 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 1.0 |  | 322.0 |
| burst5_010 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 1.0 |  | 323.0 |
| burst5_010 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 1.0 |  | 491.0 |
| burst5_010 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 1.0 |  | 320.5 |
| burst5_010 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 320.5 |
| burst5_010 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 1.0 |  | 382.0 |
| burst5_025 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| burst5_025 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 0.5 |  | 481.5 |
| burst5_025 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 1.0 |  | 385.5 |
| burst5_025 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 1.0 |  | 383.0 |
| burst5_025 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 1.0 |  | 491.0 |
| burst5_025 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 1.0 |  | 382.0 |
| burst5_025 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 382.0 |
| burst5_025 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| burst5_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| null (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 |  |  |  |
| dense_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 0.25 |  | 527.0 |
| dense_010 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 0.5 |  | 184.0 |
| dense_010 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 0.5 |  | 250.5 |
| dense_010 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 0.5 |  | 506.5 |
| dense_010 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 0.0 |  |  |
| dense_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 0.0 |  |  |
| dense_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| dense_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| dense_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 0.25 |  | 386.0 |
| dense_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 1.0 |  | 339.0 |
| dense_025 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 1.0 |  | 211.0 |
| dense_025 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 1.0 |  | 339.5 |
| dense_025 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 0.25 |  | 175.0 |
| dense_025 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 1.0 |  | 491.0 |
| dense_025 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 0.0 |  |  |
| dense_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 0.0 |  |  |
| dense_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| dense_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 0.25 |  | 182.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 0.25 |  | 181.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 0.25 |  | 179.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 0.25 |  | 179.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 0.25 |  | 180.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 0.5 |  | 491.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| sparse27_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 0.5 |  | 441.5 |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 0.25 |  | 536.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 0.5 |  | 497.5 |
| sparse27_025 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 0.0 |  |  |
| sparse27_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 0.25 |  | 387.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 0.25 |  | 242.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 0.25 |  | 243.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 0.25 |  | 244.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 0.25 |  | 242.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 0.25 |  | 239.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 0.25 |  | 491.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 0.5 |  | 339.5 |
| sparse5_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 0.5 |  | 339.5 |
| sparse5_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 0.75 |  | 313.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 0.25 |  | 352.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 0.25 |  | 350.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 0.75 |  | 336.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 0.75 |  | 491.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 0.75 |  | 223.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 301.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 0.5 |  | 435.5 |
| burst5_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 0.5 |  | 437.0 |
| burst5_010 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 0.5 |  | 491.0 |
| burst5_010 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 0.5 |  | 435.5 |
| burst5_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 0.5 |  | 435.5 |
| burst5_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 1.0 |  | 390.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| burst5_025 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| burst5_025 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 0.25 |  | 387.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 1.0 |  | 390.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 1.0 |  | 491.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 1.0 |  | 389.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 390.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| burst5_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| null (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 |  |  |  |
| dense_010 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| dense_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| dense_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 0.25 |  | 272.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 0.5 |  | 341.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| sparse27_025 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.25 |  | 428.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.25 |  | 191.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 0.5 |  | 199.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.5 |  | 491.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 0.25 |  | 176.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 29.5 |
| sparse27_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse27_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 66.5 |
| sparse5_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 1.0 |  | 475.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| sparse5_025 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| sparse5_025 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.0 |  |  |
| sparse5_025 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 0.75 |  | 335.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.5 |  | 508.5 |
| sparse5_025 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 0.75 |  | 286.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 114.5 |
| sparse5_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse5_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 185.5 |
| burst5_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 1.0 |  | 327.5 |
| burst5_025 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| burst5_025 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| burst5_025 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.0 |  |  |
| burst5_025 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 1.0 |  | 327.5 |
| burst5_025 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.0 |  |  |
| burst5_025 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 1.0 |  | 326.5 |
| burst5_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 325.0 |
| burst5_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| burst5_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| null (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/clip15 | 0.05 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/clip15 | 0.005 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/clip3 | 0.05 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/clip3 | 0.005 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/clip6 | 0.05 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/clip6 | 0.005 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/mean168 | 0.05 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/mean168 | 0.005 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/mean672 | 0.05 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/mean672 | 0.005 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 |  |  |  |
| null (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 |  |  |  |
| dense_010 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.25 |  | 173.0 |
| dense_010 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| dense_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| dense_025 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 0.25 |  | 473.0 |
| dense_025 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.5 |  | 275.0 |
| dense_025 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.5 |  | 420.0 |
| dense_025 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.25 |  | 464.0 |
| dense_025 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 0.0 |  |  |
| dense_025 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.25 |  | 491.0 |
| dense_025 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| dense_025 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 0.0 |  |  |
| dense_025 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_025 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 0.0 |  |  |
| dense_025 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| dense_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| dense_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse27_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 0.5 |  | 200.0 |
| sparse27_025 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.25 |  | 110.0 |
| sparse27_025 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| sparse27_025 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.25 |  | 112.0 |
| sparse27_025 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 0.25 |  | 104.0 |
| sparse27_025 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.5 |  | 496.0 |
| sparse27_025 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 0.25 |  | 84.0 |
| sparse27_025 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 106.0 |
| sparse27_025 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse27_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse27_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 201.5 |
| sparse5_010 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse5_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 0.5 |  | 453.5 |
| sparse5_025 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| sparse5_025 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| sparse5_025 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.0 |  |  |
| sparse5_025 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 0.25 |  | 382.0 |
| sparse5_025 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.25 |  | 533.0 |
| sparse5_025 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 0.5 |  | 379.0 |
| sparse5_025 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 198.5 |
| sparse5_025 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| sparse5_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| sparse5_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 0.25 |  | 220.0 |
| burst5_010 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 0.25 |  | 219.0 |
| burst5_010 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 123.0 |
| burst5_010 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| burst5_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 1.0 |  | 367.0 |
| burst5_025 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.0 |  |  |
| burst5_025 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.0 |  |  |
| burst5_025 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.0 |  |  |
| burst5_025 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 1.0 |  | 367.0 |
| burst5_025 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.25 |  | 492.0 |
| burst5_025 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 1.0 |  | 366.0 |
| burst5_025 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 1.0 |  | 363.5 |
| burst5_025 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.0 |  |  |
| burst5_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.0 |  |  |
| burst5_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.0 |  |  |
