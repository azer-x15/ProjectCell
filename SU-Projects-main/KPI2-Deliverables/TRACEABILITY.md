# Requirements of `CELL_Projects.pdf` and evidence

| Official requirement | Implementation | Test / evidence | Deliverable | Status |
|---|---|---|---|---|
| Phase 1: baseline, standard KPMs, one UE, saturated iperf3, stable channel | `campaign.sh`, runs `baseline-1` to `3` | `results/processed/baseline.md` | Report §2 | Done |
| Phase 2: formal definition (unit, window, scope, formula) | `KPI_DEFINITION.md` | Definition in commit `05fd88c`, before the experiments; the range was corrected later (4.8 to 4.9 bits) | Report §3 | Done |
| Phase 3: implementation, "Derived KPI" path | `code/xapp/` | 14 unit tests; `results/processed/check_entropy.txt` | Code + README | Done |
| Phase 4: controlled impact in RFsim, KPI and standard KPIs before, during, after | `run_experiment.py`, `channel.py` | `results/raw/`, `timeline.png` | Report §4 | Done |
| Experiment of the KPI table: static, slow fade, fast fade at equal average throughput | Runs `static`, `slow`, `fast`, 3 times each | `results/processed/scenarios.md` | Report §4 | Done (equal by constant 6 Mbit/s traffic, not by saturated traffic) |
| Blind spot: "stable link" vs "correctly adapted link" | Runs `frozen` (MCS blocked) | `timeline_blocked.png`, `scenarios.md` | Report §5 | Done (entropy must be read with the CQI) |
| Phase 5: diagnostic power (earlier, sharper, more specific) | `analyze.py`, runs `load` (added after the first results) | `results/processed/detection.md` | Report §4 | Done |
| Phase 6: overhead, CPU, memory, E2 traffic | `measure_overhead.py` | `results/raw/overhead.csv`, `results/processed/overhead.md` | Report §4 | Done |
| Deliverable 1: formal KPI definition | | | `KPI_DEFINITION.md` | Done |
| Deliverable 2: code + build instructions | | Built and run on this VM | `code/xapp/`, `README.md` | Done |
| Deliverable 3: RFsim experiment description with scripts | | | Report §4, `code/scripts/` | Done |
| Deliverable 4: comparison table against the closest standard KPI | | | Report §4 | Done |
| Deliverable 5: overhead discussion | | | Report §4 | Done |
| Package: `README.md`, `code/`, `results/`, `report.pdf` (8-12 pages, 7 sections) | | 10 pages, 7 sections | This folder | Done |
| Package: `demo/`, short screen recording (optional) | `demo/demo.sh` | Script tested | `demo/` | **To do by the group: record the screen** |
| Names of the group on the report | | | `report.pdf`, page 1 | **To do by the group** |
