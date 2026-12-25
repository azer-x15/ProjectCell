# Appendix A: the complete source code {.unnumbered .appendix}

Here is the complete code of the KPI. The chapter 15 explains the important parts. The files are in the folder `code/`.

@@CODE xapp/kpi2_entropy.h c The calculation
@@CODE xapp/xapp_kpi2_mcs_entropy.c c The xApp
@@CODE xapp/test_entropy.c c The unit tests
@@CODE xapp/build.sh bash How the xApp is built
@@CODE scripts/channel.py python The channel
@@CODE scripts/set_channel.py python The channel, by hand
@@CODE scripts/run_experiment.py python One experiment
@@CODE scripts/campaign.sh bash All the experiments
@@CODE scripts/measure_overhead.py python The measure of the cost
@@CODE scripts/testbed.sh bash Start and stop

# Appendix B: the experiments, second by second {.unnumbered .appendix}

These tables come directly from the files `results/raw/*/kpi2.csv`. Nothing was changed, only rounded. The second 0 is the beginning of the change. "H, 10 s" is our KPI. "H, last second" is the same calculation with one second only.

How to use them: when you do your own test, compare your screen with these lines.

@@TABLES
