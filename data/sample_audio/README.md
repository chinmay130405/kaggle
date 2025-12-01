# Sample Audio Directory

Place your audio files here for processing with HOMSA.

## 🎵 Supported Formats
- MP3 (.mp3) - Most common format
- WAV (.wav) - Uncompressed, highest quality
- M4A (.m4a) - Apple/iOS format
- FLAC (.flac) - Lossless compression

## 🚀 Usage

### Web Interface (Recommended)
1. Start the web server: `python web/app.py`
2. Open http://127.0.0.1:5000
3. Upload your audio file or try the demo

### Command Line
```bash
# Process audio file
python main.py --audio data/sample_audio/your_file.mp3

# Interactive mode
python main.py --interactive
```

## 🎯 Features

- **Real Transcription**: Uses OpenAI Whisper for accurate speech-to-text
- **Unlimited Length**: No time restrictions (unlike some free APIs)
- **No API Keys**: Works offline with local AI models
- **Multiple Speakers**: Automatic speaker diarization
- **Meeting Analysis**: Extracts decisions, actions, and blockers

## 📊 Sample Files

- `audio1.wav` - 856+ seconds of real meeting audio
- `audio11.wav` - Additional test file

## 💡 Tips

- **File Size**: Max 100MB per file
- **Quality**: Higher quality audio = better transcription
- **Background Noise**: Clear audio works best
- **Multiple Speakers**: System handles conversations automatically
```

Then type: `audio data/sample_audio/audio1.mp3`
