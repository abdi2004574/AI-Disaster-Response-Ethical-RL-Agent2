import sqlite3
import datetime
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "disaster_response.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Regions Table: Live State
    c.execute('''CREATE TABLE IF NOT EXISTS regions (
        id INTEGER PRIMARY KEY,
        name TEXT,
        latitude REAL,
        longitude REAL,
        population INTEGER,
        vulnerability REAL,
        severity_score REAL,
        resources_available REAL,
        last_updated TIMESTAMP
    )''')
    
    # Dispatch Log: Operational Commands
    c.execute('''CREATE TABLE IF NOT EXISTS dispatches (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        region_id INTEGER,
        resource_type TEXT,
        quantity INTEGER,
        status TEXT, -- 'PENDING', 'EN_ROUTE', 'DELIVERED'
        eta_minutes INTEGER,
        timestamp TIMESTAMP,
        FOREIGN KEY(region_id) REFERENCES regions(id)
    )''')
    
    conn.commit()
    conn.close()
    print(f"Database initialized at {DB_PATH}")

def update_region_state(region_id, sev, res):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE regions SET severity_score = ?, resources_available = ?, last_updated = ? WHERE id = ?",
              (sev, res, datetime.datetime.now(), region_id))
    conn.commit()
    conn.close()

def log_dispatch(region_id, quantity):
    if quantity <= 0: return
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Mocking different resource types based on quantity size for realism
    r_type = "Medical Unit" if quantity > 5 else "Food Supply Truck"
    eta = int(quantity * 10) + 15 # Mock ETA calculation
    
    c.execute("INSERT INTO dispatches (region_id, resource_type, quantity, status, eta_minutes, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
              (region_id, r_type, int(quantity), 'EN_ROUTE', eta, datetime.datetime.now()))
    conn.commit()
    conn.close()

def get_recent_dispatches(limit=10):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM dispatches ORDER BY timestamp DESC LIMIT ?", (limit,))
    rows = [dict(row) for row in c.fetchall()]
    conn.close()
    return rows

if __name__ == "__main__":
    init_db()
