/* KPI 2 xApp - MCS Distribution Entropy ("Derived KPI" path: no change in the gNB / E2 agent).
 *
 * Two standard KPM subscriptions:
 *   REPORT style 1 (E2 node): CARR.PDSCHMCSDist -> histogram -> entropy (kpi2_entropy.h)
 *   REPORT style 4 (per UE) : DRB.UEThpDl, DRB.RlcSduDelayDl, RRU.PrbTotDl, ... -> reference KPIs
 * The gNB counts CARR.PDSCHMCSDist per cell. With exactly one connected UE it is the per-UE histogram;
 * column n_ue shows it, and a warning is printed otherwise.
 *
 * Settings (environment variables):
 *   KPI2_PERIOD_MS  report period (default 1000)       KPI2_CSV   result file, one line per report
 *   KPI2_WINDOW     window in reports (default 10)     KPI2_RAW   raw PRB histogram of each report
 *   KPI2_MODE       all | std (only the style 4 KPIs, used to measure the overhead)
 *   KPI2_LAYERS     layers requested, 1-8 (default 8). PRBs sent with more layers are not counted, but
 *                   fewer layers mean less E2 traffic: use the number of antennas of the cell.
 *   XAPP_DURATION   run time in s (read by FlexRIC)
 *
 * Derived from FlexRIC examples/xApp/c/monitor/xapp_kpm_moni.c (LicenseRef-CSSL-1.0). */
#include "src/xApp/e42_xapp_api.h"
#include "src/util/e.h"
#include "src/util/time_now_us.h"
#include "kpi2_entropy.h"
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

#define KPM_RAN_FUNCTION 2
#define MAX_LAYERS 8
static int layers = MAX_LAYERS;
#define MIN_PRB 100 /* below this, a window holds too little data for a distribution */
static const char MCS_DIST[] = "CARR.PDSCHMCSDist";

enum { THP_DL, DELAY_DL, PRB_DL, VOL_DL, THP_UL, N_STD };
static const char* const std_name[N_STD] = {"DRB.UEThpDl", "DRB.RlcSduDelayDl", "RRU.PrbTotDl", "DRB.PdcpSduVolumeDL", "DRB.UEThpUl"};

static pthread_mutex_t mtx = PTHREAD_MUTEX_INITIALIZER;
static uint32_t period_ms = 1000;
static bool only_std;
static kpi2_t kpi = {.window = 10};
static FILE *csv, *raw;
static double std_val[N_STD];
static size_t n_ue;
static int64_t t0_us, std_time_us;

static int env_int(const char* name, int def, int min, int max)
{
  const char* s = getenv(name);
  if (s == NULL) return def;
  const int v = atoi(s);
  if (v < min || v > max) { fprintf(stderr, "%s must be in [%d, %d]\n", name, min, max); exit(2); }
  return v;
}

static FILE* env_file(const char* name)
{
  const char* path = getenv(name);
  if (path == NULL) return NULL;
  FILE* f = fopen(path, "w");
  if (f == NULL) { perror(path); exit(2); }
  setvbuf(f, NULL, _IOLBF, 0);
  return f;
}

/////////////////////////////// Reception ///////////////////////////////

static void read_ue_kpis(kpm_ind_msg_format_3_t const* msg)
{
  n_ue = msg->ue_meas_report_lst_len;
  for (int i = 0; i < N_STD; i++) std_val[i] = NAN;
  if (n_ue == 0) return;
  kpm_ind_msg_format_1_t const* m = &msg->meas_report_per_ue[0].ind_msg_format_1;
  if (m->meas_data_lst_len == 0) return;
  meas_data_lst_t const* d = &m->meas_data_lst[m->meas_data_lst_len - 1];
  size_t rec = 0; // records are stored one after the other, over all measurements and labels
  for (size_t i = 0; i < m->meas_info_lst_len; i++) {
    for (int k = 0; k < N_STD; k++) {
      if (cmp_str_ba(std_name[k], m->meas_info_lst[i].meas_type.name) != 0) continue;
      const meas_record_lst_t r = d->meas_record_lst[rec];
      if (r.value == INTEGER_MEAS_VALUE) std_val[k] = r.int_val;
      if (r.value == REAL_MEAS_VALUE) std_val[k] = r.real_val;
    }
    rec += m->meas_info_lst[i].label_info_lst_len;
  }
}

