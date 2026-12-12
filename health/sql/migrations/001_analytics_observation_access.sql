-- Allow the analytics role to read normalized glucose observations.

GRANT SELECT ON core.glucose_observations
TO health_analytics;
