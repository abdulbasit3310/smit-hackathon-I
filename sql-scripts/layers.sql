USE DATABASE SMART_CITY_AQI;
USE SCHEMA RAW;

CREATE TABLE IOT_READINGS (
    reading_id NUMBER AUTOINCREMENT PRIMARY KEY,
    sensor_id VARCHAR(30),
    city VARCHAR(100),
    zone_type VARCHAR(30),
    pm25 FLOAT,
    pm10 FLOAT,
    co2_ppm FLOAT,
    temperature_c FLOAT,
    humidity_pct FLOAT,
    wind_speed_kmh FLOAT,
    aqi_value FLOAT,
    severity VARCHAR(30),
    recorded_at TIMESTAMP_NTZ,
    ingested_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

select * from iot_readings

SELECT * FROM SMART_CITY_AQI.RAW.IOT_READINGS 
ORDER BY recorded_at DESC 
LIMIT 20;


CREATE TABLE RAW.OPENAQ_RAW (
    raw_id NUMBER AUTOINCREMENT PRIMARY KEY,
    location_id INTEGER,
    station_name VARCHAR(200),
    city VARCHAR(100),
    country_code VARCHAR(5),
    latitude FLOAT,
    longitude FLOAT,
    pollutant_type VARCHAR(20),
    pollutant_value FLOAT,
    unit VARCHAR(20),
    recorded_at TIMESTAMP_NTZ,
    ingested_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

select * from OPENAQ_RAW

USE DATABASE SMART_CITY_AQI;
CREATE SCHEMA IF NOT EXISTS CLEAN;
USE SCHEMA CLEAN;

CREATE TABLE AQI_CLEAN (
    clean_id NUMBER AUTOINCREMENT PRIMARY KEY,
    source VARCHAR(20),
    city VARCHAR(100),
    sensor_id VARCHAR(30),
    pm25 FLOAT,
    pm10 FLOAT,
    co2_ppm FLOAT,
    aqi_value FLOAT,
    aqi_category VARCHAR(40),
    health_risk VARCHAR(10),
    latitude FLOAT,
    longitude FLOAT,
    recorded_at TIMESTAMP_NTZ,
    processed_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

USE DATABASE SMART_CITY_AQI;
CREATE SCHEMA IF NOT EXISTS ANALYTICS;
USE SCHEMA ANALYTICS;

CREATE TABLE CITY_DAILY (
    daily_id NUMBER AUTOINCREMENT PRIMARY KEY,
    city VARCHAR(100),
    report_date DATE,
    avg_aqi FLOAT,
    max_aqi FLOAT,
    min_aqi FLOAT,
    avg_pm25 FLOAT,
    avg_co2 FLOAT,
    dominant_risk VARCHAR(10),
    reading_count NUMBER,
    created_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

INSERT INTO ANALYTICS.CITY_DAILY (city, report_date, avg_aqi, max_aqi, min_aqi, avg_pm25, avg_co2, dominant_risk, reading_count)
SELECT 
    city, 
    DATE(recorded_at) as report_date,
    AVG(aqi_value), 
    MAX(aqi_value), 
    MIN(aqi_value), 
    AVG(pm25), 
    AVG(co2_ppm),
    MODE(health_risk),
    COUNT(*)
FROM CLEAN.AQI_CLEAN
GROUP BY city, DATE(recorded_at);

