"""
Model Context Protocol (MCP) Tool Manager for HOMSA
Defines external service interfaces and mock implementations
"""

import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import logging
from .schemas import (
    ActionItemSchema, 
    DecisionSchema, 
    ToolResponseSchema,
    ConflictSchema
)

logger = logging.getLogger(__name__)


class MeetingToolManager:
    """
    External services exposed to HOMSA via Model Context Protocol (MCP).
    This class provides mock implementations for testing, with interfaces
    designed for real Google Cloud/API integrations.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize tool manager with configuration"""
        self.config = config or {}
        self.mock_mode = self.config.get('mock_mode', True)
        self.api_endpoints = self.config.get('api_endpoints', {})
        
        # Mock data stores for testing
        self.mock_tasks = {}
        self.mock_calendar_events = {}
        self.mock_slack_messages = {}
        self.mock_memory_bank = []
        
        logger.info(f"MeetingToolManager initialized (mock_mode={self.mock_mode})")
    
    def task_manager_create_issue(
        self, 
        title: str, 
        description: str, 
        owner_id: str, 
        due_date: Optional[str] = None,
        priority: str = "medium"
    ) -> ToolResponseSchema:
        """
        Creates a new, high-priority task in the team's project management system (Jira/Asana).
        Must be called for every Action Item extracted.
        
        Args:
            title: Task title
            description: Detailed task description
            owner_id: Canonical ID of the task owner
            due_date: Due date in ISO format (optional)
            priority: Task priority (low, medium, high, critical)
            
        Returns:
            ToolResponseSchema with task creation result
        """
        start_time = datetime.now()
        
        try:
            if self.mock_mode:
                # Mock implementation
                task_id = f"TSK-{uuid.uuid4().hex[:8].upper()}"
                task_data = {
                    "id": task_id,
                    "title": title,
                    "description": description,
                    "owner_id": owner_id,
                    "due_date": due_date,
                    "priority": priority,
                    "status": "todo",
                    "created_at": datetime.now().isoformat(),
                    "url": f"https://mock-jira.example.com/browse/{task_id}"
                }
                
                self.mock_tasks[task_id] = task_data
                
                response_data = {
                    "task_id": task_id,
                    "url": task_data["url"],
                    "status": "created"
                }
                
            else:
                # Real API implementation would go here
                # This would call actual Jira/Asana API via Apigee
                raise NotImplementedError("Real API integration not implemented yet")
            
            execution_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return ToolResponseSchema(
                tool_name="task_manager_create_issue",
                status="success",
                response_data=response_data,
                execution_time_ms=int(execution_time)
            )
            
        except Exception as e:
            logger.error(f"Error creating task: {str(e)}")
            execution_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return ToolResponseSchema(
                tool_name="task_manager_create_issue",
                status="error",
                response_data={},
                error_message=str(e),
                execution_time_ms=int(execution_time)
            )
    
    def calendar_schedule_meeting(
        self,
        participants_list: List[str],
        topic: str,
        duration_minutes: int = 15,
        urgency: str = "high"
    ) -> ToolResponseSchema:
        """
        Proactively schedules a short follow-up meeting.
        ONLY call if a 'Blocker' or 'Unresolved Conflict' is identified in the transcript.
        
        Args:
            participants_list: List of participant email addresses
            topic: Meeting topic/subject
            duration_minutes: Meeting duration (default 15)
            urgency: Meeting urgency level
            
        Returns:
            ToolResponseSchema with calendar event result
        """
        start_time = datetime.now()
        
        try:
            if self.mock_mode:
                # Mock implementation
                event_id = f"EVT-{uuid.uuid4().hex[:8]}"
                
                # Schedule for next business day at 2 PM
                next_day = datetime.now() + timedelta(days=1)
                while next_day.weekday() > 4:  # Skip weekends
                    next_day += timedelta(days=1)
                
                meeting_time = next_day.replace(hour=14, minute=0, second=0, microsecond=0)
                
                event_data = {
                    "id": event_id,
                    "title": f"🚨 Blocker Resolution: {topic}",
                    "start_time": meeting_time.isoformat(),
                    "end_time": (meeting_time + timedelta(minutes=duration_minutes)).isoformat(),
                    "participants": participants_list,
                    "urgency": urgency,
                    "meeting_url": f"https://meet.google.com/mock-{event_id}",
                    "description": f"Urgent follow-up to resolve blocker: {topic}"
                }
                
                self.mock_calendar_events[event_id] = event_data
                
                response_data = {
                    "event_id": event_id,
                    "meeting_url": event_data["meeting_url"],
                    "scheduled_time": meeting_time.isoformat(),
                    "participants_notified": len(participants_list)
                }
                
            else:
                # Real Google Calendar API implementation would go here
                raise NotImplementedError("Real Calendar API integration not implemented yet")
            
            execution_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return ToolResponseSchema(
                tool_name="calendar_schedule_meeting",
                status="success",
                response_data=response_data,
                execution_time_ms=int(execution_time)
            )
            
        except Exception as e:
            logger.error(f"Error scheduling meeting: {str(e)}")
            execution_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return ToolResponseSchema(
                tool_name="calendar_schedule_meeting",
                status="error",
                response_data={},
                error_message=str(e),
                execution_time_ms=int(execution_time)
            )
    
    def slack_send_summary(
        self,
        channel_id: str,
        summary_markdown: str,
        include_task_links: bool = True
    ) -> ToolResponseSchema:
        """
        Distributes the final, clean, structured summary and links to the created tasks.
        Called as the final step in the workflow.
        
        Args:
            channel_id: Slack channel ID to post to
            summary_markdown: Formatted summary in Markdown
            include_task_links: Whether to include links to created tasks
            
        Returns:
            ToolResponseSchema with message posting result
        """
        start_time = datetime.now()
        
        try:
            if self.mock_mode:
                # Mock implementation
                message_ts = f"{int(datetime.now().timestamp())}.000001"
                
                # Add task links if requested
                if include_task_links and self.mock_tasks:
                    task_links = "\n\n*📋 Created Tasks:*\n"
                    for task_id, task in self.mock_tasks.items():
                        task_links += f"• <{task['url']}|{task['title']}> (👤 {task['owner_id']})\n"
                    summary_markdown += task_links
                
                message_data = {
                    "channel": channel_id,
                    "text": summary_markdown,
                    "ts": message_ts,
                    "permalink": f"https://mockteam.slack.com/archives/{channel_id}/p{message_ts.replace('.', '')}",
                    "formatted_text": summary_markdown
                }
                
                self.mock_slack_messages[message_ts] = message_data
                
                response_data = {
                    "message_ts": message_ts,
                    "permalink": message_data["permalink"],
                    "channel": channel_id,
                    "character_count": len(summary_markdown)
                }
                
            else:
                # Real Slack API implementation would go here
                raise NotImplementedError("Real Slack API integration not implemented yet")
            
            execution_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return ToolResponseSchema(
                tool_name="slack_send_summary",
                status="success", 
                response_data=response_data,
                execution_time_ms=int(execution_time)
            )
            
        except Exception as e:
            logger.error(f"Error sending Slack summary: {str(e)}")
            execution_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return ToolResponseSchema(
                tool_name="slack_send_summary",
                status="error",
                response_data={},
                error_message=str(e),
                execution_time_ms=int(execution_time)
            )
    
    def memory_bank_check_conflict(
        self,
        decision_text: str,
        decision_id: str,
        similarity_threshold: float = 0.7
    ) -> List[ConflictSchema]:
        """
        Queries the Vertex AI Vector Search index for semantically similar past decisions.
        Used to prevent contradictory or forgotten decisions.
        
        Args:
            decision_text: Text of the current decision to check
            decision_id: ID of the current decision
            similarity_threshold: Minimum similarity score to consider a conflict
            
        Returns:
            List of ConflictSchema objects representing detected conflicts
        """
        try:
            if self.mock_mode:
                # Mock implementation with sample conflicts
                conflicts = []
                
                # Add some mock past decisions to memory bank if empty
                if not self.mock_memory_bank:
                    self.mock_memory_bank = [
                        {
                            "id": "D-001",
                            "text": "We decided to use AWS for cloud infrastructure",
                            "date": "2024-10-15",
                            "embedding": [0.1, 0.2, 0.3]  # Mock embedding
                        },
                        {
                            "id": "D-002", 
                            "text": "No third-party integrations allowed for security reasons",
                            "date": "2024-11-01",
                            "embedding": [0.4, 0.5, 0.6]  # Mock embedding
                        },
                        {
                            "id": "D-003",
                            "text": "All API responses must be under 200ms",
                            "date": "2024-11-10", 
                            "embedding": [0.7, 0.8, 0.9]  # Mock embedding
                        }
                    ]
                
                # Simple keyword-based conflict detection for demo
                decision_lower = decision_text.lower()
                
                for past_decision in self.mock_memory_bank:
                    past_text_lower = past_decision["text"].lower()
                    
                    # Check for contradictory keywords
                    conflict_score = 0.0
                    
                    if "aws" in decision_lower and "gcp" in decision_lower:
                        if "aws" in past_text_lower:
                            conflict_score = 0.85
                    
                    if "third-party" in decision_lower and "integration" in decision_lower:
                        if "third-party" in past_text_lower and "security" in past_text_lower:
                            conflict_score = 0.9
                    
                    if conflict_score >= similarity_threshold:
                        conflict = ConflictSchema(
                            conflict_id=f"CONF-{uuid.uuid4().hex[:8]}",
                            current_decision_id=decision_id,
                            past_decision_id=past_decision["id"],
                            conflict_description=f"Current decision conflicts with past decision: {past_decision['text']}",
                            severity="high" if conflict_score > 0.85 else "medium",
                            semantic_similarity=conflict_score,
                            resolution_required=True
                        )
                        conflicts.append(conflict)
                
                return conflicts
                
            else:
                # Real Vertex AI Vector Search implementation would go here
                raise NotImplementedError("Real Vector Search integration not implemented yet")
                
        except Exception as e:
            logger.error(f"Error checking conflicts: {str(e)}")
            return []
    
    def get_tool_usage_stats(self) -> Dict[str, Any]:
        """Get statistics about tool usage for evaluation"""
        return {
            "tasks_created": len(self.mock_tasks),
            "meetings_scheduled": len(self.mock_calendar_events),
            "messages_sent": len(self.mock_slack_messages),
            "conflicts_checked": len(self.mock_memory_bank),
            "mock_mode": self.mock_mode
        }