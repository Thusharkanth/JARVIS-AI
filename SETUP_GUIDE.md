# 🚀 JARVIS Setup Guide

Complete step-by-step guide to get JARVIS running on your PC.

---

## ⚡ Quick Setup (15 minutes)

### Step 1: Install Ollama
```bash
# Download from https://ollama.ai and install
# Then pull the Qwen model:
ollama serve
ollama pull qwen2.5:7b
```

### Step 2: Setup Python Environment
```bash
# Navigate to project directory
cd "c:\Users\User\Desktop\IIT\JARVIS AI _ VSCode"

# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### Step 3: Install PyTorch with CUDA
```bash
# For GPU support (recommended)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# OR for CPU only (slower)
pip install torch torchvision torchaudio
```

### Step 4: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 5: Configure Environment
```bash
# Copy template
copy .env.template .env

# Edit .env and add your Porcupine key
# Get free key from: https://console.picovoice.ai/
```

### Step 6: Verify Setup
```bash
python check_setup.py
```

### Step 7: Run JARVIS!
```bash
python main.py
```

---

## 🔧 Detailed Setup

### 1. System Requirements

**Minimum:**
- Windows 10/11, Linux, or macOS
- Python 3.10+
- 8GB RAM
- 5GB free disk space

**Recommended:**
- NVIDIA GPU with 6GB+ VRAM
- 16GB RAM
- SSD storage
- Good microphone

### 2. Install Prerequisites

#### A. Ollama (Required)
1. Go to [ollama.ai](https://ollama.ai)
2. Download installer for your OS
3. Install and run Ollama
4. Pull Qwen model:
   ```bash
   ollama pull qwen2.5:7b
   ```

#### B. CUDA Toolkit (For GPU - Optional but Recommended)
1. Check GPU: `nvidia-smi`
2. Download CUDA 11.8 from [NVIDIA](https://developer.nvidia.com/cuda-11-8-0-download-archive)
3. Install CUDA Toolkit
4. Verify: `nvcc --version`

#### C. Python 3.10+
```bash
# Check version
python --version

# Should be 3.10 or higher
# Download from python.org if needed
```

### 3. Project Setup

#### A. Create Virtual Environment
```bash
cd "c:\Users\User\Desktop\IIT\JARVIS AI _ VSCode"
python -m venv venv
```

#### B. Activate Virtual Environment
**Windows:**
```bash
.\venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

#### C. Install PyTorch

**With GPU (CUDA 11.8):**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

**Without GPU (CPU only):**
```bash
pip install torch torchvision torchaudio
```

**Verify GPU:**
```python
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
```

#### D. Install All Dependencies
```bash
pip install -r requirements.txt
```

This will install:
- Speech recognition (Whisper)
- Text-to-speech (Coqui TTS)
- Wake word detection (Porcupine)
- Automation tools
- Database and utilities

### 4. Configuration

#### A. Setup Environment Variables
```bash
# Copy template
copy .env.template .env  # Windows
# cp .env.template .env  # Linux/Mac
```

#### B. Edit .env File
```ini
# Required: Get from https://console.picovoice.ai/
PORCUPINE_ACCESS_KEY=your_access_key_here

# Optional: Google Calendar
GOOGLE_CLIENT_ID=your_client_id
GOOGLE_CLIENT_SECRET=your_client_secret

# Optional: Other services
OPENWEATHER_API_KEY=your_key
```

#### C. Verify Configuration
```bash
python check_setup.py
```

This script checks:
- Python version
- CUDA availability
- Ollama connection
- Dependencies
- Configuration files
- Microphone

### 5. Google Calendar Setup (Optional)

