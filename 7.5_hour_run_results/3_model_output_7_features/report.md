# Validation report (steps 1-5)

Data: `2.5_hour_run_results/2_model_input/dataset.csv,7.5_hour_run_results/2_model_input/dataset.csv,new_scenarios_results/2_model_input/dataset.csv`, rows inside runs only, one row per 15 s. Normal rows in the 60 s after an attack are not scored.

## Split (by whole run)

| split | run | rows | attack rows |
|---|---|---|---|
| train | normal_ramp_full | 73 | 0 |
| train | normal_ramp_r2 | 73 | 0 |
| train | normal_ramp_r3 | 73 | 0 |
| train | normal_ramp_r4 | 73 | 0 |
| train | normal_steady_full | 61 | 0 |
| train | normal_steady_r2 | 61 | 0 |
| train | normal_steady_r3 | 61 | 0 |
| train | normal_steady_r4 | 61 | 0 |
| validation | attack_creep_full | 81 | 48 |
| validation | attack_creep_r2 | 81 | 48 |
| validation | attack_creep_r3 | 81 | 48 |
| validation | attack_creep_r4 | 81 | 48 |
| validation | attack_creep_r5 | 81 | 48 |
| validation | attack_creep_r6 | 81 | 48 |
| validation | attack_creep_r7 | 81 | 48 |
| validation | attack_creep_r8 | 81 | 48 |
| validation | attack_creep_r9 | 81 | 48 |
| validation | attack_flood_full | 81 | 24 |
| validation | attack_flood_r2 | 81 | 24 |
| validation | attack_flood_r3 | 81 | 24 |
| validation | attack_flood_r4 | 81 | 24 |
| validation | normal_batch_full | 81 | 0 |
| validation | normal_batch_r2 | 81 | 0 |
| validation | normal_batch_r3 | 81 | 0 |
| validation | normal_batch_r4 | 81 | 0 |
| validation | normal_batch_r5 | 81 | 0 |
| validation | normal_batch_r6 | 81 | 0 |
| validation | normal_batch_r7 | 81 | 0 |
| validation | normal_batch_r8 | 81 | 0 |
| validation | normal_batch_r9 | 81 | 0 |
| validation | normal_wave_full | 81 | 0 |
| validation | normal_wave_r2 | 81 | 0 |
| validation | normal_wave_r3 | 81 | 0 |
| validation | normal_wave_r4 | 81 | 0 |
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


Training uses only the normal rows of the train runs (536 rows). The scaler and the model are fitted on those rows only. The test runs are not used in this report.

## Contamination sweep (B_extended, validation, mean of 5 seeds)

With normal-only training, contamination is the share of normal training rows the model may call anomalous, so it sets the alarm threshold. It was chosen by the best mean F1 on validation (ties: lower false-positive rate).

| contamination | precision | recall | F1 | FPR | ROC AUC | avg precision | episodes found | mean latency s |
|---|---|---|---|---|---|---|---|---|
| 0.005 | 0.100 | 0.002 | 0.004 | 0.004 | 0.930 | 0.814 | 0.4/17 | 68 |
| 0.01 | 0.533 | 0.148 | 0.206 | 0.020 | 0.930 | 0.814 | 7.2/17 | 40 |
| 0.02 | 0.604 | 0.915 | 0.727 | 0.211 | 0.930 | 0.814 | 16.2/17 | 23 |
| 0.03 | 0.573 | 0.961 | 0.718 | 0.250 | 0.930 | 0.814 | 17.0/17 | 18 |
| 0.05 | 0.531 | 0.968 | 0.686 | 0.299 | 0.930 | 0.814 | 17.0/17 | 15 |
| 0.075 | 0.504 | 0.968 | 0.663 | 0.333 | 0.930 | 0.814 | 17.0/17 | 15 |
| 0.1 | 0.491 | 0.968 | 0.652 | 0.350 | 0.930 | 0.814 | 17.0/17 | 15 |
| 0.15 | 0.478 | 0.968 | 0.640 | 0.370 | 0.930 | 0.814 | 17.0/17 | 15 |
| 0.2 | 0.461 | 0.968 | 0.624 | 0.396 | 0.930 | 0.814 | 17.0/17 | 15 |


Chosen: **0.02**. Plot: `contamination_sweep.png`.

Confusion matrices, ROC and precision-recall curves on validation (Isolation Forest seed 0): `validation_confusion_matrix.png`, `validation_roc_curve.png`, `validation_pr_curve.png`.

## One-Class SVM sweep (B_extended, validation)

nu plays the same role as contamination: roughly the share of normal training rows left outside the learned boundary. gamma sets how tightly the boundary wraps the training rows. Both were chosen by the same rule; the table shows the best nu for each gamma (all rows in `ocsvm_sweep.csv`).

