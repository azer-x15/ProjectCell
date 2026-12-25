# All the commands in one place

Keep this chapter near you during the tests. Before any command:

```
$ sudo -i
$ cd /ProjetCell/SU-Projects-main/KPI2-Deliverables
```

## The network

| I want to... | Command |
|----|-------|
| Start | `code/scripts/testbed.sh start` |
| Check | `code/scripts/testbed.sh status` |
| Restart the antenna and the phone | `code/scripts/testbed.sh restart` |
| Stop all | `code/scripts/testbed.sh stop` |

## The channel

| I want... | Command |
|----|-------|
| A stable channel | `code/scripts/set_channel.py stable` |
| Slow fading | `code/scripts/set_channel.py slow` |
| Fast fading | `code/scripts/set_channel.py fast` |
| The best signal | `code/scripts/set_channel.py 0` |
| A very bad signal | `code/scripts/set_channel.py 18` |

## The traffic

| I want... | Command |
|----|-------|
| The server | `docker exec -it oai-ext-dn iperf3 -s` |
| To stop an old server | `docker exec oai-ext-dn pkill iperf3` |
| 6 Mbit/s | `iperf3 -c 192.168.70.135 -B $UE -R -u -b 6M -l 1300 -t 600` |
| 10 Mbit/s | the same with `-b 10M` |
| The maximum | `iperf3 -c 192.168.70.135 -B $UE -R -t 15` |
| A ping | `ping -I $UE -c 5 192.168.70.135` |

The address of the phone, before the traffic:

```
$ UE=$(ip -4 -o addr show oaitun_ue1 | awk '{print $4}' | cut -d/ -f1); echo $UE
```

## The KPI

| I want... | Command |
|----|-------|
| To watch it | `code/xapp/build/xapp_kpi2_mcs_entropy` |
| To save it | `KPI2_CSV=/tmp/t.csv code/xapp/build/xapp_kpi2_mcs_entropy` |
| A window of 20 s | `KPI2_WINDOW=20 code/xapp/build/xapp_kpi2_mcs_entropy` |
| To stop alone after 60 s | `XAPP_DURATION=60 code/xapp/build/xapp_kpi2_mcs_entropy` |

## The automatic experiments

| I want... | Command |
|----|-------|
| The demonstration (1 minute) | `demo/demo.sh` |
| All the experiments (50 minutes) | `code/scripts/campaign.sh /tmp/kpi2/raw` |
| The tables and pictures of these runs | `code/scripts/analyze.py /tmp/kpi2` |

:::: warning
`campaign.sh` keeps the machine busy for about 50 minutes and restarts the antenna many times. Do not use the network for something else during this time.
::::

## What good looks like, in one table

| Test | H | MCS | Throughput | PRB used |
|---|---|---|---|---|
| Stable | ~0 | 13 | 6.17 | ~31 % |
| Slow | ~3 | ~12 | 6.17 | 17 to 60 % |
| Fast | ~1.3 | ~8.5 | 6.17 | ~47 % |
| 10 Mbit/s | ~0 | 13 | ~10.3 | ~52 % |
| 18 dB | ~0 | 2 | ~3.6 | ~90 % |
| Maximum | below 0.8 | ~24 | 35 to 48 | 70 to 96 % |
| MCS blocked | 0 | 6 | 6.17 | ~64 % |
