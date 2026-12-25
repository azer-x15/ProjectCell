# The results, one test at a time

In this chapter, we look at each test slowly. For each one: what we did, the picture, the numbers, and what we learn.

**How to read the pictures.** Each picture has four lines, one under the other, with the same time:

1. the **channel gain**: high = good signal, low = bad signal (it is the path loss with a minus sign);
2. the **throughput**;
3. the **PRB used**;
4. **our KPI**.

The grey zone is the "during" part. The time 0 is the beginning of this part.

## Test 0: the baseline (maximum speed)

**What we did.** A perfect channel (0 dB), and TCP traffic as fast as possible. No change. We only want to know if the network is healthy.

| Run | Throughput | PRB used | Delay | Mean MCS | H |
|---|---|---|---|---|---|
| 1 | 40.1 Mbit/s | 81 % | 10.8 ms | 23.9 | 0.47 |
| 2 | 41.7 Mbit/s | 84 % | 10.7 ms | 24.0 | 0.27 |
| 3 | 43.5 Mbit/s | 86 % | 11.9 ms | 23.9 | 0.26 |

**What we learn.**

- The network is healthy: about 42 Mbit/s, with a high MCS.
- The three runs are close to each other. The experiment can be repeated.
- H is small but not zero. The MCS is 24 most of the time (about 95 %), but sometimes goes to 23 or 22. This is normal life.
- The delay is about 11 ms, higher than in the other tests, because the queue is always full at maximum speed.

:::: remember
Even a healthy link at full speed is not at zero: the average is up to 0.47, and one single value reached 0.75. In our other tests, at 6 Mbit/s, a quiet link stays below 0.03. So our limit of **0.5 bit** is made for the 6 Mbit/s tests, not for the full speed.
::::

## Test 1: the static channel

**What we did.** Path loss at 8 dB all the time. 6 Mbit/s.

![Static channel, run 1. Everything is flat.](../../results/plots/big_run_static.png){width=92%}

| Second | H | MCS (last second) | Throughput | PRB used |
|--|--|--|--|--|
| 1 | 0.01 | 13.0 | 6.17 | 31 % |
| 5 | 0.00 | 13.0 | 6.15 | 32 % |
| 10 | 0.01 | 13.0 | 6.16 | 32 % |
| 14 | 0.02 | 13.0 | 6.17 | 32 % |

**What we learn.** Nothing moves, and H stays between 0 and 0.02. The alarm is quiet. It is exactly what we want.

**Why not exactly 0?** Sometimes the antenna sends a small number of PRBs with the MCS 14, or another one close to 13. It is less than 1 % of the PRBs. The entropy almost ignores it.

## Test 2: slow fading

**What we did.** The path loss goes up and down between 3 and 13 dB, one wave every 10 seconds.

![Slow fading, run 1. The throughput is flat. The PRB usage makes waves. H goes up and stays high.](../../results/plots/big_run_slow.png){width=92%}

Let us follow the first wave, second by second. These are the real values of run 1:

| Second | MCS of this second | PRB used | Throughput | H (10 s window) | What happens |
|--|--|--|--|--|------|
| 0 | 13.0 | 31 % | 6.18 | 0.01 | All is quiet |
| 1 | 11.6 | 36 % | 6.14 | 0.41 | The signal goes down. The MCS follows |
| 2 | 8.1 | 52 % | 6.21 | 0.98 | Bad signal: more seats are needed |
| 3 | 7.5 | 53 % | 6.14 | 1.47 | The bottom of the wave |
| 4 | 8.1 | 50 % | 6.16 | 1.67 | The signal comes back. The MCS starts the stairs |
| 5 | 11.1 | 40 % | 6.22 | 2.03 | It climbs |
| 6 | 14.5 | 29 % | 6.13 | 2.36 | It climbs |
| 7 | 18.9 | 21 % | 6.15 | 2.72 | Very good signal: few seats |
| 8 | 20.0 | 17 % | 6.16 | 2.89 | The top of the wave |
| 9 | 19.1 | 20 % | 6.15 | 3.03 | It goes down again |
| 10 | 15.1 | 26 % | 6.18 | 3.12 | The window has seen one full wave |

Look at the throughput column: 6.18, 6.14, 6.21, 6.14... It is flat. **The user sees nothing.**

Look at the MCS column: from 7.5 to 20. **The gear changes all the time.**

Look at the PRB column: from 17 % to 53 %. **The effort changes all the time.**

And H climbs from 0 to about 3.

**The average result of the three runs: H = 3.11 ± 0.11 bits.**

**What we learn.** The antenna does a good job. It follows the signal and protects the user. But the link is not stable at all, and only our KPI (and the PRB usage) says it.

:::: warning
**A trap for the average.** The average PRB usage during the slow fading is 33.9 %. In the static test it is 31.3 %. If the engineer looks only at the *average* over the test, the difference is tiny. The waves up and down cancel each other. H does not have this problem.
::::

## Test 3: fast fading

**What we did.** The same wave, 25 times faster: one wave in 0.4 second.

![Fast fading, run 1. The channel moves so fast that the first line looks like a solid block.](../../results/plots/big_run_fast.png){width=92%}

