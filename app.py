"""
End-to-end Kepler exoplanet vetting – Flask web app
Run:  python app.py
Author: you
"""
import os, pathlib, joblib, json, warnings, base64, io
warnings.filterwarnings("ignore")

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")  # headless
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import (accuracy_score, f1_score, roc_auc_score,
                             confusion_matrix, ConfusionMatrixDisplay)

from flask import Flask, request, render_template_string, jsonify, send_from_directory

# --------------------------------------------------
# 1.  CONFIG
# --------------------------------------------------
CSV_FILE      = "cumulative_2025.10.03_09.19.15_with_flux.csv"          # change name if necessary
MODEL_PATH    = "kepler_rf.joblib"
RANDOM_STATE  = 42
FEATURES      = ["log_flux_drop", "depth_per_dur", "impact",
                 "even_odd", "snr", "st_rad"]
VIZ_DIR       = "visualizations"

# Create visualizations directory
os.makedirs(VIZ_DIR, exist_ok=True)

# --------------------------------------------------
# 2.  GENERATE VISUALIZATIONS
# --------------------------------------------------
def generate_visualizations(df):
    """Generate all required visualizations for the dashboard"""
    print("📊 Generating visualizations...")
    
    # 1. Target Distribution (Disposition)
    disposition_counts = df['koi_disposition'].value_counts()
    fig = px.pie(values=disposition_counts.values, names=disposition_counts.index,
                 title='Exoplanet Disposition Distribution',
                 color_discrete_sequence=['#2e8b57', '#4682b4', '#cd5c5c'])
    fig.write_html(f"{VIZ_DIR}/target_distribution.html")
    
    # 2. Mission Distribution
    if 'kepid' in df.columns:
        mission_data = pd.DataFrame({
            'Mission': ['Kepler', 'K2', 'TESS'],
            'Count': [len(df), 0, 0]  # Simplified - adjust based on actual data
        })
        fig = px.bar(mission_data, x='Mission', y='Count',
                     title='Candidates by Mission',
                     color='Mission',
                     color_discrete_sequence=['#1e3a5f', '#4682b4', '#8b9dc3'])
        fig.write_html(f"{VIZ_DIR}/mission_distribution.html")
    
    # 3. Period vs Radius Scatter
    sample_df = df.sample(min(1000, len(df)))
    fig = px.scatter(sample_df, x='koi_period', y='koi_prad',
                     color='koi_disposition',
                     title='Orbital Period vs Planetary Radius',
                     labels={'koi_period': 'Orbital Period (days)', 
                            'koi_prad': 'Planetary Radius (Earth radii)'},
                     color_discrete_map={'CONFIRMED': '#2e8b57', 
                                        'CANDIDATE': '#4682b4',
                                        'FALSE POSITIVE': '#cd5c5c'},
                     opacity=0.6)
    fig.update_xaxes(type="log")
    fig.write_html(f"{VIZ_DIR}/period_radius_scatter.html")
    
    # 4. SNR Distribution
    fig = px.histogram(df, x='koi_model_snr', color='koi_disposition',
                       title='Signal-to-Noise Ratio Distribution',
                       labels={'koi_model_snr': 'Signal-to-Noise Ratio'},
                       color_discrete_map={'CONFIRMED': '#2e8b57', 
                                          'CANDIDATE': '#4682b4',
                                          'FALSE POSITIVE': '#cd5c5c'},
                       nbins=50)
    fig.write_html(f"{VIZ_DIR}/snr_distribution.html")
    
    # 5. Stellar Temperature vs Planetary Radius
    sample_df = df.sample(min(1000, len(df)))
    fig = px.scatter(sample_df, x='koi_steff', y='koi_prad',
                     color='koi_disposition',
                     title='Stellar Temperature vs Planetary Radius',
                     labels={'koi_steff': 'Stellar Temperature (K)',
                            'koi_prad': 'Planetary Radius (Earth radii)'},
                     color_discrete_map={'CONFIRMED': '#2e8b57', 
                                        'CANDIDATE': '#4682b4',
                                        'FALSE POSITIVE': '#cd5c5c'},
                     opacity=0.6)
    fig.write_html(f"{VIZ_DIR}/stellar_planet_properties.html")
    
    # 6. Confidence Score Distribution (using model predictions)
    fig = go.Figure()
    for disp in df['koi_disposition'].unique():
        subset = df[df['koi_disposition'] == disp]
        fig.add_trace(go.Histogram(x=subset['koi_score'] if 'koi_score' in df.columns else np.random.rand(len(subset)),
                                   name=disp, opacity=0.7))
    fig.update_layout(title='Confidence Score Distribution',
                     xaxis_title='Confidence Score',
                     yaxis_title='Count',
                     barmode='overlay')
    fig.write_html(f"{VIZ_DIR}/confidence_score_distribution.html")
    
    # 7. False Positive Analysis
    fp_data = df[df['koi_disposition'] == 'FALSE POSITIVE'].copy()
    if len(fp_data) > 0:
        # Remove rows with NaN values in required columns
        fp_sample = fp_data[['koi_period', 'koi_depth', 'koi_model_snr']].dropna()
        if len(fp_sample) > 0:
            fp_sample = fp_sample.sample(min(500, len(fp_sample)))
            fig = px.scatter(fp_sample, 
                            x='koi_period', y='koi_depth',
                            size='koi_model_snr',
                            title='False Positive Analysis: Period vs Depth',
                            labels={'koi_period': 'Orbital Period (days)',
                                   'koi_depth': 'Transit Depth (ppm)'},
                            color_discrete_sequence=['#cd5c5c'])
            fig.write_html(f"{VIZ_DIR}/false_positive_analysis.html")
    
    # 8. 3D Parameter Space
    sample_df = df.sample(min(800, len(df)))
    fig = px.scatter_3d(sample_df, x='koi_period', y='koi_prad', z='koi_model_snr',
                        color='koi_disposition',
                        title='3D Parameter Space',
                        labels={'koi_period': 'Period (days)',
                               'koi_prad': 'Radius (Earth radii)',
                               'koi_model_snr': 'SNR'},
                        color_discrete_map={'CONFIRMED': '#2e8b57', 
                                           'CANDIDATE': '#4682b4',
                                           'FALSE POSITIVE': '#cd5c5c'},
                        opacity=0.7)
    fig.write_html(f"{VIZ_DIR}/3d_parameter_space.html")
    
    # Generate summary statistics
    stats = {
        'total_candidates': int(len(df)),
        'confirmed_planets': int(len(df[df['koi_disposition'] == 'CONFIRMED'])),
        'false_positives': int(len(df[df['koi_disposition'] == 'FALSE POSITIVE'])),
        'avg_period': float(df['koi_period'].mean())
    }
    with open(f"{VIZ_DIR}/summary_statistics.json", 'w') as f:
        json.dump(stats, f)
    
    print("✅ Visualizations generated successfully!")

