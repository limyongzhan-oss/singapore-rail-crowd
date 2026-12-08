-- Station x month x day type x hour, monthly totals (no per-day division: by design).
-- Adds two ratios that are immune to day-count differences:
--   net_flow   = (out - in) / (out + in)   in [-1, 1]; > 0 more people arrive than leave
--   share_in / share_out = this hour's share of the station's month/day-type total
SELECT month, day_type, hour, code, tap_in, tap_out,
       (tap_out - tap_in) / nullif(tap_out + tap_in, 0)                          AS net_flow,
       tap_in  / sum(tap_in)  OVER (PARTITION BY month, day_type, code)          AS share_in,
       tap_out / sum(tap_out) OVER (PARTITION BY month, day_type, code)          AS share_out
FROM node
ORDER BY month, day_type, code, hour;
