# SHAP explanation and leave-one-scenario-out check

Positive SHAP = pushes toward attack. Part 1 changes nothing; Part 2 uses development data (training + validation scenarios) only. The test set and holdout were already scored, so a feature set picked in Part 2 is not independent of them and needs fresh runs for a final number.

## Part 1: why the frozen models raise false alarms (normal rows)

### A_original, validation

Counts: {'true negatives': 1497, 'false positives': 13, 'caught attacks': 496, 'missed attacks': 32}. False positives by scenario: {'attack_creep': 6, 'normal_wave': 4, 'normal_batch': 2, 'attack_flood': 1}

|  | true negatives | false positives | FP minus TN |
|---|---|---|---|
| replicas | 0.451 | 2.367 | 1.916 |
| cpu_utilization | 0.754 | 1.592 | 0.838 |
| request_rate | 0.043 | 1.629 | 1.586 |


Attack rows (missed vs caught):

|  | caught attacks | missed attacks | missed minus caught |
|---|---|---|---|
| replicas | 0.039 | 0.003 | -0.036 |
| cpu_utilization | 2.923 | 0.819 | -2.104 |
| request_rate | 2.906 | 0.296 | -2.610 |



### A_original, test (post-hoc)

Counts: {'true negatives': 465, 'false positives': 55, 'caught attacks': 115, 'missed attacks': 145}. False positives by scenario: {'normal_bursts': 51, 'attack_yoyo': 3, 'attack_heavy': 1}

|  | true negatives | false positives | FP minus TN |
|---|---|---|---|
| replicas | 0.058 | 0.004 | -0.054 |
| cpu_utilization | -0.909 | 2.036 | 2.946 |
| request_rate | -0.479 | 3.781 | 4.261 |


Attack rows (missed vs caught):

|  | caught attacks | missed attacks | missed minus caught |
|---|---|---|---|
| replicas | -0.209 | -0.554 | -0.344 |
| cpu_utilization | 3.186 | 1.798 | -1.388 |
| request_rate | 3.678 | 0.565 | -3.113 |



### A_original, holdout (post-hoc)

Counts: {'true negatives': 976, 'false positives': 113, 'caught attacks': 182, 'missed attacks': 34}. False positives by scenario: {'normal_sale': 106, 'attack_scrape': 7}

|  | true negatives | false positives | FP minus TN |
|---|---|---|---|
| replicas | 0.059 | 0.149 | 0.090 |
| cpu_utilization | -0.552 | 1.674 | 2.226 |
| request_rate | 0.321 | 3.942 | 3.621 |


Attack rows (missed vs caught):

|  | caught attacks | missed attacks | missed minus caught |
|---|---|---|---|
| replicas | -0.266 | -0.048 | 0.218 |
| cpu_utilization | 3.246 | 0.503 | -2.743 |
| request_rate | 3.642 | 0.126 | -3.515 |



### B_extended, validation

Counts: {'true negatives': 1161, 'false positives': 349, 'caught attacks': 483, 'missed attacks': 45}. False positives by scenario: {'normal_batch': 328, 'attack_creep': 12, 'normal_wave': 5, 'attack_flood': 4}

|  | true negatives | false positives | FP minus TN |
|---|---|---|---|
| replicas | 0.152 | 0.106 | -0.046 |
| cpu_utilization | -0.116 | 1.040 | 1.156 |
| request_rate | -0.189 | 0.184 | 0.374 |
| cpu_per_request | 0.045 | 1.501 | 1.455 |
| latency_p95_s | -0.076 | 1.937 | 2.013 |
| replica_changes_5m | 0.040 | 0.034 | -0.006 |
| cpu_std_5m | 0.949 | 1.070 | 0.120 |


Attack rows (missed vs caught):

|  | caught attacks | missed attacks | missed minus caught |
|---|---|---|---|
| replicas | -0.012 | -0.034 | -0.022 |
| cpu_utilization | 0.930 | 0.335 | -0.595 |
| request_rate | 1.207 | 0.508 | -0.699 |
| cpu_per_request | 1.402 | 0.905 | -0.497 |
| latency_p95_s | 1.524 | 0.566 | -0.958 |
| replica_changes_5m | 0.054 | 0.177 | 0.122 |
| cpu_std_5m | 1.012 | 0.546 | -0.466 |



### B_extended, test (post-hoc)

Counts: {'true negatives': 508, 'false positives': 12, 'caught attacks': 191, 'missed attacks': 69}. False positives by scenario: {'attack_heavy': 4, 'attack_yoyo': 4, 'normal_bursts': 4}

|  | true negatives | false positives | FP minus TN |
|---|---|---|---|
| replicas | 0.032 | 2.017 | 1.985 |
| cpu_utilization | -0.146 | 0.709 | 0.855 |
| request_rate | 0.051 | 1.144 | 1.093 |
| cpu_per_request | -0.225 | 0.815 | 1.040 |
| latency_p95_s | -0.266 | 0.486 | 0.752 |
| replica_changes_5m | -0.074 | -0.156 | -0.082 |
| cpu_std_5m | 0.606 | 0.341 | -0.265 |


Attack rows (missed vs caught):

