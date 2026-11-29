# Project handoff: Kubernetes HPA anomaly detection (SENG 5070)

As of 2026-11-29 · Siya Grover (individual project)

## 1. Summary and status

**Question:** when the Kubernetes autoscaler (HPA) adds pods, was it real traffic or an attack?

**Method:** unsupervised detectors (Isolation Forest, One-Class SVM) learn normal cluster behaviour
from Prometheus metrics and flag 15-second snapshots that do not fit; a CPU threshold and a rolling
z-score are the rule baselines. Two feature sets: IF-3 (`A_original`) and IF-7 (`B_extended`).

**Result:** settings frozen on validation 2026-11-24 22:31, then scored once. F1 validation / test /
holdout: IF-3 0.95 / 0.60 / 0.58, IF-7 0.73 / 0.80 / 0.87, CPU rule 0.90 / 0.83 / 0.91. Validation
picked IF-3; IF-7 generalised to unseen workloads; SHAP shows IF-3 reads a high request rate as an
attack (`shap_results/`). Full numbers: `README.md` and `CLAUDE.md` Status.

| Done | Not done |
|---|---|
| 63 runs, 4,847 rows (2.5-hour set, repeats `_r2`–`_r4`, batch/creep, holdout) | Final report (Word, due 2026-12-15) |
| Tuning, test scoring (2026-11-24) and pre-registered holdout (2026-11-25) | Presentation on Dec 7–8 (Moodle upload due 2026-12-29) |
| SHAP + leave-one-workload-out analysis | |
| Presentation deck (18 slides) | |

Repo: github.com/DevSiyoOps/kubernetes-ml-anomaly-monitor, everything on `master`.

**Why the baselines came back:** they were removed on Nov 5, the day after the first test scoring,
with no reason recorded, while the CPU rule had scored F1 0.79 vs the Isolation Forest's 0.78.
A comparison with a simple rule is expected (the course pipeline and Progress Check 3, which also
asks for at least two ML models), so the report shows it openly.

## 2. Environment and how to run

**Cluster:** kind cluster `hpa-lab` (needs Docker Desktop running; the cluster comes back by itself when Docker starts).

| Part | Setting |
|---|---|
| App | Deployment `hpa-app`, Flask, image `hpa-app:v3`, port 8080, Service `hpa-app` port 80 |
| Pod CPU | request 50m (5% of one core), no CPU limit |
| HPA | 1 to 10 pods, target 50% average CPU (= 25m per pod), Kubernetes default timing |
| HPA timing | checks every 15 s; scales up fast; waits 5 min of low CPU before scaling down; 10% tolerance (acts above about 55%) |
| Monitoring | kube-prometheus-stack in namespace `monitoring`, scrape every 15 s, retention 10 days |

**App endpoints:** `/work?ms=N` burns N ms of CPU (max 5000) · `/metrics` gives `app_requests_total`,
`app_request_duration_seconds` (latency), `app_inflight_requests` · every request also logs one JSON line (`kubectl logs`).

**Port-forwards (each in its own terminal):**
```bash
kubectl port-forward -n monitoring svc/monitoring-kube-prometheus-prometheus 9090:9090
kubectl port-forward svc/hpa-app 8080:80
```

**Commands:**
```bash
python3 run_scenarios.py list                          # show the 7 scenarios
python3 run_scenarios.py run all --suffix _r2          # run all 7 tests (about 2.5 h)
python3 export_runs.py --step 15                       # pull metrics from Prometheus, build dataset.csv (15 s = same as the 2.5-hour set)
./overnight_runs.sh --check                            # check cluster + Prometheus, no load
./overnight_runs.sh                                    # _r2 _r3 _r4 + export, about 8.4 h
RESULTS_ROOT=2.5_hour_run_results python3 evaluate.py           # tuning on the validation set
RESULTS_ROOT=2.5_hour_run_results python3 evaluate.py --final   # test set, run ONCE
python3 plot_contamination.py                          # contamination picture
```
Scripts write to `RESULTS_ROOT`, default `7.5_hour_run_results/`. Set it to `2.5_hour_run_results` to work on the finished run.

## 3. Data

**How traffic is made:** `run_scenarios.py` creates one busybox pod per load segment. Each pod waits for its
start time, runs N parallel `wget` loops against `http://hpa-app/work?ms=M`, and stops at its end time.

| Load | Loops | ms per request | Pause | Meaning |
|---|---|---|---|---|
| Normal background | 2 | 40 | 0.5 s | about 3.6 req/s, always on |
| Busy burst (normal) | 4 | 40 | 0.2 s | flash crowd, labelled normal |
| Flood attack | 16 | 10 | none | many cheap requests |
| Heavy attack | 3 | 800 | 0.2 s | few expensive requests |
| Yo-yo attack | 10 | 40 | none | 75 s on, 105 s off, 4 times |

**How labels are made:** the same script writes the start and end of every segment to `labels.csv`
(cluster clock). `export_runs.py` gives each Prometheus row `label = 1` if its timestamp falls inside an
attack window, otherwise 0. The model never sees the labels while training; they are only used to grade it.

