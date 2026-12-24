#!/usr/bin/env python3
"""Cost of the KPI: CPU and memory of each program, and E2 traffic, in four modes under the same 6 Mbit/s traffic:
  none  no xApp       std  standard per-UE KPIs only       all  standard KPIs + CARR.PDSCHMCSDist + entropy
  all1  same as all, but only 1 layer requested (KPI2_LAYERS=1): 96 counters instead of 768
Usage: measure_overhead.py OUT.csv [repetitions] [seconds per measurement]"""
import csv, os, re, subprocess, sys, time
from pathlib import Path
from run_experiment import XAPP, SERVER, ue_ip, link_ok

out, reps, secs = Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 3, int(sys.argv[3]) if len(sys.argv) > 3 else 15
MODES = ("none", "std", "all", "all1")
TICK = os.sysconf("SC_CLK_TCK")
pid = {n: open(f"/opt/cell/run/{n}.pid").read().strip() for n in ("gnb", "ric")}


def cpu(p):
    a = open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()
    return (int(a[11]) + int(a[12])) / TICK


def rss(p):
    return int(re.search(r"VmRSS:\s+(\d+)", open(f"/proc/{p}/status").read())[1]) / 1024


ip = ue_ip()
if not link_ok(ip):
    raise SystemExit("The radio link does not work: run testbed.sh restart")
subprocess.run("docker exec oai-ext-dn pkill -x iperf3; docker exec -d oai-ext-dn iperf3 -s", shell=True, capture_output=True)
time.sleep(1)
total = int(reps * 4 * (secs + 7) + 10)
traffic = subprocess.Popen(["iperf3", "-c", SERVER, "-B", ip, "-R", "-u", "-b", "6M", "-l", "1300", "-t", str(total)], stdout=subprocess.DEVNULL)
time.sleep(4)
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow("rep mode gnb_cpu_pct ric_cpu_pct xapp_cpu_pct xapp_rss_mb ric_rss_mb e2_kbytes_per_s e2_packets_per_s".split())
    for rep in range(reps):
        for mode in MODES[rep % 4:] + MODES[:rep % 4]:
            x = None
            if mode != "none":
                x = subprocess.Popen([str(XAPP)], env=dict(os.environ, KPI2_MODE="std" if mode == "std" else "all", KPI2_LAYERS="1" if mode == "all1" else "8", XAPP_DURATION=str(secs + 5)), stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
            time.sleep(4)
            # E2 link between gNB and RIC: SCTP port 36421 on the loopback interface
            cap = subprocess.Popen(["tcpdump", "-i", "lo", "-nn", "-q", "-e", "sctp port 36421"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            time.sleep(0.5)
            ps = dict(pid, **({"xapp": x.pid} if x else {}))
            c0, t0 = {k: cpu(p) for k, p in ps.items()}, time.time()
            time.sleep(secs)
            c1, dt = {k: cpu(p) for k, p in ps.items()}, time.time() - t0
            mem = {k: rss(p) for k, p in ps.items()}
            cap.terminate()
            sizes = [int(m[1]) for l in cap.communicate()[0].splitlines() if (m := re.search(r"length (\d+):", l))]
            pct = {k: 100 * (c1[k] - c0[k]) / dt for k in ps}
            w.writerow([rep + 1, mode, *(f"{pct[k]:.3f}" if k in pct else 0 for k in ("gnb", "ric", "xapp")),
                        f"{mem.get('xapp', 0):.1f}", f"{mem['ric']:.1f}", f"{sum(sizes) / dt / 1000:.3f}", f"{len(sizes) / dt:.2f}"])
            f.flush()
            if x:
                x.wait(timeout=20)
traffic.terminate()
print("saved", out)
