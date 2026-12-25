# Exercises, with the solutions

These exercises help you to check that you understand. Try first, then read the solutions at the end of the chapter.

## The questions

**Exercise 1.** The antenna uses only the MCS 9 for 10 seconds. What is H?

**Exercise 2.** The antenna uses 4 different MCS, each one 25 % of the time. What is H?

**Exercise 3.** You see `H=0.01 bit | mean MCS=13.0 | throughput= 10.27 | PRB used= 52 %`. In the last test, the PRB usage was 31 %. Is the radio worse?

**Exercise 4.** You see `H=0.00 bit | mean MCS= 2.0 | throughput= 3.6 | PRB used= 90 %`. Your friend says: "H is zero, so the link is perfect." What do you answer?

**Exercise 5.** You stopped the fading 3 seconds ago, and H is still 2.8. Is the program broken?

**Exercise 6.** The counter of the MCS 13 is 8 000 000. One second later it is 8 025 000. How many PRBs were sent with the MCS 13 in this second?

**Exercise 7.** During one second: 30 000 PRBs with MCS 8, and 10 000 PRBs with MCS 9. Calculate the shares, the mean MCS and H. (Help: log~2~(0.75) = −0.415 and log~2~(0.25) = −2.)

**Exercise 8.** The path loss goes from 8 dB to 11 dB. Is the signal better or worse? By how many times does the power change?

**Exercise 9.** With MCS 13, a transmission uses 30 % of the PRBs. How many with MCS 24, for the same traffic? (MCS 13 carries 1.91, MCS 24 carries 4.52.)

**Exercise 10.** You see `H=2.9 bit | mean MCS=11.8 | throughput= 6.17`. The user is happy. Is there something to say to the engineer?

**Exercise 11.** You forgot `-B $UE` in the iperf3 command. iperf3 shows a good speed, but the xApp shows `(no data)`. Why?

**Exercise 12.** Two phones are in the cell. Each one has a perfectly quiet channel. H = 1.0. Explain.

## The solutions

**Solution 1.** One single MCS, no surprise: **H = 0**.

**Solution 2.** Four equal values: **H = 2 bits**, because 2² = 4.

**Solution 3.** No. The MCS is the same (13) and H is 0: the radio did not change. The throughput went from 6 to 10 Mbit/s. There is simply **more traffic**.

**Solution 4.** "H = 0 only says that the MCS does not move. Look at the MCS: 2 is very low. The throughput is too low and the cell is almost full. The link is stable, but **very bad**."

**Solution 5.** No. The window still contains 7 seconds of fading. Wait 10 seconds in total.

**Solution 6.** 8 025 000 − 8 000 000 = **25 000 PRBs**.

**Solution 7.** Total: 40 000. Shares: 0.75 and 0.25. Mean MCS = 0.75 × 8 + 0.25 × 9 = **8.25**. H = −(0.75 × (−0.415) + 0.25 × (−2)) = 0.311 + 0.5 = **0.81 bit**.

**Solution 8.** Worse: more is lost. 3 dB more loss means about **2 times less** power.

**Solution 9.** 30 % × 1.91 ÷ 4.52 = **12.7 %**.

**Solution 10.** Yes! The throughput is good, but the radio **moves a lot**. Today the antenna hides it with more PRBs. If more users come, there will be no free PRBs to hide it.

**Solution 11.** Without `-B $UE`, the data takes the direct road between the VM and the container. It does not pass by the antenna. So the antenna counts nothing.

**Solution 12.** The two phones use two different MCS. The counter of the cell mixes them. It looks like one phone that moves between two values. This is a limit of the cell counter.
