"""
Generate visualization plots from study metrics.
"""
import json
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
import seaborn as sns

DATA_DIR = Path(__file__).parent.parent / "data"
METRICS_FILE = DATA_DIR / "metrics.json"
LOG_FILE = DATA_DIR / "logs" / "responses.jsonl"
PLOTS_DIR = DATA_DIR / "plots"

def load_metrics() -> Dict:
    """Load computed metrics."""
    if not METRICS_FILE.exists():
        print(f"Warning: Metrics file not found: {METRICS_FILE}")
        return {}
    
    with open(METRICS_FILE, 'r') as f:
        return json.load(f)

def load_responses() -> pd.DataFrame:
    """Load responses as DataFrame."""
    if not LOG_FILE.exists():
        return pd.DataFrame()
    
    responses = []
    with open(LOG_FILE, 'r') as f:
        for line in f:
            if line.strip():
                responses.append(json.loads(line))
    
    return pd.DataFrame(responses)

def plot_trust_distribution(df: pd.DataFrame):
    """Plot trust rating distribution by condition."""
    if df.empty or 'trust_rating' not in df.columns:
        return
    
    plt.figure(figsize=(10, 6))
    
    if 'condition' in df.columns:
        for condition in sorted(df['condition'].unique()):
            cond_df = df[df['condition'] == condition]
            plt.hist(cond_df['trust_rating'], alpha=0.6, label=f'Condition {condition}', bins=5)
    else:
        plt.hist(df['trust_rating'], bins=5)
    
    plt.xlabel('Trust Rating')
    plt.ylabel('Frequency')
    plt.title('Trust Rating Distribution by Condition')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / 'trust_distribution.png', dpi=300)
    plt.close()
    print("Saved: trust_distribution.png")

def plot_acceptance_rate(df: pd.DataFrame):
    """Plot acceptance rate by condition."""
    if df.empty or 'accepted' not in df.columns:
        return
    
    if 'condition' not in df.columns:
        return
    
    plt.figure(figsize=(8, 6))
    acceptance_by_condition = df.groupby('condition')['accepted'].mean()
    
    plt.bar(acceptance_by_condition.index, acceptance_by_condition.values)
    plt.xlabel('Condition')
    plt.ylabel('Acceptance Rate')
    plt.title('Acceptance Rate by Condition')
    plt.ylim(0, 1)
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / 'acceptance_rate.png', dpi=300)
    plt.close()
    print("Saved: acceptance_rate.png")

def plot_response_time(df: pd.DataFrame):
    """Plot response time distribution by condition."""
    if df.empty or 'response_time_ms' not in df.columns:
        return
    
    plt.figure(figsize=(10, 6))
    
    if 'condition' in df.columns:
        for condition in sorted(df['condition'].unique()):
            cond_df = df[df['condition'] == condition]
            plt.hist(cond_df['response_time_ms'] / 1000, alpha=0.6, 
                    label=f'Condition {condition}', bins=20)
    else:
        plt.hist(df['response_time_ms'] / 1000, bins=20)
    
    plt.xlabel('Response Time (seconds)')
    plt.ylabel('Frequency')
    plt.title('Response Time Distribution by Condition')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / 'response_time.png', dpi=300)
    plt.close()
    print("Saved: response_time.png")

def generate_all_plots():
    """Generate all plots."""
    print("Generating plots...")
    
    # Create plots directory
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    
    # Load data
    df = load_responses()
    
    if df.empty:
        print("No response data found. Run the study first.")
        return
    
    # Set style
    sns.set_style("whitegrid")
    plt.rcParams['figure.figsize'] = (10, 6)
    
    # Generate plots
    plot_trust_distribution(df)
    plot_acceptance_rate(df)
    plot_response_time(df)
    
    print(f"\nAll plots saved to {PLOTS_DIR}")

if __name__ == "__main__":
    generate_all_plots()
