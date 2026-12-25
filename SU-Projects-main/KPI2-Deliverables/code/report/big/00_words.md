---
title: "KPI 2 explained from zero"
---

<div class="cover">The complete book of the project: 5G, the testbed, the MCS entropy, and how to test it yourself<br>CELL, Project 3: Custom KPM Creation & Impact Validation. Sorbonne Université. Authors: <span class="todo">[names of the group]</span></div>

# Abbreviations {.unnumbered .first}

Keep these pages near you. When you meet a word that you do not know, come back here. You do not need to learn them now: every important word is explained again, slowly, in the chapters.

**The 12 words that you need the most**

| Short | Long name | In simple words |
|---|------|-----------|
| **KPI** | Key Performance Indicator | A number that tells how well something works, like the temperature of a sick person |
| **KPI 2** | Our KPI: MCS Distribution Entropy | The number that we created. It says how much the MCS moves |
| **H** | Entropy | The value of our KPI. Unit: bit |
| **MCS** | Modulation and Coding Scheme | A number from 0 to 28: how much data is packed in one radio transmission |
| **PRB** | Physical Resource Block | One small piece of radio, like one seat in a bus |
| **UE** | User Equipment | The phone |
| **gNB** | next Generation Node B | The 5G antenna and its computer |
| **RIC** | RAN Intelligent Controller | The program that watches and controls the antennas |
| **xApp** | (application of the RIC) | A small program connected to the RIC. Ours computes the KPI |
| **SNR** | Signal to Noise Ratio | How strong the signal is compared with the noise |
| **CQI** | Channel Quality Indicator | A mark from 0 to 15 that the phone gives to the radio signal |
| **iperf3** | (name of a program) | The tool that sends test data and measures the speed |

**All the others, in alphabetical order**

| Short | Long name | In simple words |
|---|------|-----------|
| 3GPP | 3rd Generation Partnership Project | The group that writes the rules of 4G and 5G |
| 5G / NR | Fifth generation / New Radio | The mobile network of today, and the name of its radio part |
| 5GC / CN5G | 5G Core network | The "brain" behind the antennas: identity, sessions, internet |
| AMF | Access and Mobility Management Function | The part of the core that welcomes the phone |
| AUSF | Authentication Server Function | The part of the core that checks the identity |
| AWGN | Additive White Gaussian Noise | Simple random noise, like the "shhh" of an old radio |
| BLER | Block Error Rate | Part of the data blocks that arrive broken |
| CPU | Central Processing Unit | The processor of the computer. Our VM has 4 |
| CSI | Channel State Information | What the phone tells the antenna about the signal. It contains the CQI |
| CSV | Comma Separated Values | A simple text file with a table. Excel can open it |
| dB | decibel | The unit to compare signal strengths. +3 dB is about two times more power |
| DL | Downlink | From the antenna to the phone (download) |
| DN | Data Network | The network after the core, for example the internet |
| DRB | Data Radio Bearer | The "pipe" that carries the data of the user on the radio |
| E2 | (name of an interface) | The link between the gNB and the RIC |
| E2AP | E2 Application Protocol | The language used on the E2 link |
| E2SM | E2 Service Model | The "topic" of a conversation on E2, for example KPM |
| E42 | (name of an interface) | The link between the RIC and an xApp, in FlexRIC |
| FlexRIC | (name of a program) | The RIC that we use |
| Gbit, Mbit, kbit | giga, mega, kilo bit | Billion, million, thousand bits |
| HARQ | Hybrid Automatic Repeat Request | The system that sends again a block that arrived broken |
| IMSI | International Mobile Subscriber Identity | The identity number inside the SIM card |
| IP | Internet Protocol | The system of addresses of the internet, for example 10.0.0.3 |
| KPM | Key Performance Measurement | The official name of the counters sent on E2 |
| MAC | Medium Access Control | The part of the gNB that decides who sends, when, and with which MCS |
| N2, N3 | (names of interfaces) | The links between the gNB and the core. N2: control. N3: user data |
| NRF | Network Repository Function | The "phone book" of the core |
| OAI | OpenAirInterface | The free software that gives us the core, the gNB and the phone |
| O-RAN | Open Radio Access Network | The group that defines the RIC, the xApps and E2 |
| PDSCH | Physical Downlink Shared Channel | The radio channel that carries the download |
| PDU session | Protocol Data Unit session | The data connection of the phone. Without it: no internet |
| QAM, QPSK | Quadrature Amplitude Modulation, Quadrature Phase Shift Keying | Ways to put bits on a radio wave |
| RAM | Random Access Memory | The working memory of the computer |
| RAN | Radio Access Network | The radio part of the network: the antennas |
| RFsimulator | Radio Frequency simulator | The program that replaces the real radio waves |
| RLC | Radio Link Control | The part of the gNB where the data waits in a queue |
| RRC | Radio Resource Control | The part of the gNB that manages the connection of the phone |
| SCTP | Stream Control Transmission Protocol | A transport protocol, used on N2 and E2 |
| SMF | Session Management Function | The part of the core that creates the PDU sessions |
| SST, S-NSSAI | Slice/Service Type, Single Network Slice Selection Assistance Information | The number of the network slice. Ours is 1 |
| TCP | Transmission Control Protocol | Sends data as fast as possible and checks that all arrives |
| TDD | Time Division Duplex | Download and upload take turns on the same frequency |
| TS | Technical Specification | A document of 3GPP, for example TS 28.552 |
| UDM, UDR | Unified Data Management, Unified Data Repository | The parts of the core that know the subscribers |
| UDP | User Datagram Protocol | Sends data at a fixed speed, without checking |
| UL | Uplink | From the phone to the antenna (upload) |
| UPF | User Plane Function | The part of the core where all the user data passes |
| VM | Virtual Machine | A computer simulated inside another computer. All our project runs in one |

