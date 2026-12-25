# Present the project to a teacher

## The 30-second version

> "In 5G, the throughput can be perfectly flat while the radio signal is moving a lot, because the antenna adapts and hides it. We created a KPI, the entropy of the MCS, that shows this hidden movement. With the same throughput of 6.17 Mbit/s, our KPI gives 0 for a quiet channel, 3.1 for slow fading and 1.3 for fast fading."

## The 5-minute version: a plan

| Minute | What to say | What to show |
|--|------|-----|
| 1 | The problem: the car on the hills. The blind spot | The table of chapter 1 |
| 2 | Our idea: look at the gears. Entropy in simple words | The four bags (chapter 12) |
| 3 | How: an xApp, no change in the antenna | The architecture (chapter 9) |
| 4 | The result: same throughput, different H | The picture with the bars (chapter 1) |
| 5 | The limits, and the comparison with the PRB usage | The table of chapter 22 |

## The live demonstration

If you can show the terminals, do the tests A, B and C. It takes about two minutes:

1. "Here is a quiet channel. H is zero."
2. "Now I make the signal move." → `set_channel.py slow`
3. "Look at the throughput: nothing. Look at H: it climbs."
4. "I stop." → Ctrl + C. "In ten seconds, H comes back to zero."

:::: try
There is also a ready-made demonstration, about one minute long: `demo/demo.sh`. It does everything alone: stable, fading, stable again. You only have to comment.
::::

**Advice:** prepare the network 10 minutes before. Do the 30-second test of chapter 26 to be sure. Keep the PDF report open, in case the demonstration does not work.

## 30 questions, with short answers

### About the idea

**1. What is your KPI?**\
The Shannon entropy of the distribution of the PRBs over the MCS, in bits, on a sliding window of 10 seconds.

**2. What is the blind spot?**\
"Stable link" and "correctly adapted link" look the same in the throughput. Our KPI separates them.

**3. Why does the throughput not see the problem?**\
Because there are free PRBs. When the signal is bad, the antenna uses more PRBs and sends the same quantity of data.

**4. Who can use this KPI?**\
An operator who wants to find the cells where the radio moves a lot, before the users complain.

**5. Is a high value good or bad?**\
Neither. It says that the MCS moves. With a slow channel, it even means that the adaptation works.

### About the entropy

**6. Why the entropy and not the average?**\
The average gives the level, not the movement. Always 13, or half 6 and half 20: same average, but the entropy is 0 or 1.

**7. Why not the standard deviation?**\
It is also possible, and it uses the distance between the MCS. The subject asks for the entropy. The entropy also has a simple meaning: the number of MCS that are really used.

**8. What is the maximum?**\
log~2~(29) = 4.86 bits, when the 29 MCS are used equally.

**9. Why log base 2?**\
To have a result in bits. With H bits, it is like 2^H^ equal MCS.

**10. What does the entropy ignore?**\
The order in time, the distance between the MCS, and the level. This is why we also show the mean MCS.

### About the definition

**11. Why 10 seconds?**\
Below, the value is not stable (± 0.80 with 1 second). Above, it reacts more slowly and changes very little.

**12. Why count PRBs?**\
The official counter of 3GPP counts PRBs, and the PRB is the resource that is precious.

**13. Is it really "per UE"?**\
The OAI counter is per cell. We have exactly one phone, so it is the same. The xApp checks it.

**14. When is there no value?**\
When there are fewer than 100 PRBs in the window.

### About the implementation

**15. Did you change the gNB?**\
No. We use the "derived KPI" path. The computation is in the xApp.

**16. Why?**\
The counter that we need already exists in the KPM. It is simpler, and it works with any gNB that sends this counter.

**17. What is the difference between the RIC and an xApp?**\
The RIC is the platform, like the system of a phone. The xApp is one application on it.

**18. What travels on E2?**\
Every second: one message with the 768 MCS counters, and one message with the KPIs of the phone.

**19. How do you know that the calculation is right?**\
14 unit tests, a second calculation in Python on 1929 real values (difference less than 0.0001 bit), and a comparison with the theory of the MCS table.

### About the experiments

**20. How do you control the channel?**\
The simulated phone applies a path loss to the signal. We change it by telnet, up to 50 times per second.

**21. Why is the throughput equal?**\
We always send 6 Mbit/s, and the channel can always carry more.

**22. Why does fast fading give a lower entropy?**\
The MCS goes down at once, but it goes up by one step per 100 ms of radio time. With a fast channel it stays at the bottom.

**23. Is it proved?**\
We read it in the code of OAI, and we checked it with seven speeds: the mean MCS goes down regularly when the fading is faster.

**24. How many repetitions?**\
Three for each case, in different orders, with a restart of the antenna and of the phone each time.

**25. What is your control test?**\
The static channel, and the test with more traffic. The KPI must stay at zero in both, and it does.

### About the limits

**26. Is your KPI better than the PRB usage?**\
Not faster. But the PRB usage also moves with the traffic, so it does not give the reason. Ours does.

**27. When is your KPI wrong?**\
When the MCS is blocked, H is 0 although the channel moves. And with several phones, their MCS are mixed.

**28. What does it cost?**\
At most 2.2 % of one processor and 11 kB/s on E2. With one layer: 0.4 % and 2 kB/s.

**29. Would it work in the real world?**\
The calculation, yes. We only tested it in a simulator, with a simple channel. The next step would be a realistic channel and several phones.

**30. What would you do next?**\
A counter per phone in the gNB, and the CQI in the same xApp, to separate automatically "quiet" and "blocked".
