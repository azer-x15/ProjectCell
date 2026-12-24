---
title: "MCS Distribution Entropy: a KPI that sees what throughput hides"
---

<div class="cover">CELL, Project 3: Custom KPM Creation & Impact Validation<br>Sorbonne Université<br>Authors: <span class="todo">[names of the group]</span></div>

<div class="key">

**Summary.** We tested three radio channels (stable, slow fading, fast fading) at the same throughput, 6.17 Mbit/s. The throughput KPI shows no difference. Our KPI, the **entropy of the MCS distribution**, gives **0.01, 3.11 and 1.34 bits**. It reacts in 1 to 2 seconds. It does not move when only the traffic load changes. It costs at most 2.2 % of one CPU core.

</div>

# 1. Introduction

## The problem

In 5G, the base station (gNB) chooses a **modulation and coding scheme (MCS)** for each transmission. A high MCS carries many bits but needs a good radio channel. When the channel gets worse, the gNB lowers the MCS and uses more radio resources (PRBs) to send the same data. This is called **link adaptation**.

As long as free PRBs remain, the user gets the same throughput. So an operator who only looks at throughput sees a "stable link", even if the radio channel moves a lot. This is the **blind spot** of this project: *"stable link"* is not the same as *"correctly adapted link"*.

## Our objective

The subject asks us to define one KPI, implement it, and prove that it sees something that the closest standard KPI misses. We chose the second KPI of the subject: **MCS Distribution Entropy**. It measures how much the MCS is spread over different values.

We used the **"Derived KPI"** path: the KPI is computed inside an xApp, from a counter that OAI already sends. The gNB code is not changed.

# 2. Setup

## Testbed

Everything runs on one virtual machine (Ubuntu 24.04, 4 CPUs, 8 GB of memory). The radio is simulated by RFsimulator. The blue boxes are our work.

![Testbed. Blue: developed for this project.](../../results/plots/architecture.png){width=88%}

| Part | Version or value |
|---|---|
| 5G core | OAI v2.0.1, Docker |
| gNB and UE | OpenAirInterface, commit `c5d3ed2` |
| RIC | FlexRIC, commit `fbd9859`, E2AP v2, KPM v2.03 |
| Cell | band 78, 106 PRBs (40 MHz), TDD, 1 antenna, 1 UE |
| Traffic | iperf3, downlink |

## Baseline: does it work?

First, we measured the standard KPIs with saturated TCP traffic on a good and stable channel. We did this three times, for 40 seconds.

| Run | Throughput | PRBs used | RLC delay | Mean MCS | Entropy |
|---|---|---|---|---|---|
| 1 | 40.1 Mbit/s | 81 % | 10.8 ms | 23.9 | 0.47 bit |
| 2 | 41.7 Mbit/s | 84 % | 10.7 ms | 24.0 | 0.27 bit |
| 3 | 43.5 Mbit/s | 86 % | 11.9 ms | 23.9 | 0.26 bit |

The results are close to each other, so the testbed is usable. The entropy is low, but not zero: the MCS stays at 24 about 95 % of the time, but sometimes goes down to 23 or 22.

## Two things to know about the simulator

- **Time is slower.** With our traffic, one real second simulates about 0.48 second of radio. All times in this report are real seconds. For example, a fading period of 0.4 s is about 0.19 s for the radio.
- **Range of the channel.** We tested the path loss from 0 to 22 dB (one run, `results/raw/calibration`). The MCS goes down from 24 to 2 between 0 and 18 dB. At 20 dB and more, the link is lost. We therefore stayed between 3 and 13 dB.

# 3. Design: definition of the KPI

## Formal definition

| Item | Value |
|---|---|
| Source | `CARR.PDSCHMCSDist` (3GPP TS 28.552): number of downlink PRBs sent with each MCS |
| Unit | bit |
| Window | 10 s, sliding, updated every second |
| Scope | per UE |
| Range | 0 to 4.9 bits (29 possible MCS values) |
| Valid if | at least 100 PRBs were used in the window |

<div class="formula">H = − Σ p(m) · log<sub>2</sub> p(m)<br>p(m) = PRBs sent with MCS m / all PRBs, in the last 10 s</div>

**How to read it:** H = 0 means that a single MCS was used. H = 1 is like two MCS used equally. H = 3 is like eight MCS used equally.

