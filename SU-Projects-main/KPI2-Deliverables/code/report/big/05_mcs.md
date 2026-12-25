# The MCS: how much data in one transmission

## Two choices in one number

MCS means **Modulation and Coding Scheme**. It is one number, but it contains two choices:

1. The **modulation**: how many bits we put on one radio symbol.
2. The **coding**: how many extra bits we add for protection.

Let us look at them one by one.

## Modulation: how many bits per symbol

A radio wave cannot carry a "0" or a "1" directly. The antenna changes the shape of the wave. Each shape is called a **symbol**, and each symbol means some bits.

Think of **flags** used by sailors to send messages.

- With **4 different flags**, each flag can mean 2 bits: 00, 01, 10, 11. This is **QPSK**.
- With **16 different flags**, each flag can mean 4 bits. This is **16QAM**.
- With **64 different flags**, each flag can mean 6 bits. This is **64QAM**.

With more flags, you send more information with each flag. But the flags look more and more similar! In the fog, you cannot see the difference between two similar flags.

So: in good weather, use 64 flags. In the fog, use only 4 very different flags.

| Modulation | Flags | Bits per symbol | Needs... |
|---|---|---|----|
| QPSK | 4 | 2 | Works even with a bad signal |
| 16QAM | 16 | 4 | A medium signal |
| 64QAM | 64 | 6 | A good signal |

## Coding: the protection

Even with the right flags, some errors happen. So the antenna adds extra bits that help to repair the errors. This is like writing an important phone number twice on a letter.

- More protection: safer, but less space for real data.
- Less protection: more real data, but more dangerous.

The part of real data is called the **code rate**. A code rate of 0.5 means: half of the bits are real data, half are protection.

## The MCS table

3GPP made a table with all the good combinations. The antenna only has to say one number: the MCS. Our cell uses the first table (called "table 1"), with MCS from **0 to 28**.

The last column tells how many real bits one symbol carries: *bits per symbol × code rate*. It is called the **spectral efficiency**.

| MCS | Modulation | Real bits per symbol | | MCS | Modulation | Real bits per symbol |
|--|---|---|-|--|---|---|
| 0 | QPSK | 0.23 | | 15 | 16QAM | 2.41 |
| 1 | QPSK | 0.31 | | 16 | 16QAM | 2.57 |
| 2 | QPSK | 0.38 | | 17 | 64QAM | 2.57 |
| 3 | QPSK | 0.49 | | 18 | 64QAM | 2.73 |
| 4 | QPSK | 0.60 | | 19 | 64QAM | 3.03 |
| 5 | QPSK | 0.74 | | **20** | 64QAM | **3.32** |
| **6** | QPSK | **0.88** | | 21 | 64QAM | 3.61 |
| 7 | QPSK | 1.03 | | 22 | 64QAM | 3.90 |
| **8** | QPSK | **1.18** | | 23 | 64QAM | 4.21 |
| 9 | QPSK | 1.33 | | **24** | 64QAM | **4.52** |
| 10 | 16QAM | 1.33 | | 25 | 64QAM | 4.82 |
| 11 | 16QAM | 1.48 | | 26 | 64QAM | 5.12 |
| 12 | 16QAM | 1.70 | | 27 | 64QAM | 5.33 |
| **13** | 16QAM | **1.91** | | 28 | 64QAM | 5.55 |
| 14 | 16QAM | 2.16 | | | | |

(Source: 3GPP TS 38.214, table 5.1.3.1-1. In bold: the values that we meet often in our tests.)

:::: remember
**Higher MCS = more data in each transmission, but it needs a better signal.** MCS 24 carries about 2.4 times more than MCS 13, and MCS 13 carries about 2.2 times more than MCS 6.
::::

## A calculation that works

Now we can do a beautiful check. We know from the table how much each MCS carries. So we can **predict** the number of seats (PRBs), and compare with our measurement.

We start from the static test: MCS 13, and 31.3 % of the PRBs are used.

**Question 1.** If the MCS is 6 and the traffic is the same, how many PRBs do we need?

- MCS 13 carries 1.91. MCS 6 carries 0.88.
- 1.91 ÷ 0.88 = 2.18. So we need 2.18 times more PRBs.
- 31.3 % × 2.18 = **68 %**.
- Measured in the "MCS blocked" test: **64.8 %**.

**Question 2.** And with MCS 20?

- MCS 20 carries 3.32. 1.91 ÷ 3.32 = 0.576.
- 31.3 % × 0.576 = **18 %**.
- Measured at the best moment of the slow test, when the MCS was 20: **17 to 18 %**.

**Question 3.** And with MCS 8?

- MCS 8 carries 1.18. 1.91 ÷ 1.18 = 1.63.
- 31.3 % × 1.63 = **51 %**.
- Measured in the slow test when the MCS was about 8: **50 to 53 %**.

![Calculated and measured use of the PRBs. The calculation uses only the 3GPP table and the static test.](../../results/plots/big_prb_check.png){width=88%}

The calculation and the measurement are very close. They are not exactly equal, because the antenna also sends a few control messages, and because the last block of each transmission is never perfectly full.

This check is important. It shows that our counters are right and that we understand what happens in the antenna.

:::: warning
The columns "calculated" are a calculation made for this book. The measured values are those of the experiments.
::::

## Reading an MCS value like an expert

When you test, you will see `mean MCS=13.0`. Here is how to think about it:

| You see | You can say |
|---|-------|
| 24 | Excellent signal. The antenna uses 64QAM |
| 20 | Very good signal |
| 13 | Medium signal. This is our "stable" position |
| 8 or 9 | Weak signal. The antenna uses QPSK, only 4 flags |
| 2 | Very bad signal. A little worse and the phone is lost |