|  | caught attacks | missed attacks | missed minus caught |
|---|---|---|---|
| replicas | -0.166 | -0.237 | -0.071 |
| cpu_utilization | 1.420 | -0.187 | -1.607 |
| request_rate | 1.198 | -0.240 | -1.439 |
| cpu_per_request | 0.885 | -0.049 | -0.935 |
| latency_p95_s | 1.307 | -0.071 | -1.378 |
| replica_changes_5m | 0.070 | 0.185 | 0.115 |
| cpu_std_5m | 0.835 | 1.259 | 0.424 |



### B_extended, holdout (post-hoc)

Counts: {'true negatives': 1069, 'false positives': 20, 'caught attacks': 181, 'missed attacks': 35}. False positives by scenario: {'normal_sale': 11, 'attack_scrape': 9}

|  | true negatives | false positives | FP minus TN |
|---|---|---|---|
| replicas | 0.006 | 1.810 | 1.804 |
| cpu_utilization | 0.130 | 0.879 | 0.749 |
| request_rate | 0.372 | 1.280 | 0.908 |
| cpu_per_request | -0.188 | 0.685 | 0.873 |
| latency_p95_s | -0.193 | 0.412 | 0.605 |
| replica_changes_5m | -0.045 | -0.057 | -0.013 |
| cpu_std_5m | 0.505 | 0.358 | -0.146 |


Attack rows (missed vs caught):

|  | caught attacks | missed attacks | missed minus caught |
|---|---|---|---|
| replicas | -0.145 | -0.053 | 0.092 |
| cpu_utilization | 1.308 | 0.256 | -1.052 |
| request_rate | 1.485 | 0.012 | -1.472 |
| cpu_per_request | 1.295 | 0.409 | -0.886 |
| latency_p95_s | 1.240 | 0.397 | -0.844 |
| replica_changes_5m | -0.011 | 0.006 | 0.017 |
| cpu_std_5m | 0.682 | 0.412 | -0.270 |



## Part 2: leave-one-normal-scenario-out (each candidate at its best contamination)

| candidate | contamination | f1 | recall | worst_recall | fpr | fpr_unseen | worst_fpr_unseen | n_features |
|---|---|---|---|---|---|---|---|---|
| A_original (3) | 0.010 | 0.936 | 0.902 | 0.851 | 0.017 | 0.014 | 0.019 | 3 |
| A + cpu_per_request | 0.020 | 0.931 | 0.915 | 0.891 | 0.032 | 0.023 | 0.026 | 4 |
| A + replica_changes_5m | 0.030 | 0.930 | 0.945 | 0.941 | 0.057 | 0.072 | 0.140 | 4 |
| A + cpu_std_5m | 0.020 | 0.904 | 0.883 | 0.855 | 0.042 | 0.025 | 0.029 | 4 |
| A + latency_p95_s | 0.020 | 0.899 | 0.951 | 0.945 | 0.094 | 0.123 | 0.449 | 4 |
| B - replicas | 0.030 | 0.898 | 0.954 | 0.947 | 0.098 | 0.133 | 0.488 | 6 |
| B - cpu_per_request | 0.030 | 0.895 | 0.952 | 0.949 | 0.101 | 0.135 | 0.476 | 6 |
| B - replica_changes_5m | 0.030 | 0.892 | 0.953 | 0.947 | 0.106 | 0.139 | 0.492 | 6 |
| B - latency_p95_s | 0.030 | 0.891 | 0.947 | 0.942 | 0.103 | 0.132 | 0.451 | 6 |
| B_extended (7) | 0.050 | 0.886 | 0.955 | 0.950 | 0.117 | 0.147 | 0.505 | 7 |
| B - cpu_std_5m | 0.050 | 0.884 | 0.954 | 0.940 | 0.120 | 0.152 | 0.503 | 6 |
| B - cpu_utilization | 0.050 | 0.883 | 0.951 | 0.936 | 0.120 | 0.150 | 0.512 | 6 |
| B - request_rate | 0.050 | 0.871 | 0.925 | 0.900 | 0.116 | 0.147 | 0.511 | 6 |
| B - request_rate - cpu_utilization | 0.050 | 0.827 | 0.849 | 0.798 | 0.116 | 0.147 | 0.513 | 5 |


Selection rule (from the practice notebook): lowest mean FPR with mean recall >= 0.852 (A's recall minus 5 points). Eligible, best first:

| candidate | contamination | f1 | recall | fpr | fpr_unseen | worst_fpr_unseen |
|---|---|---|---|---|---|---|
| A_original (3) | 0.010 | 0.936 | 0.902 | 0.017 | 0.014 | 0.019 |
| A + cpu_per_request | 0.020 | 0.931 | 0.915 | 0.032 | 0.023 | 0.026 |
| A + cpu_std_5m | 0.020 | 0.904 | 0.883 | 0.042 | 0.025 | 0.029 |
| A + replica_changes_5m | 0.030 | 0.930 | 0.945 | 0.057 | 0.072 | 0.140 |
| A + latency_p95_s | 0.020 | 0.899 | 0.951 | 0.094 | 0.123 | 0.449 |
| B - replicas | 0.030 | 0.898 | 0.954 | 0.098 | 0.133 | 0.488 |
| B - cpu_per_request | 0.030 | 0.895 | 0.952 | 0.101 | 0.135 | 0.476 |
| B - latency_p95_s | 0.030 | 0.891 | 0.947 | 0.103 | 0.132 | 0.451 |