**The 7 runs and the split (by whole run, never by row — rows 15 s apart are near-copies, a random split would leak):**

| Run | File in `1_prometheus_metrics/` | Set | Rows | Attack rows |
|---|---|---|---|---|
| normal_steady | 1_normal_constant_traffic.csv | Training | 61 | 0 |
| normal_ramp | 2_normal_rising_traffic.csv | Training | 73 | 0 |
| normal_wave | 3_normal_up_down_traffic.csv | Validation | 81 | 0 |
| attack_flood | 4_attack_many_cheap_requests.csv | Validation | 81 | 24 |
| normal_bursts | 5_normal_busy_bursts.csv | Test | 57 | 0 |
| attack_heavy | 6_attack_few_expensive_requests.csv | Test | 81 | 24 |
| attack_yoyo | 7_attack_yoyo.csv | Test | 69 | 41 |

Total 503 rows, 89 attack rows. Training = 134 normal rows. The final model is retrained on
training + normal validation rows = 215. Normal rows in the 60 s after an attack ends are not scored
(the HPA is still recovering), so the test set scores 130 normal + 65 attack rows.

The first steady run had a 6-minute traffic gap and was re-run.

## 4. Model

**Features (7 per snapshot):** pods (replicas), CPU, requests per second, CPU per request,
p95 latency (slowness), pod changes in the last 5 min, CPU standard deviation in the last 5 min.
The first 3 come from Prometheus; the other 4 are derived in `evaluate.py` (`add_features`).
Left out on purpose: `desired_replicas` (the HPA computes it from CPU; adding it lowered the score).

**Pipeline:** `StandardScaler` (fitted on training rows only) → `IsolationForest`.

| Hyperparameter | Value | How chosen |
|---|---|---|
| contamination | 0.03 | tuned on the validation set |
| n_estimators (trees) | 200 | fixed |
| random_state | seeds 0–4, results averaged | fixed, removes luck |
| feature set | B (7 features) | by design, checked against sets A, C, D |

**Tuning:** 9 contamination values (0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2) × 5 seeds,
trained on the training set, scored on the validation set. Picked by highest mean F1, ties go to lower
false alarm rate. 0.03 gave F1 0.88 with 3% false alarms.

**How it decides:**
- Weirdness score: scikit-learn `score_samples` (sign flipped). Few random cuts to isolate a snapshot → high score.
  Formula in `sklearn/ensemble/_iforest.py`: `score = 2 ** (-depth / (trees × typical depth))`.
- Alarm line: `offset_ = np.percentile(training scores, 100 × contamination)`. With 0.03 the line sits at a
  score of 0.60, so the weirdest 3% of the 215 training snapshots (7) are past it.
- Any new snapshot past the line = attack. See `contamination_explained.png`.

## 5. Results

**Test set (scored once, mean of 5 seeds):**

| Precision | Recall | F1 | False alarms | Attacks caught | Time to catch |
|---|---|---|---|---|---|
| 0.78 | 0.77 | 0.78 | 11% | 3 of 3 | about 15 s |

**Per test run:**

| Run | Result |
|---|---|
| Heavy attack | F1 0.91 |
| Yo-yo attack | F1 0.78; 68% of the attack window flagged (its quiet gaps look normal but are labelled attack) |
| Busy bursts (normal) | 16% of snapshots wrongly flagged |

**Validation set:** F1 0.88, false alarms 3% (pilot was 0.49 and 27%).

**All detectors (restored 2026-11-23).** Each tuned on validation by the same rule. Test numbers are
from the first test scoring (Nov 4, `test_log.csv` row 1); the One-Class SVM has not been scored on
the test set yet and will be scored with everything else tomorrow.

| Detector | Validation F1 | Validation false alarms | Test F1 | Test false alarms |
|---|---|---|---|---|
| Isolation Forest (c=0.03) | 0.88 | 3% | 0.78 | 11% |
| One-Class SVM (nu=0.01, gamma=0.001) | 0.56 | 27% | not scored | |
| CPU threshold (> 34.5% of a core) | 0.96 | 0% | 0.79 | 9% |
| Rolling z-score (window 20, k=2) | 0.61 | 5% | 0.40 | 6% |

The simple CPU rule matches or beats the Isolation Forest overall; the forest only wins on busy
normal bursts (16% vs 21% false alarms). This is reported openly.

**Feature sets (validation F1, each at its own best contamination):** A original 3 = 0.93 · B ours, 7 = 0.88 ·
C = B + desired pods = 0.83 · D = B + network + memory = 0.87.

**Weak spots:** busy normal traffic looks like an attack; the yo-yo gaps; pods are so small (50m) that normal
traffic already uses about 6 of 10 pods, so the pod count barely separates normal from attack.

## 6. Repository

