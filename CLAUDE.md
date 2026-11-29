# CLAUDE.md

Guide for anyone (person or Claude session) analysing this project. Read this first, then
`HANDOFF.md` for open items. Facts here were checked against the code and result files
on 2026-11-23 (last commit `d804754`; see Status for uncommitted work).

## What the project is

SENG 5070 individual project. Question: when the Kubernetes Horizontal Pod Autoscaler (HPA) adds
pods, was it real traffic or an attack? An **Isolation Forest** (unsupervised, scikit-learn) learns
normal cluster behaviour from Prometheus metrics and flags 15-second snapshots that do not fit.
Labels exist only to grade the model; it never trains on them.

## Ground rules (do not break these)

1. **The test set is scored once.** Never choose features, contamination, grace period or anything
   else by looking at test results. `evaluate.py --final` appends to `3_model_output/test_log.csv`
   and warns when the test set has already been scored. It already has 2 entries: the second
   repeated the first with the same frozen settings, after the baselines were removed, and gave the
   same F1. Running `--final` again counts as another use of the test set, and that includes
   running it only to rebuild the `.joblib` model.
2. **Use the terms training / validation / test set**, not learn / practice / exam.
   (`README.md` still says learn / practice / exam in places. That's a known inconsistency.)
3. **Don't commit or push** unless Siya says so. Commits go as DevSiyoOps with the noreply
   email and no Claude co-author line.
4. Do analysis on copies or in the scratchpad. Don't overwrite files in `2.5_hour_run_results/`.
   They are the only copy of that data, because Prometheus keeps 10 days and those runs were
   recorded on Nov 4–5.

## Repository map

| Path | What it is |
|---|---|
| `app/` | Flask app (`app.py`, `Dockerfile`, `requirements.txt`). `/work?ms=N` burns N ms CPU (max 5000); `/metrics` exposes `app_requests_total`, `app_request_duration_seconds`, `app_inflight_requests` |
| `k8s/hpa-app.yaml` | ServiceMonitor only. The Deployment and HPA were created with `kubectl` and are not in a file |
| `run_scenarios.py` | Generates labelled traffic (busybox pods running `wget` loops) and writes `labels.csv` + `meta.json` per run |
| `export_runs.py` | Pulls Prometheus metrics for each run → `raw_runs/<run>/prometheus_log.csv` + `2_model_input/dataset.csv` |
| `evaluate.py` | The ML pipeline: split, scale, train, tune on validation, `--final` scores the test set |
| `plot_contamination.py` | Draws `contamination_explained.png` (alarm line on real training and test scores) |
| `live_detector.py` | Live check every 15 s with the 7-feature model (`2.5_hour_run_results/model/`). Pulls 5 min of history and builds features with the training code (`export_runs.fetch` + `evaluate.add_features`) |
| `overnight_runs.sh` | Repeat runs `_r2 _r3 _r4` (~8.4 h) + export at 15 s. Starts Docker, checks pods/HPA/50m request, keeps the Mac awake, logs to `7.5_hour_run_results/overnight_log.txt`. `--check` = no load |
| `progress_check2.ipynb` | Progress Check 2 notebook (pilot results; wording updated, not re-run) |
| `2.5_hour_run_results/` | The finished experiment (see below) |
| `7.5_hour_run_results/` | Default output for the planned repeat runs. Doesn't exist yet |
| `old/` | Checkpoint 1 and pilot scripts/data, kept for reference only. Don't use for results |
| `HANDOFF.md` | Status, environment, deliverables, ordered open items |
| `kubernetes-setup-notes.md` | Command log for building the kind cluster, monitoring stack, app and HPA |

There is no `.gitignore`. `.DS_Store`, `__pycache__/` and `2.5_hour_run_results/model/` show up
as untracked and are left out on purpose, so don't `git add -A`.

`2.5_hour_run_results/` layout:
- `1_prometheus_metrics/`: 7 readable per-run CSVs (`1_normal_constant_traffic.csv` …
  `7_attack_yoyo.csv`) and `raw_runs/<run>_full/{labels.csv, meta.json, prometheus_log.csv}`
- `2_model_input/`: `dataset.csv` (all runs, all columns) and `model_input_7_features.csv`
  (the 7 model features + `split` + `label`)
- `3_model_output/`: `report.md` (validation tuning), `final_report.md` (test), `selected.json`
  (frozen settings), metric CSVs, `predictions.csv`, plots
- `model/isolation_forest.joblib`: **not in git** on purpose. It exists only on Siya's machine.

## Running things

```bash
pip3 install pandas matplotlib scikit-learn joblib requests   # tested: Python 3.14, sklearn 1.9, pandas 3.0

# Offline analysis of the finished experiment (no cluster needed):
RESULTS_ROOT=2.5_hour_run_results python3 evaluate.py    # validation tuning only; safe to re-run
python3 plot_contamination.py

# Needs the cluster (Docker Desktop → kind cluster hpa-lab) and port-forwards:
kubectl port-forward -n monitoring svc/monitoring-kube-prometheus-prometheus 9090:9090
kubectl port-forward svc/hpa-app 8080:80
python3 run_scenarios.py list
python3 run_scenarios.py run all --suffix _r2            # ~2.8 h per full set, settle time included
python3 export_runs.py --step 15                         # 15 s, to match the 2.5-hour set
./overnight_runs.sh --check                              # or all of the above unattended: ./overnight_runs.sh

# Old + new runs together (comma-separated --data; a run loaded twice is refused):
python3 evaluate.py --data 2.5_hour_run_results/2_model_input/dataset.csv,7.5_hour_run_results/2_model_input/dataset.csv \
                    --out 7.5_hour_run_results/3_model_output
```

All scripts read `RESULTS_ROOT` (default `7.5_hour_run_results`). Set
`RESULTS_ROOT=2.5_hour_run_results` to work on the finished data. Note that re-running
`evaluate.py` without `--final` rewrites `report.md`, `selected.json` and the validation files in
`3_model_output/`. The results come out the same because the seeds are fixed, but point `--out`
at a scratch folder if you are experimenting.

There are no tests and no linter config.

## Data

**Traffic shapes** (`run_scenarios.py`, constants `BASE`, `BENIGN`, `FLOOD`, `HEAVY`, `YOYO_ON`):

| Load | wget loops | ms per request | sleep | Label |
|---|---|---|---|---|
| Background | 2 | 40 | 0.5 s | normal (always on, ~3.6 req/s) |
| Busy burst | 4 | 40 | 0.2 s | normal (flash crowd) |
| Flood | 16 | 10 | 0 | attack |
| Heavy | 3 | 800 | 0.2 s | attack |
| Yo-yo | 10 | 40 | 0 | attack (75 s on / 105 s off, ×4) |

**Labels:** `labels.csv` holds each segment's start and end (Unix seconds, Docker VM clock, the same
clock as Prometheus; the offset from the Mac clock is in `meta.json`). `export_runs.py` sets
`label = 1` for rows inside an attack window. Every PromQL query uses a 1-minute `rate()` window,
so the metrics lag the labels by up to a minute. Rows with `in_run = 0` are the minute exported
before the run starts and are dropped by `evaluate.py`.

