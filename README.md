# HOMSA - HyperOptimizedMeetingSynthesisAgent

A sophisticated AI-powered meeting analysis and synthesis system that automatically extracts actionable insights, decisions, and blockers from meeting transcripts and audio recordings.

## 🌟 Features

- **🎵 Real Audio Processing**: Convert meeting audio to structured data using multiple speech-to-text engines
- **🤖 OpenAI Whisper Integration**: FREE unlimited transcription with no API keys required
- **🌐 Web Interface**: User-friendly web application for easy meeting analysis
- **📊 Structured Extraction**: Extract action items, decisions, blockers, and conflicts
- **🔧 Tool Integration**: Automatically create tasks, schedule follow-ups, and send summaries
- **⚠️ Conflict Detection**: Identify contradictions with past decisions using semantic search
- **📈 Evaluation Framework**: Comprehensive testing with precision/recall metrics
- **🤖 Model Context Protocol (MCP)**: Extensible tool architecture for external integrations

## 🏗️ Architecture

HOMSA uses a multi-stage pipeline with specialized AI models and multiple transcription backends:

### Audio Processing Pipeline:
1. **Audio → Transcript** (Multiple backends):
   - **OpenAI Whisper** (FREE, unlimited, local processing)
   - **Google Cloud Speech-to-Text V2** (Production, API-based)
   - **Google Speech Recognition** (Free tier, 60-second limit)
2. **Structured Extraction** (Gemini-3-Pro)
3. **Conflict Detection** (Gemini-3-Flash + Vector Search)
4. **Tool Execution** (MCP Interface)

### Web Interface:
- **Flask-based** web application
- **File upload** and processing
- **Real-time progress** tracking
- **Demo functionality** with sample data

📖 **Detailed Architecture**: See [AGENT_ARCHITECTURE.md](AGENT_ARCHITECTURE.md) for comprehensive agent design and [ARCHITECTURE_DIAGRAM.md](ARCHITECTURE_DIAGRAM.md) for visual diagrams.

## 🤖 Agentic Architecture

HOMSA implements a sophisticated **multi-agent architecture** where specialized agents collaborate through message passing:

- **🎵 AudioProcessingAgent**: Multi-backend transcription with automatic fallback
- **🧠 StructuredExtractionAgent**: AI-powered entity extraction and pattern recognition  
- **🔍 ConflictDetectionAgent**: Semantic search against historical decisions
- **🔧 ToolExecutionAgent**: MCP protocol integration with external services

**Try the live demo**: `python agentic_demo.py` - See agents collaborating in real-time!

### Agent Communication Protocol
```
Agent A → Message Bus → Agent B
    ↓           ↓           ↓
Send     Broadcast    Receive
Data     Updates      Context
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Audio processing libraries (for audio input)
- **No API keys required** - Uses free OpenAI Whisper for transcription

### Installation

1. **Clone and setup**:
```bash
cd homsa-agent
pip install -r requirements.txt
```

2. **Configure environment** (optional):
```bash
cp .env.example .env
# Edit .env with your settings (optional for basic usage)
```

3. **Start web interface**:
```bash
python web/app.py
# Open http://127.0.0.1:5000 in your browser
```

4. **Or run CLI demo**:
```bash
python main.py --demo
```

### Usage Examples

**Web Interface (Recommended)**:
- Upload audio files through the web interface
- Try the demo with sample data
- View real-time processing results

**Process an audio file (CLI)**:
```bash
python main.py --audio path/to/meeting.mp3
```

**Process text transcript**:
```bash
python main.py --transcript meeting_transcript.txt
```

**Interactive mode**:
```bash
python main.py --interactive
```

**Run evaluation suite**:
```bash
python main.py --eval
```

## 📁 Project Structure

```
homsa-agent/
├── src/homsa/                    # Core agent code
│   ├── agent.py                  # Main HOMSA agent class
│   ├── schemas.py                # Pydantic data models
│   ├── tools.py                  # MCP tool implementations
│   └── audio_processor.py        # Multi-backend audio transcription
├── web/                          # Web interface
│   ├── app.py                    # Flask web application
│   ├── templates/                # HTML templates
│   ├── static/                   # CSS, JS, assets
│   └── README.md                 # Web interface documentation
├── config/                       # Configuration management
├── tests/                        # Testing framework
├── data/                         # Sample data and ground truth
│   └── sample_audio/             # Audio files for testing
├── main.py                       # CLI application
├── agentic_demo.py               # Agentic architecture demonstration
├── requirements.txt              # Dependencies (updated)
├── setup.py                      # Environment setup script
├── AGENT_ARCHITECTURE.md         # Detailed agent architecture guide
├── ARCHITECTURE_DIAGRAM.md       # Visual architecture diagrams
└── README.md                     # This file
```

## 🎵 Audio Processing Backends

HOMSA supports multiple transcription engines for maximum flexibility:

| Backend | Cost | Length Limit | Setup | Use Case |
|---------|------|-------------|--------|----------|
| **OpenAI Whisper** | **FREE** | **Unlimited** | Local install | **Recommended** - Best quality, no limits |
| **Google Speech Recognition** | Free | 60 seconds | No setup | Quick testing, short clips |
| **Google Cloud Speech-to-Text** | Paid | Unlimited | API key | Production, enterprise use |

**Default Priority**: Whisper → Google Speech → Mock Fallback

## 🎯 Evaluation Metrics

HOMSA includes comprehensive evaluation against these targets:

| Metric | Target | Description |
|--------|--------|-------------|
| **Task Tool Call Precision** | 98% | Accuracy of task creation for real action items |
| **Dependency Resolution Hit Rate** | 95% | Success rate for detecting and addressing blockers |
| **Conflict Detection F1 Score** | 90% | Accuracy of identifying decision conflicts |
| **Owner ID Canonicalization** | 100% | Correct mapping of speaker names to IDs |

## 🔧 Tool Integrations (MCP)

HOMSA integrates with external tools via Model Context Protocol:

- **📋 Task Management**: Jira, Asana, Linear
- **📅 Calendar**: Google Calendar, Outlook
- **💬 Communication**: Slack, Microsoft Teams  
- **🧠 Memory Bank**: Vector search for conflict detection

## 🧪 Testing Your Audio File

Place your `audio1.mp3` file in the `data/sample_audio/` directory and run:

```bash
python main.py --audio data/sample_audio/audio1.mp3
```

The system will:
1. Transcribe the audio with speaker diarization
2. Extract structured data (action items, decisions, blockers)
3. Check for conflicts with past decisions
4. Execute tools (create tasks, schedule meetings, send summaries)
5. Display comprehensive results

## ⚙️ Configuration

Key configuration options in `.env`:

```bash
# Agent Settings
HOMSA_MOCK_MODE=true              # Use mock implementations for testing
HOMSA_LOG_LEVEL=INFO              # Logging level

