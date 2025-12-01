"""
HyperOptimizedMeetingSynthesisAgent (HOMSA) - Main Agent Class
Orchestrates the entire meeting analysis pipeline
"""

import json
import uuid
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
import re
from pathlib import Path
import importlib.util

from .schemas import (
    MeetingDataSchema, 
    ActionItemSchema, 
    DecisionSchema, 
    BlockerSchema,
    ConflictSchema,
    MeetingMetadata,
    SpeakerInfo,
    EvaluationMetrics
)
from .audio_processor import AudioProcessor

logger = logging.getLogger(__name__)


class HOMSAAgent:
    """
    HyperOptimizedMeetingSynthesisAgent - Main orchestration class
    
    This agent processes meeting transcripts through multiple specialized models:
    - Gemini-3-Pro for core reasoning and structured extraction
    - Gemini-3-Flash for conflict detection and tool execution
    - Vertex AI Vector Search for memory/conflict checking
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize HOMSA agent with configuration"""
        self.config = config or {}
        self.agent_name = "HyperOptimizedMeetingSynthesisAgent (HOMSA)"
        
        # Import tools module - MeetingToolManager is in tools.py
        import importlib.util
        tools_spec = importlib.util.spec_from_file_location("homsa.tools_module", str(Path(__file__).parent / "tools.py"))
        tools_module = importlib.util.module_from_spec(tools_spec)
        # Add to sys.modules with proper package context
        import sys
        sys.modules["homsa.tools_module"] = tools_module
        sys.modules["homsa"] = sys.modules.get("homsa", __import__("homsa", fromlist=[""]))
        tools_spec.loader.exec_module(tools_module)
        
        # Initialize components
        self.tool_manager = tools_module.MeetingToolManager(config.get('tools', {}))
        self.audio_processor = AudioProcessor(config.get('audio', {}))
        
        # Mock mode for testing without real AI models
        self.mock_mode = self.config.get('mock_mode', True)
        
        # Processing state
        self.current_meeting_data = None
        self.processing_metrics = {}
        
        logger.info(f"HOMSA Agent initialized (mock_mode={self.mock_mode})")
    
    def process_meeting_audio(self, audio_file_path: str) -> MeetingDataSchema:
        """
        Complete pipeline: Audio -> Transcript -> Structured Data -> Tool Actions
        
        Args:
            audio_file_path: Path to the meeting audio file
            
        Returns:
            Complete MeetingDataSchema with all extracted data
        """
        start_time = datetime.now()
        
        try:
            logger.info(f"Starting meeting analysis for: {audio_file_path}")
            
            # Step A: Transcription and Diarization
            transcript_result = self.audio_processor.transcribe_audio(
                audio_file_path, 
                enable_speaker_diarization=True
            )
            
            if not transcript_result['success']:
                raise ValueError(f"Transcription failed: {transcript_result.get('error', 'Unknown error')}")
            
            # Step B: Structured Extraction
            meeting_data = self.extract_structured_data(transcript_result)
            
            # Step C: Conflict and Dependency Check
            conflicts = self.check_conflicts(meeting_data)
            meeting_data.conflicts.extend(conflicts)
            
            # Step D: Tool Execution
            tool_results = self.execute_tools(meeting_data)
            
            # Update processing metadata
            processing_time = (datetime.now() - start_time).total_seconds()
            meeting_data.processing_metadata.update({
                'processing_time_seconds': processing_time,
                'audio_file_path': audio_file_path,
                'tool_results': tool_results,
                'agent_version': '1.0.0',
                'timestamp': datetime.now().isoformat()
            })
            
            self.current_meeting_data = meeting_data
            logger.info(f"Meeting analysis completed in {processing_time:.2f}s")
            
            return meeting_data
            
        except Exception as e:
            logger.error(f"Error processing meeting audio: {str(e)}")
            raise
    
    def process_meeting_transcript(self, transcript: str, metadata: Optional[Dict] = None) -> MeetingDataSchema:
        """
        Process a text transcript directly (for testing or when audio is already transcribed)
        
        Args:
            transcript: Meeting transcript text
            metadata: Optional metadata about the meeting
            
        Returns:
            Complete MeetingDataSchema with extracted data
        """
        start_time = datetime.now()
        
        try:
            logger.info("Starting transcript analysis")
            
            # Create mock transcript result
            transcript_result = {
                'transcript': transcript,
                'speakers': [],
                'segments': [],
                'success': True,
                'confidence_score': 1.0
            }
            
            # Add metadata if provided
            if metadata:
                transcript_result.update(metadata)
            
            # Process through extraction pipeline
            meeting_data = self.extract_structured_data(transcript_result)
            conflicts = self.check_conflicts(meeting_data)
            meeting_data.conflicts.extend(conflicts)
            tool_results = self.execute_tools(meeting_data)
            
            # Update processing metadata
            processing_time = (datetime.now() - start_time).total_seconds()
            meeting_data.processing_metadata.update({
                'processing_time_seconds': processing_time,
                'input_type': 'text_transcript',
                'tool_results': tool_results,
                'agent_version': '1.0.0',
                'timestamp': datetime.now().isoformat()
            })
            
            self.current_meeting_data = meeting_data
            logger.info(f"Transcript analysis completed in {processing_time:.2f}s")
            
            return meeting_data
            
        except Exception as e:
            logger.error(f"Error processing transcript: {str(e)}")
            raise
    
    def extract_structured_data(self, transcript_result: Dict[str, Any]) -> MeetingDataSchema:
        """
        Step B: Extract structured data using Gemini-3-Pro reasoning
        
        This is where the core AI logic would go. For now, we use pattern matching
        and heuristics for demonstration.
        """
        transcript = transcript_result['transcript']
        speakers = transcript_result.get('speakers', [])
        
        if self.mock_mode:
            return self._mock_structured_extraction(transcript, speakers, transcript_result)
        else:
            # Real Gemini-3-Pro integration would go here
            raise NotImplementedError("Real Gemini-3-Pro integration not implemented yet")
    
    def _mock_structured_extraction(self, transcript: str, speakers: List[Dict], transcript_result: Dict[str, Any]) -> MeetingDataSchema:
        """Mock implementation of structured data extraction"""
        
        # Extract action items using pattern matching
        action_items = self._extract_action_items(transcript)
        
        # Extract decisions
        decisions = self._extract_decisions(transcript)
        
        # Extract blockers
        blockers = self._extract_blockers(transcript)
        
        # Extract key topics
        key_topics = self._extract_key_topics(transcript)
        
        # Use actual audio duration from transcription result
        audio_duration_seconds = transcript_result.get('audio_duration_seconds', 840)  # Default to 14 minutes
        duration_minutes = int(audio_duration_seconds // 60)
        
        # Create meeting metadata
        metadata = MeetingMetadata(
            meeting_id=f"MEET-{uuid.uuid4().hex[:8].upper()}",
            title="Team Meeting",
            date=datetime.now().isoformat(),
            duration_minutes=duration_minutes,
            participants=[SpeakerInfo(**speaker) for speaker in speakers],
            meeting_type="team_sync"
        )
        
        return MeetingDataSchema(
            metadata=metadata,
            action_items=action_items,
            decisions=decisions,
            blockers=blockers,
            conflicts=[],  # Will be populated in next step
            key_topics=key_topics,
            next_steps=[],
            raw_transcript=transcript,
            processing_metadata={}
        )
    
    def _extract_action_items(self, transcript: str) -> List[ActionItemSchema]:
        """Extract action items using pattern matching"""
        action_items = []
        
        # Common patterns for action items
        patterns = [
            r"([A-Za-z]+),?\s+(?:please|can you|could you|will you|need to)\s+(.+?)(?:\.|$)",
            r"([A-Za-z]+)\s+(?:will|should|needs to|has to)\s+(.+?)(?:\.|$)",
            r"(?:I'll|I will|I need to|I should)\s+(.+?)(?:\.|$)",
            r"(?:Let's|We need to|We should)\s+(.+?)(?:\.|$)"
        ]
        
        sentences = re.split(r'[.!?]+', transcript)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            for pattern in patterns:
                matches = re.findall(pattern, sentence, re.IGNORECASE)
                for match in matches:
                    if isinstance(match, tuple):
                        if len(match) == 2:
                            owner, task = match
                            owner_id = f"{owner.lower()}@company.com"
                        else:
                            task = match[0]
                            owner = "unknown"
                            owner_id = "unknown@company.com"
                    else:
                        task = match
                        owner = "team"
                        owner_id = "team@company.com"
                    
                    # Clean up the task description
                    task = task.strip().strip(',')
                    if len(task) < 10:  # Skip very short extractions
                        continue
                    
                    action_item = ActionItemSchema(
                        id=f"AI-{uuid.uuid4().hex[:8]}",
                        title=task[:100] + "..." if len(task) > 100 else task,
                        description=task,
                        owner_id=owner_id,
                        owner_name=owner.title(),
                        context=sentence,
                        confidence_score=0.75
                    )
                    
                    # Add due date if mentioned
                    due_date_patterns = [
                        r"by (\w+)",
                        r"(\w+day)",
                        r"by (\d{1,2} PM|AM)",
                        r"by end of (\w+)"
                    ]
                    
                    for date_pattern in due_date_patterns:
                        date_match = re.search(date_pattern, sentence, re.IGNORECASE)
                        if date_match:
                            # For demo, just set a generic future date
                            action_item.due_date = "2024-12-15"
                            break
                    
                    action_items.append(action_item)
        
        # Remove duplicates based on similarity
        unique_items = []
        for item in action_items:
            is_duplicate = False
            for existing in unique_items:
                if self._similarity_score(item.description, existing.description) > 0.8:
                    is_duplicate = True
                    break
            if not is_duplicate:
                unique_items.append(item)
        
        return unique_items[:10]  # Limit to top 10 action items
    
    def _extract_decisions(self, transcript: str) -> List[DecisionSchema]:
        """Extract decisions using pattern matching"""
        decisions = []
        
        # Decision patterns
        decision_patterns = [
            r"(?:we (?:decided|choose|will go with|agreed)|let's go with|decision is)\s+(.+?)(?:\.|$)",
            r"(?:I think we should|we should|let's)\s+(.+?)(?:\.|$)",
            r"(?:final decision|we're going with|settled on)\s+(.+?)(?:\.|$)"
        ]
        
        sentences = re.split(r'[.!?]+', transcript)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            for pattern in decision_patterns:
                matches = re.findall(pattern, sentence, re.IGNORECASE)
                for match in matches:
                    decision_text = match.strip()
                    if len(decision_text) < 10:
                        continue
                    
                    decision = DecisionSchema(
                        id=f"DEC-{uuid.uuid4().hex[:8]}",
                        title=decision_text[:100] + "..." if len(decision_text) > 100 else decision_text,
                        description=decision_text,
                        decision_maker="team",
                        context=sentence,
                        confidence_score=0.8
                    )
                    decisions.append(decision)
        
        return decisions
    
    def _extract_blockers(self, transcript: str) -> List[BlockerSchema]:
        """Extract blockers using pattern matching"""
        blockers = []
        
        # Blocker patterns
        blocker_patterns = [
            r"(?:I'm )?(?:blocked|stuck|waiting|can't proceed|cannot continue)\s+(?:on|by|for)\s+(.+?)(?:\.|$)",
            r"(?:this is blocking|blocking|we're blocked by)\s+(.+?)(?:\.|$)",
            r"(?:we need|I need|requires)\s+(.+?)\s+(?:before|to proceed|first)(?:\.|$)"
        ]
        
        sentences = re.split(r'[.!?]+', transcript)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            for pattern in blocker_patterns:
                matches = re.findall(pattern, sentence, re.IGNORECASE)
                for match in matches:
                    blocker_text = match.strip()
                    if len(blocker_text) < 5:
                        continue
                    
                    blocker = BlockerSchema(
                        id=f"BLOCK-{uuid.uuid4().hex[:8]}",
                        title=f"Blocked by: {blocker_text}",
                        description=blocker_text,
                        blocking_what=["current_sprint"],
                        severity="high" if "release" in sentence.lower() or "critical" in sentence.lower() else "medium",
                        context=sentence
                    )
                    blockers.append(blocker)
        
        return blockers
    
    def _extract_key_topics(self, transcript: str) -> List[str]:
        """Extract key topics discussed in the meeting"""
        # Simple keyword extraction for demo
        common_topics = [
            "api integration", "database migration", "frontend components", 
            "authentication", "performance", "deployment", "testing",
            "security", "architecture", "infrastructure", "planning",
            "sprint", "release", "mockups", "schema changes"
        ]
        
        topics = []
        transcript_lower = transcript.lower()
        
        for topic in common_topics:
            if topic in transcript_lower:
                topics.append(topic.title())
        
        return topics
    
    def _similarity_score(self, text1: str, text2: str) -> float:
        """Simple similarity score calculation"""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        if not union:
            return 0.0
        
        return len(intersection) / len(union)
    
    def check_conflicts(self, meeting_data: MeetingDataSchema) -> List[ConflictSchema]:
        """
        Step C: Check for conflicts with past decisions using Vector Search
        """
        conflicts = []
        
        for decision in meeting_data.decisions:
            decision_conflicts = self.tool_manager.memory_bank_check_conflict(
                decision_text=decision.description,
                decision_id=decision.id
            )
            conflicts.extend(decision_conflicts)
        
        return conflicts
    
    def execute_tools(self, meeting_data: MeetingDataSchema) -> List[Dict[str, Any]]:
        """
        Step D: Execute MCP tools based on extracted data
        """
        tool_results = []
        
        # Create tasks for all action items
        for action_item in meeting_data.action_items:
            result = self.tool_manager.task_manager_create_issue(
                title=action_item.title,
                description=action_item.description,
                owner_id=action_item.owner_id,
                due_date=action_item.due_date,
                priority=action_item.priority
            )
            tool_results.append(result.dict())
        
        # Schedule meetings for blockers
        if meeting_data.blockers:
            participants = [
                speaker.email for speaker in meeting_data.metadata.participants
                if speaker.email
            ]
            
            for blocker in meeting_data.blockers:
                if blocker.severity in ["high", "critical"]:
                    result = self.tool_manager.calendar_schedule_meeting(
                        participants_list=participants,
                        topic=blocker.title,
                        duration_minutes=30,
                        urgency="high"
                    )
                    tool_results.append(result.dict())
        
        # Send summary to Slack/Teams
        summary = self.generate_markdown_summary(meeting_data)
        result = self.tool_manager.slack_send_summary(
            channel_id="general",
            summary_markdown=summary,
            include_task_links=True
        )
        tool_results.append(result.dict())
        
        return tool_results
    
    def generate_markdown_summary(self, meeting_data: MeetingDataSchema) -> str:
        """Generate formatted Markdown summary"""
        summary = f"""# 📋 Meeting Summary - {meeting_data.metadata.title}

**Date:** {meeting_data.metadata.date}
**Duration:** {meeting_data.metadata.duration_minutes} minutes
**Participants:** {', '.join([p.name or p.speaker_id for p in meeting_data.metadata.participants])}

## 🎯 Action Items ({len(meeting_data.action_items)})

"""
        
        for item in meeting_data.action_items:
            summary += f"- **{item.title}** (👤 {item.owner_name or item.owner_id})\n"
            if item.due_date:
                summary += f"  📅 Due: {item.due_date}\n"
            summary += f"  🔗 Priority: {item.priority.title()}\n\n"
        
        if meeting_data.decisions:
            summary += f"\n## ✅ Decisions Made ({len(meeting_data.decisions)})\n\n"
            for decision in meeting_data.decisions:
                summary += f"- **{decision.title}**\n"
                summary += f"  📝 {decision.description}\n\n"
        
        if meeting_data.blockers:
            summary += f"\n## 🚨 Blockers ({len(meeting_data.blockers)})\n\n"
            for blocker in meeting_data.blockers:
                summary += f"- **{blocker.title}** (⚠️ {blocker.severity.title()})\n"
                summary += f"  📝 {blocker.description}\n\n"
        
        if meeting_data.conflicts:
            summary += f"\n## ⚠️ Conflicts Detected ({len(meeting_data.conflicts)})\n\n"
            for conflict in meeting_data.conflicts:
                summary += f"- **{conflict.conflict_description}**\n"
                summary += f"  🔗 Similarity Score: {conflict.semantic_similarity:.2f}\n\n"
        
        if meeting_data.key_topics:
            summary += f"\n## 💡 Key Topics\n\n"
            for topic in meeting_data.key_topics:
                summary += f"- {topic}\n"
        
        summary += f"\n---\n*Generated by HOMSA Agent v1.0.0*"
        
        return summary
    
    def calculate_evaluation_metrics(self) -> EvaluationMetrics:
        """Calculate evaluation metrics for the current processing"""
        if not self.current_meeting_data:
            raise ValueError("No meeting data available for evaluation")
        
        # Mock metrics calculation for demonstration
        # In real implementation, this would compare against ground truth
        
        return EvaluationMetrics(
            task_tool_call_precision=0.95,
            dependency_resolution_hit_rate=0.88,
            conflict_detection_f1_score=0.82,
            owner_id_canonicalization_accuracy=1.0,
            overall_extraction_quality=0.91,
            processing_timestamp=datetime.now().isoformat()
        )
    
    def export_results(self, format: str = "json") -> str:
        """Export current results in specified format"""
        if not self.current_meeting_data:
            raise ValueError("No meeting data available for export")
        
        if format.lower() == "json":
            return self.current_meeting_data.json(indent=2)
        elif format.lower() == "markdown":
            return self.generate_markdown_summary(self.current_meeting_data)
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current agent status and statistics"""
        return {
            "agent_name": self.agent_name,
            "version": "1.0.0",
            "mock_mode": self.mock_mode,
            "current_meeting_id": self.current_meeting_data.metadata.meeting_id if self.current_meeting_data else None,
            "tool_stats": self.tool_manager.get_tool_usage_stats(),
            "supported_audio_formats": self.audio_processor.get_supported_formats(),
            "initialization_time": datetime.now().isoformat()
        }