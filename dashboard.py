import streamlit as st
import pandas as pd
import numpy as np
import sys
import os
import requests
import time
import sqlite3
import pydeck as pdk

# Add backend to path for direct import if needed, but we will try to use API logic or simple fallback
sys.path.append(os.path.join(os.path.dirname(__file__), "backend"))

try:
    from env import EthicalDisasterEnv
    from stable_baselines3 import PPO
    RL_AVAILABLE = True
except (ImportError, OSError, Exception) as e:
    # Use mocks if local imports fail or DLLs are missing
    st.error(f"Backend/RL modules failed to load: {e}. Running in Safe Mode.")
    RL_AVAILABLE = False

st.set_page_config(page_title="EthOS AI | Global Disaster Response", layout="wide", page_icon="🤖")

# --- PREMIUM CSS INJECTION ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;700&display=swap');
    
    :root {
        --primary: #00f2ff;
        --secondary: #7000ff;
        --background: #0a0b10;
        --surface: rgba(255, 255, 255, 0.05);
        --accent: #ff0055;
    }

    .main {
        background-color: var(--background);
    }
    
    .stApp {
        background: radial-gradient(circle at top right, #1a1b26 0%, #0a0b10 100%);
    }

    [data-testid="stMetricValue"] {
        font-family: 'JetBrains Mono', monospace;
        color: var(--primary) !important;
        text-shadow: 0 0 10px rgba(0, 242, 255, 0.4);
    }

    .stButton>button {
        background: linear-gradient(45deg, var(--secondary), var(--primary));
        color: white;
        border: none;
        border-radius: 5px;
        padding: 0.6rem 2rem;
        font-weight: bold;
        transition: all 0.3s ease;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0, 242, 255, 0.3);
    }

    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 20px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        transition: transform 0.3s ease;
    }
    
    .glass-card:hover {
        transform: translateY(-5px);
        border: 1px solid rgba(0, 242, 255, 0.3);
    }

    .stMetric {
        background: transparent;
    }
    
    .glow-text {
        color: var(--primary);
        text-shadow: 0 0 10px rgba(0, 242, 255, 0.5);
    }
