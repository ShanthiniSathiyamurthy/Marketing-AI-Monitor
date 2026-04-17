from flask import Flask, request, jsonify
import joblib
import pandas as pd
import numpy as np

app = Flask(__name__)

# Load Model and Scaler
try:
    model = joblib.load("marketing_model.pkl")
    scaler = joblib.load("marketing_scaler.pkl")
except:
    print("Error: Model files not found. Run marketing_pipeline.py first.")

def get_recommendation(cluster):
    recs = {
        0: "VIP: Offer Early Access to New Collections.",
        1: "Loyal: Send a 15% Discount code to increase frequency.",
        2: "At Risk: Send 'We Miss You' email with a heavy discount.",
        3: "New/Low Value: Send Welcome Series and popular products."
    }
    return recs.get(cluster, "General: Send Weekly Newsletter.")

@app.route('/')
def home():
    return {
        "status": "online",
        "project": "Marketing AI Analytics API",
        "endpoints": {"recommend": "/recommend (POST)"}
    }

@app.route('/recommend', methods=['POST'])
def recommend():
    try:
        data = request.json
        # Input: Recency, Frequency, Monetary
        input_data = np.array([[data['Recency'], data['Frequency'], data['Monetary']]])
        input_scaled = scaler.transform(input_data)
        
        cluster = model.predict(input_scaled)[0]
        recommendation = get_recommendation(cluster)

        return jsonify({
            "customer_segment": int(cluster),
            "ai_recommendation": recommendation,
            "status": "success"
        })
    except Exception as e:
        return jsonify({"error": str(e), "status": "failed"}), 400

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)