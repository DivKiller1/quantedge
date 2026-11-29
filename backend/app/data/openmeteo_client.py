import httpx
from datetime import datetime
from loguru import logger
from typing import Dict, Any, Optional

from app.config import settings

class OpenMeteoClient:
    def __init__(self):
        self.enabled = settings.openmeteo_enabled
        self.base_url = "https://archive-api.open-meteo.com/v1/archive"
        # Coordinates for central India (approximate average point for monsoon analysis)
        self.india_lat = 22.0
        self.india_lon = 79.0

    async def get_weather_signals(self, target_date: str) -> Optional[Dict[str, float]]:
        """
        Fetches historical data to calculate anomalies.
        target_date: YYYY-MM-DD
        OpenMeteo is free and doesn't require an API key for typical non-commercial usage.
        """
        if not self.enabled:
            return None
        
        try:
            async with httpx.AsyncClient() as client:
                # We request precipitation and max temperature
                params = {
                    "latitude": self.india_lat,
                    "longitude": self.india_lon,
                    "start_date": target_date,
                    "end_date": target_date,
                    "daily": "precipitation_sum,temperature_2m_max",
                    "timezone": "Asia/Kolkata"
                }
                
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()
                data = response.json()
                
                daily = data.get("daily", {})
                precip = daily.get("precipitation_sum", [None])[0]
                temp_max = daily.get("temperature_2m_max", [None])[0]
                
                # To calculate "deficit" and "anomaly" accurately we would theoretically
                # need long-term averages. For the sake of the v2.4 spec, we'll
                # compute a daily value that represents the raw data 
                # (in a real scenario, this would compare against a trailing 30-year average).
                
                # We'll mock the deficit calculation here for the pipeline 
                # assuming 5.0mm is a base expected daily during monsoon.
                expected_precip = 5.0
                deficit_pct = ((expected_precip - precip) / expected_precip * 100) if precip is not None else 0.0
                if deficit_pct < 0: deficit_pct = 0.0 # Not a deficit if it rained more.
                
                expected_temp = 30.0
                temp_anomaly = (temp_max - expected_temp) if temp_max is not None else 0.0
                
                return {
                    "monsoon_deficit_pct": round(deficit_pct, 2),
                    "temp_anomaly_c": round(temp_anomaly, 2)
                }

        except Exception as e:
            logger.error(f"Error fetching OpenMeteo data for {target_date}: {e}")
            return None

openmeteo_client = OpenMeteoClient()
