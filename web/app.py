"""
HOMSA Web Application
Flask web interface for the HyperOptimizedMeetingSynthesisAgent
"""

import os
import sys
import json
import uuid
from pathlib import Path
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
import threading
import time

# Add src and project root directories to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))
sys.path.insert(0, str(Path(__file__).parent.parent))

from homsa.agent import HOMSAAgent
from homsa.schemas import MeetingDataSchema
from config.settings import config
from homsa.tools import GoogleSearchTool
from dotenv import load_dotenv

# Load environment variables (API keys, etc.) early
load_dotenv()

# Flask app configuration
app = Flask(__name__)
app.secret_key = 'homsa-secret-key-' + str(uuid.uuid4())
app.config['UPLOAD_FOLDER'] = 'web/uploads'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# Global variables for processing status
processing_status = {}
processing_results = {}

# Initialize HOMSA agent
homsa_agent = None
try:
    agent_config = config.to_dict()
    homsa_agent = HOMSAAgent(agent_config)
    print("✅ HOMSA Agent initialized for web interface")
except Exception as e:
    print(f"❌ Error initializing HOMSA Agent: {str(e)}")

# Allowed file extensions
ALLOWED_EXTENSIONS = {'mp3', 'wav', 'm4a', 'flac', 'aac', 'ogg'}

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def process_audio_async(file_path, session_id):
    """Process audio file asynchronously"""
    global processing_status, processing_results
    
    try:
        processing_status[session_id] = {
            'status': 'processing',
            'message': 'Analyzing meeting audio...',
            'progress': 25
        }
        
        # Validate audio file
        is_valid, message = homsa_agent.audio_processor.validate_audio_file(file_path)
        if not is_valid:
            processing_status[session_id] = {
                'status': 'error',
                'message': f'Audio validation failed: {message}',
                'progress': 0
            }
            return
        
        processing_status[session_id]['progress'] = 50
        processing_status[session_id]['message'] = 'Extracting structured data...'
        
        # Process the audio
        result = homsa_agent.process_meeting_audio(file_path)
        
        processing_status[session_id]['progress'] = 75
        processing_status[session_id]['message'] = 'Generating summary...'
        
        # Generate markdown summary
        markdown_summary = homsa_agent.generate_markdown_summary(result)

        # Enrich with external references via Google Custom Search if configured
        external_references = []
        try:
            gs = GoogleSearchTool(
                api_key=os.getenv("GOOGLE_CUSTOM_SEARCH_API_KEY"),
                cx=os.getenv("GOOGLE_CUSTOM_SEARCH_CX")
            )
            if gs.is_configured():
                # Prefer first key topic, else first decision
                query = None
                topics = getattr(result, 'key_topics', None) or result.get('key_topics') if isinstance(result, dict) else []
                decisions = getattr(result, 'decisions', None) or result.get('decisions') if isinstance(result, dict) else []
                if topics:
                    query = topics[0]
                elif decisions:
                    query = decisions[0]
                if query:
                    external_references = gs.search(query, num=5)
        except Exception:
            external_references = []
        
        processing_status[session_id] = {
            'status': 'completed',
            'message': 'Analysis completed successfully!',
            'progress': 100
        }
        
        processing_results[session_id] = {
            'result': result,
            'markdown_summary': markdown_summary,
            'external_references': external_references,
            'timestamp': datetime.now().isoformat()
        }
        
    except Exception as e:
        processing_status[session_id] = {
            'status': 'error',
            'message': f'Processing error: {str(e)}',
            'progress': 0
        }

@app.route('/')
def index():
    """Home page with upload interface"""
    return render_template('index.html')

@app.route('/test-upload')
def test_upload():
    """Test page to debug upload issues"""
    return f"""
    <h2>Upload Test</h2>
    <p>UPLOAD_FOLDER: {app.config['UPLOAD_FOLDER']}</p>
    <p>ALLOWED_EXTENSIONS: {ALLOWED_EXTENSIONS}</p>
    <form method="POST" action="/upload" enctype="multipart/form-data">
        <input type="file" name="audio_file" accept=".mp3,.wav,.m4a,.flac,.aac,.ogg" required>
        <button type="submit">Upload</button>
    </form>
    """

@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    """Handle file upload and start processing"""
    print(f"Upload route accessed with method: {request.method}")
    
    if request.method == 'GET':
        print("GET request to upload, redirecting to index")
        return redirect(url_for('index'))
        
    print(f"Files in request: {list(request.files.keys())}")
    
    if 'audio_file' not in request.files:
        print("No audio_file in request.files")
        flash('No file selected', 'error')
        return redirect(url_for('index'))
    
    file = request.files['audio_file']
    print(f"File received: filename='{file.filename}', content_type='{file.content_type}'")
    
    if file.filename == '':
        print("Empty filename")
        flash('No file selected', 'error')
        return redirect(url_for('index'))
    
    if file and allowed_file(file.filename):
        # Generate unique session ID
        session_id = str(uuid.uuid4())
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_filename = f"{timestamp}_{session_id[:8]}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        
        # Ensure upload directory exists
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        file.save(file_path)
        
        # Initialize processing status
        processing_status[session_id] = {
            'status': 'started',
            'message': 'File uploaded, starting analysis...',
            'progress': 10,
            'filename': filename
        }
        
        # Start async processing
        thread = threading.Thread(target=process_audio_async, args=(file_path, session_id))
        thread.daemon = True
        thread.start()
        
        return redirect(url_for('processing', session_id=session_id))
    
    else:
        flash(f'Invalid file type. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}', 'error')
        return redirect(url_for('index'))

@app.route('/processing/<session_id>')
def processing(session_id):
    """Processing status page"""
    if session_id not in processing_status:
        flash('Invalid session ID', 'error')
        return redirect(url_for('index'))
    
    return render_template('processing.html', session_id=session_id)

