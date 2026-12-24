# Deployment of the KPM monitoring testbed (README part 1)

OAI 5G core (Docker) + FlexRIC nearRT-RIC + OAI gNB and UE over RFsimulator + `xapp_kpm_moni`, on one Ubuntu 24.04 VM.

## Daily use (as root)

```bash
deploy/cell.sh start        # core -> RIC -> gNB -> UE, waits for each one
deploy/cell.sh status       # containers, processes, UE IP, ping; exit code 0 = all good
deploy/cell.sh kpm 30       # run the KPM xApp for 30 s
deploy/cell.sh stop-ran     # stop only UE and gNB (use after a config change, then start)
deploy/cell.sh stop         # stop everything, keep the containers
```

Traffic (UE IP is shown by `status`):

```bash
docker exec -d oai-ext-dn iperf3 -s
iperf3 -B <UE_IP> -c 192.168.70.135 -t 10       # uplink
iperf3 -B <UE_IP> -c 192.168.70.135 -t 10 -R    # downlink
```

Nothing of ours starts at boot except Docker itself: run `cell.sh start` after a reboot.

## Where things are

| What | Path |
|---|---|
| Core compose, config, subscribers | `SU-Projects-main/cn/` |
| gNB and UE config | `SU-Projects-main/confs/` |
| FlexRIC config, service models | `/usr/local/etc/flexric/flexric.conf`, `/usr/local/lib/flexric/` |
| OAI and FlexRIC source and builds | `/opt/cell/openairinterface5g`, `/opt/cell/flexric` |
| Logs of the running programs | `/opt/cell/run/{ric,gnb,ue}.log`, `docker logs <name>` |
| Build logs | `/opt/cell/logs/` |

Variables read by `cell.sh`: `OAI`, `RIC` (build folders), `RUN` (logs), `GNB_CONF`, `UE_CONF`, `GNB_ARGS`, `UE_ARGS`
(extra options), `RAN_CPUS` (CPUs for gNB and UE; default all except 0, which `oai-upf` needs), `CORE_TIMEOUT` (s). `XAPP_DURATION` (s) is read by the xApp.

## Kernel settings applied by `cell.sh start` (not persistent)

- `kernel.sched_rt_period_us=10000`: the value in the VM's `/etc/sysctl.d/90-oai-lab-rt.conf`, refused at boot
  because of the order of its two lines. Without it real-time threads get 0.7% CPU instead of 70% and OAI freezes.
- `vm.mmap_rnd_bits=28`: with 32, `oai-upf` v2.0.1 crashed in 15 of 60 test starts (exit 139); with 28, in 0 of 60.
- Activates the 8 GB swap file `/swapfile-cell`.

## Installation from zero

```bash
apt install docker.io docker-compose-v2 iperf3 build-essential gcc-13 g++-13 cmake ninja-build libsctp-dev \
  lksctp-tools libpcre2-dev libsqlite3-dev pkg-config automake libreadline-dev libconfig-dev libssl-dev libtool \
  patch openssl zlib1g-dev xxd libyaml-cpp-dev bison flex
fallocate -l 8G /swapfile-cell && chmod 600 /swapfile-cell && mkswap /swapfile-cell
mkdir -p /opt/cell && cd /opt/cell
git clone https://gitlab.eurecom.fr/oai/openairinterface5g && git clone https://gitlab.eurecom.fr/mosaic5g/flexric
(cd openairinterface5g && git checkout c5d3ed26ded26cf8ac46e47dc6d9afc807c6dc93 && git submodule update --init)
(cd flexric && git checkout fbd9859e79ebbcda5b82729dfc0d1836463004b5)
/ProjetCell/deploy/install-oai-deps.sh          # asn1c and simde, using OAI's own functions
(mkdir -p flexric/build && cd flexric/build && cmake -GNinja -DCMAKE_BUILD_TYPE=Release -DXAPP_MULTILANGUAGE=OFF \
  -DASN1C_EXEC=/opt/asn1c/bin/asn1c .. && ninja && cmake --install . && ldconfig && ctest)
(cd openairinterface5g/cmake_targets && ./build_oai -c -C -w SIMU --gNB --nrUE --build-e2 --build-lib telnetsrv --ninja)
```

## Project files changed

- `cn/conf/config.yaml`, `cn/database/oai_db.sql`, `cn/healthscripts/mysql-healthcheck.sh`: were missing; taken from
  OAI tag `2024.w15` (`doc/tutorial_resources/oai-cn5g`). Subscriber `001010000000101` (the one in `ue.conf`) added.
- `confs/ue.conf`: `pdu_sessions` list instead of `dnn`/`nssai_sst`; `rfsimulator` as a list.
- `confs/gnb.sa.band78.fr1.106PRB.usrpb210.conf`: `do_SRS = "periodic"`, `min_rxtxtime = 6` added,
  `ra_ResponseWindow` commented out, `rfsimulator` as a list.
- Commands: `--sa` removed (no longer exists), `--rfsimulator.[0].serveraddr 127.0.0.1` (one UE, no namespace).

Test results: `evidence/`. Not deployed: README part 2 (slicing), which needs other OAI/FlexRIC branches and another core.
