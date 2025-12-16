# 🤖 JARVIS AI Assistant

A **fully local**, **GPU-accelerated**, **voice-controlled** AI assistant inspired by Iron Man's JARVIS. Built with Python, Ollama, and custom AI components—**no cloud dependencies**.

## 🎯 Features

### Core AI Capabilities
- **🧠 Local LLM**: Ollama + Qwen for intelligent reasoning
- **🎤 Speech-to-Text**: Whisper with GPU acceleration
- **🔊 Text-to-Speech**: Coqui TTS with robotic voice
- **👂 Wake Word Detection**: "Jarvis" activation via Porcupine
- **🛠️ Custom Tool Calling**: NO LangChain—pure Python intent routing

### PC Control
- Open/close applications
- Control windows (minimize, maximize)
- System automation (keyboard, mouse)
- Execute commands
- Monitor system performance

### Communications
- **WhatsApp**: Send/read messages via Selenium
- **Email**: Read and filter emails (optional)

### Productivity
- **Google Calendar**: View schedule, add events, find free slots
- **Tasks & Reminders**: AI-powered task management
- **Focus Mode**: Block distracting apps
- **App Usage Tracking**: Productivity monitoring
- **Mood Tracking**: Sentiment analysis over time

### UI (Optional)
- PyQt6 + QML Iron-Man themed dashboard
- Voice waveform visualizer
- System metrics display
- Real-time notifications

---

## 🚀 Quick Start

### Prerequisites

#### 1. **Ollama** (for local LLM)
```bash
# Download and install Ollama from https://ollama.ai
# Then pull the Qwen model:
ollama pull qwen2.5:7b
```

#### 2. **Python 3.10+**
```bash
python --version  # Should be 3.10 or higher
```

#### 3. **CUDA** (for GPU acceleration - optional but recommended)
- Install NVIDIA CUDA Toolkit 11.8+
- Verify: `nvidia-smi`

