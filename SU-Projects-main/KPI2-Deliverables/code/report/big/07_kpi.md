# KPI, counters and the blind spot

## What is a KPI?

A **KPI** (Key Performance Indicator) is a number that tells if something works well.

You know many of them:

| Domain | KPI |
|---|-----|
| Health | Temperature, heart rate |
| School | Average mark |
| Car | Speed, fuel level |
| Mobile network | Throughput, delay, PRB used |

A good KPI has a clear definition: what we measure, the unit, how often, for whom. If two people measure the same thing, they must find the same number.

## The standard KPIs that we use

3GPP wrote a big document, **TS 28.552**, with the official name of each measurement. OAI can already send some of them. We use these:

| Official name | Simple name | Unit | What it says |
|-----|----|---|------|
| `DRB.UEThpDl` | Throughput | kbit/s | How fast the phone receives data |
| `RRU.PrbTotDl` | PRB used | % | Part of the seats used for the download |
| `DRB.RlcSduDelayDl` | Delay | µs | How long the data waits in the queue of the antenna |
| `CARR.PDSCHMCSDist` | MCS counter | PRB | How many PRBs were sent with each MCS |

Our program shows them in easier units: Mbit/s and ms.

:::: example
**How to read an official name.** `DRB.UEThpDl`: *DRB* is the family (Data Radio Bearer), *UE* means "for one phone", *Thp* is throughput, *Dl* is downlink. So: the download throughput of one phone.
::::

## The MCS counter: 768 small boxes

The most important one for us is `CARR.PDSCHMCSDist`. It is not one number. It is a **table of counters**.

Imagine a wall with small boxes. Each box has a label with an MCS. Each time the antenna uses a PRB, it puts one ball in the box of the MCS that it used.

After some time you can look at the boxes and say: "MCS 13 was used a lot, MCS 14 a little, the others never."

In fact there is one wall for each **number of layers** (1 to 8) and for each **MCS table** (1 to 3). So the total is:

> 8 layers × 3 tables × 32 MCS = **768 boxes**

In our network, there is one antenna, so one layer, and the table 1 is used. So the balls go only in the first 29 boxes. The others stay empty.

The three labels have official names:

| Label | Meaning | Values | In our tests |
|---|----|---|---|
| BinX | Number of layers | 1 to 8 | always 1 |
| BinY | Number of the MCS table | 1 to 3 | always 1 |
| BinZ | MCS | 0 to 31 | 2 to 24 |

## Why not send the 768 numbers to the engineer?

Because nobody can look at 768 numbers every second! A human needs **one number** that says the important thing. This is the job of the entropy.

:::: remember
Our KPI is a **summary**. It takes a big table (the MCS counter) and gives one number: *is the MCS always the same, or is it moving?*
::::

## What is a blind spot?

When you drive, there is a place next to your car that you cannot see in the mirrors. It is the **blind spot**. Another car can be there and you do not know.

A network engineer has mirrors too: the standard KPIs. And there are blind spots. The subject of the project gives one:

> "Stable link" is not the same as "correctly adapted link".

The throughput is flat. The engineer thinks: "the link is stable". But there are several very different situations behind the same flat throughput:

| Real situation | Throughput | Is it a problem? |
|------|---|------|
| The signal does not move | flat | No |
| The signal moves slowly, the antenna follows it | flat | Not now, but the link is fragile |
| The signal moves too fast, the antenna cannot follow it | flat | Yes: many PRBs are wasted |
| The MCS is blocked | flat | Yes: something is wrong in the settings |

Four situations, one single picture. This is the blind spot.

## Why should an engineer care, if the user is happy?

It is a good question. If the video works, why worry?

1. **The free seats will disappear.** Today there is one phone. Tomorrow there are twenty. The hidden problem uses many PRBs, and there will not be enough for everybody.
2. **It is a warning.** A link that moves a lot can break at the next hill.
3. **It gives the reason.** When the cell becomes full, the engineer wants to know why: more customers, or bad radio? The answer is not the same: build a new antenna, or repair the radio.
