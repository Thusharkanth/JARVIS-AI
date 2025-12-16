"""
Wake Word Detection for JARVIS.
Uses Porcupine for local "Jarvis" wake word detection.
"""
import struct
import pvporcupine
import pyaudio
from typing import Callable, Optional

from ..utils.logger import logger
from ..utils.config_loader import get_config


class WakeWordDetector:
    """Detects "Jarvis" wake word using Porcupine."""

    def __init__(self, on_wake_word: Optional[Callable] = None):
        """
        Initialize wake word detector.

        Args:
            on_wake_word: Callback function when wake word is detected
        """
        self.config = get_config()
        self.on_wake_word = on_wake_word

        # Get configuration
        access_key = self.config.get_env("PORCUPINE_ACCESS_KEY")
        self.keyword = self.config.get("wake_word.keyword", "jarvis")
        self.sensitivity = self.config.get("wake_word.sensitivity", 0.5)

        if not access_key:
            logger.error(
                "Porcupine access key not found. Get one from https://console.picovoice.ai/"
            )
            raise ValueError("PORCUPINE_ACCESS_KEY not set in .env file")

        logger.info(f"Initializing wake word detector: '{self.keyword}'")

        try:
            # Initialize Porcupine
            # For "jarvis", you need to create a custom wake word at picovoice.ai
            # Or use built-in keywords like "jarvis", "alexa", "computer", etc.

            keywords = ["jarvis"]  # Built-in Porcupine keywords

            self.porcupine = pvporcupine.create(
                access_key=access_key,
                keywords=keywords,
                sensitivities=[self.sensitivity],
            )

            logger.info(
                f"Porcupine initialized (version: {self.porcupine.version}, frame_length: {self.porcupine.frame_length})"
            )

        except Exception as e:
            logger.error(f"Failed to initialize Porcupine: {e}")
            raise

        # PyAudio instance
        self.audio = pyaudio.PyAudio()
        self.stream = None
        self.is_listening = False

    def start(self) -> None:
        """Start listening for wake word."""
        if self.is_listening:
            logger.warning("Wake word detector already running")
            return

        try:
            logger.info("Starting wake word detection...")

            # Open audio stream
            self.stream = self.audio.open(
                rate=self.porcupine.sample_rate,
                channels=1,
                format=pyaudio.paInt16,
                input=True,
                frames_per_buffer=self.porcupine.frame_length,
            )

            self.is_listening = True

            logger.info(f"Listening for '{self.keyword}'... (Say '{self.keyword}' to activate)")

            # Listen loop
            while self.is_listening:
                try:
                    # Read audio frame
                    pcm = self.stream.read(
                        self.porcupine.frame_length, exception_on_overflow=False
                    )

                    # Unpack audio data
                    pcm = struct.unpack_from(
                        "h" * self.porcupine.frame_length, pcm
                    )

                    # Process frame
                    keyword_index = self.porcupine.process(pcm)

                    # Wake word detected
                    if keyword_index >= 0:
                        logger.info(f"Wake word '{self.keyword}' detected!")

                        # Call callback
                        if self.on_wake_word:
                            self.on_wake_word()

                except IOError as e:
                    # Handle audio errors gracefully
                    logger.debug(f"Audio read error (continuing): {e}")
                    continue

        except KeyboardInterrupt:
            logger.info("Wake word detection stopped by user")
        except Exception as e:
            logger.error(f"Wake word detection error: {e}")
        finally:
            self.stop()

    def stop(self) -> None:
        """Stop listening for wake word."""
        if not self.is_listening:
            return

        logger.info("Stopping wake word detection...")
        self.is_listening = False

        if self.stream:
            try:
                self.stream.stop_stream()
                self.stream.close()
            except Exception as e:
                logger.error(f"Error closing audio stream: {e}")

        logger.info("Wake word detection stopped")

    def set_sensitivity(self, sensitivity: float) -> None:
        """
        Set wake word sensitivity.

        Args:
            sensitivity: Value between 0.0 and 1.0
                        0.0 = less sensitive (fewer false positives)
                        1.0 = more sensitive (more false positives)
        """
        if 0.0 <= sensitivity <= 1.0:
            self.sensitivity = sensitivity
            logger.info(f"Wake word sensitivity set to: {sensitivity}")

            # Reinitialize Porcupine with new sensitivity
            if self.is_listening:
                logger.warning("Restart wake word detection to apply new sensitivity")
        else:
            logger.warning(f"Invalid sensitivity: {sensitivity}. Must be between 0.0 and 1.0")

    def cleanup(self) -> None:
        """Cleanup resources."""
        try:
            self.stop()

            if self.porcupine:
                self.porcupine.delete()

            self.audio.terminate()

            logger.debug("Wake word detector cleaned up")

        except Exception as e:
            logger.error(f"Cleanup error: {e}")

    def __del__(self):
        """Destructor."""
        self.cleanup()


class WakeWordManager:
    """Manages wake word detection lifecycle."""

    def __init__(self):
        """Initialize wake word manager."""
        self.detector: Optional[WakeWordDetector] = None
        self.callbacks = []

    def register_callback(self, callback: Callable) -> None:
        """
        Register callback for wake word detection.

        Args:
            callback: Function to call when wake word is detected
        """
        self.callbacks.append(callback)

    def _on_wake_word(self) -> None:
        """Internal wake word callback that notifies all registered callbacks."""
        for callback in self.callbacks:
            try:
                callback()
            except Exception as e:
                logger.error(f"Wake word callback error: {e}")

    def start_detection(self) -> None:
        """Start wake word detection with registered callbacks."""
        if self.detector:
            logger.warning("Wake word detection already started")
            return

        self.detector = WakeWordDetector(on_wake_word=self._on_wake_word)

        # Start in background thread
        import threading
        thread = threading.Thread(target=self.detector.start, daemon=True)
        thread.start()

        logger.info("Wake word manager started")

    def stop_detection(self) -> None:
        """Stop wake word detection."""
        if self.detector:
            self.detector.stop()
            self.detector = None
            logger.info("Wake word manager stopped")

    def is_running(self) -> bool:
        """Check if detection is running."""
        return self.detector is not None and self.detector.is_listening
