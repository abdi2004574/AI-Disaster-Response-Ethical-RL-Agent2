import requests
import math
import random
import numpy as np
from config import OPENWEATHER_API_KEY, GOOGLE_MAPS_API_KEY, ENABLE_LIVE_WEATHER, ENABLE_LIVE_TRAFFIC

class WeatherService:
    def __init__(self, use_live=ENABLE_LIVE_WEATHER):
        self.use_live = use_live
        self.api_key = OPENWEATHER_API_KEY
        self.base_url = "https://api.openweathermap.org/data/2.5/weather"
        
    def get_weather_severity(self, lat, lng):
        """
        Returns a severity modifier (0.0 to 1.0) based on weather conditions.
        """
        if self.use_live and self.api_key:
            try:
                # Actual API Call
                params = {
                    "lat": lat,
                    "lon": lng,
                    "appid": self.api_key,
                }
                response = requests.get(self.base_url, params=params, timeout=2)
                if response.status_code == 200:
                    data = response.json()
                    # Mappings: Rain/Thunderstorm increases severity
                    weather_id = data['weather'][0]['id']
                    if 200 <= weather_id < 600: # Rain/Storm
                        return 0.8 # High Severity boost
                    elif 800 == weather_id: # Clear
                        return 0.0
                    else:
                        return 0.2
            except Exception as e:
                print(f"Weather API Error: {e}")
                
        # Fallback: Perlin-ish Noise Simulation
        # Periodic variation based on location to simulate storm fronts moving
        import time
        t = time.time() / 1000.0
        val = math.sin(lat * 0.1 + t) * math.cos(lng * 0.1 + t)
        return (val + 1) / 2.0 * 0.5 # Normalize 0.0-0.5

class LogisticsService:
    def __init__(self, use_live=ENABLE_LIVE_TRAFFIC):
        self.use_live = use_live
        self.api_key = GOOGLE_MAPS_API_KEY
        self.base_url = "https://routes.googleapis.com/directions/v2:computeRoutes"
        
    def calculate_eta(self, origin_lat, origin_lng, dest_lat, dest_lng):
        """
        Returns ETA in minutes.
        """
        if self.use_live and self.api_key:
            try:
                # Simplified Google Routes API Logic (Mocked request structure)
                # In real prod this needs proper JSON body for Routes API v2
                headers = {
                    "Content-Type": "application/json",
                    "X-Goog-Api-Key": self.api_key,
                    "X-Goog-FieldMask": "routes.duration"
                }
                body = {
                    "origin": {"location": {"latLng": {"latitude": origin_lat, "longitude": origin_lng}}},
                    "destination": {"location": {"latLng": {"latitude": dest_lat, "longitude": dest_lng}}},
                    "travelMode": "DRIVE"
                }
                response = requests.post(self.base_url, json=body, headers=headers, timeout=2)
                if response.status_code == 200:
                    data = response.json()
                    duration_str = data['routes'][0]['duration'] # "1800s"
                    seconds = int(duration_str.replace('s',''))
                    return seconds / 60.0
            except Exception as e:
                print(f"Traffic API Error: {e}")
        
        # Fallback: Haversine + Stochastic Traffic
        R = 6371  # Earth radius in km
        dlat = math.radians(dest_lat - origin_lat)
        dlon = math.radians(dest_lng - origin_lng)
        a = (math.sin(dlat / 2) * math.sin(dlat / 2) +
             math.cos(math.radians(origin_lat)) * math.cos(math.radians(dest_lat)) *
             math.sin(dlon / 2) * math.sin(dlon / 2))
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        dist_km = R * c
        
        avg_speed_kmh = 40.0 # Slow due to disaster
        traffic_factor = random.uniform(1.0, 2.5) # Random delay
        
        hours = dist_km / avg_speed_kmh
        minutes = hours * 60 * traffic_factor
        return max(5, int(minutes)) # Minimum 5 mins

        return max(5, int(minutes)) # Minimum 5 mins

class SentimentService:
    def __init__(self):
        # In a real scenario, this would connect to Twitter/X API v2
        pass
        
    def get_regional_sentiment(self, region_name):
        """
        Returns a sentiment score from -1.0 (Panic/Angry) to 1.0 (Calm/Positive).
        """
        # Simulated Sentiment Analysis
        # 1. Base Sentiment is generally negative during disaster (-0.5)
        # 2. Fluctuates randomly
        import time
        base = -0.5
        noise = random.uniform(-0.3, 0.3)
        return max(-1.0, min(1.0, base + noise))

class IoTSensorService:
    def __init__(self):
        pass
        
    def get_water_level(self, region_id):
        """
        Returns water level in feet (simulated).
        """
        # Simulate sensor readings based on a "Random Walk" or just noise
        # This would normally connect to a SCADA system or IoT Hub
        return max(0.0, random.gauss(5.0, 2.0))

# Singleton Instances
weather_svc = WeatherService()
logistics_svc = LogisticsService()
sentiment_svc = SentimentService()
iot_svc = IoTSensorService()
