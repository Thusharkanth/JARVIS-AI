"""
Configuration loader for JARVIS.
Loads settings from config.yaml and .env files.
"""
import os
from pathlib import Path
from typing import Any, Dict
import yaml
from dotenv import load_dotenv


class ConfigLoader:
    """Loads and manages JARVIS configuration."""

    def __init__(self, config_path: str = "config.yaml", env_path: str = ".env"):
        """
        Initialize configuration loader.

        Args:
            config_path: Path to config.yaml
            env_path: Path to .env file
        """
        self.config_path = Path(config_path)
        self.env_path = Path(env_path)
        self.config: Dict[str, Any] = {}

        self.load()

    def load(self) -> None:
        """Load configuration from files."""
        # Load environment variables
        if self.env_path.exists():
            load_dotenv(self.env_path)

        # Load YAML config
        if self.config_path.exists():
            with open(self.config_path, "r", encoding="utf-8") as f:
                self.config = yaml.safe_load(f) or {}
        else:
            raise FileNotFoundError(f"Config file not found: {self.config_path}")

        # Override with environment variables where applicable
        self._apply_env_overrides()

    def _apply_env_overrides(self) -> None:
        """Apply environment variable overrides to config."""
        # Wake word access key
        if os.getenv("PORCUPINE_ACCESS_KEY"):
            self.config["wake_word"]["access_key"] = os.getenv("PORCUPINE_ACCESS_KEY")

        # Debug mode
        if os.getenv("DEBUG"):
            self.config["system"]["debug_mode"] = (
                os.getenv("DEBUG").lower() == "true"
            )

        # Log level
        if os.getenv("LOG_LEVEL"):
            self.config["system"]["log_level"] = os.getenv("LOG_LEVEL")

    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation.

        Args:
            key_path: Path to config value (e.g., "llm.model")
            default: Default value if key not found

        Returns:
            Configuration value or default

        Example:
            config.get("llm.model")  # Returns "qwen2.5:7b"
        """
        keys = key_path.split(".")
        value = self.config

        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
                if value is None:
                    return default
            else:
                return default

        return value

    def set(self, key_path: str, value: Any) -> None:
        """
        Set configuration value using dot notation.

        Args:
            key_path: Path to config value (e.g., "llm.temperature")
            value: Value to set
        """
        keys = key_path.split(".")
        config = self.config

        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]

        config[keys[-1]] = value

    def save(self) -> None:
        """Save current configuration to file."""
        with open(self.config_path, "w", encoding="utf-8") as f:
            yaml.dump(self.config, f, default_flow_style=False, sort_keys=False)

    def reload(self) -> None:
        """Reload configuration from files."""
        self.load()

    def get_env(self, key: str, default: str = None) -> str:
        """
        Get environment variable.

        Args:
            key: Environment variable name
            default: Default value if not found

        Returns:
            Environment variable value or default
        """
        return os.getenv(key, default)

    # Convenience methods for common config access

    @property
    def llm_config(self) -> Dict[str, Any]:
        """Get LLM configuration."""
        return self.config.get("llm", {})

    @property
    def stt_config(self) -> Dict[str, Any]:
        """Get STT configuration."""
        return self.config.get("stt", {})

    @property
    def tts_config(self) -> Dict[str, Any]:
        """Get TTS configuration."""
        return self.config.get("tts", {})

    @property
    def wake_word_config(self) -> Dict[str, Any]:
        """Get wake word configuration."""
        return self.config.get("wake_word", {})

    @property
    def ui_config(self) -> Dict[str, Any]:
        """Get UI configuration."""
        return self.config.get("ui", {})

    @property
    def db_path(self) -> str:
        """Get database path."""
        return self.get("database.path", "data/jarvis.db")

    @property
    def debug_mode(self) -> bool:
        """Check if debug mode is enabled."""
        return self.get("system.debug_mode", False)


# Global config instance
_config: ConfigLoader = None


def get_config() -> ConfigLoader:
    """Get global configuration instance."""
    global _config
    if _config is None:
        _config = ConfigLoader()
    return _config
