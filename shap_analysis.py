#!/usr/bin/env python3
"""SHAP explanation of the Isolation Forest + leave-one-scenario-out feature check.

  python3 shap_analysis.py          # writes shap_results/ (about 3-5 min)

Follows the SHAP-guided false-positive method (SHAP IoT practice notebook), with workload scenarios
in place of devices:

Part 1  EXPLAIN (frozen settings, nothing is changed). For the frozen A (3 features, main) and B (7)
        models: mean SHAP per feature for false positives vs true negatives on normal rows, and for
        missed attacks vs caught attacks. Done on validation (model fitted on training only, as during
        tuning) and, as a post-hoc explanation of results already reported, on the test set and the
        second holdout (model fitted as --final).
Part 2  LEAVE-ONE-SCENARIO-OUT on development data only (training + validation scenarios; the test
        set and the holdout are never touched). Each fold holds out one normal workload (steady,
        ramp, wave, batch): the forest is fitted on the other three, and scored on the unseen
        workload (false alarms) and on the flood + creep attack runs (recall). This asks the question
        that single-split validation could not: does a feature set stay quiet on normal traffic it
        has never seen?

SHAP on an Isolation Forest explains the average path length (longer = more normal). Here the sign is
flipped, so a positive value means "pushes toward attack", like the practice notebook.

Important: the test set (2026-11-24 23:52) and the holdout (2026-11-25 09:00) were already scored, so
anything chosen in Part 2 is NOT independent of them. A feature set picked here needs a fresh,
untouched set of runs for an honest final number.
"""
import json
import os
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import shap  # noqa: E402

from evaluate import (FEATURE_SETS, add_features, evaluate_flags, fit_iforest, iforest_outputs, load,  # noqa: E402
                      mean_std, scored_mask, C_IF, C_CPU, INK, MUTED)

warnings.filterwarnings("ignore")
DATA = ("2.5_hour_run_results/2_model_input/dataset.csv,7.5_hour_run_results/2_model_input/dataset.csv,"
        "new_scenarios_results/2_model_input/dataset.csv")
HOLDOUT = "holdout_results/2_model_input/dataset.csv"
FROZEN = {"A_original": "7.5_hour_run_results/3_model_output/selected.json",
          "B_extended": "7.5_hour_run_results/3_model_output_7_features/selected.json"}
OUT = "shap_results"
SEEDS = [0, 1, 2, 3, 4]
NORMAL_DEV = ["normal_steady", "normal_ramp", "normal_wave", "normal_batch"]
ATTACK_DEV = ["attack_flood", "attack_creep"]
C_GRID = [0.01, 0.02, 0.03, 0.05]


def anomaly_shap(pipe, X):
    """SHAP values toward 'attack' (sign flipped path-length SHAP), seed-0 forest of the pipeline."""
    scaler, forest = pipe.steps[0][1], pipe.steps[1][1]
    ex = shap.TreeExplainer(forest)
    Xs = scaler.transform(X)
    return -ex.shap_values(Xs), -float(np.ravel(ex.expected_value)[0])


def group_means(sv, feats, groups):
    return pd.DataFrame({g: sv[m].mean(axis=0) if m.any() else np.nan for g, m in groups.items()}, index=feats)


def bar(ax, table, cols, colors, title):
    y = np.arange(len(table))
    h = 0.38
    for i, (c, col) in enumerate(zip(cols, colors)):
        ax.barh(y + (i - 0.5) * h, table[c], h, color=col, label=c)
    ax.set_yticks(y, table.index)
    ax.axvline(0, color=INK, lw=0.7)
    ax.set_title(title, fontsize=10, color=INK)
    ax.set_xlabel("mean SHAP toward attack", color=MUTED)
    ax.legend(fontsize=8, frameon=False)
    ax.invert_yaxis()


def explain_split(name, sel, fit_rows, rows, keep, label):
    """FP vs TN (normal rows) and FN vs TP (attack rows) for one frozen model on one split."""
    feats = sel["feature_list"]
    pipe = fit_iforest(fit_rows[feats], sel["contamination"], 0)
    flag, _ = iforest_outputs(pipe, rows[feats])
    sv, base = anomaly_shap(pipe, rows[feats])
    y = rows["label"].to_numpy()
    k = keep
    groups_n = {"true negatives": k & (y == 0) & ~flag, "false positives": k & (y == 0) & flag}
    groups_a = {"caught attacks": (y == 1) & flag, "missed attacks": (y == 1) & ~flag}
    t_n = group_means(sv, feats, groups_n)
    t_n["FP minus TN"] = t_n["false positives"] - t_n["true negatives"]
    t_a = group_means(sv, feats, groups_a)
    t_a["missed minus caught"] = t_a["missed attacks"] - t_a["caught attacks"]
    counts = {g: int(m.sum()) for g, m in {**groups_n, **groups_a}.items()}
    # which normal scenarios produce the false positives
    fp_by = rows.loc[groups_n["false positives"], "scenario"].value_counts().to_dict()
    return dict(model=name, split=label, feats=feats, normal=t_n, attack=t_a, counts=counts, fp_by=fp_by)


