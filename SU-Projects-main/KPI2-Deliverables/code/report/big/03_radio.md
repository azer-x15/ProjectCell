# The radio signal

## Speaking in a noisy room

Imagine that you talk to a friend.

- In a **quiet library**, you can speak fast. Your friend understands everything.
- In a **noisy party**, you must speak slowly and repeat. If you speak fast, your friend understands nothing.

What matters is not only how loud you speak. It is how loud you speak **compared with the noise**.

In radio it is the same. The important number is the **SNR** (Signal to Noise Ratio): the power of the signal divided by the power of the noise.

- High SNR: quiet library. The antenna can speak fast.
- Low SNR: noisy party. The antenna must speak slowly.

## The decibel (dB)

Radio powers can be very big or very small. Between a phone near the antenna and a phone far away, the received power can be one million times different. It is not practical to write so many zeros.

So engineers use the **decibel**, written dB. The decibel counts "how many times" in a compact way:

| Change in dB | The power is... |
|----|-----|
| +10 dB | 10 times bigger |
| +3 dB | about 2 times bigger |
| 0 dB | the same |
| −3 dB | about 2 times smaller |
| −10 dB | 10 times smaller |
| −20 dB | 100 times smaller |

The formula is: change in dB = 10 × log~10~(power 2 / power 1). You do not need it to understand this book. The table is enough.

:::: example
In our slow test, the path loss moves between 3 dB and 13 dB. That is a difference of 10 dB. So at the best moment, the phone receives **10 times more power** than at the worst moment. It is a big hill on our road!
::::

## Path loss

The **path loss** says how much signal is lost between the antenna and the phone. It is written in dB.

- Path loss **0 dB** in our simulator: nothing is lost. The best signal.
- Path loss **8 dB**: our "middle" position.
- Path loss **18 dB**: almost everything is lost. The worst signal that still works.
- Path loss **20 dB or more**: the phone loses the network.

:::: warning
**Smaller is better.** It is a *loss*. A big loss is bad, like losing money.
::::

In our simulator, the noise is always the same. So when the path loss goes up by 1 dB, the SNR goes down by 1 dB. By moving only one number, we control the quality of the radio. This is very practical for experiments.

## Fading: why the signal moves

In real life, the signal is never still. Why?

- You **walk** behind a building: the signal goes down. You come out: it goes up. This is slow, a few seconds.
- The waves bounce on the walls and on the cars. Many copies of the same wave arrive together. Sometimes they help each other, sometimes they cancel each other. If you move only a few centimetres, it changes. This is very fast.

This movement of the signal is called **fading**.

| Name | Speed | Real example |
|---|----|------|
| Slow fading | seconds | Walking behind a building, a truck that passes |
| Fast fading | a small part of a second | Waves that bounce around you while you move |

In our project, we do not copy a real street. We use a simple shape: a wave that goes up and down regularly, called a **sine**. The slow one takes 10 seconds to go up and down. The fast one takes 0.4 second.

![The two kinds of fading used in our tests. Left: slow, one wave takes 10 s. Right: fast, one wave takes 0.4 s (only 2 seconds are drawn). The size of the wave is the same.](../../results/plots/big_fading.png){width=100%}

:::: warning
A sine is simpler than a real channel. We chose it because everybody can understand it and because the experiment can be repeated exactly. It is one of the limits written in the report.
::::

## The CQI: the mark given by the phone

How does the antenna know if the phone receives well? The phone tells it.

The phone measures the signal and sends back a **mark from 0 to 15**, called the **CQI** (Channel Quality Indicator).

- CQI 15: "I hear you perfectly."
- CQI 8: "I hear you, but there is noise."
- CQI 1: "I hear almost nothing."

In our tests:

| Test | CQI seen in the logs |
|----|----|
| Static channel | 8 to 9 |
| Slow fading | 6 to 11 |
| Fast fading | 6 to 11 |
| MCS blocked (with slow fading) | 6 to 11 |

You can see that the CQI moves when the channel moves. This is logical. It is also useful: it tells us that the channel moves even when the MCS is blocked (chapter 20).

:::: remember
**Path loss** is what *we* change. **CQI** is what the *phone* measures. **MCS** is what the *antenna* decides. They are three different things, in this order: path loss → CQI → MCS.
::::
