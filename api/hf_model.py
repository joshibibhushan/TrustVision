"""
Hugging Face vision model wrapper for image classification.
"""
from transformers import pipeline
from PIL import Image
import torch
from typing import Dict, List

class VisionModel:
    """Wrapper for Hugging Face vision model inference."""
    
    def __init__(self, model_name: str = "google/vit-base-patch16-224"):
        """
        Initialize the vision model.
        
        Args:
            model_name: Hugging Face model identifier
        """
        self.model_name = model_name
        self.pipeline = pipeline(
            "image-classification",
            model=model_name,
            device=0 if torch.cuda.is_available() else -1
        )
        self.model_version = model_name
    
    def predict(self, image_path: str, top_k: int = 5) -> Dict:
        """
        Run inference on an image.
        
        Args:
            image_path: Path to image file
            top_k: Number of top predictions to return
            
        Returns:
            Dictionary with label, confidence, topk, and model_version
        """
        # Load and preprocess image
        image = Image.open(image_path).convert('RGB')
        
        # Run inference
        predictions = self.pipeline(image, top_k=top_k)
        
        # Extract top prediction
        top_prediction = predictions[0]
        label = top_prediction['label']
        confidence = top_prediction['score']
        
        # Format top-k predictions
        topk = [
            {"label": p['label'], "confidence": p['score']}
            for p in predictions
        ]
        
        return {
            "label": label,
            "confidence": confidence,
            "topk": topk,
            "model_version": self.model_version
        }