**Split is by scenario, never by row** (`SPLIT` in `evaluate.py`). Rows 15 s apart are near
duplicates, so a random row split would leak.

| Set | Runs | Rows | Attack rows |
|---|---|---|---|
| Training | normal_steady, normal_ramp | 134 | 0 |
| Validation | normal_wave, attack_flood | 162 | 24 |
| Test | normal_bursts, attack_heavy, attack_yoyo | 207 | 65 |

Total 503 in-run rows, 89 attack rows, all at a 15 s step.

**Added 2026-11-24 (validation only, in `new_scenarios_results/`):** `normal_batch` (background +
two 4 min batch jobs of 1 s requests, labelled normal: high CPU per request and p95 ~2 s, the hard
case for `cpu_per_request` / `latency_p95_s`) and `attack_creep` (low-and-slow: +1 worker of 100 ms
requests every 2 min for 12 min, one episode). They are unlike the test attacks on purpose, so heavy
and yo-yo stay attack types never used for any choice. `run_scenarios.py run new` runs them;
`run all` still means the original 7. Pilot (scale 0.25): batch peaks ~83% CPU, CPU/req ~17-20;
creep peaks ~320% CPU, ~37 req/s.

Some consequences:
- The **test attacks (heavy, yo-yo) are attack types the model was never tuned on**. Validation
  only contains the flood attack. So the test measures generalisation to new attack types, not
  just new data.
