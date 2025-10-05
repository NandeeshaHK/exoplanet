"""
Test the classification API endpoint
Run this while the Flask server is running
"""
import requests
import json

API_URL = "http://localhost:5000/api/classify"

# Test cases
test_cases = [
    {
        "name": "Likely Confirmed Planet",
        "data": {
            "koi_period": 10.5,
            "koi_prad": 2.5,
            "koi_duration": 3.0,
            "koi_model_snr": 35,
            "koi_steff": 5500,
            "koi_depth": 1000
        }
    },
    {
        "name": "Likely False Positive",
        "data": {
            "koi_period": 100,
            "koi_prad": 15,
            "koi_duration": 1.0,
            "koi_model_snr": 8,
            "koi_steff": 4000,
            "koi_depth": 50
        }
    },
    {
        "name": "Edge Case - High SNR",
        "data": {
            "koi_period": 5.2,
            "koi_prad": 1.8,
            "koi_duration": 2.5,
            "koi_model_snr": 50,
            "koi_steff": 5800,
            "koi_depth": 800
        }
    }
]

print("🧪 Testing ExoClassify API")
print("=" * 60)
print("\n⚠️  Make sure the Flask server is running!")
print("   Run: python app.py\n")
print("=" * 60)

for i, test in enumerate(test_cases, 1):
    print(f"\n📝 Test {i}: {test['name']}")
    print("-" * 60)
    print("Input Parameters:")
    for key, value in test['data'].items():
        print(f"  {key}: {value}")
    
    try:
        response = requests.post(API_URL, json=test['data'], timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            print("\n✅ Classification Result:")
            print(f"  Disposition: {result['disposition']}")
            print(f"  Confidence: {result['confidence']}%")
            print(f"  Recommendation: {result['recommendation'][:80]}...")
        else:
            print(f"\n❌ Error: HTTP {response.status_code}")
            print(f"  {response.text}")
    
    except requests.exceptions.ConnectionError:
        print("\n❌ Connection Error!")
        print("  Make sure the Flask server is running on http://localhost:5000")
        break
    except Exception as e:
        print(f"\n❌ Error: {e}")

print("\n" + "=" * 60)
print("✅ API Testing Complete!")
