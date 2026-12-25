# The code, explained piece by piece

This chapter is for the readers who want to understand the C code. If you do not program, you can jump to chapter 16. The complete source code is in Appendix A.

## Part 1: the calculation (kpi2_entropy.h)

### The sizes

```c
#define KPI2_TABLES 3
#define KPI2_MCS 32
#define KPI2_BINS (KPI2_TABLES * KPI2_MCS)
#define KPI2_MAX_WINDOW 120
```

A `#define` gives a name to a number. `KPI2_BINS` is 3 × 32 = 96: the number of boxes after we add the layers. The window can be at most 120 reports.

### The memory of the KPI

```c
typedef struct {
  uint32_t last[KPI2_BINS];
  bool has_last;
  uint32_t ring[KPI2_MAX_WINDOW][KPI2_BINS];
  int len, pos, window;
} kpi2_t;
```

A `struct` is a box with several things inside. This one is the memory of our KPI:

| Name | What it remembers |
|---|------|
| `last` | The last counters received. We need them for the subtraction |
| `has_last` | Did we already receive one report? |
| `ring` | The PRBs of each of the last seconds |
| `len` | How many seconds we have now (1, 2, 3... up to 10) |
| `pos` | Where to write the next second |
| `window` | The size of the window: 10 |

**Why "ring"?** It is a circle. Imagine a clock with 10 positions. Each second we write in the next position. After position 10, we go back to position 1 and we write over the old value. Like this, the oldest second disappears by itself. We never need to move the data.

### The entropy

This is the most important function of the project. Here is its heart:

```c
for (int i = 0; i < KPI2_BINS; i++) {
  if (hist[i] == 0) continue;
  const double p = (double)hist[i] / r.prb;
  r.entropy -= p * log2(p);
}
```

| Line | In simple words |
|----|------|
| `for (...)` | Look at each of the 96 boxes, one after the other |
| `if (hist[i] == 0) continue;` | An empty box? Go to the next one (the log of zero does not exist) |
| `p = hist[i] / r.prb` | The share of this box: its PRBs divided by all the PRBs |
| `r.entropy -= p * log2(p)` | Subtract p × log~2~ p. It is the formula, with the minus sign |

That is all. **The formula of the project is four lines of code.** All the rest is there to bring the right numbers to these four lines.

Before the loop, there is a safety check:

```c
if (r.prb == 0 || r.prb < min_prb) return r;
```

"If there are no PRBs, or fewer than 100, stop here and say: not valid." The result `valid` stays `false`, and the screen shows `(no data)`.

### The subtraction

```c
for (int i = 0; i < KPI2_BINS; i++) {
  delta[i] = counters[i] - k->last[i];
  if (delta[i] > UINT32_MAX / 2) ok = false; // went backwards: reset
}
```

`delta` is "new − old". The second line is a protection. When the gNB restarts, its counters go back to zero. Then "new − old" would be a negative number. In the computer, a negative number in this type becomes a gigantic positive number. So if the difference is gigantic, we understand: *the gNB was restarted*. We forget everything and start again.

There is a second trap. A counter of 32 bits can count up to about 4.29 billion. After that, it goes back to 0, like an old car that shows 99 999 and then 00 000. With this type of number, the subtraction still gives the right answer. One of our 14 tests checks it.

## Part 2: the communication (xapp_kpi2_mcs_entropy.c)

### Prepare the subscription

```c
for (uint32_t x = 1; x <= (uint32_t)layers; x++)
  for (uint32_t y = 1; y <= KPI2_TABLES; y++)
    for (uint32_t z = 0; z < KPI2_MCS; z++, n++) {
      m->label_info_lst[n].distBinX = new_u16(x);
      m->label_info_lst[n].distBinY = new_u16(y);
      m->label_info_lst[n].distBinZ = new_u16(z);
    }
```

Three loops, one inside the other. They write the list of all the boxes that we want: layer 1, table 1, MCS 0; layer 1, table 1, MCS 1; and so on. With 8 layers, this makes 768 lines on the order form.

### Read the answer

```c
size_t rec = 0;
for (size_t i = 0; i < m->meas_info_lst_len; i++) {
  ...
  for (size_t z = 0; z < info->label_info_lst_len; z++, rec++) {
    ...
    counters[table * KPI2_MCS + mcs] += ...int_val; // sum over layers
  }
}
```

The answer is one long list of numbers, without names. We know the meaning of a number only by its **position**: the first answer is for the first question, the second for the second...

So we need a finger that follows the list. This finger is `rec`. It goes forward by one at each number, and it never goes back. This is precisely the point where the FlexRIC example makes a mistake.

The `+=` adds the layers: all the boxes with the same table and the same MCS go together.

### The function that is called every second

```c
static void on_kpm(sm_ag_if_rd_t const* rd)
```

FlexRIC calls this function each time a message arrives. It is like a doorbell. Inside:

1. If the message contains the KPIs of the phone (format 3), read them and keep them.
2. If the message contains the counters of the cell (format 1): subtract, put in the window, compute, print.

**The lock.** Two messages can arrive almost at the same time. If two people write on the same paper together, the result is a mess. So there is a key (`pthread_mutex_lock`). The first one takes the key, writes, and gives the key back. The second one waits.

### Start and stop

The function `main` is the beginning of the program:

| Step | Code | In simple words |
|--|----|------|
| 1 | `env_int`, `env_file` | Read the settings |
| 2 | `init_xapp_api` | Connect to the RIC |
| 3 | `e2_nodes_xapp_api` | Ask: "Which antennas are here?" |
| 4 | `report_sm_xapp_api` | Subscribe |
| 5 | `xapp_wait_end_api` | Wait until Ctrl+C or the end of the time |
| 6 | `rm_report_sm_xapp_api` | Unsubscribe, politely |

If there is no antenna, the program says `No E2 node connected to the RIC` and stops.

## Part 3: what is really ours, and what is not?

It is important to be clear about this in front of a teacher.

| Part | Who made it |
|----|-----|
| The gNB, the phone, the core network | OpenAirInterface (free software) |
| The RIC and the functions to subscribe | FlexRIC (free software) |
| The MCS counter in the gNB | OpenAirInterface, from a 3GPP definition |
| The general structure of the xApp | We started from the FlexRIC example `xapp_kpm_moni.c` |
| **The entropy, the window, the reading of the table, the CSV files** | **This project** |
| **The channel control, the experiments, the analysis** | **This project** |
