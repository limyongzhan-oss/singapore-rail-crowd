-- Weekday morning peak (07:00-08:59) destinations: how big, and how wide the catchment.
-- origins_for_80pct = fewest origin stations that together supply 80% of a destination's trips.
WITH am AS (
    SELECT dest, origin, sum(trips) AS trips
    FROM od WHERE day_type = 'WD' AND hour IN (7, 8) GROUP BY ALL
), ranked AS (
    SELECT *, sum(trips) OVER (PARTITION BY dest ORDER BY trips DESC, origin
                               ROWS UNBOUNDED PRECEDING) AS cum,
              sum(trips) OVER (PARTITION BY dest) AS total
    FROM am
)
SELECT dest,
       max(total)                                   AS am_trips_3m,
       count(*)                                     AS distinct_origins,
       count(*) FILTER (WHERE cum - trips < 0.8 * total) AS origins_for_80pct,
       arg_max(origin, trips)                       AS top_origin,
       round(max(trips) / max(total), 3)            AS top_origin_share
FROM ranked GROUP BY dest ORDER BY am_trips_3m DESC;
