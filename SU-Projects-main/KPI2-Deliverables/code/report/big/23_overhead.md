# How much does it cost?

A new KPI is useful only if it is not too expensive. If the measurement tires the network more than the problem, nobody will use it. The subject asks us to measure this cost. It is called the **overhead**.

## What can it cost?

| Cost | Question |
|---|------|
| Processor (CPU) | Do the gNB, the RIC and the xApp work more? |
| Memory (RAM) | Does the xApp need a lot of memory? |
| E2 traffic | How many more bytes travel between the gNB and the RIC? |

## How we measured

We always kept the same traffic (6 Mbit/s), and we compared four situations. Each one was measured five times, for 15 seconds, in a changing order:

| Mode | What is running |
|---|------|
| No xApp | Nothing asks for KPIs |
| Standard KPIs only | The xApp asks only for the normal KPIs |
| With our KPI, 8 layers | + the full MCS table, 768 values |
| With our KPI, 1 layer | + only the first layer, 96 values |

## The result

| Mode | CPU of the gNB | CPU of the RIC | CPU of the xApp | Memory of the xApp | E2 traffic |
|----|----|---|---|---|---|
| No xApp | 38.8 ± 0.8 % | 0.00 % | - | - | 0.0 kB/s |
| Standard KPIs | 39.1 ± 0.5 % | 0.04 % | 0.1 % | 9.7 MB | 0.4 kB/s |
| Our KPI, 8 layers | 39.6 ± 0.9 % | 0.25 % | 2.2 % | 11.6 MB | 11.2 kB/s |
| Our KPI, 1 layer | 39.7 ± 0.3 % | 0.12 % | 0.4 % | 10.1 MB | 2.0 kB/s |

(100 % means one processor used completely. The VM has 4.)

![CPU of the xApp and traffic on the E2 link, in the four modes.](../../results/plots/big_overhead.png){width=100%}

## What it means

**The gNB.** Between 38.8 % and 39.7 %. The difference is less than 1 point, about the same size as the normal variation between two measurements. This is logical: the gNB counts the MCS in all cases. It only has to send the numbers.

**The xApp.** 2.2 % of one processor. This is small.

**The memory.** 11.6 MB. One photo of your phone is about 3 to 5 MB. So it is the size of a few photos.

**The E2 traffic.** This is the point to watch. It goes from 0.4 to 11.2 kB/s, so 25 times more. It is still small: a video uses hundreds of times more. But with 1000 antennas, it becomes 11 MB/s.

## A simple improvement

The 768 boxes are for 8 layers. But our antenna uses only one layer! So 7 boxes out of 8 are always empty, and we carry them for nothing.

With `KPI2_LAYERS=1`, the xApp asks only for the first layer. The result is the same (3.11 bits in our check with one slow run), and the traffic falls from 11.2 to **2.0 kB/s**.

:::: warning
This is right only when the antenna really uses one layer. With several antennas, the PRBs sent with more layers would be forgotten. This is why the default value is 8.
::::

## Is it worth it?

For 2 kB/s and less than half a percent of one processor, the engineer gets information that the throughput does not give. We think that the answer is yes.
