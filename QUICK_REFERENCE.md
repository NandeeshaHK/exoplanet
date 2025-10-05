# Quick Reference Card

## 🚀 Start the Application

```bash
# Windows
start_simple.bat

# Any OS
python app.py
```

Then open: **http://localhost:5000**

---

## 📁 Important Files

| File | What It Does |
|------|--------------|
| `app.py` | Main application (Flask + ML model) |
| `index.html` | Frontend dashboard |
| `kepler_rf.joblib` | Trained Random Forest model |
| `visualizations/` | 8 interactive charts |

---

## 🔗 URLs

| URL | Description |
|-----|-------------|
| http://localhost:5000 | Main dashboard with visualizations |
| http://localhost:5000/old | Simple classification interface |
| http://localhost:5000/api/classify | API endpoint (POST) |

---

## 📊 Model Details

- **Algorithm**: Random Forest (600 trees)
- **Features**: 6 engineered features
- **Dataset**: 9,564 Kepler candidates
- **Training**: Automatic on first run

---

## 🎯 Does It Use the Trained Model?

### ✅ YES! Here's where:

1. **Confidence Score Visualization**
   - File: `visualizations/confidence_score_distribution.html`
   - Uses: `model.predict_proba()` on all data

2. **Classification API**
   - Endpoint: `/api/classify`
   - Uses: `MODEL.predict_proba()` for predictions

3. **Frontend Interface**
   - Calls: `/api/classify` endpoint
   - Displays: Real model predictions

---

## 🧪 Test Classification

### Example 1: Likely Confirmed
```json
{
  "koi_period": 10.5,
  "koi_prad": 2.5,
  "koi_duration": 3.0,
  "koi_model_snr": 35,
  "koi_steff": 5500,
  "koi_depth": 1000
}
```
Expected: **CONFIRMED** (~85% confidence)

### Example 2: Likely False Positive
```json
{
  "koi_period": 1.2,
  "koi_prad": 0.5,
  "koi_duration": 0.5,
  "koi_model_snr": 8,
  "koi_steff": 4000,
  "koi_depth": 50
}
```
Expected: **FALSE POSITIVE** (~15% confidence)

---

## 🔧 Troubleshooting

### Port 5000 in use?
Edit `app.py` line 365:
```python
app.run(debug=True, port=5001)  # Change port
```

### Visualizations not loading?
```bash
python generate_visualizations.py
```

### Model not found?
Delete `kepler_rf.joblib` and restart - it will retrain

---

## 📚 Documentation

- `README.md` - Full project documentation
- `HOW_IT_WORKS.md` - Technical architecture
- `QUICK_START.md` - Detailed user guide
- `FINAL_SUMMARY.md` - Complete answer to "does it use the model?"

---

## 🎨 Features

✅ 8 interactive Plotly visualizations  
✅ Real-time exoplanet classification  
✅ Beautiful responsive UI  
✅ REST API for programmatic access  
✅ Model-based confidence scores  
✅ 3D parameter space exploration  

---

## 💡 Key Insight

**The trained Random Forest model (`kepler_rf.joblib`) is used for:**
1. Generating confidence score visualizations
2. Real-time classification predictions
3. API responses

**Everything is connected through the same trained model!**

---

## 📞 API Usage

```python
import requests

response = requests.post(
    'http://localhost:5000/api/classify',
    json={
        'koi_period': 10.5,
        'koi_prad': 2.5,
        'koi_duration': 3.0,
        'koi_model_snr': 35,
        'koi_steff': 5500,
        'koi_depth': 1000
    }
)

print(response.json())
# {'disposition': 'CONFIRMED', 'confidence': 85.2, ...}
```

---

## ⚡ Quick Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Start server
python app.py

# Generate visualizations only
python generate_visualizations.py

# Test setup
python test_setup.py
```

---

**Happy exoplanet hunting! 🪐🔭**
