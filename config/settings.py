"""
Configuration management for HOMSA Agent
"""

import os
from typing import Dict, Any, Optional
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_file = Path(__file__).parent.parent.parent / ".env"
if env_file.exists():
    load_dotenv(env_file)


class HOMSAConfig:
    """Configuration manager for HOMSA Agent"""
    
    def __init__(self):
        """Initialize configuration from environment variables"""
        
        # Agent settings
        self.version = os.getenv("HOMSA_VERSION", "1.0.0")
        self.mock_mode = os.getenv("HOMSA_MOCK_MODE", "true").lower() == "true"
        self.log_level = os.getenv("HOMSA_LOG_LEVEL", "INFO")
        
        # Google Cloud settings
        self.google_cloud_project = os.getenv("GOOGLE_CLOUD_PROJECT")
        self.google_credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        
        # Speech processing settings
        self.speech_language = os.getenv("SPEECH_TO_TEXT_LANGUAGE", "en-US")
        self.enable_diarization = os.getenv("SPEECH_TO_TEXT_ENABLE_DIARIZATION", "true").lower() == "true"
        self.max_speakers = int(os.getenv("SPEECH_TO_TEXT_MAX_SPEAKERS", "10"))
        
        # Model settings
        self.extraction_model = os.getenv("MODEL_EXTRACTION_ENGINE", "gemini-3-pro")
        self.conflict_model = os.getenv("MODEL_CONFLICT_ENGINE", "gemini-3-flash")
        self.tool_model = os.getenv("MODEL_TOOL_ENGINE", "gemini-3-flash")
        self.model_temperature = float(os.getenv("MODEL_TEMPERATURE", "0.2"))
        self.model_max_tokens = int(os.getenv("MODEL_MAX_TOKENS", "4000"))
        
        # Processing limits
        self.max_audio_file_size_mb = int(os.getenv("MAX_AUDIO_FILE_SIZE_MB", "100"))
        self.max_processing_time_seconds = int(os.getenv("MAX_PROCESSING_TIME_SECONDS", "300"))
        
        # Feature flags
        self.enable_conflict_detection = os.getenv("ENABLE_CONFLICT_DETECTION", "true").lower() == "true"
        self.enable_auto_task_creation = os.getenv("ENABLE_AUTO_TASK_CREATION", "true").lower() == "true"
        self.enable_auto_meeting_scheduling = os.getenv("ENABLE_AUTO_MEETING_SCHEDULING", "true").lower() == "true"
        
        # External API settings
        self.jira_base_url = os.getenv("JIRA_BASE_URL")
        self.jira_api_token = os.getenv("JIRA_API_TOKEN")
        self.jira_project_key = os.getenv("JIRA_PROJECT_KEY")
        
        self.slack_bot_token = os.getenv("SLACK_BOT_TOKEN")
        self.slack_default_channel = os.getenv("SLACK_DEFAULT_CHANNEL", "general")
        
        self.calendar_credentials_path = os.getenv("GOOGLE_CALENDAR_CREDENTIALS")
        
        # Vector search settings
        self.vector_search_endpoint = os.getenv("VECTOR_SEARCH_INDEX_ENDPOINT")
        self.vector_search_index_id = os.getenv("VECTOR_SEARCH_DEPLOYED_INDEX_ID")
        
        # Evaluation settings
        self.evaluation_ground_truth_path = os.getenv("EVALUATION_GROUND_TRUTH_PATH", "./data/ground_truth/")
        self.evaluation_metrics_output_path = os.getenv("EVALUATION_METRICS_OUTPUT_PATH", "./data/metrics/")
        self.enable_evaluation_mode = os.getenv("ENABLE_EVALUATION_MODE", "false").lower() == "true"
    
    def get_audio_config(self) -> Dict[str, Any]:
        """Get audio processing configuration"""
        return {
            "mock_mode": self.mock_mode,
            "language": self.speech_language,
            "enable_diarization": self.enable_diarization,
            "max_speakers": self.max_speakers,
            "max_file_size_mb": self.max_audio_file_size_mb,
            "google_cloud_credentials": self.google_credentials_path
        }
    
    def get_tools_config(self) -> Dict[str, Any]:
        """Get tools configuration"""
        return {
            "mock_mode": self.mock_mode,
            "api_endpoints": {
                "jira": {
                    "base_url": self.jira_base_url,
                    "api_token": self.jira_api_token,
                    "project_key": self.jira_project_key
                },
                "slack": {
                    "bot_token": self.slack_bot_token,
                    "default_channel": self.slack_default_channel
                },
                "calendar": {
                    "credentials_path": self.calendar_credentials_path
                }
            },
            "enable_auto_task_creation": self.enable_auto_task_creation,
            "enable_auto_meeting_scheduling": self.enable_auto_meeting_scheduling
        }
    
    def get_model_config(self) -> Dict[str, Any]:
        """Get AI model configuration"""
        return {
            "extraction_model": self.extraction_model,
            "conflict_model": self.conflict_model,
            "tool_model": self.tool_model,
            "temperature": self.model_temperature,
            "max_tokens": self.model_max_tokens,
            "google_cloud_project": self.google_cloud_project,
            "credentials_path": self.google_credentials_path,
            "mock_mode": self.mock_mode
        }
    
    def get_vector_search_config(self) -> Dict[str, Any]:
        """Get vector search configuration"""
        return {
            "endpoint": self.vector_search_endpoint,
            "index_id": self.vector_search_index_id,
            "enable_conflict_detection": self.enable_conflict_detection,
            "mock_mode": self.mock_mode
        }
    
    def get_evaluation_config(self) -> Dict[str, Any]:
        """Get evaluation configuration"""
        return {
            "enable_evaluation_mode": self.enable_evaluation_mode,
            "ground_truth_path": self.evaluation_ground_truth_path,
            "metrics_output_path": self.evaluation_metrics_output_path
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return {
            "version": self.version,
            "mock_mode": self.mock_mode,
            "log_level": self.log_level,
            "audio": self.get_audio_config(),
            "tools": self.get_tools_config(),
            "models": self.get_model_config(),
            "vector_search": self.get_vector_search_config(),
            "evaluation": self.get_evaluation_config()
        }
    
    def validate(self) -> tuple[bool, list[str]]:
        """Validate configuration and return status and errors"""
        errors = []
        
        # Check required settings for production mode
        if not self.mock_mode:
            if not self.google_cloud_project:
                errors.append("GOOGLE_CLOUD_PROJECT is required for production mode")
            
            if not self.google_credentials_path:
                errors.append("GOOGLE_APPLICATION_CREDENTIALS is required for production mode")
            
            if self.enable_auto_task_creation and not self.jira_api_token:
                errors.append("JIRA_API_TOKEN is required when auto task creation is enabled")
            
            if not self.slack_bot_token:
                errors.append("SLACK_BOT_TOKEN is required for production mode")
        
        # Check file paths exist
        if self.google_credentials_path and not os.path.exists(self.google_credentials_path):
            errors.append(f"Google credentials file not found: {self.google_credentials_path}")
        
        if self.calendar_credentials_path and not os.path.exists(self.calendar_credentials_path):
            errors.append(f"Calendar credentials file not found: {self.calendar_credentials_path}")
        
        # Check numeric ranges
        if self.model_temperature < 0 or self.model_temperature > 1:
            errors.append("MODEL_TEMPERATURE must be between 0 and 1")
        
        if self.max_audio_file_size_mb <= 0:
            errors.append("MAX_AUDIO_FILE_SIZE_MB must be positive")
        
        return len(errors) == 0, errors


# Global configuration instance
config = HOMSAConfig()