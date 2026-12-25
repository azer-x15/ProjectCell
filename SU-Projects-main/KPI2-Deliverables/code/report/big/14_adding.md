# How we added the KPI to the network

## Two possible paths

The subject gives two ways to add a new KPI.

| | Path 1: derived KPI | Path 2: native KPI |
|---|------|------|
| Where is it computed? | In the **xApp** | In the **gNB** |
| Change the gNB code? | **No** | Yes |
| Difficulty | Medium | High |
| Works with other antennas? | Yes, if they send the standard counter | Only with our modified gNB |
| Number of values on the E2 link | Many (the whole table) | One (the result) |

We chose the **path 1**. The counter that we need is already sent by OAI. So there is no reason to change the antenna.

:::: example
**It is like cooking.** Path 2: you ask the farmer to sell a ready-made cake. Path 1: the farmer already sells eggs, milk and flour, and you make the cake at home. Our "cake" is the entropy, and the "ingredients" are the MCS counters.
::::

The cost of this choice is that more numbers travel on the E2 link. We measured this cost in chapter 23.

## Before and after

![Left: before our work, the engineer sees the standard KPIs. Right: our xApp takes the MCS counter and adds the entropy.](../../results/plots/big_before_after.png){width=100%}

**Before.** The gNB sends numbers to the RIC. An example xApp prints them on the screen. The table of the MCS is there, but it is a long list of numbers that nobody can read.

**After.** Our xApp asks for the same table. It computes one number. The engineer sees `H=3.11 bit`.

What did we change in the network? **Nothing.** We only added a listener.

## What the xApp does, step by step

![The work of the xApp, every second.](../../results/plots/big_pipeline.png){width=100%}

**Step 1. Receive.** Every second, the gNB sends two messages: one with the 768 counters of the cell, and one with the standard KPIs of the phone.

**Step 2. Add the layers.** The 768 boxes are 8 layers × 96. We add the 8 layers together. There are 96 boxes left: 3 tables × 32 MCS.

**Step 3. Subtract.** New counter − old counter = the PRBs of this second.

**Step 4. Put in the window.** The PRBs of this second enter the window. If there are already 10, the oldest goes out.

**Step 5. Add the 10 seconds.** We now have one histogram for the last 10 seconds.

**Step 6. Compute.** Shares, then entropy, then mean MCS.

**Step 7. Show and save.** One line on the screen, one line in the CSV file.

All this takes a very small part of a processor: about 2 %.

## Two subscriptions

The xApp makes two subscriptions, because the two kinds of numbers come in two different styles:

| Subscription | Style | What | For |
|--|---|----|-----|
| 1 | 1 (cell) | `CARR.PDSCHMCSDist`, 768 values | Our KPI |
| 2 | 4 (per phone) | Throughput, delay, PRB used, volume, upload throughput | The comparison |

It is important to receive the standard KPIs in the **same program**, with the **same clock**. Then we can compare them second by second.

## Where our code is

Our xApp has only three source files:

| File | Lines | Role |
|----|--|------|
| `kpi2_entropy.h` | 87 | **The calculation.** It knows nothing about 5G. Only numbers in, numbers out |
| `xapp_kpi2_mcs_entropy.c` | 287 | **The communication.** It subscribes, receives, shows, saves |
| `test_entropy.c` | 41 | **The verification** of the calculation |

Why separate the calculation and the communication? Because then we can test the calculation alone, in one second, without starting a 5G network. If something is wrong, we know where to look.

## How to build it

:::: warning
The xApp is already built on the VM. You need this command only if you change the code.
::::

```bash
cd /ProjetCell/SU-Projects-main/KPI2-Deliverables
code/xapp/build.sh
```

The script does three things:

1. It compiles the small test program and runs the 14 tests. If one test fails, it stops.
2. It compiles the xApp, with exactly the same options as the xApps of FlexRIC.
3. It writes the result in `code/xapp/build/xapp_kpi2_mcs_entropy`.

The end of a good build looks like this:

```
ALL TESTS PASSED
Built /ProjetCell/SU-Projects-main/KPI2-Deliverables/code/xapp/build/xapp_kpi2_mcs_entropy
```

## The settings of the xApp

You can change the behaviour of the xApp without changing the code. You write the setting **before** the command:

```bash
KPI2_WINDOW=20 KPI2_CSV=/tmp/test.csv code/xapp/build/xapp_kpi2_mcs_entropy
```

| Setting | Meaning | Normal value |
|----|------|---|
| `KPI2_PERIOD_MS` | Time between two reports, in milliseconds | 1000 |
| `KPI2_WINDOW` | Size of the window, in reports | 10 |
| `KPI2_LAYERS` | Number of layers to ask for. 1 is enough here and it is lighter | 8 |
| `KPI2_CSV` | Name of the result file | no file |
| `KPI2_RAW` | Name of the file with the raw histograms | no file |
| `KPI2_MODE` | `all`, or `std` for the standard KPIs only | all |
| `XAPP_DURATION` | Stop alone after this number of seconds | no stop |