static bool read_mcs_counters(kpm_ind_msg_format_1_t const* m, uint32_t counters[KPI2_BINS])
{
  if (m->meas_data_lst_len == 0) return false;
  meas_data_lst_t const* d = &m->meas_data_lst[m->meas_data_lst_len - 1];
  bool found = false;
  size_t rec = 0;
  for (size_t i = 0; i < m->meas_info_lst_len; i++) {
    meas_info_format_1_lst_t const* info = &m->meas_info_lst[i];
    const bool is_mcs = cmp_str_ba(MCS_DIST, info->meas_type.name) == 0;
    for (size_t z = 0; z < info->label_info_lst_len; z++, rec++) {
      label_info_lst_t const* l = &info->label_info_lst[z];
      if (!is_mcs || !l->distBinY || !l->distBinZ || d->meas_record_lst[rec].value != INTEGER_MEAS_VALUE) continue;
      const uint32_t table = *l->distBinY - 1, mcs = *l->distBinZ;
      if (table >= KPI2_TABLES || mcs >= KPI2_MCS) continue;
      counters[table * KPI2_MCS + mcs] += (uint32_t)d->meas_record_lst[rec].int_val; // sum over layers
      found = true;
    }
  }
  return found;
}

static void csv_num(FILE* f, bool valid, double v)
{
  if (valid && !isnan(v)) fprintf(f, ",%.4f", v); else fprintf(f, ",");
}

static void write_line(int64_t now, kpi2_result_t const* win, kpi2_result_t const* one)
{
  const double t = (now - t0_us) / 1e6;
  const bool std_ok = n_ue > 0 && now - std_time_us < 2 * (int64_t)period_ms * 1000; // not a stale value
  printf("%6.1fs  H=%s%.2f bit | mean MCS=%4.1f | throughput=%6.2f Mbit/s | PRB used=%3.0f %% | delay=%5.1f ms | UEs=%zu\n",
         t, win->valid ? "" : "(no data) ", win->entropy, win->mean_mcs, std_ok ? std_val[THP_DL] / 1000 : NAN,
         std_ok ? std_val[PRB_DL] : NAN, std_ok ? std_val[DELAY_DL] / 1000 : NAN, n_ue);
  if (csv == NULL) return;
  fprintf(csv, "%.6f,%.3f", now / 1e6, t);
  csv_num(csv, win->valid, win->entropy);
  csv_num(csv, one->valid, one->entropy);
  csv_num(csv, win->valid, win->mean_mcs);
  csv_num(csv, one->valid, one->mean_mcs);
  csv_num(csv, win->valid, win->top_share);
  fprintf(csv, ",%lu,%d", one->prb, kpi.len);
  for (int i = 0; i < N_STD; i++) csv_num(csv, std_ok, std_val[i]);
  fprintf(csv, ",%zu\n", n_ue);
}

static void on_kpm(sm_ag_if_rd_t const* rd)
{
  assert(rd != NULL && rd->type == INDICATION_MSG_AGENT_IF_ANS_V0 && rd->ind.type == KPM_STATS_V3_0);
  kpm_ind_msg_t const* msg = &rd->ind.kpm.ind.msg;
  const int64_t now = time_now_us();
  pthread_mutex_lock(&mtx);
  if (msg->type == FORMAT_3_INDICATION_MESSAGE) {
    read_ue_kpis(&msg->frm_3);
    std_time_us = now;
    if (n_ue != 1) printf("WARNING: %zu UEs connected, the entropy is per cell, not per UE\n", n_ue);
    if (only_std) { const kpi2_result_t none = {0}; write_line(now, &none, &none); }
  } else if (msg->type == FORMAT_1_INDICATION_MESSAGE) {
    uint32_t counters[KPI2_BINS] = {0};
    if (read_mcs_counters(&msg->frm_1, counters) && kpi2_add_report(&kpi, counters)) {
      uint64_t hist[KPI2_BINS];
      kpi2_histogram(&kpi, 1, hist);
      const kpi2_result_t one = kpi2_compute(hist, MIN_PRB);
      if (raw != NULL) {
        fprintf(raw, "%.6f", now / 1e6);
        for (int i = 0; i < KPI2_BINS; i++) fprintf(raw, ",%lu", hist[i]);
        fputc('\n', raw);
      }
      kpi2_histogram(&kpi, kpi.window, hist);
      const kpi2_result_t win = kpi2_compute(hist, MIN_PRB);
      write_line(now, &win, &one);
    }
  }
  pthread_mutex_unlock(&mtx);
}

