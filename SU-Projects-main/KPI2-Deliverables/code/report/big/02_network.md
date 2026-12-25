# What is a mobile network?

## Four characters

There are four characters in our story.

![The four characters of a mobile network.](../../results/plots/big_characters.png){width=100%}

**The phone (UE).** Engineers say *User Equipment*, or UE, because it is not always a phone. It can be a car, a watch or a camera. In this book, "phone" and "UE" mean the same thing.

**The antenna (gNB).** The big antenna on a roof, with its computer. The computer is the important part: it decides, many times per second, who can speak, when, and how. In 5G this antenna with its computer is called a **gNB**.

**The core network (5GC).** It is in a building, far from the antenna. It knows the customers, checks their identity, and connects them to the internet. When you buy a SIM card, your number is written in the core network.

**The data network (DN).** In real life, it is the internet: videos, web pages, messages. In our project it is a small computer that sends test data.

## The radio part and the wired part

Between the phone and the antenna, there are no cables. There are only **radio waves**. This is the difficult part: waves are lost in the air, in walls, in the rain.

Between the antenna, the core and the internet, there are cables. This part is quick and safe.

:::: remember
Almost all the problems of a mobile network come from the radio part, between the phone and the antenna. Our KPI looks at this part.
::::

The radio part of the network is called the **RAN** (Radio Access Network).

## Download and upload

- **Downlink (DL)**: the data goes *down* from the antenna to the phone. This is the download. When you watch a video, you use mostly the downlink.
- **Uplink (UL)**: the data goes *up* from the phone to the antenna. This is the upload. When you send a photo, you use the uplink.

Our KPI looks **only at the downlink**. This is because the video, the web and most of the traffic use the downlink, and because the subject asks for the downlink counter.

## The journey of a piece of data

Let us follow one small packet of a video.

1. The video server puts the packet on the internet.
2. The packet arrives at the **core network**. The door of the core network is called the **UPF**. The UPF knows which antenna serves your phone.
3. The UPF sends the packet to the **gNB**, by cable. This link is called **N3**.
4. In the gNB, the packet waits in a **queue**. The queue is in the RLC layer.
5. A part of the gNB called the **scheduler** says: "Now it is your turn. You get 20 pieces of radio, and you use MCS 13."
6. The gNB changes the bits into a radio wave and sends it.
7. The phone receives the wave, changes it back into bits, and checks if everything is correct.
8. If it is correct, the phone says "OK". If not, the gNB sends it again.
9. The packet arrives in the video application.

All this takes a few milliseconds. In our tests, the time spent in the queue (step 4) is about 1.5 ms.

:::: example
**Step 5 is the heart of our project.** The scheduler chooses the MCS. Our KPI looks at all the choices of the last 10 seconds and says how different they are.
::::

## The layers: a team where each one has a job

The gNB is a big program. It is cut in layers, like a cake. Each layer has one job.

| Layer | Its job | In a post office, it would be... |
|---|------|-------|
| **RRC** | Connects the phone, gives it its settings | The person at the desk who registers you |
| **SDAP / PDCP** | Protects the data (secret code), puts numbers on it | The person who closes the envelope |
| **RLC** | Keeps the data in a queue, cuts it in pieces | The waiting shelf |
| **MAC** | Chooses who sends, when, how much, and the **MCS** | The boss who fills the trucks |
| **PHY** | Changes bits into radio waves | The truck on the road |

Our KPI uses a counter that is in the **MAC** layer. The delay that we show comes from the **RLC** layer. The throughput also comes from the counters of these layers.

You do not need to remember all the layers. Remember only this: *the MAC layer chooses the MCS*.

## How a phone connects

When you turn on your phone, it does not have internet at once. Many small steps happen. In our logs you can really see them (file `deploy/evidence/ue-attach.log`):

| What we see in the log | What it means |
|------|-------|
| `SIB1 decoded` | The phone found the antenna and read its "welcome message" |
| `State = NR_RRC_CONNECTED` | The phone and the antenna can speak together |
| `Registration Request` | "Hello, core network, I want to enter" |
| `AUTHENTICATION_REQUEST` | "Prove who you are" |
| `SECURITY_MODE_COMMAND` | "From now on, we use a secret code" |
| `REGISTRATION_ACCEPT` | "Welcome" |
| `PduSessionEstablishRequest` | "I want a data connection" |
| `UE IPv4: 10.0.0.2` | "Here is your address" |

When the phone has an **IP address**, it can send and receive data. In our testbed, this address starts with `10.0.0.` The last number can change at each start, for example 10.0.0.2 or 10.0.0.3. This is normal.

:::: remember
No IP address = no data = no KPI. This is the first thing to check when something does not work.
::::
