# How do we know that the calculation is right?

## The idea of a unit test

Before you trust a new thermometer, you put it in melting ice. It must show 0 °C. Then in boiling water. It must show 100 °C. You know the right answers before.

A **unit test** is the same for a program. We give numbers for which we already know the answer, and we check the result.

## Our 14 tests

| No. | What we give | What we must get |
|--|------|------|
| 1 | No PRB at all | "Not valid" |
| 2 | 500 PRBs, all in MCS 20 | H = 0, mean MCS = 20 |
| 3 | Fewer PRBs than the minimum | "Not valid" |
| 4 | MCS 20 and 22, the same number | H = 1 bit |
| 5 | Shares 1/4, 1/4, 1/2 | H = 1.5 bits |
| 6 | 16 MCS, the same number | H = 4 bits |
| 7 | The very first report | No value (nothing to subtract) |
| 8 | The second report | Accepted |
| 9 | A counter that goes from 1 000 000 to 1 000 100 | Only 100 is counted |
| 10 | Two seconds with two different MCS | H = 1 bit |
| 11 | One more second | The oldest second leaves the window, H = 0 |
| 12 | Counters back to zero | "The gNB was restarted" is detected |
| 13 | One report after that | It works again |
| 14 | A counter that passes its maximum | The difference is still right |

All 14 pass. The output is saved in `results/logs/unit_tests_and_build.log`.

## A second check, with another program

The unit tests check small examples. But what about the real data?

The xApp also saves the raw histograms: how many PRBs with each MCS, each second. With them, we computed the entropy **again**, with a completely different program, written in another language (Python).

Then we compared the two results, for **1929 values**:

> Largest difference: **0.00005 bit**.

This tiny difference comes only from the rounding in the file: we write 4 digits after the point.

## A third check, with the physics

In chapter 5, we calculated the PRB usage from the 3GPP table and the MCS. We found 68 %, 18 % and 51 %. We measured 65 %, 17 to 18 % and 50 to 53 %. It is the same behaviour.

:::: remember
Three different checks: examples calculated by hand, a second program on all the real data, and the physics of the radio. When three independent checks agree, we can trust the number.
::::
