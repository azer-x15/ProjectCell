#!/usr/bin/env python3
"""Run one KPI 2 experiment: scripted channel + iperf3 downlink + KPI 2 xApp + gNB statistics.

A scenario is a list of phases  name:seconds:profile  where profile is one of
  const,P                 path loss P dB
  sine,MEAN,AMP,PERIOD    P = MEAN + AMP * sin(2 pi t / PERIOD)
  square,LOW,HIGH,PERIOD  half of the period at LOW, half at HIGH
Example:
  ./run_experiment.py --out ../../results/raw/test --rate 10M before:30:const,0 during:60:sine,10,4,20 after:30:const,0

Files written in --out:
  kpi2.csv  xApp output      raw_hist.csv  PRB per MCS of each report     channel.csv  path loss applied
  gnb.csv   gNB log (MCS, BLER, CQI: reference)     iperf.json     xapp.log     meta.json
All times are epoch seconds of this machine.
"""
import argparse, csv, json, math, os, re, subprocess, threading, time
from pathlib import Path
from channel import Channel

HERE = Path(__file__).resolve().parent
XAPP = HERE.parent / "xapp/build/xapp_kpi2_mcs_entropy"
GNB_LOG = "/opt/cell/run/gnb.log"
SERVER, DT = "192.168.70.135", 0.02
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def profile(spec):
    kind, *a = spec.split(",")
    a = [float(x) for x in a]
    if kind == "const":
        return lambda t: a[0]
    if kind == "sine":
        return lambda t: a[0] + a[1] * math.sin(2 * math.pi * t / a[2])
    if kind == "square":
        return lambda t: a[0] if (t % a[2]) < a[2] / 2 else a[1]
    raise SystemExit(f"unknown profile {spec}")


def follow_gnb_log(path, stop):
    """Copy the scheduler statistics printed by the gNB every 128 frames, with a time stamp."""
    with open(GNB_LOG, errors="replace") as log, open(path, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow("epoch_s frame cqi dl_round0 dl_round1 dl_round2 dl_round3 dl_errors dl_bler dl_mcs".split())
        log.seek(0, os.SEEK_END)
        frame = cqi = ""
        while not stop.is_set():
            line = log.readline()
            if not line:
                time.sleep(0.02)
                continue
            line = ANSI.sub("", line)
            if m := re.search(r"Frame\.Slot (\d+)\.", line):
                frame = m[1]
            elif m := re.search(r"CSI \[CQI (\d+)", line):
                cqi = m[1]
            elif m := re.search(r"dlsch_rounds (\d+)/(\d+)/(\d+)/(\d+), dlsch_errors (\d+).*?BLER ([\d.]+) MCS \(\d+\) (\d+)", line):
                out.writerow([f"{time.time():.3f}", frame, cqi, *m.groups()])
                f.flush()


def ue_ip():
    txt = subprocess.run("ip -4 -o addr show oaitun_ue1", shell=True, capture_output=True, text=True).stdout
    m = re.search(r"inet ([\d.]+)", txt)
    if not m:
        raise SystemExit("The UE has no IP address: run code/scripts/testbed.sh start")
    return m[1]


def link_ok(ip):
    return subprocess.run(["ping", "-c", "3", "-i", "0.3", "-W", "2", "-I", ip, SERVER], capture_output=True).returncode == 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("phases", nargs="+")
    p.add_argument("--out", required=True)
    p.add_argument("--rate", default="tcp", help="iperf3 UDP rate such as 10M, 'tcp' (saturated), or 'none'")
    p.add_argument("--extra", default="", help="PHASE:RATE, a second UDP flow only during that phase, e.g. during:4M")
    p.add_argument("--period", type=int, default=1000, help="KPM report period (ms)")
    p.add_argument("--window", type=int, default=10, help="entropy window (number of reports)")
    p.add_argument("--note", default="")
    a = p.parse_args()
    phases = []
    for s in a.phases:
        name, sec, spec = s.split(":")
        phases.append((name, float(sec), spec, profile(spec)))
    total = sum(x[1] for x in phases)
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    ip = ue_ip()

    ch = Channel()
    ch.set_ploss(0)
    time.sleep(0.5)
    if not link_ok(ip):
        raise SystemExit("The radio link does not work: run code/scripts/testbed.sh restart")
    ch.set_ploss(phases[0][3](0))
    subprocess.run("docker exec oai-ext-dn pkill -x iperf3; docker exec -d oai-ext-dn iperf3 -s", shell=True, capture_output=True)
    time.sleep(1)
    stop = threading.Event()
    threading.Thread(target=follow_gnb_log, args=(out / "gnb.csv", stop), daemon=True).start()
    env = dict(os.environ, KPI2_PERIOD_MS=str(a.period), KPI2_WINDOW=str(a.window), KPI2_CSV=str(out / "kpi2.csv"),
               KPI2_RAW=str(out / "raw_hist.csv"), XAPP_DURATION=str(int(total + 8)))
    procs = []
    if a.rate != "none":
        cmd = ["iperf3", "-c", SERVER, "-B", ip, "-R", "-t", str(int(total + 6)), "-i", "1", "-J", "--logfile", str(out / "iperf.json")]
        (out / "iperf.json").unlink(missing_ok=True)
        if a.rate != "tcp":
            cmd += ["-u", "-b", a.rate, "-l", "1300"]
        procs.append(subprocess.Popen(cmd))
    procs.append(subprocess.Popen([str(XAPP)], env=env, stdout=open(out / "xapp.log", "w"), stderr=subprocess.STDOUT))
    time.sleep(4)  # traffic and subscriptions are running before the first phase

    marks = []
    with open(out / "channel.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["epoch_s", "phase", "ploss_db"])
        for name, sec, spec, fn in phases:
            t0 = time.time()
            marks.append({"phase": name, "profile": spec, "start": t0, "end": t0 + sec})
            print(f"{name}: {spec} for {sec:.0f} s", flush=True)
            if a.extra.split(":")[0] == name:
                subprocess.run(["docker", "exec", "-d", "oai-ext-dn", "iperf3", "-s", "-1", "-p", "5202"])
                time.sleep(0.5)
                procs.append(subprocess.Popen(["iperf3", "-c", SERVER, "-p", "5202", "-B", ip, "-R", "-u", "-l", "1300", "-b", a.extra.split(":")[1],
                                               "-t", str(int(sec - 1))], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
                t0 = time.time()
            last, k = None, 0
            while (t := k * DT) < sec:
                v = round(fn(t), 2)
                if v != last:
                    ch.set_ploss(v)
                    w.writerow([f"{time.time():.4f}", name, v])
                    last = v
                k += 1
                time.sleep(max(0, t0 + k * DT - time.time()))
        w.writerow([f"{time.time():.4f}", "end", last])
    ch.set_ploss(0)
    for q in procs:
        try:
            q.wait(timeout=12)
        except subprocess.TimeoutExpired:
            q.kill()
            q.wait()
            print("WARNING: had to kill", q.args[0])
    stop.set()
    ch.close()
    alive = link_ok(ip)
    if not alive:
        print("WARNING: the radio link is lost at the end of this run")
    meta = {"rate": a.rate, "extra": a.extra, "period_ms": a.period, "window": a.window, "note": a.note, "phases": marks,
            "exit_codes": [[Path(q.args[0]).name, q.returncode] for q in procs], "update_interval_s": DT, "link_ok_at_end": alive}
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    print("saved", out)


if __name__ == "__main__":
    main()