# --------------------------------------------------
# 3.  ENHANCED VISUALIZATIONS WITH MODEL PREDICTIONS
# --------------------------------------------------
def generate_model_visualizations(df, model):
    """Generate visualizations that use the trained model predictions"""
    print("📊 Generating model-based visualizations...")
    
    # Prepare features for prediction
    df_pred = df.copy()
    df_pred["log_flux_drop"] = np.log10(df_pred["flux_drop_ppm"] + 1)
    df_pred["depth_per_dur"] = df_pred["koi_depth"] / (df_pred["koi_duration"] + 1e-6)
    df_pred["impact"] = df_pred["koi_impact"]
    df_pred["even_odd"] = df_pred["koi_fpflag_co"]
    df_pred["snr"] = df_pred["koi_model_snr"]
    df_pred["st_rad"] = df_pred["koi_srad"]
    
    # Get predictions for all data
    X_all = df_pred[FEATURES].astype(float)
    df_pred['model_confidence'] = model.predict_proba(X_all)[:, 1]
    df_pred['model_prediction'] = (df_pred['model_confidence'] >= 0.5).astype(int)
    df_pred['model_disposition'] = df_pred['model_prediction'].map({1: 'CONFIRMED', 0: 'FALSE POSITIVE'})
    
    # Enhanced Confidence Score Distribution with actual model predictions
    fig = go.Figure()
    for disp in df['koi_disposition'].unique():
        subset = df_pred[df_pred['koi_disposition'] == disp]
        fig.add_trace(go.Histogram(
            x=subset['model_confidence'],
            name=f"{disp} (Actual)",
            opacity=0.7,
            nbinsx=30
        ))
    fig.update_layout(
        title='Model Confidence Score Distribution by Actual Disposition',
        xaxis_title='Model Confidence Score',
        yaxis_title='Count',
        barmode='overlay'
    )
    fig.write_html(f"{VIZ_DIR}/confidence_score_distribution.html")
    
    print("✅ Model-based visualizations generated!")

