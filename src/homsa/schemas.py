"""
JSON Schemas and Data Models for HOMSA Agent
Defines strict data structures for meeting analysis and extraction
"""

from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field, validator
from datetime import datetime
from enum import Enum


class PriorityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    COMPLETED = "completed"


class ConflictSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium" 
    HIGH = "high"
    CRITICAL = "critical"


class SpeakerInfo(BaseModel):
    """Speaker identification information"""
    speaker_id: str = Field(..., description="Unique identifier for the speaker")
    name: Optional[str] = Field(None, description="Speaker's name if identified")
    email: Optional[str] = Field(None, description="Speaker's email if available")
    canonical_id: Optional[str] = Field(None, description="Canonical internal user ID")


class ActionItemSchema(BaseModel):
    """Schema for individual action items extracted from meetings"""
    id: str = Field(..., description="Unique identifier for the action item")
    title: str = Field(..., min_length=5, max_length=200, description="Clear, actionable title")
    description: str = Field(..., min_length=10, description="Detailed description of the task")
    owner_id: str = Field(..., description="Canonical ID of the person responsible")
    owner_name: Optional[str] = Field(None, description="Human-readable name of the owner")
    due_date: Optional[str] = Field(None, description="Due date in ISO format (YYYY-MM-DD)")
    priority: PriorityLevel = Field(default=PriorityLevel.MEDIUM, description="Task priority level")
    status: TaskStatus = Field(default=TaskStatus.TODO, description="Current status of the task")
    dependencies: List[str] = Field(default_factory=list, description="List of dependent action item IDs")
    context: str = Field(..., description="Original context from the meeting transcript")
    confidence_score: float = Field(
        ..., 
        ge=0.0, 
        le=1.0, 
        description="Confidence score for extraction accuracy"
    )
    
    @validator('due_date')
    def validate_due_date(cls, v):
        if v is not None:
            try:
                datetime.fromisoformat(v.replace('Z', '+00:00'))
            except ValueError:
                raise ValueError('Due date must be in ISO format')
        return v


class DecisionSchema(BaseModel):
    """Schema for decisions made during meetings"""
    id: str = Field(..., description="Unique identifier for the decision")
    title: str = Field(..., min_length=5, max_length=200, description="Brief decision summary")
    description: str = Field(..., description="Full description of the decision")
    decision_maker: str = Field(..., description="Person or group who made the decision")
    rationale: Optional[str] = Field(None, description="Reasoning behind the decision")
    alternatives_considered: List[str] = Field(
        default_factory=list, 
        description="Alternative options that were discussed"
    )
    impact_level: PriorityLevel = Field(
        default=PriorityLevel.MEDIUM, 
        description="Expected impact of this decision"
    )
    affected_stakeholders: List[str] = Field(
        default_factory=list, 
        description="List of people/teams affected by this decision"
    )
    implementation_date: Optional[str] = Field(None, description="When the decision takes effect")
    context: str = Field(..., description="Original context from the meeting transcript")
    confidence_score: float = Field(
        ..., 
        ge=0.0, 
        le=1.0, 
        description="Confidence score for extraction accuracy"
    )


class BlockerSchema(BaseModel):
    """Schema for blockers identified in meetings"""
    id: str = Field(..., description="Unique identifier for the blocker")
    title: str = Field(..., description="Brief description of the blocker")
    description: str = Field(..., description="Detailed description of the blocking issue")
    blocking_what: List[str] = Field(..., description="What this blocker is preventing")
    owner_id: Optional[str] = Field(None, description="Person responsible for resolving")
    severity: ConflictSeverity = Field(default=ConflictSeverity.MEDIUM, description="Blocker severity")
    suggested_resolution: Optional[str] = Field(None, description="Suggested way to resolve")
    context: str = Field(..., description="Original context from the meeting transcript")


class ConflictSchema(BaseModel):
    """Schema for conflicts detected with past decisions"""
    conflict_id: str = Field(..., description="Unique identifier for the conflict")
    current_decision_id: str = Field(..., description="ID of the current decision")
    past_decision_id: str = Field(..., description="ID of the conflicting past decision")
    conflict_description: str = Field(..., description="Description of the conflict")
    severity: ConflictSeverity = Field(default=ConflictSeverity.MEDIUM, description="Conflict severity")
    semantic_similarity: float = Field(
        ..., 
        ge=0.0, 
        le=1.0, 
        description="Semantic similarity score between decisions"
    )
    resolution_required: bool = Field(
        default=True, 
        description="Whether this conflict requires immediate resolution"
    )


class MeetingMetadata(BaseModel):
    """Metadata about the meeting"""
    meeting_id: str = Field(..., description="Unique identifier for the meeting")
    title: Optional[str] = Field(None, description="Meeting title")
    date: str = Field(..., description="Meeting date in ISO format")
    duration_minutes: Optional[int] = Field(None, description="Meeting duration")
    participants: List[SpeakerInfo] = Field(default_factory=list, description="Meeting participants")
    meeting_type: Optional[str] = Field(None, description="Type of meeting (standup, planning, etc.)")


class MeetingDataSchema(BaseModel):
    """Complete schema for all extracted meeting data"""
    metadata: MeetingMetadata = Field(..., description="Meeting metadata")
    action_items: List[ActionItemSchema] = Field(
        default_factory=list, 
        description="Extracted action items"
    )
    decisions: List[DecisionSchema] = Field(
        default_factory=list, 
        description="Decisions made during the meeting"
    )
    blockers: List[BlockerSchema] = Field(
        default_factory=list, 
        description="Blockers identified"
    )
    conflicts: List[ConflictSchema] = Field(
        default_factory=list, 
        description="Conflicts with past decisions"
    )
    key_topics: List[str] = Field(
        default_factory=list, 
        description="Main topics discussed"
    )
    next_steps: List[str] = Field(
        default_factory=list, 
        description="General next steps mentioned"
    )
    raw_transcript: str = Field(..., description="Original meeting transcript")
    processing_metadata: Dict[str, Any] = Field(
        default_factory=dict, 
        description="Metadata about the processing"
    )
    
    @validator('action_items')
    def validate_action_items(cls, v):
        """Ensure all action items have unique IDs"""
        ids = [item.id for item in v]
        if len(ids) != len(set(ids)):
            raise ValueError('Action item IDs must be unique')
        return v
    
    @validator('decisions')
    def validate_decisions(cls, v):
        """Ensure all decisions have unique IDs"""
        ids = [decision.id for decision in v]
        if len(ids) != len(set(ids)):
            raise ValueError('Decision IDs must be unique')
        return v


class ToolResponseSchema(BaseModel):
    """Schema for responses from MCP tool calls"""
    tool_name: str = Field(..., description="Name of the tool that was called")
    status: str = Field(..., description="Success or failure status")
    response_data: Dict[str, Any] = Field(default_factory=dict, description="Tool response data")
    error_message: Optional[str] = Field(None, description="Error message if tool call failed")
    execution_time_ms: Optional[int] = Field(None, description="Tool execution time in milliseconds")


class EvaluationMetrics(BaseModel):
    """Schema for evaluation metrics and scores"""
    task_tool_call_precision: float = Field(..., ge=0.0, le=1.0)
    dependency_resolution_hit_rate: float = Field(..., ge=0.0, le=1.0)
    conflict_detection_f1_score: float = Field(..., ge=0.0, le=1.0)
    owner_id_canonicalization_accuracy: float = Field(..., ge=0.0, le=1.0)
    overall_extraction_quality: float = Field(..., ge=0.0, le=1.0)
    processing_timestamp: str = Field(..., description="When these metrics were calculated")