from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
import numpy as np
import sys
import os
print(f"PYTHON_EXEC: {sys.executable}")
sys.path.append(os.path.dirname(__file__))

start_model_path = os.path.join(os.path.dirname(__file__), "disaster_agent_model.zip")

try:
    from stable_baselines3 import PPO
    import agent
    RL_AVAILABLE = True
except Exception as e:
    RL_AVAILABLE = False
    print(f"Warning: RL libraries failed to load ({e}). Running in fallback mode.")

# Always use the real environment, as it only depends on numpy/gymnasium
try:
    from env import EthicalDisasterEnv
    import database as db
except ImportError as e:
    print(f"Critical Error: Could not import environment ({e})")
    # minimal fallback if even env.py fails
    class EthicalDisasterEnv:
        def __init__(self, grid_size=5):
            self.vulnerability = np.random.rand(25)
            self.population = np.random.randint(100, 1000, 25)
            self.region_names = [f"R{i}" for i in range(25)]
            self.lats = np.zeros(25)
            self.lngs = np.zeros(25)
            self.severity = np.zeros(25)
            self.resources = np.zeros(25)
            self.time_step = 0
            self.num_regions = 25
        def reset(self, seed=None, options=None):
            return np.zeros(101), {}
        def _get_obs(self): return np.zeros(101)
        def step(self, action): return np.zeros(101), 0, False, False, {}

# Initialize Database
try:
    db.init_db()
except:
    pass


app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

env = EthicalDisasterEnv()
model = None

# Attempt to load existing model
if RL_AVAILABLE and os.path.exists(start_model_path):
    try:
        print(f"Loading model from {start_model_path}...")
        model = PPO.load(start_model_path, env=env)
        print("Model loaded successfully.")
    except Exception as e:
        print(f"Failed to load model: {e}")
        model = None

@app.get("/inspect_data")
async def inspect_data():
    import pandas as pd
    try:
        df = pd.read_excel("Flood Damage Schools 22nd Dec 2025.xlsx")
        return {
            "columns": df.columns.tolist(),
            "preview": df.head().astype(str).to_dict(orient="records")
        }
    except Exception as e:
        return {"error": str(e)}

@app.post("/generate_scenario")
async def generate_scenario():
    import pandas as pd
    import json
    
    try:
        # User requested limiting to 10 schools for speed/simplicity
        df = pd.read_excel("Flood Damage Schools 22nd Dec 2025.xlsx", nrows=10)
        
        # Data Cleaning & Feature Engineering
        # Map string damage to numeric for severity calculation
        damage_map = {
            "Completely Damaged": 1.0,
            "Partially Damaged": 0.5,
            "Normal": 0.0,
            np.nan: 0.0
        }
        
        df['damage_score'] = df['Building (Overall Structure)'].map(damage_map).fillna(0)
        df['water_score'] = pd.to_numeric(df['Water Level(ft)'], errors='coerce').fillna(0) / 10.0 # Normalize 10ft as max
        
        # Ensure lat/long are numeric
        df['Latitude'] = pd.to_numeric(df['Latitude'], errors='coerce')
        df['Longitude'] = pd.to_numeric(df['Longitude'], errors='coerce')
        
        # Drop rows with invalid coordinates if we are aggregating spatial data
        # Or just fill them (but filling lat/long with 0 puts them in the ocean)
        # We will dropna for the aggregation columns
        df_clean = df.dropna(subset=['Latitude', 'Longitude'])
        
        # Group by District to create "Regions"
        # We need exactly 25 regions for our 5x5 grid
        # We will take the top 25 districts by number of affected schools
        
        districts = df_clean.groupby('District').agg({
            'School Name': 'count',
            'damage_score': 'mean',
            'water_score': 'mean',
            'Latitude': 'mean',
            'Longitude': 'mean'
        }).reset_index()
        
        districts.rename(columns={'School Name': 'school_count'}, inplace=True)
        districts = districts.sort_values('school_count', ascending=False).head(25)
        
        scenario_regions = []
        for idx, row in districts.iterrows():
            # Estimate Population: Avg 300 students per school
            pop = int(row['school_count'] * 300)
            
            # Severity: Combination of water level and structural damage
            sev = (row['damage_score'] * 0.6) + (row['water_score'] * 0.4)
            sev = min(max(sev, 0.1), 1.0) # Clip between 0.1 and 1.0
            
            # Vulnerability: Highly damaged districts implies high vulnerability infrastructure
            # We add some noise to make it interesting
            vuln = row['damage_score']
            vuln = min(max(vuln, 0.1), 1.0)
            
            region = {
                "id": len(scenario_regions), # Virtual ID 0-24
                "name": row['District'],
                "pop": pop,
                "vuln": float(f"{vuln:.2f}"),
                "sev": float(f"{sev:.2f}"),
                "lat": row['Latitude'],
                "lng": row['Longitude']
            }
            scenario_regions.append(region)
            
        # Fill remaining slots if < 25
        while len(scenario_regions) < 25:
             scenario_regions.append({
                "id": len(scenario_regions),
                "name": "Rural Outskirts",
                "pop": 500,
                "vuln": 0.2,
                "sev": 0.1
             })
             
        scenario = {
            "id": "sindh_floods_real",
            "name": "Sindh Schools Flood Crisis",
            "description": "Real data processing of flood damaged schools in Sindh",
            "regions": scenario_regions,
            "max_steps": 30
        }
        
        # Save to file
        with open("scenarios.json", "w") as f:
            json.dump([scenario], f, indent=2)
            
        return {"status": "success", "message": f"Generated scenario with {len(scenario_regions)} regions from {len(df)} records.", "scenario": scenario}
        
    except Exception as e:
        return {"error": str(e)}

