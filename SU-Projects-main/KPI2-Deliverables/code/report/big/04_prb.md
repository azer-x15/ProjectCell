# The pieces of radio: PRB, slots and frames

## A bus with seats

The radio is shared. The antenna cannot give everything to everybody. So the radio is cut in small pieces, and the antenna gives pieces to each phone.

Imagine a **bus** that leaves every half millisecond. The bus has **106 seats**. At each departure, the driver says: "Phone number 1 takes 30 seats. Phone number 2 takes 50 seats. The others stay empty."

- One **seat** is a **PRB** (Physical Resource Block).
- One **bus** is a **slot**.
- The **driver** is the scheduler, in the MAC layer.

![The radio is a grid. Each column is a slot (time), each row is a PRB (frequency). Blue: used. Grey: free.](../../results/plots/big_grid.png){width=100%}

## Two directions: frequency and time

A PRB is a small part of the **frequencies**. A slot is a small part of the **time**.

| Name | Size in our network | Comment |
|---|----|------|
| Carrier (all the frequencies of the cell) | 40 MHz | Written in the gNB configuration |
| Number of PRBs | 106 | 40 MHz divided in small pieces |
| One slot | 0.5 ms | 2000 slots in one second |
| One frame | 10 ms | 20 slots |

These values come from the configuration file of our gNB: `dl_carrierBandwidth = 106`, `dl_subcarrierSpacing = 1` (which means 30 kHz, so slots of 0.5 ms).

## Download and upload take turns (TDD)

Our cell uses the same frequencies for the download and the upload. They cannot speak at the same time, so they take turns. This is called **TDD** (Time Division Duplex).

In our configuration, the pattern repeats every 10 slots (5 ms):

| Slots | Used for |
|----|-----|
| 7 slots | Download |
| 1 slot | Mixed: some download, a small pause, some upload |
| 2 slots | Upload |

So the download gets much more time than the upload. This is one reason why the download is faster.

## PRB used, in percent

The KPI **RRU.PrbTotDl** says which part of the seats is used for the download, in percent.

- 0 %: all the buses are empty. Nobody downloads.
- 31 %: about one seat in three is used. This is our normal test.
- 100 %: all the buses are full. The cell cannot give more. New data must wait.

:::: remember
As long as there are free seats, the antenna can hide a bad signal: it simply uses more seats. When there is no free seat left, it cannot hide it any more, and the throughput falls.
::::

This sentence is the key of the blind spot. Let us look at it with numbers.

## The same packet with a good and a bad signal

Suppose that we want to send 1000 boxes.

- With a **good signal**, one seat can carry 10 boxes. We need 100 seats.
- With a **bad signal**, one seat can carry only 5 boxes. We need 200 seats.

In both cases, the 1000 boxes arrive. The receiver is happy and sees no difference. But the bus company had to use two times more seats.

In our tests, this is exactly what happens:

| Test | Data sent | Seats used (PRB) | MCS |
|---|----|----|----|
| Static channel | 6 Mbit/s | 31 % | 13 |
| Fast fading | 6 Mbit/s | 47 % | 8.5 on average |
| MCS blocked at 6 | 6 Mbit/s | 65 % | 6 |

The same 6 Mbit/s arrives each time. The number of seats is very different.

## Why is "PRB used" not enough?

If the number of seats shows the problem, why do we need a new KPI?

Because the number of seats also changes for another reason: **more boxes to send**. If the bus is fuller, is it because each seat carries less (bad signal), or because there are more boxes (more traffic)? You cannot know.

| What happened | PRB used |
|-----|-----|
| Start: 6 Mbit/s, good channel | 31 % |
| The channel became bad (fast fading) | 47 % |
| The channel did not change, but the traffic grew to 10 Mbit/s | 51 % |

47 % and 51 % are close. With this number alone, the engineer cannot say what happened. Our KPI can: it is 1.3 bits in the first case and 0.01 bit in the second.
