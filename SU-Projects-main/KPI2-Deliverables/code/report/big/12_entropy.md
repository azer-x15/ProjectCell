# Entropy, explained from zero

Entropy is the most difficult word of this project. But the idea is easy. Let us go step by step.

## A bag of coloured balls

I have a bag with balls. I take one ball without looking. You must guess its colour.

**Bag A: all the balls are blue.** You say "blue", and you are always right. There is **no surprise**. Entropy = 0.

**Bag B: half are blue, half are red.** You can be wrong. There is some surprise. To know the answer, you need to ask **one** yes/no question: "Is it blue?" Entropy = 1.

**Bag C: four colours, the same number of each.** You need **two** questions. "Is it blue or red?" Then: "Is it blue?" Entropy = 2.

**Bag D: eight colours, the same number of each.** You need **three** questions. Entropy = 3.

:::: remember
**Entropy is the number of yes/no questions that you need, on average, to guess the answer.** The unit of a yes/no question is the **bit**.
::::

Now replace "colour" by "MCS":

- The antenna always uses MCS 13 → you guess without any question → **H = 0**.
- The antenna uses 8 different MCS, all as often → you need 3 questions → **H = 3**.

![Four bags. The more different colours there are, the higher the entropy.](../../results/plots/big_bags.png){width=100%}

## What if the colours are not equal?

A bag has 95 blue balls and 5 red balls. There are two colours. Is the entropy 1, as in bag B?

No! You say "blue" every time and you are right 95 times out of 100. There is only a **small surprise**. So the entropy is small: about 0.29.

This is very useful for us. If the antenna uses MCS 13 almost always, and MCS 14 one time in one hundred, we want to say: "the MCS is almost stable". The entropy says exactly this.

| Share of blue | Share of red | Entropy |
|---|---|---|
| 100 % | 0 % | 0 |
| 99 % | 1 % | 0.08 |
| 95 % | 5 % | 0.29 |
| 90 % | 10 % | 0.47 |
| 75 % | 25 % | 0.81 |
| 50 % | 50 % | 1 |

## The formula, slowly

Here is the formula. Do not be afraid.

<div class="formula">H = − Σ p(m) · log<sub>2</sub> p(m)</div>

| Symbol | How to say it | Meaning |
|---|----|------|
| m | "m" | One MCS, for example 13 |
| p(m) | "p of m" | The share of this MCS, between 0 and 1. For example 0.95 means 95 % |
| log~2~ | "log base 2" | "How many times must I multiply 2 to get this number?" |
| Σ | "sum" | Do it for each MCS, and add everything |
| − | "minus" | The log of a share is negative. The minus makes the result positive |

**The log base 2** is just a counting of doubles:

| Number | 1 | 2 | 4 | 8 | 16 | 1/2 | 1/4 | 1/8 |
|---|--|--|--|--|--|--|--|--|
| log~2~ | 0 | 1 | 2 | 3 | 4 | −1 | −2 | −3 |

## Calculation 1: two equal MCS

MCS 12 is used 50 % of the time, MCS 13 is used 50 % of the time.

1. p(12) = 1/2. log~2~(1/2) = −1. Then 1/2 × (−1) = −0.5
2. p(13) = 1/2. The same: −0.5
3. Sum: −0.5 − 0.5 = −1
4. Minus the sum: **H = 1 bit**

## Calculation 2: three MCS, not equal

MCS 20: 25 %. MCS 21: 50 %. MCS 22: 25 %.

1. MCS 20: 1/4 × (−2) = −0.5
2. MCS 21: 1/2 × (−1) = −0.5
3. MCS 22: 1/4 × (−2) = −0.5
4. Sum = −1.5, so **H = 1.5 bits**

This example is one of our unit tests (chapter 16). The program must find exactly 1.5.

## Calculation 3: a real second from our experiment

This is a real line of the file `results/raw/slow-1/raw_hist.csv`. In this second, the antenna used:

| MCS | PRBs | Share p | log~2~ p | p × log~2~ p |
|--|---|---|---|---|
| 8 | 38 998 | 0.958 | −0.062 | −0.059 |
| 9 | 1 712 | 0.042 | −4.572 | −0.192 |
| **Total** | **40 710** | **1** | | **−0.252** |

So H = **0.25 bit** for this second. The file of the xApp says 0.2516. It is the same.

## Calculation 4: another real second, one second earlier

| MCS | PRBs | Share p | log~2~ p | p × log~2~ p |
|--|---|---|---|---|
| 8 | 2 244 | 0.074 | −3.766 | −0.277 |
| 11 | 20 294 | 0.665 | −0.589 | −0.392 |
| 13 | 7 986 | 0.262 | −1.934 | −0.506 |
| **Total** | **30 524** | **1** | | **−1.174** |

H = **1.17 bit**. The xApp found 1.1745. Again the same.

:::: try
Take a calculator and do the calculation 4 again. On a phone or in a spreadsheet, log~2~(x) can be written `log(x)/log(2)`. In Excel: `=LOG(0.665;2)` (French version) or `=LOG(0.665,2)`.
::::

## How high can it go?

The maximum is when all the MCS are used equally. In our table there are 29 MCS (0 to 28). So:

> maximum = log~2~(29) = **4.86 bits**, that we round to 4.9.

We never see this in practice. The highest value in all our data is 3.47.

| H | Same variety as... |
|---|----|
| 0 | 1 MCS |
| 1 | 2 equal MCS |
| 2 | 4 equal MCS |
| 3 | 8 equal MCS |
| 3.1 (our slow test) | about 8.6 equal MCS |
| 1.3 (our fast test) | about 2.5 equal MCS |
| 4.86 | 29 equal MCS (the maximum) |

To find the second column, calculate 2^H^. For example 2^3.1^ = 8.6.

## What entropy does not say

This point is very important. Entropy looks at **how many different colours** there are and how often. It does not look at **which** colours.

These two cases have the same entropy, 1 bit:

- half MCS 12, half MCS 13 (a very small movement),
- half MCS 2, half MCS 24 (a huge movement).

And these two cases have the same entropy, 0 bit:

- always MCS 24 (excellent),
- always MCS 2 (very bad).

:::: remember
Entropy says **how much variety**, not **how good** and not **how far**. This is why our program always shows the **mean MCS** next to H.
::::

## Why not use something simpler?

A question that everybody asks: why not the average MCS, or the difference between the highest and the lowest MCS?

| Idea | Problem |
|---|------|
| The average MCS | It says the level, not the movement. "Always 13" and "half 6, half 20" have the same average: 13 |
| Highest minus lowest | One single unusual PRB changes it completely. It is too sensitive |
| The standard deviation | A good idea too. It says how far the values are from the average, in MCS steps. But the subject asks for the entropy |
| The entropy | It counts the variety, and one unusual PRB has almost no effect |
