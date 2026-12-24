#!/bin/bash
# All official KPI 2 experiments, about 50 minutes. A finished run is not repeated, so it can be restarted.
#   campaign.sh [results folder]
set -u
cd "$(dirname "$0")"
OUT=$(realpath -m "${1:-../../results/raw}"); mkdir -p "$OUT"
SLOW=sine,8,5,10; FAST=sine,8,5,0.4; FIXED=const,8

run() { # name, gNB options, iperf3 rate, phases...
  local name=$1 gnb=$2 rate=$3; shift 3
  [ -f "$OUT/$name/meta.json" ] && { echo "== $name already done"; return; }
  for try in 1 2 3; do
    echo "== $name (try $try) $(date +%T)"
    # fresh gNB and UE for every run, so that runs are independent
    GNB_ARGS=$gnb ./testbed.sh restart | tail -1
    ./run_experiment.py --out "$OUT/$name" --rate "$rate" "$@" | tail -1
    grep -q '"link_ok_at_end": true' "$OUT/$name/meta.json" 2>/dev/null && return
    mv "$OUT/$name" "$OUT/failed-$name-$try" 2>/dev/null
  done
  echo "!! $name FAILED"
}
scenario() { # name, repetition
  case $1 in
    static) run static-$2 "" 6M before:20:$FIXED during:40:$FIXED after:20:$FIXED ;;
    slow)   run slow-$2   "" 6M before:20:$FIXED during:40:$SLOW  after:20:$FIXED ;;
    fast)   run fast-$2   "" 6M before:20:$FIXED during:40:$FAST  after:20:$FIXED ;;
    frozen) run frozen-$2 "--MACRLCs.[0].dl_max_mcs 6" 6M before:20:$FIXED during:40:$SLOW after:20:$FIXED ;;
  esac
}
# E1 baseline: saturated TCP downlink, stable and good channel
for r in 1 2 3; do run baseline-$r "" tcp stable:40:const,0; done
# E2 + E3: the order changes at each repetition
for s in static slow fast frozen; do scenario $s 1; done
for s in fast frozen static slow; do scenario $s 2; done
for s in frozen slow fast static; do scenario $s 3; done
# E4: entropy against the speed of the fading
for r in 1 2 3; do
  run sweep-$r "" 6M $(for T in 20 10 5 2 1 0.4 0.2; do echo "T$T:22:sine,8,5,$T"; done)
done
# E5: more load on a stable channel (6 -> 10 Mbit/s): the entropy must not move
for r in 1 2 3; do run load-$r "" 6M before:20:$FIXED during:40:$FIXED after:20:$FIXED --extra during:4M; done
# E6: overhead
[ -f "$OUT/overhead.csv" ] || { ./testbed.sh restart | tail -1; ./measure_overhead.py "$OUT/overhead.csv" 5 15; }
echo "CAMPAIGN END $(date +%T)"