We fixed this definition, and the first four test scenarios, before the official experiments. We added two tests after the first results: "more load" and "1 layer" (section 4).

## Why this choice?

- **Why entropy?** The standard counter gives a table of up to 768 numbers. Entropy gives one number that is easy to follow and to compare. It does not depend on the amount of traffic, because it uses shares and not volumes.
- **Why 10 seconds?** We computed the entropy with several windows from the same data. A short window reacts fast, but the value is unstable for slow fading (± 0.80). From 10 s, it is stable.

| Window | Static | Slow fading | Fast fading |
|---|---|---|---|
| 1 s | 0.01 ± 0.01 | 1.76 ± 0.80 | 1.25 ± 0.32 |
| 5 s | 0.01 ± 0.01 | 2.81 ± 0.37 | 1.31 ± 0.27 |
| **10 s** | **0.01 ± 0.01** | **3.10 ± 0.21** | **1.33 ± 0.25** |
| 20 s | 0.01 ± 0.00 | 3.13 ± 0.14 | 1.36 ± 0.20 |

- **Why "per UE" with a cell counter?** OAI counts the MCS for the whole cell. We have exactly one UE, so the cell histogram is the UE histogram. The xApp checks the number of UEs in each report and prints a warning if it is not one.

## Implementation

The xApp is written in C with FlexRIC. Every second, it does the following:

1. It receives the MCS counters and the standard KPIs of the UE.
2. It subtracts the previous counters, because the gNB counters only grow.
3. It adds the result to the 10-second window.
4. It computes the entropy and the mean MCS, and writes one line in a CSV file.

**How we checked it.** The entropy function passes 14 unit tests with results known by hand (for example, two equal MCS give exactly 1 bit). We also recomputed all the values in Python from the raw histograms: 1929 values, with a largest difference of 0.00005 bit (rounding of the file).

**A bug found on the way.** The FlexRIC example `xapp_kpm_moni` reads wrong values when a report contains several distributions, because it uses a wrong index. Our xApp does not have this problem.

# 4. Results

## Experiments

Each run has three parts: 20 s before, 40 s with the impact, 20 s after. Each scenario was run three times, and the gNB and the UE were restarted before each run. The order of the first four scenarios changed each time. A script changes the channel gain up to 50 times per second.

| Scenario | Channel during the impact | Question |
|---|---|---|
| Static | does not move | Is the KPI quiet when nothing happens? |
| Slow fading | ± 5 dB, period 10 s | Does it see a channel that OAI can follow? |
| Fast fading | ± 5 dB, period 0.4 s | And a channel that OAI cannot follow? |
| MCS blocked | slow fading, MCS limited to 6 | And a link that does not adapt? |
| More load | does not move, traffic 6 → 10 Mbit/s | Does it ignore a simple change of traffic? |

The traffic is a constant 6 Mbit/s (UDP), which the channel can always carry. This is how we get an **equal average throughput**, as the subject asks.

## Main result: same throughput, different entropy

![Same throughput in all cases, but a different entropy. Mean of 3 runs; the small bars show the standard deviation.](../../results/plots/comparison.png){width=100%}

| Scenario | Throughput (Mbit/s) | PRBs used (%) | Mean MCS | **Entropy (bit)** |
|---|---|---|---|---|
| Static | 6.16 ± 0.00 | 31.3 ± 0.2 | 13.0 | **0.01 ± 0.01** |
| Slow fading | 6.17 ± 0.00 | 33.9 ± 0.1 | 11.7 | **3.11 ± 0.11** |
| Fast fading | 6.17 ± 0.00 | 46.8 ± 0.8 | 8.5 | **1.34 ± 0.22** |
| MCS blocked | 6.17 ± 0.00 | 64.8 ± 0.6 | 6.0 | **0.00 ± 0.00** |
| More load | 10.22 ± 0.01 | 50.8 ± 0.4 | 13.0 | **0.01 ± 0.01** |

There was no lost packet and no retransmission in any of these runs. In the first four scenarios, the throughput KPI sees nothing. The delay changes by less than 1 ms, so the user would not notice.

![Before, during (grey) and after the impact. The throughput stays flat; the entropy follows the impact.](../../results/plots/timeline.png){width=76%}

The entropy rises when the fading starts and goes back to zero about 10 s after it ends. This is the time needed to empty the window.

## Why these values?

![Share of the PRBs sent with each MCS, during the impact.](../../results/plots/histograms.png){width=92%}

