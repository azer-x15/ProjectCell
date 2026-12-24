# KPI 2: MCS Distribution Entropy (formal definition)

| Item | Value |
|---|---|
| Name | `CARR.PDSCHMCSEntropy` (our name, not a 3GPP counter) |
| Source | `CARR.PDSCHMCSDist`, 3GPP TS 28.552 §5.1.1.12.1: PRBs scheduled in downlink with each MCS |
| Unit | bit |
| Range | 0 to log2(number of MCS values): 0 to 4.9 bits with the 29 MCS (0-28) of the MCS table used here |
| Report period | 1 s |
| Aggregation window | W = 10 s, sliding, updated every second |
| Scope | per UE (see note) |
| Valid if | at least 100 PRBs are used in the window; otherwise no value |

**Formula.** For the window ending at time t:

    PRB(m) = counter_m(t) - counter_m(t - W)
    p(m)   = PRB(m) / sum of all PRB
    H      = - sum of p(m) * log2( p(m) )        (MCS with p(m) = 0 are skipped)

**How to read it.** H = 0: one single MCS was used. H = 1: like two MCS used equally. H = 3: like eight MCS.
Read it with the mean MCS: H says *how much* the MCS moves, the mean says *where* it is.

**Per-UE scope.** OAI counts `CARR.PDSCHMCSDist` per cell. Our tests have exactly one UE, so cell = UE.
The xApp writes the number of UEs (`n_ue`) and prints a warning if it is not 1.

**Why a difference.** The gNB counter never goes back to zero. Each report is useful only after subtracting the previous one.

These settings were fixed before the official experiments.