1. **Create Google Cloud Project:**
   - Go to [console.cloud.google.com](https://console.cloud.google.com)
   - Create new project

2. **Enable Calendar API:**
   - Go to "APIs & Services" > "Library"
   - Search "Google Calendar API"
   - Click "Enable"

3. **Create OAuth Credentials:**
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Application type: "Desktop app"
   - Download JSON

4. **Save Credentials:**
   - Rename downloaded file to `credentials.json`
   - Move to `data/google_calendar_credentials.json`

5. **First Run:**
   - JARVIS will open browser for authorization
   - Grant calendar access
   - Token saved for future use

### 6. WhatsApp Setup (Optional)

WhatsApp automation uses Selenium with Chrome:

1. **Chrome Installation:**
   - Make sure Chrome is installed
   - Update to latest version

2. **First Run:**
   - JARVIS will open WhatsApp Web
   - Scan QR code with phone
   - Session persists across restarts

---

## 🎮 Running JARVIS

### Voice Mode (Default)
```bash
python main.py
```

**Usage:**
1. Say **"Jarvis"** to wake up
2. Give your command
3. Wait for response

**Example commands:**
```
"Jarvis, what time is it?"
"Jarvis, open Chrome"
"Jarvis, what's my schedule today?"
"Jarvis, send a message to John"
```

### Interactive Mode (Text)
```bash
python main.py -i
```

**Usage:**
1. Type commands directly
2. No wake word needed
3. Type `exit` to quit

### Help
```bash
python main.py --help
```

---

## 🐛 Troubleshooting

### Issue: Ollama Connection Failed

**Solution:**
```bash
# Start Ollama server
ollama serve

# In another terminal, test:
curl http://localhost:11434/api/tags

# Pull Qwen if not downloaded:
ollama pull qwen2.5:7b
```

### Issue: CUDA Not Available

**Check GPU:**
```bash
nvidia-smi
```

**Check PyTorch:**
```python
python -c "import torch; print(torch.cuda.is_available())"
```

**Reinstall PyTorch:**
```bash
pip uninstall torch torchvision torchaudio
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Issue: Microphone Not Working

**Test microphone:**
```python
import pyaudio
p = pyaudio.PyAudio()
print(p.get_default_input_device_info())
```

**Windows:** Check microphone permissions in Settings

### Issue: Wake Word Not Detected

**Check Porcupine key:**
```bash
# Verify key in .env
cat .env | grep PORCUPINE

# Test manually
python -c "from src.core.wake_word import WakeWordDetector; w = WakeWordDetector()"
```

**Adjust sensitivity** in `config.yaml`:
```yaml
wake_word:
  sensitivity: 0.7  # Increase for more sensitive (0.0 to 1.0)
```

### Issue: Whisper Model Download Fails

**Manual download:**
```bash
# Models are downloaded automatically on first run
# If it fails, check internet connection
# Models stored in: data/models/
```

### Issue: TTS Voice Sounds Weird

**Change speaker** in `config.yaml`:
```yaml
tts:
  speaker: "p326"  # Try different speakers: p225, p227, p326, etc.
```

**List available speakers:**
```python
from src.core.tts_engine import TTSEngine
tts = TTSEngine()
print(tts.list_speakers())
```

---

## 📊 Performance Tips

### 1. Use GPU
- Significant speedup for STT, TTS, and LLM
- Reduces latency from ~10s to ~2s

### 2. Choose Smaller Models
```yaml
stt:
  model: "tiny.en"  # Faster, less accurate

llm:
  model: "qwen2.5:7b"  # Balance of speed and quality
```

### 3. Reduce Context Window
```yaml
llm:
  context_window: 4096  # Default: 8192
```

### 4. Disable Features
```yaml
modules:
  whatsapp:
    enabled: false
  calendar:
    enabled: false
```

---

## 🔐 Security Notes

- All processing is **local** - no data sent to cloud
- Credentials encrypted with Fernet
- Safe mode blocks dangerous commands
- App whitelist for controlled access

**Security best practices:**
1. Don't commit `.env` to git
2. Keep `data/.secret_key` secure
3. Review automation commands
4. Use app whitelist in production

---

## 📚 Next Steps

After setup:

1. **Customize voice:** Adjust TTS speaker in config
2. **Add tools:** Create custom automation functions
3. **Train wake word:** Create custom wake word at picovoice.ai
4. **Build UI:** Enable PyQt6 dashboard
5. **Extend features:** Add email, news, weather modules

---

## 💡 Tips

- **First run is slow:** Models download and load
- **Calibrate mic:** JARVIS will auto-calibrate noise on first run
- **Test commands:** Use interactive mode first
- **Check logs:** View `data/jarvis.log` for debugging
- **Update models:** `ollama pull qwen2.5:14b` for better quality

---

## 🎯 Common Commands Reference

```
# System Control
"Open [app name]"
"Close [app name]"
"Minimize window"
"What's the system performance?"

# Calendar
"What's my schedule today?"
"Show upcoming events"
"Add event [title] at [time]"
"Find free time tomorrow"

# Communication
"Send message to [contact] saying [message]"
"Read my messages"

# Productivity
"Add task [description]"
"Show my tasks"
"Enable focus mode"
"Disable focus mode"

# Information
"What time is it?"
"What's the date?"
"Tell me a joke"
```

---

## 🆘 Getting Help

1. **Check logs:** `data/jarvis.log`
2. **Run diagnostics:** `python check_setup.py`
3. **Review README:** See main README.md
4. **Test components individually:**
   ```python
   # Test STT
   from src.core.stt_engine import STTEngine
   stt = STTEngine()
   print("STT initialized")

   # Test TTS
   from src.core.tts_engine import TTSEngine
   tts = TTSEngine()
   tts.speak("Test")
   ```

---

**You're all set! Enjoy your personal JARVIS assistant! 🤖**
