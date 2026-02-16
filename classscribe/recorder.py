"""Audio recording module."""
import sounddevice as sd
import numpy as np
from scipy.io import wavfile
from datetime import datetime
from pathlib import Path
import threading
import queue
from rich.console import Console

from .config import SAMPLE_RATE, CHANNELS, RECORDINGS_DIR

console = Console()


class AudioRecorder:
    """Records audio from microphone in chunks."""
    
    def __init__(self, device=None, sample_rate=SAMPLE_RATE):
        self.device = device
        self.sample_rate = sample_rate
        self.is_recording = False
        self.audio_queue = queue.Queue()
        self._recording_thread = None
        self._audio_buffer = []
        
    def list_devices(self):
        """List available audio input devices."""
        devices = sd.query_devices()
        console.print("\n[bold]Available Audio Devices:[/bold]\n")
        for i, device in enumerate(devices):
            if device['max_input_channels'] > 0:
                marker = "→ " if i == sd.default.device[0] else "  "
                console.print(f"{marker}[{i}] {device['name']} (inputs: {device['max_input_channels']})")
        return devices
    
    def _audio_callback(self, indata, frames, time, status):
        """Callback for audio stream."""
        if status:
            console.print(f"[yellow]Audio status: {status}[/yellow]")
        self.audio_queue.put(indata.copy())
    
    def start_recording(self):
        """Start recording audio."""
        if self.is_recording:
            console.print("[yellow]Already recording![/yellow]")
            return
        
        self.is_recording = True
        self._audio_buffer = []
        
        console.print(f"[green]🎙️ Recording started...[/green]")
        console.print(f"[dim]Sample rate: {self.sample_rate}Hz, Device: {self.device or 'default'}[/dim]")
        
        self._stream = sd.InputStream(
            device=self.device,
            samplerate=self.sample_rate,
            channels=CHANNELS,
            callback=self._audio_callback,
            dtype=np.float32
        )
        self._stream.start()
        
        # Start buffer collection thread
        self._recording_thread = threading.Thread(target=self._collect_audio)
        self._recording_thread.start()
    
    def _collect_audio(self):
        """Collect audio from queue into buffer."""
        while self.is_recording:
            try:
                data = self.audio_queue.get(timeout=0.1)
                self._audio_buffer.append(data)
            except queue.Empty:
                continue
    
    def stop_recording(self) -> Path:
        """Stop recording and save to file."""
        if not self.is_recording:
            console.print("[yellow]Not currently recording![/yellow]")
            return None
        
        self.is_recording = False
        self._stream.stop()
        self._stream.close()
        
        if self._recording_thread:
            self._recording_thread.join()
        
        # Combine all audio chunks
        if not self._audio_buffer:
            console.print("[red]No audio recorded![/red]")
            return None
        
        audio_data = np.concatenate(self._audio_buffer, axis=0)
        
        # Save to file
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = RECORDINGS_DIR / f"recording_{timestamp}.wav"
        
        # Convert to int16 for wav file
        audio_int16 = (audio_data * 32767).astype(np.int16)
        wavfile.write(filename, self.sample_rate, audio_int16)
        
        duration = len(audio_data) / self.sample_rate
        console.print(f"[green]✅ Recording saved: {filename}[/green]")
        console.print(f"[dim]Duration: {duration:.1f}s[/dim]")
        
        return filename
    
    def get_chunk(self, duration_seconds: float) -> np.ndarray:
        """Get a chunk of audio for real-time processing."""
        samples_needed = int(duration_seconds * self.sample_rate)
        collected = []
        samples_collected = 0
        
        while samples_collected < samples_needed and self.is_recording:
            try:
                data = self.audio_queue.get(timeout=0.5)
                collected.append(data)
                samples_collected += len(data)
            except queue.Empty:
                continue
        
        if collected:
            return np.concatenate(collected, axis=0)[:samples_needed]
        return None
