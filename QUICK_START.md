# Quick Start Guide

## Prerequisites
- Python 3.8+
- pip package manager

## Installation

1. Install required packages:
```bash
pip install flask pandas numpy scikit-learn matplotlib plotly joblib
```

Or use the requirements file:
```bash
pip install -r requirements.txt
```

## Running the Application

### Option 1: Full Application (Recommended)

Start the Flask server (this will train the model on first run):
```bash
python app.py
```

**First Run**: Takes 1-2 minutes to train the model and generate visualizations
**Subsequent Runs**: Starts immediately using the saved model

### Option 2: Generate Visualizations Only

If you just want to regenerate the visualizations:
```bash
python generate_visualizations.py
```

## Accessing the Application

Once the server is running, open your browser to:

- **Main Dashboard**: http://localhost:5000
  - Interactive visualizations
  - Real-time classification interface
  - Beautiful modern UI

- **Old Interface**: http://localhost:5000/old
  - Simple form-based interface
  - Model performance metrics

## Using the Classification Interface

1. Navigate to the "Classify" section on the main dashboard
2. Enter exoplanet parameters:
   - Orbital Period (days)
   - Planetary Radius (Earth radii)
   - Transit Duration (hours)
   - Signal-to-Noise Ratio
   - Stellar Temperature (K)
   - Transit Depth (ppm)
3. Click "Classify Candidate"
4. View results:
   - Predicted disposition (CONFIRMED or FALSE POSITIVE)
   - Confidence score (0-100%)
   - Recommendation for follow-up

## Example Parameters

### Likely Confirmed Planet:
- Orbital Period: 10.5 days
- Planetary Radius: 2.5 Earth radii
- Transit Duration: 3.0 hours
- Signal-to-Noise Ratio: 35
- Stellar Temperature: 5500 K
- Transit Depth: 1000 ppm

### Likely False Positive:
- Orbital Period: 1.2 days
- Planetary Radius: 0.5 Earth radii
- Transit Duration: 0.5 hours
- Signal-to-Noise Ratio: 8
- Stellar Temperature: 4000 K
- Transit Depth: 50 ppm

## Troubleshooting

### Port Already in Use
If port 5000 is already in use, edit `app.py` line 365:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change to 5001
```

### Missing CSV File
Ensure `cumulative_2025.10.03_09.19.15_with_flux.csv` is in the same directory as `app.py`

### Visualizations Not Loading
1. Check if `visualizations/` folder exists
2. Run `python generate_visualizations.py` to regenerate
3. Restart the Flask server

## API Usage

You can also use the classification API programmatically:

```python
import requests

url = "http://localhost:5000/api/classify"
data = {
    "koi_period": 10.5,
    "koi_prad": 2.5,
    "koi_duration": 3.0,
    "koi_model_snr": 35,
    "koi_steff": 5500,
    "koi_depth": 1000
}

response = requests.post(url, json=data)
result = response.json()
print(result)
```

Response:
```json
{
  "disposition": "CONFIRMED",
  "confidence": 85.2,
  "recommendation": "High confidence detection...",
  "important_features": [
    "Signal-to-Noise Ratio: 35.0",
    "Planetary Radius: 2.5 Earth radii",
    "Orbital Period: 10.5 days",
    "Transit Depth: 1000 ppm"
  ]
}
```

## Next Steps

- Read `HOW_IT_WORKS.md` to understand the system architecture
- Check `README.md` for detailed project information
- Explore the visualizations to understand the data
- Try different parameter combinations to see how the model responds

## Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.
