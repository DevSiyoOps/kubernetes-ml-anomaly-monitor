# Test results (steps 6-7, evaluated once)

Settings fixed on validation (2026-11-24 22:31): features A_original (replicas, cpu_utilization, request_rate), contamination 0.01, One-Class SVM nu 0.01 gamma 0.03, CPU threshold 86.8%, z-score window 40 rows, k=1.5, grace 60 s.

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
| Isolation Forest | 0.711 | 0.525 | 0.602 | 0.105 | 0.799 | 0.751 | 8.8/12 | 34 |
| One-Class SVM | 0.800 | 0.738 | 0.768 | 0.092 | 0.828 | 0.839 | 12.0/12 | 25 |
| CPU threshold | 1.000 | 0.712 | 0.831 | 0.000 | 0.885 | 0.881 | 12.0/12 | 26 |
| rolling z-score | 0.669 | 0.381 | 0.485 | 0.094 | 0.699 | 0.589 | 11.0/12 | 27 |


Isolation Forest: mean of 5 seeds (std: precision ±0.032, recall ±0.097, f1 ±0.073, fpr ±0.002).

Confusion matrices, ROC and precision-recall curves (Isolation Forest seed 0): `test_confusion_matrix.png`, `test_roc_curve.png`, `test_pr_curve.png`.


## Per workload (each test run)

FPR on a normal run = share of its rows flagged by mistake. Recall and episodes only apply to attack runs.

| run | detector | FPR | recall | episodes found | mean latency s |
|---|---|---|---|---|---|
| attack_heavy_full | Isolation Forest | 0.020 | 0.225 | 1.2/2 | 32 |
| attack_heavy_full | One-Class SVM | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_heavy_full | CPU threshold | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_heavy_full | z-score | 0.020 | 0.458 | 1.0/2 | 15 |
| attack_heavy_r2 | Isolation Forest | 0.000 | 0.217 | 1.0/2 | 78 |
| attack_heavy_r2 | One-Class SVM | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_heavy_r2 | CPU threshold | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_heavy_r2 | z-score | 0.020 | 0.542 | 2.0/2 | 38 |
| attack_heavy_r3 | Isolation Forest | 0.000 | 0.217 | 1.0/2 | 90 |
| attack_heavy_r3 | One-Class SVM | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_heavy_r3 | CPU threshold | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_heavy_r3 | z-score | 0.000 | 0.500 | 2.0/2 | 38 |
| attack_heavy_r4 | Isolation Forest | 0.000 | 0.375 | 1.6/2 | 38 |
| attack_heavy_r4 | One-Class SVM | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_heavy_r4 | CPU threshold | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_heavy_r4 | z-score | 0.020 | 0.500 | 2.0/2 | 38 |
| attack_yoyo_full | Isolation Forest | 0.083 | 0.678 | 1.0/1 | 15 |
| attack_yoyo_full | One-Class SVM | 0.000 | 0.683 | 1.0/1 | 15 |
| attack_yoyo_full | CPU threshold | 0.000 | 0.610 | 1.0/1 | 15 |
| attack_yoyo_full | z-score | 0.042 | 0.317 | 1.0/1 | 15 |
| attack_yoyo_r2 | Isolation Forest | 0.000 | 0.683 | 1.0/1 | 15 |
| attack_yoyo_r2 | One-Class SVM | 0.000 | 0.683 | 1.0/1 | 15 |
| attack_yoyo_r2 | CPU threshold | 0.000 | 0.683 | 1.0/1 | 15 |
| attack_yoyo_r2 | z-score | 0.042 | 0.293 | 1.0/1 | 15 |
| attack_yoyo_r3 | Isolation Forest | 0.025 | 0.683 | 1.0/1 | 15 |
| attack_yoyo_r3 | One-Class SVM | 0.000 | 0.683 | 1.0/1 | 15 |
| attack_yoyo_r3 | CPU threshold | 0.000 | 0.610 | 1.0/1 | 30 |
| attack_yoyo_r3 | z-score | 0.083 | 0.317 | 1.0/1 | 15 |
| attack_yoyo_r4 | Isolation Forest | 0.000 | 0.683 | 1.0/1 | 15 |
| attack_yoyo_r4 | One-Class SVM | 0.000 | 0.683 | 1.0/1 | 15 |
| attack_yoyo_r4 | CPU threshold | 0.000 | 0.659 | 1.0/1 | 15 |
| attack_yoyo_r4 | z-score | 0.042 | 0.317 | 1.0/1 | 15 |
| normal_bursts_full | Isolation Forest | 0.246 | n/a | - | n/a |
| normal_bursts_full | One-Class SVM | 0.211 | n/a | - | n/a |
| normal_bursts_full | CPU threshold | 0.000 | n/a | - | n/a |
| normal_bursts_full | z-score | 0.175 | n/a | - | n/a |
| normal_bursts_r2 | Isolation Forest | 0.211 | n/a | - | n/a |
| normal_bursts_r2 | One-Class SVM | 0.211 | n/a | - | n/a |
| normal_bursts_r2 | CPU threshold | 0.000 | n/a | - | n/a |
| normal_bursts_r2 | z-score | 0.175 | n/a | - | n/a |
| normal_bursts_r3 | Isolation Forest | 0.225 | n/a | - | n/a |
| normal_bursts_r3 | One-Class SVM | 0.211 | n/a | - | n/a |
| normal_bursts_r3 | CPU threshold | 0.000 | n/a | - | n/a |
| normal_bursts_r3 | z-score | 0.193 | n/a | - | n/a |
| normal_bursts_r4 | Isolation Forest | 0.211 | n/a | - | n/a |
| normal_bursts_r4 | One-Class SVM | 0.211 | n/a | - | n/a |
| normal_bursts_r4 | CPU threshold | 0.000 | n/a | - | n/a |
| normal_bursts_r4 | z-score | 0.175 | n/a | - | n/a |


## Per attack type (normal test rows + that attack's rows)

| detector | precision | recall | F1 | FPR | ROC AUC | avg precision | episodes found | mean latency s |
|---|---|---|---|---|---|---|---|---|
| Isolation Forest, heavy only | 0.256 | 0.258 | 0.252 | 0.105 | 0.833 | 0.378 | 4.8/8 | 49 |
| One-Class SVM, heavy only | 0.625 | 0.833 | 0.714 | 0.092 | 0.879 | 0.828 | 8.0/8 | 30 |
| CPU threshold, heavy only | 1.000 | 0.833 | 0.909 | 0.000 | 0.943 | 0.911 | 8.0/8 | 30 |
| z-score, heavy only | 0.495 | 0.500 | 0.497 | 0.094 | 0.854 | 0.539 | 7.0/8 | 34 |
| Isolation Forest, yoyo only | 0.673 | 0.682 | 0.677 | 0.105 | 0.778 | 0.753 | 4.0/4 | 15 |
| One-Class SVM, yoyo only | 0.700 | 0.683 | 0.691 | 0.092 | 0.798 | 0.778 | 4.0/4 | 15 |
| CPU threshold, yoyo only | 1.000 | 0.640 | 0.781 | 0.000 | 0.852 | 0.808 | 4.0/4 | 19 |
| z-score, yoyo only | 0.510 | 0.311 | 0.386 | 0.094 | 0.608 | 0.402 | 4.0/4 | 15 |


The yo-yo episode is labelled as one window including its quiet halves, so its row recall understates detection; episode recall is the fairer figure. Episode counts are small.
