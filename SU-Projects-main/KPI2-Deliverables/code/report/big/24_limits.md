# What our KPI cannot do

Every tool has limits. A hammer is bad for screws. A good engineer knows the limits of the tool and says them.

## Limit 1: zero has two meanings

We saw it in test 4. H = 0 can mean "quiet" or "blocked".

**What to do:** look at the mean MCS, the PRB used and the CQI.

## Limit 2: several phones

The counter mixes all the phones of the cell. Suppose two phones, both perfectly quiet:

- phone 1 always uses MCS 24,
- phone 2 always uses MCS 13, with the same number of PRBs.

In the cell, there are two MCS used equally. So H = 1 bit. The KPI says "it moves", but nothing moves!

**What to do:** the gNB would need one counter per phone. This would be a change in the code of the gNB (the "path 2" of chapter 14). We did not do it.

## Limit 3: no traffic, no value

If the phone does not download anything, the antenna does not choose any MCS. There is nothing to count. The xApp shows `(no data)`.

**What to do:** nothing. It is normal. It only means that this KPI watches the *active* links.

## Limit 4: the memory of 10 seconds

After a change, the KPI needs 10 seconds to give the final value. A very short event (less than one second) is mixed with 9 quiet seconds.

**What to do:** the CSV file also contains the entropy of the last second alone (column `entropy_1report_bits`).

## Limit 5: the distance between the MCS is ignored

Half MCS 12 and half MCS 13 gives the same H as half MCS 2 and half MCS 24.

**What to do:** look at the MCS value during the test.

## Limit 6: our channel is simple

A regular sine is not a street in Paris. The real signal is more irregular. We also use a simulator, and it is slower than real time (about 0.48 second of radio per real second).

**What to do:** the next step would be a test with a realistic channel model, then with a real antenna.

## Limit 7: only with a fixed traffic

The throughput is equal in our tests because we always send 6 Mbit/s, less than what the cell can carry. We did not test equal throughput with a full cell.

## What these limits do not change

The main result stays true, in our conditions: with the same throughput, the MCS entropy shows a difference that the throughput does not show, and it does not react to the traffic.

:::: remember
Saying the limits does not make the project weaker. It makes it **credible**. If a teacher finds a limit that you did not mention, it is bad. If you mention it first, it is good.
::::
