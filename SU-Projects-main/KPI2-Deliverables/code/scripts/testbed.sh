#!/bin/bash
# Testbed for KPI 2 = the normal testbed (deploy/cell.sh) + a UE whose downlink channel can be scripted.
#   testbed.sh start | restart (new gNB and UE only) | stop | status
HERE=$(cd "$(dirname "$0")" && pwd)
CELL=$HERE/../../../../deploy/cell.sh
export UE_CONF=$HERE/../config/ue_kpi2.conf UE_ARGS=--telnetsrv
case ${1:-} in
  start|stop|status) exec "$CELL" "$1" ;;
  restart) "$CELL" stop-ran && exec "$CELL" start ;;
  *) echo "usage: $0 start|restart|stop|status"; exit 2 ;;
esac
