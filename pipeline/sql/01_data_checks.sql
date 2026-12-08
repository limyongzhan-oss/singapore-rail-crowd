-- Sanity checks. Every row returned should be read by a human before trusting the outputs.
-- 1. Monthly totals: taps in/out from the node file vs trips in the OD file.
--    They come from different LTA products, so a small gap is expected, not an error.
SELECT n.month, n.day_type,
       n.tap_in, n.tap_out, o.od_trips,
       round(o.od_trips / n.tap_in, 4)            AS od_to_tapin_ratio,
       round((n.tap_out - n.tap_in) / n.tap_in, 4) AS out_minus_in_share
FROM (SELECT month, day_type, sum(tap_in) tap_in, sum(tap_out) tap_out FROM node GROUP BY ALL) n
JOIN (SELECT month, day_type, sum(trips) od_trips FROM od GROUP BY ALL) o USING (month, day_type)
ORDER BY month, day_type;
