# How the ExoClassify System Works

## Overview

The ExoClassify system integrates **machine learning model training** with **interactive visualizations** and a **web-based classification interface**. Everything is connected through the trained Random Forest model.

## Architecture Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    1. APP STARTUP                            │
│  python app.py                                               │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────┐
│         2. CHECK IF MODEL EXISTS                             │
│  Does kepler_rf.joblib exist?                                │
└──────────────────┬──────────────────────────────────────────┘
                   │
        ┌──────────┴──────────┐
        │ NO                  │ YES
        ▼                     ▼
┌───────────────────┐  ┌──────────────────┐
│ TRAIN MODEL       │  │ LOAD MODEL       │
│ (First Run)       │  │ (Subsequent)     │
└────────┬──────────┘  └────────┬─────────┘
         │                      │
         ▼                      │
┌─────────────────────────────────────────────────────────────┐
│         3. TRAIN_AND_EVALUATE() FUNCTION                     │
│                                                              │
│  a) Load CSV data                                            │
│  b) Feature engineering (log_flux_drop, depth_per_dur, etc.) │
│  c) Generate basic visualizations (8 charts)                 │
│  d) Split data (70/30 train/test)                           │
│  e) Train Random Forest (600 estimators)                     │
│  f) Calculate metrics (accuracy, F1, AUC)                    │
│  g) Save model to kepler_rf.joblib                           │
│  h) Generate model-based visualizations                      │
│  i) Save metrics.json                                        │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────┐
│         4. VISUALIZATIONS GENERATED                          │
│                                                              │
│  Basic Visualizations (from raw data):                       │
│  ✓ target_distribution.html                                  │
│  ✓ mission_distribution.html                                 │
│  ✓ period_radius_scatter.html                                │
│  ✓ snr_distribution.html                                     │
│  ✓ stellar_planet_properties.html                            │
│  ✓ false_positive_analysis.html                              │
│  ✓ 3d_parameter_space.html                                   │
│  ✓ summary_statistics.json                                   │
│                                                              │
│  Model-Based Visualizations (using trained model):           │
│  ✓ confidence_score_distribution.html (USES MODEL!)          │
│     - Runs model.predict_proba() on all data                 │
│     - Shows actual confidence scores from the model          │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────┐
│         5. FLASK SERVER STARTS                               │
│  http://localhost:5000                                       │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────┐
│         6. USER INTERACTIONS                                 │
│                                                              │
│  Route: /                                                    │
│  → Serves index.html (main dashboard)                        │
│  → Displays all 8 visualizations in iframes                  │
│                                                              │
│  Route: /visualizations/<filename>                           │
│  → Serves generated HTML charts                              │
│                                                              │
│  Route: /api/classify (POST)                                 │
│  → Receives exoplanet parameters                             │
│  → Performs feature engineering                              │
│  → Calls MODEL.predict_proba() ← USES TRAINED MODEL!        │
│  → Returns classification result                             │
│                                                              │
│  Route: /old                                                 │
│  → Original simple interface                                 │
└─────────────────────────────────────────────────────────────┘
```

## Key Integration Points

### 1. Model Training (app.py lines 204-245)
```python
def train_and_evaluate():
    # Load data
    df = pd.read_csv(CSV_FILE)
    
    # Feature engineering
    df["log_flux_drop"] = np.log10(df["flux_drop_ppm"] + 1)
    # ... more features
    
    # Generate visualizations BEFORE training
    generate_visualizations(df)
    
    # Train model
    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", RandomForestClassifier(...))
    ])
    pipe.fit(X_train, y_train)
    
    # Save model
    joblib.dump(pipe, MODEL_PATH)
    
    # Generate model-based visualizations AFTER training
    generate_model_visualizations(df, pipe)
```

### 2. Visualization Generation (app.py lines 42-158)
- **Basic visualizations**: Use raw data from CSV
- **Model-based visualizations**: Use `model.predict_proba()` to show actual confidence scores

### 3. Real-time Classification (app.py lines 290-340)
```python
@app.route("/api/classify", methods=["POST"])
def classify():
    # Get user input
    data = request.get_json()
    
    # Feature engineering (same as training)
    df_row["log_flux_drop"] = np.log10(...)
    
    # Use trained model
    proba = MODEL.predict_proba(X)[0, 1]  ← TRAINED MODEL!
    
    # Return result
    return jsonify({
        'disposition': 'CONFIRMED' or 'FALSE POSITIVE',
        'confidence': proba * 100
    })
```

## Data Flow for Classification

```
User Input (Frontend)
    ↓
{
  koi_period: 10.5,
  koi_prad: 2.5,
  koi_duration: 3.0,
  koi_model_snr: 35,
  koi_steff: 5500,
  koi_depth: 1000
}
    ↓
Feature Engineering (Backend)
    ↓
{
  log_flux_drop: log10(1000 + 1),
  depth_per_dur: 1000 / 3.0,
  impact: 0.5,
  even_odd: 0,
  snr: 35,
  st_rad: 1.0
}
    ↓
Trained Random Forest Model
    ↓
model.predict_proba(features)
    ↓
[0.15, 0.85]  ← [False Positive prob, Confirmed prob]
    ↓
Result to Frontend
    ↓
{
  disposition: "CONFIRMED",
  confidence: 85.0,
  recommendation: "High confidence detection..."
}
```

## Why This Design?

1. **Single Source of Truth**: The trained model is used for both visualizations and real-time predictions
2. **Consistency**: Same feature engineering pipeline for training and prediction
3. **Efficiency**: Model trained once, used many times
4. **Transparency**: Visualizations show actual model behavior, not simulated data

## Files Generated

### On First Run:
- `kepler_rf.joblib` - Trained Random Forest model (scikit-learn Pipeline)
- `metrics.json` - Model performance metrics
- `visualizations/` - 8 HTML charts + 1 JSON stats file

### Persistent:
- `cumulative_2025.10.03_09.19.15_with_flux.csv` - Training data
- `index.html` - Frontend dashboard
- `app.py` - Backend server + ML pipeline

## Summary

**YES, the frontend DOES use the trained model!**

- The visualizations are generated using the model's predictions
- The `/api/classify` endpoint uses `MODEL.predict_proba()` for real-time classification
- The confidence scores shown are actual probabilities from the Random Forest model
- Everything is connected through the same trained model saved in `kepler_rf.joblib`

The system is a complete end-to-end ML application where:
1. Data → Model Training → Visualizations → Web Interface
2. User Input → Same Model → Real-time Predictions → Results Display
