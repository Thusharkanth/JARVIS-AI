"""
Setup verification script for JARVIS.
Checks if all dependencies and requirements are met.
"""
import sys
import os


def check_python_version():
    """Check Python version."""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor} - Need 3.10+")
        return False


def check_cuda():
    """Check CUDA availability."""
    print("\nChecking CUDA/GPU...")
    try:
        import torch
        if torch.cuda.is_available():
            print(f"✅ CUDA available - {torch.cuda.get_device_name(0)}")
            print(f"   CUDA version: {torch.version.cuda}")
            return True
        else:
            print("⚠️  CUDA not available - will use CPU (slower)")
            return False
    except ImportError:
        print("❌ PyTorch not installed")
        return False


def check_ollama():
    """Check Ollama installation."""
    print("\nChecking Ollama...")
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            print(f"✅ Ollama is running")
            print(f"   Available models: {[m['name'] for m in models]}")

            # Check for Qwen model
            has_qwen = any("qwen" in m["name"].lower() for m in models)
            if has_qwen:
                print("✅ Qwen model found")
            else:
                print("⚠️  Qwen model not found. Run: ollama pull qwen2.5:7b")

            return True
        else:
            print("❌ Ollama not responding")
            return False
    except Exception as e:
        print(f"❌ Ollama not running: {e}")
        print("   Start Ollama and run: ollama serve")
        return False


def check_dependencies():
    """Check critical dependencies."""
    print("\nChecking dependencies...")

    deps = {
        "torch": "PyTorch",
        "faster_whisper": "Faster Whisper",
        "TTS": "Coqui TTS",
        "pvporcupine": "Porcupine",
        "pyaudio": "PyAudio",
        "selenium": "Selenium",
        "sqlalchemy": "SQLAlchemy",
        "yaml": "PyYAML",
    }

    all_ok = True
    for module, name in deps.items():
        try:
            __import__(module)
            print(f"✅ {name}")
        except ImportError:
            print(f"❌ {name} not installed")
            all_ok = False

    return all_ok


def check_config():
    """Check configuration files."""
    print("\nChecking configuration...")

    files_to_check = {
        "config.yaml": "Configuration file",
        ".env": "Environment variables",
    }

    all_ok = True
    for file, desc in files_to_check.items():
        if os.path.exists(file):
            print(f"✅ {desc} ({file})")
        else:
            print(f"⚠️  {desc} not found ({file})")
            if file == ".env":
                print(f"   Copy .env.template to .env and fill in values")
            all_ok = False

    return all_ok


def check_porcupine_key():
    """Check Porcupine access key."""
    print("\nChecking Porcupine access key...")

    if os.path.exists(".env"):
        from dotenv import load_dotenv
        load_dotenv()

        key = os.getenv("PORCUPINE_ACCESS_KEY")
        if key and len(key) > 10:
            print("✅ Porcupine access key found")
            return True
        else:
            print("⚠️  Porcupine access key not set in .env")
            print("   Get your free key from: https://console.picovoice.ai/")
            return False
    else:
        print("❌ .env file not found")
        return False


def check_microphone():
    """Check microphone availability."""
    print("\nChecking microphone...")
    try:
        import pyaudio
        p = pyaudio.PyAudio()
        device_info = p.get_default_input_device_info()
        print(f"✅ Microphone detected: {device_info['name']}")
        p.terminate()
        return True
    except Exception as e:
        print(f"❌ Microphone error: {e}")
        return False


def main():
    """Run all checks."""
    print("=" * 60)
    print("🤖 JARVIS AI Assistant - Setup Verification")
    print("=" * 60)

    checks = [
        check_python_version(),
        check_cuda(),
        check_ollama(),
        check_dependencies(),
        check_config(),
        check_porcupine_key(),
        check_microphone(),
    ]

    print("\n" + "=" * 60)
    print("Summary:")
    print("=" * 60)

    passed = sum(checks)
    total = len(checks)

    print(f"\nPassed: {passed}/{total} checks")

    if passed == total:
        print("\n✅ All checks passed! You're ready to run JARVIS.")
        print("\nRun: python main.py")
    elif passed >= total - 2:
        print("\n⚠️  Most checks passed. JARVIS should work with limitations.")
        print("\nRun: python main.py")
    else:
        print("\n❌ Several checks failed. Please fix the issues above.")
        print("\nRefer to README.md for setup instructions.")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
