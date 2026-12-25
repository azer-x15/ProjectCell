# Conclusion

## What we wanted

We wanted to find something that the normal KPIs of a 5G network do not show, and to build a new KPI that shows it.

## What we did

We installed a complete 5G network on one machine. We found why some parts did not work, and we repaired them. We wrote an xApp that computes the entropy of the MCS every second, without changing the antenna. We made the radio signal move in a controlled way, and we repeated each experiment three times.

## What we found

- With the same throughput (6.17 Mbit/s), the entropy is **0.01, 3.11 and 1.34 bits** for a quiet, a slow and a fast channel. The throughput sees nothing.
- The KPI reacts in **1 to 2 seconds**.
- It does **not** react when only the traffic changes. The PRB usage does.
- It costs little: at most **2.2 %** of one processor.

## What we must not forget

- Zero can mean "quiet" or "blocked". Read H with the mean MCS.
- The counter mixes the phones of the cell. We tested with one phone.
- We used a simulator and a simple channel.

## The most important lesson

A flat line on a screen does not mean that nothing happens. It can also mean that something works hard to keep the line flat.

In the car, the speed was constant because the driver worked all the time with the gears. In the network, the throughput is constant because the antenna works all the time with the MCS. If you want to know how the road really is, **look at the gears**.
