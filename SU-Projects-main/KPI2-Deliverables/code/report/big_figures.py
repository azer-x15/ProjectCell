#!/usr/bin/env python3
"""Drawings and appendix tables of big_report.pdf. Uses only the saved data in results/ (no experiment is started)."""
import csv, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import analyze as A
from analyze import plt, matplotlib, COLOR, INK, INK2, GRID, AXIS, RAW, Run

BLUE, ORANGE, GREEN = COLOR["static"], COLOR["slow"], COLOR["fast"]
LB, LG = "#e6f0fd", "#f5f5f5"
plt.rcParams["savefig.dpi"] = 150


def save(fig, name):
    A.save(fig, "big_" + name)


def canvas(w, h, xmax=100, ymax=40):
    fig, ax = plt.subplots(figsize=(w, h)); ax.axis("off"); ax.set_xlim(-1, xmax + 1); ax.set_ylim(0, ymax)
    return fig, ax


def box(ax, x, y, w, h, title, sub="", ours=False, size=9):
    ax.add_patch(matplotlib.patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4", fc=LB if ours else LG, ec=BLUE if ours else AXIS, lw=1.2))
    n = sub.count("\n") + 1 if sub else 0
    ax.text(x + w / 2, y + h / 2 + (1.5 * n if n else 0), title, ha="center", va="center", weight="bold", fontsize=size)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 1.9, sub, ha="center", va="center", color=INK2, fontsize=size - 1.5)


def arrow(ax, a, b, text="", dy=1.2, dx=0, both=False, color=INK2, ha="center"):
    ax.annotate("", b, a, arrowprops={"arrowstyle": "<->" if both else "->", "color": color, "lw": 1.4})
    if text:
        ax.text((a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + dy, text, ha=ha, color=INK2, fontsize=7.5)


def characters():
    fig, ax = canvas(7.2, 1.9, ymax=24)
    for x, t, s in ((1, "Phone", "UE"), (28, "Antenna", "gNB"), (55, "Core", "5GC"), (82, "Internet", "data network")):
        box(ax, x, 8, 16, 9, t, s, size=10)
    arrow(ax, (18, 12.5), (27, 12.5), "radio", both=True, color=BLUE)
    arrow(ax, (45, 12.5), (54, 12.5), "cable", both=True); arrow(ax, (72, 12.5), (81, 12.5), "cable", both=True)
    ax.text(22.5, 3, "difficult part:\nour KPI looks here", ha="center", color=INK2, fontsize=8)
    save(fig, "characters")


def fading():
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.2), sharey=True)
    for ax, T, end, c, t in ((axs[0], 10, 20, ORANGE, "Slow fading: one wave = 10 s"), (axs[1], 0.4, 2, GREEN, "Fast fading: one wave = 0.4 s")):
        x = np.linspace(0, end, 800); ax.plot(x, -(8 + 5 * np.sin(2 * np.pi * x / T)), color=c)
        ax.set_title(t); ax.set_xlabel("Time [s]")
    axs[0].set_ylabel("Signal [dB]\n(higher is better)"); fig.tight_layout(); save(fig, "fading")


def grid():
    fig, ax = plt.subplots(figsize=(7.2, 2.5))
    rng = np.random.default_rng(3)
    for s in range(20):
        ul = s % 10 in (8, 9)
        n = int(rng.integers(3, 6))
        for p in range(12):
            c = "#d9d9d9" if ul else (BLUE if p < n else LG)
            ax.add_patch(plt.Rectangle((s, p), 0.9, 0.86, fc=c, ec="white"))
    ax.set_xlim(-0.2, 20); ax.set_ylim(-0.2, 12); ax.grid(False); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xlabel("Time → (20 slots of 0.5 ms = 1 frame of 10 ms)"); ax.set_ylabel("Frequency →\n(PRBs)")
    ax.text(9, 12.3, "upload", ha="center", color=INK2, fontsize=8); ax.text(19, 12.3, "upload", ha="center", color=INK2, fontsize=8)
    ax.text(4, 12.3, "download", ha="center", color=INK2, fontsize=8); ax.text(14, 12.3, "download", ha="center", color=INK2, fontsize=8)
    save(fig, "grid")


