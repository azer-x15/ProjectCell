# How to read and check the KPI during a test

## Read one line, number by number

```
 125.2s  H=3.07 bit | mean MCS=11.7 | throughput=  6.17 Mbit/s | PRB used= 48 % | delay=  1.7 ms | UEs=1
```

| Part | Name | Time that it covers | How to read it here |
|---|---|---|------|
| `125.2s` | Time | since the start of the xApp | The program runs for 2 minutes |
| `H=3.07 bit` | **Our KPI** | last 10 s | Large variety: like 8 different MCS |
| `mean MCS=11.7` | Average MCS | last 10 s | Medium signal on average |
| `throughput= 6.17` | Speed | last second | Everything that we send arrives |
| `PRB used= 48 %` | Seats used | last second | Half of the bus is used, just now |
| `delay= 1.7 ms` | Waiting time | last second | Very short. No queue |
| `UEs=1` | Phones | now | One phone, so the KPI is valid |

:::: warning
Two numbers cover **10 seconds** and the others cover **1 second**. So the PRB usage can jump while H stays calm. This is not a contradiction.
::::

## Always read in the same order

A pilot reads the instruments always in the same order. Do the same:

1. **`UEs`**. Is it 1? If not, stop. H has no clear meaning.
2. **`(no data)`**? If yes, there is no traffic. Look at the terminal 3.
3. **Throughput.** Is it what you send? If it is lower, the signal is too bad, or something is broken.
4. **H.** Close to 0, medium, or high?
5. **Mean MCS.** High, medium or low?
6. **PRB used.** Normal, or higher than usual?

Then conclude.

![How to conclude, step by step.](../../results/plots/big_decision.png){width=100%}

## The scale of H

| H | Word | What to think |
|---|---|------|
| 0 to 0.1 | Quiet | The MCS does not move |
| 0.1 to 0.5 | Almost quiet | Small normal movements |
| 0.5 to 2 | Moving | A few different MCS |
| more than 2 | Moving a lot | Many different MCS |

The limit 0.5 is the one that we use in the report to say "detected". The limit 2 is only a help for the reader.

## Is bigger better?

| Number | Bigger is... | Why |
|---|---|------|
| **H** | **neither better nor worse** | It is a movement, not a quality |
| Mean MCS | better | More data in each PRB |
| Throughput | better | Faster download, but never more than what you send |
| PRB used | worse (for the same traffic) | More seats for the same work |
| Delay | worse | The data waits longer |
| Lost packets | worse | The data is missing |
| CQI | better | The phone hears well |
| Path loss | worse | More signal is lost |

:::: remember
A high H is not an illness. In the test B, H is high because the antenna **does its job well** and follows the signal. H = 0 in the test E is a disaster. So never say "H is good" or "H is bad". Say "H is high, so the MCS is moving".
::::

## Save the results in a file

The screen is good to watch, but it disappears. To keep the values, start the xApp with a file name:

```
$ KPI2_CSV=/tmp/my_test.csv code/xapp/build/xapp_kpi2_mcs_entropy
```

You see the same lines on the screen, and they are also written in `/tmp/my_test.csv`.

:::: warning
If you use the same file name again, the old file is **replaced**. Change the name for each test: `/tmp/slow.csv`, `/tmp/fast.csv`...
::::

To look at the last lines, in a clean table:

```
$ (head -1 /tmp/my_test.csv; tail -10 /tmp/my_test.csv) | column -s, -t | less -S
```

Use the arrows to move left and right. Press **q** to quit.

The columns of this file:

| Column | Meaning | Unit |
|----|------|---|
| `epoch_s` | The time of the computer | seconds since 1970 |
| `t_s` | The time since the start | s |
| `entropy_bits` | **H, on 10 seconds. Our KPI** | bit |
| `entropy_1report_bits` | H of the last second only | bit |
| `mean_mcs` | Mean MCS on 10 seconds | - |
| `mean_mcs_1report` | Mean MCS of the last second | - |
| `top_mcs_share` | Share of the MCS that is used the most | 0 to 1 |
| `prb_1report` | Number of PRBs in the last second | PRB |
| `reports_in_window` | How many seconds are in the window | 1 to 10 |
| `thp_dl_kbps` | Download speed. Divide by 1000 for Mbit/s | kbit/s |
| `rlc_delay_dl_us` | Delay. Divide by 1000 for ms | µs |
| `prb_tot_dl_pct` | PRB used | % |
| `pdcp_vol_dl_mb` | Quantity of data | Mbit |
| `thp_ul_kbps` | Upload speed | kbit/s |
| `n_ue` | Number of phones | - |

## Calculate the average of your test

Your eyes can choose the values that they like. An average is more honest. This command calculates the average of H, of the mean MCS and of the throughput, without the first 15 lines:

```
$ awk -F, 'NR>16 && $3!="" {h+=$3; m+=$5; t+=$10; n++} END {print "H =",h/n, " MCS =",m/n, " Mbit/s =",t/n/1000, " lines =",n}' /tmp/my_test.csv
```

To use it well: start the test (for example "slow"), **then** start the xApp with a file, wait 45 seconds, and stop the xApp with Ctrl + C.

## Check the calculation by hand

Do you want to be sure that the xApp does not lie? You can ask it to save the raw histograms too:

```
$ KPI2_CSV=/tmp/my_test.csv KPI2_RAW=/tmp/my_raw.csv code/xapp/build/xapp_kpi2_mcs_entropy
```

The file `/tmp/my_raw.csv` contains, for each second, the number of PRBs for each MCS. Choose one line, and do the calculation of chapter 12:

1. add all the numbers of the line (without the time): this is the total;
2. divide each number by the total: these are the shares;
3. calculate share × log~2~(share) for each one;
4. add everything and change the sign.

Compare with the column `entropy_1report_bits` of the same second in the other file. It must be the same.

This is the best demonstration for a teacher who asks "how do you know that your value is right?".

## Check that the KPI is alive: the 30-second test

When you are not sure that everything works, do this:

1. Stable channel: H must be near 0.
2. `set_channel.py slow`: H must start to climb in 2 or 3 seconds.
3. Ctrl + C: H must be back near 0 in about 10 seconds.

If these three things happen, all the chain works: the channel, the phone, the antenna, the RIC, the xApp and the calculation.

## The complete check list

**Before the test**

- `testbed.sh status`: the last line is `ok`
- Terminal 1: "Server listening"
- Terminal 3: about 6.00 Mbits/sec, 0 % lost
- Terminal 4: one line per second, `UEs=1`
- H near 0, MCS 13, PRB about 31 %

**During the test**

- I changed only one thing
- I waited 15 seconds
- I read H **and** the MCS **and** the throughput
- I wrote the values

**After the test**

- I went back to `stable`
- I waited until H is near 0