| Second | MCS of this second | PRB used | Throughput | H |
|--|--|--|--|--|
| 0 | 12.5 | 33 % | 6.15 | 0.11 |
| 1 | 8.4 | 46 % | 6.19 | 0.80 |
| 2 | 8.4 | 47 % | 6.17 | 1.16 |
| 3 | 8.3 | 50 % | 6.16 | 1.38 |
| 5 | 8.4 | 47 % | 6.17 | 1.57 |
| 8 | 8.9 | 46 % | 6.17 | 1.60 |
| 10 | 8.5 | 47 % | 6.14 | 1.15 |
| 14 | 8.4 | 47 % | 6.16 | 1.15 |

**The average result of the three runs: H = 1.34 ± 0.22 bits.**

**What we learn.**

- The MCS falls from 13 to about 8.4, **and stays there**. The elevator goes down at each wave, and there is no time to climb the stairs.
- The antenna uses 47 % of the PRBs in place of 31 %. So half more seats, for the same data. It is a **waste**, because the average signal is the same as in the static test.
- H is between the two others. It says: "it moves, but only between a few values."

**Why is H a little higher at the beginning (1.6) than later (1.15)?** During the first 10 seconds, the window contains the old MCS 13 (from before) *and* the new MCS 8 and 9. So there is more variety for a moment. Then the 13 leaves the window.

**Why does H go up again just after the end?** For the same reason. When the fading stops, the MCS climbs back to 13. For a few seconds, the window contains the 8, the 9 and the 13. H goes up to 2.25, then falls to 0. You will see this in your own test. **It is normal.**

## The three together: the main result

![Before, during (grey) and after, for the three first scenarios.](../../results/plots/timeline.png){width=100%}

![Share of the PRBs sent with each MCS, during the change.](../../results/plots/histograms.png){width=100%}

The second picture shows *why* the entropies are different. These are the "bags of balls" of chapter 12:

- **Static**: one single colour. H = 0.
- **Slow**: many colours. H = 3.1.
- **Fast**: two main colours (8 and 9) and a few others. H = 1.3.
- **MCS blocked**: one single colour. H = 0.

## Test 4: the blocked MCS

**What we did.** The same slow fading as in test 2. But the gNB was started with an option: never use an MCS above 6.

![MCS blocked, run 1. The channel moves, but nothing else moves.](../../results/plots/big_run_frozen.png){width=92%}

| | Slow fading, normal | Slow fading, MCS blocked |
|---|---|---|
| Throughput | 6.17 Mbit/s | 6.17 Mbit/s |
| Mean MCS | 11.7 | 6.0 |
| PRB used | 33.9 % | 64.8 % |
| CQI | 6 to 11 | 6 to 11 |
| **H** | **3.11** | **0.00** |

**What we learn.** This is the most important warning of the project.

H = 0, exactly as in the static test. But the situation is completely different:

- The signal **moves** (the CQI goes from 6 to 11).
- The antenna **does not react**.
- It uses **two times more** PRBs than necessary.

If somebody looks only at H, they say "stable link, perfect". It is false.

:::: remember
**H = 0 has two possible meanings**: "nothing moves" or "the antenna does not react". To know which one, look at the **mean MCS**, the **PRB used**, and the **CQI**.
::::

No KPI at all detected the start of the fading in this test. This is a limit, and we say it clearly.

## Test 5: more traffic

**What we did.** A static channel at 8 dB. In the middle, we add a second flow of 4 Mbit/s. So the total goes from 6 to 10 Mbit/s.

![More load, run 1. The throughput and the PRB usage go up. H does not move.](../../results/plots/big_run_load.png){width=92%}

| | 6 Mbit/s | 10 Mbit/s |
|---|---|---|
| Throughput (measured by the gNB) | 6.17 | 10.22 |
| PRB used | 31 % | 51 % |
| Mean MCS | 13.0 | 13.0 |
| **H** | **0.01** | **0.01** |

**What we learn.** H stays at 0. It is right: the radio did not change. The entropy looks at the *shares*, not at the quantity. If you put two times more balls in the bag, but all of the same colour, there is still no surprise.

Now compare with the PRB usage:

| | Fast fading | More load |
|---|---|---|
| PRB used | 47 % | 51 % |
| H | 1.34 | 0.01 |

The PRB usage goes up in both cases. It cannot say why. H says it.

## The big table

| Scenario | Throughput (Mbit/s) | PRB used (%) | Delay (ms) | Mean MCS | **H (bit)** |
|---|---|---|---|--|----|
| Static | 6.16 ± 0.00 | 31.3 ± 0.2 | 1.53 ± 0.05 | 13.0 | **0.01 ± 0.01** |
| Slow fading | 6.17 ± 0.00 | 33.9 ± 0.1 | 1.64 ± 0.05 | 11.7 | **3.11 ± 0.11** |
| Fast fading | 6.17 ± 0.00 | 46.8 ± 0.8 | 1.92 ± 0.06 | 8.5 | **1.34 ± 0.22** |
| MCS blocked | 6.17 ± 0.00 | 64.8 ± 0.6 | 2.22 ± 0.19 | 6.0 | **0.00 ± 0.00** |
| More load | 10.22 ± 0.01 | 50.8 ± 0.4 | 1.86 ± 0.04 | 13.0 | **0.01 ± 0.01** |

No packet was lost and no block was sent twice in these runs.
