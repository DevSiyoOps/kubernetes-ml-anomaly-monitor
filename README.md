# Traffic or attack? Anomaly detection for Kubernetes autoscaling

SENG 5070 (Applied Machine Learning) individual project, Thompson Rivers University, Fall 2026 · Siya Grover

When the Kubernetes Horizontal Pod Autoscaler (HPA) adds pods, was it real traffic or an attack?
Unsupervised detectors learn what normal cluster behaviour looks like from Prometheus metrics and
flag 15-second snapshots that do not fit. Labels are used only to grade them.

## Results in one table

All settings were chosen on the validation set and frozen (2026-11-24 22:31) before the test set was
scored. The holdout's workloads and scoring plan were fixed before any of its data was recorded
(`holdout_results/HOLDOUT_PLAN.md`).

| Detector | Validation F1 | Test F1 | Holdout F1 | Test / holdout false alarms |
|---|---|---|---|---|
| IF-7: Isolation Forest, 7 features | 0.73 | **0.80** | **0.87** | 2.1% / 1.7% |
| IF-3: Isolation Forest, 3 features | **0.95** | 0.60 | 0.58 | 10.5% / 22% |
| CPU threshold (> 86.8%) | 0.90 | 0.83 | 0.91 | 0% / 0% |
| One-Class SVM (3 / 7 features) | 0.75 / 0.55 | 0.77 / 0.67 | 0.55 / 0.38 | |
| Rolling z-score | 0.79 | 0.49 | 0.49 | |

Validation preferred IF-3, but IF-7 generalised to workloads never used for any choice. SHAP and a
leave-one-workload-out check (`shap_results/`) show why: IF-3 reads a high request rate as an attack,
and the development data had no busy-but-cheap normal traffic to reveal it. A tuned CPU rule is as
accurate on these attacks.

Name mapping: **IF-3** = feature set `A_original` (pods, CPU, requests/s); **IF-7** = `B_extended`
(IF-3 + CPU per request, p95 latency, pod changes in 5 min, CPU spread in 5 min).

## Data

63 runs, 4,847 snapshots (one every 15 s), 1,004 attack snapshots, about 20 hours. Split by whole
run, never by row (`SPLIT` in `evaluate.py`).

| Set | Runs | Snapshots | Attack | Workloads |
|---|---|---|---|---|
| Training | 8 | 536 | 0 | steady, ramp |
| Validation | 26 | 2,106 | 528 | wave, batch jobs, flood, creep |
| Test | 12 | 828 | 260 | busy bursts, heavy, yo-yo |
| Holdout | 17 | 1,377 | 216 | sale peak, scraping |

Each results folder has the same layout:

```text
<folder>/
├── 1_prometheus_metrics/raw_runs/<run>/   labels.csv (when each load ran), meta.json, prometheus_log.csv
├── 2_model_input/dataset.csv              all runs, one row per 15 s, 9 metrics + label  ← the dataset
├── 3_model_output/                        reports, metrics CSVs, plots
└── model/                                 trained models (7.5-hour folder only)
```

| Folder | What | Recorded |
|---|---|---|
| `2.5_hour_run_results/` | first full set of the 7 original workloads (`_full`) | Nov 4–5 |
| `7.5_hour_run_results/` | 3 repeat sets (`_r2`–`_r4`); also holds the final tuning (`3_model_output/` = IF-3, `3_model_output_7_features/` = IF-7) and the test results | Nov 23–24 |
| `new_scenarios_results/` | validation additions: batch jobs and creep, 9 runs each | Nov 24 |
| `holdout_results/` | second holdout: sale peak and scraping (`normal_sale_r7` excluded before scoring, see its `meta.json`) | Nov 25 |
| `shap_results/` | SHAP explanation and leave-one-workload-out check | Nov 26 |
| `old/` | Checkpoint 1 and pilot files, for reference only | |

## Reproduce the results (no cluster needed)

Tested with Python 3.14, scikit-learn 1.9, pandas 3.0, shap 0.54.

