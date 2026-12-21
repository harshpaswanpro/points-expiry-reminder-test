"""Should members be reminded before points expire, and when? A three-way test with a trap: the early leader is not the winner."""
import re
import sqlite3
from math import ceil
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

from style import AQUA, BLUE, INK, MUTED, ORANGE, RESULTS, SECONDARY, plt, save, save_gif, save_metrics

NONE, EARLY, LATE = "No reminder", "30 days before", "7 days before"
ARMS = [NONE, EARLY, LATE]
EXPIRY, SENT = 45, {EARLY: 15, LATE: 38}
Z = norm.ppf(1 - .05 / 2 / 2)                 # two comparisons with "no reminder", so each interval is a little wider
BANDS = ["Under 500", "500 to 1,999", "2,000 or more"]
EFFECT = {EARLY: np.array([0, .035, .045]), LATE: np.array([0, .06, .08])}      # planted: extra members who redeem
PULLED = {EARLY: .40, LATE: .25}               # planted: people who would have redeemed anyway, but now do it sooner


def members_needed(base=.30, lift=.03, power=.9):
    p = base + lift
    return ceil((Z + norm.ppf(power)) ** 2 * (base * (1 - base) + p * (1 - p)) / lift ** 2)


def make_members(per_arm=15_000, seed=8, effect=True):
    rng = np.random.default_rng(seed)
    n = 3 * per_arm
    arm = rng.permutation(np.repeat(ARMS, per_arm))
    points = np.clip(rng.lognormal(np.log(1500), 1.0, n), 50, 60_000).round().astype(int)
    band = np.digitize(points, [500, 2000])
    u = rng.random(n)
    base = np.array([.02, .28, .42])[band]
    natural = np.floor(EXPIRY * rng.beta(1.6, 1.1, n)).astype(int) + 1
    natural = np.minimum(natural, EXPIRY)
    day = np.where(u < base, natural, 0)
    opt = rng.random(n)
    opted = opt < .003
    if effect:
        for a, sent in SENT.items():
            soon = np.minimum(sent + rng.geometric(.35, n) - 1, EXPIRY)
            pulled = (arm == a) & (day > sent) & (rng.random(n) < PULLED[a])
            day = np.where(pulled, np.minimum(day, soon), day)
            extra = (arm == a) & (u >= base) & (u < base + EFFECT[a][band])
            day = np.where(extra, soon, day)
            opted |= (arm == a) & (opt < np.array([.019, .009, .007])[band])
    return pd.DataFrame({"member_id": np.arange(n), "arm": arm, "points": points, "redeem_day": pd.array(np.where(day > 0, day, -1), dtype="Int64").copy(), "opted_out": opted.astype(int)}).assign(
        redeem_day=lambda d: d.redeem_day.mask(d.redeem_day < 0))


def query(members):
    text = (Path(__file__).parent / "queries.sql").read_text(encoding="utf-8")
    parts = re.split(r"-- name: (\w+)\n", text)[1:]
    with sqlite3.connect(":memory:") as con:
        members.astype({"redeem_day": "Float64"}).to_sql("members", con, index=False)
        return {name: pd.read_sql(sql, con) for name, sql in zip(parts[::2], parts[1::2])}


def lift(x1, n1, x0, n0):
    """Difference in share, with its margin."""
    p1, p0 = x1 / n1, x0 / n0
    return p1 - p0, Z * np.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)


