DROP TABLE IF EXISTS fact_hourly_bike_rides CASCADE;
DROP TABLE IF EXISTS fact_hourly_forecast CASCADE;
DROP TABLE IF EXISTS dim_location CASCADE;


CREATE TABLE dim_location (
    location_id SERIAL PRIMARY KEY,
    lat DECIMAL(9, 6) NOT NULL,
    lon DECIMAL(9, 6) NOT NULL,
    UNIQUE (lat, lon)
);

CREATE TABLE fact_hourly_forecast (
    id                    SERIAL       PRIMARY KEY,
    time                  TIMESTAMP    NOT NULL,
    temperature_2m        DECIMAL(8, 2) NOT NULL,
    relative_humidity_2m  SMALLINT     NOT NULL,
    precipitation         DECIMAL(8, 2) NOT NULL,
    wind_speed_10m        DECIMAL(8, 2) NOT NULL,
    location_id           INT          NOT NULL,
    CONSTRAINT fk_location FOREIGN KEY (location_id)
        REFERENCES dim_location (location_id),
    UNIQUE (location_id, time)
);

CREATE TABLE fact_hourly_bike_rides (
    id           SERIAL     PRIMARY KEY,
    time         TIMESTAMP  NOT NULL,
    ride_count   INT        NOT NULL,
    location_id  INT        NOT NULL,
    CONSTRAINT fk_bike_location FOREIGN KEY (location_id)
        REFERENCES dim_location (location_id),
    UNIQUE (location_id, time)
);
