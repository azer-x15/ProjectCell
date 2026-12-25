---
title: "How to test and understand KPI 2"
---

<div class="cover">Guide for beginners. The commands to copy are in <code>how_to_test.txt</code> (same folder).</div>

<div class="key">

**The only thing to remember:** the **throughput** says how fast the download is. The **entropy (H)** says if the radio link is moving. The throughput can stay the same while H changes. This is what the project shows.

</div>

# 1. What happens when you test

You open 4 terminals. Each one has one job:

| Terminal | Job | What you do |
|---|---|---|
| 1 | Server: sends the data | Start it and leave it |
| 2 | Radio channel | **Change it**: stable, slow, fast |
| 3 | Traffic: the phone downloads | Start it and leave it |
| 4 | Our KPI | **Watch it** |

So a test is always: *change the channel in terminal 2, wait 15 seconds, read terminal 4.*

# 2. How to read terminal 4 (the KPI)

One line appears every second:

<div class="formula mono">111.2s H=0.00 bit | mean MCS=13.0 | throughput= 6.17 Mbit/s | PRB used= 32 % | delay= 1.8 ms | UEs=1</div>

| Name | Unit | What it means | Is bigger better? |
|-----|----|--------|--------|
| **H** (entropy, our KPI) | bit, 0 to 4.9 | How much the MCS moves | **Neither.** 0 = does not move, 3 = moves a lot |
| **mean MCS** | no unit, 0 to 28 | How much data is packed in each transmission | **Yes.** High = good signal |
| **throughput** | Mbit/s | Download speed | **Yes**, but it cannot be more than what you send |
| **PRB used** | % | Part of the radio resource in use | **No**, for the same traffic. Near 100 % = the cell is full |
| **delay** | ms | Waiting time of the data in the antenna | **No.** Small is better |
| **UEs** | number | Connected phones | It must be 1 |

The first number (111.2s) is the time since the start of the program. H and the mean MCS use the last **10 seconds**. The other values use the last second.

## The entropy scale

| H | How to say it |
|---|---|
| 0 to 0.5 | The MCS is almost always the same |
| 0.5 to 2 | The MCS moves a little, or between a few values |
| More than 2 | The MCS moves a lot |

The value 0.5 is the limit that we used in the report to say "something is happening". The value 2 is only a help for reading.

**Small example.** In 10 seconds, the antenna used MCS 12 half of the time and MCS 13 half of the time. That is 2 values used equally, so H = 1 bit. With 4 values used equally, H = 2. With 8 values, H = 3. Each time the number of values doubles, H grows by 1.

# 3. How to read terminal 3 (iperf3)

<div class="formula mono">[ 5] 47.00-48.00 sec 733 KBytes 6.00 Mbits/sec 1.177 ms 0/577 (0%)</div>

| Part | Meaning | Is bigger better? |
|---|---|---|
| 47.00-48.00 sec | Which second of the test | - |
| 733 KBytes | Data received in this second | - |
| **6.00 Mbits/sec** | **Speed** | Yes |
| 1.177 ms | Jitter: how irregular the packets are | No, small is better |
| **0/577 (0%)** | **Lost packets** / all packets | No, 0 % is the best |

**Be careful with bits and bytes:** 1 byte = 8 bits. So 6 M**bit**/s is only 0.75 M**byte**/s.

Terminal 4 shows 6.17 and iperf3 shows 6.00. This is normal: the antenna also counts the packet headers.

# 4. How to read terminal 2 (the channel)

The number is the **path loss**, in **dB**: how much of the signal is lost on the way. **Smaller is better.**

| Path loss | Signal | MCS |
|---|---|---|
| 0 dB | very good | about 24 |
| 8 dB ("stable") | medium | about 13 |
| 12 dB | weak | about 8 |
| 18 dB | very bad | about 2 |
| 20 dB or more | the phone is lost | - |

"slow" and "fast" move the path loss between 3 and 13 dB.

# 5. The tests and what they teach

These values were measured with the commands of the text file. Yours will be close.

| Test | H | MCS | Throughput | PRB used | What you learn |
|------|---|---|----|-----|-----------|
| **A** stable | 0 | 13 | 6.2 | 31 % | Nothing moves |
| **B** slow | **3.1** | 12 | 6.2 | 18 to 55 % | The antenna follows the signal |
| **C** fast | **1.3** | 8.5 | 6.2 | 47 % | The antenna is too slow to follow |
| **D** more traffic | 0 | 13 | 10.3 | 52 % | H ignores the traffic |
| **E** very bad signal | 0 | 2 | 3.6 | 90 % | H = 0 is not always good |
| **F** maximum speed | below 0.5 | 24 | 35 to 45 | 70 to 85 % | The limit of the network |
| **G** MCS blocked | 0 | 6 | 6.2 | 64 % | H = 0 can mean "blocked" |

**The key comparison is A, B, C:** same throughput, different H.

**Why is C lower than B?** The antenna lowers the MCS at once, but raises it only step by step. With fast changes it has no time to go up. It stays near MCS 8 or 9, so the MCS moves less.

# 6. How to conclude

Never read H alone. Read **H, then the MCS, then the throughput**:

| H | MCS | Throughput | Conclusion |
|---|-----|---|-----------|
| near 0 | normal or high | normal | Stable link, all is well |
| high | moves | normal | **The signal is moving, and the throughput hides it** |
| medium | lower than usual | normal | The signal changes too fast for the antenna |
| near 0 | low | normal | Weak or blocked link: look at the PRB used |
| near 0 | very low | falls | Very bad signal |
| (no data) | - | 0 | No traffic: start iperf3 |

# 7. Common mistakes

- **Reading too early.** After a change, wait 15 seconds. H needs 10 seconds to forget the past.
- **Thinking that a high H is bad.** With slow changes, a high H shows that the antenna does its work and follows the signal.
- **Thinking that H = 0 is good.** See tests E and G.
- **Thinking that 6 Mbit/s is the maximum.** It is only what we send (`-b 6M`). The maximum is given by test F.
- **Forgetting to go back to "stable"** before the next test.

# 8. Questions that a teacher can ask

**Why do you use entropy and not the average MCS?** The average gives the level, not the movement. MCS 13 all the time, and MCS 6 and 20 half of the time each, have the same average (13). The entropy is 0 in the first case and 1 in the second.

**Why fix the traffic at 6 Mbit/s?** To keep the same throughput in all tests. Then, if H changes, the reason is the radio channel.

**Why 10 seconds?** With a shorter window, the value is not stable. With a longer one, it reacts more slowly.

**Is your KPI better than the PRB used?** It is not faster. But the PRB used also goes up with more traffic (test D). H does not, so it tells the reason better.

**What is the main limit?** The counter is for the whole cell. With several phones, their MCS are mixed. And H must be read with the MCS and the signal quality.
