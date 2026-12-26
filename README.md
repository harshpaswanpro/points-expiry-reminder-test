# Before the sand runs out

Loyalty points are about to expire. Is it better to remind people 30 days before, or 7?

**Short answer: 7 days. That message lifted redemption from 30.0% to 35.5%. The 30 day message led by 10.9 points on day 20 and still lost, with 33.3%.**

**[▶ Run the test](https://harshpaswanpro.github.io/points-expiry-reminder-test/)** · **[See all my projects](https://harshpaswanpro.github.io/)**

[![Three giant hourglasses with flags in a desert at sunset](assets/desert.jpg)](https://harshpaswanpro.github.io/points-expiry-reminder-test/)

Three hourglasses stand in a desert, one for each group. The flags show who leads. Stop the test when you are sure.

> The 45,000 members are **simulated**, so anyone can run the project and check the answer.

## What I found

| Message | Used their points | Gain | Likely range |
|---|---|---|---|
| None | 30.0% | | |
| 30 days before | 33.3% | +3.3 | 2.1 to 4.5 |
| **7 days before** | **35.5%** | **+5.5** | **4.3 to 6.7** |

- **Sooner is not more.** Many early redeemers would have redeemed anyway. Their lead melts as the last day comes.
- **It has a cost.** Members who turn messages off rise from 0.29% to 0.97%.
- **Leave out members with fewer than 500 points.** They cannot buy anything. They are 14% of members and caused 37% of the extra opt-outs.

![The lead of each message, day by day](assets/1_over_time.png)

## How it is built

| Path | What it does |
|---|---|
| `run.py` | Plans the size, simulates the members, reads the result on day 45, draws the charts |
| `queries.sql` | The same results in SQL, with a recursive query for the days |
| `test_project.py` | Checks SQL against pandas, that groups start equal, and that false alarms stay rare |
| `web/` | The 3D desert, written with three.js |

```
pip install -r requirements.txt
python run.py && python test_project.py
npm install && npm run build
```

Finding a gain of 3 points nine times in ten needs 5,945 members in a group. The test uses 15,000. The ranges allow for two comparisons.

## Be careful

- How members react is simulated too. A real programme needs its own test.
- The test does not say if the extra redemptions are worth their cost to the bank.
- It covers one expiry date. Repeated messages may wear people out.

By Harsh Paswan.
