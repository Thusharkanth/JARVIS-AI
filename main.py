"""
JARVIS AI Assistant - Main Entry Point
A fully local, GPU-accelerated, voice-controlled AI assistant.
"""
import sys
import time
import signal
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent))

from src.utils.logger import setup_logger, logger
from src.utils.config_loader import get_config
from src.database.db_manager import DatabaseManager
from src.core.llm_manager import LLMManager
from src.core.stt_engine import STTEngine
from src.core.tts_engine import TTSEngine
from src.core.wake_word import WakeWordManager
from src.core.intent_router import IntentRouter
from src.modules.automation import PCAutomation
from src.modules.whatsapp import WhatsAppAutomation
from src.modules.calendar_integration import CalendarIntegration


class JARVIS:
    """Main JARVIS AI Assistant class."""

    def __init__(self):
        """Initialize JARVIS."""
        print("\n" + "=" * 50)
        print("🤖 JARVIS AI Assistant Initializing...")
        print("=" * 50 + "\n")

        # Load configuration
        self.config = get_config()

        # Setup logger
        log_level = self.config.get("system.log_level", "INFO")
        setup_logger(log_level=log_level)

        logger.info("Starting JARVIS AI Assistant...")

        # Initialize database
        logger.info("Initializing database...")
        self.db = DatabaseManager(self.config.db_path)

        # Get or create user
        self.user = self.db.get_user_by_username("default")
        if not self.user:
            self.user = self.db.create_user("default")
            logger.info(f"Created user: {self.user.username}")

        # Initialize core AI components
        logger.info("Loading AI models (this may take a moment)...")

        try:
            self.llm = LLMManager()
            self.stt = STTEngine()
            self.tts = TTSEngine()
            self.wake_word = WakeWordManager()
        except Exception as e:
            logger.error(f"Failed to initialize AI components: {e}")
            logger.error("Make sure Ollama is running and Whisper models are downloaded")
            sys.exit(1)

        # Initialize intent router
        self.router = IntentRouter()

        # Initialize modules
        logger.info("Loading modules...")
        self.automation = PCAutomation()
        self.whatsapp = WhatsAppAutomation()
        self.calendar = CalendarIntegration()

        # Register tools
        self._register_tools()

        # System state
        self.is_running = False
        self.focus_mode = False

        logger.info("✅ JARVIS initialized successfully!")
        self._greet_user()

    def _register_tools(self) -> None:
        """Register all tools with LLM and router."""
        logger.info("Registering tools...")

        # PC Automation tools
        self.router.register_tool(
            name="open_app",
            description="Opens an application on the PC",
            category="automation",
            parameters={
                "app_name": {"type": "string", "required": True, "description": "Name of the app"}
            },
            function=self.automation.open_app,
        )

        self.router.register_tool(
            name="close_app",
            description="Closes a running application",
            category="automation",
            parameters={
                "app_name": {"type": "string", "required": True, "description": "Name of the app"}
            },
            function=self.automation.close_app,
        )

        self.router.register_tool(
            name="get_system_info",
            description="Gets system performance metrics (CPU, RAM, GPU usage)",
            category="automation",
            parameters={},
            function=self.automation.get_system_info,
        )

        # Communication tools
        self.router.register_tool(
            name="send_whatsapp",
            description="Sends a WhatsApp message to a contact",
            category="communication",
            parameters={
                "contact": {"type": "string", "required": True},
                "message": {"type": "string", "required": True},
            },
            function=self.whatsapp.send_message,
        )

        # Calendar tools
        self.router.register_tool(
            name="get_schedule",
            description="Gets today's calendar schedule",
            category="productivity",
            parameters={},
            function=self.calendar.get_today_schedule,
        )

        self.router.register_tool(
            name="get_upcoming_events",
            description="Gets upcoming calendar events",
            category="productivity",
            parameters={
                "max_results": {"type": "number", "required": False, "default": 5}
            },
            function=self.calendar.get_upcoming_events,
        )

        # Register tools with LLM
        for tool in self.router.get_all_tools():
            self.llm.register_tool(
                name=tool.name,
                description=tool.description,
                parameters=tool.parameters,
                function=tool.function,
            )

        logger.info(f"Registered {len(self.router.tools)} tools")

    def _greet_user(self) -> None:
        """Greet the user."""
        from src.utils.helpers import TimeHelper

        time_of_day = TimeHelper.get_time_of_day()
        greeting = f"Good {time_of_day}. JARVIS is online and ready."

        logger.info(greeting)
        self.tts.speak(greeting)

    def _on_wake_word_detected(self) -> None:
        """Callback when wake word is detected."""
        logger.info("🎙️  Wake word detected - listening...")

        # Acknowledge
        self.tts.speak("Yes?")

        # Listen for command
        command = self.stt.listen_and_transcribe(duration=10)

        if command:
            self.process_command(command)
        else:
            logger.info("No command detected")

    def process_command(self, command: str) -> None:
        """
        Process a voice command.

        Args:
            command: User's voice command
        """
        logger.info(f"📝 Command: {command}")

        # Log command to database
        start_time = time.time()

        try:
            # Use LLM to process command
            result = self.llm.chat(command, use_tools=True)

            execution_time = (time.time() - start_time) * 1000  # ms

            # Speak response
            if result["response"]:
                logger.info(f"🤖 JARVIS: {result['response']}")
                self.tts.speak(result["response"])

            # Log to database
            self.db.log_command(
                user_id=self.user.id,
                command_text=command,
                response_text=result["response"],
                tool_called=result["tool_calls"][0]["tool"] if result["tool_calls"] else None,
                execution_time_ms=execution_time,
                success=result["success"],
            )

        except Exception as e:
            logger.error(f"Error processing command: {e}")
            self.tts.speak("I encountered an error processing that command.")

    def start(self) -> None:
        """Start JARVIS in continuous listening mode."""
        self.is_running = True

        logger.info("\n🚀 JARVIS is now active!")
        logger.info("Say 'Jarvis' to activate voice commands")
        logger.info("Press Ctrl+C to exit\n")

        # Register wake word callback
        self.wake_word.register_callback(self._on_wake_word_detected)

        # Start wake word detection
        self.wake_word.start_detection()

        # Keep main thread alive
        try:
            while self.is_running:
                time.sleep(1)

        except KeyboardInterrupt:
            logger.info("\n🛑 Shutting down JARVIS...")
            self.stop()

    def stop(self) -> None:
        """Stop JARVIS and cleanup resources."""
        self.is_running = False

        logger.info("Cleaning up resources...")

        # Stop wake word detection
        if self.wake_word:
            self.wake_word.stop_detection()

        # Cleanup engines
        if hasattr(self, 'stt'):
            self.stt.cleanup()
        if hasattr(self, 'tts'):
            self.tts.cleanup()

        # Close database
        if hasattr(self, 'db'):
            self.db.close()

        logger.info("✅ JARVIS shutdown complete")

    def interactive_mode(self) -> None:
        """Run in text-based interactive mode (no wake word)."""
        logger.info("\n💬 Interactive Mode - Type your commands")
        logger.info("Type 'exit' or 'quit' to stop\n")

        while True:
            try:
                command = input("You: ").strip()

                if command.lower() in ['exit', 'quit', 'bye']:
                    logger.info("Goodbye!")
                    break

                if command:
                    self.process_command(command)

            except KeyboardInterrupt:
                logger.info("\nGoodbye!")
                break

        self.stop()


def main():
    """Main entry point."""
    # Check command line arguments
    mode = "voice"  # Default mode

    if len(sys.argv) > 1:
        if sys.argv[1] in ['-i', '--interactive']:
            mode = "interactive"
        elif sys.argv[1] in ['-h', '--help']:
            print("""
JARVIS AI Assistant - Usage

python main.py              Start in voice mode (wake word detection)
python main.py -i           Start in interactive text mode
python main.py --help       Show this help message

Voice Mode:
  - Say "Jarvis" to activate
  - Give voice commands
  - Press Ctrl+C to exit

Interactive Mode:
  - Type commands directly
  - No wake word needed
  - Type 'exit' to quit
            """)
            sys.exit(0)

    # Initialize JARVIS
    try:
        jarvis = JARVIS()

        # Register signal handlers
        def signal_handler(sig, frame):
            logger.info("\n🛑 Interrupt received, shutting down...")
            jarvis.stop()
            sys.exit(0)

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

        # Start in appropriate mode
        if mode == "interactive":
            jarvis.interactive_mode()
        else:
            jarvis.start()

    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
