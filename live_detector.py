#!/usr/bin/env python3
"""Live check: every 15 s, score the current cluster state with the trained Isolation Forest.

  python3 live_detector.py                                   # main model: 3 features (A_original)
  python3 live_detector.py --model 7.5_hour_run_results/model/isolation_forest_B_extended.joblib   # 7 features

Needs the Prometheus port-forward:
  kubectl port-forward -n monitoring svc/monitoring-kube-prometheus-prometheus 9090:9090

The 7-feature model has 2 features that look back 5 minutes (pod changes and CPU spread). So each
check pulls the last 5 minutes from Prometheus at a 15 s step and builds the features with the
same code that built the training data (export_runs.fetch + evaluate.add_features), then scores
the newest row. Right after start-up the 5-minute window is only partly filled if the cluster
was just started.
"""
import argparse
import time
from datetime import datetime

import joblib
import requests

from evaluate import add_features
from export_runs import PROM, fetch

STEP_S = 15            # same as the training data
HISTORY_S = 300        # the 5-minute rolling features


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", default="7.5_hour_run_results/model/isolation_forest_A_original.joblib")
    p.add_argument("--every", type=float, default=15, help="seconds between checks")
    args = p.parse_args()

    bundle = joblib.load(args.model)
    model, feats = bundle["model"], bundle["features"]
    print(f"Loaded {args.model}: {len(feats)} features, contamination {bundle['contamination']:g}, "
          f"trained on {', '.join(bundle['trained_on'])} ({bundle['saved']})")
    print(f"Prometheus: {PROM}. Checking every {args.every:g} s. Ctrl+C to stop.\n")

    while True:
        now = datetime.now().strftime("%H:%M:%S")
        try:
            end = time.time()
            df = fetch(end - HISTORY_S, end, STEP_S)
            df["run"] = "live"
            df = add_features(df.dropna(subset=["cpu_utilization"]))
            if df.empty:
                print(f"[{now}] no CPU data yet from Prometheus")
            else:
                row = df.iloc[[-1]][feats].fillna(0)
                attack = model.predict(row)[0] == -1
                score = -model.score_samples(row)[0]
                r = row.iloc[0]
                info = (f"pods {r['replicas']:>2.0f} | CPU {r['cpu_utilization']:>6.1f}% | "
                        f"req/s {r['request_rate']:>5.1f} | CPU/req {r['cpu_per_request']:>5.2f} | "
                        f"p95 {r['latency_p95_s']:.2f}s | weirdness {score:.2f}")
                print(f"{'ANOMALY' if attack else 'normal '} [{now}] {info}")
        except requests.ConnectionError:
            print(f"[{now}] cannot reach Prometheus at {PROM}: is the port-forward running?")
        except (requests.HTTPError, RuntimeError, KeyError) as e:
            print(f"[{now}] error: {e}")
        time.sleep(args.every)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nstopped")