def prb_check():
    fig, ax = plt.subplots(figsize=(6, 2.6))
    lab, calc, meas = ["MCS 20", "MCS 8", "MCS 6"], [18, 51, 68], [17.5, 51.5, 64.8]
    for i, (a, b) in enumerate(zip(calc, meas)):
        ax.barh(i - 0.19, a, 0.34, color="#c2c2c2", label="calculated from the MCS table" if i == 0 else None)
        ax.barh(i + 0.19, b, 0.34, color=BLUE, label="measured" if i == 0 else None)
        ax.text(a + 1, i - 0.19, f"{a}", va="center"); ax.text(b + 1, i + 0.19, f"{b:g}", va="center")
    ax.set_yticks(range(3)); ax.set_yticklabels(lab, color=INK); ax.invert_yaxis(); ax.grid(axis="y", visible=False)
    ax.set_xlabel("PRB used [%] for 6 Mbit/s"); ax.set_xlim(0, 80); ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.2), ncol=2)
    save(fig, "prb_check")


def stairs():
    fig, ax = plt.subplots(figsize=(6.6, 2.7))
    cap = [20] * 6 + [8] * 6 + [20] * 18
    m, out = 20, []
    for c in cap:
        m = min(m + 1, c); out.append(m)
    x = np.arange(len(cap)) * 0.1
    ax.step(x, cap, where="post", color=INK2, ls="--", lw=1.4); ax.step(x, out, where="post", color=BLUE)
    ax.text(0.64, 14.5, "elevator\ndown", color=INK); ax.text(1.95, 13, "stairs up:\n+1 every 0.1 s", color=INK)
    ax.text(1.25, 20.5, "maximum given by the CQI", color=INK2, fontsize=8)
    ax.set_ylim(0, 23); ax.set_xlabel("Radio time [s]"); ax.set_ylabel("MCS"); save(fig, "stairs")


def e2():
    fig, ax = canvas(7.2, 1.7, ymax=22)
    box(ax, 1, 7, 15, 9, "gNB", "counts"); box(ax, 42.5, 7, 15, 9, "RIC", "passes on"); box(ax, 84, 7, 15, 9, "xApp", "computes H", True)
    for x0, x1, n in ((17, 41.5, "E2"), (58.5, 83, "E42")):
        arrow(ax, (x1, 9.5), (x0, 9.5), f"{n}: please send me...", dy=-3.4); arrow(ax, (x0, 13.5), (x1, 13.5), f"{n}: numbers, every second")
    save(fig, "e2")


def start():
    fig, ax = canvas(7.2, 1.5, ymax=18)
    for i, (t, s) in enumerate((("0. Linux", "settings"), ("1. Core", "9 containers"), ("2. RIC", "control tower"), ("3. gNB", "antenna"), ("4. UE", "phone"))):
        box(ax, 1 + 20.5 * i, 5, 15, 8, t, s)
        if i < 4:
            arrow(ax, (17 + 20.5 * i, 9), (20.8 + 20.5 * i, 9))
    save(fig, "start")


def cpu():
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 1.9))
    for ax, t, rows in ((axs[0], "Before: CPU 0 is shared", [("UPF +\ngNB, UE", "#fbd3bf"), ("gNB, UE", LG), ("gNB, UE", LG), ("gNB, UE", LG)]),
                        (axs[1], "After: CPU 0 is free for the UPF", [("UPF", LB), ("gNB, UE", LG), ("gNB, UE", LG), ("gNB, UE", LG)])):
        ax.axis("off"); ax.set_xlim(0, 4); ax.set_ylim(0, 1.6); ax.set_title(t)
        for i, (s, c) in enumerate(rows):
            ax.add_patch(plt.Rectangle((i + 0.05, 0.35), 0.9, 0.85, fc=c, ec=AXIS)); ax.text(i + 0.5, 0.77, s, ha="center", va="center", fontsize=8)
            ax.text(i + 0.5, 0.15, f"CPU {i}", ha="center", color=INK2, fontsize=8)
    save(fig, "cpu")


