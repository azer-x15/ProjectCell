/* Unit tests of kpi2_entropy.h with values that can be checked by hand */
#include "kpi2_entropy.h"
#include <stdio.h>
static int failed;
#define CHECK(name, cond) do { int passed = (cond); printf("%s  %s\n", passed ? "PASS" : "FAIL", name); failed += !passed; } while (0)
static bool near(double a, double b) { return fabs(a - b) < 1e-9; }
int main(void)
{
  uint64_t h[KPI2_BINS] = {0};
  CHECK("empty histogram is not valid", !kpi2_compute(h, 0).valid);
  h[20] = 500;
  kpi2_result_t r = kpi2_compute(h, 0);
  CHECK("one MCS: H = 0 bit, mean 20, share 1", r.valid && near(r.entropy, 0) && near(r.mean_mcs, 20) && near(r.top_share, 1));
  CHECK("too few PRBs is not valid", !kpi2_compute(h, 501).valid);
  h[22] = 500;
  CHECK("two equal MCS: H = 1 bit", near(kpi2_compute(h, 0).entropy, 1));
  h[21] = 1000;
  CHECK("shares 1/4 1/4 1/2: H = 1.5 bits", near(kpi2_compute(h, 0).entropy, 1.5));
  for (int i = 0; i < KPI2_BINS; i++) h[i] = i < 16 ? 7 : 0;
  CHECK("16 equal MCS: H = 4 bits", near(kpi2_compute(h, 0).entropy, 4));

  kpi2_t k = {.window = 2};
  uint32_t c[KPI2_BINS] = {0};
  c[5] = 1000000;
  CHECK("first report gives no value", !kpi2_add_report(&k, c));
  c[5] += 100; CHECK("second report is accepted", kpi2_add_report(&k, c));
  kpi2_histogram(&k, 2, h);
  CHECK("only the difference is counted", h[5] == 100);
  c[6] += 100; kpi2_add_report(&k, c); kpi2_histogram(&k, 2, h);
  CHECK("window of 2 reports: H = 1 bit", near(kpi2_compute(h, 0).entropy, 1));
  c[6] += 100; kpi2_add_report(&k, c); kpi2_histogram(&k, 2, h);
  CHECK("oldest report leaves the window: H = 0", near(kpi2_compute(h, 0).entropy, 0) && h[6] == 200);
  memset(c, 0, sizeof(c));
  CHECK("counter reset is detected", !kpi2_add_report(&k, c) && k.len == 0);
  c[7] = 50; CHECK("works again after a reset", kpi2_add_report(&k, c));
  kpi2_t w = {.window = 2}; uint32_t d[KPI2_BINS] = {0};
  d[3] = UINT32_MAX - 9; kpi2_add_report(&w, d); d[3] = 10; bool ok = kpi2_add_report(&w, d); kpi2_histogram(&w, 1, h);
  CHECK("32-bit counter wrap is handled", ok && h[3] == 20);
  printf("%s\n", failed ? "SOME TESTS FAILED" : "ALL TESTS PASSED");
  return failed != 0;
}
