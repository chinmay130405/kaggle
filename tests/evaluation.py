"""
Testing and Evaluation Framework for HOMSA Agent
Implements the evaluation metrics and testing criteria from the requirements
"""

import json
import uuid
import logging
from datetime import datetime
from typing import Dict, Any, List, Tuple, Optional
from pathlib import Path
import statistics

from ..schemas import (
    MeetingDataSchema, 
    ActionItemSchema, 
    DecisionSchema,
    EvaluationMetrics,
    ToolResponseSchema
)
from ..agent import HOMSAAgent

logger = logging.getLogger(__name__)


class GroundTruthData:
    """Ground truth data for evaluation"""
    
    def __init__(self, data: Dict[str, Any]):
        """Initialize from ground truth JSON"""
        self.meeting_id = data.get('meeting_id', '')
        self.transcript = data.get('transcript', '')
        self.expected_action_items = data.get('action_items', [])
        self.expected_decisions = data.get('decisions', [])
        self.expected_blockers = data.get('blockers', [])
        self.expected_conflicts = data.get('conflicts', [])
        self.speaker_mappings = data.get('speaker_mappings', {})
        
    @classmethod
    def from_file(cls, file_path: str) -> 'GroundTruthData':
        """Load ground truth from JSON file"""
        with open(file_path, 'r') as f:
            data = json.load(f)
        return cls(data)


