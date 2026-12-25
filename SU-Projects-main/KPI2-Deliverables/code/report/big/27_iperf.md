# iperf3: the tool that makes the traffic

## What is iperf3?

To test a water pipe, you open the tap and you measure how much water comes out. **iperf3** is the tap and the meter for networks. It sends useless data as fast as you want, and measures what arrives.

It has two sides:

- the **server**: it waits. For us, it is in the container `oai-ext-dn`.
- the **client**: it starts the test. For us, it is on the side of the phone.

## Our command, word by word

```
iperf3 -c 192.168.70.135 -B $UE -R -u -b 6M -l 1300 -t 600
```

| Part | Meaning | What happens if you forget it |
|---|------|------|
| `iperf3` | The program | |
| `-c 192.168.70.135` | I am the **c**lient, and the server is at this address | It does not know where to connect |
| `-B $UE` | Use the address of the phone | **The data does not pass by the 5G network!** It takes the direct road inside the VM |
| `-R` | **R**everse: the server sends, the phone receives | It becomes an upload. Our KPI looks at the download |
| `-u` | Use **U**DP | It uses TCP, at maximum speed |
| `-b 6M` | Speed: 6 Mbit/s | With UDP, only 1 Mbit/s |
| `-l 1300` | Size of each packet: 1300 bytes | The size may not fit well in the 5G tunnel |
| `-t 600` | Duration: 600 seconds | It stops after 10 seconds |

:::: warning
The two most frequent mistakes: to forget `-B $UE` (the data does not use the 5G network) and to forget `-R` (it is an upload, so our KPI shows almost nothing).
::::

## TCP and UDP

There are two ways to send data on the internet.

**TCP is like a phone call.** "Did you receive this?" "Yes." "And this?" "No, repeat." TCP checks everything, and it goes as fast as it can. When there is a problem, it goes slower.

**UDP is like the radio news.** The speaker talks at a constant speed. If you miss a word, too bad. UDP does not check and does not slow down.

For our tests A, B and C, we want a **constant** quantity of data. So we use UDP. For the maximum speed (test F), we use TCP.

## How to read the result

```
[  5]  47.00-48.00  sec   733 KBytes  6.00 Mbits/sec  1.177 ms  0/577 (0%)
```

| Part | Meaning | Good value |
|---|------|---|
| `[  5]` | The number of the connection | not important |
| `47.00-48.00 sec` | The second that is measured | |
| `733 KBytes` | Data received in this second | about 733 |
| `6.00 Mbits/sec` | **The speed** | about 6.00 |
| `1.177 ms` | Jitter: are the packets regular? | small, 1 to 4 ms |
| `0/577 (0%)` | Lost packets / all the packets | **0 %** |

**Check it by hand.** 577 packets × 1300 bytes × 8 bits = 6 000 800 bits. So 6.00 Mbit/s. 

## Bits and bytes

It is a classic trap.

- 1 **byte** (B) = 8 **bits** (b).
- The speed of networks is in **bits** per second: Mbit/s.
- The size of files is in **bytes**: MB.

So with 6 Mbit/s, you download 0.75 megabyte per second. A photo of 3 MB needs 4 seconds.

## Why 6.00 here and 6.17 there?

The terminal 3 shows 6.00. The terminal 4 shows 6.17. Who is right? **Both!**

iperf3 counts only its own data. But each packet travels in envelopes: a UDP header, an IP header, and the headers of the 5G layers. The gNB counts the letter **with** its envelopes. This is about 3 % more.

:::: example
If you send 100 letters of 20 grams, the letters weigh 2 kg. But the post office weighs also the envelopes, and says 2.06 kg.
::::

## Other useful tests

**Is the phone connected?**

```
$ ping -I $UE -c 5 192.168.70.135
```

You must see 5 answers and `0% packet loss`. The time was between 15 and 30 ms in our rehearsal.

**The upload:**

```
$ iperf3 -c 192.168.70.135 -B $UE -t 15
```

(without `-R`). In our last rehearsal it gave about 9 Mbit/s. It is not used for our KPI.

## The messages of iperf3

| Message | Meaning | What to do |
|----|-----|------|
| `Connection refused` | The server is not started | Start the terminal 1, wait 3 seconds |
| `the server is busy running a test` | Another test is running | Stop the other one with Ctrl + C |
| `Connection reset by peer` | The server was closing the last test | Wait 3 seconds, run it again |
| `unable to start listener... Address already in use` | A server is already running | Run the `pkill` line, then start again |
| `interrupt - the client has terminated` | You pressed Ctrl + C | Nothing, it is normal |