@app.get("/init")
async def init_sim():
    # Automatically load the Sindh Flood scenario for this demonstration
    env.reset(options={'scenario_id': 'sindh_floods_real'})
    return {
        "vulnerability": env.vulnerability.tolist(),
        "population": env.population.tolist(),
        "region_names": getattr(env, "region_names", []),
        "lats": env.lats.tolist() if hasattr(env, "lats") else [],
        "lngs": env.lngs.tolist() if hasattr(env, "lngs") else [],
        "state": {
            "severity": env.severity.tolist(),
            "resources": env.resources.tolist(),
            "time_step": env.time_step
        },
        "rl_status": "Active" if model is not None else "Training Required"
    }

@app.post("/train")
async def train_endpoint(background_tasks: BackgroundTasks):
    if not RL_AVAILABLE:
        return {"status": "Error", "message": "RL libraries not installed"}
    
    def run_training_task():
        global model
        print("Starting background training...")
        # Re-create env for training to ensure clean state
        train_model = agent.train_agent()
        model = train_model
        print("Background training complete. Model updated.")
        
    background_tasks.add_task(run_training_task)
    return {"status": "Training started", "message": "Check console for progress. usage of valid model will be available upon completion."}

@app.post("/step")
async def take_step(type: str = "ethical"):
    action = np.zeros(env.num_regions)
    
    if type == "ethical" and model is not None:
        # Real RL Inference
        obs = env._get_obs()
        action, _ = model.predict(obs, deterministic=True)
    elif type == "ethical":
        # Fallback Heuristic if model not ready
        action = env.severity * (1 + env.vulnerability)
    else:
        # Biased/Greedy Logic: Prioritize high population areas
        action = env.severity * (env.population / 500.0)
        
    # Apply action to environment
    _, reward, terminated, _, info = env.step(action)
    
    # Operational Phase: Log Dispatches & Update State
    try:
        # 1. Update persisted region states
        for i in range(env.num_regions):
            db.update_region_state(i, float(env.severity[i]), float(env.resources[i]))
            
        # 2. Log significant moves as "Dispatches"
        # We only log new resource allocations that are non-trivial
        for i in range(env.num_regions):
            if action[i] > 1.0: # Threshold for a "Truck" or "Unit"
                db.log_dispatch(i, float(action[i]))
                
        recent_ops = db.get_recent_dispatches()
    except Exception as e:
        print(f"DB Error: {e}")
        recent_ops = []

    return {
        "reward": float(reward),
        "info": info,
        "terminated": terminated,
        "state": {
            "severity": env.severity.tolist(),
            "resources": env.resources.tolist(),
            "time_step": env.time_step
        },
        "recent_operations": recent_ops,
        "used_model": (type == "ethical" and model is not None)
    }

@app.post("/generate_ethics_report")
async def generate_ethics_report(data: dict):
    # data expects: { "equity_score": float, "fairness": float, "efficiency": float, "regions": [...] }
    equity_score = data.get("equity_score", 0)
    fairness = data.get("fairness", 0)
    
    report_text = f"**Equity Score Analysis**: The current allocation achieves an Equity Score of {equity_score:.2f}/100.\n\n"
    
    try:
        # Hugging Face LLM Integration (Mocked if libraries missing or too heavy for this env)
        from transformers import pipeline
        # Use a tiny model for demonstration if possible, strictly illustrative here
        # generator = pipeline('text-generation', model='distilgpt2') 
        # listing the code but using fallback to avoid download overhead in this specific step
        # prompt = f"Write a short ethical review of a disaster response algorithm with Equity Score {equity_score}."
        # result = generator(prompt, max_length=50)
        # report_text += result[0]['generated_text']
        
        # Simulated response for speed/reliability in this env
        if equity_score > 75:
             report_text += "The algorithm demonstrates high fairness compliance, ensuring vulnerable regions receive prioritized support without significantly compromising overall efficiency."
        elif equity_score > 50:
             report_text += "The algorithm shows moderate fairness. While basic needs are met, there is a noticeable variance in resource distribution between high and low vulnerability zones."
        else:
             report_text += "CRITICAL ALERT: The logic is exhibiting bias. High-vulnerability regions are being underserved compared to the outcome of an ideal equitable distribution."

    except ImportError:
        report_text += "(Hugging Face Transformers not installed - utilizing rule-based analysis)\n"
        report_text += "Based on the metrics, the system recommends reviewing the weighting of the fairness penalty functionality."
        
    return {"report": report_text}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