@app.route('/api/status/<session_id>')
def get_status(session_id):
    """API endpoint to get processing status"""
    if session_id in processing_status:
        return jsonify(processing_status[session_id])
    else:
        return jsonify({'status': 'not_found', 'message': 'Session not found'}), 404

@app.route('/results/<session_id>')
def results(session_id):
    """Display processing results"""
    if session_id not in processing_results:
        if session_id in processing_status:
            status = processing_status[session_id]['status']
            if status == 'processing' or status == 'started':
                return redirect(url_for('processing', session_id=session_id))
            else:
                flash('Processing failed or results not available', 'error')
        else:
            flash('Invalid session ID', 'error')
        return redirect(url_for('index'))
    
    result_data = processing_results[session_id]
    meeting_result = result_data['result']
    
    return render_template('results.html', 
                         meeting_result=meeting_result,
                         markdown_summary=result_data['markdown_summary'],
                         external_references=result_data.get('external_references', []),
                         session_id=session_id,
                         timestamp=result_data['timestamp'])

@app.route('/api/download/<session_id>/<format>')
def download_results(session_id, format):
    """Download results in various formats"""
    if session_id not in processing_results:
        return jsonify({'error': 'Results not found'}), 404
    
    result_data = processing_results[session_id]
    
    if format == 'json':
        # Create temporary JSON file
        temp_file = f"web/uploads/results_{session_id}.json"
        with open(temp_file, 'w') as f:
            f.write(result_data['result'].json(indent=2))
        return send_file(temp_file, as_attachment=True, download_name=f"meeting_analysis_{session_id[:8]}.json")
    
    elif format == 'markdown':
        # Create temporary markdown file
        temp_file = f"web/uploads/summary_{session_id}.md"
        with open(temp_file, 'w') as f:
            f.write(result_data['markdown_summary'])
        return send_file(temp_file, as_attachment=True, download_name=f"meeting_summary_{session_id[:8]}.md")
    
    else:
        return jsonify({'error': 'Invalid format'}), 400

@app.route('/demo', methods=['GET', 'POST'])
def demo():
    """Demo page with sample data or demo processing"""
    if request.method == 'POST':
        # Start demo processing with sample audio
        session_id = str(uuid.uuid4())
        
        # Use the sample audio file for demo
        demo_file_path = os.path.join('data', 'sample_audio', 'audio1.wav')
        
        if not os.path.exists(demo_file_path):
            flash('Demo file not found. Please upload your own audio file.', 'error')
            return redirect(url_for('index'))
        
        # Initialize processing status
        processing_status[session_id] = {
            'status': 'started',
            'message': 'Demo started with sample audio...',
            'progress': 10,
            'filename': 'demo_audio.wav'
        }
        
        # Start async processing
        thread = threading.Thread(target=process_audio_async, args=(demo_file_path, session_id))
        thread.daemon = True
        thread.start()
        
        return redirect(url_for('processing', session_id=session_id))
    
    # GET request - show demo page with sample data
    try:
        # Process actual sample audio file for demo
        demo_file_path = os.path.join('data', 'sample_audio', 'audio1.wav')
        
        if os.path.exists(demo_file_path):
            # Use the actual HOMSA processing pipeline
            result = homsa_agent.process_meeting_audio(demo_file_path)
            markdown_summary = homsa_agent.generate_markdown_summary(result)
            
            return render_template('results.html',
                                 meeting_result=result,
                                 markdown_summary=markdown_summary,
                                 session_id='demo',
                                 timestamp=datetime.now().isoformat(),
                                 is_demo=True)
        else:
            # Fallback to sample transcript if file not found
            sample_transcript = """
            Good morning everyone. Let's start our weekly team meeting.
            
            Sarah, can you give us an update on the API project?
            
            Hi team. I completed the user authentication module this week.
            However, I'm currently blocked on the database integration.
            Mike, can you help set up the development database today?
            
            Sure thing Sarah. I'll get that provisioned by 2 PM.
            
            Thanks Mike. Alex, what's your status on the frontend work?
            
            I finished the login page design and started implementing the React components.
            I should have the user dashboard ready for testing by Friday.
            However, I need Sarah's API endpoints to be ready first.
            
            Great progress everyone. Let's make sure we prioritize the database setup
            since it's blocking Sarah's work. I'll also schedule a follow-up meeting
            for Monday to check on the integration testing.
            
            We also decided to use TypeScript for all new frontend components
            instead of plain JavaScript for better type safety.
            
            That sounds good. Any other blockers or concerns before we wrap up?
            
            No other issues from me.
            
            Alright, thanks everyone. Let's reconvene on Monday.
            """
            
            result = homsa_agent.process_meeting_transcript(sample_transcript)
            markdown_summary = homsa_agent.generate_markdown_summary(result)
            
            return render_template('results.html',
                                 meeting_result=result,
                                 markdown_summary=markdown_summary,
                                 session_id='demo',
                                 timestamp=datetime.now().isoformat(),
                                 is_demo=True)
    
    except Exception as e:
        flash(f'Demo error: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/about')
def about():
    """About page with system information"""
    agent_status = homsa_agent.get_status() if homsa_agent else {}
    return render_template('about.html', agent_status=agent_status)

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    flash("File is too large. Maximum size is 100MB.", 'error')
    return redirect(url_for('index'))

if __name__ == '__main__':
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║    🌐 HOMSA Web Interface                                    ║
║    HyperOptimizedMeetingSynthesisAgent v1.0.0               ║
║                                                              ║
║    🚀 Starting web server...                                 ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    app.run(debug=True, host='0.0.0.0', port=5000)