# Model Settings  
MODEL_EXTRACTION_ENGINE=gemini-3-pro    # Core reasoning model
MODEL_CONFLICT_ENGINE=gemini-3-flash    # Conflict detection model

# Processing Settings
MAX_AUDIO_FILE_SIZE_MB=100        # Max audio file size
ENABLE_CONFLICT_DETECTION=true    # Enable conflict checking
ENABLE_AUTO_TASK_CREATION=true    # Auto-create tasks from action items
```

## 🔬 Development & Testing

**Run tests**:
```bash
pytest tests/
```

**Check code quality**:
```bash
black src/
flake8 src/
mypy src/
```

**Generate evaluation report**:
```bash
python main.py --eval --output evaluation_report.json
```

## 🚀 Production Deployment

For production use with real Google Cloud services:

1. **Setup Google Cloud Project**:
   - Enable Speech-to-Text, Vertex AI, and Vector Search APIs
   - Create service account and download credentials

2. **Configure real integrations**:
   ```bash
   HOMSA_MOCK_MODE=false
   GOOGLE_CLOUD_PROJECT=your-project-id
   GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json
   JIRA_API_TOKEN=your-jira-token
   SLACK_BOT_TOKEN=your-slack-token
   ```

3. **Deploy as Cloud Run service** or containerize with Docker

## 📊 Sample Output

When processing a meeting, HOMSA generates:

```
📊 PROCESSING RESULTS SUMMARY
============================================================
🆔 Meeting ID: MEET-A1B2C3D4
📅 Date: 2024-11-30T10:30:00
👥 Participants: 3

📋 EXTRACTED DATA:
  • Action Items: 3
  • Decisions: 2  
  • Blockers: 1
  • Conflicts: 1
  • Key Topics: 5

🎯 ACTION ITEMS:
  1. 🔴 Review schema changes for database migration
     👤 sarah.johnson@company.com
     📅 Due: 2024-12-01
     🎯 Confidence: 0.95

🔧 TOOL EXECUTION SUMMARY:
  • Total tool calls: 4
  • Successful: 4
  • Failed: 0
    ✅ task_manager_create_issue
    ✅ calendar_schedule_meeting
    ✅ slack_send_summary
```

## 📖 API Documentation

HOMSA can also be used as a Python library:

```python
from homsa import HOMSAAgent
from config import config

# Initialize agent
agent = HOMSAAgent(config.to_dict())

# Process audio
result = agent.process_meeting_audio("meeting.mp3")

# Process transcript  
result = agent.process_meeting_transcript("Meeting transcript...")

# Get structured data
action_items = result.action_items
decisions = result.decisions
conflicts = result.conflicts

# Generate summary
markdown_summary = agent.generate_markdown_summary(result)
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For questions, issues, or feature requests:
- Create an issue on GitHub
- Check the documentation
- Review sample data in `data/` directory

---

**HOMSA v1.0.0** - Transforming meeting chaos into actionable intelligence 🚀