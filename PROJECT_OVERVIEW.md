# 🤖 JARVIS AI Assistant - Project Overview

## 📋 Executive Summary

**JARVIS** is a fully local, GPU-accelerated, voice-controlled AI assistant built with Python. It runs 100% on your PC with zero cloud dependencies, providing Iron-Man-style intelligent assistance.

---

## 🏗️ Project Structure

```
jarvis-ai/
│
├── 📄 main.py                          # Main entry point
├── 📄 config.yaml                      # Configuration
├── 📄 requirements.txt                 # Dependencies
├── 📄 setup.py                         # Package setup
├── 📄 check_setup.py                   # Setup verification script
│
├── 📄 README.md                        # Main documentation
├── 📄 SETUP_GUIDE.md                   # Detailed setup instructions
├── 📄 PROJECT_OVERVIEW.md              # This file
│
├── 📁 src/                             # Source code
│   ├── 📁 core/                        # Core AI components
│   │   ├── llm_manager.py              # Ollama + Qwen LLM
│   │   ├── stt_engine.py               # Whisper Speech-to-Text
│   │   ├── tts_engine.py               # Coqui Text-to-Speech
│   │   ├── wake_word.py                # Porcupine wake word detection
│   │   └── intent_router.py            # Custom intent routing (NO frameworks)
│   │
│   ├── 📁 modules/                     # Feature modules
│   │   ├── automation.py               # PC control & automation
│   │   ├── whatsapp.py                 # WhatsApp automation
│   │   └── calendar_integration.py     # Google Calendar integration
│   │
│   ├── 📁 database/                    # Database layer
│   │   ├── models.py                   # SQLAlchemy ORM models
│   │   └── db_manager.py               # Database operations
│   │
│   ├── 📁 utils/                       # Utilities
│   │   ├── logger.py                   # Colored logging
│   │   ├── config_loader.py            # Configuration management
│   │   └── helpers.py                  # Helper functions
│   │
│   └── 📁 ui/                          # UI components (future)
│       ├── main_window.py              # PyQt6 main window
│       └── qml/                        # QML components
│
├── 📁 data/                            # Data storage
│   ├── jarvis.db                       # SQLite database
│   ├── jarvis.log                      # Application logs
│   ├── models/                         # Downloaded AI models
│   ├── voices/                         # TTS voice models
│   └── cache/                          # Temporary files
│
└── 📁 tests/                           # Unit tests
    └── test_*.py                       # Test files
```

---

## 🎯 Core Components

### 1. **LLM Manager** ([src/core/llm_manager.py](src/core/llm_manager.py))
- **Technology**: Ollama + Qwen 2.5
- **Purpose**: Main reasoning engine
- **Features**:
  - Custom tool calling (NO LangChain)
  - Conversation context management
  - Tool execution and routing
  - Local inference (no API calls)

### 2. **Speech-to-Text** ([src/core/stt_engine.py](src/core/stt_engine.py))
- **Technology**: Faster Whisper with GPU
- **Purpose**: Convert voice to text
- **Features**:
  - Real-time transcription
  - VAD (Voice Activity Detection)
  - Multiple model sizes
  - GPU acceleration

### 3. **Text-to-Speech** ([src/core/tts_engine.py](src/core/tts_engine.py))
- **Technology**: Coqui TTS
- **Purpose**: Generate robotic voice responses
- **Features**:
  - Multiple voice options
  - Speed control
  - GPU acceleration
  - Robotic effects

### 4. **Wake Word Detection** ([src/core/wake_word.py](src/core/wake_word.py))
- **Technology**: Picovoice Porcupine
- **Purpose**: Detect "Jarvis" wake word
- **Features**:
  - Local processing
  - Adjustable sensitivity
  - Low latency (<100ms)
  - Always listening mode

### 5. **Intent Router** ([src/core/intent_router.py](src/core/intent_router.py))
- **Technology**: Custom Python (NO frameworks)
- **Purpose**: Route commands to appropriate tools
- **Features**:
  - Tool registration system
  - Parameter validation
  - Confirmation requirements
  - Category-based organization

---

## 🛠️ Modules