def bags():
    pal = [BLUE, ORANGE, GREEN, COLOR["frozen"], COLOR["load"], "#7a5cd6", "#8c8c8c", "#4aa3a3"]
    fig, axs = plt.subplots(1, 4, figsize=(7.2, 2.1))
    for ax, n, h in zip(axs, (1, 2, 4, 8), (0, 1, 2, 3)):
        ax.axis("off"); ax.set_xlim(-0.6, 3.6); ax.set_ylim(-0.6, 4.6); ax.set_aspect("equal")
        for i in range(16):
            ax.add_patch(plt.Circle((i % 4, i // 4), 0.42, fc=pal[i % n if n < 8 else (i % 4 + 4 * (i // 4 % 2))], ec="white"))
        ax.set_title(f"{n} colour{'s' if n > 1 else ''}\nH = {h} bit{'s' if h > 1 else ''}", loc="center")
    fig.tight_layout(); save(fig, "bags")


def counter():
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.3))
    d = np.array([25.5, 25.4, 25.6, 25.5, 40, 41, 30, 25.5]); c = 5000 + np.concatenate([[0], np.cumsum(d)])
    axs[0].step(range(9), c, where="post", color=INK2); axs[0].plot(range(9), c, "o", color=INK2, ms=5); axs[0].set_title("The counter (thousands of PRBs)")
    axs[1].bar(range(1, 9), d, 0.6, color=BLUE); axs[1].set_title("New − old (thousands of PRBs)")
    for ax in axs:
        ax.set_xlabel("Report number")
    fig.text(0.5, -0.05, "Example with invented numbers", ha="center", color=INK2, fontsize=8); fig.tight_layout(); save(fig, "counter")


def window():
    fig, ax = canvas(7.2, 1.9, xmax=15, ymax=6)
    for row, (y, t) in enumerate(((3.6, "now"), (1.0, "1 s later"))):
        for i in range(13):
            inside = row <= i - 1 < 10 + row
            ax.add_patch(plt.Rectangle((1.8 + i, y), 0.9, 1, fc=BLUE if inside else LG, ec=AXIS))
            ax.text(2.25 + i, y + 0.5, str(i + 1), ha="center", va="center", color="white" if inside else INK2, fontsize=8)
        ax.text(0, y + 0.5, t, va="center", fontsize=9)
    ax.text(8.2, 5.2, "each square = 1 second.   Blue = in the window (10 seconds)", ha="center", color=INK2, fontsize=8)
    save(fig, "window")


def before_after():
    fig, ax = canvas(7.2, 2.2, ymax=30)
    ax.text(22, 27, "Before", ha="center", weight="bold"); ax.text(76, 27, "After", ha="center", weight="bold")
    box(ax, 1, 11, 13, 9, "gNB", "counters"); box(ax, 23, 11, 22, 9, "Standard KPIs", "throughput, PRB")
    arrow(ax, (15, 15.5), (22, 15.5))
    box(ax, 53, 11, 14, 9, "gNB", "not changed"); box(ax, 77, 17, 22, 8, "Standard KPIs", "throughput, PRB"); box(ax, 77, 3, 22, 9, "Our KPI", "MCS entropy", True)
    arrow(ax, (68, 17), (76, 21)); arrow(ax, (68, 14), (76, 8), color=BLUE); ax.plot([48.5, 48.5], [2, 28], color=GRID, lw=1)
    save(fig, "before_after")


def pipeline():
    fig, ax = canvas(7.2, 2.3, ymax=32)
    s = [("1. Receive", "768 counters"), ("2. Add layers", "96 boxes"), ("3. Subtract", "new − old"), ("4. Window", "last 10 s"), ("5. Histogram", "sum of 10 s"), ("6. Compute", "H, mean MCS"), ("7. Show, save", "screen, CSV")]
    for i, (t, u) in enumerate(s):
        x, y = (1 + 25.5 * i, 19) if i < 4 else (1 + 25.5 * (i - 4), 3)
        box(ax, x, y, 20, 9, t, u, True)
        if i not in (3, 6):
            arrow(ax, (x + 21, y + 4.5), (x + 25, y + 4.5))
    ax.plot([87.5, 87.5, 11, 11], [18, 15.3, 15.3, 15.3], color=INK2, lw=1.4); arrow(ax, (11, 15.4), (11, 12.8)); save(fig, "pipeline")


def calibration():
    ch = [(float(r["epoch_s"]), float(r["ploss_db"])) for r in csv.DictReader(open(RAW / "calibration/channel.csv"))]
    k = list(csv.DictReader(open(RAW / "calibration/kpi2.csv"))); x, y = [], []
    for (t, p), (e, _) in zip(ch, ch[1:]):
        v = [float(r["mean_mcs_1report"]) for r in k if t + 4 <= float(r["epoch_s"]) < e and r["mean_mcs_1report"]]
        if v and p < 20:
            x.append(p); y.append(v[-1])
    fig, ax = plt.subplots(figsize=(6, 2.8)); ax.axvspan(3, 13, color="#f3f3f3", zorder=0); ax.plot(x, y, "o-", color=BLUE, ms=7)
    for a, b in zip(x, y):
        ax.text(a + 0.3, b + 0.8, f"{b:.0f}", color=INK)
    ax.text(8, 1.2, "range used in our tests", ha="center", color=INK2, fontsize=8)
    ax.set_xlabel("Path loss [dB]   (right = worse signal)"); ax.set_ylabel("MCS"); ax.set_ylim(0, 27); ax.set_xlim(-0.8, 19.5); save(fig, "calibration")


def runs():
    for s in ("static", "slow", "fast", "frozen", "load"):
        r = Run(RAW / f"{s}-1"); z, e = r.phase["during"]
        fig, axs = plt.subplots(4, 1, figsize=(6.6, 5.4), sharex=True)
        axs[0].plot([c["epoch_s"] - z for c in r.chan], [-c["ploss_db"] for c in r.chan], color=COLOR[s], lw=0.6 if s == "fast" else 2, drawstyle="steps-post")
        for ax, (c, f) in zip(axs[1:], (("thp_dl_kbps", 1e-3), ("prb_tot_dl_pct", 1), ("entropy_bits", 1))):
            ax.plot([k["epoch_s"] - z for k in r.kpi], [k[c] * f for k in r.kpi], color=COLOR[s])
        for ax, l, lim in zip(axs, ("Channel gain\n[dB]", "Throughput\n[Mbit/s]", "PRB used\n[%]", "Entropy H\n[bit]"), ((-14, -2), (0, 12), (0, 100), (-0.1, 4))):
            ax.axvspan(0, e - z, color="#f3f3f3", zorder=0); ax.set_ylabel(l); ax.set_ylim(*lim)
        axs[3].set_xlim(-18, 59); axs[3].set_xlabel("Time [s]"); fig.align_ylabels(); fig.tight_layout(); save(fig, f"run_{s}")


def overhead():
    o = list(csv.DictReader(open(RAW / "overhead.csv"))); names = (("std", "Standard KPIs"), ("all", "+ our KPI, 8 layers"), ("all1", "+ our KPI, 1 layer"))
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 1.9), sharey=True)
    for ax, c, t in ((axs[0], "xapp_cpu_pct", "CPU of the xApp [% of one processor]"), (axs[1], "e2_kbytes_per_s", "E2 traffic [kB/s]")):
        for i, (m, n) in enumerate(names):
            v = A.mean([float(r[c]) for r in o if r["mode"] == m]); ax.barh(i, v, 0.5, color=BLUE if m != "std" else "#c2c2c2"); ax.text(v, i, f"  {v:.1f}", va="center")
        ax.set_title(t, fontsize=9); ax.set_yticks(range(3)); ax.set_yticklabels([n for _, n in names], color=INK); ax.grid(axis="y", visible=False); ax.margins(x=0.2)
    axs[0].invert_yaxis(); fig.tight_layout(); save(fig, "overhead")


