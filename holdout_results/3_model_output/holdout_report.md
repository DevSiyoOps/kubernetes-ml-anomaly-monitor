# Second holdout (scored once, frozen detectors)

Scored 2026-11-25 09:00:54 on 17 runs, 1377 rows. Plan: `HOLDOUT_PLAN.md`.

Models fitted on 1589 normal rows, exactly as `evaluate.py --final`.


## All holdout runs

| detector | precision | recall | F1 | FPR | ROC AUC | avg precision | episodes found | mean latency s |
|---|---|---|---|---|---|---|---|---|
| Isolation Forest A_original (main) | 0.442 | 0.842 | 0.575 | 0.222 | 0.909 | 0.814 | 18.0/18 | 28 |
| One-Class SVM A_original (main) | 0.405 | 0.833 | 0.545 | 0.242 | 0.703 | 0.251 | 18.0/18 | 30 |
| CPU threshold (> 86.8%) | 1.000 | 0.829 | 0.906 | 0.000 | 0.922 | 0.887 | 18.0/18 | 31 |
| z-score (window 40, k=1.5) | 0.473 | 0.519 | 0.494 | 0.115 | 0.832 | 0.506 | 18.0/18 | 38 |
| Isolation Forest B_extended | 0.906 | 0.833 | 0.868 | 0.017 | 0.933 | 0.881 | 18.0/18 | 30 |
| One-Class SVM B_extended | 0.249 | 0.806 | 0.380 | 0.482 | 0.757 | 0.510 | 18.0/18 | 35 |


## Per scenario (mean over runs)

|                                                         |   fpr |   recall |      f1 |   episode_recall |   latency_mean_s |
|:--------------------------------------------------------|------:|---------:|--------:|-----------------:|-----------------:|
| ('attack_scrape', 'CPU threshold (> 86.8%)')            | 0     |    0.829 |   0.906 |                1 |           30.833 |
| ('attack_scrape', 'Isolation Forest A_original (main)') | 0.011 |    0.842 |   0.903 |                1 |           28.5   |
| ('attack_scrape', 'Isolation Forest B_extended')        | 0.021 |    0.833 |   0.888 |                1 |           30     |
| ('attack_scrape', 'One-Class SVM A_original (main)')    | 0     |    0.833 |   0.909 |                1 |           30     |
| ('attack_scrape', 'One-Class SVM B_extended')           | 0.592 |    0.806 |   0.534 |                1 |           35     |
| ('attack_scrape', 'z-score (window 40, k=1.5)')         | 0.025 |    0.519 |   0.661 |                1 |           37.5   |
| ('normal_sale', 'CPU threshold (> 86.8%)')              | 0     |  nan     | nan     |              nan |          nan     |
| ('normal_sale', 'Isolation Forest A_original (main)')   | 0.366 |  nan     | nan     |              nan |          nan     |
| ('normal_sale', 'Isolation Forest B_extended')          | 0.015 |  nan     | nan     |              nan |          nan     |
| ('normal_sale', 'One-Class SVM A_original (main)')      | 0.407 |  nan     | nan     |              nan |          nan     |
| ('normal_sale', 'One-Class SVM B_extended')             | 0.407 |  nan     | nan     |              nan |          nan     |
| ('normal_sale', 'z-score (window 40, k=1.5)')           | 0.176 |  nan     | nan     |              nan |          nan     |


## Per run

