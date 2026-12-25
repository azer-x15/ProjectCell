#!/usr/bin/env python3
"""Turns results/raw into tables (results/processed) and plots (results/plots).   Usage: analyze.py [results folder]"""
import csv, json, math, sys, statistics as st
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "results"
RAW, OUT, PLOTS = ROOT / "raw", ROOT / "processed", ROOT / "plots"
W = 10                       # entropy window (s)
SCEN = ["static", "slow", "fast", "frozen", "load"]
NAME = {"static": "Static channel", "slow": "Slow fading (10 s)", "fast": "Fast fading (0.4 s)",
        "frozen": "Slow fading, MCS blocked", "load": "Static channel, more load"}
COLOR = {"static": "#257de0", "slow": "#f47230", "fast": "#00b894", "frozen": "#f2a600", "load": "#ee7fac"}
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
# KPI: column, label, unit, detection threshold (absolute, or relative to the value before the impact)
KPIS = [("entropy_bits", "MCS entropy (KPI 2)", "bit", 0.5, "abs"),
        ("thp_dl_kbps", "DRB.UEThpDl", "Mbit/s", 0.2, "rel"),
        ("prb_tot_dl_pct", "RRU.PrbTotDl", "%", 0.2, "rel"),
        ("rlc_delay_dl_us", "DRB.RlcSduDelayDl", "ms", 0.2, "rel"),
        ("mean_mcs", "Mean MCS (same counter)", "", 1.0, "abs")]
SCALE = {"thp_dl_kbps": 1e-3, "rlc_delay_dl_us": 1e-3}
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "text.color": INK, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True, "lines.linewidth": 2, "savefig.dpi": 200,
                     "xtick.major.size": 0, "ytick.major.size": 0, "axes.titlesize": 10, "axes.titlelocation": "left", "legend.frameon": False})


def read(path):
    with open(path) as f:
        return [{k: (float(v) if v not in ("", None) else math.nan) if k != "phase" else v for k, v in r.items()} for r in csv.DictReader(f)]


class Run:
    def __init__(self, d):
        self.name, self.meta = d.name, json.loads((d / "meta.json").read_text())
        self.kpi, self.gnb, self.chan = read(d / "kpi2.csv"), read(d / "gnb.csv"), read(d / "channel.csv")
        with open(d / "raw_hist.csv") as f:
            rows = list(csv.reader(f))
        self.bins = [int(x.split("mcs")[1]) for x in rows[0][1:]]
        a = np.array(rows[1:], dtype=float)
        self.ht, self.hist = a[:, 0], a[:, 1:]
        self.phase = {p["phase"]: (p["start"], p["end"]) for p in self.meta["phases"]}
        try:
            self.loss = json.loads((d / "iperf.json").read_text())["end"]["sum"].get("lost_percent", math.nan)
        except (ValueError, KeyError):
            self.loss = math.nan

    def values(self, col, a, b):
        return [r[col] * SCALE.get(col, 1) for r in self.kpi if a <= r["epoch_s"] <= b and not math.isnan(r[col])]

    def steady(self, phase):
        a, b = self.phase[phase]
        return a + W + 1, b + 0.2          # the window contains only this phase

    def window_hist(self, a, b):
        return self.hist[(self.ht > a) & (self.ht <= b)].sum(axis=0)


def entropy(h):
    t = h.sum()
    if t <= 0:
        return math.nan
    p = h[h > 0] / t
    return float(-(p * np.log2(p)).sum()) + 0.0


def mean(v):
    return st.fmean(v) if v else math.nan


def ms(v, d=2):
    v = [x for x in v if not math.isnan(x)]
    return "-" if not v else f"{mean(v):.{d}f} ± {st.stdev(v) if len(v) > 1 else 0:.{d}f}"


def table(name, head, rows):
    with open(OUT / f"{name}.csv", "w", newline="") as f:
        csv.writer(f).writerows([head, *rows])
    text = "\n".join(["| " + " | ".join(map(str, r)) + " |" for r in [head, ["---"] * len(head), *rows]])
    (OUT / f"{name}.md").write_text(text + "\n")
    print(f"\n## {name}\n{text}")


def radio_speed(run):
    """Radio seconds simulated per real second (128 frames of 10 ms between two gNB log blocks)."""
    t = [g["epoch_s"] for g in run.gnb]
    return 1.28 * (len(t) - 1) / (t[-1] - t[0]) if len(t) > 2 else math.nan


def detect(run, col, thr, kind):
    """Seconds from the start of the impact to the first of two consecutive reports outside the normal band; None if never."""
    a, b = run.phase["during"]
    ref = run.values(col, a - 8, a)
    if len(ref) < 5:
        return None
    m = mean(ref)
    limit = max(thr if kind == "abs" else thr * abs(m), 3 * st.pstdev(ref))
    pts = [(r["epoch_s"] - a, r[col] * SCALE.get(col, 1)) for r in run.kpi if a < r["epoch_s"] <= b and not math.isnan(r[col])]
    for (t, x), (_, y) in zip(pts, pts[1:]):
        if abs(x - m) > limit and abs(y - m) > limit:
            return t
    return None


