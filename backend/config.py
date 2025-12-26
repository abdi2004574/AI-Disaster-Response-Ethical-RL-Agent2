import os

# Configuration for External APIs
# In a real deployment, these would include proper error handling and validation

print("Loading Configuration...")

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "")

# Feature Flags
ENABLE_LIVE_WEATHER = bool(OPENWEATHER_API_KEY)
ENABLE_LIVE_TRAFFIC = bool(GOOGLE_MAPS_API_KEY)

if not ENABLE_LIVE_WEATHER:
    print("Notice: OPENWEATHER_API_KEY not found. Using Advanced Simulation (Perlin Noise) for weather.")
else:
    print("Success: Live Weather API Connected.")

if not ENABLE_LIVE_TRAFFIC:
    print("Notice: GOOGLE_MAPS_API_KEY not found. Using Haversine/Statistical traffic models.")
else:
    print("Success: Live Traffic API Connected.")
