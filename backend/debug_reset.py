import sys
import os
sys.path.append(os.path.dirname(__file__))

print("Testing Env Import...")
try:
    from env import EthicalDisasterEnv
    print("Env imported successfully.")
except ImportError as e:
    print(f"Env import failed: {e}")
    sys.exit(1)

print("Instantiating Env...")
try:
    env = EthicalDisasterEnv()
    print("Env instantiated.")
except Exception as e:
    print(f"Instantiation failed: {e}")
    sys.exit(1)

print("Calling reset with options...")
try:
    obs, info = env.reset(options={'scenario_id': 'sindh_floods_real'})
    print("Reset success!")
    print(f"Scenario Active: {env.active_scenario}")
except TypeError as te:
    print(f"TypeError during reset: {te}")
except Exception as e:
    print(f"Other error during reset: {e}")
    import traceback
    traceback.print_exc()
