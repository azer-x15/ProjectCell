# The formal definition of our KPI

A KPI without a precise definition is useless. If two engineers calculate it differently, they cannot compare. The subject asks for four things: **unit, window, scope, formula**.

## The identity card of the KPI

| Item | Value |
|---|------|
| Name | MCS Distribution Entropy (`CARR.PDSCHMCSEntropy`, our own name) |
| Source | `CARR.PDSCHMCSDist`, 3GPP TS 28.552, section 5.1.1.12.1 |
| Unit | bit |
| Range | 0 to 4.9 bits |
| Report period | 1 second |
| Window | 10 seconds, sliding |
| Scope | per UE (with exactly one UE in the cell) |
| Valid if | at least 100 PRBs in the window |

<div class="formula">PRB(m) = counter of MCS m now − counter of MCS m ten seconds ago<br>p(m) = PRB(m) / sum of all the PRB<br>H = − Σ p(m) · log<sub>2</sub> p(m)</div>

Now let us explain each choice. For each one, a teacher can ask "why?".

## Why count the PRBs, and not the time or the packets?

The official 3GPP counter counts **PRBs**. So we use what exists. It is also logical: a PRB is the resource that costs money. If 95 % of the resources use MCS 13, then MCS 13 is really the most important one.

## Why a difference between two counters?

The counter of the gNB is like the **kilometre counter of a car**. It never goes back to zero. It says "this car did 52 340 km in its life".

If you want to know the distance of today, you do: *kilometres tonight − kilometres this morning*.

We do the same: *counter now − counter before*.

![The counter only grows. The interesting part is the difference between two reports.](../../results/plots/big_counter.png){width=100%}

:::: example
MCS 13 counter at 10:00:01 → 5 000 000 PRBs. At 10:00:02 → 5 025 500 PRBs. So in this second, 25 500 PRBs were sent with MCS 13. This is about the real value of our static test.
::::

This is why the xApp gives **no value for the first report**: it has nothing to subtract.

## Why a window of 10 seconds?

A **window** is the part of the past that we look at. "Sliding" means that the window moves: each second, we add the newest second and we forget the oldest one.

![The sliding window. Each second, the newest report enters and the oldest one leaves.](../../results/plots/big_window.png){width=100%}

- A window that is **too short** (1 second): the value jumps all the time. Look at our two real seconds of chapter 12: 1.17, then 0.25 just after. It is difficult to read.
- A window that is **too long** (one minute): the value is very calm, but it reacts late.

We compared several sizes with the same data:

| Window | Slow fading: H | How much it moves (±) |
|---|---|---|
| 1 s | 1.76 | 0.80 |
| 2 s | 2.15 | 0.75 |
| 5 s | 2.81 | 0.37 |
| **10 s** | **3.10** | **0.21** |
| 20 s | 3.13 | 0.14 |

At 10 seconds, the value is almost the final one, and it is stable. With 20 seconds, we gain very little and we wait two times longer. So **10 seconds is a good compromise**.

There is another reason. Our slow wave takes exactly 10 seconds. So a window of 10 seconds always sees one complete wave.

:::: warning
This also means that 10 seconds is a good choice **for our tests**. For a wave of one minute, a longer window would be better. The size of the window can be changed with `KPI2_WINDOW`.
::::

## The memory effect

The window has one consequence that you must know for your tests. When something changes, the old seconds are still in the window. So the KPI **needs 10 seconds to forget**.

- You start the fading: H starts to go up in 1 or 2 seconds, and reaches its final value after about 10 seconds.
- You stop the fading: H goes back to 0 in about 10 seconds.

This is why the guide always says: **wait 15 seconds, then read.**

## Why "at least 100 PRBs"?

If the antenna sent only 3 PRBs in 10 seconds, can we say something serious about the variety? No. It is like asking 3 people and saying "all of France thinks that".

So, below 100 PRBs, the xApp writes `(no data)`. In our tests with 6 Mbit/s, there are about 250 000 PRBs in a window. We are very far from the limit.

## Why "per UE"?

The subject proposes to look at one phone. The counter of OAI is for the whole cell. We found a simple and honest solution: **exactly one phone in the cell**. Then the counter of the cell is the counter of the phone.

The xApp checks the number of phones at each report and prints a WARNING if it is not one.

## Fixed before the experiments

We wrote this definition **before** the official experiments. Why is it important?

Imagine a player who throws an arrow first, and *then* draws the target around the arrow. He always wins! If we choose the window after we see the results, we can always find one that looks good. This is not science.

So we fixed the definition and the first four scenarios, and saved them with git before the first official run. Two tests were added later (more load, and one layer only). The report says it clearly.
