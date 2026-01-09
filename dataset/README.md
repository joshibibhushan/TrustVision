# Dataset Preparation

This directory contains scripts to download and prepare the image dataset for the TrustVision study.

## Supported Datasets

- **Oxford-IIIT Pets**: Small subset (~200-500 images)
- **CIFAR-10**: Subset converted to images

## Usage

```bash
python prepare_data.py
```

This will:
1. Download the dataset (if not already present)
2. Select a random subset of images
3. Save images to `../data/images/`
4. Generate `../data/labels.json` with ground truth labels
5. Generate `../data/metadata.json` with dataset information

## Output Structure

```
data/
├── images/
│   ├── 001.jpg
│   ├── 002.jpg
│   └── ...
├── labels.json      # {image_id: label, ...}
└── metadata.json    # Dataset info, statistics
```

## Custom Datasets

To use a custom dataset:
1. Place images in `../data/images/`
2. Create `../data/labels.json` with format: `{"image_id": "label", ...}`
3. Create `../data/metadata.json` with dataset metadata
