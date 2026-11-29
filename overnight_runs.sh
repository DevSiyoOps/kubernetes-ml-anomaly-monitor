#!/bin/bash
# Overnight repeat runs: 3 more full sets (_r2, _r3, _r4), then export at a 15 s step.
#
#   ./overnight_runs.sh --check        # 1-2 min: start/verify the cluster, dry-run, test Prometheus. No load.
#   ./overnight_runs.sh                # the real thing: _r2 _r3 _r4, about 8.4 h
#   ./overnight_runs.sh _r2 _r3        # fewer sets (about 2.8 h each)
#
# Keeps the Mac awake (caffeinate) while it runs. Keep the laptop plugged in with the lid open.
# Everything is logged to 7.5_hour_run_results/overnight_log.txt. A set that fails is logged and
# the next set still runs. Finished runs are never redone (run_scenarios.py skips complete runs),
# so the script can simply be started again after a crash.

#   RESULTS_ROOT=new_scenarios_results SCENARIOS=new ./overnight_runs.sh _r4 _r5   # the 2 added scenarios
#
cd "$(dirname "$0")" || exit 1
export RESULTS_ROOT=${RESULTS_ROOT:-7.5_hour_run_results}
SCENARIOS=${SCENARIOS:-all}             # run_scenarios.py group: all (original 7) or new (the 2 added)
mkdir -p "$RESULTS_ROOT/2_model_input" "$RESULTS_ROOT/3_model_output" "$RESULTS_ROOT/model"   # export_runs.py does not create these
LOG="$RESULTS_ROOT/overnight_log.txt"

if [ -z "$CAFFEINATED" ]; then          # re-run self under caffeinate so the Mac does not sleep
  export CAFFEINATED=1
  exec caffeinate -dims "$0" "$@"
fi

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG"; }
fail() { log "STOP: $*"; exit 1; }

preflight() {
  # on battery, closing the lid sleeps the Mac and freezes the cluster mid-run (lost 11 min on Nov 24)
  for _ in $(seq 1 40); do pmset -g batt | grep -q "AC Power" && break
    log "on battery: plug in the charger (waiting up to 20 min)"; sleep 30; done
  pmset -g batt | grep -q "AC Power" || fail "still on battery after 20 min; plug in and start again"
  log "On AC power"
  if ! docker info >/dev/null 2>&1; then
    log "Docker is not running, starting Docker Desktop"
    open -a Docker
    for _ in $(seq 1 60); do docker info >/dev/null 2>&1 && break; sleep 5; done
    docker info >/dev/null 2>&1 || fail "Docker did not start within 5 minutes"
    log "Docker started; waiting 90 s for the cluster to restart (pod status is stale until then)"
    sleep 90
  fi
  log "Docker is up"
  for _ in $(seq 1 60); do
    kubectl get nodes 2>/dev/null | grep -q " Ready" && break; sleep 5
  done
  kubectl get nodes 2>/dev/null | grep -q " Ready" || fail "kind cluster hpa-lab is not Ready"
  log "Cluster node Ready"
  kubectl rollout status deployment/hpa-app --timeout=300s >/dev/null 2>&1 || fail "hpa-app deployment is not ready"
  # all of monitoring: Prometheus, kube-state-metrics (pod counts), node-exporter, operator
  kubectl -n monitoring wait --for=condition=Ready pod --all --timeout=600s \
    >/dev/null 2>&1 || fail "monitoring pods not ready: $(kubectl -n monitoring get pods --no-headers | awk '$2 !~ /^([0-9]+)\/\1$/ {print $1}')"
  log "hpa-app and all monitoring pods ready"
  req=$(kubectl get deployment hpa-app -o jsonpath='{.spec.template.spec.containers[0].resources.requests.cpu}')
  [ "$req" = "50m" ] || fail "pod CPU request is '$req', expected 50m (the 2.5-hour set used 50m; data would not be comparable)"
  hpa=$(kubectl get hpa hpa-app -o jsonpath='{.spec.minReplicas}-{.spec.maxReplicas}')
  [ "$hpa" = "1-10" ] || fail "HPA min-max is $hpa, expected 1-10"
  log "Pod CPU request 50m, HPA 1-10 pods: same setup as the 2.5-hour set"
  # the HPA needs CPU numbers from metrics-server; <unknown> means it cannot scale
  for _ in $(seq 1 24); do
    kubectl get hpa hpa-app --no-headers 2>/dev/null | grep -q "unknown" || break; sleep 5
  done
  kubectl get hpa hpa-app --no-headers 2>/dev/null | grep -q "unknown" && fail "HPA shows <unknown> CPU (metrics-server not ready)"
  log "HPA reads CPU: $(kubectl get hpa hpa-app --no-headers | awk '{print $3, $4, $5, $6, $7}')"
}

start_port_forward() {
  for _ in 1 2 3 4 5; do
    kubectl port-forward -n monitoring svc/monitoring-kube-prometheus-prometheus 9090:9090 >/dev/null 2>&1 &
    PF_PID=$!
    for _ in $(seq 1 20); do
      curl -sf localhost:9090/-/ready >/dev/null 2>&1 && { log "Prometheus reachable on localhost:9090"; return 0; }
      sleep 1
    done
    kill "$PF_PID" 2>/dev/null; sleep 10
  done
  return 1
}
stop_port_forward() { [ -n "$PF_PID" ] && kill "$PF_PID" 2>/dev/null; }
trap stop_port_forward EXIT

if [ "$1" = "--check" ]; then
  log "=== check only (no load is sent) ==="
  preflight
  python3 -u run_scenarios.py run attack_yoyo --suffix _check --dry-run >/dev/null 2>&1 \
    && log "run_scenarios.py dry-run OK" || fail "run_scenarios.py dry-run failed"
  start_port_forward || fail "Prometheus port-forward did not come up"
  python3 -u export_runs.py --check --step 15 2>&1 | tee -a "$LOG"
  log "=== check passed: ready for ./overnight_runs.sh ==="
  exit 0
fi

SETS=("$@"); [ ${#SETS[@]} -eq 0 ] && SETS=(_r2 _r3 _r4)
log "=== overnight start: scenarios '$SCENARIOS', sets ${SETS[*]}, results in $RESULTS_ROOT ==="
preflight
for s in "${SETS[@]}"; do
  log "--- set $s starting ---"
  if python3 -u run_scenarios.py run $SCENARIOS --suffix "$s" >>"$LOG" 2>&1; then
    log "--- set $s finished ---"
  else
    log "--- set $s FAILED (exit $?), continuing with the next set ---"
    preflight
  fi
done

log "exporting from Prometheus at a 15 s step (same as the 2.5-hour set)"
start_port_forward || fail "Prometheus port-forward did not come up; export later with: RESULTS_ROOT=$RESULTS_ROOT python3 export_runs.py --step 15"
python3 -u export_runs.py --step 15 2>&1 | tee -a "$LOG"
log "=== overnight done. Runs: $(ls "$RESULTS_ROOT/1_prometheus_metrics/raw_runs" | tr '\n' ' ') ==="
