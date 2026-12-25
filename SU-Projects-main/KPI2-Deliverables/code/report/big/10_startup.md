# What happens when we start the network

We start everything with **one command**. But behind it, many things happen, in a precise order. Let us look.

```bash
code/scripts/testbed.sh start
```

## The order is important

You cannot open a shop before the electricity arrives. Here it is the same: each program needs the previous one.

![The order of the start. Each step waits for the previous one.](../../results/plots/big_start.png){width=100%}

| Step | What starts | How the script knows that it is ready |
|--|----|------|
| 0 | Settings of the Linux kernel | It reads the values |
| 1 | The 9 containers of the core | Docker says "healthy" for all of them |
| 2 | The RIC | It listens on the port 36421 |
| 3 | The gNB | It listens on the port 4043, and the RIC answered "E2 SETUP RESPONSE" |
| 4 | The phone | The network interface `oaitun_ue1` has an IP address |

The script **waits** for each step before the next one. If a program stops, the script says which one and which log file to read.

:::: example
**Why not simply wait 30 seconds?** Because sometimes 5 seconds are enough and sometimes 60 are needed. It is better to *check* than to *guess*. A script that checks is more reliable.
::::

## What the screen shows

At the end, you see one important line:

```
Ready. UE IP: 10.0.0.3
```

It means: the core is ready, the RIC is ready, the gNB is ready, and the phone is connected with the address 10.0.0.3.

## Two scripts: cell.sh and testbed.sh

You will see two names. What is the difference?

- **`deploy/cell.sh`** starts the **normal** network. The radio is always perfect.
- **`code/scripts/testbed.sh`** starts the **same** network, with a phone whose radio can be made **better or worse** by our scripts.

`testbed.sh` is very short. It gives a different settings file to `cell.sh` and calls it. For KPI 2, **always use `testbed.sh`**. With `cell.sh`, the command `set_channel.py` does not work, because the phone does not listen to it.

## What changes in the phone settings

There are three differences between the normal phone (`ue.conf`) and ours (`ue_kpi2.conf`):

```
telnetsrv = { listenaddr = "127.0.0.1"; listenport = 9091 ... }
rfsimulator = ( { ... options = ("chanmod"); } );
channelmod = { ... type = "AWGN"; ploss_dB = 0; noise_power_dB = -10; ... };
```

1. `telnetsrv`: the phone opens a small door (port 9091) where we can give orders. The address 127.0.0.1 means "only from this machine", for security.
2. `chanmod`: "please apply a channel model to the signal that you receive".
3. `channelmod`: the description of this model. Simple noise (AWGN), a fixed noise power, and a path loss of 0 at the beginning.

## The status command

```bash
code/scripts/testbed.sh status
```

It gives a health report. This is what a good one looks like:

```
mysql        Up 2 hours (healthy)
oai-amf      Up 2 hours (healthy)
oai-ausf     Up 2 hours (healthy)
oai-ext-dn   Up 2 hours (healthy)
oai-nrf      Up 2 hours (healthy)
oai-smf      Up 2 hours (healthy)
oai-udm      Up 2 hours (healthy)
oai-udr      Up 2 hours (healthy)
oai-upf      Up 2 hours (healthy)
ric          running (pid 351771)
gnb          running (pid 559540)
ue           running (pid 559835)
UE IP        10.0.0.3
ping UE -> ext-dn   ok
```

Read it like a doctor:

| Line | Good | Bad |
|----|----|----|
| The nine containers | `healthy` | `unhealthy`, `Exited`, or missing |
| ric, gnb, ue | `running` | `NOT running` |
| UE IP | an address | `none` |
| ping | `ok` | `FAILED` |

The last line is the best test. A **ping** is a small "hello" sent by the phone to the server, through all the network. If the server answers, everything between them works.
