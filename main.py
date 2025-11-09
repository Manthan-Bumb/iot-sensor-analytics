from fastapi import FastAPI, Query, Response
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from typing import Optional

app = FastAPI()

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the sensor CSV data
SENSOR_DATA_CSV = "sensor_data.csv"
df = pd.read_csv(SENSOR_DATA_CSV)

def filter_data(location, sensor, start_date, end_date):
    data = df.copy()
    if location:
        data = data[data['location'] == location]
    if sensor:
        data = data[data['sensor'] == sensor]
    if start_date:
        data = data[data['timestamp'] >= start_date]
    if end_date:
        data = data[data['timestamp'] <= end_date]
    return data

# Simple manual in-memory cache dictionary
cache = {}

@app.get("/stats")
def get_stats(
    response: Response,
    location: Optional[str] = Query(None),
    sensor: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None)
):
    # Create cache key from parameters
    cache_key = (location, sensor, start_date, end_date)
    if cache_key in cache:
        response.headers['X-Cache'] = "HIT"
        return cache[cache_key]
    
    # Filter data based on query
    filtered = filter_data(location, sensor, start_date, end_date)
    
    stats_obj = {
        "stats": {
            "count": int(filtered['value'].count()),
            "avg": float(filtered['value'].mean()) if not filtered.empty else None,
            "min": float(filtered['value'].min()) if not filtered.empty else None,
            "max": float(filtered['value'].max()) if not filtered.empty else None
        }
    }
    
    cache[cache_key] = stats_obj
    response.headers['X-Cache'] = "MISS"
    return stats_obj
