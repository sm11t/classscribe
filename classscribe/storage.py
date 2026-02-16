"""Storage module for organizing class notes."""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.table import Table

from .config import TRANSCRIPTS_DIR, RECORDINGS_DIR

console = Console()


class ClassStorage:
    """Manages storage of class recordings and transcripts."""
    
    def __init__(self, base_dir: Path = TRANSCRIPTS_DIR):
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_class_dir(self, class_name: str, date: datetime = None) -> Path:
        """Get directory for a specific class and date."""
        if date is None:
            date = datetime.now()
        
        # Structure: transcripts/CLASS_NAME/YYYY-MM-DD/
        class_dir = self.base_dir / class_name / date.strftime("%Y-%m-%d")
        class_dir.mkdir(parents=True, exist_ok=True)
        return class_dir
    
    def save_transcript(
        self,
        class_name: str,
        transcript_text: str,
        segments: list,
        audio_file: Optional[Path] = None,
        metadata: dict = None
    ) -> Path:
        """Save a transcript with metadata."""
        now = datetime.now()
        class_dir = self._get_class_dir(class_name, now)
        
        # Create transcript filename with time
        time_str = now.strftime("%H-%M-%S")
        transcript_file = class_dir / f"transcript_{time_str}.json"
        
        data = {
            "class_name": class_name,
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "timestamp": now.isoformat(),
            "audio_file": str(audio_file) if audio_file else None,
            "transcript": transcript_text,
            "segments": segments,
            "metadata": metadata or {}
        }
        
        with open(transcript_file, "w") as f:
            json.dump(data, f, indent=2)
        
        # Also save plain text version for easy reading
        text_file = class_dir / f"transcript_{time_str}.txt"
        with open(text_file, "w") as f:
            f.write(f"# {class_name} - {now.strftime('%Y-%m-%d %H:%M')}\n\n")
            f.write(transcript_text)
            f.write("\n\n---\n\n## Segments with Timestamps:\n\n")
            for seg in segments:
                f.write(f"[{seg['start']:.1f}s - {seg['end']:.1f}s] {seg['text']}\n")
        
        console.print(f"[green]📝 Transcript saved: {transcript_file}[/green]")
        return transcript_file
    
    def list_classes(self) -> list:
        """List all recorded classes."""
        classes = []
        for class_dir in self.base_dir.iterdir():
            if class_dir.is_dir() and not class_dir.name.startswith("."):
                classes.append(class_dir.name)
        return sorted(classes)
    
    def list_sessions(self, class_name: str) -> list:
        """List all sessions for a class."""
        class_dir = self.base_dir / class_name
        if not class_dir.exists():
            return []
        
        sessions = []
        for date_dir in sorted(class_dir.iterdir(), reverse=True):
            if date_dir.is_dir():
                for transcript in date_dir.glob("transcript_*.json"):
                    with open(transcript) as f:
                        data = json.load(f)
                    sessions.append({
                        "date": data["date"],
                        "time": data["time"],
                        "file": transcript,
                        "preview": data["transcript"][:100] + "..." if len(data["transcript"]) > 100 else data["transcript"]
                    })
        return sessions
    
    def get_transcript(self, transcript_path: Path) -> dict:
        """Load a transcript file."""
        with open(transcript_path) as f:
            return json.load(f)
    
    def show_history(self):
        """Display class history in a nice table."""
        classes = self.list_classes()
        
        if not classes:
            console.print("[yellow]No classes recorded yet.[/yellow]")
            return
        
        table = Table(title="📚 Class History")
        table.add_column("Class", style="cyan")
        table.add_column("Sessions", style="green")
        table.add_column("Latest", style="yellow")
        
        for class_name in classes:
            sessions = self.list_sessions(class_name)
            if sessions:
                latest = f"{sessions[0]['date']} {sessions[0]['time']}"
                table.add_row(class_name, str(len(sessions)), latest)
        
        console.print(table)
