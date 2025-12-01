"""
Setup script for HOMSA Agent
Run this to initialize the environment and test the system
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def print_section(title):
    """Print a section header"""
    print(f"\n{'='*60}")
    print(f"🚀 {title}")
    print(f"{'='*60}")

def run_command(cmd, description):
    """Run a command and show the result"""
    print(f"\n▶️ {description}")
    print(f"💻 Running: {cmd}")
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Success!")
            if result.stdout.strip():
                print(f"📄 Output:\n{result.stdout}")
        else:
            print(f"❌ Error (exit code {result.returncode})")
            if result.stderr:
                print(f"🚨 Error details:\n{result.stderr}")
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        return False

def check_python_version():
    """Check if Python version is suitable"""
    print_section("Checking Python Version")
    
    version = sys.version_info
    print(f"🐍 Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python 3.8+ required. Current version: {version.major}.{version.minor}")
        return False
    else:
        print(f"✅ Python version is compatible")
        return True

def install_dependencies():
    """Install required Python packages"""
    print_section("Installing Dependencies")
    
    # Try installing basic requirements
    basic_packages = [
        "pydantic>=2.5.0",
        "python-dateutil>=2.8.2",
        "python-dotenv>=1.0.0"
    ]
    
    print("📦 Installing basic packages...")
    for package in basic_packages:
        success = run_command(f"pip install {package}", f"Installing {package}")
        if not success:
            print(f"⚠️ Failed to install {package}, but continuing...")
    
    # Try installing audio packages (optional)
    print("\n🎵 Installing audio processing packages (optional)...")
    audio_packages = ["SpeechRecognition", "pydub"]
    
    for package in audio_packages:
        success = run_command(f"pip install {package}", f"Installing {package}")
        if not success:
            print(f"⚠️ {package} installation failed - audio processing will use mock mode")
    
    return True

def setup_environment():
    """Setup environment configuration"""
    print_section("Setting up Environment")
    
    env_file = Path(".env")
    example_file = Path(".env.example")
    
    if not env_file.exists() and example_file.exists():
        print("📋 Creating .env file from .env.example...")
        shutil.copy(example_file, env_file)
        print("✅ .env file created")
        print("⚙️ You can edit .env to customize settings")
    else:
        print("ℹ️ .env file already exists or .env.example not found")
    
    return True

def test_basic_functionality():
    """Test basic system functionality"""
    print_section("Testing Basic Functionality")
    
    # Test importing the main modules
    try:
        sys.path.insert(0, str(Path.cwd() / "src"))
        
        print("🧪 Testing imports...")
        from homsa.agent import HOMSAAgent
        from homsa.schemas import MeetingDataSchema
        print("✅ Core modules imported successfully")
        
        print("\n🧪 Testing agent initialization...")
        config = {'mock_mode': True}
        agent = HOMSAAgent(config)
        print("✅ Agent initialized successfully")
        
        print("\n🧪 Testing transcript processing...")
        test_transcript = """
        Good morning team. Let's review our progress.
        Sarah, can you update us on the API work?
        I finished the authentication, but I'm blocked on the database setup.
        Mike, can you help with that today?
        Sure, I'll get the database ready by 2 PM.
        """
        
        result = agent.process_meeting_transcript(test_transcript)
        print(f"✅ Transcript processed successfully")
        print(f"📊 Results: {len(result.action_items)} action items, {len(result.decisions)} decisions")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {str(e)}")
        return False
    except Exception as e:
        print(f"❌ Test error: {str(e)}")
        return False

def create_sample_audio_placeholder():
    """Create a placeholder for the user's audio file"""
    print_section("Audio File Setup")
    
    audio_dir = Path("data/sample_audio")
    audio_dir.mkdir(parents=True, exist_ok=True)
    
    placeholder_file = audio_dir / "README.md"
    placeholder_content = """# Sample Audio Directory

Place your audio files here for processing.

## Supported Formats
- MP3 (.mp3)
- WAV (.wav)
- M4A (.m4a)
- FLAC (.flac)

## Usage
Copy your `audio1.mp3` file to this directory, then run:

```bash
python main.py --audio data/sample_audio/audio1.mp3
```

Or use the interactive mode:
```bash
python main.py --interactive
```

Then type: `audio data/sample_audio/audio1.mp3`
"""
    
    with open(placeholder_file, 'w') as f:
        f.write(placeholder_content)
    
    print(f"📁 Audio directory created at: {audio_dir}")
    print(f"📄 Instructions saved to: {placeholder_file}")
    print(f"🎵 Place your audio1.mp3 file in {audio_dir}")
    
    return True

def show_usage_instructions():
    """Show usage instructions"""
    print_section("Usage Instructions")
    
    instructions = """
🎯 Quick Start Commands:

1. 📋 Run demo with sample transcript:
   python main.py --demo

2. 🎵 Process your audio file:
   python main.py --audio data/sample_audio/audio1.mp3

3. 🔄 Interactive mode:
   python main.py --interactive

4. 📊 Run evaluation suite:
   python main.py --eval

5. ⚙️ Check configuration:
   python main.py --config-check

6. 🧪 Run tests:
   python -m pytest tests/ -v

📚 Additional Information:
- Check README.md for detailed documentation
- Edit .env file to customize settings
- View sample data in data/ directory
- All processing uses mock mode by default for testing

🚀 Ready to analyze your meeting audio!
"""
    
    print(instructions)

def main():
    """Main setup function"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║       🛠️  HOMSA Agent Setup & Installation Script           ║
║                                                              ║
║    Setting up HyperOptimizedMeetingSynthesisAgent v1.0.0    ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    success_count = 0
    total_steps = 5
    
    # Step 1: Check Python version
    if check_python_version():
        success_count += 1
    
    # Step 2: Install dependencies
    if install_dependencies():
        success_count += 1
    
    # Step 3: Setup environment
    if setup_environment():
        success_count += 1
    
    # Step 4: Test functionality
    if test_basic_functionality():
        success_count += 1
    
    # Step 5: Setup audio directory
    if create_sample_audio_placeholder():
        success_count += 1
    
    # Show results
    print_section("Setup Complete")
    
    print(f"✅ Setup completed: {success_count}/{total_steps} steps successful")
    
    if success_count == total_steps:
        print("🎉 All setup steps completed successfully!")
        show_usage_instructions()
    else:
        print(f"⚠️ Some steps had issues, but you can still try using the system")
        print(f"💡 Check the error messages above for troubleshooting")
        show_usage_instructions()

if __name__ == "__main__":
    main()