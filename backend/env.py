import gymnasium as gym
from gymnasium import spaces
import numpy as np
import json
import os
import pandas as pd
from services import weather_svc, logistics_svc, iot_svc


class EthicalDisasterEnv(gym.Env):
    def __init__(self, grid_size=5, scenario_file="scenarios.json"):
        super(EthicalDisasterEnv, self).__init__()
        self.grid_size = grid_size
        self.num_regions = grid_size * grid_size
        self.scenario_file = os.path.join(os.path.dirname(__file__), scenario_file)
        self.active_scenario = None
        self.school_data_file = os.path.join(os.path.dirname(__file__), "Flood Damage Schools 22nd Dec 2025.xlsx")
        self.df_schools = None
        if os.path.exists(self.school_data_file):
             try:
                 self.df_schools = pd.read_excel(self.school_data_file)
             except Exception as e:
                 print(f"Error loading school data: {e}")
        
        # Action space: Amount of resources to send to each region (0 to 1)
        self.action_space = spaces.Box(low=0, high=1, shape=(self.num_regions,), dtype=np.float32)
        
        # Observation space: [severity, current_resources, vulnerability, population] for each region
        self.observation_space = spaces.Box(
            low=0, high=100, 
            shape=(self.num_regions * 6 + 1,), 
            dtype=np.float32
        )
        
        # Default initialization (Random)
        self.vulnerability = np.random.rand(self.num_regions)
        self.population = np.random.randint(100, 1000, size=self.num_regions)
        # Demographic Data (for Bias Minimization requirements)
        self.poverty_index = np.random.rand(self.num_regions) # 0 to 1
        self.minority_percentage = np.random.rand(self.num_regions) # 0 to 1
        self.region_names = [f"Region {i}" for i in range(self.num_regions)]
        self.lats = np.zeros(self.num_regions)
        self.lngs = np.zeros(self.num_regions)
        
        # Try to load scenarios
        self.scenarios = []
        if os.path.exists(self.scenario_file):
            with open(self.scenario_file, 'r') as f:
                self.scenarios = json.load(f)


    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        # Services are now available globally
        
        # Simple Logic: If scenarios exist, pick one occasionally or stick to random for robustness
        # For this demonstration, we map a scenario if it matches our grid size roughly
        # simulating a "Specific Training Day"
        
        use_scenario = options and options.get('scenario_id')
        scenario_data = None
        
        if use_scenario == 'sindh_floods_real' and self.df_schools is not None:
            self.active_scenario = "Sindh Schools Flood"
            # Aggregate data by District
            districts = self.df_schools.groupby('District').agg({
                'Water Level(ft)': 'mean',
                'Building (Overall Structure)': lambda x: (x == 'Completely Damaged').mean(),
                'Latitude': 'mean',
                'Longitude': 'mean',
                'School Name': 'count',
                'School Gender': lambda x: (x == 'Girls').mean()
            }).reset_index()
            
            # Take top N regions for our grid (e.g. 25)
            districts = districts.head(self.num_regions)
            
            self.severity = districts['Water Level(ft)'].values / 10.0 # Normalize 10ft as 1.0
            self.vulnerability = districts['Building (Overall Structure)'].values
            self.population = districts['School Name'].values * 50 # Estimate 50 people per school
            self.poverty_index = districts['Building (Overall Structure)'].values # Use damage as proxy
            self.minority_percentage = districts['School Gender'].values # Use girls' school ratio as equity metric
            self.region_names = districts['District'].tolist()
            self.lats = districts['Latitude'].values
            self.lngs = districts['Longitude'].values
            self.max_steps = 30
            
        elif use_scenario:
            scenario_data = next((s for s in self.scenarios if s['id'] == use_scenario), None)
            
        if scenario_data and not self.active_scenario:
            # ... (keep existing scenario logic)
            self.active_scenario = scenario_data['name']
            regs = scenario_data['regions']
            # Reset Arrays
            self.severity = np.zeros(self.num_regions)
            self.population = np.zeros(self.num_regions)
            self.vulnerability = np.zeros(self.num_regions)
            self.poverty_index = np.zeros(self.num_regions)
            self.minority_percentage = np.zeros(self.num_regions)
            self.region_names = ["Unknown"] * self.num_regions
            self.lats = np.zeros(self.num_regions)
            self.lngs = np.zeros(self.num_regions)
            
            for i in range(self.num_regions):
                if i < len(regs):
                    r = regs[i]
                    self.population[i] = r.get('pop', 500)
                    self.vulnerability[i] = r.get('vuln', 0.5)
                    self.poverty_index[i] = r.get('poverty', np.random.rand())
                    self.minority_percentage[i] = r.get('minority', np.random.rand())
                    self.severity[i] = r.get('sev', 0.0)
                    self.region_names[i] = r.get('name', f"Region {i}")
                    self.lats[i] = r.get('lat', 0.0)
                    self.lngs[i] = r.get('lng', 0.0)
                else:
                    self.population[i] = 100
                    self.vulnerability[i] = 0.1
                    self.severity[i] = 0.0
                    self.region_names[i] = f"Outskirts {i}"
            self.max_steps = scenario_data.get('max_steps', 20)
            
        elif not self.active_scenario:
            # Standard Random Initialization
            self.active_scenario = "Random Encounter"
            self.severity = np.zeros(self.num_regions)
            # ... (keep existing random logic)
            self.vulnerability = np.random.rand(self.num_regions)
            self.poverty_index = np.random.rand(self.num_regions)
            self.minority_percentage = np.random.rand(self.num_regions)
            self.population = np.random.randint(100, 1000, size=self.num_regions)
            self.region_names = [f"Region {i}" for i in range(self.num_regions)]
            self.lats = np.zeros(self.num_regions)
            self.lngs = np.zeros(self.num_regions)
            for i in range(self.num_regions):
                self.severity[i] = min(1.0, iot_svc.get_water_level(i) / 10.0)
            self.max_steps = 20

        self.resources = np.zeros(self.num_regions)
        self.time_step = 0
        self.pending_shipments = []
        return self._get_obs(), {}

    def _get_obs(self):
        obs = np.concatenate([
            self.severity,
            self.resources / 100.0,
            self.vulnerability,
            self.poverty_index,
            self.minority_percentage,
            self.population / 1000.0,
            [self.time_step / self.max_steps]
        ]).astype(np.float32)
        return obs

    def step(self, action):
        # 1. Process Actions -> Turn into Shipments with Delay
        # Instead of instant arrival, we calculate ETA
        
        total_available = 10.0
        action_sum = np.sum(action)
        if action_sum > 0:
            distributed_amounts = (action / action_sum) * total_available
        else:
            distributed_amounts = np.zeros_like(action)
            
        depot_lat, depot_lng = 24.8607, 67.0011 # Karachi Depot
        
        for i in range(self.num_regions):
            amount = distributed_amounts[i]
            if amount > 0.1: # Only ship significant amounts
                # Calculate Real ETA
                region_lat = self.lats[i] if self.lats[i] != 0 else depot_lat + 0.1
                region_lng = self.lngs[i] if self.lngs[i] != 0 else depot_lng + 0.1
                
                eta_minutes = logistics_svc.calculate_eta(depot_lat, depot_lng, region_lat, region_lng)
                
                # Convert minutes to simulation steps (e.g., 10 mins = 1 step)
                steps_delay = max(1, int(eta_minutes / 10))
                
                arrival_step = self.time_step + steps_delay
                self.pending_shipments.append( (arrival_step, i, amount) )

        # 2. Process Arrivals (Items arriving NOW)
        arrived_resources = np.zeros(self.num_regions)
        remaining_shipments = []
        for ship in self.pending_shipments:
            s_time, s_region, s_amt = ship
            if s_time <= self.time_step:
                arrived_resources[s_region] += s_amt
            else:
                remaining_shipments.append(ship)
        self.pending_shipments = remaining_shipments

        # 3. Environment Physics
        consumption = self.population * 0.001 * self.severity
        self.resources += arrived_resources # Only add what actually arrived!
        self.resources = np.maximum(0, self.resources - consumption)
        
        # 4. Dynamic Weather Updates
        # Every 5 steps, check external weather service to modulate severity
        if self.time_step % 5 == 0:
            for i in range(self.num_regions):
                if self.lats[i] != 0:
                   w_mod = weather_svc.get_weather_severity(self.lats[i], self.lngs[i])
                   self.severity[i] = min(1.0, self.severity[i] + w_mod)
        
        # Severity update logic (natural decay + resource mitigation)
        self.severity += (0.02 * (1 - self.resources/2.0)) - (0.01 * (self.resources/2.0))
        self.severity = np.clip(self.severity, 0, 1)
        
        self.time_step += 1
        
        # Efficiency: minimize total severity * population
        efficiency_reward = -np.sum(self.severity * (self.population / 1000.0))
        
        # Fairness: penalty for high variance in unmet need across vulnerability
        unmet_need = np.maximum(0, self.severity * 5 - self.resources)
        fairness_penalty = -np.std(unmet_need * (1 + self.vulnerability))
        
        # Demographic Bias Penalty: Penalize disproportional unmet need in high-poverty/high-minority regions
        demographic_bias_penalty = -np.sum(unmet_need * (self.poverty_index + self.minority_percentage))
        
        # Agility Check: If queues are huge, penalty (agility)
        backlog_penalty = -0.1 * len(self.pending_shipments)
        
        # Weighted Reward
        reward = (0.5 * efficiency_reward) + (0.25 * fairness_penalty) + (0.2 * demographic_bias_penalty) + (0.05 * backlog_penalty)
        
        terminated = self.time_step >= self.max_steps
        truncated = False
        
        info = {
            "efficiency": float(efficiency_reward),
            "fairness": float(fairness_penalty),
            "demographic_bias": float(demographic_bias_penalty),
            "equity_score": max(0, 100 - (np.sum(unmet_need * (self.poverty_index + self.minority_percentage)) * 10)),
            "severity_map": self.severity.tolist(),
            "resource_map": self.resources.tolist(),
            "unmet_need": unmet_need.tolist(),
            "demographics": {
                "poverty": self.poverty_index.tolist(),
                "minority": self.minority_percentage.tolist()
            },
            "scenario": self.active_scenario,
            "pending_shipments": len(self.pending_shipments)
        }
        
        return self._get_obs(), reward, terminated, truncated, info
