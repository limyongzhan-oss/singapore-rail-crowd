-- One row per station: weekday 24-h profile pooled over all months,
-- as each hour's share of the station's weekday tap-ins / tap-outs.
-- Pooling months first, then taking shares, means day counts cancel out.
WITH pooled AS (
    SELECT code, hour, sum(tap_in) AS tap_in, sum(tap_out) AS tap_out
    FROM node WHERE day_type = 'WD' GROUP BY ALL
)
SELECT code, hour,
       tap_in  / sum(tap_in)  OVER (PARTITION BY code) AS share_in,
       tap_out / sum(tap_out) OVER (PARTITION BY code) AS share_out,
       sum(tap_in + tap_out) OVER (PARTITION BY code)  AS weekday_taps_3m
FROM pooled
ORDER BY code, hour;
