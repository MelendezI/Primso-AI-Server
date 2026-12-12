# Prismo Health Analytics

## Purpose

Calculate reproducible glucose statistics from normalized
observations without relying on an LLM.

## Components

- calculate_daily_glucose.py: Calculation and persistence engine.
- analytics_config.py: Configuration loading and validation.
- ../config/glucose_analytics.toml: Analytical definitions.

## Usage

Read-only preview:

/opt/prismo-health/venv/bin/python \
health/analytics/calculate_daily_glucose.py

Save experimental results:

/opt/prismo-health/venv/bin/python \
health/analytics/calculate_daily_glucose.py --timezone UTC --save

## Methodology

- Numeric statistics exclude non-numeric High/Low states.
- Standard deviation uses population standard deviation.
- Range percentages include classified High/Low observations.
- Range percentages represent observations, not elapsed time.
- Analytical thresholds are configuration-driven.
- Missing glucose values are not estimated.

## Provenance

Stored results retain:

- Methodology identifier and version.
- Configuration SHA-256 fingerprint.
- Complete analytical configuration.
- Reporting timezone.
- Source timezone verification status.
- Calculation timestamp.
- Observation count and nominal coverage.
- Validation status.

## Observation Coverage

Coverage is calculated from recorded observations divided by
nominal expected observations at five-minute intervals.

Expected daily counts account for daylight saving transitions.

Coverage is an estimate of observation availability and does
not establish actual sensor uptime.

## Security

Analytics uses the restricted health_analytics_user account.

The engine reads normalized observations and writes calculated
results without modifying authoritative source records.

## Repeatability

Results using the same date, methodology, configuration and
reporting timezone share a unique database key.

Recalculations update existing experimental results.
The engine does not overwrite validated results.

## Current Limitations

- Original Dexcom source timezone remains unverified.
- All saved analytical results remain experimental.
- Fully missing days do not yet receive analytical records.
- Five-category persistent analytics is not implemented.
- Exact input dataset revisions are not yet fingerprinted.
- Vendor statistical equivalence remains unverified.
- Changing configuration requires administrator approval.
- No medical decisions or device control are performed.
