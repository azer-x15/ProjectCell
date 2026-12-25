# Do the tests yourself

This is the practical part. You will start the network, move the radio, and watch the KPI change with your own eyes.

**Time needed:** about 15 minutes for the tests A to F.

**What you need:** a connection to the VM, and 4 terminals open at the same time.

All the commands of this chapter are also in the file `guide/how_to_test.txt`, so you can copy them easily.

## A few words about the terminal

If you never used a terminal, read this. If you know it, go to the next section.

A **terminal** is a window where you write orders for the computer. You write a line, you press **Enter**, the computer answers.

| To do this | Do this |
|----|------|
| Run a command | Write it, then press Enter |
| **Stop** a program that is running | Press **Ctrl + C** (hold Ctrl, press C) |
| Paste a command | Usually Ctrl + Shift + V, or a right click |
| Get the last command again | Press the "up" arrow |
| Clean the screen | Write `clear`, then Enter |

In this book, a line that starts with `$` is a command. **Do not write the `$`.** It only means "this is a command".

:::: warning
Some programs run for a long time and keep the terminal busy. This is why we need **four** terminals: each one has one job.
::::

## The four terminals

![The four terminals and their jobs.](../../results/plots/big_terminals.png){width=100%}

| Terminal | Job | What you do with it |
|---|----|------|
| **1. Server** | Sends the data | Start it, then forget it |
| **2. Channel** | The remote control of the radio | **You change it** |
| **3. Traffic** | The phone downloads | Start it, then look sometimes |
| **4. KPI** | Our xApp | **You watch it** |

Put the terminals 2 and 4 side by side on your screen. You act in the terminal 2, and you see the effect in the terminal 4.

## Step 0: in each terminal

In **each** of the four terminals, write these two lines first:

```
$ sudo -i
$ cd /ProjetCell/SU-Projects-main/KPI2-Deliverables
```

- `sudo -i` means "I want to be the administrator". The network programs need it.
- `cd` means "go into this folder". All the next commands start from here.

**How to check:** the beginning of the line must now show `root@` and end with `KPI2-Deliverables#`.

## Step 1: start the network

In any terminal:

```
$ code/scripts/testbed.sh start
```

Wait. It takes from a few seconds to about one minute. At the end you must see:

```
Ready. UE IP: 10.0.0.3
```

(The last number can be different.) If the network is already running, the command says `already running`. This is not an error.

Then check the health:

```
$ code/scripts/testbed.sh status
```

**What good looks like:** nine times `healthy`, three times `running`, and the last line:

```
ping UE -> ext-dn   ok
```

:::: warning
If the last line is not `ok`, **do not continue**. The tests would give nothing. Go to chapter 28.
::::

## Step 2: prepare the four terminals

Do it in this order.

### Terminal 1: the server

```
$ docker exec oai-ext-dn pkill iperf3
$ docker exec -it oai-ext-dn iperf3 -s
```

The first line stops an old server, if there is one. It prints nothing. The second line starts a new server.

**What good looks like:**

```
-----------------------------------------------------------
Server listening on 5201
-----------------------------------------------------------
```

"Listening" means: "I am ready and I am waiting." Leave this terminal open.

### Terminal 2: the channel

```
$ code/scripts/set_channel.py stable
```

**What good looks like:**

```
The path loss is now 8 dB and does not move.
```

### Terminal 3: the traffic

First, we ask the computer for the address of the phone, and we keep it in a variable called `UE`:

```
$ UE=$(ip -4 -o addr show oaitun_ue1 | awk '{print $4}' | cut -d/ -f1); echo $UE
```

**What good looks like:** an address, for example `10.0.0.3`. If the line is empty, the phone is not connected.

Then we start the download:

```
$ iperf3 -c 192.168.70.135 -B $UE -R -u -b 6M -l 1300 -t 600
```

**What good looks like:** one line per second, with about 6 Mbits/sec and 0 % lost:

```
[  5]   2.00-3.00   sec   733 KBytes  6.00 Mbits/sec  1.177 ms  0/577 (0%)
[  5]   3.00-4.00   sec   732 KBytes  5.99 Mbits/sec  1.204 ms  0/576 (0%)
```