def save(fig, name):
    fig.savefig(PLOTS / f"{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def architecture():
    fig, ax = plt.subplots(figsize=(7.2, 2.5)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 36)
    def box(x, y, w, h, title, sub, new=False):
        ax.add_patch(matplotlib.patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3", fc="#e6f0fd" if new else "#f5f5f5", ec=COLOR["static"] if new else AXIS, lw=1.2))
        ax.text(x + w / 2, y + h / 2 + 1.6, title, ha="center", va="center", weight="bold"); ax.text(x + w / 2, y + h / 2 - 2, sub, ha="center", va="center", color=INK2, fontsize=7.5)
    def link(x0, y0, x1, y1, text, dx=0, dy=1.2):
        ax.annotate("", (x1, y1), (x0, y0), arrowprops={"arrowstyle": "<->", "color": INK2, "lw": 1.2})
        ax.text((x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy, text, ha="center", color=INK2, fontsize=7.5)
    box(1, 3, 19, 9, "5G core", "Docker, iperf3"); box(38, 3, 19, 9, "gNB", "OAI nr-softmodem"); box(78, 3, 20, 9, "UE", "OAI nr-uesoftmodem")
    box(38, 24, 19, 9, "nearRT-RIC", "FlexRIC"); box(1, 24, 19, 9, "KPI 2 xApp", "entropy, CSV files", True); box(78, 24, 20, 9, "Channel script", "gain by telnet", True)
    link(20.8, 7.5, 37.2, 7.5, "N2 / N3"); link(57.8, 7.5, 77.2, 7.5, "RFsimulator"); link(47.5, 12.8, 47.5, 23.2, "E2 (KPM)", dx=6.5, dy=-0.8); link(20.8, 28.5, 37.2, 28.5, "E42")
    ax.annotate("", (88, 12.8), (88, 23.2), arrowprops={"arrowstyle": "->", "color": COLOR["static"], "lw": 1.5})
    ax.text(86.5, 17.2, "path loss", color=INK2, fontsize=7.5, ha="right")
    save(fig, "architecture")


def main():
    OUT.mkdir(exist_ok=True); PLOTS.mkdir(exist_ok=True)
    architecture()
    runs = {d.name: Run(d) for d in sorted(RAW.iterdir()) if (d / "meta.json").exists() and not d.name.startswith(("failed", "onelayer"))}
    group = lambda s: [r for n, r in runs.items() if n.rsplit("-", 1)[0] == s]
    scen = [s for s in SCEN if group(s)]

    # 0. Check: the entropy printed live by the xApp = the entropy recomputed here from the raw histograms
    err, n = 0.0, 0
    for r in runs.values():
        for k in r.kpi:
            i = int(np.argmin(abs(r.ht - k["epoch_s"])))
            if not math.isnan(k["entropy_bits"]):
                err, n = max(err, abs(entropy(r.hist[max(0, i - W + 1):i + 1].sum(axis=0)) - k["entropy_bits"])), n + 1
    print(f"xApp against Python: {n} values, largest difference {err:.6f} bit")
    (OUT / "check_entropy.txt").write_text(f"{n} values compared, largest difference {err:.6f} bit (CSV rounding: 0.0001)\n")

    # 1. Baseline
    rows = []
    for r in group("baseline"):
        a, b = r.steady("stable")
        rows.append([r.name, *(f"{mean(r.values(c, a, b)):.2f}" for c, *_ in KPIS), f"{radio_speed(r):.2f}"])
    if rows:
        table("baseline", ["Run", *(f"{l} [{u}]" if u else l for _, l, u, *_ in KPIS), "Radio s per real s"], rows)

    # 2. All runs, then scenarios
    allrows, rows = [], []
    for s in scen:
        d = {c: {p: [] for p in ("before", "during", "after")} for c, *_ in KPIS}
        loss, retx, cqi = [], [], []
        for r in group(s):
            for c, *_ in KPIS:
                for p in d[c]:
                    a, b = r.steady(p)
                    d[c][p].append(mean(r.values(c, a, b)))
            a, b = r.phase["during"]
            g = [x for x in r.gnb if a <= x["epoch_s"] <= b]
            retx.append(100 * (g[-1]["dl_round1"] - g[0]["dl_round1"]) / max(1, g[-1]["dl_round0"] - g[0]["dl_round0"]))
            loss.append(r.loss)
            cqi += [int(x["cqi"]) for x in g if not math.isnan(x["cqi"])]
            for p in ("before", "during", "after"):
                allrows.append([r.name, p, *(f"{d[c][p][-1]:.3f}" for c, *_ in KPIS), f"{retx[-1]:.3f}" if p == "during" else "", f"{r.loss:.3f}"])
        rows.append([NAME[s], len(loss), *(ms(d[c]["during"]) for c, *_ in KPIS), ms(retx), ms(loss), f"{min(cqi)} to {max(cqi)}"])
        for c, l, u, *_ in KPIS[:1]:
            rows[-1].insert(2, f"{ms(d[c]['before'])}")
            rows[-1].append(f"{ms(d[c]['after'])}")
    labels = [f"{l} [{u}]" if u else l for _, l, u, *_ in KPIS]
    table("scenarios", ["Scenario", "Runs", "Entropy before", *labels, "Retransmissions [%]", "Packet loss [%]", "CQI from the UE", "Entropy after"], rows)
    with open(OUT / "all_runs.csv", "w", newline="") as f:
        csv.writer(f).writerows([["run", "phase", *labels, "retransmissions_pct", "iperf_loss_pct"], *allrows])

    v = [radio_speed(r) for s in scen for r in group(s)]
    print(f"\nRadio seconds per real second at 6 Mbit/s: {min(v):.2f} to {max(v):.2f}")

    # 3. Diagnostic power
    rows = []
    for c, l, u, thr, kind in KPIS:
        row = [l]
        for s in scen:
            t = [detect(r, c, thr, kind) for r in group(s)]
            ok = [x for x in t if x is not None]
            row.append(f"{len(ok)}/{len(t)}" + (f", {st.median(ok):.1f} s" if ok else ""))
        rows.append(row)
    table("detection", ["KPI", *(NAME[s] for s in scen)], rows)

    # 4. Window size (offline, from the same raw histograms)
    rows = []
    for w in (1, 2, 5, 10, 20):
        row = [w]
        for s in [x for x in scen if x != "load"]:
            v = []
            for r in group(s):
                a, b = r.phase["during"]
                v += [entropy(r.window_hist(t - w - 0.3, t)) for t in r.ht if a + w + 1 <= t <= b]
            row.append(ms(v))
        rows.append(row)
    table("window_size", ["Window [s]", *(NAME[s] for s in scen if s != "load")], rows)

    # 5. Fading speed
    sweep, rows = group("sweep"), []
    if sweep:
        P = [float(p[1:]) for p in sweep[0].phase]
        res = {T: [] for T in P}
        for r in sweep:
            for p, (a, b) in r.phase.items():
                h = r.window_hist(a + 2, b)
                res[float(p[1:])].append((entropy(h), float((h * np.array(r.bins)).sum() / h.sum()), mean(r.values("thp_dl_kbps", a + 2, b)),
                                          mean(r.values("prb_tot_dl_pct", a + 2, b))))
        rows = [[f"{T:g}", *(ms([x[i] for x in res[T]]) for i in range(4))] for T in P]
        table("fading_speed", ["Period [s]", "Entropy over 20 s [bit]", "Mean MCS", "DRB.UEThpDl [Mbit/s]", "RRU.PrbTotDl [%]"], rows)
        fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.7))
        for ax, i, t in ((axs[0], 0, "MCS entropy [bit]"), (axs[1], 1, "Mean MCS")):
            y = [mean([x[i] for x in res[T]]) for T in P]
            e = [st.stdev([x[i] for x in res[T]]) for T in P]
            ax.errorbar(P, y, e, color=COLOR["static"], marker="o", ms=6, capsize=3)
            ax.set_xscale("log"); ax.set_xticks(P); ax.set_xticklabels([f"{T:g}" for T in P]); ax.minorticks_off()
            ax.set_xlabel("Fading period [s]  (fast → slow)"); ax.set_title(t); ax.set_ylim(0, 1.12 * max(y))
        fig.tight_layout(); save(fig, "fading_speed")

    # 6. Plots
    main4 = [s for s in scen if s != "load"]
    for fname, group_s in (("timeline", [s for s in ("static", "slow", "fast") if s in scen]), ("timeline_blocked", [s for s in ("slow", "frozen") if s in scen])):
        if not group_s:
            continue
        fig, axs = plt.subplots(4, len(group_s), figsize=(2.45 * len(group_s) + 0.6, 6.2), sharex=True, sharey="row", squeeze=False)
        for j, s in enumerate(group_s):
            r = group(s)[0]
            z = r.phase["during"][0]
            axs[0][j].plot([c["epoch_s"] - z for c in r.chan], [-c["ploss_db"] for c in r.chan], color=COLOR[s], lw=0.6 if s == "fast" else 2, drawstyle="steps-post")
            for i, (c, f) in enumerate((("thp_dl_kbps", 1e-3), ("prb_tot_dl_pct", 1), ("entropy_bits", 1)), 1):
                axs[i][j].plot([k["epoch_s"] - z for k in r.kpi], [k[c] * f for k in r.kpi], color=COLOR[s])
            for i in range(4):
                axs[i][j].axvspan(0, r.phase["during"][1] - z, color="#f3f3f3", zorder=0)
            axs[0][j].set_title(NAME[s]); axs[3][j].set_xlabel("Time [s]"); axs[3][j].set_xlim(-18, 59)
        for i, l in enumerate(("Channel gain [dB]", "DRB.UEThpDl\n[Mbit/s]", "RRU.PrbTotDl\n[%]", "MCS entropy\n[bit]")):
            axs[i][0].set_ylabel(l)
        axs[1][0].set_ylim(0, 10); axs[2][0].set_ylim(0, 100); axs[3][0].set_ylim(-0.1, 4)
        fig.align_ylabels(); fig.tight_layout(); save(fig, fname)

    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.3), sharey=True)
    for ax, (c, l, u) in zip(axs, (("thp_dl_kbps", "Throughput", "Mbit/s"), ("prb_tot_dl_pct", "PRB used", "%"), ("entropy_bits", "MCS entropy (KPI 2)", "bit"))):
        for i, s in enumerate(main4):
            v = [mean(r.values(c, *r.steady("during"))) for r in group(s)]
            ax.barh(i, mean(v), height=0.5, color=COLOR[s], xerr=st.stdev(v) if len(v) > 1 else 0, error_kw={"ecolor": INK2, "capsize": 2, "lw": 1})
            ax.text(mean(v) + (st.stdev(v) if len(v) > 1 else 0), i, f"  {mean(v):.1f}", va="center")
        ax.set_yticks(range(len(main4))); ax.set_yticklabels([NAME[s] for s in main4], color=INK); ax.grid(axis="y", visible=False)
        ax.set_title(f"{l} [{u}]"); ax.margins(x=0.22); ax.invert_yaxis() if ax is axs[0] else None
    fig.tight_layout(); save(fig, "comparison")

    # simple versions for report_simple.md (English) and report_simple_fr.md (French)
    for name, easy, titles, comma in (
            ("comparison_simple", ("Stable signal", "Slow changes", "Fast changes"), ("Throughput [Mbit/s]", "Entropy, our KPI [bit]"), "."),
            ("comparison_simple_fr", ("Signal stable", "Variations lentes", "Variations rapides"), ("Débit [Mbit/s]", "Entropie, notre KPI [bit]"), ",")):
        fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.1), sharey=True)
        for ax, c, l in zip(axs, ("thp_dl_kbps", "entropy_bits"), titles):
            for i, k in enumerate(("static", "slow", "fast")):
                v = mean([mean(r.values(c, *r.steady("during"))) for r in group(k)])
                ax.barh(i, v, height=0.5, color=COLOR[k])
                ax.text(v, i, f"  {v:.1f}".replace(".", comma), va="center", fontsize=11, weight="bold")
            ax.set_yticks(range(3)); ax.set_yticklabels(easy, color=INK, fontsize=10)
            ax.set_title(l); ax.set_xticks([]); ax.grid(False); ax.spines["bottom"].set_visible(False); ax.margins(x=0.2)
        axs[0].invert_yaxis(); fig.tight_layout(); save(fig, name)

    fig, axs = plt.subplots(1, len(main4), figsize=(7.2, 2.3), sharey=True)
    for ax, s in zip(axs, main4):
        h = np.zeros(32)
        for r in group(s):
            np.add.at(h, r.bins, r.window_hist(*r.phase["during"]))
        ax.bar(range(29), 100 * h[:29] / h.sum(), width=0.75, color=COLOR[s]); ax.grid(axis="x", visible=False)
        ax.set_title(NAME[s].replace(", ", ",\n").replace(" (", "\n("), fontsize=9); ax.set_xlabel("MCS")
    axs[0].set_ylabel("Share of PRBs [%]"); fig.tight_layout(); save(fig, "histograms")

    # 7. Overhead
    if (RAW / "overhead.csv").exists():
        o, rows = list(csv.DictReader(open(RAW / "overhead.csv"))), []
        for m, l in (("none", "No xApp"), ("std", "Standard KPIs only"), ("all", "Standard KPIs + KPI 2"), ("all1", "Standard KPIs + KPI 2, 1 layer")):
            rows.append([l, *(ms([float(x[c]) for x in o if x["mode"] == m]) for c in list(o[0])[2:])])
        table("overhead", ["Mode", "gNB CPU [%]", "RIC CPU [%]", "xApp CPU [%]", "xApp memory [MB]", "RIC memory [MB]", "E2 traffic [kB/s]", "E2 packets/s"], rows)


if __name__ == "__main__":
    main()