- Repeat runs (`_r2` …) map to the same set as their scenario automatically, because `SPLIT` keys
  on `scenario`, not `run`.
- `--final` refits on training + the all-normal validation runs (215 rows). Normal rows within
  60 s after an attack ends are not scored (`--grace`), so the test set scores 130 normal + 65
  attack rows.

**How much data one more full set adds:** 503 rows at 15 s, 89 of them attack rows, and 5 attack
episodes (flood 2, heavy 2, yo-yo 1). A set takes about 2.8 h: 2.07 h of traffic plus about
7 min of settling between runs. So 1 day of back-to-back runs is about 8 sets ≈ 4,000 rows,
~700 attack rows and ~40 episodes. 2 days doubles that. Exporting at 5 s triples the row count
but adds no new information (see the export step note below).

**Units gotcha:** `cpu_utilization` is the total CPU of all pods as % of **one core** (34.5 = 345m).
The HPA's 50% target is average per pod against a 50m request. Don't mix data from `old/`: the old
export also counted pod-level series, which doubled CPU.

**Export step:** `export_runs.py --step` defaults to 5 s, but Prometheus scrapes every 15 s,
so 5 s rows repeat values. The finished dataset is at 15 s: export new runs with `--step 15`
(`overnight_runs.sh` does). `evaluate.py` warns when pooled runs have different steps.

## Model

- Features (set `B_extended`, 7): `replicas`, `cpu_utilization`, `request_rate` (from Prometheus)
  + `cpu_per_request`, `latency_p95_s`, `replica_changes_5m`, `cpu_std_5m` (derived in
  `add_features`; rolling windows are 5 min per run).
- Pipeline: `StandardScaler` → `IsolationForest(n_estimators=200)`, fitted on normal training rows
  only. Results are the mean over seeds 0–4.
- Contamination swept over `[0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2]` on validation.
  `pick()` takes the highest mean F1, then the lowest false alarm rate, then the smaller
  contamination. Chosen: **0.03**. The sweep runs only on the `--features` set (default B). The
  other sets are compared afterwards in `ablation.csv`, each at its own best contamination.
- Score: `-score_samples` (higher = weirder). The alarm threshold is the training-score percentile
  at the contamination level. With c=0.03 on the 215 final training rows, that's a score of 0.60.

### The other detectors (restored / added 2026-11-23)

`evaluate.py` compares four detectors, all tuned on validation by the same rule (best F1, then
lower FPR) and frozen in `selected.json` before `--final`:

| Detector | What it is | Tuned |
|---|---|---|
| Isolation Forest | ML model 1 (above) | contamination |
| One-Class SVM | ML model 2: RBF kernel, scaler, normal rows only | nu (same grid as contamination) × gamma `[0.001 … 0.3, scale]` |
| CPU threshold | baseline rule: alarm when `cpu_utilization` > t | t |
| Rolling z-score | baseline rule: CPU / request rate vs the previous 2–10 min | window, k |

The baselines were removed in `b1a1510` (Nov 5, the day after the first test scoring, no reason
recorded) and restored from `b1a1510^`. They reproduce the original validation numbers exactly.
On the 2.5-hour validation set: Isolation Forest F1 0.88 (FPR 3%), One-Class SVM 0.56 (27%), CPU
threshold 0.96 (0%), z-score 0.61 (5%). The One-Class SVM flags much of the unseen `normal_wave`
traffic; its chosen gamma sits at the edge of the grid. It has never been scored on the test set.
`--final` exits if `selected.json` lacks the new keys, so the old 2.5-hour `selected.json` can't be
used for it.

### How the features were chosen

Set B was **designed around the attack types**, not picked by a search. Each extra feature
targets one attack:

| Feature | Aimed at |
|---|---|
| `cpu_per_request` (rate floored at 1) | Heavy: few requests, lots of CPU each |
| `latency_p95_s` | Heavy and flood: requests slow down under load |
| `replica_changes_5m` | Yo-yo: pods scale up and down repeatedly |
| `cpu_std_5m` | Yo-yo and bursts: CPU swings |

