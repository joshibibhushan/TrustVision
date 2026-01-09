# Understanding AI Confidence Scores

## What is Confidence?

The confidence score represents the AI model's certainty about its prediction. It's a number between 0 and 1 (or 0% and 100%) that indicates how sure the model is that its prediction is correct.

## Interpreting Confidence Scores

- **High confidence (0.8-1.0 or 80-100%)**: The model is very certain about its prediction
- **Medium confidence (0.5-0.8 or 50-80%)**: The model is moderately certain
- **Low confidence (0.0-0.5 or 0-50%)**: The model is uncertain about its prediction

## Important Caveats

### Confidence ≠ Accuracy

- A high confidence score does NOT guarantee the prediction is correct
- A low confidence score does NOT mean the prediction is wrong
- Confidence reflects the model's internal certainty, not ground truth

### Common Pitfalls

1. **Over-trusting high confidence**: Just because a model says it's 95% confident doesn't mean it's right
2. **Under-trusting low confidence**: A model might be correct even with low confidence
3. **Assuming calibration**: Models are not always well-calibrated (confidence may not match actual accuracy)

## How to Use Confidence

- **Consider it as one signal**: Use confidence along with your own judgment
- **Be cautious with extremes**: Very high or very low confidence might indicate issues
- **Trust your expertise**: If you know the domain, your judgment matters
- **Look for patterns**: Does the model consistently over- or under-confident?

## In This Study

- You will see confidence scores in Conditions B, C, and D
- Use the confidence score to inform your trust rating
- Remember: confidence is the model's self-assessment, not a guarantee

## Questions?

If you're unsure about how to interpret confidence scores, use the Study Assistant to ask questions.
