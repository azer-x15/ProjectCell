# Link adaptation: how the antenna chooses the MCS

## The idea

The signal changes. So the MCS must change too. The antenna must always answer this question: *what is the highest MCS that the phone can still understand?*

- If the MCS is **too high**: the phone receives broken blocks. The antenna must send them again.
- If the MCS is **too low**: everything arrives, but we waste seats (PRBs).

The automatic search for the good MCS is called **link adaptation**.

## The two informations used by the antenna

**1. The CQI: what the phone says.** The phone gives a mark to the signal. The antenna changes this mark into a **maximum MCS**: "With this CQI, never go higher than MCS 13."

**2. The BLER: what really happens.** BLER means *Block Error Rate*: the part of the blocks that arrived broken. If too many blocks are broken, the antenna goes down.

## The exact rule in OpenAirInterface

OAI is free software, so we could read the real code. The function is short. Here it is (file `gNB_scheduler_primitives.c`):

```c
int nr_adapt_mcs_from_bler(int current_mcs, int min_mcs, int max_mcs,
                           float bler, float bler_lower, float bler_upper,
                           int num_sched)
{
  int mcs = current_mcs;
  if (bler < bler_lower && mcs < max_mcs && num_sched > 3)
    mcs++;
  else if (bler > bler_upper) // above threshold
    mcs--;
  return max(min_mcs, min(mcs, max_mcs));
}
```

Let us read it slowly, line by line.

| Line | In simple words |
|----|------|
| `int mcs = current_mcs;` | Start from the MCS of now |
| `if (bler < bler_lower ...` | If there are very few errors (less than 5 %)... |
| `&& mcs < max_mcs` | ... and we are not at the maximum allowed by the CQI... |
| `&& num_sched > 3)` | ... and we sent enough blocks to be sure... |
| `mcs++;` | ... then go **up by one step** |
| `else if (bler > bler_upper)` | But if there are many errors (more than 15 %)... |
| `mcs--;` | ... go **down by one step** |
| `return max(min_mcs, min(mcs, max_mcs));` | In all cases, **never be higher than the maximum** given by the CQI |

This decision is taken every 10 frames, that is every **100 ms of radio time**.

## Down by the elevator, up by the stairs

Look again at the last line. It is the most important one for our project.

- When the CQI goes down, the maximum goes down **at once**. For example the maximum was 20, and now it is 8. Then the MCS falls from 20 to 8 **in one moment**. It takes the **elevator**.
- When the CQI goes up, the maximum goes up at once too. But the MCS can only do `mcs++`: **one step** every 100 ms. To go from 8 to 20, it needs 12 steps, so 1.2 seconds of radio time. It takes the **stairs**.

![Example of the rule. The dashed line is the maximum given by the CQI. The MCS falls with it at once, but climbs step by step. (Drawing made from the rule, not a measurement.)](../../results/plots/big_stairs.png){width=92%}

:::: remember
**Down by the elevator, up by the stairs.** This small rule explains all our results, and especially why fast fading gives a *lower* entropy than slow fading.
::::

## What happens with a slow signal

The signal needs 5 seconds to go from bad to good. The MCS needs a little more than 2 seconds (in real time) to climb 12 steps. So the MCS has time to follow. It visits **many different values**: 6, 7, 8, 9... up to 20. Then it goes down again.

Many different values → high entropy.

## What happens with a fast signal

The signal needs only 0.2 second to go from bad to good. In this time, the MCS can climb only one step, sometimes two. Then the signal is bad again, and the MCS falls back.

So the MCS stays near the bottom, at 8 or 9. It never sees the high values.

Few different values → lower entropy.

## What happens when the MCS is blocked

For one test, we started the gNB with a special option: *never use more than MCS 6*. The signal moves, the CQI moves, but MCS 6 is always possible. So the MCS is always 6.

One value → entropy zero.

:::: example
**The time in our simulator.** Our simulator is slower than real life: in one real second, it simulates only about 0.48 second of radio. So "100 ms of radio time" is about 0.2 second on your watch. All the times in our results are measured on the watch.
::::