This download runs for 600 seconds, so 10 minutes. If it stops during your tests, simply launch the same line again.

### Terminal 4: the KPI

```
$ code/xapp/build/xapp_kpi2_mcs_entropy
```

At the beginning, you see some lines of FlexRIC ("Initializing", "Loading SM ID", "SUBSCRIPTION RESPONSE"). This is normal: it is the conversation of chapter 8. Then:

```
 111.2s  H=0.00 bit | mean MCS=13.0 | throughput=  6.17 Mbit/s | PRB used= 32 % | delay=  1.8 ms | UEs=1
 112.2s  H=0.00 bit | mean MCS=13.0 | throughput=  6.17 Mbit/s | PRB used= 30 % | delay=  1.3 ms | UEs=1
```

**One line per second.** You are now watching the KPI of the project, live.

:::: remember
Before each test, the "quiet" picture must be: **H close to 0, MCS 13, throughput 6.17, PRB about 31 %, UEs=1**. If you see this, everything is ready.
::::

## Test A: the stable channel

**The question:** is the KPI quiet when nothing happens?

**What to do:** nothing! The channel is already stable. Watch the terminal 4 for 15 seconds.

**What you must see:**

| Number | Good result | Our measure |
|---|---|---|
| H | less than 0.1 | 0.00 to 0.03 |
| Mean MCS | 13 | 13.0 |
| Throughput | 6.1 to 6.2 | 6.11 to 6.21 |
| PRB used | 28 to 38 % | 29 to 37 % |
| Delay | 1 to 3 ms | 1.0 to 2.2 |

**What you can say:** "The signal does not move, the antenna always uses the MCS 13, so the entropy is zero."

## Test B: slow fading

**The question:** does the KPI see a radio signal that moves, when the throughput does not?

**What to do,** in the terminal 2:

```
$ code/scripts/set_channel.py slow
```

The terminal 2 answers:

```
slow fading: the path loss moves between 3 and 13 dB every 10 s. Press Ctrl+C to stop.
```

Now look at the terminal 4. **During the first 10 seconds, H climbs**: 0.4... 1.0... 1.5... 2.0... 2.7... 3.0. This is the window that fills up. Wait 15 seconds, then read.

This is what we saw on the screen in our own rehearsal:

```
 124.2s  H=3.09 bit | mean MCS=11.7 | throughput=  6.18 Mbit/s | PRB used= 44 % | delay=  2.4 ms | UEs=1
 125.2s  H=3.07 bit | mean MCS=11.7 | throughput=  6.17 Mbit/s | PRB used= 48 % | delay=  1.7 ms | UEs=1
 126.2s  H=3.07 bit | mean MCS=11.7 | throughput=  6.16 Mbit/s | PRB used= 53 % | delay=  2.6 ms | UEs=1
 127.2s  H=3.06 bit | mean MCS=11.7 | throughput=  6.18 Mbit/s | PRB used= 48 % | delay=  2.1 ms | UEs=1
 128.2s  H=3.07 bit | mean MCS=11.8 | throughput=  6.18 Mbit/s | PRB used= 48 % | delay=  2.1 ms | UEs=1
 129.2s  H=3.08 bit | mean MCS=11.8 | throughput=  6.17 Mbit/s | PRB used= 26 % | delay=  1.2 ms | UEs=1
 130.2s  H=3.07 bit | mean MCS=11.8 | throughput=  6.16 Mbit/s | PRB used= 21 % | delay=  1.8 ms | UEs=1
 131.2s  H=3.07 bit | mean MCS=11.8 | throughput=  6.15 Mbit/s | PRB used= 18 % | delay=  1.1 ms | UEs=1
```

**What you must see:**

| Number | Good result | Our measure |
|---|---|---|
| H (after 15 s) | 2.7 to 3.5 | 2.8 to 3.4 |
| Mean MCS | 11 to 12.5 | 11.4 to 11.9 |
| **Throughput** | **still 6.1 to 6.2** | 6.12 to 6.22 |
| PRB used | goes up and down, from about 17 to 60 % | 17 to 59 % |

