"""
HOMSA Agent - Main Application Runner
Demo and testing interface for the HyperOptimizedMeetingSynthesisAgent
"""

import os
import sys
import json
import logging
import argparse
from pathlib import Path
from datetime import datetime

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from homsa.agent import HOMSAAgent
from homsa.schemas import MeetingDataSchema
from config.settings import config

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('homsa.log')
    ]
)

logger = logging.getLogger(__name__)


def print_banner():
    """Print application banner"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║    🤖 HOMSA - HyperOptimizedMeetingSynthesisAgent v1.0.0     ║
║                                                              ║
║    Advanced AI-powered meeting analysis and automation      ║
║    📊 Structured extraction • 🔧 Tool automation • 📝 Summary ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")


def process_audio_file(agent: HOMSAAgent, audio_path: str) -> MeetingDataSchema:
    """Process an audio file and return results"""
    print(f"\n🎵 Processing audio file: {audio_path}")
    
    # Validate audio file
    is_valid, message = agent.audio_processor.validate_audio_file(audio_path)
    if not is_valid:
        print(f"❌ Audio file validation failed: {message}")
        return None
    
    print(f"✅ Audio file validation passed")
    print(f"📄 Supported formats: {', '.join(agent.audio_processor.get_supported_formats())}")
    
    # Process the audio
    start_time = datetime.now()
    try:
        result = agent.process_meeting_audio(audio_path)
        processing_time = (datetime.now() - start_time).total_seconds()
        
        print(f"✅ Processing completed in {processing_time:.2f} seconds")
        return result
        
    except Exception as e:
        print(f"❌ Error processing audio: {str(e)}")
        return None


def process_transcript_text(agent: HOMSAAgent, transcript: str) -> MeetingDataSchema:
    """Process a text transcript and return results"""
    print(f"\n📝 Processing text transcript ({len(transcript)} characters)")
    
    start_time = datetime.now()
    try:
        result = agent.process_meeting_transcript(transcript)
        processing_time = (datetime.now() - start_time).total_seconds()
        
        print(f"✅ Processing completed in {processing_time:.2f} seconds")
        return result
        
    except Exception as e:
        print(f"❌ Error processing transcript: {str(e)}")
        return None


def print_results_summary(result: MeetingDataSchema):
    """Print a summary of processing results"""
    if not result:
        return
    
    print(f"\n📊 PROCESSING RESULTS SUMMARY")
    print(f"{'='*60}")
    
    print(f"🆔 Meeting ID: {result.metadata.meeting_id}")
    print(f"📅 Date: {result.metadata.date}")
    print(f"👥 Participants: {len(result.metadata.participants)}")
    
    print(f"\n📋 EXTRACTED DATA:")
    print(f"  • Action Items: {len(result.action_items)}")
    print(f"  • Decisions: {len(result.decisions)}")
    print(f"  • Blockers: {len(result.blockers)}")
    print(f"  • Conflicts: {len(result.conflicts)}")
    print(f"  • Key Topics: {len(result.key_topics)}")
    
    if result.action_items:
        print(f"\n🎯 ACTION ITEMS:")
        for i, item in enumerate(result.action_items, 1):
            priority_emoji = {"low": "🟢", "medium": "🟡", "high": "🔴", "critical": "🚨"}
            emoji = priority_emoji.get(item.priority, "⚪")
            print(f"  {i}. {emoji} {item.title}")
            print(f"     👤 {item.owner_name or item.owner_id}")
            if item.due_date:
                print(f"     📅 Due: {item.due_date}")
            print(f"     🎯 Confidence: {item.confidence_score:.2f}")
            print()
    
    if result.decisions:
        print(f"✅ DECISIONS MADE:")
        for i, decision in enumerate(result.decisions, 1):
            print(f"  {i}. {decision.title}")
            print(f"     👤 By: {decision.decision_maker}")
            print(f"     🎯 Confidence: {decision.confidence_score:.2f}")
            print()
    
    if result.blockers:
        print(f"🚨 BLOCKERS IDENTIFIED:")
        for i, blocker in enumerate(result.blockers, 1):
            severity_emoji = {"low": "🟢", "medium": "🟡", "high": "🔴", "critical": "🚨"}
            emoji = severity_emoji.get(blocker.severity, "⚪")
            print(f"  {i}. {emoji} {blocker.title}")
            print(f"     🔗 Blocking: {', '.join(blocker.blocking_what)}")
            print()
    
    if result.conflicts:
        print(f"⚠️  CONFLICTS DETECTED:")
        for i, conflict in enumerate(result.conflicts, 1):
            print(f"  {i}. {conflict.conflict_description}")
            print(f"     📊 Similarity: {conflict.semantic_similarity:.2f}")
            print()
    
    if result.key_topics:
        print(f"💡 KEY TOPICS: {', '.join(result.key_topics)}")
    
    # Tool execution results
    tool_results = result.processing_metadata.get('tool_results', [])
    if tool_results:
        print(f"\n🔧 TOOL EXECUTION SUMMARY:")
        successful_calls = sum(1 for call in tool_results if call.get('status') == 'success')
        print(f"  • Total tool calls: {len(tool_results)}")
        print(f"  • Successful: {successful_calls}")
        print(f"  • Failed: {len(tool_results) - successful_calls}")
        
        for call in tool_results:
            status_emoji = "✅" if call.get('status') == 'success' else "❌"
            tool_name = call.get('tool_name', 'unknown')
            print(f"    {status_emoji} {tool_name}")


def run_evaluation(agent: HOMSAAgent):
    """Run evaluation on test data"""
    try:
        from tests.evaluation import HOMSAEvaluator
        
        evaluator = HOMSAEvaluator(agent)
        data_dir = Path(__file__).parent / 'data'
        
        print(f"\n🧪 RUNNING EVALUATION SUITE")
        print(f"📁 Test data directory: {data_dir}")
        
        # Check if ground truth files exist
        gt_files = list(data_dir.glob("ground_truth_*.json"))
        if not gt_files:
            print(f"❌ No ground truth files found in {data_dir}")
            return
        
        print(f"📄 Found {len(gt_files)} test cases")
        
        evaluation_results = evaluator.run_evaluation_suite(str(data_dir))
        
        print(f"\n📊 EVALUATION RESULTS:")
        print(f"{'='*60}")
        
        aggregate = evaluation_results['aggregate_metrics']
        targets = evaluation_results['target_goals']
        goals_met = evaluation_results['goals_met']
        
        for metric, target in targets.items():
            mean_key = f'{metric}_mean'
            if mean_key in aggregate:
                mean_val = aggregate[mean_key]
                status = "✅ PASS" if goals_met[metric] else "❌ FAIL"
                print(f"  {metric.replace('_', ' ').title()}: {mean_val:.3f} (target: {target:.3f}) {status}")
        
        # Overall success rate
        total_goals = len(goals_met)
        met_goals = sum(goals_met.values())
        success_rate = met_goals / total_goals * 100
        
        print(f"\n🎯 Overall Success Rate: {met_goals}/{total_goals} ({success_rate:.1f}%)")
        
        # Save evaluation report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = f"evaluation_report_{timestamp}.json"
        evaluator.generate_evaluation_report(evaluation_results, report_path)
        
        print(f"📄 Detailed report saved to: {report_path}")
        
    except ImportError as e:
        print(f"❌ Evaluation framework not available: {e}")
    except Exception as e:
        print(f"❌ Error running evaluation: {e}")


def interactive_mode(agent: HOMSAAgent):
    """Run interactive mode for testing"""
    print(f"\n🔄 INTERACTIVE MODE")
    print(f"Enter 'quit' to exit, 'help' for commands")
    
    while True:
        print(f"\n" + "="*50)
        user_input = input("HOMSA> ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("👋 Goodbye!")
            break
        elif user_input.lower() == 'help':
            print("""
