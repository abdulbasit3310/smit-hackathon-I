# 🏙️ Smart City Air Quality Monitoring Pipeline

An end-to-end Data Engineering pipeline designed to ingest, process, and visualize real-time air quality data from simulated IoT sensors and the OpenAQ global API. 

## 🚀 Problem Statement
As urbanization increases, cities face severe air pollution challenges. Decision-makers and citizens need real-time, accurate, and aggregated data to understand health risks. The goal of this project is to build a scalable data pipeline that ingests raw environmental data from multiple sources (IoT sensors and public APIs), cleans and transforms it, and serves it through an interactive dashboard to monitor Air Quality Index (AQI) and dominant health risks.

## ✨ Key Features
* **Real-Time IoT Simulation:** Generates mock environmental data (PM2.5, PM10, CO2, Humidity) mimicking physical city sensors.
* **External API Integration:** Fetches standardized global air quality reference data from the OpenAQ v3 API.
* **Multi-Layer Data Architecture:** Utilizes a Medallion Architecture (Bronze, Silver, Gold) in Snowflake for robust data governance.
* **Automated ETL Pipeline:** Cleanses raw data, handles missing values, standardizes timestamps, and maps pollution levels to specific health risks.
* **Interactive Command Center:** A Streamlit dashboard featuring KPI metric cards, time-series trends, and color-coded severity badges.

## 🛠️ Tech Stack
* **Language:** Python 3.x
* **Data Warehouse:** Snowflake
* **Libraries:** Pandas, Streamlit, Plotly, Requests, Python-dotenv, Matplotlib
* **External APIs:** OpenAQ API v3

---

## 🏗️ Project Workflow & Architecture

The project is structured into four main phases, following the Medallion Data Architecture:

### Phase 1: Data Ingestion (Bronze Layer - RAW)
* **IoT Simulator (`iot_simulator.py`):** Generates synthetic AQI readings and pushes them directly into the Snowflake `RAW.IOT_READINGS` table.
* **API Fetcher (`openaq_fetcher.py`):** Pulls live PM2.5 and PM10 pollutant data for major cities and loads it into the `RAW.OPENAQ_RAW` table.

### Phase 2: Data Transformation (Silver Layer - CLEAN)
* **ETL Pipeline (`etl_pipeline.py`):** Extracts data from the Bronze layer using Pandas. It drops nulls, filters out invalid negative values, standardizes the `RECORDED_AT` timestamps, and calculates a `HEALTH_RISK` category (Low, Medium, High, Critical) based on AQI severity. The combined, clean data is loaded into `CLEAN.AQI_CLEAN`.

### Phase 3: Data Aggregation (Gold Layer - ANALYTICS)
* **SQL Aggregation:** A scheduled SQL query summarizes the clean data by city and day, calculating the average, max, and min AQI, as well as the dominant health risk. This is stored in `ANALYTICS.CITY_DAILY`.

### Phase 4: Visualization (Dashboard)
* **Streamlit App (`dashboard.py`):** Connects to the Silver layer to visualize real-time trends over the last 6 hours, displays the current highest AQI city, and uses Plotly to map color-coded threat levels.

---

## ⚙️ Local Setup & Execution

### 1. Clone the Repository
```bash
git clone [https://github.com/YourUsername/smart-city-aqi-pipeline.git](https://github.com/YourUsername/smart-city-aqi-pipeline.git)
cd smart-city-aqi-pipeline