### 1. **PC Automation** ([src/modules/automation.py](src/modules/automation.py))
**Capabilities:**
- Open/close applications
- Window management (minimize, maximize)
- Keyboard/mouse automation
- System commands execution
- Performance monitoring

**Example Commands:**
```
"Open Chrome"
"Close Spotify"
"What's the system performance?"
```

### 2. **WhatsApp Automation** ([src/modules/whatsapp.py](src/modules/whatsapp.py))
**Capabilities:**
- Send messages to contacts
- Read unread messages
- Get recent messages
- Persistent session (no repeated QR scan)

**Example Commands:**
```
"Send a message to John saying Hello"
"Read my WhatsApp messages"
```

### 3. **Calendar Integration** ([src/modules/calendar_integration.py](src/modules/calendar_integration.py))
**Capabilities:**
- View today's schedule
- Get upcoming events
- Add new events
- Find free time slots

**Example Commands:**
```
"What's my schedule today?"
"Show upcoming events"
"Find free time tomorrow"
```

---

## 💾 Database Schema

**SQLite Database** with SQLAlchemy ORM:

### Tables:
1. **users** - User profiles
2. **command_history** - Voice command logs
3. **tasks** - Tasks and reminders
4. **mood_entries** - Mood tracking
5. **integrations** - Service credentials (encrypted)
6. **app_usage** - Application usage tracking
7. **notifications** - System notifications
8. **conversation_context** - Multi-turn dialogues
9. **scheduled_jobs** - Background tasks
10. **system_metrics** - Performance data

---

## 🔧 Configuration

### Main Config ([config.yaml](config.yaml))
```yaml
# LLM Settings
llm:
  model: "qwen2.5:7b"
  temperature: 0.7
  gpu_layers: -1

# STT Settings
stt:
  model: "base.en"
  device: "cuda"

# TTS Settings
tts:
  model: "tts_models/en/vctk/vits"
  speaker: "p326"
  device: "cuda"

# Wake Word
wake_word:
  keyword: "jarvis"
  sensitivity: 0.5
```

### Environment Variables ([.env](file:///.env))
```ini
PORCUPINE_ACCESS_KEY=your_key
GOOGLE_CLIENT_ID=your_id
GOOGLE_CLIENT_SECRET=your_secret
```

---

## 🚀 Execution Flow

### Voice Command Pipeline:

```
1. 🎤 Wake Word Detection (Porcupine)
   └─> "Jarvis" detected

2. 🎙️ Speech-to-Text (Whisper)
   └─> Audio → Text transcription

3. 🧠 LLM Processing (Qwen)
   └─> Understand intent + select tool

4. 🛠️ Tool Execution (Router)
   └─> Execute appropriate function

5. 🔊 Text-to-Speech (Coqui TTS)
   └─> Speak response

6. 💾 Database Logging
   └─> Store command + result
```

**Total Latency:** ~2-6 seconds (with GPU)

---

## 📊 Technology Stack

| Layer | Technology |
|-------|------------|
| **LLM** | Ollama + Qwen 2.5 |
| **STT** | Faster Whisper |
| **TTS** | Coqui TTS |
| **Wake Word** | Porcupine |
| **Database** | SQLite + SQLAlchemy |
| **Automation** | pyautogui, win32api |
| **Browser** | Selenium |
| **Calendar** | Google Calendar API |
| **UI** | PyQt6 + QML (future) |
| **Language** | Python 3.10+ |
| **GPU** | CUDA 11.8+ |

---

## 🎮 Usage Modes

### 1. Voice Mode (Default)
```bash
python main.py
```
- Always listening for "Jarvis"
- Hands-free operation
- Background operation

### 2. Interactive Mode
```bash
python main.py -i
```
- Text-based commands
- No wake word needed
- Ideal for testing

---

## 🔐 Security Features

1. **100% Local Processing**
   - No cloud API calls
   - All data stays on your PC

2. **Encrypted Storage**
   - Credentials encrypted with Fernet
   - Secure token storage

3. **Safe Mode**
   - Dangerous commands blocked
   - Confirmation for risky actions
   - App whitelist/blacklist