The alternatives were then compared on validation (`ablation.csv`, F1 at each set's own best
contamination): A (3 basic) 0.93, **B 0.88**, C (B + `desired_replicas`) 0.83, D (B + network
+ memory) 0.87. `desired_replicas` was dropped because the HPA computes it from CPU, so it repeats
a feature that's already there. Network and memory didn't help either. More features can make an
Isolation Forest worse, because its random splits get spent on features that don't matter.

### Other features Prometheus can give

`export_runs.py` already exports 9 columns: `replicas`, `desired_replicas`, `cpu_utilization`,
`request_rate`, `latency_p95_s`, `inflight`, `memory_mb`, `net_rx_kbps`, `net_tx_kbps`. The model
uses 7 features, 4 of them derived. `inflight` is exported but has never been tested. These
haven't been exported yet (standard kube-prometheus-stack names, not checked on the live cluster;
`old/find_metrics.py` lists the real names when the cluster is up):

| Source | Candidates | Might help with |
|---|---|---|
| App histogram | p50 / p99 latency, average latency (`_sum`/`_count`), share of requests over 1 s | Heavy |
| cAdvisor | packets/s, dropped packets (`container_network_*_packets_*`) | Flood |
| kube-state-metrics | desired − current (scaling gap), at-max-pods flag, `kube_deployment_status_replicas_unavailable`, pod restarts | Yo-yo |
| node-exporter | `node_nf_conntrack_entries`, new TCP connections, socket counts | Flood |

Some limits on these:
- `app_requests_total` has no labels, so getting an error rate or a per-endpoint split means
  changing the app.
- CPU throttling metrics are useless here because the pods have no CPU limit.
- In kind, node-exporter measures the Docker VM, not a real node.

Add new features one group at a time and judge them on validation or the repeat runs, never on
the test set.

## Results (from `3_model_output/`)

| Set | Precision | Recall | F1 | FPR | ROC AUC | Episodes caught | Latency |
|---|---|---|---|---|---|---|---|
| Validation (B, c=0.03) | 0.85 | 0.92 | 0.88 | 3.1% | 0.91 | 2 / 2 | 15 s |
| **Test (scored once)** | 0.78 | 0.77 | 0.78 | 10.6% | 0.85 | 3 / 3 | 15 s |

Per test run: heavy F1 0.91 · yo-yo F1 0.78 (row recall 0.68, because the quiet halves of the
yo-yo window are labelled attack) · busy bursts (normal) 16% of rows flagged.

## Things an analyst should know (caveats, verified)

- **Feature set A (3 features) beat the chosen set B on validation**: F1 0.93 at c=0.005 vs 0.88
  (`ablation.csv`). B is the default in code ("the model we propose"), not the validation winner.
  The comments in `add_features` say why the extras exist: `cpu_per_request` is high for expensive
  requests (heavy attack) and `replica_changes_5m` captures oscillation (yo-yo). Validation has
  neither attack type, so it can't reward those features. HANDOFF item 5
  plans to re-check A vs B on the repeat runs. Don't settle it on the test set.
- **The CPU-threshold baseline scored F1 0.79 on the test set**, slightly above the Isolation
  Forest's 0.78 (first row of `test_log.csv`; the z-score baseline got 0.40). It also matched or
  beat the forest on heavy (0.96 vs 0.91) and yo-yo (0.81 vs 0.78) and had fewer false alarms overall
  (9% vs 11%); the forest only wins on the busy-burst normal run (16% vs 21% flagged). Full table:
  `git show 210dfd7:results/per_run_test.csv`. Don't claim the model beats simple rules.
- **Half the test false alarms are run-start rows.** With seed 0, 7 of the 14 scored false alarms
  are the first 2–3 rows of a test run (1 pod, near-zero CPU and request rate while traffic
  starts). The rest are mostly the busy-burst flash crowd. Fixing this (e.g. a warm-up trim)
  must be decided on validation or repeat runs, not on these test numbers.
- **Small samples:** validation has 2 attack episodes and the test set has 3. Episode recall and
  latency (always 15 s, one scrape) are coarse. Validation F1 has zero spread across seeds.