**Units**

| Unit | Used for | Is bigger better? |
|----|-----|--------|
| bit | Entropy H, and also quantity of data | For H: neither. It is not a quality mark |
| Mbit/s | Throughput (speed) | Yes |
| % | PRB used, lost packets, CPU | No, smaller is better (for the same work) |
| ms (millisecond) | Delay. 1000 ms = 1 second | No, smaller is better |
| dB | Path loss: signal lost on the way | No, smaller is better |
| (no unit) | MCS, CQI | Yes: a higher number means a better signal |

:::: remember
**Bit has two meanings in this book.** In "6 Mbit/s", a bit is a piece of data. In "H = 3 bits", a bit is the unit of the entropy, a number that measures variety. It is the same mathematical idea, but do not compare the two numbers.
::::

# How to read this book {.unnumbered}

You do not need to know 5G. You do not need to be good at mathematics. The book starts from zero and goes slowly.

If you have little time, choose your path:

| You want to... | Read |
|-----|------|
| Understand the project in five minutes | Chapter 1 |
| Understand 5G from zero | Chapters 2 to 8 |
| Understand our computer setup | Chapters 9 to 11 |
| Understand the KPI and how we added it | Chapters 12 to 16 |
| Understand the experiments and the results | Chapters 17 to 24 |
| **Do the tests yourself** | **Chapters 25 to 28** |
| Prepare the oral presentation | Chapters 29 and 30 |
| Find a file or a command | Chapters 31 and 32 |

The coloured boxes help you:

:::: remember
The most important idea of the section.
::::

:::: example
Something concrete, often with numbers.
::::

:::: try
Something that you can do yourself on the VM.
::::

:::: warning
A common mistake, or a limit of our work.
::::

**Where do the numbers come from?** Every measured number comes from our own experiments, saved in the folder `results/`. When a number is only a calculation or an estimate, the text says so. No new experiment was made for this book.
