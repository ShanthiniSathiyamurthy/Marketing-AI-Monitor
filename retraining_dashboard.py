import pandas as pd
import joblib
import os
import time
from flask import Flask, render_template_string
import subprocess

app = Flask(__name__)

# Paths
MODEL_PATH = "marketing_model.pkl"
DATA_PATH = "cleaned_marketing_data.csv"
PIPELINE_SCRIPT = "marketing_pipeline.py"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Marketing AI Monitor</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body { background-color: #fcfcfc; padding: 50px; }
        .dashboard-card { border-radius: 20px; border: none; box-shadow: 0 8px 16px rgba(0,0,0,0.05); }
        .gradient-header { background: linear-gradient(135deg, #6610f2, #6f42c1); color: white; padding: 25px; border-radius: 20px 20px 0 0; }
    </style>
</head>
<body>
    <div class="container">
        <div class="row justify-content-center">
            <div class="col-md-10">
                <div class="card dashboard-card">
                    <div class="gradient-header text-center">
                        <h2>📈 Marketing Live Analytics & AI</h2>
                    </div>
                    <div class="card-body p-5">
                        <div class="row text-center mb-4">
                            <div class="col-4">
                                <h6 class="text-muted">Total Customers</h6>
                                <h3>{{ row_count }}</h3>
                            </div>
                            <div class="col-4">
                                <h6 class="text-muted">Model Status</h6>
                                <h3 class="text-success">Active</h3>
                            </div>
                            <div class="col-4">
                                <h6 class="text-muted">Last Sync</h6>
                                <h3>{{ last_trained }}</h3>
                            </div>
                        </div>

                        <div class="alert alert-secondary">
                            <strong>AI Strategy:</strong> RFM Clustering is currently segmenting customers into 4 behavioral groups for personalized targeting.
                        </div>

                        <div class="text-center mt-4">
                            <a href="/retrain" class="btn btn-dark btn-lg">Sync Real-time Data & Retrain</a>
                        </div>

                        {% if message %}
                        <div class="alert alert-primary mt-4">
                            {{ message }}
                        </div>
                        {% endif %}
                    </div>
                </div>
            </div>
        </div>
    </div>
</body>
</html>
"""

def get_stats():
    stats = {
        "last_trained": time.ctime(os.path.getmtime(MODEL_PATH)) if os.path.exists(MODEL_PATH) else "Never",
        "row_count": 0,
        "message": None
    }
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH)
        stats["row_count"] = len(df)
    return stats

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE, **get_stats())

@app.route('/retrain')
def retrain():
    try:
        process = subprocess.run(["python", PIPELINE_SCRIPT], capture_output=True, text=True)
        msg = "Success: Real-time marketing data synced and segments updated!" if process.returncode == 0 else f"Error: {process.stderr}"
    except Exception as e:
        msg = f"Exception: {str(e)}"
    
    stats = get_stats()
    stats["message"] = msg
    return render_template_string(HTML_TEMPLATE, **stats)

if __name__ == "__main__":
    app.run(port=5001, debug=True)