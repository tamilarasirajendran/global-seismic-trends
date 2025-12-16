# db_setup.sql

CREATE DATABASE IF NOT EXISTS earthquakes_db;
USE earthquakes_db;

CREATE TABLE IF NOT EXISTS earthquakes (
    id VARCHAR(50) PRIMARY KEY,
    time DATETIME,
    updated DATETIME,
    latitude DOUBLE,
    longitude DOUBLE,
    depth_km DOUBLE,
    mag DOUBLE,
    magType VARCHAR(10),
    place TEXT,
    status VARCHAR(20),
    tsunami TINYINT,
    sig INT,
    net VARCHAR(10),
    nst DOUBLE,
    dmin DOUBLE,
    rms DOUBLE,
    gap DOUBLE,
    magError DOUBLE,
    depthError DOUBLE,
    magNst DOUBLE,
    locationSource VARCHAR(20),
    magSource VARCHAR(20),
    types TEXT,
    ids TEXT,
    sources TEXT,
    type VARCHAR(20),
    country VARCHAR(100),
    year INT,
    month INT,
    day INT,
    day_of_week VARCHAR(20),
    hour INT,
    depth_category VARCHAR(20),
    strength_flag VARCHAR(20)
);

CREATE INDEX idx_time ON earthquakes(time);
CREATE INDEX idx_country ON earthquakes(country);

CREATE INDEX idx_mag ON earthquakes(mag);
CREATE INDEX idx_depth ON earthquakes(depth_km);
