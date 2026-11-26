-- LTO fuel burn per kN rated thrust, computed in BigQuery.
-- ICAO times-in-mode (min): takeoff 0.7, climb-out 2.2, approach 4.0, idle 26.0
CREATE OR REPLACE VIEW `{project}.{dataset}.engine_features` AS
SELECT
  *,
  (ff_takeoff * 0.7 + ff_climb * 2.2 + ff_approach * 4.0 + ff_idle * 26.0) * 60 AS lto_fuel_kg,
  (ff_takeoff * 0.7 + ff_climb * 2.2 + ff_approach * 4.0 + ff_idle * 26.0) * 60
    / rated_thrust_kn AS fuel_per_kn,
  LN((ff_takeoff * 0.7 + ff_climb * 2.2 + ff_approach * 4.0 + ff_idle * 26.0) * 60
    / rated_thrust_kn) AS log_fuel_per_kn
FROM `{project}.{dataset}.engines_clean`;
