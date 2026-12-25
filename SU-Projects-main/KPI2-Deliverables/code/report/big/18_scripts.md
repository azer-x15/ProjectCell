# Our tools, one by one

Behind the experiments, there are small programs. Each one has one job. They are in the folder `code/scripts/`.

| File | Language | Its job |
|----|---|------|
| `testbed.sh` | Bash | Start, stop, restart, status |
| `channel.py` | Python | Speaks to the phone to change the path loss |
| `set_channel.py` | Python | **For you**: change the channel by hand |
| `run_experiment.py` | Python | Does one complete experiment alone |
| `campaign.sh` | Bash | Does all the experiments, one after the other |
| `measure_overhead.py` | Python | Measures the cost of our xApp |
| `analyze.py` | Python | Transforms the raw data into tables and pictures |

## run_experiment.py: a robot that does the test

When a human does a test, there are always small differences: one second late here, one click too early there. A script always does exactly the same thing.

The command looks like this:

```bash
./run_experiment.py --out /tmp/slow --rate 6M \
    before:20:const,8  during:40:sine,8,5,10  after:20:const,8
```

Let us read it:

| Part | Meaning |
|-----|------|
| `--out /tmp/slow` | Write the results in this folder |
| `--rate 6M` | Send 6 Mbit/s |
| `before:20:const,8` | Phase "before": 20 seconds, constant path loss, 8 dB |
| `during:40:sine,8,5,10` | Phase "during": 40 seconds, sine, centre 8 dB, size ±5 dB, one wave in 10 s |
| `after:20:const,8` | Phase "after": 20 seconds, constant, 8 dB |

What it does, in order:

1. It puts a perfect channel and checks with a ping that the phone is connected.
2. It starts the iperf3 server.
3. It starts the traffic.
4. It starts the xApp.
5. It moves the channel and writes each value with its exact time.
6. At the end, it checks again that the phone is still connected.
7. It writes a summary.

## The files of one experiment

Each experiment has its own folder, for example `results/raw/slow-1/`:

| File | Contents |
|---|------|
| `kpi2.csv` | One line per second: our KPI and the standard KPIs |
| `raw_hist.csv` | One line per second: the number of PRBs for each MCS |
| `channel.csv` | Each change of the path loss, with its time |
| `gnb.csv` | What the gNB says in its own log: CQI, errors, MCS |
| `iperf.json` | The report of iperf3: speed, lost packets |
| `xapp.log` | What the xApp showed on the screen |
| `meta.json` | The settings of the experiment |

All the times in these files are written with the **same clock**. So we can put the files side by side.

:::: remember
We keep the **raw data**. Anybody can check our calculation, or do another one, without repeating the experiment.
::::

## campaign.sh: the conductor

This script launches all the experiments. It has three good habits:

1. **It restarts the gNB and the phone before each run.** So one run cannot disturb the next one.
2. **It repeats each case three times, in a different order.** If we always did "static" first and "fast" last, a machine that becomes slowly tired could create a false difference.
3. **It can continue after a stop.** It does not repeat what is already finished.

## analyze.py: from numbers to pictures

This script reads all the raw files. It does not start any network. It computes the averages, finds when each KPI reacts, compares with the second calculation, and draws the figures.

:::: example
**Why skip the first 11 seconds of the "during" phase?** To calculate the average of H, we must wait until the window contains only fading seconds. Just after the start, the window still contains quiet seconds. So the averages in our tables start 11 seconds after the change.
::::
