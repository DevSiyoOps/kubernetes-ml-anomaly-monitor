#!/usr/bin/env python3
"""Score the second holdout (normal_sale, attack_scrape) ONCE with the detectors frozen on 2026-11-24.

  python3 score_holdout.py            # writes holdout_results/3_model_output/, refuses if already scored

Plan written before the data existed: holdout_results/HOLDOUT_PLAN.md. Nothing here is tuned. Each
feature set's settings come from its frozen selected.json, and the models are fitted exactly as
`evaluate.py --final` fits them (training + all-normal validation runs, the same seeds), so they
are the same models that scored the test set.
"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd

from evaluate import (RUN_COLS, METRIC_COLS, add_features, evaluate_flags, fit_iforest, fit_ocsvm,
                      iforest_outputs, load, mean_std, ocsvm_outputs, per_run, scored_mask, table, zscore)

DATA = ("2.5_hour_run_results/2_model_input/dataset.csv,7.5_hour_run_results/2_model_input/dataset.csv,"
        "new_scenarios_results/2_model_input/dataset.csv")
HOLDOUT = os.getenv("HOLDOUT_DATA", "holdout_results/2_model_input/dataset.csv")
FROZEN = {"A_original (main)": "7.5_hour_run_results/3_model_output/selected.json",
          "B_extended": "7.5_hour_run_results/3_model_output_7_features/selected.json"}
OUT = os.getenv("HOLDOUT_OUT", "holdout_results/3_model_output")   # override only for a mechanics check
LOG = os.path.join(OUT, "holdout_log.csv")


def load_holdout():
    df = pd.read_csv(HOLDOUT)
    df = df[df["in_run"] == 1]
    df = pd.concat([add_features(g) for _, g in df.groupby("run")], ignore_index=True)
    df = df.fillna({c: 0 for c in ["net_rx_kbps", "net_tx_kbps", "latency_p95_s"] if c in df})
    return df.reset_index(drop=True)


def main():
    if os.path.exists(LOG):
        sys.exit(f"{LOG} exists: the holdout has already been scored once. Not scoring it again.")
    os.makedirs(OUT, exist_ok=True)
    df = load(DATA)
    ho = load_holdout()
    keep = scored_mask(ho, 60)
    val = df[df["split"] == "validation"]
    normal_val_runs = val.groupby("run")["label"].max().pipe(lambda s: s[s == 0].index)
    fit_rows = df[((df["split"] == "train") | df["run"].isin(normal_val_runs)) & (df["label"] == 0)]

    summary, run_rows, logrow = [], [], {"when": time.strftime("%Y-%m-%d %H:%M:%S"),
                                         "runs": len(ho["run"].unique()), "rows": len(ho)}
    for name, path in FROZEN.items():
        sel = json.load(open(path))
        feats = sel["feature_list"]
        X = ho[feats]
        models = [fit_iforest(fit_rows[feats], sel["contamination"], s) for s in sel["seeds"]]
        if_outs = [iforest_outputs(m, X) for m in models]
        svm = fit_ocsvm(fit_rows[feats], sel["ocsvm_nu"], gamma=sel["ocsvm_gamma"])
        dets = [(f"Isolation Forest {name}", if_outs), (f"One-Class SVM {name}", [ocsvm_outputs(svm, X)])]
        if name.startswith("A"):   # the baselines do not depend on the feature set: score them once
            cpu = ho["cpu_utilization"].to_numpy()
            z = zscore(ho, sel["z_window"])
            dets += [(f"CPU threshold (> {sel['cpu_threshold']:.1f}%)", [(cpu > sel["cpu_threshold"], cpu)]),
                     (f"z-score (window {sel['z_window']}, k={sel['z_k']})", [(z > sel["z_k"], z)])]
        for det, outs in dets:
            m = mean_std([evaluate_flags(ho, f, s, keep) for f, s in outs])[0]
            summary.append(dict(detector=det, **m))
            logrow[f"f1 {det}"] = round(m["f1"], 4)
        run_rows += per_run(ho, keep, dets)

    pd.DataFrame(summary).to_csv(os.path.join(OUT, "holdout_metrics.csv"), index=False)
    pr = pd.DataFrame(run_rows)
    pr.to_csv(os.path.join(OUT, "per_run_holdout.csv"), index=False)
    pr["scenario"] = pr["run"].str.replace(r"_(full|r\d+)$", "", regex=True)
    by_sc = pr.groupby(["scenario", "detector"])[["fpr", "recall", "f1", "episode_recall", "latency_mean_s"]].mean()
    by_sc.to_csv(os.path.join(OUT, "per_scenario_holdout.csv"))
    pd.DataFrame([logrow]).to_csv(LOG, mode="a", header=not os.path.exists(LOG), index=False)
    rep = ["# Second holdout (scored once, frozen detectors)\n",
           f"Scored {logrow['when']} on {logrow['runs']} runs, {logrow['rows']} rows. Plan: `HOLDOUT_PLAN.md`.\n",
           f"Models fitted on {len(fit_rows)} normal rows, exactly as `evaluate.py --final`.\n",
           "\n## All holdout runs\n", table(summary, [("detector", lambda r: r["detector"])] + METRIC_COLS),
           "\n## Per scenario (mean over runs)\n", by_sc.round(3).to_markdown() if hasattr(by_sc, "to_markdown") else by_sc.round(3).to_string(),
           "\n\n## Per run\n", table(run_rows, RUN_COLS)]
    open(os.path.join(OUT, "holdout_report.md"), "w").write("\n".join(rep))
    print(pd.DataFrame(summary)[["detector", "precision", "recall", "f1", "fpr", "episode_recall", "latency_mean_s"]]
          .round(3).to_string(index=False))
    print(by_sc.round(3).to_string())
    print(f"wrote {OUT}/holdout_report.md")


if __name__ == "__main__":
    main()
