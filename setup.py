"""
NOVA GeoGuesser - Setup and Verification Script
Checks dependencies, initializes database, and runs tests
"""

import os
import sys
import subprocess
from pathlib import Path


def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")


def print_success(text):
    """Print success message"""
    print(f"✅ {text}")


def print_error(text):
    """Print error message"""
    print(f"❌ {text}")


def print_warning(text):
    """Print warning message"""
    print(f"⚠️  {text}")


def print_info(text):
    """Print info message"""
    print(f"ℹ️  {text}")


def check_python_version():
    """Check Python version"""
    print_header("Checking Python Version")

    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"

    print_info(f"Python version: {version_str}")

    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print_error("Python 3.8+ required")
        return False

    print_success("Python version OK")
    return True


def check_dependencies():
    """Check if required packages are installed"""
    print_header("Checking Dependencies")

    required_packages = [
        "streamlit",
        "requests",
        "Pillow",
        "folium",
        "streamlit_folium",
        "geopy",
        "dotenv",
    ]

    all_installed = True

    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print_success(f"{package} installed")
        except ImportError:
            print_error(f"{package} NOT installed")
            all_installed = False

    if not all_installed:
        print_warning("Some packages are missing. Run: pip install -r requirements.txt")
        return False

    print_success("All dependencies installed")
    return True


def check_env_file():
    """Check if .env file exists and has required keys"""
    print_header("Checking Environment Configuration")

    env_path = Path(".env")

    if not env_path.exists():
        print_warning(".env file not found")
        print_info("Copying .env.example to .env...")

        example_path = Path(".env.example")
        if example_path.exists():
            with open(example_path, 'r') as src:
                content = src.read()
            with open(env_path, 'w') as dst:
                dst.write(content)
            print_success(".env file created from template")
        else:
            print_error(".env.example not found")
            return False

    # Check for API key
    with open(env_path, 'r') as f:
        env_content = f.read()

    if "your-openrouter-key-here" in env_content or "OPENROUTER_API_KEY=" not in env_content:
        print_warning("OpenRouter API key not configured")
        print_info("Edit .env and add your OpenRouter API key:")
        print_info("  OPENROUTER_API_KEY=sk-or-v1-your-actual-key")
        print_info("Get your key at: https://openrouter.ai/keys")
        return False

    print_success(".env file configured")
    return True


def create_directories():
    """Create necessary directories"""
    print_header("Creating Directories")

    directories = [
        "./generated",
        "./generated/cache",
    ]

    for dir_path in directories:
        path = Path(dir_path)
        if not path.exists():
            path.mkdir(parents=True)
            print_success(f"Created {dir_path}")
        else:
            print_info(f"{dir_path} already exists")

    return True


def initialize_database():
    """Initialize SQLite database"""
    print_header("Initializing Database")

    try:
        from database import get_db

        db = get_db()
        print_success(f"Database initialized at: {db.db_path}")

        # Test database operations
        import uuid
        test_game_id = str(uuid.uuid4())

        game = db.create_game(test_game_id, difficulty="test")
        print_success("Test game created")

        retrieved_game = db.get_game(test_game_id)
        if retrieved_game:
            print_success("Database read/write working")
        else:
            print_error("Database read failed")
            return False

        return True

    except Exception as e:
        print_error(f"Database initialization failed: {str(e)}")
        return False


def test_agents():
    """Test agent system"""
    print_header("Testing Agent System")

    try:
        from agents import create_agent

        # Test Scene Planner
        print_info("Testing Scene Planner Agent...")
        planner = create_agent("scene_planner")
        result = planner.execute({"lat": 40.7128, "lng": -74.0060})

        if result['success']:
            print_success("Scene Planner Agent working")
        else:
            print_error(f"Scene Planner failed: {result.get('error')}")
            return False

        # Test Judge/Scoring
        print_info("Testing Judge/Scoring Agent...")
        judge = create_agent("judge_scoring")
        result = judge.execute({
            "actual_lat": 40.7128,
            "actual_lng": -74.0060,
            "guess_lat": 40.7580,
            "guess_lng": -73.9855,
            "previous_distance": None
        })

        if result['success']:
            print_success(f"Judge/Scoring Agent working (calculated {result['distance_km']:.2f} km)")
        else:
            print_error(f"Judge/Scoring failed: {result.get('error')}")
            return False

        return True

    except Exception as e:
        print_error(f"Agent testing failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_image_generation():
    """Test image generation (requires API key)"""
    print_header("Testing Image Generation")

    openrouter_key = os.getenv("OPENROUTER_API_KEY", "")

    if not openrouter_key or "your-" in openrouter_key:
        print_warning("OpenRouter API key not configured - skipping image generation test")
        print_info("This test requires a valid API key to run")
        return True  # Not a failure, just skipped

    try:
        from image_generator import get_image_generator

        print_info("Testing image generation (this may take 10-20 seconds)...")

        generator = get_image_generator()

        test_prompt = """Photorealistic equirectangular 360-degree street-level panorama.
Simple suburban street with trees and houses. Clear sky."""

        result = generator.generate_panorama(
            prompt=test_prompt,
            width=512,  # Smaller for faster testing
            height=256,
            use_cache=True
        )

        if result['success']:
            print_success(f"Image generation working!")
            print_info(f"  Image path: {result['image_path']}")
            print_info(f"  Cached: {result['cached']}")
            print_info(f"  Cost: ${result.get('cost', 0):.3f}")
        else:
            print_error(f"Image generation failed: {result.get('error')}")
            return False

        return True

    except Exception as e:
        print_error(f"Image generation test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def run_setup():
    """Run complete setup process"""
    print()
    print("🧭" * 30)
    print()
    print("     NOVA GEOGUESSER - SETUP & VERIFICATION")
    print()
    print("🧭" * 30)

    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Environment Config", check_env_file),
        ("Directories", create_directories),
        ("Database", initialize_database),
        ("Agent System", test_agents),
        ("Image Generation", test_image_generation),
    ]

    results = {}

    for check_name, check_func in checks:
        try:
            results[check_name] = check_func()
        except Exception as e:
            print_error(f"Unexpected error in {check_name}: {str(e)}")
            results[check_name] = False

    # Summary
    print_header("Setup Summary")

    all_passed = True
    for check_name, passed in results.items():
        if passed:
            print_success(f"{check_name}: PASSED")
        else:
            print_error(f"{check_name}: FAILED")
            all_passed = False

    print()

    if all_passed:
        print_success("✨ All checks passed! You're ready to run NOVA GeoGuesser!")
        print()
        print_info("To start the application, run:")
        print_info("  streamlit run nova_enhanced_app.py")
        print()
        print_info("Or to use the original version:")
        print_info("  streamlit run nova_streamlit_app.py")
        print()
    else:
        print_warning("⚠️  Some checks failed. Please fix the issues above and run setup again.")
        print()
        print_info("Common fixes:")
        print_info("  1. Install dependencies: pip install -r requirements.txt")
        print_info("  2. Configure API key in .env file")
        print_info("  3. Check Python version (3.8+ required)")
        print()

    return all_passed


if __name__ == "__main__":
    success = run_setup()
    sys.exit(0 if success else 1)