```text
MLproject/
├── app/                    Flask app + Dockerfile
├── k8s/hpa-app.yaml        ServiceMonitor (Deployment and HPA were made with kubectl, not in a file)
├── run_scenarios.py        sends timed traffic, writes labels.csv + meta.json
├── export_runs.py          Prometheus → prometheus_log.csv per run + dataset.csv (default step 5 s)
├── evaluate.py             split, tune on validation, --final scores the test set once
├── plot_contamination.py   draws contamination_explained.png
├── live_detector.py        live check every 15 s (still the old 3-feature model in old/data/)
├── progress_check2.ipynb   Progress Check 2 notebook
├── 2.5_hour_run_results/
│   ├── 1_prometheus_metrics/   7 readable CSVs + raw_runs/<run>/{labels.csv, meta.json, prometheus_log.csv}
│   ├── 2_model_input/          dataset.csv, model_input_7_features.csv
│   ├── 3_model_output/         predictions.csv, test_metrics.csv, final_report.md, report.md, plots
│   └── model/isolation_forest.joblib
├── 7.5_hour_run_results/   created by the first repeat run
└── old/                    Checkpoint 1 and pilot files
```

**Commit state:** up to `d804754` is committed and pushed. The 2026-11-23 work (baselines + One-Class
SVM in `evaluate.py`, `live_detector.py`, `overnight_runs.sh`, docs) is not committed yet.
`__pycache__/`, `.DS_Store` and the `.joblib` model are left out on purpose (there is no `.gitignore`).

## 7. Deliverables

| Item | Where | State |
|---|---|---|
| Slides (40) | Google Slides "Kubernetes HPA Anomaly Detection Pipeline" | Uses training / validation / test throughout; plain-English slides 22–24; page numbers typed in by hand |
| Contamination slide | Slide 27 | Has the first picture; clearer `contamination_explained_v2.png` (in Downloads, also `3_model_output/contamination_explained.png`) ready to swap in |
| Progress report | `~/Downloads/SENG5070_Progress_Report_Siya_Grover_v3.pdf` | Baselines removed; v2 and the original are kept |
| Notebook | `progress_check2.ipynb` | Pilot results; wording updated, not re-run |
| Final report draft | Claude Doc "SENG 5070 Final Report: Anomaly Detection for Kubernetes Autoscaling" (https://claude.ai/artifact/CpbMZqyAM9ANTHFGUo5Rti), exports to PDF | Sections 1–7, 9–12 written 2026-11-23; every **[TBD after repeat runs]** filled tomorrow |

## 8. Open items, in order

**Tonight (2026-11-23):** `./overnight_runs.sh` (laptop plugged in, lid open). About 8.4 h for
`_r2 _r3 _r4`; it keeps the Mac awake, logs to `7.5_hour_run_results/overnight_log.txt` and exports
at a 15 s step at the end. `./overnight_runs.sh --check` passed at 14:06, and a 3-minute pilot
(scratch folder) went traffic → HPA 1→10 pods → Prometheus → labelled rows correctly.

**Tomorrow (2026-11-24), in order:**
1. Read `7.5_hour_run_results/overnight_log.txt`: 21 runs complete, export wrote `dataset.csv`.
2. Tune on old + new runs together (validation only):
   `python3 evaluate.py --data 2.5_hour_run_results/2_model_input/dataset.csv,7.5_hour_run_results/2_model_input/dataset.csv --out 7.5_hour_run_results/3_model_output`
3. Re-check feature set A vs B in that report's ablation table (validation, not test).
4. If a setting changes, decide it there. Then run the same command with `--final` **once**.
5. Fill the report and slides from `7.5_hour_run_results/3_model_output/`. Say the test set was
   scored a second time, with more data, and that the original test runs were already seen once.
6. Slides (by hand; the API can only insert images from a public URL):
   - slide 27: swap in `contamination_explained.png`
   - add a comparison slide: the four detectors' test table (from `test_metrics.csv`)
   - add one slide on the One-Class SVM (second ML model) and why it over-flags new normal traffic
   - update every results number to the re-run, and say the test set was scored a second time
7. Commit when Siya approves.

**Deferred (state as future work in the report):** a bigger pod CPU request (100–200m) so the pod
count separates normal from attack; it would need new runs that can't be pooled with the 50m data.

**Deadlines found on Moodle (2026-11-23):** the course outline puts the Project Final Report in
week 13 (Nov 30 – Dec 4) and presentations Dec 7–8. No final report guideline is posted yet; the
progress report guideline asked for a ~2-page PDF with fixed sections.

## 9. Rules and gotchas

- **The test set is used once.** Never pick settings on it. `test_log.csv` already shows 2 entries:
  the second was a re-run with identical frozen settings after removing the baselines (same numbers).
- **Terms:** say training / validation / test set, not learn / practice / exam.
- **No commits or pushes** until Siya checks and says so.
- **CPU units differ:** the HPA's 50% is average per pod vs its 50m request; `cpu_utilization` in the data is the
  total CPU of all pods as % of one core (34.5 there = 345m).
- **Clocks:** labels use the Docker VM clock (offset measured per run in `meta.json`), the same clock as Prometheus.
- **5 s export:** Prometheus scrapes every 15 s, so 5 s rows repeat values; only new runs add real data.
- **Prometheus keeps 10 days:** re-exporting old runs works only inside that window.
- **Slide images** need a public URL to be inserted through the API; otherwise upload by hand.
