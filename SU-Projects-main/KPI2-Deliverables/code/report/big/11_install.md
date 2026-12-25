# How we built the testbed, and what went wrong

This chapter tells the real story. In a real project, things do not work the first time. A report that says "everything was easy" is not honest. The problems are also the best way to learn.

:::: warning
Everything in this chapter is **already done** on the VM. You do not need to do it again. Read it to understand.
::::

## The steps of the installation

| Step | What | Why |
|--|----|------|
| 1 | Install Docker | To run the nine containers of the core |
| 2 | Install the tools to compile (gcc, cmake, ninja...) | OAI and FlexRIC are given as source code. We must transform it into programs |
| 3 | Add 8 GB of swap | The machine has 8 GB of memory. Compiling OAI needs a lot |
| 4 | Download OAI and FlexRIC at one exact version | To always have the same code |
| 5 | Compile FlexRIC, then OAI | FlexRIC gives the service models that the gNB uses |
| 6 | Correct the configuration files | Some files were missing or too old |
| 7 | Write a script to start and stop everything | To do it always in the same way |

**What does "compile" mean?** A human writes code that a human can read. The computer needs another form, made of numbers. The compiler translates the first one into the second one.

**What is a commit number?** Software changes every day. The number `c5d3ed2` is the name of one precise version of OAI, like a photo of the code on one day. With this number, another student can get exactly the same code.

| Software | Version |
|---|---|
| OpenAirInterface | commit `c5d3ed2` |
| FlexRIC | commit `fbd9859` |
| Core network images | v2.0.1 |

## The missing files

The project folder that we received was not complete. Three files of the core network were missing: the settings (`config.yaml`), the database of subscribers (`oai_db.sql`) and a health check script. We took them from the official OAI repository (version `2024.w15`), and we added our phone in the database.

## Problem 1: the simulator was almost frozen

**What we saw.** The programs started, but everything was extremely slow, and the phone could not connect.

**The reason.** The antenna and the phone are "real time" programs: they must never wait. Linux has a safety rule: real-time programs can use only a part of the processor, so the machine does not freeze. The setting of the VM wanted 70 %. But two lines were in the wrong order, and Linux refused one of them. The result was **0.7 %** instead of 70 %.

> 7000 ÷ 10 000 = 70 % (wanted)    but    7000 ÷ 1 000 000 = 0.7 % (obtained)

**The solution.** Our start script applies the right value again (`kernel.sched_rt_period_us=10000`).

**The lesson.** A small number in the wrong place can block a complete 5G network.

## Problem 2: the UPF crashed sometimes

**What we saw.** One time out of four, the container `oai-upf` stopped just after the start.

**How we studied it.** A problem that happens *sometimes* is difficult. So we started it 60 times and we counted: **15 crashes out of 60**.

**The reason.** This version of the UPF was compiled with a tool that searches for memory errors. This tool does not like a security option of recent Linux versions, which puts programs at very random places in memory.

**The solution.** We reduced this random value a little (`vm.mmap_rnd_bits=28`). Then we started it 60 times again: **0 crash out of 60**.

**The lesson.** For a random problem, one success proves nothing. You must repeat and count.

## Problem 3: the phone got no IP address

**What we saw.** The phone stopped, or did not finish its connection.

**The reasons.** The configuration files were made for an older version of OAI. Some options had changed their name or their form:

| Old | New | Why |
|---|---|------|
| `dnn` and `nssai_sst` alone | a list `pdu_sessions` | The phone can now have several sessions |
| `do_SRS = 1` | `do_SRS = "periodic"` | The value is now a word |
| nothing | `min_rxtxtime = 6` | The phone program needs enough time to answer |
| `ra_ResponseWindow = 4` | removed | It was too short with the new time to answer |
| `rfsimulator : { }` | `rfsimulator = ( { } )` | It is now a list |
| the option `--sa` | removed | It does not exist any more |

**The lesson.** Read the error messages, then read the documentation of *your* version.

## Problem 4: the download stopped for one or two seconds, at random

This one is the most interesting, because it could have destroyed our results.

**What we saw.** We sent 6 Mbit/s all the time. But sometimes, for one or two seconds, nothing arrived. No error message anywhere.

**The danger.** Our project says: "the throughput is the same in all tests". With these holes, it was false!

**The investigation.** The question was: is the hole in the radio, in the antenna, or before? We looked at each program on the road, on which processor it works, and with which priority.

**The reason.** The VM has 4 processors, numbered 0 to 3. The UPF always works on the processor number **0**. The antenna and the phone could use any processor, also the number 0. And they have a **higher priority**. When they took the processor 0, the UPF had to wait. The door was closed for one or two seconds.

![Before: everybody can use CPU 0, and the UPF is blocked. After: the antenna and the phone stay on CPUs 1 to 3.](../../results/plots/big_cpu.png){width=100%}

**The solution.** We told the antenna and the phone: "You can use only the processors 1, 2 and 3." After that: no lost packet, no hole.

**The lesson.** Before you study a change, check that things are really quiet when nothing changes.

## Problem 5: the phone does not come back

**What we saw.** When the path loss was 20 dB or more, the phone lost the network. When we put a good signal again, it did not come back.

**The solution.** We never go higher than 18 dB by hand, and 13 dB in the experiments. And each experiment starts with a new gNB and a new phone. The command `set_channel.py` refuses a value above 18.

## Problem 6: a mistake in the example program

FlexRIC gives an example xApp, `xapp_kpm_moni`. When a report contains several big tables, this example reads the wrong lines: it uses a wrong index. We found it when we read the code.

We did not change FlexRIC. We simply wrote our own reading function, which counts the lines correctly.

## How to look for a problem: our method

1. **Describe** exactly what you see. "It does not work" is not enough. "The download stops for 1 to 2 seconds, about once per minute" is good.
2. **Cut the road in parts.** Is the data there at the exit of the UPF? In the antenna? In the phone?
3. **Change only one thing** at a time.
4. **Measure before and after.**
5. **Repeat**, to be sure that it is not luck.
