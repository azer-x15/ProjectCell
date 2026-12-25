# KPI 2: MCS Distribution Entropy

CELL, Project 3. This KPI shows if the modulation and coding scheme (MCS) of a UE is moving, even when the
throughput does not change. It is computed in an xApp from the standard counter `CARR.PDSCHMCSDist`.

| Folder or file | Content |
|---|---|
| `report.pdf` | the report |
| `big_report.pdf` | The long book (174 pages): abbreviations, 5G and the architecture, the KPI, the code, how to test it yourself, good results, problems, exercises. Built by `code/report/build_big_report.sh` from the saved data |
| `report_simple.pdf` | short version of the report, without technical details |
| `guide/how_to_test.txt` | commands to test everything by hand, in 4 terminals |
| `guide/how_to_understand.pdf` | how to read the values: units, meaning, conclusions |
| `report_simple_fr.pdf`, `guide/comment_tester_fr.txt`, `guide/comment_comprendre_fr.pdf` | the same three files in French |
| `KPI_DEFINITION.md` | formal definition: unit, window, scope, formula |
| `code/xapp/` | xApp source, unit tests, build script |
| `code/scripts/` | testbed, channel control, experiments, overhead, analysis |
| `code/config/` | UE configuration with a controllable channel |
| `results/raw/` | one folder per experiment run |
| `results/processed/`, `results/plots/` | tables and figures made from the raw data |
| `results/logs/` | versions, build and unit tests, campaign logs |
| `demo/` | `demo.sh`: a 65 s live demo to record |
| `TRACEABILITY.md` | each requirement of the subject and its evidence |

## 1. Setup

The testbed (5G core, OAI, FlexRIC) must be installed first: see `/ProjetCell/deploy/README.md`. Then, as root:

```bash
apt install python3-matplotlib python3-numpy tcpdump iperf3
cd SU-Projects-main/KPI2-Deliverables
code/xapp/build.sh             # runs 14 unit tests, then builds the xApp
```

## 2. See the KPI live

```bash
code/scripts/testbed.sh start  # core, RIC, gNB, UE with a controllable channel
KPI2_CSV=/tmp/kpi2.csv XAPP_DURATION=60 code/xapp/build/xapp_kpi2_mcs_entropy
```

The xApp prints one line per second (entropy, mean MCS, throughput). It needs downlink traffic to give a value.

## 3. Reproduce the main result (2 minutes)

```bash
cd code/scripts
./testbed.sh restart
./run_experiment.py --out /tmp/slow --rate 6M before:20:const,8 during:40:sine,8,5,10 after:20:const,8
```

Expected in `/tmp/slow/kpi2.csv`: `thp_dl_kbps` stays near 6170 all the time, and `entropy_bits` goes from 0 to about 3
during the fading, then back to 0.

## 4. Reproduce everything (about 50 minutes)

```bash
./campaign.sh /tmp/kpi2/raw    # all runs in a new folder (without argument: results/raw, finished runs are skipped)
./analyze.py /tmp/kpi2         # tables and plots of these runs (without argument: results/)
```

## xApp settings (environment variables)

| Variable | Meaning | Default |
|---|---|---|
| `KPI2_PERIOD_MS` | report period | 1000 |
| `KPI2_WINDOW` | window, in reports | 10 |
| `KPI2_CSV`, `KPI2_RAW` | output files: KPIs, raw histograms | none |
| `KPI2_LAYERS` | layers requested (1 is enough in this testbed, and sends much less E2 traffic) | 8 |
| `KPI2_MODE` | `all`, or `std` = standard KPIs only | all |
| `XAPP_DURATION` | run time in seconds | FlexRIC default |

## Problems and solutions

| Problem | Solution |
|---|---|
| `The radio link does not work` | `./testbed.sh restart`. The UE does not recover from a path loss of 20 dB or more. |
| `No E2 node connected to the RIC` | `./testbed.sh status`, then `restart` |
| Entropy is empty | No downlink traffic, or fewer than 100 PRBs in the window |
| Traffic stops for 1-2 s | gNB or UE is running on CPU 0. Start them with `testbed.sh`, which avoids it. |
| `WARNING: n UEs connected` | OAI counts the MCS per cell. The value is per UE only with one UE. |

## Build the report again

```bash
apt install pandoc weasyprint fonts-dejavu
code/report/build_report.sh
```
