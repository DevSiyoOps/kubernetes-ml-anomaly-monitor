# Test results (steps 6-7, evaluated once)

Settings fixed on validation (2026-11-24 22:31): features B_extended (replicas, cpu_utilization, request_rate, cpu_per_request, latency_p95_s, replica_changes_5m, cpu_std_5m), contamination 0.02, One-Class SVM nu 0.01 gamma 0.003, CPU threshold 86.8%, z-score window 40 rows, k=1.5, grace 60 s.

Both models refitted on 1589 normal rows: normal_batch_full, normal_batch_r2, normal_batch_r3, normal_batch_r4, normal_batch_r5, normal_batch_r6, normal_batch_r7, normal_batch_r8, normal_batch_r9, normal_ramp_full, normal_ramp_r2, normal_ramp_r3, normal_ramp_r4, normal_steady_full, normal_steady_r2, normal_steady_r3, normal_steady_r4, normal_wave_full, normal_wave_r2, normal_wave_r3, normal_wave_r4.

## Test split

| split | run | rows | attack rows |
|---|---|---|---|
| test | attack_heavy_full | 81 | 24 |
| test | attack_heavy_r2 | 81 | 24 |
| test | attack_heavy_r3 | 81 | 24 |
| test | attack_heavy_r4 | 81 | 24 |
| test | attack_yoyo_full | 69 | 41 |
| test | attack_yoyo_r2 | 69 | 41 |
| test | attack_yoyo_r3 | 69 | 41 |
| test | attack_yoyo_r4 | 69 | 41 |
| test | normal_bursts_full | 57 | 0 |
| test | normal_bursts_r2 | 57 | 0 |
| test | normal_bursts_r3 | 57 | 0 |
| test | normal_bursts_r4 | 57 | 0 |


## All test runs

| detector | precision | recall | F1 | FPR | ROC AUC | avg precision | episodes found | mean latency s |
|---|---|---|---|---|---|---|---|---|
| Isolation Forest | 0.943 | 0.700 | 0.801 | 0.021 | 0.900 | 0.867 | 12.0/12 | 26 |
| One-Class SVM | 0.529 | 0.915 | 0.670 | 0.408 | 0.892 | 0.857 | 12.0/12 | 28 |
| CPU threshold | 1.000 | 0.712 | 0.831 | 0.000 | 0.885 | 0.881 | 12.0/12 | 26 |
| rolling z-score | 0.669 | 0.381 | 0.485 | 0.094 | 0.699 | 0.589 | 11.0/12 | 27 |


Isolation Forest: mean of 5 seeds (std: precision ±0.004, recall ±0.074, f1 ±0.052, fpr ±0.002).

Confusion matrices, ROC and precision-recall curves (Isolation Forest seed 0): `test_confusion_matrix.png`, `test_roc_curve.png`, `test_pr_curve.png`.


## Per workload (each test run)

FPR on a normal run = share of its rows flagged by mistake. Recall and episodes only apply to attack runs.

