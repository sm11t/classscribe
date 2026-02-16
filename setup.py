"""Setup for ClassScribe."""
from setuptools import setup, find_packages

setup(
    name="classscribe",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "openai-whisper",
        "sounddevice",
        "numpy",
        "scipy",
        "rich",
        "click",
        "python-dotenv",
    ],
    entry_points={
        "console_scripts": [
            "classscribe=classscribe.cli:main",
        ],
    },
    python_requires=">=3.9",
    author="sm1t",
    description="Capture and transcribe your classes automatically",
)