| run | detector | FPR | recall | episodes found | mean latency s |
|---|---|---|---|---|---|
| attack_scrape_full | Isolation Forest A_original (main) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_full | One-Class SVM A_original (main) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_full | CPU threshold (> 86.8%) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_full | z-score (window 40, k=1.5) | 0.020 | 0.542 | 2.0/2 | 38 |
| attack_scrape_r2 | Isolation Forest A_original (main) | 0.004 | 0.875 | 2.0/2 | 22 |
| attack_scrape_r2 | One-Class SVM A_original (main) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r2 | CPU threshold (> 86.8%) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r2 | z-score (window 40, k=1.5) | 0.020 | 0.500 | 2.0/2 | 38 |
| attack_scrape_r3 | Isolation Forest A_original (main) | 0.016 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r3 | One-Class SVM A_original (main) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r3 | CPU threshold (> 86.8%) | 0.000 | 0.792 | 2.0/2 | 38 |
| attack_scrape_r3 | z-score (window 40, k=1.5) | 0.020 | 0.500 | 2.0/2 | 38 |
| attack_scrape_r4 | Isolation Forest A_original (main) | 0.012 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r4 | One-Class SVM A_original (main) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r4 | CPU threshold (> 86.8%) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r4 | z-score (window 40, k=1.5) | 0.020 | 0.542 | 2.0/2 | 38 |
| attack_scrape_r5 | Isolation Forest A_original (main) | 0.020 | 0.825 | 2.0/2 | 32 |
| attack_scrape_r5 | One-Class SVM A_original (main) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r5 | CPU threshold (> 86.8%) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r5 | z-score (window 40, k=1.5) | 0.020 | 0.542 | 2.0/2 | 38 |
| attack_scrape_r6 | Isolation Forest A_original (main) | 0.029 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r6 | One-Class SVM A_original (main) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r6 | CPU threshold (> 86.8%) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r6 | z-score (window 40, k=1.5) | 0.020 | 0.500 | 2.0/2 | 38 |
| attack_scrape_r7 | Isolation Forest A_original (main) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r7 | One-Class SVM A_original (main) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r7 | CPU threshold (> 86.8%) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r7 | z-score (window 40, k=1.5) | 0.020 | 0.500 | 2.0/2 | 38 |
| attack_scrape_r8 | Isolation Forest A_original (main) | 0.004 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r8 | One-Class SVM A_original (main) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r8 | CPU threshold (> 86.8%) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r8 | z-score (window 40, k=1.5) | 0.061 | 0.500 | 2.0/2 | 38 |
| attack_scrape_r9 | Isolation Forest A_original (main) | 0.012 | 0.875 | 2.0/2 | 22 |
| attack_scrape_r9 | One-Class SVM A_original (main) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r9 | CPU threshold (> 86.8%) | 0.000 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r9 | z-score (window 40, k=1.5) | 0.020 | 0.542 | 2.0/2 | 38 |
| normal_sale_full | Isolation Forest A_original (main) | 0.363 | n/a | - | n/a |
| normal_sale_full | One-Class SVM A_original (main) | 0.407 | n/a | - | n/a |
| normal_sale_full | CPU threshold (> 86.8%) | 0.000 | n/a | - | n/a |
| normal_sale_full | z-score (window 40, k=1.5) | 0.173 | n/a | - | n/a |
| normal_sale_r2 | Isolation Forest A_original (main) | 0.353 | n/a | - | n/a |
| normal_sale_r2 | One-Class SVM A_original (main) | 0.407 | n/a | - | n/a |
| normal_sale_r2 | CPU threshold (> 86.8%) | 0.000 | n/a | - | n/a |
| normal_sale_r2 | z-score (window 40, k=1.5) | 0.173 | n/a | - | n/a |
| normal_sale_r3 | Isolation Forest A_original (main) | 0.363 | n/a | - | n/a |
| normal_sale_r3 | One-Class SVM A_original (main) | 0.407 | n/a | - | n/a |
| normal_sale_r3 | CPU threshold (> 86.8%) | 0.000 | n/a | - | n/a |
| normal_sale_r3 | z-score (window 40, k=1.5) | 0.173 | n/a | - | n/a |
| normal_sale_r4 | Isolation Forest A_original (main) | 0.368 | n/a | - | n/a |
| normal_sale_r4 | One-Class SVM A_original (main) | 0.407 | n/a | - | n/a |
| normal_sale_r4 | CPU threshold (> 86.8%) | 0.000 | n/a | - | n/a |
| normal_sale_r4 | z-score (window 40, k=1.5) | 0.173 | n/a | - | n/a |
| normal_sale_r5 | Isolation Forest A_original (main) | 0.360 | n/a | - | n/a |
| normal_sale_r5 | One-Class SVM A_original (main) | 0.407 | n/a | - | n/a |
| normal_sale_r5 | CPU threshold (> 86.8%) | 0.000 | n/a | - | n/a |
| normal_sale_r5 | z-score (window 40, k=1.5) | 0.185 | n/a | - | n/a |
| normal_sale_r6 | Isolation Forest A_original (main) | 0.375 | n/a | - | n/a |
| normal_sale_r6 | One-Class SVM A_original (main) | 0.407 | n/a | - | n/a |
| normal_sale_r6 | CPU threshold (> 86.8%) | 0.000 | n/a | - | n/a |
| normal_sale_r6 | z-score (window 40, k=1.5) | 0.173 | n/a | - | n/a |
| normal_sale_r8 | Isolation Forest A_original (main) | 0.378 | n/a | - | n/a |
| normal_sale_r8 | One-Class SVM A_original (main) | 0.407 | n/a | - | n/a |
| normal_sale_r8 | CPU threshold (> 86.8%) | 0.000 | n/a | - | n/a |
| normal_sale_r8 | z-score (window 40, k=1.5) | 0.185 | n/a | - | n/a |
| normal_sale_r9 | Isolation Forest A_original (main) | 0.368 | n/a | - | n/a |
| normal_sale_r9 | One-Class SVM A_original (main) | 0.407 | n/a | - | n/a |
| normal_sale_r9 | CPU threshold (> 86.8%) | 0.000 | n/a | - | n/a |
| normal_sale_r9 | z-score (window 40, k=1.5) | 0.173 | n/a | - | n/a |
| attack_scrape_full | Isolation Forest B_extended | 0.020 | 0.825 | 2.0/2 | 32 |
| attack_scrape_full | One-Class SVM B_extended | 0.592 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r2 | Isolation Forest B_extended | 0.020 | 0.875 | 2.0/2 | 22 |
| attack_scrape_r2 | One-Class SVM B_extended | 0.592 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r3 | Isolation Forest B_extended | 0.020 | 0.825 | 2.0/2 | 32 |
| attack_scrape_r3 | One-Class SVM B_extended | 0.592 | 0.792 | 2.0/2 | 38 |
| attack_scrape_r4 | Isolation Forest B_extended | 0.024 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r4 | One-Class SVM B_extended | 0.592 | 0.792 | 2.0/2 | 38 |
| attack_scrape_r5 | Isolation Forest B_extended | 0.020 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r5 | One-Class SVM B_extended | 0.592 | 0.750 | 2.0/2 | 45 |
| attack_scrape_r6 | Isolation Forest B_extended | 0.020 | 0.825 | 2.0/2 | 32 |
| attack_scrape_r6 | One-Class SVM B_extended | 0.592 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r7 | Isolation Forest B_extended | 0.020 | 0.825 | 2.0/2 | 32 |
| attack_scrape_r7 | One-Class SVM B_extended | 0.592 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r8 | Isolation Forest B_extended | 0.020 | 0.833 | 2.0/2 | 30 |
| attack_scrape_r8 | One-Class SVM B_extended | 0.592 | 0.792 | 2.0/2 | 38 |
| attack_scrape_r9 | Isolation Forest B_extended | 0.020 | 0.825 | 2.0/2 | 32 |
| attack_scrape_r9 | One-Class SVM B_extended | 0.592 | 0.792 | 2.0/2 | 38 |
| normal_sale_full | Isolation Forest B_extended | 0.012 | n/a | - | n/a |
| normal_sale_full | One-Class SVM B_extended | 0.407 | n/a | - | n/a |
| normal_sale_r2 | Isolation Forest B_extended | 0.017 | n/a | - | n/a |
| normal_sale_r2 | One-Class SVM B_extended | 0.407 | n/a | - | n/a |
| normal_sale_r3 | Isolation Forest B_extended | 0.015 | n/a | - | n/a |
| normal_sale_r3 | One-Class SVM B_extended | 0.407 | n/a | - | n/a |
| normal_sale_r4 | Isolation Forest B_extended | 0.017 | n/a | - | n/a |
| normal_sale_r4 | One-Class SVM B_extended | 0.407 | n/a | - | n/a |
| normal_sale_r5 | Isolation Forest B_extended | 0.017 | n/a | - | n/a |
| normal_sale_r5 | One-Class SVM B_extended | 0.407 | n/a | - | n/a |
| normal_sale_r6 | Isolation Forest B_extended | 0.012 | n/a | - | n/a |
| normal_sale_r6 | One-Class SVM B_extended | 0.407 | n/a | - | n/a |
| normal_sale_r8 | Isolation Forest B_extended | 0.010 | n/a | - | n/a |
| normal_sale_r8 | One-Class SVM B_extended | 0.407 | n/a | - | n/a |
| normal_sale_r9 | Isolation Forest B_extended | 0.015 | n/a | - | n/a |
| normal_sale_r9 | One-Class SVM B_extended | 0.407 | n/a | - | n/a |
