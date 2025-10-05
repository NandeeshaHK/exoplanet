"""
Quick start script for ExoClassify
Checks everything and starts the server
"""
import os
import sys
import pathlib
import subprocess

# Fix encoding for Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...\n")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    
    # Check CSV file
    csv_file = "cumulative_2025.10.03_09.19.15_with_flux.csv"
    if not pathlib.Path(csv_file).exists():
        print(f"❌ Dataset not found: {csv_file}")
        return False
    print(f"✅ Dataset found: {csv_file}")
    
    # Check required packages
    required_packages = ['flask', 'pandas', 'numpy', 'sklearn', 'plotly', 'matplotlib', 'joblib']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} installed")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} not installed")
    
    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        print("\nInstall them with:")
        print("  pip install -r requirements.txt")
        return False
    
    # Check if HTML file exists
    if not pathlib.Path("index.html").exists():
        print("❌ Frontend HTML file not found")
        return False
    print("✅ Frontend HTML file found")
    
    return True

def check_model_status():
    """Check if model needs training"""
    model_path = "kepler_rf.joblib"
    viz_dir = "visualizations"
    
    if pathlib.Path(model_path).exists():
        print(f"\n✅ Model found: {model_path}")
        print("   Server will start immediately")
        return True
    else:
        print(f"\n⚠️  Model not found: {model_path}")
        print("   First run will take 1-2 minutes to train the model")
        return False

def check_visualizations():
    """Check if visualizations exist"""
    viz_dir = "visualizations"
    required_files = [
        "target_distribution.html",
        "mission_distribution.html",
        "period_radius_scatter.html",
        "snr_distribution.html",
        "stellar_planet_properties.html",
        "confidence_score_distribution.html",
        "false_positive_analysis.html",
        "3d_parameter_space.html",
        "summary_statistics.json"
    ]
    
    if not pathlib.Path(viz_dir).exists():
        print(f"\n⚠️  Visualizations folder not found")
        print("   Visualizations will be generated on first run")
        return False
    
    missing = []
    for file in required_files:
        if not pathlib.Path(viz_dir, file).exists():
            missing.append(file)
    
    if missing:
        print(f"\n⚠️  Missing {len(missing)} visualization files")
        print("   They will be regenerated on startup")
        return False
    else:
        print(f"\n✅ All {len(required_files)} visualizations found")
        return True

def main():
    print("=" * 60)
    print("  ExoClassify - AI-Powered Exoplanet Classification System")
    print("=" * 60)
    print()
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Requirements check failed!")
        print("\nPlease fix the issues above and try again.")
        sys.exit(1)
    
    # Check model and visualizations
    model_exists = check_model_status()
    viz_exist = check_visualizations()
    
    print("\n" + "=" * 60)
    print("  Ready to Start!")
    print("=" * 60)
    
    if not model_exists or not viz_exist:
        print("\n⏱️  First run will take 1-2 minutes to:")
        if not model_exists:
            print("   • Train the Random Forest model")
        if not viz_exist:
            print("   • Generate 8 interactive visualizations")
        print("\n   Subsequent runs will be instant!")
    
    print("\n🚀 Starting Flask server...")
    print("\n📊 Once started, open your browser to:")
    print("   • Main Dashboard: http://localhost:5000")
    print("   • Old Interface:  http://localhost:5000/old")
    print("\n⏹️  Press Ctrl+C to stop the server")
    print("\n" + "=" * 60)
    print()
    
    # Start the Flask app
    try:
        subprocess.run([sys.executable, "app.py"])
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
