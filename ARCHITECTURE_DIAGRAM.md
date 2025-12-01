# HOMSA Agent Architecture Diagram

```mermaid
graph TB
    %% Input Layer
    subgraph "Input Sources"
        A1[Audio File<br/>MP3/WAV/M4A]
        A2[Text Transcript]
        A3[Web Upload]
    end

    %% Main Orchestrator
    subgraph "HOMSA Agent Orchestrator"
        B1[HOMSAAgent<br/>Main Controller]
        B2[Configuration<br/>Manager]
        B3[Performance<br/>Monitor]
    end

    %% Processing Pipeline
    subgraph "Processing Pipeline"
        C1[AudioProcessor<br/>Multi-Backend]
        C2[StructuredExtractor<br/>Gemini-3-Pro]
        C3[ConflictDetector<br/>Gemini-3-Flash + Vector]
        C4[ToolExecutor<br/>MCP Protocol]
    end

    %% Specialized Components
    subgraph "Audio Processing Agents"
        D1[Whisper Agent<br/>FREE/Unlimited]
        D2[Google Speech Agent<br/>Free/60s]
        D3[Google Cloud Agent<br/>Paid/Unlimited]
        D4[Fallback Agent<br/>Mock Data]
    end

    %% Tool Integration Layer
    subgraph "Tool Integration (MCP)"
        E1[Task Manager<br/>Jira/Asana/Linear]
        E2[Calendar Agent<br/>Google/Outlook]
        E3[Communication Agent<br/>Slack/Teams]
        E4[Memory Agent<br/>Vector Search]
    end

    %% Output Layer
    subgraph "Output Formats"
        F1[JSON Schema<br/>Structured Data]
        F2[Markdown Summary<br/>Human Readable]
        F3[Web Dashboard<br/>Interactive UI]
        F4[API Responses<br/>Programmatic]
    end

    %% Data Flow
    A1 --> B1
    A2 --> B1
    A3 --> B1

    B1 --> C1
    B1 --> C2
    B1 --> C3
    B1 --> C4

    C1 --> D1
    C1 --> D2
    C1 --> D3
    C1 --> D4

    C4 --> E1
    C4 --> E2
    C4 --> E3
    C4 --> E4

    C2 --> F1
    C3 --> F1
    C4 --> F1
    F1 --> F2
    F1 --> F3
    F1 --> F4

    %% Configuration Flow
    B2 -.-> C1
    B2 -.-> C2
    B2 -.-> C3
    B2 -.-> C4
    B2 -.-> D1
    B2 -.-> D2
    B2 -.-> D3
    B2 -.-> E1
    B2 -.-> E2
    B2 -.-> E3
    B2 -.-> E4

    %% Monitoring Flow
    B3 -.-> C1
    B3 -.-> C2
    B3 -.-> C3
    B3 -.-> C4

    %% Styling
    classDef orchestrator fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef processing fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef agents fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    classDef tools fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef io fill:#fce4ec,stroke:#880e4f,stroke-width:2px

    class B1,B2,B3 orchestrator
    class C1,C2,C3,C4 processing
    class D1,D2,D3,D4 agents
    class E1,E2,E3,E4 tools
    class A1,A2,A3,F1,F2,F3,F4 io
```

## Architecture Explanation

### **Layer 1: Input Sources**
- **Audio Files**: MP3, WAV, M4A, FLAC, etc.
- **Text Transcripts**: Direct text input for testing
- **Web Upload**: User-friendly file upload interface

### **Layer 2: Agent Orchestrator**
- **HOMSAAgent**: Main controller coordinating the entire pipeline
- **Configuration Manager**: Handles settings, API keys, model selection
- **Performance Monitor**: Tracks metrics, success rates, processing times

### **Layer 3: Processing Pipeline**
- **AudioProcessor**: Multi-backend transcription with automatic fallback
- **StructuredExtractor**: AI-powered extraction of action items, decisions, blockers
- **ConflictDetector**: Semantic search against historical data for contradictions
- **ToolExecutor**: Automated execution of extracted actions via external APIs

### **Layer 4: Specialized Agents**
- **Whisper Agent**: Primary transcription using OpenAI Whisper (FREE, unlimited)
- **Google Speech Agent**: Backup using Google Speech Recognition (free, 60s limit)
- **Google Cloud Agent**: Production-grade using Google Cloud Speech-to-Text
- **Fallback Agent**: Mock data for testing when APIs unavailable

### **Layer 5: Tool Integration (MCP)**
- **Task Manager**: Creates issues in Jira, Asana, Linear
- **Calendar Agent**: Schedules follow-up meetings
- **Communication Agent**: Sends summaries to Slack, Teams
- **Memory Agent**: Stores and retrieves meeting history for conflict detection

### **Layer 6: Output Formats**
- **JSON Schema**: Structured data for programmatic access
- **Markdown Summary**: Human-readable meeting summaries
- **Web Dashboard**: Interactive results visualization
- **API Responses**: RESTful endpoints for integration

## Key Design Principles

### **Resilience & Fallbacks**
Each component has multiple implementation strategies:
- Transcription: Whisper → Google Speech → Google Cloud → Mock
- Extraction: Gemini-3-Pro → Gemini-3-Flash → Pattern Matching
- Tools: Real APIs → Mock Implementations → Graceful Degradation

### **Modularity & Extensibility**
- Clean interfaces between components
- MCP protocol for external tool integration
- Pydantic schemas for type safety
- Configuration-driven behavior

### **Observability & Monitoring**
- Comprehensive logging at each step
- Performance metrics collection
- Error handling with detailed context
- Processing time tracking

### **Scalability Considerations**
- Asynchronous processing for long audio files
- Stateless design for horizontal scaling
- External storage for large datasets
- Caching for repeated operations

This architecture makes HOMSA a robust, intelligent system capable of handling real-world meeting analysis with high reliability and extensibility.