- **Pod count barely separates normal from attack:** with a 50m request, normal traffic already
  reaches ~6–10 pods. HANDOFF item 6 proposes 100–200m.
- `selected.json` still says `"data": "data/dataset.csv"`, the path from before the folder move.
  It's informational only; `--final` uses `--data`.

## Status

**2026-11-24:** repeat sets `_r2`–`_r4` done (1,509 rows, clean). Pooled validation (old + repeats):
feature set A F1 0.93 vs B 0.89, CPU threshold 0.95. Siya chose **A (3 features) as the main model,
B also reported**, both frozen before any test scoring: `7.5_hour_run_results/3_model_output/` (A) and
`3_model_output_7_features/` (B). New validation runs done 15:20–21:34 (`new_scenarios_results/`,
batch + creep `_full`, `_r2`–`_r9`, 18 runs × 81 rows, no gaps). Re-tuned on validation only (22:31,
2,106 rows, 17 episodes): IF A F1 0.954 (FPR 0.9%, batch 0.5% flagged) vs B 0.727 (FPR 21%, batch 41%
flagged); CPU threshold moved to 86.8% (F1 0.898). Siya confirmed A main / B also.
**Test set scored once with both at 23:52 (`test_log.csv` in each folder; do not run `--final` again).**
12 test runs (bursts/heavy/yo-yo × 4 sets; the 3 `_full` runs were also scored on Nov 4–5).
Test F1: IF A **0.60** (heavy recall 0.26, bursts 22% flagged), IF B **0.80** (heavy 0.82, bursts
1.7%), CPU threshold 0.83 (0 false alarms), One-Class SVM A 0.77 / B 0.67, z-score 0.49. The
validation ranking reversed. Likely cause (checked on feature ranges, not proven): heavy rows are
10 pods, ~220% CPU, ~6 req/s; batch rows (now in A's training data) are 10 pods, up to ~88% CPU,
~4 req/s, which stretches A's normal region toward heavy in 3-D. B's `cpu_per_request` (heavy ~35
vs batch ≤20) still separates them. Report this as the result; do NOT switch the main
model on these numbers.
**Second holdout (2026-11-25, scored once 09:00, `holdout_results/`; plan fixed beforehand in
`HOLDOUT_PLAN.md`; `score_holdout.py` refuses a re-score):** two never-seen types, `normal_sale` (8 min
legitimate peak) and `attack_scrape` (mid-cost API scraping), 17 runs / 1,377 rows (`normal_sale_r7`
excluded before scoring: Prometheus counter-reset artifact, 744 req/s). F1: IF A **0.58** (sale 37%
flagged), IF B **0.87** (sale 1.5%), CPU threshold **0.91** (0 false alarms), OCSVM A 0.55 / B 0.38,
z-score 0.49. All detectors catch every scrape episode (~30 s). Same pattern as the test set.
**SHAP + leave-one-scenario-out (2026-11-26, `shap_analysis.py` → `shap_results/`; changes no model):** A's false alarms on test/holdout are driven by `request_rate` then `cpu_utilization` (bursts, sale = high request rate at normal cost); A misses heavy because heavy's request rate is low. B's validation false alarms come from `latency_p95_s` and `cpu_per_request` on batch jobs; its few test/holdout false alarms from `replicas` (run-start rows). Rotating the held-out normal workload on development data still ranks A first (unseen-workload FPR 1.4% vs B 14.7%, worst fold B 50% = batch): the development data has no high-rate-normal workload, so no validation scheme on it could have shown A's test failure. It is a coverage gap (distribution shift), not overfitting in the usual sense. Post-hoc: test and holdout were already scored. Models: `7.5_hour_run_results/model/isolation_forest_{A_original,B_extended}.joblib`;
`live_detector.py` defaults to A.

All work is committed and merged to `master` (2026-11-29). Moodle (checked 2026-11-23): final report is in week
13 (Nov 30 – Dec 4), presentations Dec 7–8; no final report guideline posted yet. Next steps (details in `HANDOFF.md` §8):
3 repeat runs (`_r2`–`_r4`, ~7.5 h) → re-tune on the larger validation set → score the test set
once more and report it as a re-run → bigger pod CPU request → update `live_detector.py` to the
7-feature model → final report.