```bash
pip3 install pandas matplotlib scikit-learn joblib requests shap
DATA=2.5_hour_run_results/2_model_input/dataset.csv,7.5_hour_run_results/2_model_input/dataset.csv,new_scenarios_results/2_model_input/dataset.csv

# validation tuning (steps 1-5) into a scratch folder: reproduces selected.json and validation_metrics.csv
python3 evaluate.py --data $DATA --features A_original --out /tmp/repro_if3
python3 evaluate.py --data $DATA --features B_extended --out /tmp/repro_if7

# test scoring (steps 6-7) with the frozen settings, also into scratch so the logs stay untouched
mkdir -p /tmp/repro/A /tmp/repro/B
cp 7.5_hour_run_results/3_model_output/selected.json /tmp/repro/A/
cp 7.5_hour_run_results/3_model_output_7_features/selected.json /tmp/repro/B/
RESULTS_ROOT=/tmp/repro python3 evaluate.py --data $DATA --features A_original --out /tmp/repro/A --final
RESULTS_ROOT=/tmp/repro python3 evaluate.py --data $DATA --features B_extended --out /tmp/repro/B --final

# holdout scoring with the frozen settings, into scratch
HOLDOUT_OUT=/tmp/repro/holdout python3 score_holdout.py

# SHAP and leave-one-workload-out (writes shap_results/, about 3 min)
python3 shap_analysis.py
```

Seeds are fixed (Isolation Forest results are the mean of seeds 0–4), so the numbers match the files
in the repo. The logs `test_log.csv` and `holdout_log.csv` record when each set was scored.

## Record new data (needs the cluster)

Cluster setup (Docker Desktop, kind cluster `hpa-lab`, kube-prometheus-stack, the app and the HPA)
is in `kubernetes-setup-notes.md`. Then:

```bash
./overnight_runs.sh --check                    # starts and checks the cluster, no load
python3 run_scenarios.py list                  # the 11 workloads
RESULTS_ROOT=my_results ./overnight_runs.sh _r5          # one more set of the original 7 (~2.8 h)
RESULTS_ROOT=my_results SCENARIOS=new ./overnight_runs.sh _r10   # batch + creep
RESULTS_ROOT=my_results SCENARIOS=holdout ./overnight_runs.sh _r10   # sale + scraping
```

`overnight_runs.sh` keeps the Mac awake, checks the pod CPU request (50m) and HPA (1–10 pods), marks
a run incomplete if the cluster was down or the Mac slept, and exports at a 15 s step.

## Scripts

| Script | What it does |
|---|---|
| `app/` | Flask app: `/work?ms=N` burns N ms of CPU; `/metrics` for Prometheus |
| `k8s/hpa-app.yaml` | ServiceMonitor so Prometheus scrapes the app |
| `run_scenarios.py` | Sends timed, labelled load (busybox pods running `wget` loops) |
| `export_runs.py` | Pulls each run's metrics from Prometheus into `dataset.csv` |
| `evaluate.py` | Split, train on normal rows, tune on validation, `--final` scores the test set once. Detectors: Isolation Forest, One-Class SVM, CPU threshold, rolling z-score |
| `score_holdout.py` | Scores the second holdout once with the frozen settings |
| `shap_analysis.py` | SHAP explanation of false alarms + leave-one-workload-out check |
| `overnight_runs.sh` | Unattended repeat runs with cluster checks |
| `live_detector.py` | Scores the live cluster every 15 s (default model: IF-3; `--model …_B_extended.joblib` for IF-7) |
| `plot_contamination.py` | Plot of the alarm threshold on training and test scores |

`CLAUDE.md` and `HANDOFF.md` hold the detailed project notes and caveats.

## References

Isolation Forest: F. T. Liu, K. M. Ting, Z.-H. Zhou, ICDM 2008. One-Class SVM: B. Schölkopf et al.,
Neural Computation 2001. SHAP: S. M. Lundberg, S.-I. Lee, NeurIPS 2017. Yo-Yo attack: A. Bremler-Barr,
E. Brosh, M. Sides, INFOCOM 2017.