- **Static:** one MCS (13), so the entropy is zero.
- **Slow fading:** the gNB follows the channel, between MCS 6 and 20. Many MCS are used, so the entropy is high.
- **Fast fading:** one could expect a higher entropy, but it is **lower**. The OAI code explains it. The MCS can go **down at once** when the UE reports a bad channel, but it goes **up by only one step** about every 100 ms of radio time. If the channel changes too fast, the MCS stays near the bottom, at 8 or 9.

We checked this explanation by changing only the fading speed:

![Entropy and mean MCS against the fading period. Mean of 3 runs.](../../results/plots/fading_speed.png){width=88%}

The faster the fading, the lower the mean MCS: the gNB has less and less time to go up. The throughput was 6.17 Mbit/s at every point.

## Comparison with the standard KPIs

A KPI "detects" an impact when two reports in a row leave its normal range. The limits are 0.5 bit for the entropy, 1 for the mean MCS, and 20 % for the other KPIs (or 3 standard deviations, if larger). The table shows the number of runs where the impact was detected, and the median time.

| KPI | Static | Slow fading | Fast fading | More load |
|---|---|---|---|---|
| **MCS entropy (ours)** | 0/3 | **3/3, 2.2 s** | **3/3, 1.2 s** | **0/3** |
| Throughput, `DRB.UEThpDl` | 0/3 | 0/3 | 0/3 | 3/3, 1.1 s |
| PRBs used, `RRU.PrbTotDl` | 0/3 | 3/3, 2.2 s | 3/3, 1.2 s | 3/3, 1.1 s |
| Delay, `DRB.RlcSduDelayDl` | 0/3 | 1/3, 12.1 s | 1/3, 1.2 s | 2/3, 12.6 s |
| Mean MCS (same counter) | 0/3 | 3/3, 3.2 s | 3/3, 2.2 s | 0/3 |

With a blocked MCS, no KPI detected the fading (0/3 for all): see section 5.

| Question of the subject | Against throughput (closest KPI) | Against PRBs used |
|---|---|---|
| **Earlier?** | Yes: 1 to 2 s, against never | No: same time |
| **Sharper?** | Yes: 0 to 3 bits, against no change | For slow fading, yes: the average PRB use changes by only 3 points |
| **More specific?** | Yes | Yes: with more load, the PRB use goes from 31 to 51 %, almost like fast fading (47 %), while the entropy stays at 0.01 bit |

We chose `DRB.UEThpDl` as the closest standard KPI, because it is the one used to say that a link is "stable". We also compared with `RRU.PrbTotDl`, because we want to be honest: **this KPI also sees the fading.** But it cannot say why it moved. More PRBs can mean a worse channel or just more traffic. The entropy separates these two cases.

## Overhead

We measured each case five times for 15 s, with the same traffic.

| Case | gNB CPU | xApp CPU | xApp memory | E2 traffic |
|---|---|---|---|---|
| No xApp | 38.8 ± 0.8 % | - | - | 0.0 kB/s |
| Standard KPIs only | 39.1 ± 0.5 % | 0.1 % | 9.7 MB | 0.4 kB/s |
| Standard KPIs + our KPI, 8 layers | 39.6 ± 0.9 % | 2.2 % | 11.6 MB | 11.2 kB/s |
| Standard KPIs + our KPI, 1 layer | 39.7 ± 0.3 % | 0.4 % | 10.1 MB | 2.0 kB/s |

CPU values are in percent of one core.

- **gNB:** less than 1 point of difference, which is about the variation between two measurements. The gNB already keeps this counter.
- **xApp:** at most 2.2 % of one CPU core, and 2 MB more memory than with the standard KPIs only.
- **E2 traffic:** the full counter has 768 values (8 layers × 3 tables × 32 MCS), so the traffic grows from 0.4 to 11.2 kB/s. Our cell uses only one layer. If the xApp asks for one layer only (`KPI2_LAYERS=1`), the traffic falls to 2.0 kB/s. We checked this mode with one slow fading run: the entropy is the same (3.11 bits).

**Is it worth it?** Yes: for 2 kB/s and less than 1 % of a core, the operator gets information that the throughput does not give.

# 5. Failure-mode analysis

## Where the KPI can mislead

