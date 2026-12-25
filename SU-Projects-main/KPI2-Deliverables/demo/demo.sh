#!/bin/bash
# 65 s live demo, easy to record: the channel is stable, then fades, then is stable again.
# Watch H (the entropy) change while the throughput does not. Needs: code/scripts/testbed.sh start
cd "$(dirname "$0")/../code/scripts"
OUT=$(mktemp -d)
./run_experiment.py --out "$OUT" --rate 6M STABLE:20:const,8 FADING:25:sine,8,5,10 STABLE_AGAIN:20:const,8 &
sleep 6
tail -n +1 -F "$OUT/xapp.log" 2>/dev/null | grep --line-buffered "H=" &
wait %1; kill %2 2>/dev/null
echo "Raw data: $OUT"
