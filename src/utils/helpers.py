"""
Helper utilities for JARVIS.
"""
import os
import json
import hashlib
from pathlib import Path
from typing import Any, Dict, Optional
from datetime import datetime, timedelta
from cryptography.fernet import Fernet


class EncryptionHelper:
    """Handle encryption/decryption of sensitive data."""

    def __init__(self, key_path: str = "data/.secret_key"):
        """
        Initialize encryption helper.

        Args:
            key_path: Path to encryption key file
        """
        self.key_path = Path(key_path)
        self.key = self._load_or_create_key()
        self.cipher = Fernet(self.key)

    def _load_or_create_key(self) -> bytes:
        """Load existing key or create new one."""
        if self.key_path.exists():
            with open(self.key_path, "rb") as f:
                return f.read()
        else:
            # Generate new key
            key = Fernet.generate_key()
            self.key_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.key_path, "wb") as f:
                f.write(key)
            # Make key file read-only
            os.chmod(self.key_path, 0o600)
            return key

    def encrypt(self, data: str) -> str:
        """Encrypt string data."""
        if not data:
            return ""
        encrypted = self.cipher.encrypt(data.encode())
        return encrypted.decode()

    def decrypt(self, encrypted_data: str) -> str:
        """Decrypt encrypted data."""
        if not encrypted_data:
            return ""
        decrypted = self.cipher.decrypt(encrypted_data.encode())
        return decrypted.decode()


class TimeHelper:
    """Time and date utilities."""

    @staticmethod
    def format_duration(seconds: float) -> str:
        """
        Format duration in human-readable format.

        Args:
            seconds: Duration in seconds

        Returns:
            Formatted string (e.g., "2h 30m", "45s")
        """
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            minutes = int(seconds / 60)
            secs = int(seconds % 60)
            return f"{minutes}m {secs}s"
        else:
            hours = int(seconds / 3600)
            minutes = int((seconds % 3600) / 60)
            return f"{hours}h {minutes}m"

    @staticmethod
    def get_time_of_day() -> str:
        """Get current time of day (morning, afternoon, evening, night)."""
        hour = datetime.now().hour
        if 5 <= hour < 12:
            return "morning"
        elif 12 <= hour < 17:
            return "afternoon"
        elif 17 <= hour < 21:
            return "evening"
        else:
            return "night"

    @staticmethod
    def parse_relative_time(text: str) -> Optional[datetime]:
        """
        Parse relative time expressions.

        Args:
            text: Text like "in 5 minutes", "tomorrow at 3pm", "next week"

        Returns:
            datetime object or None
        """
        now = datetime.now()
        text = text.lower().strip()

        # Simple cases
        if "now" in text:
            return now
        elif "tomorrow" in text:
            return now + timedelta(days=1)
        elif "next week" in text:
            return now + timedelta(weeks=1)

        # Parse "in X minutes/hours/days"
        if text.startswith("in "):
            parts = text[3:].split()
            if len(parts) >= 2:
                try:
                    amount = int(parts[0])
                    unit = parts[1].lower()

                    if "minute" in unit:
                        return now + timedelta(minutes=amount)
                    elif "hour" in unit:
                        return now + timedelta(hours=amount)
                    elif "day" in unit:
                        return now + timedelta(days=amount)
                except ValueError:
                    pass

        return None


class FileHelper:
    """File and path utilities."""

    @staticmethod
    def ensure_dir(path: str) -> Path:
        """Ensure directory exists."""
        p = Path(path)
        p.mkdir(parents=True, exist_ok=True)
        return p

    @staticmethod
    def get_file_hash(file_path: str) -> str:
        """Calculate MD5 hash of file."""
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()

    @staticmethod
    def load_json(file_path: str, default: Any = None) -> Any:
        """Load JSON file with error handling."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return default

    @staticmethod
    def save_json(file_path: str, data: Any, indent: int = 2) -> bool:
        """Save data to JSON file."""
        try:
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=indent)
            return True
        except Exception:
            return False


class TextHelper:
    """Text processing utilities."""

    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text."""
        if not text:
            return ""
        # Remove extra whitespace
        text = " ".join(text.split())
        return text.strip()

    @staticmethod
    def truncate(text: str, max_length: int = 100, suffix: str = "...") -> str:
        """Truncate text to max length."""
        if len(text) <= max_length:
            return text
        return text[: max_length - len(suffix)] + suffix

    @staticmethod
    def extract_intent_entities(text: str) -> Dict[str, Any]:
        """
        Simple keyword-based intent extraction.
        (Will be replaced by LLM-based extraction in production)

        Args:
            text: User command text

        Returns:
            Dict with intent and entities
        """
        text_lower = text.lower()

        # Define intent patterns
        intents = {
            "open_app": ["open", "launch", "start", "run"],
            "close_app": ["close", "quit", "exit", "kill"],
            "send_message": ["send", "message", "text", "whatsapp"],
            "read_message": ["read", "check", "show messages"],
            "calendar": ["calendar", "schedule", "meeting", "event"],
            "task": ["task", "todo", "remind", "reminder"],
            "weather": ["weather", "temperature", "forecast"],
            "system": ["system", "cpu", "memory", "performance"],
            "focus": ["focus", "concentrate", "block", "distraction"],
            "mood": ["mood", "feeling", "sentiment"],
        }

        # Find matching intent
        detected_intent = "unknown"
        for intent, keywords in intents.items():
            if any(keyword in text_lower for keyword in keywords):
                detected_intent = intent
                break

        return {"intent": detected_intent, "text": text, "raw_text": text}


class GPUHelper:
    """GPU utility functions."""

    @staticmethod
    def is_cuda_available() -> bool:
        """Check if CUDA is available."""
        try:
            import torch
            return torch.cuda.is_available()
        except ImportError:
            return False

    @staticmethod
    def get_gpu_info() -> Dict[str, Any]:
        """Get GPU information."""
        info = {"available": False, "name": None, "memory_total": 0, "memory_free": 0}

        try:
            import torch

            if torch.cuda.is_available():
                info["available"] = True
                info["name"] = torch.cuda.get_device_name(0)
                info["memory_total"] = torch.cuda.get_device_properties(
                    0
                ).total_memory / (1024**3)  # GB
                info["memory_free"] = (
                    torch.cuda.memory_reserved(0) - torch.cuda.memory_allocated(0)
                ) / (1024**3)
        except Exception:
            pass

        return info

    @staticmethod
    def get_optimal_device() -> str:
        """Get optimal device (cuda or cpu)."""
        try:
            import torch

            return "cuda" if torch.cuda.is_available() else "cpu"
        except ImportError:
            return "cpu"
