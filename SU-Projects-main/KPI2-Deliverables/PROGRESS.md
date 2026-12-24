# Progress

| Step | Status |
|---|---|
| Requirements re-read in the PDF | done |
| Baseline of the testbed checked | done |
| KPI formally defined | done |
| xApp written, 14 unit tests pass | done |
| Channel control and experiment tools | done |
| Official experiments: 21 runs + overhead, no failed run | done |
| Analysis, plots, tables | done |
| Report, README, final audit (`TRACEABILITY.md`) | done |
| Quick command of the README run from start to end | done |
| Names of the group on the report | **to do by the group** |
| Screen recording (optional): run `demo/demo.sh` | **to do by the group** |

## Problems solved
- Downlink stopped for 1-2 s at random: `oai-upf` is pinned to CPU 0 and was blocked by OAI threads. The gNB and UE now use the other CPUs.
- The stock `xapp_kpm_moni` reads wrong values after the first multi-bin measurement (index `i + z`). Our xApp uses a running index.
- The link does not recover after a path loss of 20 dB or more: experiments stay between 3 and 13 dB, and each run checks the link.