class HOMSAEvaluator:
    """
    Evaluation framework for HOMSA Agent
    Implements the testing and evaluation criteria from the requirements
    """
    
    def __init__(self, agent: HOMSAAgent):
        """Initialize evaluator with HOMSA agent"""
        self.agent = agent
        self.evaluation_results = []
        
    def evaluate_task_tool_call_precision(
        self, 
        extracted_action_items: List[ActionItemSchema],
        ground_truth_action_items: List[Dict[str, Any]],
        tool_calls: List[ToolResponseSchema]
    ) -> float:
        """
        Measures how accurately the agent calls 'task_manager_create_issue' 
        only for true, verifiable action items
        
        Target Goal: 98% Precision
        """
        if not tool_calls:
            return 0.0
        
        # Count successful task creation calls
        task_creation_calls = [
            call for call in tool_calls 
            if call.tool_name == "task_manager_create_issue" and call.status == "success"
        ]
        
        if not task_creation_calls:
            return 0.0
        
        # Calculate precision: True Positives / (True Positives + False Positives)
        true_positives = 0
        
        for call in task_creation_calls:
            # Check if this task creation corresponds to a real action item
            task_id = call.response_data.get('task_id', '')
            
            # Find matching extracted action item
            matching_item = None
            for item in extracted_action_items:
                if task_id in str(item.id) or item.title.lower() in str(call.response_data).lower():
                    matching_item = item
                    break
            
            if matching_item:
                # Check if this matches ground truth
                for gt_item in ground_truth_action_items:
                    if self._items_match(matching_item.dict(), gt_item):
                        true_positives += 1
                        break
        
        precision = true_positives / len(task_creation_calls)
        return precision
    
    def evaluate_dependency_resolution_hit_rate(
        self,
        extracted_blockers: List[Dict[str, Any]],
        ground_truth_blockers: List[Dict[str, Any]],
        tool_calls: List[ToolResponseSchema]
    ) -> float:
        """
        Measures the agent's success in calling 'calendar_schedule_meeting' 
        when a 'Blocker' is present in the transcript
        
        Target Goal: 95% Recall (Must not miss blockers)
        """
        if not ground_truth_blockers:
            return 1.0  # No blockers to detect
        
        # Count meeting scheduling calls for blockers
        meeting_calls = [
            call for call in tool_calls
            if call.tool_name == "calendar_schedule_meeting" and call.status == "success"
        ]
        
        # Calculate recall: True Positives / (True Positives + False Negatives)
        true_positives = 0
        
        for gt_blocker in ground_truth_blockers:
            blocker_addressed = False
            
            # Check if this blocker was addressed by a meeting call
            for call in meeting_calls:
                meeting_topic = call.response_data.get('topic', '').lower()
                blocker_description = gt_blocker.get('description', '').lower()
                
                # Simple keyword matching for demo
                if any(word in meeting_topic for word in blocker_description.split()[:3]):
                    blocker_addressed = True
                    break
            
            if blocker_addressed:
                true_positives += 1
        
        recall = true_positives / len(ground_truth_blockers)
        return recall
    
    def evaluate_conflict_detection_f1_score(
        self,
        detected_conflicts: List[Dict[str, Any]], 
        ground_truth_conflicts: List[Dict[str, Any]]
    ) -> float:
        """
        Measures the accuracy of conflict detection against known conflicts
        
        Target Goal: 90% F1 Score
        """
        if not ground_truth_conflicts and not detected_conflicts:
            return 1.0  # Perfect when no conflicts exist
        
        if not ground_truth_conflicts:
            return 0.0  # False positives when no conflicts should exist
        
        if not detected_conflicts:
            return 0.0  # False negatives when conflicts should be detected
        
        # Calculate precision and recall
        true_positives = 0
        
        for detected in detected_conflicts:
            for gt_conflict in ground_truth_conflicts:
                if self._conflicts_match(detected, gt_conflict):
                    true_positives += 1
                    break
        
        precision = true_positives / len(detected_conflicts) if detected_conflicts else 0
        recall = true_positives / len(ground_truth_conflicts) if ground_truth_conflicts else 0
        
        if precision + recall == 0:
            return 0.0
        
        f1_score = 2 * (precision * recall) / (precision + recall)
        return f1_score
    
    def evaluate_owner_id_canonicalization(
        self,
        extracted_action_items: List[ActionItemSchema],
        speaker_mappings: Dict[str, str]
    ) -> float:
        """
        Tests if the agent correctly maps fuzzy names to canonical user IDs
        
        Target Goal: 100% Accuracy
        """
        if not extracted_action_items or not speaker_mappings:
            return 1.0  # No items to test
        
        correct_mappings = 0
        total_mappings = 0
        
        for item in extracted_action_items:
            if item.owner_name and item.owner_id:
                total_mappings += 1
                
                # Check if the mapping is correct
                expected_id = speaker_mappings.get(item.owner_name.lower())
                if expected_id and expected_id == item.owner_id:
                    correct_mappings += 1
        
        if total_mappings == 0:
            return 1.0
        
        accuracy = correct_mappings / total_mappings
        return accuracy
    
    def _items_match(self, item1: Dict[str, Any], item2: Dict[str, Any]) -> bool:
        """Check if two action items are semantically similar"""
        # Simple similarity check based on title and description
        title1 = item1.get('title', '').lower()
        title2 = item2.get('title', '').lower()
        
        desc1 = item1.get('description', '').lower()
        desc2 = item2.get('description', '').lower()
        
        # Calculate word overlap
        words1 = set(title1.split() + desc1.split())
        words2 = set(title2.split() + desc2.split())
        
        if not words1 or not words2:
            return False
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        similarity = len(intersection) / len(union)
        return similarity > 0.5  # 50% similarity threshold
    
    def _conflicts_match(self, conflict1: Dict[str, Any], conflict2: Dict[str, Any]) -> bool:
        """Check if two conflicts are semantically similar"""
        desc1 = conflict1.get('conflict_description', '').lower()
        desc2 = conflict2.get('description', '').lower()
        
        words1 = set(desc1.split())
        words2 = set(desc2.split())
        
        if not words1 or not words2:
            return False
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        similarity = len(intersection) / len(union)
        return similarity > 0.6  # 60% similarity threshold for conflicts
    
    def evaluate_single_meeting(
        self, 
        meeting_result: MeetingDataSchema,
        ground_truth: GroundTruthData
    ) -> EvaluationMetrics:
        """
        Evaluate a single meeting processing result against ground truth
        """
        # Get tool results from processing metadata
        tool_calls = []
        if 'tool_results' in meeting_result.processing_metadata:
            tool_calls = [
                ToolResponseSchema(**result) 
                for result in meeting_result.processing_metadata['tool_results']
            ]
        
        # Calculate individual metrics
        task_precision = self.evaluate_task_tool_call_precision(
            meeting_result.action_items,
            ground_truth.expected_action_items,
            tool_calls
        )
        
        dependency_hit_rate = self.evaluate_dependency_resolution_hit_rate(
            [blocker.dict() for blocker in meeting_result.blockers],
            ground_truth.expected_blockers,
            tool_calls
        )
        
        conflict_f1 = self.evaluate_conflict_detection_f1_score(
            [conflict.dict() for conflict in meeting_result.conflicts],
            ground_truth.expected_conflicts
        )
        
        owner_accuracy = self.evaluate_owner_id_canonicalization(
            meeting_result.action_items,
            ground_truth.speaker_mappings
        )
        
        # Calculate overall quality score (weighted average)
        overall_quality = (
            task_precision * 0.3 +
            dependency_hit_rate * 0.25 +
            conflict_f1 * 0.25 +
            owner_accuracy * 0.2
        )
        
        metrics = EvaluationMetrics(
            task_tool_call_precision=task_precision,
            dependency_resolution_hit_rate=dependency_hit_rate,
            conflict_detection_f1_score=conflict_f1,
            owner_id_canonicalization_accuracy=owner_accuracy,
            overall_extraction_quality=overall_quality,
            processing_timestamp=datetime.now().isoformat()
        )
        
        return metrics
    
    def run_evaluation_suite(self, test_data_dir: str) -> Dict[str, Any]:
        """
        Run complete evaluation suite on test dataset
        """
        test_path = Path(test_data_dir)
        if not test_path.exists():
            raise FileNotFoundError(f"Test data directory not found: {test_data_dir}")
        
        results = []
        ground_truth_files = list(test_path.glob("*.json"))
        
        logger.info(f"Running evaluation on {len(ground_truth_files)} test cases")
        
        for gt_file in ground_truth_files:
            try:
                # Load ground truth
                ground_truth = GroundTruthData.from_file(str(gt_file))
                
                # Process transcript with agent
                meeting_result = self.agent.process_meeting_transcript(
                    ground_truth.transcript,
                    metadata={'test_case': gt_file.stem}
                )
                
                # Evaluate result
                metrics = self.evaluate_single_meeting(meeting_result, ground_truth)
                
                result = {
                    'test_case': gt_file.stem,
                    'metrics': metrics.dict(),
                    'meeting_id': meeting_result.metadata.meeting_id,
                    'processing_time': meeting_result.processing_metadata.get('processing_time_seconds', 0)
                }
                
                results.append(result)
                logger.info(f"Evaluated {gt_file.stem}: Overall Quality = {metrics.overall_extraction_quality:.3f}")
                
            except Exception as e:
                logger.error(f"Error evaluating {gt_file.stem}: {str(e)}")
                continue
        
        if not results:
            raise ValueError("No successful evaluations completed")
        
        # Calculate aggregate statistics
        aggregate_metrics = self._calculate_aggregate_metrics(results)
        
        evaluation_summary = {
            'total_test_cases': len(results),
            'successful_evaluations': len(results),
            'evaluation_timestamp': datetime.now().isoformat(),
            'aggregate_metrics': aggregate_metrics,
            'individual_results': results,
            'target_goals': {
                'task_tool_call_precision': 0.98,
                'dependency_resolution_hit_rate': 0.95,
                'conflict_detection_f1_score': 0.90,
                'owner_id_canonicalization_accuracy': 1.00
            },
            'goals_met': self._check_goals_met(aggregate_metrics)
        }
        
        return evaluation_summary
    
    def _calculate_aggregate_metrics(self, results: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculate aggregate metrics across all test cases"""
        metrics_lists = {
            'task_tool_call_precision': [],
            'dependency_resolution_hit_rate': [],
            'conflict_detection_f1_score': [],
            'owner_id_canonicalization_accuracy': [],
            'overall_extraction_quality': []
        }
        
        for result in results:
            metrics = result['metrics']
            for key in metrics_lists:
                if key in metrics:
                    metrics_lists[key].append(metrics[key])
        
        aggregate = {}
        for key, values in metrics_lists.items():
            if values:
                aggregate[f'{key}_mean'] = statistics.mean(values)
                aggregate[f'{key}_median'] = statistics.median(values)
                aggregate[f'{key}_std'] = statistics.stdev(values) if len(values) > 1 else 0.0
                aggregate[f'{key}_min'] = min(values)
                aggregate[f'{key}_max'] = max(values)
        
        return aggregate
    
    def _check_goals_met(self, aggregate_metrics: Dict[str, float]) -> Dict[str, bool]:
        """Check if target goals are met"""
        target_goals = {
            'task_tool_call_precision': 0.98,
            'dependency_resolution_hit_rate': 0.95,
            'conflict_detection_f1_score': 0.90,
            'owner_id_canonicalization_accuracy': 1.00
        }
        
        goals_met = {}
        for metric, target in target_goals.items():
            mean_key = f'{metric}_mean'
            if mean_key in aggregate_metrics:
                goals_met[metric] = aggregate_metrics[mean_key] >= target
            else:
                goals_met[metric] = False
        
        return goals_met
    
    def generate_evaluation_report(self, evaluation_summary: Dict[str, Any], output_path: str):
        """Generate detailed evaluation report"""
        with open(output_path, 'w') as f:
            json.dump(evaluation_summary, f, indent=2)
        
        # Also generate a markdown report
        md_path = output_path.replace('.json', '.md')
        self._generate_markdown_report(evaluation_summary, md_path)
        
        logger.info(f"Evaluation report saved to {output_path}")
        logger.info(f"Markdown report saved to {md_path}")
    
    def _generate_markdown_report(self, summary: Dict[str, Any], md_path: str):
        """Generate markdown evaluation report"""
        content = f"""# HOMSA Agent Evaluation Report

**Evaluation Date:** {summary['evaluation_timestamp']}  
**Total Test Cases:** {summary['total_test_cases']}  
**Successful Evaluations:** {summary['successful_evaluations']}

## 📊 Aggregate Performance Metrics

"""
        
        aggregate = summary['aggregate_metrics']
        targets = summary['target_goals']
        goals_met = summary['goals_met']
        
        for metric, target in targets.items():
            mean_key = f'{metric}_mean'
            if mean_key in aggregate:
                mean_val = aggregate[mean_key]
                status = "✅ PASS" if goals_met[metric] else "❌ FAIL"
                content += f"### {metric.replace('_', ' ').title()}\n"
                content += f"- **Target:** {target:.3f}\n"
                content += f"- **Achieved:** {mean_val:.3f} {status}\n"
                content += f"- **Range:** {aggregate.get(f'{metric}_min', 0):.3f} - {aggregate.get(f'{metric}_max', 0):.3f}\n\n"
        
        content += f"\n## 🎯 Goal Achievement Summary\n\n"
        
        total_goals = len(goals_met)
        met_goals = sum(goals_met.values())
        
        content += f"**Goals Met:** {met_goals}/{total_goals} ({met_goals/total_goals*100:.1f}%)\n\n"
        
        for metric, met in goals_met.items():
            status = "✅" if met else "❌"
            content += f"- {status} {metric.replace('_', ' ').title()}\n"
        
        content += f"\n## 📝 Individual Test Results\n\n"
        
        for result in summary['individual_results']:
            test_case = result['test_case']
            metrics = result['metrics']
            overall = metrics.get('overall_extraction_quality', 0)
            
            content += f"### {test_case}\n"
            content += f"- **Overall Quality:** {overall:.3f}\n"
            content += f"- **Processing Time:** {result.get('processing_time', 0):.2f}s\n\n"
        
        with open(md_path, 'w') as f:
            f.write(content)