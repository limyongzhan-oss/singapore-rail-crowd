-- Load the raw LTA extracts into two tables. Paths are relative to the repo root.
CREATE OR REPLACE TABLE node AS
SELECT
    replace(YEAR_MONTH, '-', '')          AS month,      -- '202608'
    CASE DAY_TYPE WHEN 'WEEKDAY' THEN 'WD' ELSE 'WE' END AS day_type,
    TIME_PER_HOUR                         AS hour,
    PT_CODE                               AS code,
    TOTAL_TAP_IN_VOLUME                   AS tap_in,
    TOTAL_TAP_OUT_VOLUME                  AS tap_out
FROM read_csv('transport_node_train_*/transport_node_train_*.csv', header = true);

CREATE OR REPLACE TABLE od AS
SELECT
    replace(YEAR_MONTH, '-', '')          AS month,
    CASE DAY_TYPE WHEN 'WEEKDAY' THEN 'WD' ELSE 'WE' END AS day_type,
    TIME_PER_HOUR                         AS hour,
    ORIGIN_PT_CODE                        AS origin,
    DESTINATION_PT_CODE                   AS dest,
    TOTAL_TRIPS                           AS trips
FROM read_csv('origin_destination_train_*/origin_destination_train_*.csv', header = true);
