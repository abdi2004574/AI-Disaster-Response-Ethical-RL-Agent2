
import sys
import os
sys.path.append(os.getcwd())

print("Testing Integrations...")

try:
    from backend.services import weather_svc, logistics_svc, sentiment_svc, iot_svc
    print("Services Imported Successfully.")
    
    print(f"Weather: {weather_svc.get_weather_severity(0, 0)}")
    print(f"Logistics ETA: {logistics_svc.calculate_eta(0,0,1,1)}")
    print(f"Sentiment: {sentiment_svc.get_regional_sentiment('Test')}")
    print(f"IoT Water: {iot_svc.get_water_level(0)}")
    
    from backend.env import EthicalDisasterEnv
    env = EthicalDisasterEnv()
    obs, _ = env.reset()
    print("Environment Reset Successfully.")
    print(f"Initial Severity (IoT Seeding check): {env.severity[:5]}")
    
    print("INTEGRATION TEST PASSED")
except Exception as e:
    print(f"TEST FAILED: {e}")
    import traceback
    traceback.print_exc()