Available commands:
  audio <path>     - Process an audio file
  transcript       - Enter transcript text manually
  demo            - Run demo with sample transcript
  eval            - Run evaluation suite
  status          - Show agent status
  config          - Show configuration
  quit/exit       - Exit interactive mode
            """)
        elif user_input.lower() == 'status':
            status = agent.get_status()
            print(f"\n📊 Agent Status:")
            for key, value in status.items():
                print(f"  • {key}: {value}")
        elif user_input.lower() == 'config':
            print(f"\n⚙️  Configuration:")
            config_dict = config.to_dict()
            print(json.dumps(config_dict, indent=2))
        elif user_input.lower() == 'demo':
            demo_transcript = """
            Good morning team. Let's start our weekly standup. Sarah, can you give us an update on the API project?
            
            Hi everyone. I completed the user authentication module, but I'm blocked on the database integration. 
            We need DevOps to provision the new database instance. John, can you help with that?
            
            Sure Sarah, I'll get the database set up today. Alex, what about the frontend?
            
            I finished the login page design and started implementing the components. I should have it ready for testing by Friday.
            However, I need the API endpoints to be ready first.
            
            Great. Let's make sure we prioritize the database setup since it's blocking multiple people. 
            I'll also schedule a follow-up meeting for tomorrow to check on progress.
            """
            
            result = process_transcript_text(agent, demo_transcript)
            if result:
                print_results_summary(result)
        elif user_input.lower() == 'transcript':
            print("📝 Enter your meeting transcript (press Ctrl+D when finished):")
            try:
                lines = []
                while True:
                    line = input()
                    lines.append(line)
            except EOFError:
                transcript = '\n'.join(lines)
                if transcript.strip():
                    result = process_transcript_text(agent, transcript)
                    if result:
                        print_results_summary(result)
        elif user_input.lower() == 'eval':
            run_evaluation(agent)
        elif user_input.startswith('audio '):
            audio_path = user_input[6:].strip()
            if os.path.exists(audio_path):
                result = process_audio_file(agent, audio_path)
                if result:
                    print_results_summary(result)
            else:
                print(f"❌ Audio file not found: {audio_path}")
        else:
            print(f"❌ Unknown command: {user_input}")
            print(f"Type 'help' for available commands")


def main():
    """Main application entry point"""
    print_banner()
    
    parser = argparse.ArgumentParser(description="HOMSA - Meeting Analysis Agent")
    parser.add_argument('--audio', type=str, help='Path to audio file to process')
    parser.add_argument('--transcript', type=str, help='Path to transcript file to process')
    parser.add_argument('--eval', action='store_true', help='Run evaluation suite')
    parser.add_argument('--interactive', action='store_true', help='Run in interactive mode')
    parser.add_argument('--demo', action='store_true', help='Run demo with sample data')
    parser.add_argument('--config-check', action='store_true', help='Check configuration')
    parser.add_argument('--output', type=str, help='Output file for results (JSON or MD)')
    
    args = parser.parse_args()
    
    # Configuration check
    if args.config_check:
        print(f"⚙️  Checking configuration...")
        is_valid, errors = config.validate()
        if is_valid:
            print(f"✅ Configuration is valid")
        else:
            print(f"❌ Configuration errors:")
            for error in errors:
                print(f"  • {error}")
        
        print(f"\n📊 Configuration Summary:")
        print(f"  • Version: {config.version}")
        print(f"  • Mock Mode: {config.mock_mode}")
        print(f"  • Log Level: {config.log_level}")
        return
    
    # Initialize agent
    print(f"🚀 Initializing HOMSA Agent...")
    try:
        agent_config = config.to_dict()
        agent = HOMSAAgent(agent_config)
        print(f"✅ Agent initialized successfully")
        
        status = agent.get_status()
        print(f"📊 Agent Status: {status['agent_name']} v{status['version']}")
        print(f"🧪 Mock Mode: {status['mock_mode']}")
        
    except Exception as e:
        print(f"❌ Failed to initialize agent: {str(e)}")
        return
    
    result = None
    
    # Process based on arguments
    if args.audio:
        result = process_audio_file(agent, args.audio)
    elif args.transcript:
        with open(args.transcript, 'r') as f:
            transcript_content = f.read()
        result = process_transcript_text(agent, transcript_content)
    elif args.eval:
        run_evaluation(agent)
        return
    elif args.demo:
        # Run demo with sample transcript
        sample_transcript = """
        Good morning everyone. Let's start with our sprint planning meeting.
        
        Mike, can you update us on the API integration? Sure, I completed the authentication endpoints, 
        but I'm blocked on the database migration. We need Sarah's approval for the schema changes.
        
        Alex, what's your status? I'm waiting for Mike's API, but I can start on the mockups.
        
        Alright, let's prioritize this. Sarah, can you review the schema changes today? 
        Yes, I'll get back to you by 3 PM. This is blocking our release, so it's high priority.
        
        I noticed we have a conflict with our previous AWS decision. We decided last month to use AWS, 
        but yesterday's email mentioned potentially moving to GCP for ML components.
        """
        
        result = process_transcript_text(agent, sample_transcript)
    elif args.interactive:
        interactive_mode(agent)
        return
    else:
        # No specific action, run interactive mode
        interactive_mode(agent)
        return
    
    # Show results and save if requested
    if result:
        print_results_summary(result)
        
        if args.output:
            if args.output.endswith('.json'):
                with open(args.output, 'w') as f:
                    f.write(result.json(indent=2))
                print(f"💾 Results saved to: {args.output}")
            elif args.output.endswith('.md'):
                markdown = agent.generate_markdown_summary(result)
                with open(args.output, 'w') as f:
                    f.write(markdown)
                print(f"💾 Markdown summary saved to: {args.output}")
            else:
                print(f"❌ Unsupported output format. Use .json or .md")


if __name__ == "__main__":
    main()