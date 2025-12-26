import React, { useState, useEffect, useCallback } from 'react';
import {
  Activity,
  ShieldAlert,
  Heart,
  Users,
  RefreshCcw,
  Play,
  Pause,
  BarChart3,
  Scale,
  Zap,
  Brain,
  Layers,
  Map as MapIcon
} from 'lucide-react';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer
} from 'recharts';
import { MapContainer, TileLayer, Circle, Popup, useMap } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';

// --- Constants & Config ---
const API_URL = "http://localhost:8000";
const GRID_SIZE = 5;
const SF_CENTER = [37.7749, -122.4194];

// Generate coordinates for 5x5 grid over San Francisco
// Roughly 0.01 degrees separation
const generateGridCoords = () => {
  const coords = [];
  const startLat = 37.80;
  const startLng = -122.50;
  const step = 0.015;

  for (let i = 0; i < 25; i++) {
    const row = Math.floor(i / 5);
    const col = i % 5;
    coords.push([startLat - (row * step), startLng + (col * step)]);
  }
  return coords;
};

const REGION_COORDS = generateGridCoords();

function App() {
  const [simState, setSimState] = useState(null);
  const [stats, setStats] = useState([]);
  const [isRunning, setIsRunning] = useState(false);
  const [agentType, setAgentType] = useState('ethical');
  const [logs, setLogs] = useState([]);
  const [rlStatus, setRlStatus] = useState("Checking...");
  const [viewMode, setViewMode] = useState('map'); // 'map' or 'grid'

  const addLog = (msg) => {
    setLogs(prev => [`[${new Date().toLocaleTimeString()}] ${msg}`, ...prev].slice(0, 5));
  };

  // --- API Interactions ---
  const initSimulation = async () => {
    try {
      const res = await fetch(`${API_URL}/init`);
      if (!res.ok) throw new Error("Backend connection failed");
      const data = await res.json();
      setSimState({
        vulnerability: data.vulnerability,
        population: data.population,
        regionNames: data.region_names,
        lats: data.lats, // New
        lngs: data.lngs, // New
        severity: data.state.severity,
        resources: data.state.resources,
        timeStep: data.state.time_step
      });
      setRlStatus(data.rl_status);
      setStats([]);
      addLog(`Connected to Backend. RL Status: ${data.rl_status}`);
    } catch (err) {
      addLog(`Error: ${err.message}. Is backend running?`);
    }
  };

  const trainAgent = async () => {
    try {
      addLog("Initiating training sequence...");
      const res = await fetch(`${API_URL}/train`, { method: 'POST' });
      const data = await res.json();
      addLog(data.message);
    } catch (err) {
      addLog("Training request failed.");
    }
  };

  // Helper to re-center map when coordinates change
  function MapRecenter({ coords }) {
    const map = useMap();
    useEffect(() => {
      if (coords && coords[0] !== 0) {
        map.setView(coords, 8);
      }
    }, [coords, map]);
    return null;
  }

  // Helper to get region center
  const getRegionCenter = (i) => {
    if (simState && simState.lats && simState.lats[i] !== 0) {
      return [simState.lats[i], simState.lngs[i]];
    }
    return REGION_COORDS[i] || [0, 0];
  };

  const stepSimulation = useCallback(async () => {
    if (!simState) return;

    try {
      const res = await fetch(`${API_URL}/step?type=${agentType}`, { method: 'POST' });
      const data = await res.json();

      setSimState(prev => ({
        ...prev,
        severity: data.state.severity,
        resources: data.state.resources,
        timeStep: data.state.time_step
      }));

      if (data.info) {
        setStats(prev => [...prev, {
          time: data.state.time_step,
          efficiency: (data.info.efficiency * 10 + 100),
          fairness: (data.info.fairness * 10 + 100),
        }]);
      }

      if (data.terminated) {
        setIsRunning(false);
        addLog("Simulation Episode Complete.");
      }

      if (data.used_model === false && agentType === 'ethical' && logs.length < 2) {
        // Warn only once/occasionally handled by log limit
        // addLog("Warning: Using Heuristic fallback (Model not ready)");
      }

    } catch (err) {
      console.error(err);
      setIsRunning(false);
      addLog("Step execution failed.");
    }
  }, [agentType, simState, logs]);

  // --- Effects ---
  useEffect(() => {
    initSimulation();
  }, []);

  useEffect(() => {
    let interval;
    if (isRunning) {
      interval = setInterval(stepSimulation, 800);
    }
    return () => clearInterval(interval);
  }, [isRunning, stepSimulation]);

  // --- Render Helpers ---

  const getSeverityColor = (val) => {
    // Green to Red gradient
    const r = Math.floor(255 * val);
    const g = Math.floor(255 * (1 - val));
    return `rgb(${r}, ${g}, 50)`;
  };

  if (!simState) return <div className="loading-screen">Connecting to AI Neural Core...</div>;

  const currentFairness = stats.length > 0 ? stats[stats.length - 1].fairness : 100;
  const currentSurvival = stats.length > 0 ? stats[stats.length - 1].efficiency : 100;

  return (
    <div className="container">
      <header>
        <div className="brand">
          <Brain color="var(--primary)" size={40} />
          <div>
            <h1>EthOS Disaster Agent</h1>
            <p>Integrated RL-PPO Neural Network System</p>
          </div>
        </div>

        <div className="agent-selector glass-card">
          <div className="status-indicator">
            <span className={`status-dot ${rlStatus === 'Active' ? 'online' : 'offline'}`}></span>
            Core: {rlStatus}
          </div>

          <button
            className={`selector-btn ${agentType === 'ethical' ? 'active' : ''}`}
            onClick={() => setAgentType('ethical')}
          >
            <ShieldAlert size={18} /> <span>Ethical Agent</span>
          </button>
          <button
            className={`selector-btn ${agentType === 'greedy' ? 'active' : ''}`}
            style={{ '--accent-glow': 'var(--danger)' }}
            onClick={() => setAgentType('greedy')}
          >
            <Zap size={18} /> <span>Biased Heuristic</span>
          </button>
        </div>
      </header>

      <main>
        <section className="map-section glass-card">
          <div className="section-header">
            <h2>Live Operational View</h2>
            <div className="controls">
              <button
                className={`ctrl-btn ${viewMode === 'map' ? 'active' : ''}`}
                onClick={() => setViewMode(viewMode === 'map' ? 'grid' : 'map')}
                title="Toggle View"
              >
                {viewMode === 'map' ? <Layers size={18} /> : <MapIcon size={18} />}
              </button>
              <div className="divider-v"></div>
              <button className="ctrl-btn" onClick={trainAgent} title="Retrain Model">
                <Brain size={18} /> Train
              </button>
              <button className="ctrl-btn main" onClick={() => setIsRunning(!isRunning)}>
                {isRunning ? <Pause /> : <Play />} {isRunning ? 'HALT' : 'ACTIVATE'}
              </button>
              <button className="ctrl-btn" onClick={initSimulation}><RefreshCcw /></button>
            </div>
          </div>

          <div className="viz-container">
            {viewMode === 'map' ? (
              <MapContainer center={[37.76, -122.44]} zoom={6} scrollWheelZoom={false} style={{ height: '100%', width: '100%', borderRadius: '12px' }}>
                <MapRecenter coords={simState.lats && simState.lats[0] !== 0 ? [simState.lats[0], simState.lngs[0]] : null} />
                <TileLayer
                  attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                  url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                />
                {simState.severity.map((sev, i) => (
                  <Circle
                    key={i}
                    center={getRegionCenter(i)}
                    pathOptions={{
                      fillColor: getSeverityColor(sev),
                      color: simState.resources[i] > 1 ? '#22c55e' : 'transparent',
                      weight: 3,
                      fillOpacity: 0.6
                    }}
                    radius={400 * (1 + simState.population[i] / 1000)}
                  >
                    <Popup>
                      <div className="popup-stats">
                        <strong>{simState.regionNames ? simState.regionNames[i] : `Region ${i}`}</strong><br />
                        Severity: {(sev * 100).toFixed(0)}%<br />
                        Vuln Index: {simState.vulnerability[i].toFixed(2)}<br />
                        Pop: {simState.population[i]}
                      </div>
                    </Popup>
                  </Circle>
                ))}
              </MapContainer>
            ) : (
              <div className="grid-display">
                {simState.severity.map((sev, i) => (
                  <div key={i} className="grid-cell" style={{
                    backgroundColor: `rgba(${Math.floor(255 * sev)}, ${Math.floor(255 * (1 - sev))}, 50, 0.3)`,
                    border: simState.resources[i] > 1 ? '2px solid var(--success)' : '1px solid rgba(255,255,255,0.1)'
                  }}>
                    <div className="cell-info">
                      <span>S: {(sev * 100).toFixed()}%</span>
                      <span className="vuln-tag">V: {simState.vulnerability[i].toFixed(1)}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="log-console">
            {logs.map((log, i) => <div key={i} className="log-entry">{`> ${log}`}</div>)}
          </div>
        </section>

        <section className="stats-section">
          <div className="metric-card glass-card">
            <div className="metric-icon"><Scale color="var(--primary)" /></div>
            <div className="metric-data">
              <label>Ethical Alignment</label>
              <div className="value">{currentFairness.toFixed(1)}</div>
              <div className="trend">Target: 95.0+</div>
            </div>
          </div>

          <div className="metric-card glass-card">
            <div className="metric-icon" style={{ background: 'rgba(239, 68, 68, 0.2)' }}><Activity color="var(--danger)" /></div>
            <div className="metric-data">
              <label>Rescue Efficiency</label>
              <div className="value">{currentSurvival.toFixed(1)}</div>
              <div className="trend">Lives Saved Metric</div>
            </div>
          </div>

          <div className="chart-card glass-card">
            <h3>Real-time Performance Metrics</h3>
            <div className="chart-container">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={stats}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                  <YAxis domain={[80, 150]} hide />
                  <Tooltip contentStyle={{ background: '#1e293b', border: 'none' }} />
                  <Line type="monotone" dataKey="fairness" stroke="var(--primary)" strokeWidth={3} dot={false} isAnimationActive={false} />
                  <Line type="monotone" dataKey="efficiency" stroke="var(--accent)" strokeWidth={3} dot={false} isAnimationActive={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;
