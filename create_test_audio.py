"""
Audio Test Generator for HOMSA
Creates a synthetic audio file for testing when real audio isn't available
"""

import os
import sys
from pathlib import Path

def create_test_audio_file():
    """Create a test audio file for demonstration"""
    
    # Try to create a simple WAV file with text-to-speech if available
    try:
        import pyttsx3
        
        # Initialize the text-to-speech engine
        engine = pyttsx3.init()
        
        # Sample meeting content
        meeting_text = """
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
        
        # Create the audio file
        audio_path = "data/sample_audio/test_meeting.wav"
        engine.save_to_file(meeting_text, audio_path)
        engine.runAndWait()
        
        print(f"✅ Created test audio file: {audio_path}")
        return audio_path
        
    except ImportError:
        print("❌ pyttsx3 not available for audio generation")
        return None
    except Exception as e:
        print(f"❌ Error creating audio file: {str(e)}")
        return None

if __name__ == "__main__":
    create_test_audio_file()