def terminals():
    fig, ax = canvas(7.2, 3.2, ymax=46)
    for x, y, t, s, o in ((1, 25, "Terminal 1: server", "iperf3 -s\nstart it, leave it", False), (52, 25, "Terminal 2: channel", "set_channel.py slow\nYOU CHANGE THIS", True),
                          (1, 2, "Terminal 3: traffic", "iperf3 -c ... -R -u -b 6M\nstart it, leave it", False), (52, 2, "Terminal 4: our KPI", "H=3.07 bit | throughput=6.17\nYOU WATCH THIS", True)):
        box(ax, x, y, 46, 17, t, s, o, size=10)
    save(fig, "terminals")


def decision():
    fig, ax = canvas(7.2, 3.6, ymax=52)
    q = lambda x, y, t: (ax.add_patch(matplotlib.patches.FancyBboxPatch((x, y), 22, 7, boxstyle="round,pad=0.4", fc="white", ec=INK2, lw=1.2)), ax.text(x + 11, y + 3.5, t, ha="center", va="center", weight="bold", fontsize=8.5))
    a = lambda x, y, t, w=22: (ax.add_patch(matplotlib.patches.FancyBboxPatch((x, y), w, 8, boxstyle="round,pad=0.4", fc=LB, ec=BLUE, lw=1)), ax.text(x + w / 2, y + 4, t, ha="center", va="center", fontsize=8))
    q(39, 43, "Is H near 0?")
    q(9, 25, "MCS normal?"); q(68, 25, "MCS low?")
    arrow(ax, (38, 45), (21, 33), "yes", dx=-3); arrow(ax, (62, 45), (79, 33), "no", dx=3)
    a(0, 4, "Quiet link (PRB up:\nmore traffic)", 22); a(26.5, 4, "Weak or blocked:\nlook at PRB, CQI", 21)
    a(53, 4, "The signal moves,\nthe antenna follows", 21); a(77.5, 4, "The signal is too fast\nfor the antenna", 21)
    arrow(ax, (17, 24), (10.5, 13), "yes", dx=-3); arrow(ax, (25, 24), (36, 13), "no", dx=3)
    arrow(ax, (75, 24), (64, 13), "no", dx=-3); arrow(ax, (83, 24), (89, 13), "yes", dx=3)
    save(fig, "decision")


