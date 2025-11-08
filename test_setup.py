#!/usr/bin/env python3
"""
Setup Test Script for AI GeoGuesser
Run this to verify your environment is configured correctly
"""

import sys

print("=" * 60)
print("🌍 AI GeoGuesser - Setup Test Script")
print("=" * 60)
print()

# Check Python version
print("1️⃣  Checking Python version...")
if sys.version_info >= (3, 8):
    print(f"   ✅ Python {sys.version.split()[0]} (OK)")
else:
    print(f"   ❌ Python {sys.version.split()[0]} (Need 3.8+)")
    sys.exit(1)

# Check required packages
print("\n2️⃣  Checking required packages...")
required_packages = [
    ("streamlit", "Streamlit"),
    ("openai", "OpenAI"),
    ("geopy", "geopy"),
    ("folium", "Folium"),
    ("streamlit_folium", "streamlit-folium"),
    ("PIL", "Pillow"),
    ("requests", "requests"),
]

missing_packages = []
for package_name, display_name in required_packages:
    try:
        __import__(package_name)
        print(f"   ✅ {display_name}")
    except ImportError:
        print(f"   ❌ {display_name} (missing)")
        missing_packages.append(display_name)

if missing_packages:
    print(f"\n   ⚠️  Missing packages: {', '.join(missing_packages)}")
    print(f"   Run: pip install -r requirements.txt")
    sys.exit(1)

# Check package versions
print("\n3️⃣  Checking package versions...")
try:
    import streamlit
    import openai
    import geopy
    import folium

    print(f"   • Streamlit: {streamlit.__version__}")
    print(f"   • OpenAI: {openai.__version__}")
    print(f"   • geopy: {geopy.__version__}")
    print(f"   • Folium: {folium.__version__}")
except Exception as e:
    print(f"   ⚠️  Could not check versions: {e}")

# Check OpenAI API key
print("\n4️⃣  Checking OpenAI API key...")
import os

api_key = os.getenv("OPENAI_API_KEY")
if api_key:
    masked_key = api_key[:7] + "..." + api_key[-4:] if len(api_key) > 20 else "***"
    print(f"   ✅ API key found: {masked_key}")
    print(f"   ℹ️  Key length: {len(api_key)} characters")
else:
    print(f"   ⚠️  No API key found (optional for demo mode)")
    print(f"   ℹ️  Set with: export OPENAI_API_KEY='your-key'")

# Test core functions
print("\n5️⃣  Testing core functions...")

try:
    # Test location generation
    import random
    lat = random.uniform(-60, 75)
    lon = random.uniform(-180, 180)
    print(f"   ✅ Random location: ({lat:.2f}, {lon:.2f})")

    # Test distance calculation
    from geopy.distance import geodesic
    point1 = (40.7128, -74.0060)  # NYC
    point2 = (51.5074, -0.1278)   # London
    distance = geodesic(point1, point2).kilometers
    print(f"   ✅ Distance NYC→London: {distance:.0f} km")

    # Test image handling
    from PIL import Image
    test_img = Image.new('RGB', (100, 100), color='blue')
    print(f"   ✅ Image creation: {test_img.size}")

except Exception as e:
    print(f"   ❌ Function test failed: {e}")
    sys.exit(1)

# Test file existence
print("\n6️⃣  Checking project files...")
required_files = [
    "app.py",
    "demo_mode.py",
    "config.py",
    "utils.py",
    "requirements.txt",
    "README.md",
]

for filename in required_files:
    if os.path.exists(filename):
        size = os.path.getsize(filename) / 1024  # KB
        print(f"   ✅ {filename} ({size:.1f} KB)")
    else:
        print(f"   ❌ {filename} (missing)")

# Summary
print("\n" + "=" * 60)
print("📊 SUMMARY")
print("=" * 60)

if not missing_packages and sys.version_info >= (3, 8):
    print("✅ All requirements satisfied!")
    print("\n🚀 You're ready to run AI GeoGuesser!")
    print("\nQuick start options:")
    print("  1. Demo mode (free):  streamlit run demo_mode.py")
    if api_key:
        print("  2. Full app (AI):     streamlit run app.py")
    else:
        print("  2. Full app (AI):     Set OPENAI_API_KEY, then run app.py")
    print("\n📖 Read START_HERE.md for detailed instructions")
else:
    print("❌ Setup incomplete")
    if missing_packages:
        print(f"\n   Install missing packages:")
        print(f"   pip install -r requirements.txt")
    print("\n📖 See README.md for troubleshooting")

print("=" * 60)

# Optional: Test OpenAI connection (only if API key is present)
if api_key and len(sys.argv) > 1 and sys.argv[1] == "--test-api":
    print("\n7️⃣  Testing OpenAI API connection...")
    print("   (This may take a few seconds and will cost ~$0.04)")

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)

        # Test with a small, cheap request
        response = client.images.generate(
            model="dall-e-3",
            prompt="A simple red circle on white background",
            size="1024x1024",
            quality="standard",
            n=1,
        )

        print("   ✅ OpenAI API connection successful!")
        print(f"   ✅ Image generated: {response.data[0].url[:50]}...")

    except Exception as e:
        print(f"   ❌ API test failed: {str(e)[:100]}")
        print("   ℹ️  Check your API key and account credits")

print()
