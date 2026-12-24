#!/bin/bash
# Builds the KPI 2 xApp and runs its unit tests. FlexRIC must already be built (deploy/README.md).
# It reuses the exact compile and link options of FlexRIC's own xapp_kpm_moni; FlexRIC is not modified.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
BUILD=${RIC:-/opt/cell/flexric/build}
OUT=$HERE/build; mkdir -p "$OUT"
gcc -Wall -Wextra -Werror -O2 "$HERE/test_entropy.c" -o "$OUT/test_entropy" -lm
"$OUT/test_entropy"
cd "$BUILD"
flags=$(ninja -t commands xapp_kpm_moni | grep -- '-c .*xapp_kpm_moni\.c$' | grep -oE -- '-(D|I|std=|O)[^ ]+' | sed 's/\\"/"/g' | tr '\n' ' ')
cc $flags -Wall -Wextra -g -I"$BUILD/.." -c "$HERE/xapp_kpi2_mcs_entropy.c" -o "$OUT/xapp.o"
cc -O3 "$OUT/xapp.o" src/xApp/libe42_xapp.a examples/xApp/c/monitor/RRC_MESSAGES/libasn1_nr_rrc.a -pthread -lsctp -ldl -lm -o "$OUT/xapp_kpi2_mcs_entropy"
echo "Built $OUT/xapp_kpi2_mcs_entropy"
