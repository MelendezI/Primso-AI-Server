# Prismo Health - Temporal Data Integrity

## Standards

- Preserve original source timestamps.
- Store verified absolute timestamps in UTC.
- Use explicit source timezone information during ingestion.
- Use America/New_York for local reporting.
- Handle daylight saving through standard timezone libraries.
- Never silently assume or correct an unknown source timezone.

## Dexcom Initial Import Finding

The original Dexcom CSV contains timestamps without explicit
timezone offsets.

The initial importer interpreted these timestamps using the
PostgreSQL UTC session timezone.

The source timezone has not yet been independently verified.

Timestamp consistency between the raw and normalized database
layers was verified successfully.

## Outstanding Verification

Determine whether the original Dexcom export represents local
time or UTC before correcting stored timestamps or publishing
validated local-day analytics.

## Future Sources

Every new data source should have its timestamp format,
timezone interpretation and temporal accuracy investigated
before production analytics are performed.
