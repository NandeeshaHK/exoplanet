# ExoClassify - AI-Powered Exoplanet Classification System

A comprehensive web application for classifying exoplanet candidates using machine learning, featuring interactive visualizations and real-time predictions.

## Features

- **Interactive Dashboard**: Visualize exoplanet data with 8 different charts
- **Real-time Classification**: Classify exoplanet candidates using a trained Random Forest model
- **Beautiful UI**: Modern, responsive design with smooth animations
- **Advanced Analytics**: 3D parameter space visualization and detailed statistical analysis

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

### Quick Start (Recommended)
```bash
python start.py
```
This will automatically generate visualizations (if needed) and start the server.

### Manual Start
1. Generate visualizations (first time only):
```bash
python generate_visualizations.py
```

2. Start the Flask server:
```bash
python app.py
```

3. Open your browser and navigate to:
   - Main Dashboard: http://localhost:5000
   - Old Interface: http://localhost:5000/old

## How It Works

1. **Data Processing**: The app loads NASA Kepler mission data and performs feature engineering
2. **Model Training**: A Random Forest classifier is trained on the processed data
3. **Visualization Generation**: 8 interactive Plotly charts are generated automatically
4. **API Endpoint**: `/api/classify` accepts POST requests with exoplanet parameters
5. **Real-time Predictions**: The frontend sends data to the API and displays results

## API Usage

Send a POST request to `/api/classify` with JSON data:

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

Response:
```json
{
  "disposition": "CONFIRMED",
  "confidence": 92.5,
  "recommendation": "High confidence detection...",
  "important_features": [...]
}
```

## Project Structure

```
.
├── app.py                          # Flask application with ML model
├── index.html                      # Frontend dashboard
├── requirements.txt                # Python dependencies
├── cumulative_2025.10.03_09.19.15_with_flux.csv  # Dataset
├── kepler_rf.joblib               # Trained model (generated)
├── metrics.json                   # Model metrics (generated)
└── visualizations/                # Generated charts (auto-created)
    ├── target_distribution.html
    ├── mission_distribution.html
    ├── period_radius_scatter.html
    ├── snr_distribution.html
    ├── stellar_planet_properties.html
    ├── confidence_score_distribution.html
    ├── false_positive_analysis.html
    ├── 3d_parameter_space.html
    └── summary_statistics.json
```

## Technologies Used

- **Backend**: Flask, scikit-learn, pandas, numpy
- **Visualization**: Plotly, matplotlib
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **ML Algorithm**: Random Forest Classifier

## Model Performance

The model is trained on NASA Kepler mission data with:
- 5,000+ exoplanet candidates
- 18 key features
- Stratified train-test split (70/30)
- Class-balanced Random Forest with 600 estimators

## License

MIT License - Feel free to use and modify!
