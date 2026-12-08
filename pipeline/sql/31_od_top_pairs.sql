-- Busiest station-to-station pairs, weekday AM peak vs weekday PM peak (3 months pooled).
SELECT 'AM 07-09' AS period, origin, dest, sum(trips) AS trips
FROM od WHERE day_type = 'WD' AND hour IN (7, 8) GROUP BY origin, dest
QUALIFY row_number() OVER (ORDER BY sum(trips) DESC) <= 15
UNION ALL
SELECT 'PM 17-20', origin, dest, sum(trips)
FROM od WHERE day_type = 'WD' AND hour IN (17, 18, 19) GROUP BY origin, dest
QUALIFY row_number() OVER (ORDER BY sum(trips) DESC) <= 15
ORDER BY period, trips DESC;
