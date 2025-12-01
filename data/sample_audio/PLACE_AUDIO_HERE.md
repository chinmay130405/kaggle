# Place Your Audio File Here

## Instructions for Testing with Your Audio

1. **Copy your audio1.mp3 file to this directory:**
   ```
   data/sample_audio/audio1.mp3
   ```

2. **Supported audio formats:**
   - MP3 (.mp3)
   - WAV (.wav)  
   - M4A (.m4a)
   - FLAC (.flac)
   - AAC (.aac)
   - OGG (.ogg)

3. **Test your audio file (Web Interface - Recommended):**
   ```bash
   python web/app.py
   # Then open http://127.0.0.1:5000 and upload your file
   ```

4. **Test your audio file (Command Line):**
   ```bash
   python main.py --audio data/sample_audio/audio1.mp3
   ```

5. **If you don't have an audio file, you can:**
   - Use demo mode: `python main.py --demo`
   - Try the web demo: Start web server and click "Try Demo"
   - Create a test audio: `python create_test_audio.py`
   - Use interactive mode: `python main.py --interactive`

## What HOMSA Will Do With Your Audio:

1. **🎵 Audio Processing:**
   - Convert speech to text with speaker identification
   - Handle multiple speakers with diarization
   - Support various audio formats

2. **📊 Intelligent Extraction:**
   - Find action items with owners and due dates
   - Identify decisions and their rationale  
   - Detect blockers and dependencies
   - Check for conflicts with past decisions

3. **🔧 Automated Actions:**
   - Create tasks in project management tools
   - Schedule follow-up meetings for blockers
   - Send structured summaries to team channels

4. **📈 Quality Metrics:**
   - Confidence scores for each extraction
   - Processing time and performance stats
   - Evaluation against target benchmarks

## Expected Output:
Your audio will be processed and you'll get a comprehensive analysis like this:

```
📊 PROCESSING RESULTS SUMMARY
============================================================
🆔 Meeting ID: MEET-ABC123
📅 Date: 2025-11-30
👥 Participants: [Detected speakers]

📋 EXTRACTED DATA:
  • Action Items: X (with owners, due dates, priorities)
  • Decisions: Y (with decision makers and context)
  • Blockers: Z (with severity and what they're blocking)
  • Conflicts: W (with past decisions and similarity scores)

🎯 ACTION ITEMS:
  1. 🔴 [High priority task]
     👤 john.doe@company.com
     📅 Due: 2025-12-05
     🎯 Confidence: 0.95

🔧 TOOL EXECUTION SUMMARY:
  ✅ Tasks created in project management
  ✅ Follow-up meetings scheduled  
  ✅ Team summary sent to Slack
```

Ready to analyze your meeting audio! 🚀