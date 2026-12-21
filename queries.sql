-- One row per member whose points expire on day 45. redeem_day is NULL if the member never redeemed.

-- name: result
SELECT arm, COUNT(*) AS members, SUM(redeem_day IS NOT NULL) AS redeemed, SUM(opted_out) AS opted_out
FROM members GROUP BY arm;

-- name: by_day
WITH RECURSIVE days(day) AS (SELECT 0 UNION ALL SELECT day + 1 FROM days WHERE day < 45),
     counts AS (SELECT arm, redeem_day AS day, COUNT(*) AS n FROM members WHERE redeem_day IS NOT NULL GROUP BY arm, redeem_day),
     sizes AS (SELECT arm, COUNT(*) AS members FROM members GROUP BY arm)
SELECT s.arm, d.day, 1.0 * SUM(COALESCE(c.n, 0)) OVER (PARTITION BY s.arm ORDER BY d.day) / s.members AS redeemed
FROM sizes s CROSS JOIN days d LEFT JOIN counts c ON c.arm = s.arm AND c.day = d.day
ORDER BY s.arm, d.day;

-- name: by_balance
SELECT CASE WHEN points < 500 THEN 'Under 500' WHEN points < 2000 THEN '500 to 1,999' ELSE '2,000 or more' END AS balance, arm,
       COUNT(*) AS members, SUM(redeem_day IS NOT NULL) AS redeemed, SUM(opted_out) AS opted_out
FROM members GROUP BY balance, arm;
