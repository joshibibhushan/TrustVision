"""
Compute metrics from collected study responses.
"""
import json
import pandas as pd
from pathlib import Path
from typing import Dict, List
from collections import defaultdict

DATA_DIR = Path(__file__).parent.parent / "data"
LOG_FILE = DATA_DIR / "logs" / "responses.jsonl"
LABELS_FILE = DATA_DIR / "labels.json"
METRICS_FILE = DATA_DIR / "metrics.json"

def load_responses() -> List[Dict]:
    """Load all responses from JSONL log file."""
    responses = []
    if not LOG_FILE.exists():
        print(f"Warning: Log file not found: {LOG_FILE}")
        return responses
    
    with open(LOG_FILE, 'r') as f:
        for line in f:
            if line.strip():
                responses.append(json.loads(line))
    
    return responses

def load_ground_truth() -> Dict[str, str]:
    """Load ground truth labels."""
    if not LABELS_FILE.exists():
        print(f"Warning: Labels file not found: {LABELS_FILE}")
        return {}
    
    with open(LABELS_FILE, 'r') as f:
        return json.load(f)

def load_trial_data() -> Dict[str, Dict]:
    """Load trial data (model predictions)."""
    # In production, this would come from a database
    # For now, we'll need to reconstruct from responses or store separately
    return {}

def compute_metrics(responses: List[Dict], ground_truth: Dict[str, str], 
                   trial_data: Dict[str, Dict]) -> Dict:
    """
    Compute metrics aggregated by condition.
    
    Args:
        responses: List of participant responses
        ground_truth: Ground truth labels
        trial_data: Trial data with model predictions
        
    Returns:
        Dictionary of computed metrics
    """
    if not responses:
        return {"error": "No responses to analyze"}
    
    # Convert to DataFrame for easier analysis
    df = pd.DataFrame(responses)
    
    # Group by condition
    metrics = {
        "total_responses": len(responses),
        "by_condition": {}
    }
    
    # Get unique conditions
    conditions = df.get('condition', [])
    if 'condition' not in df.columns:
        # Condition might be in trial_id or need to be looked up
        print("Warning: Condition not found in responses")
        return metrics
    
    for condition in df['condition'].unique():
        cond_df = df[df['condition'] == condition]
        
        # Basic statistics
        cond_metrics = {
            "num_responses": len(cond_df),
            "acceptance_rate": cond_df['accepted'].mean() if 'accepted' in cond_df.columns else None,
            "avg_trust_rating": cond_df['trust_rating'].mean() if 'trust_rating' in cond_df.columns else None,
            "avg_response_time_ms": cond_df['response_time_ms'].mean() if 'response_time_ms' in cond_df.columns else None,
        }
        
        # TODO: Compute more advanced metrics:
        # - Model accuracy (need trial data)
        # - Human accuracy (need ground truth + user_label)
        # - Over-reliance (accepted when model wrong)
        # - Under-reliance (rejected when model correct)
        # - Trust calibration (trust vs correctness)
        
        metrics["by_condition"][condition] = cond_metrics
    
    return metrics

def main():
    """Main function to compute and save metrics."""
    print("Computing metrics...")
    
    # Load data
    responses = load_responses()
    ground_truth = load_ground_truth()
    trial_data = load_trial_data()
    
    if not responses:
        print("No responses found. Run the study first.")
        return
    
    # Compute metrics
    metrics = compute_metrics(responses, ground_truth, trial_data)
    
    # Save metrics
    METRICS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(METRICS_FILE, 'w') as f:
        json.dump(metrics, f, indent=2)
    
    print(f"Metrics computed and saved to {METRICS_FILE}")
    print(f"Total responses: {metrics.get('total_responses', 0)}")
    
    # Print summary
    if "by_condition" in metrics:
        for condition, cond_metrics in metrics["by_condition"].items():
            print(f"\nCondition {condition}:")
            print(f"  Responses: {cond_metrics.get('num_responses', 0)}")
            if cond_metrics.get('acceptance_rate') is not None:
                print(f"  Acceptance Rate: {cond_metrics['acceptance_rate']:.2%}")
            if cond_metrics.get('avg_trust_rating') is not None:
                print(f"  Avg Trust Rating: {cond_metrics['avg_trust_rating']:.2f}")

if __name__ == "__main__":
    main()
