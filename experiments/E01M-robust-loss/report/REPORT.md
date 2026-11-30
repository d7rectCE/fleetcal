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
| null (2f24d511150011c3) | raw/cusum025 | 0.05 | 0.0481 |  |  |  |
| null (2f24d511150011c3) | raw/cusum025 | 0.005 | 0.00405 |  |  |  |
| null (2f24d511150011c3) | raw/clip15 | 0.05 | 0.0489 |  |  |  |
| null (2f24d511150011c3) | raw/clip15 | 0.005 | 0.0045 |  |  |  |
| null (2f24d511150011c3) | raw/clip3 | 0.05 | 0.0468 |  |  |  |
| null (2f24d511150011c3) | raw/clip3 | 0.005 | 0.0044 |  |  |  |
| null (2f24d511150011c3) | raw/clip6 | 0.05 | 0.048 |  |  |  |
| null (2f24d511150011c3) | raw/clip6 | 0.005 | 0.0041 |  |  |  |
| null (2f24d511150011c3) | raw/mean168 | 0.05 | 0.04835 |  |  |  |
| null (2f24d511150011c3) | raw/mean168 | 0.005 | 0.0041 |  |  |  |
| null (2f24d511150011c3) | raw/mean672 | 0.05 | 0.04795 |  |  |  |
| null (2f24d511150011c3) | raw/mean672 | 0.005 | 0.00505 |  |  |  |
| null (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0.0494 |  |  |  |
| null (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0.00425 |  |  |  |
| null (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0.0482 |  |  |  |
| null (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0.0047 |  |  |  |
| null (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0.0467 |  |  |  |
| null (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0.0042 |  |  |  |
| dense_010 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 0.4066666666666667 |  | 250.0 |
| dense_010 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 0.15966666666666668 |  | 296.0 |
| dense_010 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 0.30633333333333335 |  | 253.0 |
| dense_010 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.087 |  | 265.0 |
| dense_010 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 0.405 |  | 248.0 |
| dense_010 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.16166666666666665 |  | 296.0 |
| dense_010 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 0.4066666666666667 |  | 250.0 |
| dense_010 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.16133333333333333 |  | 295.5 |
| dense_010 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 0.6856666666666666 |  | 232.0 |
| dense_010 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 0.277 |  | 292.0 |
| dense_010 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 0.8473333333333334 |  | 491.0 |
| dense_010 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 0.5116666666666667 |  | 491.0 |
| dense_010 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 0.368 |  | 249.5 |
| dense_010 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 0.13433333333333333 |  | 305.0 |
| dense_010 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 0.06633333333333333 |  | 271.0 |
| dense_010 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.006333333333333333 |  | 256.0 |
| dense_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.33466666666666667 |  | 266.0 |
| dense_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.116 |  | 313.0 |
| dense_025 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 0.9893333333333333 |  | 89.0 |
| dense_025 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 0.9956666666666667 |  | 131.0 |
| dense_025 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 0.985 |  | 91.0 |
| dense_025 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.9743333333333334 |  | 138.0 |
| dense_025 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 0.991 |  | 86.0 |
| dense_025 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.9956666666666667 |  | 127.0 |
| dense_025 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 0.9893333333333333 |  | 89.0 |
| dense_025 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.9956666666666667 |  | 131.0 |
| dense_025 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 0.9973333333333333 |  | 104.0 |
| dense_025 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 0.998 |  | 133.0 |
| dense_025 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 1.0 |  | 491.0 |
| dense_025 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 1.0 |  | 491.0 |
| dense_025 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 0.9883333333333333 |  | 93.0 |
| dense_025 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 0.9903333333333333 |  | 138.0 |
| dense_025 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 0.13233333333333333 |  | 262.0 |
| dense_025 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.021333333333333333 |  | 254.0 |
| dense_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.9856666666666667 |  | 97.0 |
| dense_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.993 |  | 141.0 |
| sparse27_010 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 0.6476666666666666 |  | 232.0 |
| sparse27_010 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 0.324 |  | 281.0 |
| sparse27_010 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 0.163 |  | 276.0 |
| sparse27_010 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.030666666666666665 |  | 292.0 |
| sparse27_010 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 0.45366666666666666 |  | 259.0 |
| sparse27_010 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.16566666666666666 |  | 279.0 |
| sparse27_010 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 0.6426666666666667 |  | 233.0 |
| sparse27_010 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.32 |  | 279.0 |
| sparse27_010 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 0.7783333333333333 |  | 227.0 |
| sparse27_010 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 0.398 |  | 285.0 |
| sparse27_010 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 0.837 |  | 491.0 |
| sparse27_010 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 0.5143333333333333 |  | 491.0 |
| sparse27_010 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 0.619 |  | 233.0 |
| sparse27_010 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 0.29333333333333333 |  | 273.5 |
| sparse27_010 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 0.85 |  | 166.0 |
| sparse27_010 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.53 |  | 234.5 |
| sparse27_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.8236666666666667 |  | 185.0 |
| sparse27_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.4846666666666667 |  | 247.0 |
| sparse27_025 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 0.989 |  | 53.0 |
| sparse27_025 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 0.9996666666666667 |  | 88.0 |
| sparse27_025 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 0.17033333333333334 |  | 276.0 |
| sparse27_025 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.039 |  | 262.0 |
| sparse27_025 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 0.565 |  | 248.0 |
| sparse27_025 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.23533333333333334 |  | 295.0 |
| sparse27_025 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 0.9876666666666667 |  | 96.0 |
| sparse27_025 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.9856666666666667 |  | 162.0 |
| sparse27_025 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 0.9966666666666667 |  | 99.0 |
| sparse27_025 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 0.9996666666666667 |  | 128.0 |
| sparse27_025 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 1.0 |  | 491.0 |
| sparse27_025 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 1.0 |  | 491.0 |
| sparse27_025 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 0.988 |  | 52.0 |
| sparse27_025 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 1.0 |  | 86.0 |
| sparse27_025 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 0.9836666666666667 |  | 13.0 |
| sparse27_025 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.9983333333333333 |  | 13.0 |
| sparse27_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.9883333333333333 |  | 13.0 |
| sparse27_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.9993333333333333 |  | 14.0 |
| sparse5_010 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 0.9913333333333333 |  | 100.5 |
| sparse5_010 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 0.926 |  | 203.0 |
| sparse5_010 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 0.05266666666666667 |  | 275.5 |
| sparse5_010 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.005 |  | 310.0 |
| sparse5_010 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 0.07366666666666667 |  | 249.0 |
| sparse5_010 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.008 |  | 275.0 |
| sparse5_010 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 0.22 |  | 268.5 |
| sparse5_010 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.038 |  | 265.5 |
| sparse5_010 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 0.938 |  | 207.5 |
| sparse5_010 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 0.7336666666666667 |  | 273.0 |
| sparse5_010 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 0.8476666666666667 |  | 491.0 |
| sparse5_010 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 0.529 |  | 491.0 |
| sparse5_010 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 0.991 |  | 76.0 |
| sparse5_010 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 0.9406666666666667 |  | 193.5 |
| sparse5_010 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 0.985 |  | 68.0 |
| sparse5_010 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.999 |  | 69.0 |
| sparse5_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.9906666666666667 |  | 69.0 |
| sparse5_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.9996666666666667 |  | 69.0 |
| sparse5_025 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 0.9923333333333333 |  | 68.0 |
| sparse5_025 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 1.0 |  | 69.0 |
| sparse5_025 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 0.048666666666666664 |  | 274.0 |
| sparse5_025 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.004666666666666667 |  | 264.5 |
| sparse5_025 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 0.07566666666666666 |  | 268.0 |
| sparse5_025 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.009 |  | 257.0 |
| sparse5_025 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 0.219 |  | 272.0 |
| sparse5_025 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.03866666666666667 |  | 267.5 |
| sparse5_025 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 0.9966666666666667 |  | 95.0 |
| sparse5_025 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 1.0 |  | 128.0 |
| sparse5_025 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 1.0 |  | 491.0 |
| sparse5_025 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 1.0 |  | 491.0 |
| sparse5_025 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 0.991 |  | 68.0 |
| sparse5_025 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 1.0 |  | 69.0 |
| sparse5_025 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 0.9893333333333333 |  | 68.5 |
| sparse5_025 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.9976666666666667 |  | 69.0 |
| sparse5_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.9896666666666667 |  | 69.0 |
| sparse5_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.9993333333333333 |  | 69.0 |
| burst5_010 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 0.9886666666666667 |  | 262.0 |
| burst5_010 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 0.9986666666666667 |  | 267.0 |
| burst5_010 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 0.13166666666666665 |  | 259.0 |
| burst5_010 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.02033333333333333 |  | 320.0 |
| burst5_010 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 0.36133333333333334 |  | 272.0 |
| burst5_010 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.056 |  | 285.5 |
| burst5_010 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 0.9886666666666667 |  | 264.0 |
| burst5_010 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.9986666666666667 |  | 269.5 |
| burst5_010 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 0.9953333333333333 |  | 262.5 |
| burst5_010 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 0.9983333333333333 |  | 268.0 |
| burst5_010 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 0.8556666666666667 |  | 491.0 |
| burst5_010 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 0.5493333333333333 |  | 491.0 |
| burst5_010 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 0.9883333333333333 |  | 262.0 |
| burst5_010 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 0.9986666666666667 |  | 267.0 |
| burst5_010 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 0.9876666666666667 |  | 260.0 |
| burst5_010 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.9993333333333333 |  | 266.0 |
| burst5_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.989 |  | 261.0 |
| burst5_010 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.9993333333333333 |  | 266.0 |
| burst5_025 (2f24d511150011c3) | raw/cusum025 | 0.05 | 0 | 0.9903333333333333 |  | 257.0 |
| burst5_025 (2f24d511150011c3) | raw/cusum025 | 0.005 | 0 | 0.9996666666666667 |  | 262.0 |
| burst5_025 (2f24d511150011c3) | raw/clip15 | 0.05 | 0 | 0.137 |  | 307.0 |
| burst5_025 (2f24d511150011c3) | raw/clip15 | 0.005 | 0 | 0.017666666666666667 |  | 288.0 |
| burst5_025 (2f24d511150011c3) | raw/clip3 | 0.05 | 0 | 0.3423333333333333 |  | 277.0 |
| burst5_025 (2f24d511150011c3) | raw/clip3 | 0.005 | 0 | 0.058333333333333334 |  | 272.0 |
| burst5_025 (2f24d511150011c3) | raw/clip6 | 0.05 | 0 | 0.9903333333333333 |  | 260.0 |
| burst5_025 (2f24d511150011c3) | raw/clip6 | 0.005 | 0 | 0.9996666666666667 |  | 266.0 |
| burst5_025 (2f24d511150011c3) | raw/mean168 | 0.05 | 0 | 0.9953333333333333 |  | 257.5 |
| burst5_025 (2f24d511150011c3) | raw/mean168 | 0.005 | 0 | 1.0 |  | 263.0 |
| burst5_025 (2f24d511150011c3) | raw/mean672 | 0.05 | 0 | 1.0 |  | 491.0 |
| burst5_025 (2f24d511150011c3) | raw/mean672 | 0.005 | 0 | 1.0 |  | 491.0 |
| burst5_025 (2f24d511150011c3) | raw/whiten_cusum | 0.05 | 0 | 0.9916666666666667 |  | 257.0 |
| burst5_025 (2f24d511150011c3) | raw/whiten_cusum | 0.005 | 0 | 0.9996666666666667 |  | 262.0 |
| burst5_025 (2f24d511150011c3) | raw/tail_cusum | 0.05 | 0 | 0.986 |  | 258.0 |
| burst5_025 (2f24d511150011c3) | raw/tail_cusum | 0.005 | 0 | 0.9993333333333333 |  | 262.0 |
| burst5_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.05 | 0 | 0.9886666666666667 |  | 257.0 |
| burst5_025 (2f24d511150011c3) | raw/clip3_plus_tail | 0.005 | 0 | 0.9996666666666667 |  | 262.0 |
| null (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0.04935 |  |  |  |
| null (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0.00475 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0.051 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0.0054 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0.0486 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0.00555 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0.0517 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0.0049 |  |  |  |
| null (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0.0479 |  |  |  |
| null (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0.0056 |  |  |  |
| null (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0.0534 |  |  |  |
| null (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0.00525 |  |  |  |
| null (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0.04955 |  |  |  |
| null (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0.00485 |  |  |  |
| null (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0.04975 |  |  |  |
| null (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0.00475 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0.0486 |  |  |  |
| null (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0.0054 |  |  |  |
| dense_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 0.103 |  | 302.0 |
| dense_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.006 |  | 403.5 |
| dense_010 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 0.17166666666666666 |  | 248.0 |
| dense_010 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.04066666666666666 |  | 297.0 |
| dense_010 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 0.18833333333333332 |  | 268.0 |
| dense_010 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.049 |  | 322.0 |
| dense_010 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 0.16633333333333333 |  | 287.0 |
| dense_010 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.039 |  | 362.0 |
| dense_010 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 0.15666666666666668 |  | 273.5 |
| dense_010 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.007 |  | 223.0 |
| dense_010 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 0.372 |  | 491.0 |
| dense_010 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.06633333333333333 |  | 491.0 |
| dense_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 0.059666666666666666 |  | 282.0 |
| dense_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.003 |  | 325.0 |
| dense_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 0.042333333333333334 |  | 303.0 |
| dense_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.0023333333333333335 |  | 449.0 |
| dense_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.134 |  | 296.0 |
| dense_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.034 |  | 330.0 |
| dense_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 0.629 |  | 286.0 |
| dense_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.182 |  | 426.5 |
| dense_025 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 0.7966666666666666 |  | 167.0 |
| dense_025 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.6243333333333333 |  | 232.0 |
| dense_025 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 0.81 |  | 182.0 |
| dense_025 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.6826666666666666 |  | 260.0 |
| dense_025 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 0.764 |  | 219.0 |
| dense_025 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.594 |  | 300.5 |
| dense_025 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 0.6663333333333333 |  | 202.0 |
| dense_025 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.055 |  | 321.0 |
| dense_025 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 0.9573333333333334 |  | 491.0 |
| dense_025 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.6563333333333333 |  | 491.0 |
| dense_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 0.25066666666666665 |  | 286.0 |
| dense_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.033 |  | 403.0 |
| dense_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 0.043 |  | 297.0 |
| dense_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.0033333333333333335 |  | 349.5 |
| dense_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.7703333333333333 |  | 205.0 |
| dense_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.636 |  | 279.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 0.10433333333333333 |  | 292.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.013333333333333334 |  | 305.5 |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 0.09433333333333334 |  | 269.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.015666666666666666 |  | 289.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 0.18433333333333332 |  | 273.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.051333333333333335 |  | 305.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 0.17766666666666667 |  | 277.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.05466666666666667 |  | 322.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 0.15533333333333332 |  | 275.5 |
| sparse27_010 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.013666666666666667 |  | 276.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 0.36433333333333334 |  | 491.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.06666666666666667 |  | 491.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 0.066 |  | 296.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.006666666666666667 |  | 193.5 |
| sparse27_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 0.047 |  | 268.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.005666666666666667 |  | 187.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.134 |  | 289.0 |
| sparse27_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.035666666666666666 |  | 320.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 0.755 |  | 255.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.272 |  | 394.5 |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 0.10033333333333333 |  | 270.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.015 |  | 302.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 0.25533333333333336 |  | 272.5 |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.068 |  | 310.5 |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 0.773 |  | 240.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.5013333333333333 |  | 324.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 0.8123333333333334 |  | 204.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.14766666666666667 |  | 290.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 0.955 |  | 491.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.6683333333333333 |  | 491.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 0.5153333333333333 |  | 261.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.078 |  | 375.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 0.9333333333333333 |  | 200.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.4786666666666667 |  | 437.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.8943333333333333 |  | 269.0 |
| sparse27_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.213 |  | 451.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 0.22433333333333333 |  | 274.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.015 |  | 307.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 0.04033333333333333 |  | 301.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.006666666666666667 |  | 272.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 0.05533333333333333 |  | 261.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.007666666666666666 |  | 259.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 0.07866666666666666 |  | 261.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.01 |  | 270.5 |
| sparse5_010 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 0.2956666666666667 |  | 275.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.018 |  | 265.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 0.37733333333333335 |  | 491.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.06566666666666666 |  | 491.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 0.24266666666666667 |  | 262.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.009333333333333334 |  | 271.5 |
| sparse5_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 0.788 |  | 305.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.030666666666666665 |  | 408.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.48133333333333334 |  | 372.0 |
| sparse5_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.015 |  | 353.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 0.9476666666666667 |  | 177.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.5396666666666666 |  | 336.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 0.04733333333333333 |  | 258.5 |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.004666666666666667 |  | 177.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 0.05533333333333333 |  | 300.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.008 |  | 185.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 0.07633333333333334 |  | 287.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.013 |  | 202.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 0.9426666666666667 |  | 190.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.516 |  | 299.5 |
| sparse5_025 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 0.9563333333333334 |  | 491.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.6863333333333334 |  | 491.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 0.9723333333333334 |  | 70.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.6086666666666667 |  | 271.5 |
| sparse5_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 0.9846666666666667 |  | 93.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.9673333333333334 |  | 289.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.9813333333333333 |  | 164.0 |
| sparse5_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.9276666666666666 |  | 362.0 |
| burst5_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 0.9523333333333334 |  | 272.0 |
| burst5_010 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.048666666666666664 |  | 328.5 |
| burst5_010 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 0.06366666666666666 |  | 319.0 |
| burst5_010 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.004333333333333333 |  | 422.0 |
| burst5_010 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 0.09166666666666666 |  | 302.0 |
| burst5_010 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.008666666666666666 |  | 358.0 |
| burst5_010 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 0.23533333333333334 |  | 289.5 |
| burst5_010 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.028666666666666667 |  | 290.5 |
| burst5_010 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 0.7056666666666667 |  | 279.0 |
| burst5_010 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.08066666666666666 |  | 319.5 |
| burst5_010 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 0.392 |  | 491.0 |
| burst5_010 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.06933333333333333 |  | 491.0 |
| burst5_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 0.9686666666666667 |  | 271.5 |
| burst5_010 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.066 |  | 285.0 |
| burst5_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 0.9706666666666667 |  | 270.5 |
| burst5_010 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.049 |  | 353.0 |
| burst5_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.917 |  | 275.0 |
| burst5_010 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.019333333333333334 |  | 350.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.05 | 0 | 0.9863333333333333 |  | 261.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/cusum025 | 0.005 | 0 | 0.9823333333333333 |  | 267.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/clip15 | 0.05 | 0 | 0.06433333333333334 |  | 278.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/clip15 | 0.005 | 0 | 0.01 |  | 297.5 |
| burst5_025 (cbbda7cd6e58293e) | raw/clip3 | 0.05 | 0 | 0.09566666666666666 |  | 268.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/clip3 | 0.005 | 0 | 0.016666666666666666 |  | 319.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/clip6 | 0.05 | 0 | 0.23166666666666666 |  | 262.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/clip6 | 0.005 | 0 | 0.030666666666666665 |  | 277.5 |
| burst5_025 (cbbda7cd6e58293e) | raw/mean168 | 0.05 | 0 | 0.986 |  | 260.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/mean168 | 0.005 | 0 | 0.9713333333333334 |  | 267.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/mean672 | 0.05 | 0 | 0.9546666666666667 |  | 491.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/mean672 | 0.005 | 0 | 0.6933333333333334 |  | 491.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.05 | 0 | 0.9853333333333333 |  | 260.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/whiten_cusum | 0.005 | 0 | 0.9853333333333333 |  | 266.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.05 | 0 | 0.9873333333333333 |  | 260.5 |
| burst5_025 (cbbda7cd6e58293e) | raw/tail_cusum | 0.005 | 0 | 0.9856666666666667 |  | 267.0 |
| burst5_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.05 | 0 | 0.9866666666666667 |  | 260.5 |
| burst5_025 (cbbda7cd6e58293e) | raw/clip3_plus_tail | 0.005 | 0 | 0.973 |  | 267.0 |
| null (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0.05195 |  |  |  |
| null (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0.0049 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0.05275 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0.00555 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0.05135 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0.00525 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0.0519 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0.0049 |  |  |  |
| null (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0.0518 |  |  |  |
| null (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0.00515 |  |  |  |
| null (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0.0522 |  |  |  |
| null (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0.00455 |  |  |  |
| null (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0.0529 |  |  |  |
| null (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0.00535 |  |  |  |
| null (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0.0496 |  |  |  |
| null (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0.00485 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0.04355 |  |  |  |
| null (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0.00405 |  |  |  |
| dense_010 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 0.11733333333333333 |  | 287.5 |
| dense_010 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.018 |  | 374.5 |
| dense_010 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.1 |  | 283.0 |
| dense_010 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.015666666666666666 |  | 353.0 |
| dense_010 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.118 |  | 287.0 |
| dense_010 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.017666666666666667 |  | 381.0 |
| dense_010 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.11733333333333333 |  | 287.5 |
| dense_010 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.018 |  | 374.5 |
| dense_010 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 0.107 |  | 276.0 |
| dense_010 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.012333333333333333 |  | 307.0 |
| dense_010 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.239 |  | 491.0 |
| dense_010 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.030333333333333334 |  | 491.0 |
| dense_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 0.09366666666666666 |  | 272.0 |
| dense_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.014 |  | 344.5 |
| dense_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 0.062 |  | 274.0 |
| dense_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.007333333333333333 |  | 385.5 |
| dense_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.08566666666666667 |  | 292.0 |
| dense_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 0.010666666666666666 |  | 415.0 |
| dense_025 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 0.5123333333333333 |  | 320.0 |
| dense_025 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.13533333333333333 |  | 420.0 |
| dense_025 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.43266666666666664 |  | 284.0 |
| dense_025 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.12366666666666666 |  | 381.0 |
| dense_025 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.522 |  | 314.0 |
| dense_025 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.14433333333333334 |  | 413.0 |
| dense_025 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.5123333333333333 |  | 320.0 |
| dense_025 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.13533333333333333 |  | 420.0 |
| dense_025 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 0.32966666666666666 |  | 246.0 |
| dense_025 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.03833333333333333 |  | 279.0 |
| dense_025 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.8196666666666667 |  | 491.0 |
| dense_025 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.2783333333333333 |  | 491.0 |
| dense_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 0.303 |  | 278.0 |
| dense_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.073 |  | 368.0 |
| dense_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 0.105 |  | 274.0 |
| dense_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.020666666666666667 |  | 261.0 |
| dense_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.3903333333333333 |  | 349.0 |
| dense_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 0.08433333333333333 |  | 416.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 0.116 |  | 305.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.021 |  | 356.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.06633333333333333 |  | 301.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.010333333333333333 |  | 302.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.095 |  | 301.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.015333333333333332 |  | 369.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.11533333333333333 |  | 305.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.020666666666666667 |  | 360.5 |
| sparse27_010 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 0.112 |  | 287.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.012 |  | 332.5 |
| sparse27_010 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.23833333333333334 |  | 491.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.03233333333333333 |  | 491.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 0.103 |  | 275.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.015 |  | 348.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 0.2786666666666667 |  | 235.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.045 |  | 318.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.183 |  | 259.0 |
| sparse27_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 0.026333333333333334 |  | 297.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 0.624 |  | 294.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.17033333333333334 |  | 400.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.06466666666666666 |  | 267.5 |
| sparse27_025 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.007333333333333333 |  | 357.5 |
| sparse27_025 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.11166666666666666 |  | 305.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.014 |  | 353.5 |
| sparse27_025 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.37833333333333335 |  | 319.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.06966666666666667 |  | 397.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 0.49366666666666664 |  | 260.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.06233333333333333 |  | 309.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.819 |  | 491.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.292 |  | 491.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 0.49266666666666664 |  | 264.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.118 |  | 361.5 |
| sparse27_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 0.989 |  | 24.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.999 |  | 50.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.994 |  | 30.0 |
| sparse27_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 1.0 |  | 62.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 0.157 |  | 315.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.016 |  | 362.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.042333333333333334 |  | 240.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.004333333333333333 |  | 357.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.04666666666666667 |  | 267.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.004 |  | 276.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.05733333333333333 |  | 296.5 |
| sparse5_010 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.006666666666666667 |  | 384.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 0.14166666666666666 |  | 301.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.013 |  | 252.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.24466666666666667 |  | 491.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.025666666666666667 |  | 491.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 0.193 |  | 285.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.016666666666666666 |  | 336.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 0.9853333333333333 |  | 67.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.999 |  | 68.0 |
| sparse5_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.9893333333333333 |  | 67.5 |
| sparse5_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 0.9996666666666667 |  | 76.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 0.9016666666666666 |  | 234.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.322 |  | 356.5 |
| sparse5_025 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.04133333333333333 |  | 238.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.004666666666666667 |  | 217.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.04733333333333333 |  | 250.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.005 |  | 234.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.061 |  | 273.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.007666666666666666 |  | 278.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 0.8153333333333334 |  | 250.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.23833333333333334 |  | 290.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.8396666666666667 |  | 491.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.3006666666666667 |  | 491.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 0.9886666666666667 |  | 70.5 |
| sparse5_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.5126666666666667 |  | 300.5 |
| sparse5_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 0.9883333333333333 |  | 70.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.9983333333333333 |  | 70.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.993 |  | 70.0 |
| sparse5_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 0.9993333333333333 |  | 70.0 |
| burst5_010 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 0.7113333333333334 |  | 260.0 |
| burst5_010 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.036 |  | 307.0 |
| burst5_010 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.051666666666666666 |  | 253.0 |
| burst5_010 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.005666666666666667 |  | 293.0 |
| burst5_010 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.053 |  | 247.0 |
| burst5_010 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.007 |  | 312.0 |
| burst5_010 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.079 |  | 254.0 |
| burst5_010 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.008666666666666666 |  | 358.0 |
| burst5_010 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 0.336 |  | 273.5 |
| burst5_010 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.03866666666666667 |  | 285.5 |
| burst5_010 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.23566666666666666 |  | 491.0 |
| burst5_010 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.028666666666666667 |  | 491.0 |
| burst5_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 0.9896666666666667 |  | 261.0 |
| burst5_010 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.053 |  | 274.0 |
| burst5_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 0.988 |  | 261.0 |
| burst5_010 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.9996666666666667 |  | 265.0 |
| burst5_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.9923333333333333 |  | 262.0 |
| burst5_010 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 1.0 |  | 265.0 |
| burst5_025 (814b5498ae79d1a4) | raw/cusum025 | 0.05 | 0 | 0.9893333333333333 |  | 254.0 |
| burst5_025 (814b5498ae79d1a4) | raw/cusum025 | 0.005 | 0 | 0.9993333333333333 |  | 261.0 |
| burst5_025 (814b5498ae79d1a4) | raw/clip15 | 0.05 | 0 | 0.041 |  | 241.0 |
| burst5_025 (814b5498ae79d1a4) | raw/clip15 | 0.005 | 0 | 0.004333333333333333 |  | 82.0 |
| burst5_025 (814b5498ae79d1a4) | raw/clip3 | 0.05 | 0 | 0.04933333333333333 |  | 229.5 |
| burst5_025 (814b5498ae79d1a4) | raw/clip3 | 0.005 | 0 | 0.007333333333333333 |  | 285.0 |
| burst5_025 (814b5498ae79d1a4) | raw/clip6 | 0.05 | 0 | 0.06933333333333333 |  | 250.5 |
| burst5_025 (814b5498ae79d1a4) | raw/clip6 | 0.005 | 0 | 0.01 |  | 312.5 |
| burst5_025 (814b5498ae79d1a4) | raw/mean168 | 0.05 | 0 | 0.9893333333333333 |  | 254.5 |
| burst5_025 (814b5498ae79d1a4) | raw/mean168 | 0.005 | 0 | 0.9466666666666667 |  | 263.0 |
| burst5_025 (814b5498ae79d1a4) | raw/mean672 | 0.05 | 0 | 0.8413333333333334 |  | 491.0 |
| burst5_025 (814b5498ae79d1a4) | raw/mean672 | 0.005 | 0 | 0.303 |  | 491.0 |
| burst5_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.05 | 0 | 0.9866666666666667 |  | 253.0 |
| burst5_025 (814b5498ae79d1a4) | raw/whiten_cusum | 0.005 | 0 | 0.9986666666666667 |  | 259.5 |
| burst5_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.05 | 0 | 0.9876666666666667 |  | 253.0 |
| burst5_025 (814b5498ae79d1a4) | raw/tail_cusum | 0.005 | 0 | 0.9993333333333333 |  | 258.0 |
| burst5_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.05 | 0 | 0.9896666666666667 |  | 253.0 |
| burst5_025 (814b5498ae79d1a4) | raw/clip3_plus_tail | 0.005 | 0 | 0.9993333333333333 |  | 258.0 |
| null (ab81c415a82af603) | raw/cusum025 | 0.05 | 0.0492 |  |  |  |
| null (ab81c415a82af603) | raw/cusum025 | 0.005 | 0.00445 |  |  |  |
| null (ab81c415a82af603) | raw/clip15 | 0.05 | 0.0487 |  |  |  |
| null (ab81c415a82af603) | raw/clip15 | 0.005 | 0.0042 |  |  |  |
| null (ab81c415a82af603) | raw/clip3 | 0.05 | 0.04895 |  |  |  |
| null (ab81c415a82af603) | raw/clip3 | 0.005 | 0.0043 |  |  |  |
| null (ab81c415a82af603) | raw/clip6 | 0.05 | 0.04975 |  |  |  |
| null (ab81c415a82af603) | raw/clip6 | 0.005 | 0.00425 |  |  |  |
| null (ab81c415a82af603) | raw/mean168 | 0.05 | 0.04805 |  |  |  |
| null (ab81c415a82af603) | raw/mean168 | 0.005 | 0.00385 |  |  |  |
| null (ab81c415a82af603) | raw/mean672 | 0.05 | 0.0462 |  |  |  |
| null (ab81c415a82af603) | raw/mean672 | 0.005 | 0.0042 |  |  |  |
| null (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0.04955 |  |  |  |
| null (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0.00415 |  |  |  |
| null (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0.0489 |  |  |  |
| null (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0.00445 |  |  |  |
| null (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0.03635 |  |  |  |
| null (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0.00365 |  |  |  |
| dense_010 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 0.11766666666666667 |  | 315.0 |
| dense_010 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.020666666666666667 |  | 369.0 |
| dense_010 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.144 |  | 283.5 |
| dense_010 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.029 |  | 345.0 |
| dense_010 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.14333333333333334 |  | 295.5 |
| dense_010 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.029 |  | 380.0 |
| dense_010 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.12166666666666667 |  | 303.0 |
| dense_010 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.02033333333333333 |  | 362.0 |
| dense_010 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 0.11366666666666667 |  | 285.0 |
| dense_010 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.008333333333333333 |  | 356.0 |
| dense_010 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.22066666666666668 |  | 491.0 |
| dense_010 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.03133333333333333 |  | 491.0 |
| dense_010 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 0.08766666666666667 |  | 292.0 |
| dense_010 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.013666666666666667 |  | 393.0 |
| dense_010 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 0.046 |  | 282.0 |
| dense_010 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.006 |  | 358.0 |
| dense_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.09 |  | 327.0 |
| dense_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.017666666666666667 |  | 405.0 |
| dense_025 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 0.5116666666666667 |  | 320.0 |
| dense_025 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.165 |  | 406.0 |
| dense_025 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.6233333333333333 |  | 241.0 |
| dense_025 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.3473333333333333 |  | 341.5 |
| dense_025 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.5933333333333334 |  | 286.0 |
| dense_025 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.277 |  | 385.0 |
| dense_025 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.5253333333333333 |  | 314.0 |
| dense_025 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.181 |  | 403.0 |
| dense_025 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 0.3496666666666667 |  | 252.0 |
| dense_025 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.033666666666666664 |  | 305.0 |
| dense_025 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.753 |  | 491.0 |
| dense_025 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.28933333333333333 |  | 491.0 |
| dense_025 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 0.32466666666666666 |  | 300.0 |
| dense_025 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.08466666666666667 |  | 400.0 |
| dense_025 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 0.067 |  | 279.0 |
| dense_025 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.01 |  | 350.0 |
| dense_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.48933333333333334 |  | 329.5 |
| dense_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.201 |  | 405.0 |
| sparse27_010 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 0.12333333333333334 |  | 326.0 |
| sparse27_010 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.02033333333333333 |  | 376.0 |
| sparse27_010 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.07166666666666667 |  | 296.0 |
| sparse27_010 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.012333333333333333 |  | 328.0 |
| sparse27_010 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.109 |  | 315.0 |
| sparse27_010 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.021333333333333333 |  | 388.0 |
| sparse27_010 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.12466666666666666 |  | 317.5 |
| sparse27_010 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.020666666666666667 |  | 385.0 |
| sparse27_010 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 0.113 |  | 300.0 |
| sparse27_010 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.011666666666666667 |  | 315.0 |
| sparse27_010 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.21333333333333335 |  | 491.0 |
| sparse27_010 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.03133333333333333 |  | 491.0 |
| sparse27_010 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 0.09433333333333334 |  | 305.0 |
| sparse27_010 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.015666666666666666 |  | 338.0 |
| sparse27_010 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 0.08966666666666667 |  | 297.0 |
| sparse27_010 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.008333333333333333 |  | 347.0 |
| sparse27_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.078 |  | 339.0 |
| sparse27_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.012 |  | 364.5 |
| sparse27_025 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 0.5893333333333334 |  | 294.0 |
| sparse27_025 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.19433333333333333 |  | 402.0 |
| sparse27_025 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.07633333333333334 |  | 314.0 |
| sparse27_025 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.007333333333333333 |  | 320.0 |
| sparse27_025 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.13066666666666665 |  | 310.5 |
| sparse27_025 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.021 |  | 395.0 |
| sparse27_025 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.3353333333333333 |  | 321.0 |
| sparse27_025 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.07466666666666667 |  | 398.5 |
| sparse27_025 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 0.472 |  | 261.0 |
| sparse27_025 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.056 |  | 331.0 |
| sparse27_025 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.759 |  | 491.0 |
| sparse27_025 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.28733333333333333 |  | 491.0 |
| sparse27_025 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 0.444 |  | 275.0 |
| sparse27_025 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.11866666666666667 |  | 359.0 |
| sparse27_025 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 0.9906666666666667 |  | 86.0 |
| sparse27_025 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.9973333333333333 |  | 234.0 |
| sparse27_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.9963333333333333 |  | 122.0 |
| sparse27_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.989 |  | 294.0 |
| sparse5_010 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 0.16066666666666668 |  | 304.0 |
| sparse5_010 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.02 |  | 371.0 |
| sparse5_010 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.03966666666666667 |  | 292.0 |
| sparse5_010 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.006333333333333333 |  | 302.0 |
| sparse5_010 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.04133333333333333 |  | 298.5 |
| sparse5_010 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.007 |  | 255.0 |
| sparse5_010 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.05566666666666667 |  | 299.0 |
| sparse5_010 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.006666666666666667 |  | 343.0 |
| sparse5_010 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 0.14366666666666666 |  | 284.0 |
| sparse5_010 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.009666666666666667 |  | 335.0 |
| sparse5_010 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.21733333333333332 |  | 491.0 |
| sparse5_010 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.024666666666666667 |  | 491.0 |
| sparse5_010 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 0.15633333333333332 |  | 290.0 |
| sparse5_010 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.016666666666666666 |  | 325.5 |
| sparse5_010 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 0.991 |  | 162.0 |
| sparse5_010 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.7093333333333334 |  | 397.0 |
| sparse5_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.9906666666666667 |  | 218.0 |
| sparse5_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.324 |  | 420.0 |
| sparse5_025 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 0.8586666666666667 |  | 248.0 |
| sparse5_025 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.337 |  | 363.0 |
| sparse5_025 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.051666666666666666 |  | 247.0 |
| sparse5_025 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.006333333333333333 |  | 218.0 |
| sparse5_025 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.055 |  | 273.0 |
| sparse5_025 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.008 |  | 266.5 |
| sparse5_025 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.067 |  | 271.0 |
| sparse5_025 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.008333333333333333 |  | 327.0 |
| sparse5_025 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 0.7803333333333333 |  | 247.0 |
| sparse5_025 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.208 |  | 304.0 |
| sparse5_025 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.78 |  | 491.0 |
| sparse5_025 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.31033333333333335 |  | 491.0 |
| sparse5_025 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 0.965 |  | 171.0 |
| sparse5_025 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.4176666666666667 |  | 317.0 |
| sparse5_025 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 0.9883333333333333 |  | 69.0 |
| sparse5_025 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.999 |  | 165.0 |
| sparse5_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.9943333333333333 |  | 69.0 |
| sparse5_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.999 |  | 171.0 |
| burst5_010 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 0.4583333333333333 |  | 275.0 |
| burst5_010 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.042333333333333334 |  | 337.0 |
| burst5_010 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.04666666666666667 |  | 237.5 |
| burst5_010 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.008333333333333333 |  | 261.0 |
| burst5_010 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.058333333333333334 |  | 265.0 |
| burst5_010 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.009 |  | 313.0 |
| burst5_010 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.07666666666666666 |  | 283.0 |
| burst5_010 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.009666666666666667 |  | 335.0 |
| burst5_010 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 0.3566666666666667 |  | 285.0 |
| burst5_010 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.035333333333333335 |  | 313.0 |
| burst5_010 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.22433333333333333 |  | 491.0 |
| burst5_010 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.03866666666666667 |  | 491.0 |
| burst5_010 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 0.947 |  | 252.0 |
| burst5_010 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.04533333333333334 |  | 279.5 |
| burst5_010 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 0.9923333333333333 |  | 251.0 |
| burst5_010 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.9983333333333333 |  | 259.0 |
| burst5_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.996 |  | 252.0 |
| burst5_010 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.9526666666666667 |  | 260.5 |
| burst5_025 (ab81c415a82af603) | raw/cusum025 | 0.05 | 0 | 0.993 |  | 265.0 |
| burst5_025 (ab81c415a82af603) | raw/cusum025 | 0.005 | 0 | 0.991 |  | 272.0 |
| burst5_025 (ab81c415a82af603) | raw/clip15 | 0.05 | 0 | 0.050666666666666665 |  | 275.5 |
| burst5_025 (ab81c415a82af603) | raw/clip15 | 0.005 | 0 | 0.004 |  | 309.0 |
| burst5_025 (ab81c415a82af603) | raw/clip3 | 0.05 | 0 | 0.055 |  | 279.0 |
| burst5_025 (ab81c415a82af603) | raw/clip3 | 0.005 | 0 | 0.006 |  | 340.5 |
| burst5_025 (ab81c415a82af603) | raw/clip6 | 0.05 | 0 | 0.07933333333333334 |  | 283.5 |
| burst5_025 (ab81c415a82af603) | raw/clip6 | 0.005 | 0 | 0.008 |  | 314.5 |
| burst5_025 (ab81c415a82af603) | raw/mean168 | 0.05 | 0 | 0.993 |  | 266.0 |
| burst5_025 (ab81c415a82af603) | raw/mean168 | 0.005 | 0 | 0.853 |  | 277.0 |
| burst5_025 (ab81c415a82af603) | raw/mean672 | 0.05 | 0 | 0.793 |  | 491.0 |
| burst5_025 (ab81c415a82af603) | raw/mean672 | 0.005 | 0 | 0.32233333333333336 |  | 491.0 |
| burst5_025 (ab81c415a82af603) | raw/whiten_cusum | 0.05 | 0 | 0.991 |  | 264.0 |
| burst5_025 (ab81c415a82af603) | raw/whiten_cusum | 0.005 | 0 | 0.997 |  | 271.0 |
| burst5_025 (ab81c415a82af603) | raw/tail_cusum | 0.05 | 0 | 0.9853333333333333 |  | 265.0 |
| burst5_025 (ab81c415a82af603) | raw/tail_cusum | 0.005 | 0 | 0.998 |  | 269.5 |
| burst5_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.05 | 0 | 0.993 |  | 265.0 |
| burst5_025 (ab81c415a82af603) | raw/clip3_plus_tail | 0.005 | 0 | 0.9983333333333333 |  | 270.0 |