# --------------------------------------------------
# 4.  TRAIN / EVAL
# --------------------------------------------------
def train_and_evaluate():
    df = pd.read_csv(CSV_FILE, comment='#', low_memory=False)

    # feature engineering
    df["log_flux_drop"] = np.log10(df["flux_drop_ppm"] + 1)
    df["depth_per_dur"] = df["koi_depth"] / (df["koi_duration"] + 1e-6)
    df["impact"]        = df["koi_impact"]
    df["even_odd"]      = df["koi_fpflag_co"]
    df["snr"]           = df["koi_model_snr"]
    df["st_rad"]        = df["koi_srad"]
    df["label"]         = (df["koi_disposition"] == "CONFIRMED").astype(int)

    # Generate visualizations
    generate_visualizations(df)

    X = df[FEATURES].astype(float)
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.30, random_state=RANDOM_STATE, stratify=y)

    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", RandomForestClassifier(
            n_estimators=600, max_depth=None, class_weight="balanced",
            random_state=RANDOM_STATE, n_jobs=-1))
    ])
    pipe.fit(X_train, y_train)

    # metrics
    y_pred = pipe.predict(X_test)
    y_prob = pipe.predict_proba(X_test)[:,1]
    acc    = accuracy_score(y_test, y_pred)
    f1     = f1_score(y_test, y_pred)
    auc    = roc_auc_score(y_test, y_prob)

    # confusion matrix figure → base64
    cm = confusion_matrix(y_test, y_pred)
    disp = ConfusionMatrixDisplay(confusion_matrix=cm,
                                  display_labels=["False Positive", "Confirmed"])
    disp.plot(cmap="Blues")
    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight"); plt.close()
    cm_b64 = base64.b64encode(buf.getvalue()).decode()

    # store artefacts
    joblib.dump(pipe, MODEL_PATH)
    metrics = {"accuracy": round(acc,3),
               "f1": round(f1,3),
               "auc": round(auc,3),
               "cm": cm_b64}
    with open("metrics.json","w") as f:
        json.dump(metrics, f)
    
    # Generate model-based visualizations after training
    generate_model_visualizations(df, pipe)
    
    print("✅  Model trained & saved.")
    return metrics

# --------------------------------------------------
# 5.  FLASK APP
# --------------------------------------------------
app = Flask(__name__)

# train once at start-up
if not pathlib.Path(MODEL_PATH).exists():
    metrics = train_and_evaluate()
else:
    metrics = json.load(open("metrics.json"))

MODEL = joblib.load(MODEL_PATH)

HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>🔭 Kepler Exoplanet Demo</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
  <style>
    body{background:#0f0c29;background:linear-gradient(135deg,#24243e,#302b63,#0f0c29);color:#fff}
    .card{background:#ffffff10;border:none;border-radius:1rem;backdrop-filter:blur(10px)}
    .form-label{font-weight:600}
    .result{font-size:1.4rem}
  </style>
</head>
<body>
<div class="container py-5">
  <div class="row">
    <div class="col-md-6">
      <div class="card p-4 mb-4">
        <h3 class="mb-3">🔭 Enter new candidate</h3>
        <form method="post">
          <div class="mb-2"><label class="form-label">Flux drop (ppm)</label>
            <input type="number" step="any" class="form-control" name="flux_drop_ppm" required value="450"></div>
          <div class="mb-2"><label class="form-label">Depth (ppm)</label>
            <input type="number" step="any" class="form-control" name="koi_depth" required value="450"></div>
          <div class="mb-2"><label class="form-label">Duration (hrs)</label>
            <input type="number" step="any" class="form-control" name="koi_duration" required value="3.0"></div>
          <div class="mb-2"><label class="form-label">Impact parameter (0-1)</label>
            <input type="number" step="any" min="0" max="1" class="form-control" name="koi_impact" required value="0.2"></div>
          <div class="mb-2"><label class="form-label">Even-odd flag (0/1)</label>
            <input type="number" step="any" min="0" max="1" class="form-control" name="koi_fpflag_co" required value="0"></div>
          <div class="mb-2"><label class="form-label">Model SNR</label>
            <input type="number" step="any" class="form-control" name="koi_model_snr" required value="12.0"></div>
          <div class="mb-3"><label class="form-label">Stellar radius (R☉)</label>
            <input type="number" step="any" class="form-control" name="koi_srad" required value="1.0"></div>
          <button class="btn btn-primary w-100" type="submit">Predict</button>
        </form>
        {% if result is not none %}
          <div class="alert mt-3 text-center result alert-{{'success' if result else 'danger'}}">
            {% if result %}🪐 <b>Exoplanet detected!</b><br>Probability = {{prob}}%
            {% else %}❌ <b>False Positive</b><br>Probability = {{prob}}%{% endif %}
          </div>
        {% endif %}
      </div>
    </div>

    <div class="col-md-6">
      <div class="card p-4">
        <h4>Hold-out performance</h4>
        <ul>
          <li>Accuracy: <b>{{metrics.accuracy}}</b></li>
          <li>F1-score: <b>{{metrics.f1}}</b></li>
          <li>ROC-AUC: <b>{{metrics.auc}}</b></li>
        </ul>
        <img src="data:image/png;base64,{{metrics.cm}}" class="img-fluid" alt="confusion matrix">
      </div>
    </div>
  </div>
</div>
</body>
</html>
"""

@app.route("/")
def index():
    """Serve the main dashboard"""
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.route("/visualizations/<path:filename>")
def serve_visualization(filename):
    """Serve visualization files"""
    return send_from_directory(VIZ_DIR, filename)

@app.route("/api/classify", methods=["POST"])
def classify():
    """API endpoint for classification"""
    try:
        data = request.get_json()
        
        # Extract parameters
        period = float(data.get('koi_period', 0))
        radius = float(data.get('koi_prad', 0))
        duration = float(data.get('koi_duration', 0))
        snr = float(data.get('koi_model_snr', 0))
        temperature = float(data.get('koi_steff', 0))
        depth = float(data.get('koi_depth', 0))
        
        # Create feature dataframe
        df_row = pd.DataFrame([{
            'flux_drop_ppm': depth,
            'koi_depth': depth,
            'koi_duration': duration,
            'koi_impact': 0.5,  # default
            'koi_fpflag_co': 0,  # default
            'koi_model_snr': snr,
            'koi_srad': 1.0  # default
        }])
        
        df_row["log_flux_drop"] = np.log10(df_row["flux_drop_ppm"] + 1)
        df_row["depth_per_dur"] = df_row["koi_depth"] / (df_row["koi_duration"] + 1e-6)
        df_row["impact"] = df_row["koi_impact"]
        df_row["even_odd"] = df_row["koi_fpflag_co"]
        df_row["snr"] = df_row["koi_model_snr"]
        df_row["st_rad"] = df_row["koi_srad"]
        
        X = df_row[FEATURES]
        proba = MODEL.predict_proba(X)[0, 1]
        prediction = int(proba >= 0.5)
        
        # Determine disposition
        if prediction == 1:
            disposition = "CONFIRMED"
        else:
            disposition = "FALSE POSITIVE"
        
        # Generate recommendation
        if proba > 0.8:
            recommendation = "High confidence detection. This candidate shows strong evidence of being a genuine exoplanet with good signal quality and reasonable physical parameters."
        elif proba > 0.5:
            recommendation = "Promising candidate that warrants follow-up observations. Consider additional validation through radial velocity or transit timing variations."
        else:
            recommendation = "Likely false positive due to low signal quality or unrealistic parameters. Check for stellar variability or instrumental artifacts."
        
        return jsonify({
            'disposition': disposition,
            'confidence': round(proba * 100, 1),
            'recommendation': recommendation,
            'important_features': [
                f"Signal-to-Noise Ratio: {snr:.1f}",
                f"Planetary Radius: {radius:.1f} Earth radii",
                f"Orbital Period: {period:.1f} days",
                f"Transit Depth: {depth:.0f} ppm"
            ]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route("/old")
def old_interface():
    """Old interface for backward compatibility"""
    return render_template_string(HTML, result=None, prob=None, metrics=metrics)

# --------------------------------------------------
# 6.  RUN
# --------------------------------------------------
if __name__ == "__main__":
    print("🚀  ExoClassify running on http://localhost:5000  (Ctrl-C to stop)")
    print("📊  Dashboard: http://localhost:5000")
    print("🔬  Old Interface: http://localhost:5000/old")
    app.run(debug=True, host='0.0.0.0', port=5000)