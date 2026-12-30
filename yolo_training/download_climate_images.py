import os
import requests
import shutil
from pathlib import Path
import random
import json
from PIL import Image
from io import BytesIO
import numpy as np
from datetime import datetime, timedelta

# Create directories
def create_directories():
    base_dir = Path('datasets')
    for split in ['train', 'val', 'test']:
        for folder in ['images', 'labels']:
            (base_dir / split / folder).mkdir(parents=True, exist_ok=True)
    
    # Create class-specific directories
    classes = ['flood', 'deforestation', 'wildfire', 'heat_island', 'urban_development', 'vegetation_health']
    for cls in classes:
        for split in ['train', 'val', 'test']:
            (base_dir / split / 'images' / cls).mkdir(parents=True, exist_ok=True)
            (base_dir / split / 'labels' / cls).mkdir(parents=True, exist_ok=True)

# Download sample images from public sources
def download_sample_images():
    # URLs for sample climate-related images
    image_urls = {
        'flood': [
            'https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/2011_Thailand_floods.jpg/1200px-2011_Thailand_floods.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/1/18/Flood_in_Pakistan_2010.jpg/1280px-Flood_in_Pakistan_2010.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/0/0c/Hurricane_Katrina_08-28-2005.jpg/1280px-Hurricane_Katrina_08-28-2005.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/3/37/Queensland_floods_2011.jpg/1280px-Queensland_floods_2011.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/2/29/Flood_in_Missouri_2011.jpg/1280px-Flood_in_Missouri_2011.jpg'
        ],
        'deforestation': [
            'https://upload.wikimedia.org/wikipedia/commons/thumb/1/13/Deforestation_in_Brazil.jpg/1280px-Deforestation_in_Brazil.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/3/32/Amazon_deforestation.jpg/1280px-Amazon_deforestation.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/8/8d/Deforestation_in_the_Amazon.jpg/1280px-Deforestation_in_the_Amazon.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/4/4a/Slash_and_burn_agriculture_in_Madagascar.jpg/1280px-Slash_and_burn_agriculture_in_Madagascar.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/5/55/Deforestation_in_Cambodia.jpg/1280px-Deforestation_in_Cambodia.jpg'
        ],
        'wildfire': [
            'https://upload.wikimedia.org/wikipedia/commons/thumb/7/7c/2008_Sumatra_fires.jpg/1280px-2008_Sumatra_fires.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/4/43/Black_Saturday_bushfires.jpg/1280px-Black_Saturday_bushfires.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/5/5a/California_wildfire.jpg/1280px-California_wildfire.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/1/1a/Australian_bushfire.jpg/1280px-Australian_bushfire.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/8/89/Porter_Creek_fire.jpg/1280px-Porter_Creek_fire.jpg'
        ],
        'heat_island': [
            'https://upload.wikimedia.org/wikipedia/commons/thumb/1/1c/Urban_Heat_Island_Effect.jpg/1280px-Urban_Heat_Island_Effect.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/7/7d/Urban_heat_island.jpg/1280px-Urban_heat_island.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/4/4a/Heat_island_effect_in_Tokyo.jpg/1280px-Heat_island_effect_in_Tokyo.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/8/8c/Urban_Heat_Island_Diagram.jpg/1280px-Urban_Heat_Island_Diagram.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/2/2c/Urban_heat_island_effect_in_New_York_City.jpg/1280px-Urban_heat_island_effect_in_New_York_City.jpg'
        ],
        'urban_development': [
            'https://upload.wikimedia.org/wikipedia/commons/thumb/4/4c/Dubai_Marina_Skyline.jpg/1280px-Dubai_Marina_Skyline.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/1/1a/Shanghai_skyline.jpg/1280px-Shanghai_skyline.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/9/9c/Singapore_skyline.jpg/1280px-Singapore_skyline.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/7/7e/New_York_City_skyline.jpg/1280px-New_York_City_skyline.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3c/Hong_Kong_skyline.jpg/1280px-Hong_Kong_skyline.jpg'
        ],
        'vegetation_health': [
            'https://upload.wikimedia.org/wikipedia/commons/thumb/8/83/Healthy_forest.jpg/1280px-Healthy_forest.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/5/5a/Lush_vegetation.jpg/1280px-Lush_vegetation.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3d/Tropical_rainforest.jpg/1280px-Tropical_rainforest.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/1/1d/Healthy_vegetation.jpg/1280px-Healthy_vegetation.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/2/2c/Dense_forest.jpg/1280px-Dense_forest.jpg'
        ]
    }
    
    # Download images
    for class_name, urls in image_urls.items():
        print(f"Downloading {class_name} images...")
        for i, url in enumerate(urls):
            try:
                response = requests.get(url, stream=True)
                if response.status_code == 200:
                    # Save to train folder initially
                    img_path = Path(f'datasets/train/images/{class_name}/{class_name}_{i+1}.jpg')
                    with open(img_path, 'wb') as f:
                        response.raw.decode_content = True
                        shutil.copyfileobj(response.raw, f)
                    
                    # Resize to 640x640
                    img = Image.open(img_path)
                    img = img.resize((640, 640))
                    img.save(img_path)
                    
                    print(f"Downloaded {img_path}")
            except Exception as e:
                print(f"Failed to download {url}: {e}")