def part1(df, ho):
    val = df[df["split"] == "validation"].reset_index(drop=True)
    test = df[df["split"] == "test"].reset_index(drop=True)
    train_rows = df[(df["split"] == "train") & (df["label"] == 0)]
    normal_val_runs = val.groupby("run")["label"].max().pipe(lambda s: s[s == 0].index)
    final_rows = df[((df["split"] == "train") | df["run"].isin(normal_val_runs)) & (df["label"] == 0)]
    out = []
    for name, path in FROZEN.items():
        sel = json.load(open(path))
        out.append(explain_split(name, sel, train_rows, val, scored_mask(val, 60), "validation"))
        out.append(explain_split(name, sel, final_rows, test, scored_mask(test, 60), "test (post-hoc)"))
        out.append(explain_split(name, sel, final_rows, ho, scored_mask(ho, 60), "holdout (post-hoc)"))
    # figure: rows = split, cols = model; FP vs TN
    fig, axes = plt.subplots(3, 2, figsize=(12, 11))
    for r, split in enumerate(["validation", "test (post-hoc)", "holdout (post-hoc)"]):
        for c, name in enumerate(FROZEN):
            e = next(x for x in out if x["model"] == name and x["split"] == split)
            bar(axes[r, c], e["normal"], ["true negatives", "false positives"], [C_IF, C_CPU],
                f"{name}, {split}: normal rows (FP {e['counts']['false positives']}, TN {e['counts']['true negatives']})")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "shap_fp_vs_tn.png"), dpi=130)
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    for c, name in enumerate(FROZEN):
        e = next(x for x in out if x["model"] == name and x["split"] == "test (post-hoc)")
        bar(axes[c], e["attack"], ["caught attacks", "missed attacks"], [C_IF, C_CPU],
            f"{name}, test (post-hoc): attack rows (caught {e['counts']['caught attacks']}, "
            f"missed {e['counts']['missed attacks']})")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "shap_missed_vs_caught_test.png"), dpi=130)
    plt.close(fig)
    return out


