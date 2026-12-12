BEGIN;

-- Safety check: this migration was designed for an empty table.
DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM analytics.daily_glucose_metrics
    ) THEN
        RAISE EXCEPTION
            'Analytics table is not empty. Migration cancelled.';
    END IF;
END
$$;

ALTER TABLE analytics.daily_glucose_metrics
    RENAME COLUMN time_in_range_pct
    TO observed_in_range_pct;

ALTER TABLE analytics.daily_glucose_metrics
    RENAME COLUMN time_above_range_pct
    TO observed_above_range_pct;

ALTER TABLE analytics.daily_glucose_metrics
    RENAME COLUMN time_below_range_pct
    TO observed_below_range_pct;

ALTER TABLE analytics.daily_glucose_metrics

    ADD COLUMN methodology_id TEXT NOT NULL,

    ADD COLUMN methodology_version TEXT NOT NULL,

    ADD COLUMN config_sha256 TEXT NOT NULL,

    ADD COLUMN calculation_config JSONB NOT NULL,

    ADD COLUMN reporting_timezone TEXT NOT NULL,

    ADD COLUMN source_timezone_verified BOOLEAN
        NOT NULL DEFAULT FALSE,

    ADD COLUMN expected_reading_count INTEGER
        CHECK (expected_reading_count > 0),

    ADD COLUMN observation_coverage_pct NUMERIC(7,2)
        CHECK (observation_coverage_pct >= 0),

    ADD COLUMN validation_status TEXT
        NOT NULL DEFAULT 'experimental'
        CHECK (
            validation_status IN (
                'experimental',
                'validated'
            )
        ),

    ADD CONSTRAINT valid_config_hash
        CHECK (
            config_sha256 ~ '^[a-f0-9]{64}$'
        ),

    ADD CONSTRAINT verified_timestamp_required
        CHECK (
            validation_status <> 'validated'
            OR source_timezone_verified = TRUE
        );

ALTER TABLE analytics.daily_glucose_metrics
    DROP CONSTRAINT daily_glucose_metrics_pkey;

ALTER TABLE analytics.daily_glucose_metrics
    ADD PRIMARY KEY (
        metric_date,
        methodology_id,
        methodology_version,
        config_sha256,
        reporting_timezone
    );

COMMIT;