| gamma | nu | precision | recall | F1 | FPR | ROC AUC | avg precision | episodes found | mean latency s |
|---|---|---|---|---|---|---|---|---|---|
| 0.003 | 0.01 | 0.378 | 0.975 | 0.545 | 0.560 | 0.672 | 0.317 | 17.0/17 | 11 |
| 0.03 | 0.01 | 0.378 | 0.975 | 0.545 | 0.562 | 0.779 | 0.449 | 17.0/17 | 11 |
| 0.01 | 0.005 | 0.378 | 0.975 | 0.544 | 0.562 | 0.667 | 0.313 | 17.0/17 | 11 |
| 0.001 | 0.01 | 0.377 | 0.975 | 0.544 | 0.564 | 0.676 | 0.322 | 17.0/17 | 11 |
| 0.1 | 0.01 | 0.362 | 0.975 | 0.528 | 0.600 | 0.803 | 0.483 | 17.0/17 | 11 |
| scale | 0.01 | 0.345 | 0.975 | 0.510 | 0.646 | 0.803 | 0.483 | 17.0/17 | 11 |
| 0.3 | 0.01 | 0.322 | 0.975 | 0.484 | 0.718 | 0.771 | 0.443 | 17.0/17 | 11 |


Chosen: **nu 0.01, gamma 0.003**.

## Detectors on validation (each tuned on these runs)

The CPU threshold and z-score are simple rules, not ML models. They are here so the models have something to beat. The threshold, window and k were each tuned on validation by the same rule as the models (best F1, then lower false-positive rate).

| detector | precision | recall | F1 | FPR | ROC AUC | avg precision | episodes found | mean latency s |
|---|---|---|---|---|---|---|---|---|
| Isolation Forest (B_extended, c=0.02) | 0.604 | 0.915 | 0.727 | 0.211 | 0.930 | 0.814 | 16.2/17 | 23 |
| One-Class SVM (B_extended, nu=0.01, gamma=0.003) | 0.378 | 0.975 | 0.545 | 0.560 | 0.672 | 0.317 | 17.0/17 | 11 |
| CPU threshold (> 86.8%) | 0.986 | 0.824 | 0.898 | 0.004 | 0.961 | 0.940 | 17.0/17 | 82 |
| rolling z-score (window 40, k=1.5) | 0.707 | 0.892 | 0.789 | 0.129 | 0.908 | 0.698 | 17.0/17 | 26 |


## Per workload (each validation run)

FPR on a normal run = share of its rows flagged by mistake. Recall and episodes only apply to attack runs.

