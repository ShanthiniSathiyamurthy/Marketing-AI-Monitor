import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import joblib
import os

# --- STEP 1: LOAD REAL-TIME DATASET (Online Retail) ---
DATA_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/00352/Online%20Retail.xlsx"

def load_and_process_data():
    print("--- Loading Marketing Data (Online Retail) ---")
    try:
        # Note: Requires 'openpyxl' installed
        df = pd.read_excel(DATA_URL)
    except Exception as e:
        print(f"URL load failed: {e}. Simulating data for pipeline continuity...")
        # Fallback simulation if UCI repo is down
        data = {
            'CustomerID': np.random.randint(10000, 20000, 1000),
            'InvoiceDate': pd.to_datetime('2023-01-01') + pd.to_timedelta(np.random.randint(0, 300, 1000), unit='d'),
            'Quantity': np.random.randint(1, 10, 1000),
            'UnitPrice': np.random.uniform(1, 100, 1000)
        }
        df = pd.DataFrame(data)

    # --- STEP 2: DATA CLEANING ---
    print("--- Cleaning Data ---")
    df = df.dropna(subset=['CustomerID'])
    df = df[(df['Quantity'] > 0) & (df['UnitPrice'] > 0)]
    df['TotalSales'] = df['Quantity'] * df['UnitPrice']
    
    # --- STEP 3: RFM FEATURE ENGINEERING ---
    print("--- Engineering RFM Features ---")
    snapshot_date = df['InvoiceDate'].max() + pd.Timedelta(days=1)
    
    rfm = df.groupby('CustomerID').agg({
        'InvoiceDate': lambda x: (snapshot_date - x.max()).days,
        'CustomerID': 'count',
        'TotalSales': 'sum'
    })
    
    rfm.columns = ['Recency', 'Frequency', 'Monetary']
    
    # Save cleaned RFM data
    rfm.to_csv("cleaned_marketing_data.csv")
    print("Cleaned RFM data saved to 'cleaned_marketing_data.csv'")
    return rfm

# --- STEP 4: MODEL TRAINING (Customer Segmentation) ---
def train_segmentation_model(rfm):
    print("--- Training AI Recommendation Model ---")
    scaler = StandardScaler()
    rfm_scaled = scaler.fit_transform(rfm)
    
    # Using KMeans for segmentation (AI Recommendations based on Cluster)
    model = KMeans(n_clusters=4, random_state=42, n_init=10)
    rfm['Cluster'] = model.fit_predict(rfm_scaled)
    
    # Save model and scaler
    joblib.dump(model, "marketing_model.pkl")
    joblib.dump(scaler, "marketing_scaler.pkl")
    print("Marketing Model and Scaler saved successfully.")

if __name__ == "__main__":
    rfm_data = load_and_process_data()
    train_segmentation_model(rfm_data)