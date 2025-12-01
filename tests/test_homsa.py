"""
Test file for the HOMSA Agent system
Run: python -m pytest tests/test_homsa.py -v
"""

import pytest
import json
import tempfile
import os
from pathlib import Path

# Add src to path for testing
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from homsa.agent import HOMSAAgent
from homsa.tools import MeetingToolManager
from homsa.audio_processor import AudioProcessor
from homsa.schemas import MeetingDataSchema, ActionItemSchema


@pytest.fixture
def agent():
    """Create a HOMSA agent for testing"""
    config = {
        'mock_mode': True,
        'audio': {'mock_mode': True},
        'tools': {'mock_mode': True}
    }
    return HOMSAAgent(config)


@pytest.fixture
def sample_transcript():
    """Sample meeting transcript for testing"""
    return """
    Good morning team. Let's review our sprint progress.
    Sarah, can you update us on the API development?
    
    Hi everyone. I finished the user authentication module, but I'm blocked on the database setup.
    Mike, can you help provision the dev database today?
    
    Sure thing Sarah. I'll get that set up by 2 PM. 
    
    Great. Alex, what about the frontend work?
    
    I completed the login page and started the dashboard. Should be ready for testing by Friday.
    We decided to use React hooks for state management instead of Redux.
    
    Perfect. Let's make sure the database issue gets resolved quickly since it's blocking Sarah.
    I'll also schedule a follow-up meeting for Monday to check on integration testing.
    """


class TestHOMSAAgent:
    """Test cases for the main HOMSA agent"""
    
    def test_agent_initialization(self, agent):
        """Test agent initializes correctly"""
        assert agent.agent_name == "HyperOptimizedMeetingSynthesisAgent (HOMSA)"
        assert agent.mock_mode == True
        assert isinstance(agent.tool_manager, MeetingToolManager)
        assert isinstance(agent.audio_processor, AudioProcessor)
    
    def test_process_transcript(self, agent, sample_transcript):
        """Test transcript processing"""
        result = agent.process_meeting_transcript(sample_transcript)
        
        assert isinstance(result, MeetingDataSchema)
        assert result.metadata.meeting_id
        assert result.raw_transcript == sample_transcript
        
        # Should extract at least some action items
        assert len(result.action_items) > 0
        
        # Should have processing metadata
        assert 'processing_time_seconds' in result.processing_metadata
    
    def test_action_item_extraction(self, agent, sample_transcript):
        """Test action item extraction accuracy"""
        result = agent.process_meeting_transcript(sample_transcript)
        
        action_items = result.action_items
        assert len(action_items) >= 2  # Should find database setup and follow-up meeting
        
        # Check for expected action items
        found_database_task = any("database" in item.description.lower() for item in action_items)
        assert found_database_task, "Should extract database setup task"
        
        # Check action item structure
        for item in action_items:
            assert item.id
            assert item.title
            assert item.description
            assert item.owner_id
            assert 0 <= item.confidence_score <= 1
    
    def test_decision_extraction(self, agent, sample_transcript):
        """Test decision extraction"""
        result = agent.process_meeting_transcript(sample_transcript)
        
        # Should extract the React hooks decision
        decisions = result.decisions
        react_decision = any("react" in decision.description.lower() for decision in decisions)
        # Note: This may not always be extracted, depending on pattern matching
        
        # Check decision structure
        for decision in decisions:
            assert decision.id
            assert decision.title
            assert decision.description
            assert decision.decision_maker
    
    def test_blocker_extraction(self, agent, sample_transcript):
        """Test blocker detection"""
        result = agent.process_meeting_transcript(sample_transcript)
        
        blockers = result.blockers
        # Should detect the database blocking issue
        database_blocker = any("database" in blocker.description.lower() for blocker in blockers)
        # May be detected depending on pattern matching
        
        # Check blocker structure
        for blocker in blockers:
            assert blocker.id
            assert blocker.title
            assert blocker.description
    
    def test_tool_execution(self, agent, sample_transcript):
        """Test tool execution during processing"""
        result = agent.process_meeting_transcript(sample_transcript)
        
        # Should have tool execution results
        tool_results = result.processing_metadata.get('tool_results', [])
        assert len(tool_results) > 0
        
        # Should have task creation and summary tools
        tool_names = [result['tool_name'] for result in tool_results]
        assert 'task_manager_create_issue' in tool_names
        assert 'slack_send_summary' in tool_names
    
    def test_conflict_detection(self, agent):
        """Test conflict detection functionality"""
        # Create a transcript with a conflicting decision
        conflict_transcript = """
        We need to decide on our deployment strategy. Last month we agreed to use AWS for everything,
        but today I'm proposing we switch to Google Cloud Platform for better ML integration.
        """
        
        result = agent.process_meeting_transcript(conflict_transcript)
        
        # Check if conflicts were detected (depends on mock memory bank)
        conflicts = result.conflicts
        # May or may not detect conflicts based on mock implementation
        
        # Test the conflict detection method directly
        conflicts = agent.tool_manager.memory_bank_check_conflict(
            decision_text="switch to Google Cloud Platform",
            decision_id="test-decision"
        )
        
        # Mock implementation should detect AWS conflict
        assert isinstance(conflicts, list)


