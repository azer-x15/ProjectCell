#!/bin/bash
# Start / stop / check the KPM-monitoring testbed described in SU-Projects-main/README.md
#   cell.sh start | stop | stop-ran (UE and gNB only) | status | kpm [seconds]
# Unlike the README, "--sa" is not passed: current OAI removed it (standalone is the default).
# Order matters: core -> nearRT-RIC -> gNB -> UE. One UE, no network namespace.
set -u
PROJ=$(cd "$(dirname "$0")/../SU-Projects-main" && pwd)
OAI=${OAI:-/opt/cell/openairinterface5g/cmake_targets/ran_build/build}
RIC=${RIC:-/opt/cell/flexric/build}
RUN=${RUN:-/opt/cell/run}
SWAP=${SWAP:-/swapfile-cell}
GNB_CONF=${GNB_CONF:-$PROJ/confs/gnb.sa.band78.fr1.106PRB.usrpb210.conf}
UE_CONF=${UE_CONF:-$PROJ/confs/ue.conf}
CORE="mysql oai-nrf oai-udr oai-udm oai-ausf oai-amf oai-smf oai-upf oai-ext-dn"
# oai-upf is pinned to CPU 0 with a lower real-time priority (84) than the gNB and UE threads (97). If they share
# CPU 0, downlink traffic stops for 1-2 s at random, so the gNB and UE get the other CPUs.
RAN_CPUS=${RAN_CPUS:-1-$(($(nproc) - 1))}
mkdir -p "$RUN"
LAUNCHED=""

die() { echo "ERROR: $*" >&2; exit 1; }
alive() { [ -s "$RUN/$1.pid" ] && kill -0 "$(cat "$RUN/$1.pid")" 2>/dev/null; }

# wait_for <seconds> <description> <command...>
wait_for() {
  local t=$1 what=$2; shift 2
  for ((i = 0; i < t; i++)); do
    "$@" >/dev/null 2>&1 && { echo "  ok: $what (${i}s)"; return 0; }
    for n in $LAUNCHED; do alive "$n" || die "$n exited, see $RUN/$n.log"; done
    sleep 1
  done
  return 1
}

# launch <name> <workdir> <command...>
launch() {
  local n=$1 d=$2; shift 2
  alive "$n" && { echo "  $n already running"; return; }
  [ -f "$RUN/$n.log" ] && mv "$RUN/$n.log" "$RUN/$n.prev.log"
  (cd "$d" && exec setsid nohup stdbuf -oL "$@" >"$RUN/$n.log" 2>&1 </dev/null) &
  echo $! >"$RUN/$n.pid"
  LAUNCHED="$LAUNCHED $n"
}

# Each program runs in its own process group (setsid). Wait until all of it is gone, else its ports stay busy.
group_gone() { ! ps -o stat= -g "$1" | grep -qv '^Z'; }
halt() {
  local n=$1 p; p=$(cat "$RUN/$n.pid" 2>/dev/null) || return 0
  if ! group_gone "$p"; then
    kill -INT "$p" 2>/dev/null
    for _ in $(seq 10); do group_gone "$p" && break; sleep 1; done
    if ! group_gone "$p"; then
      echo "  $n did not stop on SIGINT, killing"; kill -KILL -- "-$p" 2>/dev/null
      for _ in $(seq 20); do group_gone "$p" && break; sleep 1; done
      group_gone "$p" || die "$n (pid $p) is still running"
    fi
  fi
  rm -f "$RUN/$n.pid"; echo "  $n stopped"
}

core_healthy() {
  for c in $CORE; do [ "$(docker inspect -f '{{.State.Health.Status}}' "$c" 2>/dev/null)" = healthy ] || return 1; done
}
ue_ip() { ip -4 -o addr show oaitun_ue1 2>/dev/null | awk '{sub("/.*","",$4); print $4}'; }

