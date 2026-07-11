import os
import warnings
import pandas as pd
import snowflake.connector
from dotenv import load_dotenv

# Suppress the harmless Pandas SQLAlchemy warning
warnings.filterwarnings('ignore', category=UserWarning)

load_dotenv()

def get_snowflake_connection():
    return snowflake.connector.connect(
        user=os.environ.get("SNOWFLAKE_USER"),
        password=os.environ.get("SNOWFLAKE_PASSWORD"),
        account=os.environ.get("SNOWFLAKE_ACCOUNT"),
        warehouse="COMPUTE_WH",
        database="SMART_CITY_AQI"
    )

def categorize_health_risk(category):
    if category in ["GOOD", "MODERATE"]:
        return "LOW"
    elif category == "UNHEALTHY FOR SENSITIVE":
        return "MEDIUM"
    elif category in ["UNHEALTHY", "VERY UNHEALTHY"]:
        return "HIGH"
    elif category == "HAZARDOUS":
        return "CRITICAL"
    return "UNKNOWN"

def run_etl():
    print("Starting ETL Pipeline...")
    conn = get_snowflake_connection()
    
    print("Extracting RAW data...")
    query_iot = "SELECT * FROM RAW.IOT_READINGS"
    query_openaq = "SELECT * FROM RAW.OPENAQ_RAW"
    
    df_iot = pd.read_sql(query_iot, conn)
    df_openaq = pd.read_sql(query_openaq, conn)
    
    print("Cleaning IoT Data...")
    df_iot = df_iot.dropna(subset=['PM25', 'AQI_VALUE'])
    df_iot = df_iot[
        (df_iot['PM25'] >= 0) & (df_iot['PM25'] <= 500) &
        (df_iot['CO2_PPM'] >= 400) & (df_iot['CO2_PPM'] <= 2000) &
        (df_iot['HUMIDITY_PCT'] >= 0) & (df_iot['HUMIDITY_PCT'] <= 100)
    ]
    df_iot = df_iot.drop_duplicates(subset=['SENSOR_ID', 'RECORDED_AT'])
    
    df_iot['SOURCE'] = 'iot_simulator'
    df_iot['AQI_CATEGORY'] = df_iot['SEVERITY']
    df_iot['HEALTH_RISK'] = df_iot['AQI_CATEGORY'].apply(categorize_health_risk)
    
    df_iot_clean = df_iot[['SOURCE', 'CITY', 'SENSOR_ID', 'PM25', 'PM10', 'CO2_PPM', 'AQI_VALUE', 'AQI_CATEGORY', 'HEALTH_RISK', 'RECORDED_AT']]
    df_iot_clean['LATITUDE'] = None
    df_iot_clean['LONGITUDE'] = None
    
    print("Cleaning OpenAQ Data...")
    df_openaq = df_openaq[
        (df_openaq['POLLUTANT_TYPE'].isin(['pm25', 'pm10'])) & 
        (df_openaq['POLLUTANT_VALUE'] > 0)
    ]
    
    df_openaq['SOURCE'] = 'openaq_v3'
    df_openaq_clean = df_openaq.rename(columns={
        'CITY': 'CITY',
        'LATITUDE': 'LATITUDE',
        'LONGITUDE': 'LONGITUDE',
        'RECORDED_AT': 'RECORDED_AT'
    })
    
    df_openaq_clean['PM25'] = df_openaq_clean.apply(lambda x: x['POLLUTANT_VALUE'] if x['POLLUTANT_TYPE'] == 'pm25' else None, axis=1)
    df_openaq_clean['PM10'] = df_openaq_clean.apply(lambda x: x['POLLUTANT_VALUE'] if x['POLLUTANT_TYPE'] == 'pm10' else None, axis=1)
    
    df_openaq_clean['SENSOR_ID'] = None
    df_openaq_clean['CO2_PPM'] = None
    df_openaq_clean['AQI_VALUE'] = None
    df_openaq_clean['AQI_CATEGORY'] = None
    df_openaq_clean['HEALTH_RISK'] = None
    
    print("Combining datasets...")
    final_df = pd.concat([df_iot_clean, df_openaq_clean], ignore_index=True)
    
    final_df['RECORDED_AT'] = pd.to_datetime(final_df['RECORDED_AT']).dt.strftime('%Y-%m-%d %H:%M:%S')
    final_df = final_df.where(pd.notnull(final_df), None)
    
    # ==========================================
    # NEW FIX: ENFORCING COLUMN ORDER
    # ==========================================
    ordered_columns = [
        'SOURCE', 'CITY', 'SENSOR_ID', 'PM25', 'PM10', 'CO2_PPM', 
        'AQI_VALUE', 'AQI_CATEGORY', 'HEALTH_RISK', 'LATITUDE', 'LONGITUDE', 'RECORDED_AT'
    ]
    final_df = final_df[ordered_columns]
    # ==========================================
    
    print("Inserting into Snowflake CLEAN layer...")
    cursor = conn.cursor()
    cursor.execute("USE SCHEMA CLEAN")
    
    insert_query = """
    INSERT INTO AQI_CLEAN 
    (source, city, sensor_id, pm25, pm10, co2_ppm, aqi_value, aqi_category, health_risk, latitude, longitude, recorded_at) 
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    
    records = [tuple(x) for x in final_df.to_numpy()]
    cursor.executemany(insert_query, records)
    
    print(f"Successfully loaded {len(records)} clean records into the Silver table!")
    
    cursor.close()
    conn.close()

if __name__ == "__main__":
    run_etl()