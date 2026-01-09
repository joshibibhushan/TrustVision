"""
Prepare dataset for TrustVision study.
Downloads and prepares a subset of images from a public dataset.
"""
import os
import json
import random
from pathlib import Path
from typing import Dict, List
import requests
from PIL import Image
import io

# Dataset configuration
DATASET_NAME = "oxford-iiit-pet"  # or "cifar10"
NUM_IMAGES = 300  # Number of images to use
DATA_DIR = Path(__file__).parent.parent / "data"
IMAGES_DIR = DATA_DIR / "images"
LABELS_FILE = DATA_DIR / "labels.json"
METADATA_FILE = DATA_DIR / "metadata.json"

def download_oxford_pets_subset(num_images: int = 300) -> Dict[str, str]:
    """
    Download a subset of Oxford-IIIT Pet dataset images.
    For demo purposes, we'll use placeholder logic.
    In production, use actual dataset download.
    
    Args:
        num_images: Number of images to download
        
    Returns:
        Dictionary mapping image_id to label
    """
    print("Note: This is a placeholder implementation.")
    print("For production, implement actual dataset download.")
    print(f"Would download {num_images} images from Oxford-IIIT Pets dataset.")
    
    # Placeholder: Create sample structure
    # In production, download from:
    # https://www.robots.ox.ac.uk/~vgg/data/pets/
    
    labels = {}
    sample_labels = [
        "Abyssinian", "Bengal", "Birman", "Bombay", "British_Shorthair",
        "Egyptian_Mau", "Maine_Coon", "Persian", "Ragdoll", "Russian_Blue",
        "american_bulldog", "american_pit_bull", "basset_hound", "beagle",
        "boxer", "chihuahua", "english_cocker_spaniel", "english_setter",
        "german_shorthaired", "great_pyrenees", "havanese", "japanese_chin",
        "keeshond", "leonberger", "miniature_pinscher", "newfoundland",
        "pomeranian", "pug", "saint_bernard", "samoyed", "scottish_terrier",
        "shiba_inu", "staffordshire_bull_terrier", "wheaten_terrier", "yorkshire_terrier"
    ]
    
    # Create placeholder images and labels
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    
    for i in range(1, num_images + 1):
        image_id = f"{i:03d}"
        label = random.choice(sample_labels)
        labels[image_id] = label
        
        # Create a placeholder image (solid color for demo)
        # In production, download actual images
        img = Image.new('RGB', (224, 224), color=(random.randint(0, 255), 
                                                   random.randint(0, 255), 
                                                   random.randint(0, 255)))
        img.save(IMAGES_DIR / f"{image_id}.jpg")
    
    return labels

def download_cifar10_subset(num_images: int = 300) -> Dict[str, str]:
    """
    Download a subset of CIFAR-10 dataset images.
    Placeholder implementation.
    
    Args:
        num_images: Number of images to download
        
    Returns:
        Dictionary mapping image_id to label
    """
    print("Note: This is a placeholder implementation.")
    print("For production, implement actual CIFAR-10 download.")
    
    labels = {}
    cifar10_labels = [
        "airplane", "automobile", "bird", "cat", "deer",
        "dog", "frog", "horse", "ship", "truck"
    ]
    
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    
    for i in range(1, num_images + 1):
        image_id = f"{i:03d}"
        label = random.choice(cifar10_labels)
        labels[image_id] = label
        
        # Create placeholder image
        img = Image.new('RGB', (32, 32), color=(random.randint(0, 255),
                                                 random.randint(0, 255),
                                                 random.randint(0, 255)))
        img.save(IMAGES_DIR / f"{image_id}.jpg")
    
    return labels

def prepare_dataset(dataset_name: str = "oxford-iiit-pet", num_images: int = 300):
    """
    Prepare dataset for the study.
    
    Args:
        dataset_name: Name of dataset to use
        num_images: Number of images to prepare
    """
    print(f"Preparing {dataset_name} dataset...")
    print(f"Target: {num_images} images")
    
    # Create directories
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    
    # Download dataset
    if dataset_name == "oxford-iiit-pet":
        labels = download_oxford_pets_subset(num_images)
    elif dataset_name == "cifar10":
        labels = download_cifar10_subset(num_images)
    else:
        raise ValueError(f"Unknown dataset: {dataset_name}")
    
    # Save labels
    with open(LABELS_FILE, 'w') as f:
        json.dump(labels, f, indent=2)
    print(f"Saved labels to {LABELS_FILE}")
    
    # Create metadata
    unique_labels = sorted(list(set(labels.values())))
    metadata = {
        "dataset_name": dataset_name,
        "num_images": len(labels),
        "labels": unique_labels,
        "num_classes": len(unique_labels)
    }
    
    with open(METADATA_FILE, 'w') as f:
        json.dump(metadata, f, indent=2)
    print(f"Saved metadata to {METADATA_FILE}")
    
    print(f"\nDataset preparation complete!")
    print(f"Images: {IMAGES_DIR}")
    print(f"Labels: {len(labels)} images")
    print(f"Classes: {len(unique_labels)} unique labels")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Prepare dataset for TrustVision study")
    parser.add_argument("--dataset", default="oxford-iiit-pet", 
                       choices=["oxford-iiit-pet", "cifar10"],
                       help="Dataset to use")
    parser.add_argument("--num-images", type=int, default=300,
                       help="Number of images to prepare")
    
    args = parser.parse_args()
    
    prepare_dataset(args.dataset, args.num_images)
