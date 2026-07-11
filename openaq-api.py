import os
import time
import requests
from datetime import datetime
import snowflake.connector
from dotenv import load_dotenv

# loading variables from .env
load_dotenv()

# API Setup
API_KEY = os.environ.get("OPENAQ_API_KEY")
BASE_URL = "https://api.openaq.org/v3"
HEADERS = {"X-API-Key": API_KEY}

def get_snowflake_connection():
    try:
        return snowflake.connector.connect(
            user=os.environ.get("SNOWFLAKE_USER"),
            password=os.environ.get("SNOWFLAKE_PASSWORD"),
            account=os.environ.get("SNOWFLAKE_ACCOUNT"),
            warehouse="COMPUTE_WH",
            database="SMART_CITY_AQI",
            schema="RAW"
        )
    except Exception as e:
        print(f"Connection Error: {e}")
        return None

def fetch_openaq_data():
    conn = get_snowflake_connection()
    if not conn:
        return
    
    cursor = conn.cursor()
    print("OpenAQ Data Fetcher Starting...")

    try:
        # getting location of Pakistan
        print("searching for locations in Pakistan")
        loc_response = requests.get(f"{BASE_URL}/locations", headers=HEADERS, params={"country_id": "PK", "limit": 100})
        
        if loc_response.status_code != 200:
            print(f"Error fetching locations: {loc_response.text}")
            return
            
        locations = loc_response.json().get('results', [])
        print(f"Total {len(locations)} locations found.")
        
        # fetching sensors and latest measurements of every location
        for loc in locations:
            location_id = loc.get('id')
            station_name = loc.get('name')
            city = loc.get('locality')
            country_code = loc.get('country', {}).get('code', 'PK')
            lat = loc.get('coordinates', {}).get('latitude')
            lon = loc.get('coordinates', {}).get('longitude')
            
            print(f"Location ID {location_id} ({city}) latest data finding...")
            
            # hitting endpoint of latest data
            latest_url = f"{BASE_URL}/locations/{location_id}/latest"
            latest_resp = requests.get(latest_url, headers=HEADERS)
            
            time.sleep(1)
            
            if latest_resp.status_code == 200:
                sensors_data = latest_resp.json().get('results', [])
                
                # loop of every sensor parameter
                for sensor in sensors_data:
                    pollutant_type = sensor.get('parameter', {}).get('name')
                    unit = sensor.get('parameter', {}).get('units')
                    pollutant_value = sensor.get('value')
                    recorded_at_str = sensor.get('datetime', {}).get('utc')
                    
                    if pollutant_value is not None:
                        # correcting snowflake date time format
                        recorded_at = recorded_at_str.replace("Z", "") if recorded_at_str else None
                        
                        # inserting in snowflake
                        insert_query = """
                        INSERT INTO SMART_CITY_AQI.RAW.OPENAQ_RAW 
                        (location_id, station_name, city, country_code, latitude, longitude, pollutant_type, pollutant_value, unit, recorded_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """
                        row_data = (location_id, station_name, city, country_code, lat, lon, pollutant_type, pollutant_value, unit, recorded_at)
                        
                        cursor.execute(insert_query, row_data)
                        print(f"   -> Inserted {pollutant_type}: {pollutant_value} {unit}")
            else:
                print(f"API Error Location {location_id}: {latest_resp.text}")
                
        print("OpenAQ data successfully loaded in Snowflake")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    fetch_openaq_data()