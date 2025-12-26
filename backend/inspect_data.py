import pandas as pd
import json
import numpy as np

file_path = "Flood Damage Schools 22nd Dec 2025.xlsx"

try:
    df = pd.read_excel(file_path)
    print("Columns found:", df.columns.tolist())
    print("First 5 rows:")
    print(df.head().to_string())
    
    # Check for likely columns
    # We look for something like 'School Name', 'Enrollment', 'District', 'Damage'
    
except Exception as e:
    print(f"Error reading file: {e}")