| run | detector | FPR | recall | episodes found | mean latency s |
|---|---|---|---|---|---|
| attack_creep_full | Isolation Forest | 0.034 | 0.958 | 1.0/1 | 30 |
| attack_creep_full | One-Class SVM | 0.517 | 0.979 | 1.0/1 | 15 |
| attack_creep_full | CPU threshold | 0.000 | 0.792 | 1.0/1 | 150 |
| attack_creep_full | z-score | 0.034 | 0.979 | 1.0/1 | 15 |
| attack_creep_r2 | Isolation Forest | 0.069 | 0.958 | 1.0/1 | 30 |
| attack_creep_r2 | One-Class SVM | 0.483 | 0.979 | 1.0/1 | 15 |
| attack_creep_r2 | CPU threshold | 0.000 | 0.792 | 1.0/1 | 150 |
| attack_creep_r2 | z-score | 0.034 | 0.979 | 1.0/1 | 15 |
| attack_creep_r3 | Isolation Forest | 0.069 | 0.958 | 1.0/1 | 30 |
| attack_creep_r3 | One-Class SVM | 0.517 | 0.979 | 1.0/1 | 15 |
| attack_creep_r3 | CPU threshold | 0.000 | 0.812 | 1.0/1 | 135 |
| attack_creep_r3 | z-score | 0.034 | 0.979 | 1.0/1 | 15 |
| attack_creep_r4 | Isolation Forest | 0.034 | 0.958 | 1.0/1 | 30 |
| attack_creep_r4 | One-Class SVM | 0.483 | 0.979 | 1.0/1 | 15 |
| attack_creep_r4 | CPU threshold | 0.000 | 0.812 | 1.0/1 | 135 |
| attack_creep_r4 | z-score | 0.034 | 0.979 | 1.0/1 | 15 |
| attack_creep_r5 | Isolation Forest | 0.034 | 0.958 | 1.0/1 | 30 |
| attack_creep_r5 | One-Class SVM | 0.483 | 0.979 | 1.0/1 | 15 |
| attack_creep_r5 | CPU threshold | 0.000 | 0.812 | 1.0/1 | 135 |
| attack_creep_r5 | z-score | 0.034 | 0.979 | 1.0/1 | 15 |
| attack_creep_r6 | Isolation Forest | 0.034 | 0.958 | 1.0/1 | 30 |
| attack_creep_r6 | One-Class SVM | 0.483 | 0.979 | 1.0/1 | 15 |
| attack_creep_r6 | CPU threshold | 0.000 | 0.812 | 1.0/1 | 135 |
| attack_creep_r6 | z-score | 0.034 | 0.979 | 1.0/1 | 15 |
| attack_creep_r7 | Isolation Forest | 0.034 | 0.958 | 1.0/1 | 30 |
| attack_creep_r7 | One-Class SVM | 0.517 | 0.979 | 1.0/1 | 15 |
| attack_creep_r7 | CPU threshold | 0.000 | 0.792 | 1.0/1 | 150 |
| attack_creep_r7 | z-score | 0.034 | 0.979 | 1.0/1 | 15 |
| attack_creep_r8 | Isolation Forest | 0.069 | 0.958 | 1.0/1 | 30 |
| attack_creep_r8 | One-Class SVM | 0.517 | 0.979 | 1.0/1 | 15 |
| attack_creep_r8 | CPU threshold | 0.000 | 0.812 | 1.0/1 | 135 |
| attack_creep_r8 | z-score | 0.069 | 0.979 | 1.0/1 | 15 |
| attack_creep_r9 | Isolation Forest | 0.034 | 0.958 | 1.0/1 | 30 |
| attack_creep_r9 | One-Class SVM | 0.448 | 0.979 | 1.0/1 | 15 |
| attack_creep_r9 | CPU threshold | 0.000 | 0.812 | 1.0/1 | 135 |
| attack_creep_r9 | z-score | 0.069 | 0.979 | 1.0/1 | 15 |
| attack_flood_full | Isolation Forest | 0.024 | 0.692 | 1.8/2 | 15 |
| attack_flood_full | One-Class SVM | 0.592 | 0.958 | 2.0/2 | 8 |
| attack_flood_full | CPU threshold | 0.000 | 0.917 | 2.0/2 | 15 |
| attack_flood_full | z-score | 0.020 | 0.500 | 2.0/2 | 38 |
| attack_flood_r2 | Isolation Forest | 0.020 | 0.742 | 1.8/2 | 15 |
| attack_flood_r2 | One-Class SVM | 0.592 | 0.958 | 2.0/2 | 8 |
| attack_flood_r2 | CPU threshold | 0.000 | 0.917 | 2.0/2 | 15 |
| attack_flood_r2 | z-score | 0.020 | 0.500 | 2.0/2 | 38 |
| attack_flood_r3 | Isolation Forest | 0.020 | 0.733 | 1.8/2 | 15 |
| attack_flood_r3 | One-Class SVM | 0.592 | 0.958 | 2.0/2 | 8 |
| attack_flood_r3 | CPU threshold | 0.000 | 0.875 | 2.0/2 | 22 |
| attack_flood_r3 | z-score | 0.020 | 0.500 | 2.0/2 | 38 |
| attack_flood_r4 | Isolation Forest | 0.020 | 0.708 | 1.8/2 | 15 |
| attack_flood_r4 | One-Class SVM | 0.592 | 0.958 | 2.0/2 | 8 |
| attack_flood_r4 | CPU threshold | 0.000 | 0.917 | 2.0/2 | 15 |
| attack_flood_r4 | z-score | 0.020 | 0.500 | 2.0/2 | 38 |
| normal_batch_full | Isolation Forest | 0.400 | n/a | - | n/a |
| normal_batch_full | One-Class SVM | 0.790 | n/a | - | n/a |
| normal_batch_full | CPU threshold | 0.000 | n/a | - | n/a |
| normal_batch_full | z-score | 0.148 | n/a | - | n/a |
| normal_batch_r2 | Isolation Forest | 0.410 | n/a | - | n/a |
| normal_batch_r2 | One-Class SVM | 0.790 | n/a | - | n/a |
| normal_batch_r2 | CPU threshold | 0.012 | n/a | - | n/a |
| normal_batch_r2 | z-score | 0.160 | n/a | - | n/a |
| normal_batch_r3 | Isolation Forest | 0.427 | n/a | - | n/a |
| normal_batch_r3 | One-Class SVM | 0.827 | n/a | - | n/a |
| normal_batch_r3 | CPU threshold | 0.012 | n/a | - | n/a |
| normal_batch_r3 | z-score | 0.160 | n/a | - | n/a |
| normal_batch_r4 | Isolation Forest | 0.405 | n/a | - | n/a |
| normal_batch_r4 | One-Class SVM | 0.790 | n/a | - | n/a |
| normal_batch_r4 | CPU threshold | 0.012 | n/a | - | n/a |
| normal_batch_r4 | z-score | 0.136 | n/a | - | n/a |
| normal_batch_r5 | Isolation Forest | 0.415 | n/a | - | n/a |
| normal_batch_r5 | One-Class SVM | 0.790 | n/a | - | n/a |
| normal_batch_r5 | CPU threshold | 0.000 | n/a | - | n/a |
| normal_batch_r5 | z-score | 0.123 | n/a | - | n/a |
| normal_batch_r6 | Isolation Forest | 0.425 | n/a | - | n/a |
| normal_batch_r6 | One-Class SVM | 0.790 | n/a | - | n/a |
| normal_batch_r6 | CPU threshold | 0.012 | n/a | - | n/a |
| normal_batch_r6 | z-score | 0.136 | n/a | - | n/a |
| normal_batch_r7 | Isolation Forest | 0.398 | n/a | - | n/a |
| normal_batch_r7 | One-Class SVM | 0.790 | n/a | - | n/a |
| normal_batch_r7 | CPU threshold | 0.012 | n/a | - | n/a |
| normal_batch_r7 | z-score | 0.148 | n/a | - | n/a |
| normal_batch_r8 | Isolation Forest | 0.400 | n/a | - | n/a |
| normal_batch_r8 | One-Class SVM | 0.790 | n/a | - | n/a |
| normal_batch_r8 | CPU threshold | 0.000 | n/a | - | n/a |
| normal_batch_r8 | z-score | 0.160 | n/a | - | n/a |
| normal_batch_r9 | Isolation Forest | 0.395 | n/a | - | n/a |
| normal_batch_r9 | One-Class SVM | 0.790 | n/a | - | n/a |
| normal_batch_r9 | CPU threshold | 0.012 | n/a | - | n/a |
| normal_batch_r9 | z-score | 0.123 | n/a | - | n/a |
| normal_wave_full | Isolation Forest | 0.025 | n/a | - | n/a |
| normal_wave_full | One-Class SVM | 0.049 | n/a | - | n/a |
| normal_wave_full | CPU threshold | 0.000 | n/a | - | n/a |
| normal_wave_full | z-score | 0.222 | n/a | - | n/a |
| normal_wave_r2 | Isolation Forest | 0.012 | n/a | - | n/a |
| normal_wave_r2 | One-Class SVM | 0.086 | n/a | - | n/a |
| normal_wave_r2 | CPU threshold | 0.000 | n/a | - | n/a |
| normal_wave_r2 | z-score | 0.247 | n/a | - | n/a |
| normal_wave_r3 | Isolation Forest | 0.012 | n/a | - | n/a |
| normal_wave_r3 | One-Class SVM | 0.074 | n/a | - | n/a |
| normal_wave_r3 | CPU threshold | 0.000 | n/a | - | n/a |
| normal_wave_r3 | z-score | 0.222 | n/a | - | n/a |
| normal_wave_r4 | Isolation Forest | 0.015 | n/a | - | n/a |
| normal_wave_r4 | One-Class SVM | 0.062 | n/a | - | n/a |
| normal_wave_r4 | CPU threshold | 0.000 | n/a | - | n/a |
| normal_wave_r4 | z-score | 0.235 | n/a | - | n/a |


