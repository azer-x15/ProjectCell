# When something does not work

Do not panic. In a network with 13 programs, something can stop. Follow the method.

## The first thing to do

```
$ code/scripts/testbed.sh status
```

Look for the first line that is not good. Start with this one. Often, the other problems come from it.

## What I see, why, and what to do

| What I see | Probable reason | What to do |
|-----|-----|------|
| `H=(no data)` | No download | Terminal 3: is iperf3 running? Did you write `-R` and `-B $UE`? |
| `No E2 node connected to the RIC` | The gNB is not connected to the RIC | `testbed.sh restart` |
| `echo $UE` gives an empty line | The phone has no address | `testbed.sh restart`, then the `UE=...` line again |
| `The phone (UE) is not running` when you use `set_channel.py` | The phone stopped, or the network was started with `cell.sh` | `testbed.sh restart` |
| H is always 0 even with `slow` | The channel does not move, or the MCS is blocked | Look at the MCS. If it is 6: you forgot to restart after the test G |
| H is not 0 with `stable` | You did not wait enough | Wait 15 seconds. Look also if `slow` is still running in the terminal 2 |
| Throughput lower than 6 | The signal is too bad | `set_channel.py stable` |
| Delay very high after the test E | The queue is still full | Wait 20 seconds |
| `UEs=0` | The phone is lost | `testbed.sh restart` |
| `Permission denied` | You are not the administrator | `sudo -i`, then `cd` again |
| `No such file or directory` | You are not in the right folder | `cd /ProjetCell/SU-Projects-main/KPI2-Deliverables` |

## The universal repair

In 9 cases out of 10, this repairs everything:

1. Ctrl + C in the four terminals.
2. `$ code/scripts/testbed.sh restart` (new antenna and new phone, about 10 to 30 seconds).
3. `$ code/scripts/testbed.sh status`: the last line must be `ok`.
4. Start again from the step 2 of chapter 25.

:::: warning
After a restart, the address of the phone can change. **Always** run the `UE=...` line again in the terminal 3.
::::

## If this is not enough

Stop everything and start everything:

```
$ code/scripts/testbed.sh stop
$ code/scripts/testbed.sh start
```

## After a restart of the VM

Nothing of ours starts alone when the machine starts (only Docker does). Run `testbed.sh start`. The first start can be a little longer.

## Read the logs

Each program writes a diary. When it stops, the last lines often say why.

| Program | Diary |
|---|----|
| gNB | `/opt/cell/run/gnb.log` |
| Phone | `/opt/cell/run/ue.log` |
| RIC | `/opt/cell/run/ric.log` |
| A container | `docker logs oai-amf` (or another name) |

To see the last 30 lines:

```
$ tail -30 /opt/cell/run/gnb.log
```

**Useful lines to look for in the diary of the gNB:**

| Line | Meaning |
|----|-----|
| `E2 SETUP RESPONSE rx` | The RIC accepted the antenna |
| `CSI [CQI 8 ...` | The mark given by the phone |
| `BLER ... MCS (0) 13` | The errors, and the MCS of now |
| `Assertion ... failed` | The program found a serious problem and stopped |

## What you must not do

- Do not change the files in `/opt/cell/openairinterface5g`. You would have to compile again (it is long).
- Do not use a path loss above 18 dB.
- Do not start two times the same program in two terminals.
- Do not delete the folder `results/raw`: it contains the proof of our work.
