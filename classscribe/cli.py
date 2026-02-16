"""CLI interface for ClassScribe."""
import click
import signal
import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.live import Live
from rich.text import Text
from datetime import datetime
import threading
import time

from .recorder import AudioRecorder
from .transcriber import Transcriber
from .storage import ClassStorage
from .config import WHISPER_MODEL

console = Console()


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """ClassScribe - Capture and transcribe your classes."""
    pass


@cli.command()
def devices():
    """List available audio input devices."""
    recorder = AudioRecorder()
    recorder.list_devices()


@cli.command()
@click.argument("class_name")
@click.option("--device", "-d", type=int, default=None, help="Audio device index")
@click.option("--model", "-m", default=WHISPER_MODEL, help="Whisper model (tiny/base/small/medium/large)")
@click.option("--live", "-l", is_flag=True, help="Enable live transcription (experimental)")
def record(class_name: str, device: int, model: str, live: bool):
    """Start recording a class session.
    
    CLASS_NAME: Name of the class (e.g., 'CSE310', 'IEE380')
    
    Press Ctrl+C to stop recording and transcribe.
    """
    console.print(Panel(
        f"[bold green]ClassScribe[/bold green]\n\n"
        f"Class: [cyan]{class_name}[/cyan]\n"
        f"Model: [yellow]{model}[/yellow]\n"
        f"Date: [dim]{datetime.now().strftime('%Y-%m-%d %H:%M')}[/dim]",
        title="🎓 Recording Session"
    ))
    
    recorder = AudioRecorder(device=device)
    transcriber = Transcriber(model_name=model)
    storage = ClassStorage()
    
    # Pre-load model
    console.print("\n[dim]Loading transcription model...[/dim]")
    transcriber.load_model()
    
    # Handle Ctrl+C gracefully
    recording_active = True
    audio_file = None
    
    def signal_handler(sig, frame):
        nonlocal recording_active
        recording_active = False
        console.print("\n[yellow]Stopping recording...[/yellow]")
    
    signal.signal(signal.SIGINT, signal_handler)
    
    # Start recording
    console.print("")
    recorder.start_recording()
    
    start_time = datetime.now()
    
    # Show recording status
    try:
        while recording_active:
            elapsed = datetime.now() - start_time
            mins, secs = divmod(int(elapsed.total_seconds()), 60)
            hours, mins = divmod(mins, 60)
            
            status = f"[red]● REC[/red] {hours:02d}:{mins:02d}:{secs:02d} | Press Ctrl+C to stop"
            console.print(f"\r{status}", end="")
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    
    console.print("\n")
    
    # Stop and save recording
    audio_file = recorder.stop_recording()
    
    if audio_file:
        # Transcribe
        console.print("\n[blue]Starting transcription...[/blue]\n")
        result = transcriber.transcribe_file(audio_file)
        
        transcript_text = result["text"]
        segments = transcriber.get_segments(result)
        
        # Save transcript
        transcript_file = storage.save_transcript(
            class_name=class_name,
            transcript_text=transcript_text,
            segments=segments,
            audio_file=audio_file,
            metadata={
                "model": model,
                "duration_seconds": (datetime.now() - start_time).total_seconds()
            }
        )
        
        # Show preview
        console.print("\n[bold]Transcript Preview:[/bold]\n")
        preview = transcript_text[:500] + "..." if len(transcript_text) > 500 else transcript_text
        console.print(Panel(preview, title="📝 Transcript"))
        
        console.print(f"\n[green]✅ Session complete![/green]")
        console.print(f"[dim]Full transcript: {transcript_file}[/dim]")


@cli.command()
@click.argument("audio_file", type=click.Path(exists=True))
@click.argument("class_name")
@click.option("--model", "-m", default=WHISPER_MODEL, help="Whisper model")
def transcribe(audio_file: str, class_name: str, model: str):
    """Transcribe an existing audio file.
    
    AUDIO_FILE: Path to audio file (wav, mp3, etc.)
    CLASS_NAME: Name of the class
    """
    transcriber = Transcriber(model_name=model)
    storage = ClassStorage()
    
    audio_path = Path(audio_file)
    
    result = transcriber.transcribe_file(audio_path)
    transcript_text = result["text"]
    segments = transcriber.get_segments(result)
    
    transcript_file = storage.save_transcript(
        class_name=class_name,
        transcript_text=transcript_text,
        segments=segments,
        audio_file=audio_path,
        metadata={"model": model}
    )
    
    console.print(f"\n[green]✅ Transcription complete![/green]")
    console.print(f"[dim]Saved to: {transcript_file}[/dim]")


@cli.command()
@click.argument("class_name", required=False)
def history(class_name: str):
    """Show recording history.
    
    CLASS_NAME: Optional - show sessions for specific class
    """
    storage = ClassStorage()
    
    if class_name:
        sessions = storage.list_sessions(class_name)
        if not sessions:
            console.print(f"[yellow]No sessions found for '{class_name}'[/yellow]")
            return
        
        console.print(f"\n[bold]Sessions for {class_name}:[/bold]\n")
        for session in sessions:
            console.print(f"  📅 {session['date']} {session['time']}")
            console.print(f"     [dim]{session['preview']}[/dim]\n")
    else:
        storage.show_history()


@cli.command()
@click.argument("class_name")
@click.option("--date", "-d", default=None, help="Specific date (YYYY-MM-DD)")
def view(class_name: str, date: str):
    """View transcripts for a class."""
    storage = ClassStorage()
    sessions = storage.list_sessions(class_name)
    
    if date:
        sessions = [s for s in sessions if s["date"] == date]
    
    if not sessions:
        console.print(f"[yellow]No transcripts found.[/yellow]")
        return
    
    for session in sessions:
        data = storage.get_transcript(session["file"])
        console.print(Panel(
            data["transcript"],
            title=f"📝 {class_name} - {session['date']} {session['time']}"
        ))


def main():
    cli()


if __name__ == "__main__":
    main()
