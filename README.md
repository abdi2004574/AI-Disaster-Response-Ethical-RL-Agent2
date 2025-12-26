# AI Disaster Response: Ethical RL Agent

A production-ready **"Ethical Digital Twin"** for disaster resource allocation. This project uses Reinforcement Learning (PPO), real-time logistics simulation, and AI Ethics reporting to ensure aid is distributed equitably, not just efficiently.

## 🚀 Quick Start (One-Click)

### Windows
Double-click `run_system.bat`.
## 🚀 Quick Start (Windows)
**The easiest way to run the system is the automated launcher:**

1.  Double-click `run_system.bat` in this folder.
2.  The dashboard will automatically open in your browser (`http://localhost:8501`).

*Note: The system checks for Python availability and installs dependencies automatically.*

## 🌟 New Features (Integrated)
*   **Ethical AI Agent**: Toggle between "Greedy" (Standard) and "Ethical" (Equity-Focused) modes.
*   **Live Training**: Train a new PPO Reinforcement Learning agent directly from the sidebar.
*   **Real-time Data Feeds**:
    *   **IoT Sensors**: Simulated water levels affect regional severity.
    *   **Social Sentiment**: Crowd panic logic based on disaster intensity.
*   **Reliability**: Includes a "Safe Mode" that keeps the dashboard running even if backend services fail.

## Manual Installation
If you prefer running manually:
```bash
pip install -r backend/requirements.txt
python -m streamlit run dashboard.py
```

---

## 🏗 System Architecture

### 1. **Core Simulation (The Brain)**
*   **Engine**: `backend/env.py` (Gymnasium)
*   **Logic**: Simulates 25 regions with dynamic severity, population, and vulnerability.
*   **Key Innovation**:
    *   **Equity Score (0-100)**: A real-time metric penalizing inequality.
    *   **Temporal Delays**: Logistics are not instant; convoys take time to travel.

### 2. **Operational Intelligence Layer (The Eyes & Hands)**
*   **Live Dashboard**: `dashboard.py` (Streamlit)
*   **Live Operations Center (LOC)**: Visualizes truck dispatches and API health.
*   **Database**: `disaster_response.db` (SQLite) tracks every fleet command.

### 3. **External Services (The Connection)**
*   **Weather**: `backend/services.py` connects to OpenWeatherMap.
*   **Traffic**: Calculates ETA using Google Routes API logic.
*   **Config**: `backend/config.py` manages secure API keys (Auto-fallback to Simulation Mode if keys missing).

---

## 🐳 Docker Deployment

To build a production container:

```bash
docker build -t disaster-agent .
docker run -p 8501:8501 disaster-agent
```

## 🔐 API Configuration (Optional)

To enable **Live Mode** with real-world data, set these environment variables before running:

```bash
export OPENWEATHER_API_KEY="your_key"
export GOOGLE_MAPS_API_KEY="your_key"
```
*(Without these, the system runs in high-fidelity simulation mode using Perlin noise and Haversine math.)*