start() {
  [ "$(id -u)" = 0 ] || die "run as root"
  if [ -f "$SWAP" ] && ! swapon --show=NAME --noheadings | grep -qx "$SWAP"; then swapon "$SWAP"; fi
  modprobe sctp
  # oai-upf v2.0.1 is an AddressSanitizer build: with 32 bits, about 1 start in 4 crashes with
  # "AddressSanitizer:DEADLYSIGNAL" (exit 139). See the FlexRIC README, section 2.2. Not persistent.
  [ "$(sysctl -n vm.mmap_rnd_bits)" -le 28 ] || sysctl -qw vm.mmap_rnd_bits=28
  # The VM's own lab file asks for 7000/10000 us (70% CPU for real-time threads), but at boot the kernel refuses
  # the period (shorter than the default runtime) and accepts the runtime: 0.7%, which freezes OAI. Apply it again.
  local rt=/etc/sysctl.d/90-oai-lab-rt.conf
  if [ -f $rt ] && [ "$(sysctl -n kernel.sched_rt_period_us)" != "$(awk -F'[ =]+' '/^kernel.sched_rt_period_us/{print $2}' $rt)" ]; then
    sysctl -qw "kernel.sched_rt_period_us=$(awk -F'[ =]+' '/^kernel.sched_rt_period_us/{print $2}' $rt)" || die "cannot set real-time period"
  fi
  echo "[1/4] core network"
  (cd "$PROJ/cn" && docker compose up -d) >"$RUN/core.log" 2>&1 || die "docker compose failed, see $RUN/core.log"
  wait_for "${CORE_TIMEOUT:-900}" "9 containers healthy" core_healthy || die "core not healthy: docker ps -a"
  echo "[2/4] nearRT-RIC"
  launch ric "$RIC/examples/ric" ./nearRT-RIC
  wait_for 20 "RIC listening on SCTP 36421" sh -c "ss -lnA sctp | grep -q :36421" || die "see $RUN/ric.log"
  echo "[3/4] gNB"
  launch gnb "$OAI" taskset -c "$RAN_CPUS" ./nr-softmodem -O "$GNB_CONF" --rfsim -E ${GNB_ARGS:-}
  wait_for 60 "RFsim server on TCP 4043" sh -c "ss -lnt | grep -q :4043" || die "see $RUN/gnb.log"
  wait_for 30 "E2 setup with RIC" grep -q "E2 SETUP RESPONSE rx" "$RUN/gnb.log" || die "no E2 setup, see $RUN/gnb.log"
  echo "[4/4] UE"
  launch ue "$OAI" taskset -c "$RAN_CPUS" env LD_LIBRARY_PATH=. ./nr-uesoftmodem -O "$UE_CONF" --rfsim -E \
    -r 106 --numerology 1 --band 78 -C 3619200000 --rfsimulator.[0].serveraddr 127.0.0.1 ${UE_ARGS:-}
  wait_for 90 "PDU session on oaitun_ue1" sh -c "ip -4 addr show oaitun_ue1 | grep -q inet" || die "UE has no IP, see $RUN/ue.log"
  echo "Ready. UE IP: $(ue_ip)"
}

# "stop" keeps the containers, so MySQL does not repeat its slow first-time initialisation
stop() {
  halt ue; halt gnb; halt ric
  (cd "$PROJ/cn" && docker compose stop) >>"$RUN/core.log" 2>&1 && echo "  core stopped"
}

status() {
  local rc=0
  docker ps -a --format '{{.Names}}\t{{.Status}}' | sort
  for n in ric gnb ue; do if alive $n; then echo "$n	running (pid $(cat "$RUN/$n.pid"))"; else echo "$n	NOT running"; rc=1; fi; done
  core_healthy || rc=1
  local a; a=$(ue_ip); echo "UE IP	${a:-none}"
  if [ -n "$a" ] && ping -c 3 -W 2 -I oaitun_ue1 192.168.70.135 >/dev/null; then echo "ping UE -> ext-dn	ok"; else echo "ping UE -> ext-dn	FAILED"; rc=1; fi
  return $rc
}

case ${1:-} in
  start) start ;;
  stop) stop ;;
  stop-ran) halt ue; halt gnb ;;
  status) status ;;
  kpm) XAPP_DURATION=${2:-20} "$RIC/examples/xApp/c/monitor/xapp_kpm_moni" ;;
  *) echo "usage: $0 start|stop|stop-ran|status|kpm [seconds]"; exit 2 ;;
esac