## Feature ablation (validation, each set with its own best contamination)

| set | c | precision | recall | F1 | FPR | ROC AUC | avg precision | episodes found | mean latency s |
|---|---|---|---|---|---|---|---|---|---|
| A_original | 0.01 | 0.972 | 0.937 | 0.954 | 0.009 | 0.964 | 0.958 | 17.0/17 | 25 |
| B_extended | 0.02 | 0.604 | 0.915 | 0.727 | 0.211 | 0.930 | 0.814 | 16.2/17 | 23 |
| C_plus_desired | 0.03 | 0.566 | 0.928 | 0.703 | 0.248 | 0.902 | 0.754 | 16.6/17 | 20 |
| D_plus_network | 0.02 | 0.909 | 0.857 | 0.881 | 0.030 | 0.950 | 0.831 | 15.4/17 | 29 |


Sets: **A_original** = replicas, cpu_utilization, request_rate; **B_extended** = replicas, cpu_utilization, request_rate, cpu_per_request, latency_p95_s, replica_changes_5m, cpu_std_5m; **C_plus_desired** = replicas, cpu_utilization, request_rate, cpu_per_request, latency_p95_s, replica_changes_5m, cpu_std_5m, desired_replicas; **D_plus_network** = replicas, cpu_utilization, request_rate, cpu_per_request, latency_p95_s, replica_changes_5m, cpu_std_5m, net_rx_kbps, net_tx_kbps, memory_mb.


`desired_replicas` (set C) is the HPA's own reaction to CPU, so it repeats a signal the model already has and changes whenever the HPA settings change. Compare C with B: if C is not clearly better, leaving it out costs nothing and keeps the model independent of the HPA configuration.


Next: when these choices are final, run `python3 evaluate.py --final` once.
