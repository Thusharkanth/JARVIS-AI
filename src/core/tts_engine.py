"""
Text-to-Speech Engine for JARVIS.
Uses Coqui TTS with GPU acceleration for robotic voice.
"""
import os
import numpy as np
import soundfile as sf
from TTS.api import TTS
from typing import Optional
import pyaudio

from ..utils.logger import logger
from ..utils.config_loader import get_config
from ..utils.helpers import GPUHelper


class TTSEngine:
    """GPU-accelerated Text-to-Speech using Coqui TTS."""

    def __init__(self):
        """Initialize TTS engine."""
        self.config = get_config()

        # Get configuration
        model_name = self.config.get("tts.model", "tts_models/en/vctk/vits")
        self.speaker = self.config.get("tts.speaker", "p326")
        self.speed = self.config.get("tts.speed", 1.1)
        self.device = self.config.get("tts.device", "cuda")
        use_gpu = self.config.get("tts.use_gpu", True)

        # Check GPU availability
        if use_gpu and self.device == "cuda" and not GPUHelper.is_cuda_available():
            logger.warning("CUDA not available, falling back to CPU for TTS")
            self.device = "cpu"
            use_gpu = False

        logger.info(f"Loading TTS model: {model_name} on {self.device}")

        try:
            # Initialize TTS
            self.tts = TTS(model_name=model_name, gpu=use_gpu)

            # List available speakers
            if hasattr(self.tts, "speakers") and self.tts.speakers:
                logger.info(f"Available speakers: {self.tts.speakers}")
            else:
                self.speaker = None
                logger.info("Model does not support multiple speakers")

            logger.info("TTS engine initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize TTS: {e}")
            raise

        # PyAudio for playback
        self.audio = pyaudio.PyAudio()

        # Cache directory
        self.cache_dir = "data/cache"
        os.makedirs(self.cache_dir, exist_ok=True)

    def synthesize(
        self, text: str, output_path: Optional[str] = None
    ) -> Optional[str]:
        """
        Synthesize speech from text.

        Args:
            text: Text to synthesize
            output_path: Optional path to save audio file

        Returns:
            Path to generated audio file
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for TTS")
            return None

        try:
            logger.debug(f"Synthesizing: {text}")

            # Generate output path if not provided
            if output_path is None:
                import hashlib
                text_hash = hashlib.md5(text.encode()).hexdigest()[:8]
                output_path = os.path.join(self.cache_dir, f"tts_{text_hash}.wav")

            # Synthesize
            if self.speaker:
                self.tts.tts_to_file(
                    text=text, speaker=self.speaker, file_path=output_path, speed=self.speed
                )
            else:
                self.tts.tts_to_file(text=text, file_path=output_path, speed=self.speed)

            logger.debug(f"Audio saved to: {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"TTS synthesis error: {e}")
            return None

    def speak(self, text: str, async_mode: bool = False) -> bool:
        """
        Speak text immediately.

        Args:
            text: Text to speak
            async_mode: If True, return immediately without waiting

        Returns:
            Success status
        """
        try:
            # Synthesize audio
            audio_path = self.synthesize(text)

            if not audio_path or not os.path.exists(audio_path):
                return False

            # Play audio
            if async_mode:
                # Play in background (could use threading)
                import threading
                thread = threading.Thread(target=self._play_audio_file, args=(audio_path,))
                thread.daemon = True
                thread.start()
            else:
                # Play synchronously
                self._play_audio_file(audio_path)

            return True

        except Exception as e:
            logger.error(f"Speak error: {e}")
            return False

    def _play_audio_file(self, audio_path: str) -> None:
        """
        Play audio file using PyAudio.

        Args:
            audio_path: Path to audio file
        """
        try:
            # Load audio file
            data, sample_rate = sf.read(audio_path)

            # Convert to int16
            if data.dtype == np.float32 or data.dtype == np.float64:
                data = (data * 32767).astype(np.int16)

            # Open stream
            stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=1 if len(data.shape) == 1 else data.shape[1],
                rate=sample_rate,
                output=True,
            )

            # Play audio
            chunk_size = 1024
            for i in range(0, len(data), chunk_size):
                chunk = data[i : i + chunk_size]
                stream.write(chunk.tobytes())

            # Cleanup
            stream.stop_stream()
            stream.close()

        except Exception as e:
            logger.error(f"Audio playback error: {e}")

    def apply_robotic_effect(self, audio_path: str, output_path: str = None) -> str:
        """
        Apply robotic effect to audio (optional post-processing).

        Args:
            audio_path: Input audio path
            output_path: Output audio path

        Returns:
            Path to processed audio
        """
        try:
            import scipy.signal as signal

            # Load audio
            data, sample_rate = sf.read(audio_path)

            # Apply simple robotic effect (can be enhanced)
            # 1. Reduce dynamic range
            data = np.tanh(data * 2)

            # 2. Add slight distortion
            data = data + 0.1 * np.sin(2 * np.pi * 100 * np.arange(len(data)) / sample_rate)

            # 3. Normalize
            data = data / np.max(np.abs(data))

            # Save
            if output_path is None:
                output_path = audio_path.replace(".wav", "_robotic.wav")

            sf.write(output_path, data, sample_rate)

            logger.debug(f"Robotic effect applied: {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"Robotic effect error: {e}")
            return audio_path

    def change_speaker(self, speaker_name: str) -> bool:
        """
        Change TTS speaker voice.

        Args:
            speaker_name: Speaker identifier

        Returns:
            Success status
        """
        if hasattr(self.tts, "speakers") and speaker_name in self.tts.speakers:
            self.speaker = speaker_name
            logger.info(f"Speaker changed to: {speaker_name}")
            return True
        else:
            logger.warning(f"Speaker '{speaker_name}' not available")
            return False

    def list_speakers(self) -> list:
        """Get list of available speakers."""
        if hasattr(self.tts, "speakers") and self.tts.speakers:
            return self.tts.speakers
        return []

    def set_speed(self, speed: float) -> None:
        """
        Set speech speed.

        Args:
            speed: Speed multiplier (0.5 = slower, 2.0 = faster)
        """
        if 0.5 <= speed <= 2.0:
            self.speed = speed
            logger.info(f"TTS speed set to: {speed}x")
        else:
            logger.warning(f"Invalid speed: {speed}. Must be between 0.5 and 2.0")

    def cleanup(self) -> None:
        """Cleanup resources."""
        try:
            self.audio.terminate()
            logger.debug("TTS engine cleaned up")
        except Exception as e:
            logger.error(f"TTS cleanup error: {e}")

    def __del__(self):
        """Destructor."""
        self.cleanup()


class TTSQueue:
    """Queue for managing multiple TTS requests."""

    def __init__(self, tts_engine: TTSEngine):
        """
        Initialize TTS queue.

        Args:
            tts_engine: TTS engine instance
        """
        self.tts = tts_engine
        self.queue = []
        self.is_speaking = False

    def add(self, text: str, priority: int = 0) -> None:
        """
        Add text to speech queue.

        Args:
            text: Text to speak
            priority: Higher priority speaks first
        """
        self.queue.append({"text": text, "priority": priority})
        self.queue.sort(key=lambda x: x["priority"], reverse=True)

    def process(self) -> None:
        """Process queue and speak all texts."""
        while self.queue:
            item = self.queue.pop(0)
            self.is_speaking = True
            self.tts.speak(item["text"])
            self.is_speaking = False

    def clear(self) -> None:
        """Clear the queue."""
        self.queue = []

    def is_empty(self) -> bool:
        """Check if queue is empty."""
        return len(self.queue) == 0
