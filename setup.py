"""
Setup script for JARVIS AI Assistant.
"""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="jarvis-ai-assistant",
    version="1.0.0",
    author="JARVIS Team",
    description="A fully local, GPU-accelerated, voice-controlled AI assistant",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/jarvis-ai",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.10",
    install_requires=[
        "ollama>=0.4.0",
        "torch>=2.0.0",
        "faster-whisper>=0.10.0",
        "TTS>=0.22.0",
        "pvporcupine>=3.0.0",
        "PyQt6>=6.6.0",
        "pyautogui>=0.9.54",
        "pywin32>=306",
        "psutil>=5.9.6",
        "selenium>=4.16.0",
        "google-auth>=2.25.0",
        "google-api-python-client>=2.110.0",
        "sqlalchemy>=2.0.23",
        "APScheduler>=3.10.4",
        "pyaudio>=0.2.14",
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0.1",
        "colorlog>=6.8.0",
        "cryptography>=41.0.7",
    ],
    entry_points={
        "console_scripts": [
            "jarvis=main:main",
        ],
    },
)
