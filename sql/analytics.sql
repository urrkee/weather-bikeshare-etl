SELECT
    f.time::date                     AS day,
    ROUND(MIN(f.temperature_2m), 1)  AS min_temp,
    ROUND(AVG(f.temperature_2m), 1)  AS avg_temp,
    ROUND(MAX(f.temperature_2m), 1)  AS max_temp
FROM fact_hourly_forecast f
GROUP BY f.time::date
ORDER BY day;


SELECT
    f.time            AS hour,
    f.temperature_2m  AS temperature,
    l.lat,
    l.lon
FROM fact_hourly_forecast f
JOIN dim_location l ON l.location_id = f.location_id
ORDER BY f.temperature_2m DESC
LIMIT 1;


SELECT
    f.time::date                                AS day,
    ROUND(SUM(f.precipitation), 1)              AS total_precip_mm,
    COUNT(*) FILTER (WHERE f.precipitation > 0) AS rainy_hours
FROM fact_hourly_forecast f
GROUP BY f.time::date
ORDER BY day;


SELECT
    EXTRACT(HOUR FROM f.time)::int    AS hour_of_day,
    ROUND(AVG(f.temperature_2m), 1)   AS avg_temp
FROM fact_hourly_forecast f
GROUP BY hour_of_day
ORDER BY hour_of_day;


SELECT day, hour, wind_speed_10m
FROM (
    SELECT
        f.time::date   AS day,
        f.time         AS hour,
        f.wind_speed_10m,
        ROW_NUMBER() OVER (
            PARTITION BY f.time::date
            ORDER BY f.wind_speed_10m DESC
        ) AS rn
    FROM fact_hourly_forecast f
) ranked
WHERE rn = 1
ORDER BY day;


SELECT
    l.lat,
    l.lon,
    COUNT(*)                              AS hours_recorded,
    ROUND(AVG(f.temperature_2m), 1)       AS avg_temp,
    ROUND(AVG(f.relative_humidity_2m), 0) AS avg_humidity,
    ROUND(SUM(f.precipitation), 1)        AS total_precip_mm
FROM fact_hourly_forecast f
JOIN dim_location l ON l.location_id = f.location_id
GROUP BY l.lat, l.lon;


SELECT
    width_bucket(w.temperature_2m, 15, 35, 4) AS temp_bucket,
    COUNT(*)                                  AS hours,
    ROUND(AVG(b.ride_count), 1)               AS avg_rides
FROM fact_hourly_bike_rides b
JOIN fact_hourly_forecast w USING (location_id, time)
GROUP BY temp_bucket
ORDER BY temp_bucket;


SELECT
    b.time,
    b.ride_count,
    w.temperature_2m,
    w.precipitation
FROM fact_hourly_bike_rides b
JOIN fact_hourly_forecast w USING (location_id, time)
ORDER BY b.time
LIMIT 10;
