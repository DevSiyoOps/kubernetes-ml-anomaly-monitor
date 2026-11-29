# Second holdout: plan (written 2026-11-25 00:10, before any holdout data was recorded)

The test set was scored once on 2026-11-24 23:52 with the frozen models. This second holdout adds
two scenario types that no model or setting has seen, and scores the **already frozen** detectors on
them **once**. Nothing is re-tuned, re-chosen or refitted differently because of these results.

## Scenarios (`run_scenarios.py run holdout`)

| Scenario | Load | Label | Why |
|---|---|---|---|
| `normal_sale` | background + one 8 min sustained peak, 4 loops × 40 ms, 0.2 s sleep (~16 req/s), 300–780 s | normal | a legitimate peak much longer than the 45 s bursts; tests false alarms of every detector, including the CPU rule's 86.8% cut-off |
| `attack_scrape` | background + two 3 min episodes (300 s, 780 s) of 4 loops × 200 ms, 0.2 s sleep (~10 req/s) | attack | API scraping: mid-cost requests at a mid rate, between flood (cheap, fast) and heavy (expensive, slow) and close to batch in CPU per request |

Settings were picked from the request shape only (before a pilot). A 0.25-scale pilot only checks
that the load runs and the cluster copes; the shapes are not changed after looking at any detector
output.

## Scoring (fixed now)

- Detectors and settings exactly as frozen in `7.5_hour_run_results/3_model_output/selected.json`
  (A, main) and `3_model_output_7_features/selected.json` (B), chosen 2026-11-24 22:31.
- Fit exactly as `evaluate.py --final`: training + all-normal validation runs (1,589 rows), seeds 0–4.
- Same metrics as the test set: row precision / recall / F1 / FPR, episode recall, latency,
  grace 60 s. Reported per scenario and pooled. Scored once; the output is appended to a log.
- Reported as a second holdout alongside (not instead of) the 23:52 test result.

## Data check before scoring (2026-11-25 ~09:00, written just before scoring; no detector output seen yet)

All 18 runs finished (00:20–08:27) with no failures, gaps, sleeps or Docker quits. `normal_sale_r7` is
excluded: a Prometheus counter-reset artifact (one scrape of the long-lived pod `hpa-app-…-72thr`
read as a reset, so `rate()` counted its whole ~39,300 counter in one minute) put `request_rate` at
744/s for 4 rows while CPU, latency and pods were unchanged. The earlier datasets were checked: every
rate above 60/s there is inside flood or yo-yo windows (real load). Scored: 17 runs, 1,377 rows
(9 × attack_scrape with 216 attack rows, 18 episodes; 8 × normal_sale).
