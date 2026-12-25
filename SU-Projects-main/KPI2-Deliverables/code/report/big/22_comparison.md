# Is our KPI better than the normal ones?

The subject asks a clear question: compare your KPI with the closest standard KPI. Does it see the problem **earlier**, **more sharply**, or **more specifically**?

## Which standard KPI is the closest?

We compare with two:

1. **The throughput** (`DRB.UEThpDl`). It is the number that people use to say "the link is stable". So it is the closest one for our blind spot.
2. **The PRB used** (`RRU.PrbTotDl`). It is the strongest opponent. We could have hidden it, but it would not be honest.

## What does "detect" mean?

We need a rule. If each person decides by eye, everybody finds something different. Our rule:

> A KPI detects a change when **two reports in a row** go out of its normal range.

Why two? Because one strange value can be an accident.

The normal range is calculated in the last 8 seconds before the change:

| KPI | Out of range when it differs by more than... |
|---|------|
| H | 0.5 bit |
| Mean MCS | 1 |
| Throughput, PRB, delay | 20 % |

And if the KPI naturally moves a lot, the range is larger (3 standard deviations).

## The result

Each cell says: in how many runs out of 3 the change was detected, and after how many seconds.

| KPI | Static | Slow fading | Fast fading | MCS blocked | More load |
|----|---|---|---|---|---|
| **H (ours)** | 0/3 | **3/3, 2.2 s** | **3/3, 1.2 s** | 0/3 | **0/3** |
| Throughput | 0/3 | 0/3 | 0/3 | 0/3 | 3/3, 1.1 s |
| PRB used | 0/3 | 3/3, 2.2 s | 3/3, 1.2 s | 0/3 | 3/3, 1.1 s |
| Delay | 0/3 | 1/3, 12.1 s | 1/3, 1.2 s | 0/3 | 2/3, 12.6 s |
| Mean MCS | 0/3 | 3/3, 3.2 s | 3/3, 2.2 s | 0/3 | 0/3 |

## Let us read this table together

**Row "Throughput".** It sees nothing in the slow and fast tests: 0 out of 3, and 0 out of 3. It is blind. It reacts only when we send more data.

**Row "PRB used".** It sees the fading as fast as we do. But it also reacts to "more load". So when it moves, we do not know why.

**Row "H".** It reacts to the slow and fast fading, and **only** to them. When the traffic changes, it stays quiet.

**Row "Mean MCS".** It also reacts only to the radio. But one second later than H. The mean MCS comes from the same counter, and our xApp shows both.

**Column "MCS blocked".** Zero everywhere. Nobody sees the beginning of the fading. It is a limit of all these KPIs.

## The three questions of the subject

| Question | Against the throughput | Against the PRB used |
|---|------|------|
| **Earlier?** | Yes. 1 to 2 seconds, against never | No. The same time |
| **Sharper?** | Yes. From 0 to 3 bits, against no change | For slow fading, yes: the average PRB changes only from 31 to 34 % |
| **More specific?** | Yes | Yes. H ignores the traffic, the PRB does not |

## The best team

In real life, an engineer does not choose only one KPI. The best is to read them together. Each one brings a piece of the answer:

| H | PRB used | Mean MCS | Conclusion |
|---|---|---|------|
| ~0 | normal | normal | Quiet link |
| ~0 | higher | same as before | More traffic |
| high | makes waves | moves | The signal moves, the antenna follows |
| medium | higher | lower | The signal moves too fast for the antenna |
| ~0 | high | low | Weak or blocked link |

:::: remember
Our KPI does not replace the others. It adds the missing piece: **the reason**.
::::
