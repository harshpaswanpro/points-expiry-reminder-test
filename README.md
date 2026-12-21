# Points Expiry Reminder Test

`SQL (recursive CTE, window functions) · Python · SciPy · Matplotlib`

Loyalty points are about to expire. **Does a reminder make more members redeem, and is it better to send it 30 days or 7 days before?**

![Demo](assets/demo.gif)

*The lead of each reminder over no reminder, day by day. The 30-day message looks unbeatable at first.*

> The data is simulated so that anyone can run the project and check the answer.

## What I found

- **Send it 7 days before.** It raised redemption from 30.0% to 35.5%, a gain of **5.5 points** (interval 4.3 to 6.7). The 30-day reminder gained 3.3.
- **Stopping early would have picked the wrong one.** On day 20 the 30-day reminder led by 10.9 points. Much of that was people redeeming sooner, not more people redeeming.
- **There is a cost.** Members who turned off messages rose from 0.29% to 0.97%.
- **Do not message members with under 500 points.** They cannot buy anything, showed no gain, and caused 37% of the extra opt-outs while being 14% of members.

## Results

### Why does the leader change?

![Why does the leader change?](assets/1_over_time.png)

The orange line falls because the no-reminder group catches up: many early redeemers would have redeemed anyway.

### Final result

![Final result](assets/2_result.png)

Both reminders work, and the 7-day one works better. Both raise opt-outs by a similar amount.

### Who should get it?

![Who should get it?](assets/3_by_balance.png)

For the 7-day reminder. The small drop for members under 500 points (-1.2) is chance: the true effect there is zero by design, and it averages zero over 120 repeated tests. Small groups often show patterns that are not real.

## How it works

1. **Plan the size first.** Finding a 3-point gain with 90% power needs 5,945 members in each group. The test uses 15,000.
2. **Assign at random.** 45,000 members go to no reminder, 30 days or 7 days.
3. **Fix the decision day.** The result is read on day 45, when points expire, not when a line looks good.
4. **Allow for two comparisons.** Intervals are widened because two reminders are each compared with none.
5. **Watch a guardrail.** Opt-outs are measured alongside redemptions.

## Run it

Needs Python 3.11 or newer. It takes about a minute.

```bash
pip install -r requirements.txt
python run.py            # rebuilds every chart and result
python test_project.py   # runs the checks
```

## Checks

- SQL results match pandas
- Groups are alike before any message is sent
- The planted effect is inside the interval
- False alarms stay rare when reminders do nothing
- The test is large enough

## Limits and assumptions

- The data is simulated, including how members react. A real programme needs its own test.
- Redemptions cost the bank money. This test does not measure whether the extra ones are worth it.
- It covers one expiry date. Repeated reminders may wear people out.

## Files

| File | What it holds |
|---|---|
| `run.py` | Data, analysis and charts |
| `queries.sql` | The three SQL queries |
| `style.py` | Chart style |
| `test_project.py` | Automated checks |
| `assets/` | Charts and demo |
| `results/` | Tables and `metrics.json`, the source of every number above |