**A zero has two meanings.** With a blocked MCS, the entropy is 0, exactly as with a static channel. But the channel was moving: the UE reported a CQI from 6 to 11, against 8 to 9 with the static channel. So entropy alone does not say if the link is *good*. It says if the MCS *moves*. It must be read with the channel quality:

| Channel (CQI) | Entropy | Meaning |
|---|---|---|
| stable | near 0 | stable link |
| moving | high | the link adapts |
| moving | low, with a low mean MCS | the adaptation is too slow |
| moving | 0 | the adaptation is blocked |

![Same channel, same throughput. Left: normal link adaptation. Right: MCS blocked.](../../results/plots/timeline_blocked.png){width=50%}

**Other limits:**

- **Several UEs.** The OAI counter mixes all UEs. Two stable UEs with different MCS would give a non-zero entropy. A per-UE counter in the gNB would be needed.
- **No traffic, no value.** The KPI needs data to be sent.
- **Memory of 10 s.** After an impact, the KPI needs 10 s to go back to normal. After the fast fading, it even rises for a few seconds, because the MCS climbs back from 8 to 13.
- **Very deep fading.** Above 20 dB of path loss the link is lost, and other KPIs show it better.

## What broke during the project

| Problem | Cause | Solution |
|---|---|---|
| Traffic stopped for 1-2 s at random | The core network (UPF) and the radio threads shared CPU 0 | gNB and UE moved to CPUs 1 to 3: no more loss |
| The simulator was almost frozen | Real-time threads got 0.7 % of the CPU instead of 70 % | Wrong kernel setting corrected at start |
| The UE did not get an IP address | Old options in the configuration files | Files updated for the current OAI |

The first problem is important for the method: before we fixed it, the "equal throughput" was false.

# 6. Discussion

## What we learned

- A flat throughput does not prove that the radio link is quiet. The gNB hides the problem by using more PRBs, until no PRB is left.
- "More movement gives more entropy" is not true. The entropy shows the movement of the **MCS**, not of the channel. This is why it can also show an adaptation that is too slow.
- A KPI must be tested when nothing happens, and with another type of change (here, the load). Without these tests, we could not say that it is specific.

## Limits of our tests

- One UE, one simulated cell, and simple sine fading. Real channels are less regular.
- The throughput is equal because we fix the traffic. We did not test equal throughput with saturated traffic.
- Three runs per scenario: enough to see large effects like ours, not small ones.

## What we would do differently

- Add a per-UE MCS counter in the gNB, to support several UEs.
- Put the CQI in the same xApp, to separate "stable" from "blocked" automatically.
- Check the traffic without any impact first. We would have found the CPU problem earlier.

## Conclusion

The MCS entropy sees changes of the radio link that the throughput does not show at all. It is as fast as the PRB usage, but it is not disturbed by the traffic load. It is cheap and needs no change in the gNB. It should be read together with the channel quality, because a value of zero can mean "stable" or "blocked".

# 7. Reproducibility statement

The code, the raw data and the exact versions are in the project folder. As root, with the testbed installed (see `deploy/README.md`):

```bash
cd /ProjetCell/SU-Projects-main/KPI2-Deliverables
code/xapp/build.sh                      # unit tests and build
code/scripts/testbed.sh start           # core, RIC, gNB, UE

# main result only, 2 minutes
cd code/scripts
./run_experiment.py --out /tmp/slow --rate 6M \
    before:20:const,8 during:40:sine,8,5,10 after:20:const,8

# all the experiments, about 50 minutes, then tables and figures
./campaign.sh /tmp/kpi2/raw
./analyze.py /tmp/kpi2
```

| What | Where |
|---|---|
| Formal definition | `KPI_DEFINITION.md` |
| xApp, unit tests, experiment scripts | `code/xapp/`, `code/scripts/` |
| Raw data of each run; logs and versions | `results/raw/`, `results/logs/` |
| Tables and figures of this report | `results/processed/`, `results/plots/` |
| Requirements and evidence | `TRACEABILITY.md` |

# References

1. CELL Semester Projects, Project 3, Sorbonne Université.
2. 3GPP TS 28.552, *5G performance measurements*.
3. O-RAN, *E2 Service Model (E2SM) KPM*, v2.03.
4. OpenAirInterface: `https://gitlab.eurecom.fr/oai/openairinterface5g`
5. FlexRIC: `https://gitlab.eurecom.fr/mosaic5g/flexric`
6. Project tutorial: `https://github.com/teo-tsou/SU-Projects`