4. **Access Control**
   - User authentication
   - Permission-based actions
   - Audit logging

---

## 📈 Performance Metrics

### With GPU (GTX 1060+):
- Wake word detection: **<100ms**
- Speech-to-text: **0.5-2s**
- LLM inference: **1-3s**
- Text-to-speech: **0.5-1s**
- **Total: ~2-6s** per command

### Without GPU (CPU only):
- Wake word detection: **<100ms**
- Speech-to-text: **3-8s**
- LLM inference: **5-15s**
- Text-to-speech: **2-5s**
- **Total: ~10-30s** per command

---

## 🔮 Future Enhancements

### Planned Features:
- [ ] PyQt6 Iron-Man themed UI
- [ ] Email integration
- [ ] Weather and news
- [ ] Smart home control
- [ ] Focus mode with app blocking
- [ ] Mood tracking visualization
- [ ] Voice cloning for personalized TTS
- [ ] Multi-user support
- [ ] Mobile app companion

### Advanced Features:
- [ ] Vector database for long-term memory
- [ ] Fine-tuned wake word model
- [ ] Custom voice commands
- [ ] Plugin system
- [ ] API server mode
- [ ] Docker deployment

---

## 📝 Development Guidelines

### Adding New Tools:

1. **Create function in module:**
```python
def my_tool(param: str) -> Dict[str, Any]:
    """Tool description."""
    return {"success": True, "result": "done"}
```

2. **Register in main.py:**
```python
self.router.register_tool(
    name="my_tool",
    description="What it does",
    category="automation",
    parameters={"param": {"type": "string", "required": True}},
    function=my_tool
)
```

3. **LLM automatically uses it!**

### Code Style:
- **Clean Architecture**: Separation of concerns
- **OOP**: Class-based design
- **SOLID Principles**: Maintainable code
- **Type Hints**: All functions typed
- **Docstrings**: Comprehensive documentation
- **Logging**: Extensive debug info

---

## 🧪 Testing

```bash
# Verify setup
python check_setup.py

# Run tests
pytest tests/

# Test individual components
python -c "from src.core.stt_engine import STTEngine; print('STT OK')"
python -c "from src.core.tts_engine import TTSEngine; print('TTS OK')"
python -c "from src.core.llm_manager import LLMManager; print('LLM OK')"
```

---

## 📚 Documentation Files

1. **[README.md](README.md)** - Quick start and features
2. **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Detailed setup instructions
3. **[PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)** - This file
4. **[config.yaml](config.yaml)** - Configuration reference
5. **Code docstrings** - Inline documentation

---

## 🤝 Contributing

This is a personal project template. Feel free to:
- Fork and customize
- Report issues
- Suggest improvements
- Share your modifications

---

## 📄 License

MIT License - Free to use and modify

---

## 🎓 Learning Resources

- **Ollama**: [ollama.ai/docs](https://ollama.ai/docs)
- **Whisper**: [github.com/openai/whisper](https://github.com/openai/whisper)
- **Coqui TTS**: [docs.coqui.ai](https://docs.coqui.ai)
- **Porcupine**: [picovoice.ai/docs](https://picovoice.ai/docs)
- **SQLAlchemy**: [sqlalchemy.org](https://sqlalchemy.org)

---

## 💡 Key Design Decisions

1. **No LangChain/LangGraph**
   - Custom tool routing for full control
   - Simpler debugging and maintenance
   - No external framework dependencies

2. **100% Local**
   - Privacy-first approach
   - No internet required (after setup)
   - Full data ownership

3. **GPU-First**
   - Optimized for CUDA acceleration
   - Significant performance gains
   - Falls back to CPU gracefully

4. **Modular Architecture**
   - Easy to extend
   - Component isolation
   - Clean interfaces

---

## 📞 Support

For issues or questions:
1. Check [SETUP_GUIDE.md](SETUP_GUIDE.md)
2. Review logs in `data/jarvis.log`
3. Run `python check_setup.py`
4. Check individual component initialization

---

**Built with ❤️ for local AI autonomy**

*"Sir, I have isolated the anomaly. It's coming from the arc reactor."* - JARVIS