def appendix():
    """Second-by-second tables (Markdown) from the first run of each scenario."""
    out = []
    for s, t in (("slow", "Slow fading, run 1"), ("fast", "Fast fading, run 1"), ("load", "More load, run 1")):
        r = Run(RAW / f"{s}-1"); z, e = r.phase["during"]
        out.append(f"\n## {t}\n\n| Second | Phase | H, 10 s (bit) | H, last second (bit) | MCS, last second | Throughput (Mbit/s) | PRB used (%) | Delay (ms) |\n|" + "---|" * 8)
        for k in r.kpi:
            x = k["epoch_s"] - z
            if -8 <= x <= e - z + 16 and not math.isnan(k["entropy_bits"]):
                p = "before" if x < 0 else "during" if x <= e - z else "after"
                out.append(f"| {x:.0f} | {p} | {k['entropy_bits']:.2f} | {k['entropy_1report_bits']:.2f} | {k['mean_mcs_1report']:.1f} | {k['thp_dl_kbps'] / 1000:.2f} | {k['prb_tot_dl_pct']:.0f} | {k['rlc_delay_dl_us'] / 1000:.1f} |")
    print("\n".join(out))


if __name__ == "__main__":
    for f in (characters, fading, grid, prb_check, stairs, e2, start, cpu, bags, counter, window, before_after, pipeline, calibration, runs, overhead, terminals, decision):
        f()
    appendix()