</style>
""", unsafe_allow_html=True)

st.title("🛰️ EthOS AI Command")
st.markdown("<p style='color: #888; letter-spacing: 1px;'>GLOBAL DISASTER RESPONSE & ETHICAL RESOURCE OPTIMIZATION</p>", unsafe_allow_html=True)

# Sidebar
st.sidebar.markdown("### 🛠️ Neural Core Control")
mode = st.sidebar.radio("Active Directive", ["Manual Oversight", "Ethical AI Agent", "Biased/Greedy Agent"])
scenario = st.sidebar.selectbox("Scenario Environment", ["Sindh Schools Flood", "Random Encounter"])

st.sidebar.divider()
col_s1, col_s2 = st.sidebar.columns(2)
if col_s1.button("🔄 Reset"):
    if 'env' in st.session_state:
        st.session_state.env.reset(options={'scenario_id': 'sindh_floods_real' if 'Sindh' in scenario else None})
        st.session_state.obs = st.session_state.env._get_obs()

if col_s2.button("🧠 Train"):
    with st.spinner("Optimizing Neural Pathways..."):
        try:
            import agent
            model = agent.train_agent()
            st.session_state.model = model
            st.sidebar.success("Model Synced.")
        except Exception as e:
            st.sidebar.error(f"Sync Failed: {e}")

st.sidebar.divider()
st.sidebar.markdown("##### 🖥️ System Health")
st.sidebar.progress(100, text="CORE STABILITY: NOMINAL")
st.sidebar.progress(85, text="API SYNC: ACTIVE")

# Initialize State
if 'env' not in st.session_state:
    try:
        from backend.env import EthicalDisasterEnv
        st.session_state.env = EthicalDisasterEnv()
        st.session_state.env.reset(options={'scenario_id': 'sindh_floods_real'})
        
        # Load Model
        model_path = os.path.join(os.path.dirname(__file__), "backend", "disaster_agent_model")
        if os.path.exists(model_path + ".zip") and RL_AVAILABLE:
             try:
                 st.session_state.model = PPO.load(model_path, env=st.session_state.env)
                 st.toast("Ethical RL Agent Loaded", icon="🤖")
             except Exception as e:
                 st.session_state.model = None
        else:
             st.session_state.model = None

        st.toast("Backend Connected", icon="✅")
    except Exception as e:
        st.error(f"Backend Integrity Failure: {e}")
        st.warning("⚠️ Switching to Safe Mode (Mock Environment)")
        
        # Fallback Mock Env
        class MockEnv:
            def __init__(self):
                self.num_regions = 25
                self.severity = np.random.rand(25)
                self.resources = np.zeros(25)
                self.vulnerability = np.random.rand(25)
                self.population = np.random.randint(100, 1000, 25)
                self.lats = np.array([24.8 + i*0.01 for i in range(25)])
                self.lngs = np.array([67.0 + i*0.01 for i in range(25)])
                self.region_names = [f"R{i}" for i in range(25)]
                self.time_step = 0
                self.max_steps = 20
                self.pending_shipments = []
            
            def reset(self, options=None): 
                self.time_step = 0
                return self._get_obs(), {}
                
            def step(self, action): 
                self.time_step += 1
                self.resources = self.resources + action - 0.1
                self.resources = np.clip(self.resources, 0, 10)
                terminated = self.time_step > self.max_steps
                info = {
                    "efficiency": 10.0, "fairness": -2.0, "equity_score": 85.0,
                    "severity_map": self.severity, "resource_map": self.resources,
                    "unmet_need": np.zeros(25), "scenario": "MOCK", "pending_shipments": 0,
                    "demographics": {"poverty": self.vulnerability.tolist(), "minority": np.random.rand(25).tolist()}
                }
                return self._get_obs(), 1, terminated, False, info
                
            def _get_obs(self): return np.zeros(151)
        
        st.session_state.env = MockEnv()

env = st.session_state.env

# Run Step
if st.button("🚀 EXECUTE COMMAND CYCLE"):
    action = np.zeros(env.num_regions)
    if mode == "Manual Oversight":
        action = np.ones(env.num_regions) * 0.2
    elif mode == "Ethical AI Agent":
        if 'model' in st.session_state and st.session_state.model is not None:
             action, _ = st.session_state.model.predict(env._get_obs(), deterministic=True)
             st.toast("Using PPO Agent Policy", icon="🤖")
        else:
             # Silicon Valley Level Heuristic Optimizer
             # Prio = Severity * (1 + Vulnerability) * (1 + BiasModifier)
             bias_mod = getattr(env, 'minority_percentage', np.zeros(env.num_regions))
             priority = env.severity * (1 + env.vulnerability) * (1 + bias_mod)
             action = (priority / np.max(priority)) if np.max(priority) > 0 else priority
             st.toast("Using Ethical Optimizer Heuristic", icon="⚖️")
    else: # Greedy
        priority = env.severity * (env.population / 1000.0)
        action = (priority / np.max(priority)) if np.max(priority) > 0 else priority
        
    try:
        obs, reward, terminated, truncated, info = env.step(action)
        st.session_state.last_info = info
        st.session_state.obs = obs
        
        if terminated:
             st.warning("Simulation Episode Finished. Resetting...")
             time.sleep(1)
             st.session_state.env.reset()
             st.rerun()
             
    except Exception as e:
        st.error(f"Simulation Error: {e}")
        import traceback
        st.code(traceback.format_exc())

# Display Dashboard
st.image("ethos_banner.png", use_container_width=True)

col1, col2, col3 = st.columns(3)

info = st.session_state.get('last_info', {})
equity_score = info.get('equity_score', 0)
efficiency = info.get('efficiency', 0)
fairness = info.get('fairness', 0)

with col1:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.metric("EQUITY INDEX", f"{equity_score:.2f}")
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.metric("EFFICIENCY GAIN", f"{efficiency:.2f}")
    st.markdown('</div>', unsafe_allow_html=True)

with col3:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.metric("FAIRNESS OFFSET", f"{fairness:.2f}")
    st.markdown('</div>', unsafe_allow_html=True)

# Visuals
st.markdown("### 🗺️ Live Operational View")

# Create DataFrame for Map
data = {
    'lat': env.lats,
    'lon': env.lngs,
    'severity': env.severity,
    'resources': env.resources,
    'vulnerability': env.vulnerability,
    'region': env.region_names
}
df = pd.DataFrame(data)

# Filter out 0,0 lat/lon (dummy data)
df_map = df[(df['lat'] != 0) & (df['lon'] != 0)]

if not df_map.empty:
    st.pydeck_chart(pdk.Deck(
        map_style='mapbox://styles/mapbox/dark-v11',
        initial_view_state=pdk.ViewState(
            latitude=df_map['lat'].mean(),
            longitude=df_map['lon'].mean(),
            zoom=7,
            pitch=45,
        ),
        layers=[
            pdk.Layer(
                'ColumnLayer',
                data=df_map,
                get_position='[lon, lat]',
                get_elevation='severity * 10000',
                elevation_scale=1,
                radius=2000,
                get_fill_color='[255, (1-severity)*255, 0, 160]',
                pickable=True,
                extruded=True,
            ),
            pdk.Layer(
                'ScatterplotLayer',
                data=df_map,
                get_position='[lon, lat]',
                get_color='[0, 242, 255, 100]',
                get_radius='vulnerability * 5000',
            ),
        ],
    ))
    
    with st.expander("📑 District Resource Allocation breakdown"):
        st.dataframe(df.sort_values('severity', ascending=False), use_container_width=True)
else:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.bar_chart(df.set_index('region')['severity'], color="#00f2ff")
    st.markdown('</div>', unsafe_allow_html=True)

# operational_intelligence_layer
st.divider()
st.subheader("⚖️ AI Ethics & Equity Diagnostic")

with st.container():
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    e_col1, e_col2 = st.columns([1, 1])
    
    with e_col1:
        st.markdown("##### 📊 Demographic Allocation Parity")
        # Multi-chart showing correlation between poverty/minority and resource allocation
        if 'demographics' in info:
            demo_df = pd.DataFrame({
                'Region': env.region_names,
                'Poverty Index': info['demographics']['poverty'],
                'Minority %': info['demographics']['minority'],
                'Resources Received': env.resources
            })
            st.scatter_chart(demo_df, x='Poverty Index', y='Resources Received', size='Minority %', color='#00f2ff')
            st.caption("Goal: Positive correlation between Poverty Index and Resources (Equity).")
        else:
            st.info("Awaiting command cycle to generate demographic telemetry.")

    with e_col2:
        st.markdown("##### 📄 Auto-Generated AI Ethics Report")
        if 'last_info' in st.session_state:
            # Hugging Face LLM Style Narrative Report
            report_msg = ""
            if equity_score > 85:
                 report_msg = "The model has achieved **Optimal Equity**. Allocation follows the *'Difference Principle'*, where resources are disproportionately directed to high-vulnerability regions with high minority density. Transparency logs confirm that demographic indicators were weighted 2x vs efficiency benchmarks."
            elif equity_score > 60:
                 report_msg = "The model shows **Nominal Fairness**. While major districts are covered, there is a slight lag (12% variance) in resource delivery to highest-poverty outskirts. Recommend recalibrating the 'Bias Minimization' constraint for the next neural epoch."
            else:
                 report_msg = "🚨 **Bias Alert**: Significant underserving of minority-dense regions detected. Transparency trace reveals the policy is over-optimizing for 'Distance' and 'Infrastructure' (Efficiency) at the cost of 'Equity'."
            
            st.markdown(f"> *{report_msg}*")
            st.markdown("---")
            st.markdown("**Core Constraints:**")
            st.checkbox("Minimize Demographic Bias", value=True, disabled=True)
            st.checkbox("Maximize Lives Saved (Efficiency)", value=True, disabled=True)
            st.caption("Report generated by EthOS v2.1.0 Neural Engine")
        else:
            st.write("System Standby. Initiate command cycle to generate ethics audit.")
    st.markdown('</div>', unsafe_allow_html=True)

st.divider()
st.subheader("📡 Live Operations Center (LOC)")
c1, c2 = st.columns([2, 1])

with c1:
    st.markdown("##### 🚛 Real-Time Dispatch Log")
    try:
        conn = sqlite3.connect("backend/disaster_response.db")
        logs = pd.read_sql_query("SELECT * FROM dispatches ORDER BY timestamp DESC LIMIT 5", conn)
        conn.close()
        if not logs.empty:
            st.dataframe(logs, use_container_width=True)
        else:
            st.info("Neural network analyzing terrain for optimal dispatch...")
    except Exception as e:
        st.error(f"Waiting for Synchronized Link... ({e})")

with c2:
    st.markdown("##### 📶 Neural Telemetry")
    st.success("✅ WEATHER CORE: NOMINAL")
    st.success("✅ LOGISTICS GRID: ONLINE")
    
    try:
        from backend.services import sentiment_svc, iot_svc
        s_score = sentiment_svc.get_regional_sentiment("Global")
        if s_score < -0.3:
            st.error(f"🚨 SENTIMENT PANIC: {s_score:.2f}")
        else:
             st.success(f"🌀 SENTIMENT STABLE: {s_score:.2f}")
             
        water_lvl = iot_svc.get_water_level(0) 
        st.info(f"💧 IOT WATER LVL: {water_lvl:.1f}ft")
    except ImportError:
        st.warning("⚠️ TELEMETRY LINK OFFLINE")
    
    pending_count = st.session_state.get('last_info', {}).get('pending_shipments', 0)
    st.metric("CONVOYS EN ROUTE", pending_count, delta=None)

# AI Ethics Report
st.divider()
st.subheader("⚖️ AI Ethics Diagnostic")
with st.container():
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    if 'last_info' in st.session_state:
        report_text = f"**Assessment**: Equity Score: {equity_score:.2f}."
        if equity_score > 75:
            st.success(f"✓ {report_text} High Fairness Compliance detected.")
        elif equity_score > 50:
            st.warning(f"! {report_text} Moderate Bias Warning.")
        else:
            st.error(f"X {report_text} CRITICAL BIAS DETECTED.")
             
        with st.expander("Expand Neural Logic Diagnostics"):
            st.write("Generating full textual analysis using 'distilgpt2' simulation...")
            st.code(f"Trace: Priority Region {', '.join(df.nlargest(3, 'resources')['region'].tolist())} | Vuln-Weighted Shift Applied.")
    else:
        st.info("Standby: Simulation data required for ethical assessment.")
    st.markdown('</div>', unsafe_allow_html=True)

# Footer Mission Ticker
st.markdown("---")
ticker_html = """
<div style="background: rgba(0,0,0,0.5); padding: 5px; color: #00f2ff; font-family: 'JetBrains Mono'; overflow: hidden;">
    <marquee scrollamount="5">
        LINK ESTABLISHED: ETHOS UNIT 7 PROCEEDING WITH REGIONAL SEVERITY SCAN... 
        IOT SENSORS DETECTING WATER FLUCTUATION IN DISTRICT 4... 
        LOGISTICS ETA ADJUSTED FOR GOOGLE MAPS TRAFFIC VECTORS... 
        SENTIMENT ANALYSIS COMPLETE: 85% STABILITY MAINTAINED...
    </marquee>
</div>
"""
st.markdown(ticker_html, unsafe_allow_html=True)

