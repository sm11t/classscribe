# ClassScribe 🎓

Capture and transcribe your classes automatically. Runs in the background, listens to your professor, and saves organized notes by date and class.

## Features

- 🎙️ **Background Recording**: Record lectures from your mic or system audio
- 🤖 **AI Transcription**: Uses OpenAI Whisper for accurate transcription (runs locally, no cloud needed)
- 📁 **Organized Storage**: Notes saved by class name and date
- ⏱️ **Timestamps**: Each transcript includes segment timestamps
- 💻 **CLI Interface**: Simple command-line tool

## Installation

```bash
# Clone the repo
git clone https://github.com/sm11t/classscribe.git
cd classscribe

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -e .
```

## Usage

### List Audio Devices

```bash
classscribe devices
```

### Record a Class

```bash
# Start recording (press Ctrl+C to stop)
classscribe record CSE310

# With specific audio device
classscribe record CSE310 --device 2

# With larger Whisper model (more accurate, slower)
classscribe record CSE310 --model medium
```

### Transcribe Existing Audio

```bash
classscribe transcribe recording.wav CSE310
```

### View History

```bash
# Show all classes
classscribe history

# Show sessions for specific class
classscribe history CSE310
```

### View Transcripts

```bash
classscribe view CSE310

# Specific date
classscribe view CSE310 --date 2026-02-16
```

## Whisper Models

| Model | Size | Speed | Accuracy |
|-------|------|-------|----------|
| tiny | 39 MB | Fastest | Basic |
| base | 74 MB | Fast | Good |
| small | 244 MB | Medium | Better |
| medium | 769 MB | Slow | Great |
| large | 1550 MB | Slowest | Best |

Set default model via environment variable:
```bash
export WHISPER_MODEL=small
```

## File Structure

```
data/
├── recordings/          # Raw audio files
│   └── recording_2026-02-16_10-30-00.wav
└── transcripts/         # Organized transcripts
    └── CSE310/
        └── 2026-02-16/
            ├── transcript_10-30-00.json
            └── transcript_10-30-00.txt
```

## System Audio (macOS)

To capture system audio (e.g., Zoom calls), install [BlackHole](https://existential.audio/blackhole/):

```bash
brew install blackhole-2ch
```

Then select it as the audio device:
```bash
classscribe devices  # Find BlackHole device index
classscribe record CSE310 --device <blackhole_index>
```

## License

MIT
