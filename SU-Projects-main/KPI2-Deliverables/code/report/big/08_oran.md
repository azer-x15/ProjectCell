# O-RAN: the controller, the xApp and the E2 link

## Before: a closed box

For many years, an antenna was a closed box. You bought it from one company. Only this company could look inside or change something.

Then a group of operators said: "We want to open the box. We want to add our own programs." This group is the **O-RAN Alliance**.

## The controller (RIC)

O-RAN added a new character to our story: the **RIC** (RAN Intelligent Controller).

Think of an airport:

- The planes are the data.
- The runways are the antennas.
- The **control tower** is the RIC. It sees everything, and it can give advice.

There are two kinds of RIC. The one that we use is called **nearRT-RIC** (near Real Time): it reacts in a time between 10 milliseconds and 1 second. The other one is slower and we do not use it.

Our RIC is a program called **FlexRIC**. It is free software, made by the research school Eurecom.

## The xApp: an app for the control tower

Your phone has apps. The RIC has **xApps**. An xApp is a small program with one job. For example:

- one xApp saves energy,
- one xApp moves phones from one antenna to another,
- **our xApp computes the MCS entropy.**

This is why the project is interesting. We did not change the antenna. We only added an app.

## The E2 link: how they talk

The gNB and the RIC talk through a link called **E2**. The RIC and the xApp talk through another link, called **E42** in FlexRIC.

![Who talks to whom.](../../results/plots/big_e2.png){width=100%}

On E2 there are many possible subjects of conversation. Each subject is called a **service model** (E2SM). The one that we use is **KPM** (Key Performance Measurement). It is made to send measurements.

:::: example
**A service model is like a form.** When you go to the doctor, there is one form for the blood test and another for the X-ray. Both go to the same place, but the boxes to fill are different. KPM is the form "please send me these measurements".
::::

## Subscribe: like a newspaper

The xApp does not ask "give me the numbers" every second. It would be boring. It asks only once:

> "Please send me the MCS counters, **every second**, until I say stop."

This is a **subscription**, like for a newspaper. After that, the newspaper arrives alone each morning. Each delivery is called an **indication**.

The conversation is:

| Step | Who speaks | What is said |
|--|---|------|
| 1 | gNB → RIC | "Hello, I am a gNB, and I can do KPM." (E2 SETUP REQUEST) |
| 2 | RIC → gNB | "Welcome." (E2 SETUP RESPONSE) |
| 3 | xApp → RIC | "Hello, I am an xApp. Which antennas do you have?" |
| 4 | RIC → xApp | "I have one gNB. It can do KPM." |
| 5 | xApp → RIC → gNB | "I subscribe to KPM, every 1000 ms." (SUBSCRIPTION REQUEST) |
| 6 | gNB → RIC → xApp | "OK." (SUBSCRIPTION RESPONSE) |
| 7 | gNB → RIC → xApp | Numbers... numbers... numbers... (INDICATION, every second) |
| 8 | xApp → RIC → gNB | "Stop, thank you." (SUBSCRIPTION DELETE) |

You can see these messages on the screen when you start and stop our xApp.

## Report styles: which kind of numbers

KPM has several **report styles**. Each style is a way to group the numbers. We use two of them:

| Style | For whom | What we ask |
|---|----|------|
| **Style 1** | The whole gNB (the cell) | The MCS counter `CARR.PDSCHMCSDist` |
| **Style 4** | Each phone that matches a condition | Throughput, delay, PRB used... |

For style 4, we must give a condition to choose the phones. Ours is: "all the phones of the slice number 1". Our phone is in this slice, so it is chosen.

:::: warning
**An important detail.** The MCS counter is for the whole **cell**, not for one phone. With two phones, their balls go in the same boxes, and we cannot separate them. This is why we work with **exactly one phone**. Then "the cell" and "the phone" are the same thing. The xApp checks this at each report: this is the `UEs=1` at the end of each line.
::::

## The versions

The protocols have versions, like the versions of a phone application. The gNB and the RIC must use the same versions or they do not understand each other. Ours are:

- E2AP **version 2** (the language of the link),
- KPM **version 2.03** (the form for the measurements).
