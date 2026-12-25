---
title: "MCS Entropy, explained simply"
---

<div class="cover">CELL, Project 3, KPI 2 (short and simple version of the report)<br>Sorbonne Université<br>Authors: <span class="todo">[names of the group]</span></div>

<div class="key">

**In one sentence:** the internet speed of a phone can look perfectly stable while its radio signal is moving a lot; we built a number that shows it.

</div>

# 1. The problem

A phone receives data from an antenna. The radio signal is sometimes good and sometimes bad.

The antenna adapts all the time. It is like a **car on a road with hills**:

| Car | 5G network | Name |
|---|---|---|
| Speed of the car | Speed of the download | **Throughput** |
| Gear | How much data is packed in each transmission | **MCS** (0 to 28) |
| Work of the engine | How much of the radio resource is used | **PRB used** |

On a hill, the driver changes gear and the engine works more, but the car keeps the **same speed**. If you only look at the speed, you do not see the hills.

It is the same in 5G. If we only look at the throughput, we do not see that the radio signal is moving. This is the "blind spot" that we want to show.

# 2. Our idea

We look at the **gears**: does the antenna always use the same MCS, or many different ones?

The number that measures this is called **entropy**. Its unit is the **bit**.

| Entropy | Meaning |
|---|---|
| **0 bit** | Always the same MCS |
| **1 bit** | Like 2 MCS, used equally |
| **3 bits** | Like 8 MCS, used equally: the MCS moves a lot |

We compute it every second, with the data of the last 10 seconds. The antenna already counts how often it uses each MCS. We wrote a small program (an "xApp") that reads this counter and computes the entropy. We did not change the antenna.

# 3. What we did

We used a complete 5G network that runs on one computer: a core network, an antenna, a phone and a controller. The radio is simulated, so we can make the signal better or worse when we want.

The phone always downloads at the same speed. We changed only the radio signal:

- **Stable:** the signal does not move.
- **Slow changes:** good, bad, good, bad... every 10 seconds.
- **Fast changes:** the same, but every 0.4 second.

We did each test three times.

# 4. What we found

![The speed is the same in the three tests. Our KPI is different each time.](../../results/plots/comparison_simple.png){width=100%}

**The throughput sees nothing. Our KPI sees the difference in 1 to 2 seconds.**

**Why are fast changes lower than slow changes?** The antenna can lower the MCS at once, but it raises it only step by step. When the signal changes too fast, the antenna has no time to go up again. It stays on a low MCS. So the MCS moves less.

**What if there is just more traffic?** We also tried 10 Mbit/s with a stable signal. The entropy stayed at 0. This is good: our KPI reacts to the radio signal, not to the traffic.

# 5. What our KPI cannot do

- **0 does not always mean "good".** It only means that the MCS does not move. The MCS can also be blocked, or always very low. So we must also look at the MCS and at the quality of the signal.
- **It is not faster than every other KPI.** The "PRB used" also sees the changes, at the same time. But it also moves when there is more traffic, so it does not tell us the reason.
- **We tested one phone, in a simulator.** With several phones, the counter mixes them all.

# 6. Is it expensive?

No. The program uses about 2 % of one processor core and about 12 MB of memory.

# 7. Conclusion

A stable speed does not prove that the radio signal is stable. The MCS entropy shows what the speed hides. It is simple, cheap, and works without changing the antenna. It must be read together with the MCS and the signal quality.

*All the numbers come from our own measurements. The full version, with all the details, is `report.pdf`. To try it yourself, see the folder `guide/`.*
