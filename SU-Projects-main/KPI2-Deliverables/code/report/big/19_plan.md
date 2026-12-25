# The plan of the experiments

## The question

> Can our KPI see something that the throughput cannot see?

To answer, we need three things: an equal throughput everywhere, a radio that changes, and tests where **nothing** should happen.

## The five scenarios

| No. | Name | Channel | Traffic | The question |
|--|---|-----|---|------|
| 1 | Static | does not move | 6 Mbit/s | Is the KPI quiet when nothing happens? |
| 2 | Slow fading | ± 5 dB, 10 s | 6 Mbit/s | Does it see a movement that the antenna can follow? |
| 3 | Fast fading | ± 5 dB, 0.4 s | 6 Mbit/s | And a movement that the antenna cannot follow? |
| 4 | MCS blocked | slow fading, but MCS never above 6 | 6 Mbit/s | And if the link does not adapt at all? |
| 5 | More load | does not move | 6, then 10 Mbit/s | Does it stay quiet when only the traffic changes? |

The scenarios 1, 2 and 3 are asked by the subject. We added 4 and 5 to find the limits.

## Before, during, after

Each run has three parts:

| Part | Duration | Why |
|---|---|------|
| Before | 20 s | To know the normal situation |
| During | 40 s | The change |
| After | 20 s | To see if everything comes back to normal |

It is like a medical test: temperature before, during, and after the medicine.

## Tests where nothing should happen

Imagine a smoke alarm that rings all the time. Is it a good alarm? No! A good alarm rings when there is smoke, and **stays quiet** when there is not.

So we need two kinds of tests:

- Tests where the KPI **must** move: slow fading, fast fading.
- Tests where the KPI **must not** move: static, more load.

Many students forget the second kind. Without it, we cannot say that the KPI is specific.

## Why repeat three times?

If you throw a coin once and get "heads", you cannot say "this coin always gives heads". You must repeat.

With three runs, we can calculate:

- the **average** (the middle value),
- the **standard deviation**, written ± (how much the runs differ from each other).

:::: example
"3.11 ± 0.11" means: the average is 3.11 bits, and the different runs are typically 0.11 away from it. The difference between slow (3.11) and fast (1.34) is much bigger than these small variations. So it is real, not luck.
::::

Three runs are enough for big differences like ours. They would not be enough for very small differences.

## The full list of what we did

| Experiment | Runs | Duration of each |
|----|--|---|
| Baseline: maximum speed, perfect channel | 3 | 40 s |
| Static, slow, fast, MCS blocked | 3 of each = 12 | 80 s |
| Seven speeds of fading | 3 | 7 × 22 s |
| More load | 3 | 80 s |
| Cost of the xApp | 4 modes × 5 | 15 s |
| One layer only | 1 | short check |

21 official runs in total, plus the measure of the cost. No run failed.
