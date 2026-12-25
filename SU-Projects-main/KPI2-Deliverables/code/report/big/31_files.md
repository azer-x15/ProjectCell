# The map of the project

## The main folder

```
/ProjetCell
├── CELL_Projects.pdf            the official subject
├── deploy/                      install, start and stop the 5G network
└── SU-Projects-main/
    ├── cn/                      settings of the core network
    ├── confs/                   settings of the gNB and of the phone
    └── KPI2-Deliverables/       OUR WORK
```

## Our folder

```
KPI2-Deliverables/
├── report.pdf                   the official report (10 pages)
├── report_simple.pdf            the short and simple report
├── report_simple_fr.pdf         the same in French
├── big_report.pdf               this book
├── README.md                    how to install, run, reproduce
├── KPI_DEFINITION.md            the formal definition
├── TRACEABILITY.md              each requirement and its proof
├── PROGRESS.md                  what is done
├── guide/                       how to test and understand (EN and FR)
├── demo/demo.sh                 the one-minute demonstration
├── code/
│   ├── xapp/                    the source of our xApp, and its tests
│   ├── scripts/                 the channel, the experiments, the analysis
│   ├── config/ue_kpi2.conf      the phone with a controllable radio
│   └── report/                  the sources of the reports
└── results/
    ├── raw/                     the raw data of each run
    ├── processed/               the tables
    ├── plots/                   the pictures
    └── logs/                    versions, build, campaign
```

## Which file answers which question?

| Question | File |
|-----|-----|
| What is the exact formula? | `KPI_DEFINITION.md` |
| Where is the formula in the code? | `code/xapp/kpi2_entropy.h` |
| How does the xApp subscribe? | `code/xapp/xapp_kpi2_mcs_entropy.c` |
| How does the signal move? | `code/scripts/channel.py` and `set_channel.py` |
| What was measured in the slow test? | `results/raw/slow-1`, `slow-2`, `slow-3` |
| The average of each scenario? | `results/processed/scenarios.md` |
| Which KPI detects what? | `results/processed/detection.md` |
| The cost? | `results/processed/overhead.md` |
| The exact versions of the programs? | `results/logs/environment.txt` |
| Did we answer all the questions of the subject? | `TRACEABILITY.md` |

## The requirements of the subject, and our answer

| The subject asks | Our answer | Chapter |
|-----|------|--|
| Phase 1: reproduce the baseline | Three runs at full speed | 20 |
| Phase 2: formal definition | Unit, window, scope, formula | 13 |
| Phase 3: implementation | An xApp, "derived KPI" path | 14, 15 |
| Phase 4: controlled impact, before / during / after | Static, slow, fast (and two more) | 19, 20 |
| Phase 5: diagnostic power against the standard KPIs | The detection table | 22 |
| Phase 6: overhead | CPU, memory, E2 traffic | 23 |
| Failure-mode analysis | The blocked MCS, the limits | 20, 24 |
| Reproducibility | Scripts, raw data, exact versions | 18, 25 |
