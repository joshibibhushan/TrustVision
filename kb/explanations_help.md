# Understanding Model Explanations

## What Are Explanations?

In some conditions, you may see additional information beyond just the prediction:

- **Top-5 Predictions**: The model's top 5 most likely predictions with their confidence scores
- **Explanation Overlays**: Visual highlights showing which parts of the image the model focused on

## Top-5 Predictions

The top-5 predictions show you:
- What the model thinks are the 5 most likely classes
- How confident the model is about each option
- The relative confidence between options

### How to Use Top-5

- **Compare options**: See if there are multiple plausible predictions
- **Check confidence gaps**: Is the top prediction much more confident than others?
- **Consider alternatives**: The correct answer might be in the top-5 even if not #1

## Explanation Overlays (Condition D)

If you see explanation overlays (heatmaps or highlights):
- **Bright areas**: Parts of the image the model focused on
- **Dark areas**: Parts the model ignored
- **Color intensity**: Strength of attention/importance

### Interpreting Overlays

- **Good explanations**: Focus on relevant parts of the object
- **Poor explanations**: Focus on background or irrelevant areas
- **Use your judgment**: Do the highlighted areas make sense for the predicted class?

## Why Explanations Matter

- **Transparency**: Help you understand what the model "sees"
- **Trust calibration**: Better explanations may help you trust correct predictions
- **Error detection**: Poor explanations might indicate incorrect predictions

## Limitations

- Explanations are approximations, not perfect
- They show what the model attended to, not necessarily what's correct
- Different explanation methods may show different things

## In This Study

- Condition C shows top-5 predictions
- Condition D shows top-5 + explanation overlays
- Use this information to inform your trust and acceptance decisions

## Questions?

Use the Study Assistant if you need help interpreting explanations or top-5 predictions.
