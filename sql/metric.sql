CREATE OR REPLACE VIEW `{project}.{dataset}.engine_features` AS
WITH burn AS (
  SELECT
    *,
    (ff_takeoff * 0.7 + ff_climb * 2.2 + ff_approach * 4.0 + ff_idle * 26.0) * 60 AS lto_fuel_kg
  FROM `{project}.{dataset}.engines_clean`
)
SELECT
  *,
  lto_fuel_kg / rated_thrust_kn AS fuel_per_kn,
  LN(lto_fuel_kg / rated_thrust_kn) AS log_fuel_per_kn
FROM burn;
