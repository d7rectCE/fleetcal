# E05E. Detectors at empirically matched local sizes

Oracle-trained fixed-reference comparison. Intervals, delays and premature alarms are in the output CSV.

| Case | q | Policy | Null | Scale | Ramp | Rare | Cyclic |
|---|---:|---|---:|---:|---:|---:|---:|
| kel_garch | 0.005 | ewma | 0.0046 | 1.6% | 1.7% | 3.9% | 1.4% |
| kel_garch | 0.005 | mae | 0.0047 | 4.0% | 3.5% | 10.0% | 2.1% |
| kel_garch | 0.005 | page_hinkley | 0.0052 | 3.1% | 4.5% | 11.0% | 2.0% |
| kel_garch | 0.005 | rank | 0.0060 | 53.0% | 43.5% | 0.4% | 21.9% |
| kel_garch | 0.005 | rank_raw | 0.0053 | 50.9% | 41.1% | 0.7% | 19.9% |
| kel_garch | 0.005 | rank_shewhart | 0.0056 | 50.9% | 41.1% | 6.0% | 19.9% |
| kel_garch | 0.005 | raw10 | 0.0050 | 5.1% | 4.5% | 14.1% | 3.0% |
| kel_garch | 0.005 | raw25 | 0.0049 | 3.2% | 2.9% | 8.5% | 2.1% |
| kel_garch | 0.005 | shewhart | 0.0049 | 1.4% | 1.6% | 100.0% | 1.4% |
| kel_garch | 0.005 | wasserstein | 0.0049 | 4.0% | 3.4% | 35.4% | 2.1% |
| kel_garch | 0.01 | ewma | 0.0093 | 3.9% | 3.7% | 22.1% | 3.2% |
| kel_garch | 0.01 | mae | 0.0098 | 9.5% | 8.6% | 21.7% | 5.9% |
| kel_garch | 0.01 | page_hinkley | 0.0102 | 7.4% | 10.3% | 28.3% | 5.2% |
| kel_garch | 0.01 | rank | 0.0114 | 60.7% | 52.5% | 0.7% | 30.6% |
| kel_garch | 0.01 | rank_raw | 0.0098 | 58.5% | 49.9% | 2.9% | 27.3% |
| kel_garch | 0.01 | rank_shewhart | 0.0105 | 58.5% | 49.9% | 93.2% | 27.4% |
| kel_garch | 0.01 | raw10 | 0.0096 | 11.1% | 10.7% | 37.0% | 6.2% |
| kel_garch | 0.01 | raw25 | 0.0095 | 6.1% | 5.9% | 24.9% | 4.1% |
| kel_garch | 0.01 | shewhart | 0.0099 | 3.0% | 3.2% | 99.9% | 2.2% |
| kel_garch | 0.01 | wasserstein | 0.0098 | 8.3% | 7.5% | 57.2% | 5.3% |
| pen_garch | 0.005 | ewma | 0.0060 | 1.6% | 1.4% | 2.2% | 2.2% |
| pen_garch | 0.005 | mae | 0.0055 | 3.9% | 3.5% | 8.3% | 2.1% |
| pen_garch | 0.005 | page_hinkley | 0.0055 | 2.9% | 3.2% | 5.9% | 2.6% |
| pen_garch | 0.005 | rank | 0.0052 | 69.0% | 57.9% | 0.5% | 34.4% |
| pen_garch | 0.005 | rank_raw | 0.0049 | 66.4% | 55.5% | 0.9% | 32.1% |
| pen_garch | 0.005 | rank_shewhart | 0.0050 | 66.4% | 55.5% | 1.5% | 32.1% |
| pen_garch | 0.005 | raw10 | 0.0055 | 6.7% | 4.4% | 10.3% | 3.6% |
| pen_garch | 0.005 | raw25 | 0.0055 | 3.6% | 3.1% | 5.5% | 2.9% |
| pen_garch | 0.005 | shewhart | 0.0058 | 1.5% | 1.5% | 99.5% | 1.7% |
| pen_garch | 0.005 | wasserstein | 0.0055 | 3.5% | 3.1% | 20.6% | 1.8% |
| pen_garch | 0.01 | ewma | 0.0111 | 4.0% | 3.2% | 11.4% | 3.8% |
| pen_garch | 0.01 | mae | 0.0105 | 8.3% | 7.4% | 12.3% | 5.0% |
| pen_garch | 0.01 | page_hinkley | 0.0110 | 7.0% | 8.0% | 18.9% | 5.3% |
| pen_garch | 0.01 | rank | 0.0105 | 77.8% | 68.3% | 1.1% | 43.6% |
| pen_garch | 0.01 | rank_raw | 0.0092 | 75.2% | 65.2% | 2.3% | 40.1% |
| pen_garch | 0.01 | rank_shewhart | 0.0101 | 75.2% | 65.2% | 42.6% | 40.2% |
| pen_garch | 0.01 | raw10 | 0.0108 | 12.8% | 9.7% | 28.9% | 6.6% |
| pen_garch | 0.01 | raw25 | 0.0109 | 7.9% | 6.1% | 20.2% | 5.3% |
| pen_garch | 0.01 | shewhart | 0.0106 | 3.0% | 2.5% | 99.4% | 3.2% |
| pen_garch | 0.01 | wasserstein | 0.0102 | 4.8% | 4.6% | 23.6% | 3.0% |
