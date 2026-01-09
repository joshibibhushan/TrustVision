# Analysis Tools

This directory contains scripts for computing metrics and generating visualizations from collected study responses.

## Metrics Computation

```bash
python compute_metrics.py
```

Computes:
- Model accuracy (vs ground truth)
- Human accuracy (if corrections provided)
- Over-reliance: accepted when model wrong
- Under-reliance: rejected when model correct
- Trust calibration: trust rating vs model correctness
- Average response time by condition

Output: `../data/metrics.json`

## Visualization

```bash
python plots.py
```

Generates plots:
- Trust rating distribution by condition
- Accuracy comparison (model vs human)
- Reliance metrics by condition
- Trust calibration curves
- Response time distributions

Output: `../data/plots/`
