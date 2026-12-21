import unittest

import numpy as np

import run


class ReminderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = run.make_members()
        cls.q = run.query(cls.m)
        cls.r = cls.q["result"].set_index("arm")

    def lift(self, r, a):
        return run.lift(r.redeemed[a], r.members[a], r.redeemed[run.NONE], r.members[run.NONE])

    def test_sql_matches_pandas(self):
        got = self.m.groupby("arm").redeem_day.count()
        for a in run.ARMS:
            self.assertEqual(self.r.redeemed[a], got[a])
        last = self.q["by_day"].query("day == 45").set_index("arm").redeemed
        for a in run.ARMS:
            self.assertAlmostEqual(last[a], got[a] / self.r.members[a])

    def test_groups_are_equal_in_size_and_alike_before_the_test(self):
        self.assertEqual(self.r.members.nunique(), 1)
        early = self.m[self.m.redeem_day <= 14].groupby("arm").size() / self.r.members
        self.assertLess(early.max() - early.min(), .015)

    def test_the_planted_effect_is_inside_the_interval(self):
        band = np.digitize(self.m.points, [500, 2000])
        for a in run.SENT:
            true = run.EFFECT[a][band[(self.m.arm == a).to_numpy()]].mean()
            value, margin = self.lift(self.r, a)
            self.assertLess(abs(value - true), margin)

    def test_false_alarms_stay_rare_when_reminders_do_nothing(self):
        alarms = 0
        for seed in range(60):
            r = run.query(run.make_members(3000, seed, effect=False))["result"].set_index("arm")
            alarms += any(abs(v) > e for v, e in (self.lift(r, a) for a in run.SENT))
        self.assertLessEqual(alarms, 8)          # about 3 expected in 60

    def test_the_test_is_large_enough(self):
        self.assertGreaterEqual(self.r.members.min(), run.members_needed())


if __name__ == "__main__":
    unittest.main()
