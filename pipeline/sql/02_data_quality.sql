-- 2. Nulls, negatives, duplicate keys and station-hour gaps.
SELECT 'node null/negative' AS check_name, count(*) AS n FROM node
 WHERE tap_in IS NULL OR tap_out IS NULL OR tap_in < 0 OR tap_out < 0
UNION ALL
SELECT 'node duplicate keys', count(*) FROM
 (SELECT month, day_type, hour, code FROM node GROUP BY ALL HAVING count(*) > 1)
UNION ALL
SELECT 'od null/non-positive', count(*) FROM od WHERE trips IS NULL OR trips <= 0
UNION ALL
SELECT 'od self-trips (origin = dest)', count(*) FROM od WHERE origin = dest
UNION ALL
SELECT 'node station-hours missing (of 185 x 20 x 2 x 3)',
       185 * 20 * 2 * 3 - count(*) FROM node;
