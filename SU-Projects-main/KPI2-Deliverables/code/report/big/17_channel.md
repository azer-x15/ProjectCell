# How we control the radio channel

## The remote control of the radio

To test our KPI, we need to move the radio signal when we want. In real life it is impossible: you cannot ask the rain to start at 10:05. In the simulator, it is easy.

The phone program has a small door: a **telnet server** on the port 9091. Telnet is a very old and simple way to send text orders to a program. The order that we use is:

```
channelmod modify 0 ploss 8.00
```

It means: "Take the channel model number 0, and put its path loss at 8 dB."

Our Python scripts send this order for you. When the signal must move, they send it up to **50 times per second**, each time with a slightly different value.

## Path loss and MCS: the calibration

Before the real tests, we had to know our "road". Which path loss gives which MCS? We tried several values, 10 seconds each, with the maximum traffic.

![Calibration: the MCS chosen by the antenna for each path loss (one run).](../../results/plots/big_calibration.png){width=88%}

| Path loss | MCS | Throughput at full speed | Comment |
|---|---|---|----|
| 0 dB | 24 | about 44 Mbit/s | The best |
| 4 dB | 20 | up to 37 Mbit/s | Very good |
| 8 dB | 13 | up to 20 Mbit/s | Our centre |
| 12 dB | 8 | about 12 Mbit/s | Weak |
| 14 dB | 5 to 6 | about 8 Mbit/s | |
| 16 dB | 3 to 4 | about 6 Mbit/s | Just enough for our 6 Mbit/s |
| 18 dB | 2 | about 3 Mbit/s | Not enough for 6 Mbit/s |
| 20 dB | - | 0 | The phone is lost |

(Data: `results/raw/calibration`. The values were read a few seconds after each change, so the highest ones were sometimes still climbing.)

## Why between 3 and 13 dB?

Our tests move the path loss between **3 and 13 dB**, around the centre 8 dB. This choice has two reasons:

1. At 13 dB, the antenna can still carry about 10 Mbit/s. We send only 6. So the throughput **can always stay the same**. This is the condition of the project: equal throughput.
2. It is far from 20 dB, where the phone is lost.

:::: remember
If we had used a worse signal, the throughput would have fallen, and everybody would see the problem. There would be no blind spot to show. The blind spot exists only when there are free seats in the bus.
::::

## The shapes of the channel

| Name | What the path loss does | Command for you |
|---|-----|-----|
| Stable | Stays at 8 dB | `set_channel.py stable` |
| Slow fading | 8 + 5 × sine, one wave in 10 s | `set_channel.py slow` |
| Fast fading | 8 + 5 × sine, one wave in 0.4 s | `set_channel.py fast` |
| Any value | Stays at the value that you give | `set_channel.py 12` |

## Same average, different movement

Look at this carefully. In the slow and in the fast test, the path loss has:

- the same **average** (8 dB),
- the same **minimum** (3 dB) and **maximum** (13 dB),
- the same **shape** (a sine).

Only the **speed** changes. So if the result is different, the only possible reason is the speed.

This is how a good experiment works: *change one thing, keep everything else the same.*