/////////////////////////////// Subscriptions ///////////////////////////////

static uint16_t* new_u16(uint16_t v)
{
  uint16_t* p = ecalloc(1, sizeof(*p));
  *p = v;
  return p;
}

static kpm_act_def_format_1_t action_format_1(ric_report_style_item_t const* style, bool mcs_only)
{
  kpm_act_def_format_1_t a = {.gran_period_ms = period_ms};
  a.meas_info_lst = ecalloc(style->meas_info_for_action_lst_len, sizeof(meas_info_format_1_lst_t));
  for (size_t i = 0; i < style->meas_info_for_action_lst_len; i++) {
    const byte_array_t name = style->meas_info_for_action_lst[i].name;
    const bool is_mcs = cmp_str_ba(MCS_DIST, name) == 0;
    if (mcs_only && !is_mcs) continue;
    meas_info_format_1_lst_t* m = &a.meas_info_lst[a.meas_info_lst_len++];
    m->meas_type.type = NAME_MEAS_TYPE;
    m->meas_type.name = copy_byte_array(name);
    m->label_info_lst_len = is_mcs ? (size_t)layers * KPI2_BINS : 1;
    m->label_info_lst = ecalloc(m->label_info_lst_len, sizeof(label_info_lst_t));
    if (!is_mcs) {
      m->label_info_lst[0].noLabel = ecalloc(1, sizeof(enum_value_e));
      *m->label_info_lst[0].noLabel = TRUE_ENUM_VALUE;
      continue;
    }
    size_t n = 0; // X = layers 1-8, Y = MCS table 1-3, Z = MCS 0-31
    for (uint32_t x = 1; x <= (uint32_t)layers; x++)
      for (uint32_t y = 1; y <= KPI2_TABLES; y++)
        for (uint32_t z = 0; z < KPI2_MCS; z++, n++) {
          m->label_info_lst[n].distBinX = new_u16(x);
          m->label_info_lst[n].distBinY = new_u16(y);
          m->label_info_lst[n].distBinZ = new_u16(z);
        }
  }
  return a;
}

static kpm_sub_data_t subscription(ric_report_style_item_t const* style)
{
  kpm_sub_data_t s = {0};
  s.ev_trg_def.type = FORMAT_1_RIC_EVENT_TRIGGER;
  s.ev_trg_def.kpm_ric_event_trigger_format_1.report_period_ms = period_ms;
  s.sz_ad = 1;
  s.ad = ecalloc(1, sizeof(kpm_act_def_t));
  if (style->report_style_type == STYLE_1_RIC_SERVICE_REPORT) {
    s.ad->type = FORMAT_1_ACTION_DEFINITION;
    s.ad->frm_1 = action_format_1(style, true);
    return s;
  }
  // Style 4: all the UEs of the slice SST = 1
  s.ad->type = FORMAT_4_ACTION_DEFINITION;
  s.ad->frm_4.matching_cond_lst_len = 1;
  s.ad->frm_4.matching_cond_lst = ecalloc(1, sizeof(matching_condition_format_4_lst_t));
  test_info_lst_t* t = &s.ad->frm_4.matching_cond_lst[0].test_info_lst;
  t->test_cond_type = S_NSSAI_TEST_COND_TYPE;
  t->S_NSSAI = TRUE_TEST_COND_TYPE;
  t->test_cond = ecalloc(1, sizeof(test_cond_e));
  *t->test_cond = EQUAL_TEST_COND;
  t->test_cond_value = ecalloc(1, sizeof(test_cond_value_t));
  t->test_cond_value->type = OCTET_STRING_TEST_COND_VALUE;
  t->test_cond_value->octet_string_value = ecalloc(1, sizeof(byte_array_t));
  t->test_cond_value->octet_string_value->len = 1;
  t->test_cond_value->octet_string_value->buf = ecalloc(1, 1);
  t->test_cond_value->octet_string_value->buf[0] = 1;
  s.ad->frm_4.action_def_format_1 = action_format_1(style, false);
  return s;
}

