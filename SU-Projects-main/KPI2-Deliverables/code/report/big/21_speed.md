# Two more experiments: the speed and the window

## The speed of the fading

We found that fast fading gives a lower H than slow fading. We explained it with the elevator and the stairs. But an explanation must be **checked**.

If our explanation is right, then:

- when we make the fading faster and faster, the MCS has less and less time to climb;
- so the mean MCS must go **down** slowly;
- and below some speed, H must go down too.

So we tested seven speeds, from very slow (20 s) to very fast (0.2 s), always with the same size of wave.

![Entropy and mean MCS for seven speeds of fading. Mean of 3 runs.](../../results/plots/fading_speed.png){width=100%}

| One wave takes | H (bit) | Mean MCS | PRB used | Throughput |
|---|---|---|---|---|
| 20 s | 2.86 ± 0.06 | 11.9 | 33 % | 6.17 |
| 10 s | 3.13 ± 0.01 | 11.7 | 33 % | 6.17 |
| 5 s | 3.16 ± 0.20 | 11.1 | 36 % | 6.17 |
| 2 s | 2.59 ± 0.15 | 9.8 | 42 % | 6.17 |
| 1 s | 2.17 ± 0.10 | 9.1 | 45 % | 6.17 |
| 0.4 s | 1.32 ± 0.15 | 8.5 | 46 % | 6.17 |
| 0.2 s | 1.02 ± 0.15 | 8.2 | 48 % | 6.17 |

(Here H is computed over 20 seconds, so that even the slowest wave is complete.)

**What we see.**

- The mean MCS goes down regularly: 11.9, 11.7, 11.1, 9.8, 9.1, 8.5, 8.2. Our explanation is confirmed.
- H is highest for waves of 5 to 10 seconds, then it goes down.
- The PRB usage goes up: the waste grows when the antenna cannot follow.
- The throughput is **always** 6.17. Seven different situations, and it sees none of them.

**Why is H a little lower at 20 s than at 10 s?** With a slow wave, the MCS stays longer on the same values at the top and at the bottom of the wave. So these values have a big share, and the variety is a little smaller.

:::: remember
H is not a "speedometer" of the channel. The same H (for example 2.6 or 2.9) can come from a very slow wave or from a medium one. H says how much the **MCS** is spread, and nothing more. Always look at the mean MCS too.
::::

## The size of the window

We already saw this in chapter 13. Here is the full table, with the three main scenarios:

| Window | Static | Slow fading | Fast fading |
|---|---|---|---|
| 1 s | 0.01 ± 0.01 | 1.76 ± 0.80 | 1.25 ± 0.32 |
| 2 s | 0.01 ± 0.01 | 2.15 ± 0.75 | 1.28 ± 0.30 |
| 5 s | 0.01 ± 0.01 | 2.81 ± 0.37 | 1.31 ± 0.27 |
| 10 s | 0.01 ± 0.01 | 3.10 ± 0.21 | 1.33 ± 0.25 |
| 20 s | 0.01 ± 0.00 | 3.13 ± 0.14 | 1.36 ± 0.20 |

**Look at the fast column.** It is almost the same for all the windows. This is logical: a wave of 0.4 s is complete even in a window of 1 s.

**Look at the slow column.** It changes a lot. In 1 second, we see only a small piece of a wave of 10 s. In 10 seconds, we see it all.

**A nice idea for the future.** If we compute H with two windows (1 s and 10 s) at the same time, the comparison could tell if the movement is slow or fast. We did not build this. It is only an idea that comes from the table.

We did not need new experiments for this table. The raw histograms are saved for each second, so we can compute H again with any window.
