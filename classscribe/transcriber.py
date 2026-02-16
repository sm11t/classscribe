"""Transcription module using Whisper."""
import whisper
import numpy as np
from pathlib import Path
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from .config import WHISPER_MODEL, SAMPLE_RATE

console = Console()


class Transcriber:
    """Transcribes audio using OpenAI Whisper."""
    
    def __init__(self, model_name: str = WHISPER_MODEL):
        self.model_name = model_name
        self.model = None
    
    def load_model(self):
        """Load the Whisper model."""
        if self.model is not None:
            return
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task(f"Loading Whisper model '{self.model_name}'...", total=None)
            self.model = whisper.load_model(self.model_name)
        
        console.print(f"[green]✅ Model '{self.model_name}' loaded[/green]")
    
    def transcribe_file(self, audio_path: Path, language: str = "en") -> dict:
        """Transcribe an audio file."""
        self.load_model()
        
        console.print(f"[blue]🔊 Transcribing: {audio_path.name}[/blue]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task("Transcribing...", total=None)
            result = self.model.transcribe(
                str(audio_path),
                language=language,
                verbose=False
            )
        
        return result
    
    def transcribe_audio(self, audio_data: np.ndarray, language: str = "en") -> dict:
        """Transcribe audio data directly."""
        self.load_model()
        
        # Ensure audio is float32 and mono
        if audio_data.dtype != np.float32:
            audio_data = audio_data.astype(np.float32)
        
        if len(audio_data.shape) > 1:
            audio_data = audio_data.mean(axis=1)
        
        # Normalize
        audio_data = audio_data / np.max(np.abs(audio_data) + 1e-7)
        
        result = self.model.transcribe(
            audio_data,
            language=language,
            verbose=False
        )
        
        return result
    
    def get_segments(self, result: dict) -> list:
        """Extract segments with timestamps from transcription result."""
        segments = []
        for seg in result.get("segments", []):
            segments.append({
                "start": seg["start"],
                "end": seg["end"],
                "text": seg["text"].strip()
            })
        return segments