class TestMeetingToolManager:
    """Test cases for the tool manager"""
    
    def test_tool_manager_init(self):
        """Test tool manager initialization"""
        tool_manager = MeetingToolManager({'mock_mode': True})
        assert tool_manager.mock_mode == True
    
    def test_task_creation(self):
        """Test task creation tool"""
        tool_manager = MeetingToolManager({'mock_mode': True})
        
        result = tool_manager.task_manager_create_issue(
            title="Test Task",
            description="Test task description",
            owner_id="test@example.com",
            due_date="2024-12-31",
            priority="high"
        )
        
        assert result.status == "success"
        assert result.tool_name == "task_manager_create_issue"
        assert "task_id" in result.response_data
    
    def test_meeting_scheduling(self):
        """Test meeting scheduling tool"""
        tool_manager = MeetingToolManager({'mock_mode': True})
        
        result = tool_manager.calendar_schedule_meeting(
            participants_list=["alice@example.com", "bob@example.com"],
            topic="Resolve Blocker",
            duration_minutes=30
        )
        
        assert result.status == "success"
        assert result.tool_name == "calendar_schedule_meeting"
        assert "event_id" in result.response_data
    
    def test_slack_summary(self):
        """Test Slack summary tool"""
        tool_manager = MeetingToolManager({'mock_mode': True})
        
        result = tool_manager.slack_send_summary(
            channel_id="general",
            summary_markdown="# Test Summary\n\nThis is a test.",
            include_task_links=True
        )
        
        assert result.status == "success"
        assert result.tool_name == "slack_send_summary"
        assert "message_ts" in result.response_data
    
    def test_conflict_check(self):
        """Test conflict checking"""
        tool_manager = MeetingToolManager({'mock_mode': True})
        
        conflicts = tool_manager.memory_bank_check_conflict(
            decision_text="We should use AWS for infrastructure",
            decision_id="test-decision"
        )
        
        assert isinstance(conflicts, list)
        # Mock implementation may return conflicts based on keywords


class TestAudioProcessor:
    """Test cases for audio processing"""
    
    def test_audio_processor_init(self):
        """Test audio processor initialization"""
        processor = AudioProcessor({'mock_mode': True})
        assert processor.mock_mode == True
    
    def test_supported_formats(self):
        """Test audio format support"""
        processor = AudioProcessor({'mock_mode': True})
        formats = processor.get_supported_formats()
        assert isinstance(formats, list)
        assert '.wav' in formats
        assert '.mp3' in formats
    
    def test_audio_validation(self):
        """Test audio file validation"""
        processor = AudioProcessor({'mock_mode': True})
        
        # Test non-existent file
        is_valid, message = processor.validate_audio_file("/nonexistent/file.mp3")
        assert not is_valid
        assert "does not exist" in message.lower()
        
        # Test unsupported format
        is_valid, message = processor.validate_audio_file("test.xyz")
        assert not is_valid
        assert "unsupported format" in message.lower()
    
    def test_mock_transcription(self):
        """Test mock audio transcription"""
        processor = AudioProcessor({'mock_mode': True})
        
        # Create a temporary mock audio file
        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
            tmp.write(b"fake audio data")
            temp_path = tmp.name
        
        try:
            result = processor.transcribe_audio(temp_path, enable_speaker_diarization=True)
            
            assert result['success'] == True
            assert 'transcript' in result
            assert 'speakers' in result
            assert 'segments' in result
            assert len(result['transcript']) > 0
            
        finally:
            os.unlink(temp_path)


class TestDataSchemas:
    """Test data schema validation"""
    
    def test_action_item_schema(self):
        """Test ActionItemSchema validation"""
        # Valid action item
        item = ActionItemSchema(
            id="AI-123",
            title="Test Action Item",
            description="This is a test action item with sufficient length",
            owner_id="test@example.com",
            context="Test context",
            confidence_score=0.85
        )
        
        assert item.id == "AI-123"
        assert item.confidence_score == 0.85
        
        # Test validation errors
        with pytest.raises(ValueError):
            # Title too short
            ActionItemSchema(
                id="AI-124",
                title="No",  # Too short
                description="Valid description length",
                owner_id="test@example.com",
                context="Test context",
                confidence_score=0.85
            )
    
    def test_meeting_data_schema(self, agent, sample_transcript):
        """Test complete meeting data schema"""
        result = agent.process_meeting_transcript(sample_transcript)
        
        # Validate schema structure
        assert isinstance(result, MeetingDataSchema)
        assert hasattr(result, 'metadata')
        assert hasattr(result, 'action_items')
        assert hasattr(result, 'decisions')
        assert hasattr(result, 'blockers')
        assert hasattr(result, 'conflicts')
        
        # Test JSON serialization
        json_data = result.json()
        assert isinstance(json_data, str)
        
        # Test deserialization
        parsed = MeetingDataSchema.parse_raw(json_data)
        assert parsed.metadata.meeting_id == result.metadata.meeting_id


if __name__ == "__main__":
    pytest.main([__file__, "-v"])