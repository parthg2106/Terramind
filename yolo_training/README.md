# YOLOv8 Training for Climate Risk Detection

This folder contains scripts and instructions for training YOLOv8 models to detect climate-related risks in satellite imagery.

## Folder Structure

- `datasets/`: Contains training and validation datasets
  - `train/`: Training images and labels
  - `val/`: Validation images and labels
- `models/`: Trained models are saved here
- `train.py`: Script to train YOLOv8 models

## Dataset Preparation

1. Organize your dataset in YOLO format:
   - Images: `.jpg`, `.png`, etc.
   - Labels: `.txt` files with same name as images, containing class index and bounding box coordinates

2. Create a dataset configuration YAML file (e.g., `climate_data.yaml`):

```yaml
path: ../datasets  # dataset root dir
train: train/images  # train images (relative to 'path')
val: val/images  # val images (relative to 'path')

# Classes
names:
  0: flood
  1: deforestation
  2: wildfire
  3: heat_island