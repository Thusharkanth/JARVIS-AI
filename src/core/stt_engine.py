"""
Speech-to-Text Engine for JARVIS.
Uses Whisper with GPU acceleration.
"""
import io
import wave
import numpy as np
import pyaudio
from faster_whisper import WhisperModel
from typing import Optional

from ..utils.logger import logger
from ..utils.config_loader import get_config
from ..utils.helpers import GPUHelper


class STTEngine:
    """GPU-accelerated Speech-to-Text using Whisper."""

    def __init__(self):
        """Initialize STT engine."""
        self.config = get_config()

        # Get configuration
        model_size = self.config.get("stt.model", "base.en")
        device = self.config.get("stt.device", "cuda")
        compute_type = self.config.get("stt.compute_type", "float16")
        self.language = self.config.get("stt.language", "en")
        self.beam_size = self.config.get("stt.beam_size", 5)
        self.vad_filter = self.config.get("stt.vad_filter", True)

        # Check GPU availability
        if device == "cuda" and not GPUHelper.is_cuda_available():
            logger.warning("CUDA not available, falling back to CPU")
            device = "cpu"
            compute_type = "int8"

        logger.info(f"Loading Whisper model: {model_size} on {device}")

        try:
            # Load Whisper model
            self.model = WhisperModel(
                model_size,
                device=device,
                compute_type=compute_type,
                download_root="data/models",
            )
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise

        # Audio settings
        self.sample_rate = 16000
        self.chunk_size = 1024
        self.channels = 1
        self.format = pyaudio.paInt16

        # PyAudio instance
        self.audio = pyaudio.PyAudio()

    def transcribe_audio_file(self, audio_path: str) -> str:
        """
        Transcribe audio from file.

        Args:
            audio_path: Path to audio file

        Returns:
            Transcribed text
        """
        try:
            segments, info = self.model.transcribe(
                audio_path,
                language=self.language,
                beam_size=self.beam_size,
                vad_filter=self.vad_filter,
            )

            # Combine all segments
            transcription = " ".join([segment.text for segment in segments])

            logger.debug(
                f"Transcription (lang: {info.language}, prob: {info.language_probability:.2f}): {transcription}"
            )

            return transcription.strip()

        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return ""

    def transcribe_audio_data(self, audio_data: bytes) -> str:
        """
        Transcribe audio from raw bytes.

        Args:
            audio_data: Raw audio bytes (16-bit PCM)

        Returns:
            Transcribed text
        """
        try:
            # Convert bytes to numpy array
            audio_np = np.frombuffer(audio_data, dtype=np.int16)

            # Convert to float32 and normalize
            audio_float = audio_np.astype(np.float32) / 32768.0

            # Transcribe
            segments, info = self.model.transcribe(
                audio_float,
                language=self.language,
                beam_size=self.beam_size,
                vad_filter=self.vad_filter,
            )

            transcription = " ".join([segment.text for segment in segments])
            return transcription.strip()

        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return ""

    def listen_and_transcribe(
        self,
        duration: int = 5,
        energy_threshold: int = 300,
        pause_threshold: float = 0.8,
    ) -> str:
        """
        Listen to microphone and transcribe speech.

        Args:
            duration: Max recording duration in seconds
            energy_threshold: Minimum audio energy to detect speech
            pause_threshold: Silence duration to stop recording (seconds)

        Returns:
            Transcribed text
        """
        logger.info(f"Listening for up to {duration} seconds...")

        try:
            # Open microphone stream
            stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size,
            )

            frames = []
            silent_chunks = 0
            max_silent_chunks = int(pause_threshold * self.sample_rate / self.chunk_size)
            max_chunks = int(duration * self.sample_rate / self.chunk_size)

            recording = False

            for _ in range(max_chunks):
                data = stream.read(self.chunk_size, exception_on_overflow=False)
                frames.append(data)

                # Calculate energy
                audio_data = np.frombuffer(data, dtype=np.int16)
                energy = np.abs(audio_data).mean()

                if energy > energy_threshold:
                    recording = True
                    silent_chunks = 0
                elif recording:
                    silent_chunks += 1

                    # Stop if silence detected
                    if silent_chunks > max_silent_chunks:
                        logger.debug("Silence detected, stopping recording")
                        break

            stream.stop_stream()
            stream.close()

            if not recording:
                logger.debug("No speech detected")
                return ""

            # Convert frames to audio data
            audio_data = b"".join(frames)

            # Transcribe
            transcription = self.transcribe_audio_data(audio_data)

            if transcription:
                logger.info(f"Transcribed: {transcription}")

            return transcription

        except Exception as e:
            logger.error(f"Listen error: {e}")
            return ""

    def save_audio_to_file(
        self, audio_data: bytes, file_path: str = "data/cache/recording.wav"
    ) -> None:
        """Save audio data to WAV file."""
        try:
            with wave.open(file_path, "wb") as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(self.audio.get_sample_size(self.format))
                wf.setframerate(self.sample_rate)
                wf.writeframes(audio_data)

            logger.debug(f"Audio saved to {file_path}")
        except Exception as e:
            logger.error(f"Failed to save audio: {e}")

    def calibrate_ambient_noise(self, duration: float = 1.0) -> int:
        """
        Calibrate ambient noise threshold.

        Args:
            duration: Calibration duration in seconds

        Returns:
            Recommended energy threshold
        """
        logger.info("Calibrating ambient noise... Please be quiet.")

        try:
            stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size,
            )

            frames = []
            num_chunks = int(duration * self.sample_rate / self.chunk_size)

            for _ in range(num_chunks):
                data = stream.read(self.chunk_size, exception_on_overflow=False)
                frames.append(data)

            stream.stop_stream()
            stream.close()

            # Calculate average energy
            all_audio = b"".join(frames)
            audio_data = np.frombuffer(all_audio, dtype=np.int16)
            avg_energy = np.abs(audio_data).mean()

            # Set threshold slightly above ambient
            threshold = int(avg_energy * 1.5)

            logger.info(f"Ambient noise threshold set to: {threshold}")
            return threshold

        except Exception as e:
            logger.error(f"Calibration error: {e}")
            return 300  # Default threshold

    def cleanup(self) -> None:
        """Cleanup resources."""
        try:
            self.audio.terminate()
            logger.debug("STT engine cleaned up")
        except Exception as e:
            logger.error(f"Cleanup error: {e}")

    def __del__(self):
        """Destructor."""
        self.cleanup()
