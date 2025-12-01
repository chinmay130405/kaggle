# HOMSA Web Interface

A Flask-based web application for the HyperOptimizedMeetingSynthesisAgent (HOMSA).

## 🚀 Quick Start

```bash
# From the project root directory
python web/app.py
```

Then open http://127.0.0.1:5000 in your browser.

## 🌟 Features

- **File Upload**: Upload audio files for processing
- **Demo Mode**: Try HOMSA with sample data
- **Real-time Progress**: Track processing status
- **Results Display**: View structured meeting analysis
- **Download Options**: Export results in multiple formats

## 📁 Structure

```
web/
├── app.py              # Main Flask application
├── run.py              # Alternative runner script
├── requirements.txt    # Web-specific dependencies
├── templates/          # HTML templates
│   ├── index.html      # Main upload page
│   ├── processing.html # Progress tracking page
│   └── results.html    # Results display page
└── static/             # Static assets
    ├── css/
    │   └── style.css   # Custom styles
    └── js/
        └── app.js      # Frontend JavaScript
```

## 🎯 Usage

1. **Upload Audio**: Select an audio file and click "Process"
2. **Try Demo**: Click "Try Demo" for sample processing
3. **Monitor Progress**: Watch real-time processing updates
4. **View Results**: See extracted action items, decisions, and blockers
5. **Download**: Export results as JSON or Markdown

## 🔧 Configuration

The web interface uses the same configuration as the main HOMSA agent. Configure settings in the root `.env` file.

## 🛠️ Development

To modify the web interface:

1. Edit templates in `templates/`
2. Update styles in `static/css/style.css`
3. Modify JavaScript in `static/js/app.js`
4. Restart the Flask app to see changes

## 📊 API Endpoints

- `GET /` - Main upload page
- `POST /upload` - File upload endpoint
- `GET /processing/<task_id>` - Processing status page
- `GET /results/<task_id>` - Results display page
- `GET /api/status/<task_id>` - JSON status API
- `GET /api/download/<task_id>/<format>` - Download results

## 🎵 Supported Audio Formats

- MP3 (.mp3)
- WAV (.wav)
- M4A (.m4a)
- FLAC (.flac)
- AAC (.aac)
- OGG (.ogg)

Maximum file size: 100MB