**What you can say:** "The user still has 6.17 Mbit/s and sees nothing. But the MCS moves between 6 and 20, and our KPI shows it: 3 bits."

**To stop the test:** press **Ctrl + C** in the terminal 2. The channel becomes stable again. Watch H: it goes back to 0 in about 10 seconds. **Wait until it is near 0** before the next test.

## Test C: fast fading

**The question:** what happens when the signal is too fast for the antenna?

**What to do,** in the terminal 2:

```
$ code/scripts/set_channel.py fast
```

Wait 15 seconds, then read the terminal 4:

```
 161.2s  H=1.32 bit | mean MCS= 8.4 | throughput=  6.18 Mbit/s | PRB used= 46 % | delay=  2.2 ms | UEs=1
 162.2s  H=1.38 bit | mean MCS= 8.4 | throughput=  6.17 Mbit/s | PRB used= 47 % | delay=  1.6 ms | UEs=1
```

**What you must see:**

| Number | Good result | Our measure |
|---|---|---|
| H (after 15 s) | 0.9 to 2.0 | 1.0 to 2.0 |
| Mean MCS | 8 to 9 | 8.3 to 8.6 |
| **Throughput** | **still 6.1 to 6.2** | 6.13 to 6.21 |
| PRB used | 42 to 54 % | 43 to 53 % |

**What you can say:** "The antenna has no time to climb the stairs. It stays at a low MCS and uses half more PRBs. The throughput still hides everything."

**Stop with Ctrl + C.** Then watch H carefully: it goes **up** a little, to about 2, before it goes down to 0. This is normal (chapter 20): for a moment, the window contains the old and the new MCS.

:::: remember
**You have just done the main experiment of the project.** A, B and C have the same throughput (6.17) and three different entropies (0, 3, 1.3). If you must show only one thing to a teacher, show this.
::::

## Test D: more traffic

**The question:** does the KPI stay quiet when only the traffic changes?

**What to do.** The channel must be stable. In the terminal 3, press **Ctrl + C**, then:

```
$ iperf3 -c 192.168.70.135 -B $UE -R -u -b 10M -l 1300 -t 600
```

The only difference is `10M` in place of `6M`. Wait 15 seconds.

```
  98.2s  H=0.02 bit | mean MCS=13.0 | throughput= 10.27 Mbit/s | PRB used= 53 % | delay=  1.5 ms | UEs=1
  99.2s  H=0.02 bit | mean MCS=13.0 | throughput= 10.26 Mbit/s | PRB used= 52 % | delay=  2.6 ms | UEs=1
```

**What you must see:**

| Number | Good result | Our measure |
|---|---|---|
| H | less than 0.1 | 0.00 to 0.03 |
| Mean MCS | 13 | 13.0 |
| Throughput | 10 to 10.4 | 10.0 to 10.3 |
| PRB used | 46 to 58 % | 47 to 57 % |

**What you can say:** "The PRB usage goes up, like in the test C. But H stays at 0, because the radio did not change. H knows the difference between bad radio and more traffic."

**Go back to normal:** Ctrl + C in the terminal 3, then the same line with `-b 6M`.

## Test E: a very bad signal that does not move

**The question:** is H = 0 always good news?

**What to do,** in the terminal 2:

```
$ code/scripts/set_channel.py 18
```

Wait 15 seconds:

```
  26.2s  H=0.00 bit | mean MCS= 2.0 | throughput=  3.60 Mbit/s | PRB used= 86 % | delay=5853.8 ms | UEs=1
  27.2s  H=0.00 bit | mean MCS= 2.0 | throughput=  3.67 Mbit/s | PRB used= 90 % | delay=6286.7 ms | UEs=1
```

**What you must see:**

| Number | Good result | Comment |
|---|---|------|
| H | close to 0 | The MCS does not move... |
| Mean MCS | 2 | ... but it is terrible! |
| Throughput | 3 to 4 | It falls. The cell cannot carry 6 Mbit/s any more |
| PRB used | more than 80 % | The bus is almost full |
| Delay | thousands of ms, and it grows | The queue becomes longer and longer |

