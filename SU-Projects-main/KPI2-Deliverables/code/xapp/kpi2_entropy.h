/* KPI 2 - MCS Distribution Entropy: pure computation, no FlexRIC dependency (tested by test_entropy.c).
 *
 *   H = - sum over m of p(m) * log2 p(m),   p(m) = PRB(m) / sum of PRB      [bits]
 *
 * PRB(m) = PRBs scheduled with MCS m during the window (CARR.PDSCHMCSDist, 3GPP TS 28.552 5.1.1.12.1).
 * A bin is one (MCS table, MCS index) pair. Layers are summed. */
#ifndef KPI2_ENTROPY_H
#define KPI2_ENTROPY_H
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <string.h>

#define KPI2_TABLES 3
#define KPI2_MCS 32
#define KPI2_BINS (KPI2_TABLES * KPI2_MCS)
#define KPI2_MAX_WINDOW 120

typedef struct {
  uint32_t last[KPI2_BINS];                    // last cumulative counters received
  bool has_last;
  uint32_t ring[KPI2_MAX_WINDOW][KPI2_BINS];   // PRBs of each of the last reports
  int len, pos, window;                        // reports stored, next slot, window size in reports
} kpi2_t;

typedef struct {
  bool valid;                                  // false: not enough PRBs to compute a distribution
  double entropy, mean_mcs, top_share;         // [bits], [MCS index], share of the most used MCS
  uint64_t prb;
  int used_bins;
} kpi2_result_t;

static inline kpi2_result_t kpi2_compute(const uint64_t hist[KPI2_BINS], uint64_t min_prb)
{
  kpi2_result_t r = {0};
  uint64_t top = 0;
  double mcs_sum = 0;
  for (int i = 0; i < KPI2_BINS; i++) {
    r.prb += hist[i];
    mcs_sum += (double)hist[i] * (i % KPI2_MCS);
    if (hist[i] > top) top = hist[i];
    if (hist[i] > 0) r.used_bins++;
  }
  if (r.prb == 0 || r.prb < min_prb) return r;
  for (int i = 0; i < KPI2_BINS; i++) {
    if (hist[i] == 0) continue;
    const double p = (double)hist[i] / r.prb;
    r.entropy -= p * log2(p);
  }
  if (r.entropy < 0) r.entropy = 0;            // avoid "-0.0"
  r.mean_mcs = mcs_sum / r.prb;
  r.top_share = (double)top / r.prb;
  r.valid = true;
  return r;
}

/* The gNB counters only grow, so a report is useful only as a difference with the previous one.
 * Returns false for the first report and after a counter reset (gNB restart). */
static inline bool kpi2_add_report(kpi2_t* k, const uint32_t counters[KPI2_BINS])
{
  bool ok = k->has_last;
  uint32_t delta[KPI2_BINS];
  for (int i = 0; i < KPI2_BINS; i++) {
    delta[i] = counters[i] - k->last[i];       // unsigned: correct even if the 32-bit counter wraps
    if (delta[i] > UINT32_MAX / 2) ok = false; // went backwards: reset
  }
  memcpy(k->last, counters, sizeof(k->last));
  if (k->has_last && !ok) k->len = k->pos = 0;
  k->has_last = true;
  if (!ok) return false;
  memcpy(k->ring[k->pos], delta, sizeof(delta));
  k->pos = (k->pos + 1) % k->window;
  if (k->len < k->window) k->len++;
  return true;
}

/* Sum of the last n reports (n <= window) */
static inline void kpi2_histogram(const kpi2_t* k, int n, uint64_t hist[KPI2_BINS])
{
  memset(hist, 0, KPI2_BINS * sizeof(hist[0]));
  if (n > k->len) n = k->len;
  for (int j = 1; j <= n; j++) {
    const uint32_t* r = k->ring[(k->pos - j + k->window) % k->window];
    for (int i = 0; i < KPI2_BINS; i++) hist[i] += r[i];
  }
}
#endif