| run | detector | FPR | recall | episodes found | mean latency s |
|---|---|---|---|---|---|
| attack_heavy_full | Isolation Forest | 0.020 | 0.817 | 2.0/2 | 33 |
| attack_heavy_full | One-Class SVM | 0.592 | 0.792 | 2.0/2 | 38 |
| attack_heavy_full | CPU threshold | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_heavy_full | z-score | 0.020 | 0.458 | 1.0/2 | 15 |
| attack_heavy_r2 | Isolation Forest | 0.020 | 0.808 | 2.0/2 | 34 |
| attack_heavy_r2 | One-Class SVM | 0.592 | 0.833 | 2.0/2 | 30 |
| attack_heavy_r2 | CPU threshold | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_heavy_r2 | z-score | 0.020 | 0.542 | 2.0/2 | 38 |
| attack_heavy_r3 | Isolation Forest | 0.016 | 0.808 | 2.0/2 | 34 |
| attack_heavy_r3 | One-Class SVM | 0.592 | 0.833 | 2.0/2 | 30 |
| attack_heavy_r3 | CPU threshold | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_heavy_r3 | z-score | 0.000 | 0.500 | 2.0/2 | 38 |
| attack_heavy_r4 | Isolation Forest | 0.020 | 0.850 | 2.0/2 | 27 |
| attack_heavy_r4 | One-Class SVM | 0.592 | 0.792 | 2.0/2 | 38 |
| attack_heavy_r4 | CPU threshold | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_heavy_r4 | z-score | 0.020 | 0.500 | 2.0/2 | 38 |
| attack_yoyo_full | Isolation Forest | 0.042 | 0.629 | 1.0/1 | 15 |
| attack_yoyo_full | One-Class SVM | 0.500 | 0.976 | 1.0/1 | 15 |
| attack_yoyo_full | CPU threshold | 0.000 | 0.610 | 1.0/1 | 15 |
| attack_yoyo_full | z-score | 0.042 | 0.317 | 1.0/1 | 15 |
| attack_yoyo_r2 | Isolation Forest | 0.025 | 0.639 | 1.0/1 | 15 |
| attack_yoyo_r2 | One-Class SVM | 0.500 | 0.976 | 1.0/1 | 15 |
| attack_yoyo_r2 | CPU threshold | 0.000 | 0.683 | 1.0/1 | 15 |
| attack_yoyo_r2 | z-score | 0.042 | 0.293 | 1.0/1 | 15 |
| attack_yoyo_r3 | Isolation Forest | 0.042 | 0.624 | 1.0/1 | 15 |
| attack_yoyo_r3 | One-Class SVM | 0.500 | 0.976 | 1.0/1 | 15 |
| attack_yoyo_r3 | CPU threshold | 0.000 | 0.610 | 1.0/1 | 30 |
| attack_yoyo_r3 | z-score | 0.083 | 0.317 | 1.0/1 | 15 |
| attack_yoyo_r4 | Isolation Forest | 0.033 | 0.624 | 1.0/1 | 15 |
| attack_yoyo_r4 | One-Class SVM | 0.500 | 0.976 | 1.0/1 | 15 |
| attack_yoyo_r4 | CPU threshold | 0.000 | 0.659 | 1.0/1 | 15 |
| attack_yoyo_r4 | z-score | 0.042 | 0.317 | 1.0/1 | 15 |
| normal_bursts_full | Isolation Forest | 0.018 | n/a | - | n/a |
| normal_bursts_full | One-Class SVM | 0.211 | n/a | - | n/a |
| normal_bursts_full | CPU threshold | 0.000 | n/a | - | n/a |
| normal_bursts_full | z-score | 0.175 | n/a | - | n/a |
| normal_bursts_r2 | Isolation Forest | 0.018 | n/a | - | n/a |
| normal_bursts_r2 | One-Class SVM | 0.211 | n/a | - | n/a |
| normal_bursts_r2 | CPU threshold | 0.000 | n/a | - | n/a |
| normal_bursts_r2 | z-score | 0.175 | n/a | - | n/a |
| normal_bursts_r3 | Isolation Forest | 0.018 | n/a | - | n/a |
| normal_bursts_r3 | One-Class SVM | 0.211 | n/a | - | n/a |
| normal_bursts_r3 | CPU threshold | 0.000 | n/a | - | n/a |
| normal_bursts_r3 | z-score | 0.193 | n/a | - | n/a |
| normal_bursts_r4 | Isolation Forest | 0.014 | n/a | - | n/a |
| normal_bursts_r4 | One-Class SVM | 0.211 | n/a | - | n/a |
| normal_bursts_r4 | CPU threshold | 0.000 | n/a | - | n/a |
| normal_bursts_r4 | z-score | 0.175 | n/a | - | n/a |


## Per attack type (normal test rows + that attack's rows)

| detector | precision | recall | F1 | FPR | ROC AUC | avg precision | episodes found | mean latency s |
|---|---|---|---|---|---|---|---|---|
| Isolation Forest, heavy only | 0.878 | 0.821 | 0.848 | 0.021 | 0.945 | 0.851 | 8.0/8 | 32 |
| One-Class SVM, heavy only | 0.269 | 0.812 | 0.404 | 0.408 | 0.768 | 0.338 | 8.0/8 | 34 |
| CPU threshold, heavy only | 1.000 | 0.833 | 0.909 | 0.000 | 0.943 | 0.911 | 8.0/8 | 30 |
| z-score, heavy only | 0.495 | 0.500 | 0.497 | 0.094 | 0.854 | 0.539 | 7.0/8 | 34 |
| Isolation Forest, yoyo only | 0.902 | 0.629 | 0.736 | 0.021 | 0.873 | 0.786 | 4.0/4 | 15 |
| One-Class SVM, yoyo only | 0.430 | 0.976 | 0.597 | 0.408 | 0.965 | 0.943 | 4.0/4 | 15 |
| CPU threshold, yoyo only | 1.000 | 0.640 | 0.781 | 0.000 | 0.852 | 0.808 | 4.0/4 | 19 |
| z-score, yoyo only | 0.510 | 0.311 | 0.386 | 0.094 | 0.608 | 0.402 | 4.0/4 | 15 |


The yo-yo episode is labelled as one window including its quiet halves, so its row recall understates detection; episode recall is the fairer figure. Episode counts are small.
