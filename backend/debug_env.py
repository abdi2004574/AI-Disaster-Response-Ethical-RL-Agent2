import sys
import os
sys.path.append(os.path.dirname(__file__))
from env import EthicalDisasterEnv

print("Initializing Env...")
env = EthicalDisasterEnv()
print("Env Initialized.")
print("Resetting with scenario...")
try:
    env.reset(options={'scenario_id': 'sindh_floods_real'})
    print("Reset Success!")
    print("Region Names:", env.region_names[:5])
    print("Lats:", env.lats[:5])
except Exception as e:
    print(f"Reset Failed: {e}")
    import traceback
    traceback.print_exc()