def part2(df):
    dev = df[df["scenario"].isin(NORMAL_DEV + ATTACK_DEV)].reset_index(drop=True)
    extras = ["cpu_per_request", "latency_p95_s", "replica_changes_5m", "cpu_std_5m"]
    base = FEATURE_SETS["A_original"]
    cands = {"A_original (3)": base, "B_extended (7)": FEATURE_SETS["B_extended"]}
    for f in extras:
        cands[f"A + {f}"] = base + [f]
        cands[f"B - {f}"] = [x for x in FEATURE_SETS["B_extended"] if x != f]
    for f in base:
        cands[f"B - {f}"] = [x for x in FEATURE_SETS["B_extended"] if x != f]
    cands["B - request_rate - cpu_utilization"] = ["replicas"] + extras
    rows = []
    attack_runs = dev[dev["scenario"].isin(ATTACK_DEV)]
    for held in NORMAL_DEV:
        fit_rows = dev[dev["scenario"].isin([s for s in NORMAL_DEV if s != held])]
        ev = pd.concat([dev[dev["scenario"] == held], attack_runs]).reset_index(drop=True)
        keep = scored_mask(ev, 60)
        for cname, feats in cands.items():
            for c in C_GRID:
                res = [evaluate_flags(ev, *iforest_outputs(fit_iforest(fit_rows[feats], c, s), ev[feats]), keep)
                       for s in SEEDS]
                m = mean_std(res)[0]
                held_mask = (ev["scenario"] == held).to_numpy() & keep
                f_held = np.mean([iforest_outputs(fit_iforest(fit_rows[feats], c, s), ev.loc[held_mask, feats])[0].mean()
                                  for s in SEEDS[:2]])
                rows.append(dict(held_out=held, candidate=cname, contamination=c, f1=m["f1"], recall=m["recall"],
                                 fpr=m["fpr"], fpr_unseen_workload=f_held, n_features=len(feats)))
    folds = pd.DataFrame(rows)
    folds.to_csv(os.path.join(OUT, "loso_folds.csv"), index=False)
    agg = folds.groupby(["candidate", "contamination"]).agg(
        f1=("f1", "mean"), recall=("recall", "mean"), worst_recall=("recall", "min"), fpr=("fpr", "mean"),
        fpr_unseen=("fpr_unseen_workload", "mean"), worst_fpr_unseen=("fpr_unseen_workload", "max"),
        n_features=("n_features", "first")).reset_index()
    # each candidate at its own best contamination (best mean F1, then lower FPR, then smaller c)
    best = (agg.assign(neg_fpr=-agg["fpr"], neg_c=-agg["contamination"])
            .sort_values(["f1", "neg_fpr", "neg_c"], ascending=False).groupby("candidate").head(1)
            .drop(columns=["neg_fpr", "neg_c"]).sort_values("f1", ascending=False))
    best.to_csv(os.path.join(OUT, "loso_summary.csv"), index=False)
    # notebook selection rule: lowest mean FPR whose mean recall is within 5 points of the main model (A)
    floor = best.loc[best["candidate"] == "A_original (3)", "recall"].iloc[0] - 0.05
    eligible = best[best["recall"] >= floor].sort_values(["fpr", "recall"], ascending=[True, False])
    fig, ax = plt.subplots(figsize=(10, 6))
    b = best.sort_values("fpr_unseen")
    y = np.arange(len(b))
    ax.barh(y - 0.2, b["fpr_unseen"], 0.4, color=C_CPU, label="false alarms on the unseen normal workload")
    ax.barh(y + 0.2, b["recall"], 0.4, color=C_IF, label="attack recall (flood + creep)")
    ax.set_yticks(y, b["candidate"])
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    ax.set_title("Leave-one-normal-scenario-out on development data (mean of 4 folds)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "loso_feature_sets.png"), dpi=130)
    plt.close(fig)
    return best, eligible, floor


def md_table(t):
    t = t.copy()
    for c in t.columns:
        if pd.api.types.is_float_dtype(t[c]):
            t[c] = t[c].map(lambda v: f"{v:.3f}")
    cols = [str(c) for c in t.columns]
    return ("| " + " | ".join([t.index.name or ""] + cols) + " |\n|" + "---|" * (len(cols) + 1) + "\n"
            + "".join("| " + " | ".join([str(i)] + [str(v) for v in r]) + " |\n" for i, r in zip(t.index, t.values)))


def main():
    os.makedirs(OUT, exist_ok=True)
    df = load(DATA)
    h = pd.read_csv(HOLDOUT)
    h = h[h["in_run"] == 1]
    ho = pd.concat([add_features(g) for _, g in h.groupby("run")], ignore_index=True)
    ho = ho.fillna({c: 0 for c in ["net_rx_kbps", "net_tx_kbps", "latency_p95_s"] if c in ho}).reset_index(drop=True)
    print("part 1: SHAP explanations")
    ex = part1(df, ho)
    print("part 2: leave-one-scenario-out (development data only)")
    best, eligible, floor = part2(df)
    rep = ["# SHAP explanation and leave-one-scenario-out check\n",
           "Positive SHAP = pushes toward attack. Part 1 changes nothing; Part 2 uses development data "
           "(training + validation scenarios) only. The test set and holdout were already scored, so a "
           "feature set picked in Part 2 is not independent of them and needs fresh runs for a final number.\n",
           "## Part 1: why the frozen models raise false alarms (normal rows)\n"]
    for e in ex:
        rep += [f"### {e['model']}, {e['split']}\n",
                f"Counts: {e['counts']}. False positives by scenario: {e['fp_by']}\n",
                md_table(e["normal"].round(3)), "\nAttack rows (missed vs caught):\n",
                md_table(e["attack"].round(3)), "\n"]
    rep += ["## Part 2: leave-one-normal-scenario-out (each candidate at its best contamination)\n",
            md_table(best.set_index("candidate").round(3)),
            f"\nSelection rule (from the practice notebook): lowest mean FPR with mean recall >= "
            f"{floor:.3f} (A's recall minus 5 points). Eligible, best first:\n",
            md_table(eligible.set_index("candidate")[["contamination", "f1", "recall", "fpr", "fpr_unseen",
                                                       "worst_fpr_unseen"]].round(3).head(8))]
    open(os.path.join(OUT, "shap_report.md"), "w").write("\n".join(rep))
    print(best.round(3).to_string(index=False))
    print("eligible (best first):")
    print(eligible[["candidate", "contamination", "f1", "recall", "fpr", "fpr_unseen", "worst_fpr_unseen"]]
          .round(3).head(6).to_string(index=False))
    for e in ex:
        print(f"\n== {e['model']} {e['split']} counts {e['counts']} FP by {e['fp_by']}")
        print(e["normal"].round(3).to_string())
        print(e["attack"].round(3).to_string())
    print(f"wrote {OUT}/shap_report.md, shap_fp_vs_tn.png, shap_missed_vs_caught_test.png, loso_*.csv/png")


if __name__ == "__main__":
    main()
