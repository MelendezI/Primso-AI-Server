BEGIN;

GRANT SELECT, INSERT, UPDATE
ON analytics.dark_intervals
TO health_analytics;

GRANT USAGE, SELECT
ON SEQUENCE analytics.dark_intervals_dark_interval_id_seq
TO health_analytics;

COMMIT;
