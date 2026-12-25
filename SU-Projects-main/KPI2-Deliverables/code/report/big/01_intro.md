# The whole project in five minutes

## The story

Imagine that you drive a car on a road with hills. You want to keep the same speed: 50 km/h.

When the road goes up, you change gear and you press the pedal harder. When the road goes down, you change gear again and you press less. Your speed is always 50 km/h.

Now imagine a friend who sits in the back and sees **only the speed**. What does your friend say? "The road is flat!" It is wrong. The road has many hills. But the speed hides them.

This is exactly our project:

| In the car | In the 5G network |
|------|------|
| The road with hills | The radio signal, which gets better and worse |
| The speed | The throughput (speed of the download) |
| The gear | The MCS |
| The effort of the engine | The number of PRBs used |
| The friend in the back | An engineer who looks only at the throughput |

The engineer sees a flat throughput and says: "This link is stable." But the radio signal is moving all the time. The engineer has a **blind spot**: something important that nobody sees.

## The question of the project

The official subject asks us to choose one new KPI, to build it, and to prove that it shows something that the normal KPIs do not show.

We chose the second KPI of the list: **MCS Distribution Entropy**. In our story, this KPI does not look at the speed. It looks at the **gear**, and asks: *does the driver always use the same gear, or many different gears?*

- Always the same gear: the KPI is **0**.
- Many different gears: the KPI is **high**, for example 3.

## What we did

1. We installed a complete 5G network on one computer: an antenna, a phone, a core network and a controller. The radio waves are simulated.
2. We wrote a small program (an xApp) that computes our KPI every second.
3. We made the radio signal move in different ways, and we always sent the same quantity of data.
4. We compared our KPI with the normal KPIs.

## What we found

![Same throughput in all the cases, but a different entropy.](../../results/plots/comparison_simple.png){width=100%}

| Radio signal | Throughput | Our KPI |
|-----|-----|-----|
| It does not move | 6.2 Mbit/s | 0.0 bit |
| It moves slowly (10 s) | 6.2 Mbit/s | 3.1 bits |
| It moves fast (0.4 s) | 6.2 Mbit/s | 1.3 bits |

The throughput is **the same** in the three cases. If you look only at it, you see nothing. Our KPI is **different** in the three cases.

:::: remember
**The project in one sentence.** The throughput says how fast the download is; our KPI says if the radio link behind it is quiet or moving.
::::

## Three surprises

We also learned three things that we did not know before the tests.

**Surprise 1: faster changes give a lower value.** You could think: "The signal moves faster, so the KPI is higher." It is the opposite. When the signal moves very fast, the antenna has no time to follow it. It stays on a low MCS and does not move much. Chapter 20 explains why.

**Surprise 2: zero does not mean good.** If the MCS never moves, the KPI is 0. But the MCS can be stuck on a bad value. So we must always look at the MCS together with our KPI.

**Surprise 3: our KPI is not the fastest.** Another normal KPI, the PRB usage, sees the changes at the same moment. But it also reacts when there is simply more traffic. Ours does not. So our KPI tells the *reason* better.

These three points are in the official report too. It is important to be honest: a good engineer also says what does not work.
