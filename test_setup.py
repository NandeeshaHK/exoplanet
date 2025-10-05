"""
Quick test to verify the setup works correctly
"""
import os
import pathlib

print("🔍 Checking setup...")

# Check if CSV file exists
csv_file = "cumulative_2025.10.03_09.19.15_with_flux.csv"
if pathlib.Path(csv_file).exists():
    print(f"✅ Dataset found: {csv_file}")
else:
    print(f"❌ Dataset not found: {csv_file}")
    exit(1)

# Check if required packages are installed
try:
    import flask
    import pandas
    import numpy
    import sklearn
    import plotly
    import matplotlib
    print("✅ All required packages installed")
except ImportError as e:
    print(f"❌ Missing package: {e}")
    exit(1)

# Check if HTML file exists
if pathlib.Path("index.html").exists():
    print("✅ Frontend HTML file found")
else:
    print("❌ Frontend HTML file not found")
    exit(1)

print("\n🎉 Setup verification complete!")
print("\nTo start the application, run:")
print("  python app.py")
print("\nThen open your browser to:")
print("  http://localhost:5000")