int main(int argc, char* argv[])
{
  period_ms = env_int("KPI2_PERIOD_MS", 1000, 10, 60000);
  kpi.window = env_int("KPI2_WINDOW", 10, 1, KPI2_MAX_WINDOW);
  layers = env_int("KPI2_LAYERS", MAX_LAYERS, 1, MAX_LAYERS);
  const char* mode = getenv("KPI2_MODE");
  only_std = mode != NULL && strcmp(mode, "std") == 0;
  csv = env_file("KPI2_CSV");
  raw = env_file("KPI2_RAW");
  if (csv)
    fprintf(csv, "epoch_s,t_s,entropy_bits,entropy_1report_bits,mean_mcs,mean_mcs_1report,top_mcs_share,prb_1report,"
                 "reports_in_window,thp_dl_kbps,rlc_delay_dl_us,prb_tot_dl_pct,pdcp_vol_dl_mb,thp_ul_kbps,n_ue\n");
  if (raw) {
    fprintf(raw, "epoch_s");
    for (int i = 0; i < KPI2_BINS; i++) fprintf(raw, ",t%d_mcs%d", i / KPI2_MCS + 1, i % KPI2_MCS);
    fputc('\n', raw);
  }
  setvbuf(stdout, NULL, _IOLBF, 0);
  t0_us = time_now_us();

  fr_args_t args = init_fr_args(argc, argv);
  init_xapp_api(&args);
  sleep(1);

  e2_node_arr_xapp_t nodes = e2_nodes_xapp_api();
  if (nodes.len == 0) { fprintf(stderr, "No E2 node connected to the RIC\n"); exit(1); }
  printf("KPI 2: period %u ms, window %d reports, mode %s\n", period_ms, kpi.window, only_std ? "std" : "all");

  sm_ans_xapp_t handle[8];
  size_t n_handle = 0;
  for (size_t i = 0; i < nodes.len; i++) {
    e2_node_connected_xapp_t const* node = &nodes.n[i];
    for (size_t f = 0; f < node->len_rf; f++) {
      if (node->rf[f].id != KPM_RAN_FUNCTION) continue;
      for (size_t j = 0; j < node->rf[f].defn.kpm.sz_ric_report_style_list; j++) {
        ric_report_style_item_t const* style = &node->rf[f].defn.kpm.ric_report_style_list[j];
        const bool is_node = style->report_style_type == STYLE_1_RIC_SERVICE_REPORT;
        if (!is_node && style->report_style_type != STYLE_4_RIC_SERVICE_REPORT) continue;
        if ((is_node && only_std) || n_handle == 8) continue;
        kpm_sub_data_t sub = subscription(style);
        handle[n_handle] = report_sm_xapp_api(&nodes.n[i].id, KPM_RAN_FUNCTION, &sub, on_kpm);
        if (!handle[n_handle].success) { fprintf(stderr, "KPM subscription refused\n"); exit(1); }
        n_handle++;
        free_kpm_sub_data(&sub);
      }
    }
  }

  xapp_wait_end_api();
  for (size_t i = 0; i < n_handle; i++) rm_report_sm_xapp_api(handle[i].u.handle);
  while (try_stop_xapp_api() == false) usleep(1000);
  free_e2_node_arr_xapp(&nodes);
  if (csv) fclose(csv);
  if (raw) fclose(raw);
  printf("KPI 2 xApp stopped\n");
  return 0;
}
