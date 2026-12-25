# Our testbed: the complete architecture

A **testbed** is a small laboratory where we can test things safely. Ours is one virtual machine (VM). Inside, there is a complete 5G network.

## The big picture

![The architecture of our testbed. Grey: existing free software. Blue: made for this project.](../../results/plots/architecture.png){width=100%}

Let us present each box.

| Box | Program | What it does |
|---|-----|------|
| **5G core** | 8 containers (OAI and MySQL) + 1 traffic server | Accepts the phone, gives the IP address, moves the data |
| **gNB** | `nr-softmodem` (OAI) | The antenna |
| **UE** | `nr-uesoftmodem` (OAI) | The phone |
| **RFsimulator** | inside the gNB and the UE | Replaces the radio waves |
| **nearRT-RIC** | `nearRT-RIC` (FlexRIC) | The control tower |
| **KPI 2 xApp** | `xapp_kpi2_mcs_entropy` (**ours**) | Computes the entropy |
| **Channel script** | `set_channel.py`, `run_experiment.py` (**ours**) | Makes the signal better or worse |

## The machine

| Item | Value |
|---|----|
| Operating system | Ubuntu 24.04 |
| Processors | 4 CPUs |
| Memory | 8 GB, plus 8 GB of swap |

It is a small machine for a complete 5G network. This is why we had to be careful with the processors (chapter 11).

## There is no real radio

A real antenna sends waves in the air. For this you need expensive material and an authorisation. We have neither. So we use the **RFsimulator**.

The idea is simple. A radio signal, in a computer, is only a long list of numbers. Normally, the gNB gives these numbers to a radio card, and the card makes a wave. With the RFsimulator, the gNB sends the numbers **by a network cable** to the phone program. Here it is not even a cable: both programs are on the same machine.

- The gNB listens on the TCP port **4043**.
- The phone connects to this port and receives the numbers.

All the rest is real: the same scheduler, the same MCS, the same errors, the same protocol. Only the air is replaced.

:::: remember
The simulator replaces **only the air**. The software of the antenna and of the phone is the real software.
::::

**And how do we make a bad signal?** Before using the numbers, the phone program makes them weaker (path loss) and adds noise. It is like putting cotton in the ears of the phone. We can change the quantity of cotton at any time.

## The core network, container by container

A **container** is a small closed box that contains one program and all that it needs. The tool that manages the boxes is **Docker**. We have nine boxes:

| Container | Address | Job | In a hotel, it would be... |
|---|---|-----|-----|
| `mysql` | 192.168.70.131 | The database with the subscribers | The filing cabinet |
| `oai-udr` | 192.168.70.136 | Reads the database | The archivist |
| `oai-udm` | 192.168.70.137 | Manages the subscriber data | The customer service |
| `oai-ausf` | 192.168.70.138 | Checks the identity | The security guard |
| `oai-nrf` | 192.168.70.130 | Knows the address of all the others | The phone book |
| `oai-amf` | 192.168.70.132 | Welcomes the phone | The reception desk |
| `oai-smf` | 192.168.70.133 | Opens the data sessions | The person who gives the key |
| `oai-upf` | 192.168.70.134 | Moves all the user data | The main door |
| `oai-ext-dn` | 192.168.70.135 | The "internet" of our test: the iperf3 server | The city outside |

:::: try
You will use the address **192.168.70.135** in all your tests. It is the server that sends the data. And **192.168.70.129** is the address of the VM itself in this small network.
::::

## Control and data: two different roads

In a 5G network, there are two kinds of traffic:

- The **control plane**: the messages to organise things. "Who are you?", "Here is your address". The AMF, SMF, AUSF, UDM, UDR and NRF do only this.
- The **user plane**: the real data, for example the video. It passes only through the gNB and the **UPF**.

When you do a test with iperf3, the data follows this road:

> `oai-ext-dn` → `oai-upf` → gNB → (RFsimulator) → phone

and the phone answers by the same road in the other direction.

## All the doors: ports and links

| Link | Between | Protocol and port |
|---|-----|-----|
| N2 | gNB ↔ AMF | SCTP, control messages |
| N3 | gNB ↔ UPF | UDP 2152, user data |
| E2 | gNB ↔ RIC | SCTP **36421** |
| E42 | RIC ↔ xApp | SCTP **36422** |
| Radio (simulated) | gNB ↔ UE | TCP **4043** |
| Channel control | our scripts → UE | TCP **9091** (telnet, only from the VM itself) |
| Test traffic | phone ↔ server | TCP or UDP **5201** (iperf3) |

## The settings of the cell

They are in the file `SU-Projects-main/confs/gnb.sa.band78.fr1.106PRB.usrpb210.conf`.

| Setting | Value | In simple words |
|----|----|------|
| Band | 78 | A family of frequencies, around 3.5 GHz, very common for 5G in Europe |
| Centre frequency | 3619.2 MHz | The exact position |
| Bandwidth | 106 PRBs = 40 MHz | The width of the road |
| TDD pattern | 7 slots DL, 1 mixed, 2 UL | Who speaks when |
| Antennas | 1 to send, 1 to receive | So there is only one layer |
| Network code | MCC 001, MNC 01 | The code of a test network |
| Slice (SST) | 1 | The only slice |

## The phone and its SIM card

The phone has a virtual SIM card. It is a few lines in the file `ue.conf`: an identity (**IMSI** 001010000000101) and secret keys. The same identity and the same keys are written in the database of the core. If they are different, the core refuses the phone.

:::: warning
These keys are public test keys that come with OAI. They are not a secret. In a real network, nobody must see the keys.
::::

## Where the files are

| What | Where |
|----|------|
| The whole project (on GitHub) | `/ProjetCell` |
| Our KPI work | `/ProjetCell/SU-Projects-main/KPI2-Deliverables` |
| Settings of the core | `/ProjetCell/SU-Projects-main/cn` |
| Settings of the gNB and the phone | `/ProjetCell/SU-Projects-main/confs` |
| Start and stop script | `/ProjetCell/deploy/cell.sh` |
| The programs OAI and FlexRIC | `/opt/cell/openairinterface5g`, `/opt/cell/flexric` |
| The logs of the running programs | `/opt/cell/run/gnb.log`, `ue.log`, `ric.log` |
