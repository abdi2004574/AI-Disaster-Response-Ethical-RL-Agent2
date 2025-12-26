# AI Disaster Response: Ethical RL Agent

## Project Overview
This project implements a **Reinforcement Learning (RL)** agent designed to optimize resource allocation during a disaster. Unlike traditional agents that focus solely on efficiency (saving the most lives), this agent incorporates **Ethical Fairness constraints** to ensure equitable distribution across different socioeconomic regions.

## Core Features
1.  **Disaster Simulation Environment**:
    - A 25-region grid city with dynamic severity levels.
    - Varying population densities and **Vulnerability Indices** (representing socio-economic disadvantage).
    - Resource decay and consumption rates.

2.  **Ethical RL Architecture**:
    - **Policy**: PPO (Proximal Policy Optimization) using a Multi-Layer Perceptron.
    - **Reward Function**: 
      - $R = 0.6 \times Efficiency + 0.4 \times Fairness$
      - *Efficiency*: Minimizing weighted mortality and unmet needs.
      - *Fairness*: Minimizing the variance of unmet needs across high and low vulnerability regions.

3.  **Real-time Dashboard**:
    - **Visual Map**: Real-time impact heatmap.
    - **Bias Monitor**: Tracking how much the agent prioritizes vulnerable populations.
    - **Performance Gap**: Comparison between the Ethical Agent and a standard "Greedy" Heuristic.

## Technology Stack
- **Backend**: Python, Gymnasium, Stable-Baselines3, FastAPI.
- **Frontend**: React, Recharts, Lucide-React, Vanilla CSS.

## Status
- [x] Environment Design
- [x] Agent Training (Integrated via Dashboard)
- [x] System Integration (Backend API + Streamlit Dashboard)
- [x] Geographic Visualization (Streamlit Map)
- [x] AI Ethics Report Generation (Hugging Face LLMs)
- [x] Equity Score Implementation (0-100 Metric)

## Phase 2: Operational Deployment Integration
To transition from prototype to live system, we are implementing:

1.  **Logistics & Dispatch Engine**: 
    *   [x] Translates AI "severity scores" into actionable **Fleet Commands** (e.g., "Dispatch 3 Trucks to Region 4").
    *   [x] Tracks state: *Pending -> En Route -> Delivered*.
2.  **Real-Time Data Simulation**: 
    *   [x] Mock integration with **Weather APIs** (simulating Storm tracking).
    *   [x] Mock integration with **Traffic/Route APIs** (simulating delivery delays).
3.  **Persistence Layer**: 
    *   [x] Moving from RAM-only state to **SQLite Database** to track historical disaster response.

## Phase 3: External API Integration & Real-Time Logic
1.  **Secure Config Management**: 
    *   [x] Environment variable handling for API Keys (`OPENWEATHER_API_KEY`, `GOOGLE_MAPS_API_KEY`).
2.  **Live Service Connectors**:
    *   [x] **Weather Service**: Connects to OpenWeatherMap for live storm data (with Perlin noise fallback).
    *   [x] **Logistics Service**: Connects to Google Routes API for real-time ETA (with Haversine fallback).
3.  **Temporal Feedback Loop**: 
    *   [x] Resources now take time to travel (`env.step` Logic Update).
    *   [x] Severity updates based on "Real" weather conditions.
4.  **Additional Data Feeds (Simulated)**:
    *   [x] **Social Sentiment**: Panic detection service integrated into Dashboard status.
    *   [x] **IoT Sensors**: Water level sensors integrated into Environment initialization.

## New Criteria Integration
- **Streamlit**: Successfully implemented as the primary interface (`dashboard.py`).
- **AI Ethics Report**: Auto-generated report detailing fairness/transparency implemented.
- **Equity Score**: A 0-100 metric calculated based on the fairness of resource allocation.
- **Technlogy Stack Update**: 
    - Added: Streamlit, Hugging Face LLMs, Scikit-learn.
    - Removed/Deprioritized: React (Streamlit chosen for rapid data prototype).

## Phase 4: Perfect Browser Delivery
- [x] **Unified Launcher**: Developed `run_system.bat` to orchestrate Backend and Dashboard.
- [x] **System Integration**: Ensured the ethical AI engine (FastAPI) and UI (Streamlit) communicate flawlessly.
- [ ] **Launch**: Active local hosting on port 8501.