**What you can say:** "H = 0 does not mean good. It means that the MCS does not move. Here it is stuck at the bottom."

**Very important, go back at once:**

```
$ code/scripts/set_channel.py stable
```

Wait about 20 seconds. The queue must empty, then all the values become normal again.

:::: warning
Never use a value above 18. At 20 dB, the phone loses the network and does not come back. The command refuses it, to protect you.
::::

## Test F: the maximum speed

**The question:** what is the limit of our network?

**What to do.** Terminal 2:

```
$ code/scripts/set_channel.py 0
```

Terminal 3: Ctrl + C, then:

```
$ iperf3 -c 192.168.70.135 -B $UE -R -t 15
```

There is no `-u` and no `-b`: iperf3 uses TCP and goes as fast as possible, for 15 seconds.

**What you must see:**

| Number | Good result | Our measure |
|---|---|---|
| Throughput | 35 to 48 Mbit/s | 35 to 48 |
| Mean MCS | about 24 | 23.8 to 24.0 |
| H at the end | less than 0.8 | 0.00 to 0.75 |
| PRB used | 70 to 96 % | 70 to 96 % |

At the beginning, H is higher (1 or 2), because the MCS climbs from 13 to 24, step by step. Look only at the last seconds.

**Go back to normal:** `set_channel.py stable` in the terminal 2, and the 6M download in the terminal 3.

## Test G (optional): the blocked MCS

This test needs a restart of the antenna, so it takes a little more time.

1. Stop the terminals 3 and 4 with Ctrl + C.
2. In the terminal 2, restart the antenna with a limit:

   ```
   $ GNB_ARGS="--MACRLCs.[0].dl_max_mcs 6" code/scripts/testbed.sh restart
   ```

3. Wait for `Ready`. Then, still in the terminal 2:

   ```
   $ code/scripts/set_channel.py slow
   ```

4. Start the terminal 3 again (the `UE=...` line, then the 6M download) and the terminal 4.

You get this:

```
  19.2s  H=0.00 bit | mean MCS= 6.0 | throughput=  6.19 Mbit/s | PRB used= 65 % | delay=  2.0 ms | UEs=1
  20.2s  H=0.00 bit | mean MCS= 6.0 | throughput=  6.15 Mbit/s | PRB used= 63 % | delay=  1.9 ms | UEs=1
```

**What you must see:** H = 0.00, MCS 6.0, throughput 6.2, PRB 60 to 72 %.

**What you can say:** "The channel moves exactly as in the test B. But the MCS is blocked, so H = 0. We see the problem in the MCS (6 in place of 13) and in the PRB usage (two times more)."

**Go back to normal.** Ctrl + C in the terminals 2, 3 and 4, then:

```
$ code/scripts/testbed.sh restart
```

Do not forget this step! If you forget it, the MCS stays blocked at 6 for all the next tests.

## At the end

Ctrl + C in the four terminals. The network can stay on. If you want to stop it:

```
$ code/scripts/testbed.sh stop
```

## Your result sheet {.sheet}

Print this page and write your own values. Put a tick if the value is in the good range.

| Test | Good H | My H | Good MCS | My MCS | Good throughput | My throughput |
|-----|----|---|----|---|----|---|
| A. Stable | 0 to 0.1 | | 13 | | 6.1 to 6.2 | |
| B. Slow | 2.7 to 3.5 | | 11 to 12.5 | | 6.1 to 6.2 | |
| C. Fast | 0.9 to 2.0 | | 8 to 9 | | 6.1 to 6.2 | |
| D. More traffic | 0 to 0.1 | | 13 | | 10 to 10.4 | |
| E. Very bad | near 0 | | 2 | | 3 to 4 | |
| F. Maximum | below 0.8 | | about 24 | | 35 to 48 | |
| G. Blocked | 0 | | 6 | | 6.1 to 6.2 | |

:::: example
**Where do the "good ranges" come from?** "Our measure" is the lowest and the highest value of our three official runs, after the first seconds. The good ranges add a small margin. They are a practical guide for this testbed, not an official standard.
::::