def main():
    m = make_members()
    q = query(m)
    r = q["result"].set_index("arm")
    share = q["by_day"].pivot(index="day", columns="arm", values="redeemed")
    gain = {a: lift(r.redeemed[a], r.members[a], r.redeemed[NONE], r.members[NONE]) for a in SENT}
    gap, gap_margin = lift(r.redeemed[LATE], r.members[LATE], r.redeemed[EARLY], r.members[EARLY])
    curve = 100 * share[[EARLY, LATE]].sub(share[NONE], axis=0)
    peek = int(curve[EARLY].idxmax())

    def draw(ax, upto):
        ax.axhline(0, color=SECONDARY, lw=1)
        for a, color in ((EARLY, ORANGE), (LATE, BLUE)):
            s = curve[a].loc[:upto]
            ax.plot(s.index, s, color=color)
            ax.axvline(SENT[a], color=color, ls=":", lw=1.3)
            ax.text(SENT[a] - .4, 12.6, f"Sent {a}", ha="right", color=SECONDARY, fontsize=9)
            if upto >= SENT[a]:
                ax.text(upto + .5, s.iloc[-1], f"{a}\n{s.iloc[-1]:+.1f}", va="center", color=INK, fontsize=9)
        ax.set(xlim=(0, EXPIRY + 7), ylim=(-1.5, 13.5), xticks=range(0, 46, 5), xlabel="Day of the test (points expire on day 45)", ylabel="Extra members redeemed so far\n(percentage points)")

    fig, ax = plt.subplots(figsize=(8, 4.3))
    draw(ax, EXPIRY)
    ax.set_title("The early leader is not the winner")
    save(fig, "1_over_time.png")

    fig, ax = plt.subplots(figsize=(8, 4.3))
    fig.subplots_adjust(left=.12, right=.97, top=.88, bottom=.14)

    def update(k):
        ax.clear()
        draw(ax, k)
        ax.set_title(f"Lead over no reminder, day {k}")

    save_gif(fig, update, list(range(6, EXPIRY + 1, 3)) + [EXPIRY] * 6, fps=3)

    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.9))
    for ax, col, title, fmt in ((axes[0], "redeemed", "Redeemed before expiry (%)", "%.1f"), (axes[1], "opted_out", "Turned off messages (%)", "%.2f")):
        v = [100 * r[col][a] / r.members[a] for a in ARMS]
        se = [100 * 1.96 * np.sqrt(x / 100 * (1 - x / 100) / r.members[a]) for x, a in zip(v, ARMS)]
        ax.bar(ARMS, v, .58, color=[MUTED, ORANGE, BLUE], yerr=se, error_kw={"capsize": 4, "lw": 1.4, "ecolor": INK})
        for i, (x, e) in enumerate(zip(v, se)):
            ax.text(i, x + e + max(v) * .03, fmt % x, ha="center", color=INK, fontweight="bold")
        ax.set_ylim(0, max(v) * 1.25)
        ax.grid(axis="x", visible=False)
        ax.set_title(title, fontsize=11)
    save(fig, "2_result.png")

    b = q["by_balance"].set_index(["balance", "arm"])
    seg = {band: lift(b.redeemed[band, LATE], b.members[band, LATE], b.redeemed[band, NONE], b.members[band, NONE]) for band in BANDS}
    out = {band: lift(b.opted_out[band, LATE], b.members[band, LATE], b.opted_out[band, NONE], b.members[band, NONE]) for band in BANDS}
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.7), sharey=True)
    for ax, d, title, good in ((axes[0], seg, "Extra members who redeem (points)", BLUE), (axes[1], out, "Extra members who turn off messages (points)", ORANGE)):
        for y, band in enumerate(BANDS):
            v, e = 100 * d[band][0], 100 * d[band][1]
            ax.errorbar(v, y, xerr=e, fmt="o", ms=8, color=good, capsize=4, lw=1.6)
            ax.text(v, y + .2, f"{v:+.1f}", ha="center", color=INK, fontweight="bold")
        ax.axvline(0, color=SECONDARY, lw=1)
        ax.set_yticks(range(3), [x + " points" for x in BANDS])
        ax.set_ylim(-.5, 2.6)
        ax.set_title(title, fontsize=11)
    save(fig, "3_by_balance.png")

    small = b.xs("Under 500").members.sum() / len(m)
    all_out = (b.opted_out[:, LATE] - b.opted_out[:, NONE] / b.members[:, NONE] * b.members[:, LATE]).clip(lower=0)
    m.head(400).to_csv(RESULTS / "members_sample.csv", index=False)
    r.to_csv(RESULTS / "result.csv")
    curve.round(2).to_csv(RESULTS / "lead_by_day.csv")
    save_metrics({
        "members": len(m), "per_arm": int(r.members[NONE]), "needed_per_arm": members_needed(),
        "none_pct": round(100 * r.redeemed[NONE] / r.members[NONE], 1), "early_pct": round(100 * r.redeemed[EARLY] / r.members[EARLY], 1), "late_pct": round(100 * r.redeemed[LATE] / r.members[LATE], 1),
        "early_lift": round(100 * gain[EARLY][0], 1), "early_low": round(100 * (gain[EARLY][0] - gain[EARLY][1]), 1), "early_high": round(100 * sum(gain[EARLY]), 1),
        "late_lift": round(100 * gain[LATE][0], 1), "late_low": round(100 * (gain[LATE][0] - gain[LATE][1]), 1), "late_high": round(100 * sum(gain[LATE]), 1),
        "gap": round(100 * gap, 1), "gap_low": round(100 * (gap - gap_margin), 1), "gap_high": round(100 * (gap + gap_margin), 1),
        "peek_day": peek, "peek_lead": round(curve[EARLY].max(), 1),
        "optout_none": round(100 * r.opted_out[NONE] / r.members[NONE], 2), "optout_late": round(100 * r.opted_out[LATE] / r.members[LATE], 2),
        "small_members_pct": round(100 * small), "small_lift": round(100 * seg["Under 500"][0], 1), "small_low": round(100 * (seg["Under 500"][0] - seg["Under 500"][1]), 1), "small_high": round(100 * sum(seg["Under 500"]), 1),
        "small_optout": round(100 * out["Under 500"][0], 1), "small_share_of_optouts": round(100 * all_out["Under 500"] / all_out.sum()),
    })


if __name__ == "__main__":
    main()