# Create sample annotations
def create_sample_annotations():
    classes = ['flood', 'deforestation', 'wildfire', 'heat_island', 'urban_development', 'vegetation_health']
    class_indices = {cls: idx for idx, cls in enumerate(classes)}
    
    # Define typical bounding box sizes and positions for each class
    bbox_configs = {
        'flood': {
            'count': (1, 3),  # 1-3 flood areas per image
            'size': (100, 300),  # width and height range
            'color': (0, 0, 255)  # blue
        },
        'deforestation': {
            'count': (2, 5),
            'size': (80, 200),
            'color': (139, 69, 19)  # brown
        },
        'wildfire': {
            'count': (1, 4),
            'size': (50, 150),
            'color': (255, 69, 0)  # red-orange
        },
        'heat_island': {
            'count': (1, 2),
            'size': (200, 400),
            'color': (255, 0, 0)  # red
        },
        'urban_development': {
            'count': (3, 8),
            'size': (30, 100),
            'color': (128, 128, 128)  # gray
        },
        'vegetation_health': {
            'count': (2, 6),
            'size': (80, 200),
            'color': (0, 128, 0)  # green
        }
    }
    
    for split in ['train', 'val', 'test']:
        for class_name in classes:
            img_dir = Path(f'datasets/{split}/images/{class_name}')
            label_dir = Path(f'datasets/{split}/labels/{class_name}')
            
            if not img_dir.exists():
                continue
                
            for img_path in img_dir.glob('*.jpg'):
                # Create corresponding label file
                label_path = label_dir / f"{img_path.stem}.txt"
                
                # Get config for this class
                config = bbox_configs[class_name]
                num_bboxes = random.randint(*config['count'])
                
                with open(label_path, 'w') as f:
                    for _ in range(num_bboxes):
                        # Random position and size
                        w = random.randint(*config['size'])
                        h = random.randint(*config['size'])
                        x = random.randint(0, 640 - w)
                        y = random.randint(0, 640 - h)
                        
                        # Convert to YOLO format (normalized)
                        x_center = (x + w/2) / 640
                        y_center = (y + h/2) / 640
                        width = w / 640
                        height = h / 640
                        
                        # Write to file
                        f.write(f"{class_indices[class_name]} {x_center} {y_center} {width} {height}\n")

# Split dataset into train, val, test
def split_dataset():
    classes = ['flood', 'deforestation', 'wildfire', 'heat_island', 'urban_development', 'vegetation_health']
    
    for class_name in classes:
        src_dir = Path(f'datasets/train/images/{class_name}')
        src_label_dir = Path(f'datasets/train/labels/{class_name}')
        
        if not src_dir.exists():
            continue
            
        # Get all images
        images = list(src_dir.glob('*.jpg'))
        random.shuffle(images)
        
        # Calculate split sizes
        total = len(images)
        train_size = int(0.7 * total)
        val_size = int(0.2 * total)
        test_size = total - train_size - val_size
        
        # Split images
        train_images = images[:train_size]
        val_images = images[train_size:train_size+val_size]
        test_images = images[train_size+val_size:]
        
        # Move validation images
        for img in val_images:
            # Move image
            dst_dir = Path(f'datasets/val/images/{class_name}')
            dst_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(img), str(dst_dir / img.name))
            
            # Move label
            src_label = src_label_dir / f"{img.stem}.txt"
            if src_label.exists():
                dst_label_dir = Path(f'datasets/val/labels/{class_name}')
                dst_label_dir.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src_label), str(dst_label_dir / src_label.name))
        
        # Move test images
        for img in test_images:
            # Move image
            dst_dir = Path(f'datasets/test/images/{class_name}')
            dst_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(img), str(dst_dir / img.name))
            
            # Move label
            src_label = src_label_dir / f"{img.stem}.txt"
            if src_label.exists():
                dst_label_dir = Path(f'datasets/test/labels/{class_name}')
                dst_label_dir.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src_label), str(dst_label_dir / src_label.name))

# Create climate_data.yaml
def create_yaml():
    yaml_content = """# Train/val/test sets
path: datasets  # dataset root dir
train: train/images  # train images (relative to 'path')
val: val/images  # val images (relative to 'path')
test: test/images  # test images (optional)

# Classes
names:
  0: flood
  1: deforestation
  2: wildfire
  3: heat_island
  4: urban_development
  5: vegetation_health
"""
    
    with open('climate_data.yaml', 'w') as f:
        f.write(yaml_content)

def main():
    print("Creating directories...")
    create_directories()
    
    print("Downloading sample images...")
    download_sample_images()
    
    print("Creating sample annotations...")
    create_sample_annotations()
    
    print("Splitting dataset...")
    split_dataset()
    
    print("Creating climate_data.yaml...")
    create_yaml()
    
    print("Dataset preparation complete!")

if __name__ == "__main__":
    main()