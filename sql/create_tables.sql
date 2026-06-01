CREATE SCHEMA IF NOT EXISTS coursework;


CREATE TABLE IF NOT EXISTS coursework.countries (
    country_id SERIAL PRIMARY KEY,
    country_name VARCHAR(100) UNIQUE NOT NULL,
    country_code VARCHAR(2),
    min_latitude NUMERIC(10, 6),
    max_latitude NUMERIC(10, 6),
    min_longitude NUMERIC(10, 6),
    max_longitude NUMERIC(10, 6),
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE coursework.aeroplanes (
    aeroplane_id SERIAL PRIMARY KEY,
    icao24 VARCHAR(6) NOT NULL,
    callsign VARCHAR(10),
    country_name VARCHAR(100),
    origin_country VARCHAR(100),
    velocity NUMERIC(10, 2),
    heading NUMERIC(10, 2),
    longitude NUMERIC(10, 6),
    latitude NUMERIC(10, 6),
    altitude NUMERIC(10, 2),
    last_seen TIMESTAMP,
    capture_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (country_name) REFERENCES coursework.countries(country_name) ON DELETE SET NULL
);


CREATE INDEX IF NOT EXISTS idx_aeroplanes_country ON coursework.aeroplanes(country_name);
CREATE INDEX IF NOT EXISTS idx_aeroplanes_callsign ON coursework.aeroplanes(callsign);
CREATE INDEX IF NOT EXISTS idx_aeroplane_velocity ON coursework.aeroplanes(velocity);