#### 4. **Porcupine Access Key**
- Sign up at [https://console.picovoice.ai/](https://console.picovoice.ai/)
- Get your free access key

---

## 📦 Installation

### 1. Clone or Download Project
```bash
cd "c:\Users\User\Desktop\IIT\JARVIS AI _ VSCode"
```

### 2. Create Virtual Environment
```bash
python -m venv venv
.\venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### 3. Install Dependencies
```bash
# Install PyTorch with CUDA support first
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Install all other dependencies
pip install -r requirements.txt
```

### 4. Configure Environment
```bash
# Copy template and fill in your keys
copy .env.template .env

# Edit .env and add:
# - PORCUPINE_ACCESS_KEY=your_key_here
# - Other optional API keys
```

### 5. Setup Google Calendar (Optional)
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Google Calendar API
4. Create OAuth 2.0 credentials
5. Download `credentials.json` and save as `data/google_calendar_credentials.json`

---

## 🎬 Usage

### Voice Mode (Default)
```bash
python main.py
```
- Say **"Jarvis"** to activate
- Give voice commands
- Press `Ctrl+C` to exit

### Interactive Text Mode
```bash
python main.py -i
```
- Type commands directly
- No wake word needed
- Type `exit` to quit

### Example Commands
```
"Jarvis, open Chrome"
"Jarvis, what's my schedule today?"
"Jarvis, send a message to John on WhatsApp"
"Jarvis, what's the system performance?"
"Jarvis, add a task to study Python"
"Jarvis, enable focus mode"
```

---

## ⚙️ Configuration

Edit `config.yaml` to customize:

### LLM Settings
```yaml
llm:
  model: "qwen2.5:7b"  # or qwen2.5:14b for better performance
  temperature: 0.7
  gpu_layers: -1  # -1 = all layers on GPU
```

### Voice Settings
```yaml
stt:
  model: "base.en"  # tiny, base, small, medium, large-v3
  device: "cuda"

tts:
  model: "tts_models/en/vctk/vits"
  speaker: "p326"  # Robotic voice
  speed: 1.1
```

### Wake Word
```yaml
wake_word:
  keyword: "jarvis"
  sensitivity: 0.5  # 0.0 to 1.0
```

---

## 🏗️ Architecture

```
jarvis-ai/
├── main.py                     # Entry point
├── config.yaml                 # Configuration
├── requirements.txt            # Dependencies
│
├── src/
│   ├── core/                   # Core AI components
│   │   ├── llm_manager.py      # Ollama + Qwen integration
│   │   ├── stt_engine.py       # Whisper STT
│   │   ├── tts_engine.py       # Coqui TTS
│   │   ├── wake_word.py        # Porcupine wake word
│   │   └── intent_router.py   # Custom intent routing
│   │
│   ├── modules/                # Feature modules
│   │   ├── automation.py       # PC control
│   │   ├── whatsapp.py         # WhatsApp automation
│   │   └── calendar_integration.py  # Google Calendar
│   │
│   ├── database/               # SQLite database
│   │   ├── models.py           # ORM models
│   │   └── db_manager.py       # Database operations
│   │
│   └── utils/                  # Utilities
│       ├── logger.py           # Logging
│       ├── config_loader.py    # Configuration
│       └── helpers.py          # Helper functions
│
└── data/                       # Data storage
    ├── jarvis.db               # SQLite database
    ├── models/                 # AI models
    └── cache/                  # Temporary files
```

---

## 🔧 Troubleshooting

### Ollama Connection Error
```bash
# Make sure Ollama is running
ollama serve

# Test connection
curl http://localhost:11434/api/generate
```

### GPU Not Detected
```bash
# Check CUDA
python -c "import torch; print(torch.cuda.is_available())"

# If False, reinstall PyTorch with CUDA
pip uninstall torch torchvision torchaudio
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Microphone Not Working
```bash
# Test microphone
python -c "import pyaudio; p = pyaudio.PyAudio(); print(p.get_default_input_device_info())"
```

### Whisper Model Download
```bash
# Models download automatically on first run
# If download fails, manually download from:
# https://huggingface.co/guillaumekln/faster-whisper-base.en
```

---

## 📊 Performance

### Recommended Specs
- **CPU**: Intel i5 / AMD Ryzen 5 or better
- **RAM**: 16GB minimum
- **GPU**: NVIDIA GTX 1060 (6GB VRAM) or better
- **Storage**: 10GB free space

### Latency Benchmarks (with GPU)
- **Wake word detection**: <100ms
- **Speech-to-Text**: 0.5-2s (depending on model)
- **LLM reasoning**: 1-3s (Qwen 7B)
- **Text-to-Speech**: 0.5-1s
- **Total response time**: ~2-6s

---

## 🛡️ Security

- ✅ **100% Local**: No data sent to cloud
- ✅ **Encrypted Storage**: Tokens and credentials encrypted
- ✅ **Safe Mode**: Dangerous commands blocked by default
- ✅ **App Whitelist**: Control which apps can be accessed

---

## 🧪 Testing

```bash
# Run tests
pytest tests/

# Test individual components
python -c "from src.core.stt_engine import STTEngine; stt = STTEngine(); print('STT OK')"
python -c "from src.core.tts_engine import TTSEngine; tts = TTSEngine(); tts.speak('Test'); print('TTS OK')"
```

---

## 📝 Development

### Adding New Tools

1. **Create function in module**:
```python
def my_new_tool(param1: str) -> Dict[str, Any]:
    return {"success": True, "result": "done"}
```

2. **Register in main.py**:
```python
self.router.register_tool(
    name="my_tool",
    description="What this tool does",
    category="automation",
    parameters={"param1": {"type": "string", "required": True}},
    function=my_new_tool,
)
```

3. **LLM will automatically use it!**

---

## 🤝 Contributing

This is a personal project, but feel free to:
- Report issues
- Suggest features
- Share improvements

---

## 📜 License

MIT License - Feel free to use and modify.

---

## 🙏 Acknowledgments

- **Ollama**: Local LLM inference
- **OpenAI Whisper**: Speech recognition
- **Coqui TTS**: Text-to-speech
- **Picovoice Porcupine**: Wake word detection
- **Selenium**: Browser automation

---

## 📞 Support

If you encounter issues:
1. Check logs in `data/jarvis.log`
2. Verify all dependencies installed
3. Ensure Ollama is running
4. Check GPU availability

---

**Built with ❤️ for fully local AI autonomy**

*"Sometimes you gotta run before you can walk."* - Tony Stark
#   J A R V I S - A I  
 