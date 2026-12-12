BEGIN;

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM analytics.dark_intervals
    ) THEN
        RAISE EXCEPTION
            'Dark intervals table is not empty. Migration cancelled.';
    END IF;
END
$$;

ALTER TABLE analytics.dark_intervals

    ADD COLUMN config_sha256 TEXT NOT NULL
        CHECK (config_sha256 ~ '^[a-f0-9]{64}$'),

    ADD COLUMN detection_config JSONB NOT NULL,

    ADD COLUMN source_timezone_verified BOOLEAN
        NOT NULL DEFAULT FALSE,

    ADD COLUMN validation_status TEXT
        NOT NULL DEFAULT 'experimental'
        CHECK (
            validation_status IN (
                'experimental',
                'validated'
            )
        ),

    ADD CONSTRAINT dark_interval_verified_timestamp_required
        CHECK (
            validation_status <> 'validated'
            OR source_timezone_verified = TRUE
        ),

    ADD CONSTRAINT dark_interval_detection_unique
        UNIQUE (
            preceding_observation_id,
            following_observation_id,
            detection_method,
            detector_version,
            config_sha256
        );

COMMIT;
