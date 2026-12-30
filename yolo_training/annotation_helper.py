import os
import json
import shutil
from pathlib import Path
import subprocess
import sys

def install_labelimg():
    """Install LabelImg if not already installed"""
    try:
        import labelImg
        print("LabelImg is already installed")
    except ImportError:
        print("Installing LabelImg...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "labelImg"])

def create_annotation_config():
    """Create a classes.txt file for LabelImg"""
    classes = [
        "flood",
        "deforestation", 
        "wildfire",
        "heat_island",
        "urban_development",
        "vegetation_health"
    ]
    
    with open('classes.txt', 'w') as f:
        for cls in classes:
            f.write(f"{cls}\n")
    
    print("Created classes.txt for LabelImg")

def open_labelimg_for_class(class_name, split='train'):
    """Open LabelImg for a specific class and dataset split"""
    img_dir = Path(f'datasets/{split}/images/{class_name}')
    label_dir = Path(f'datasets/{split}/labels/{class_name}')
    
    if not img_dir.exists():
        print(f"Image directory {img_dir} does not exist")
        return
    
    # Create labels directory if it doesn't exist
    label_dir.mkdir(parents=True, exist_ok=True)
    
    # Open LabelImg
    try:
        subprocess.run([
            'labelImg', 
            str(img_dir), 
            str(label_dir),
            '--class-file', 'classes.txt'
        ])
    except Exception as e:
        print(f"Error opening LabelImg: {e}")
        print("Make sure LabelImg is installed: pip install labelImg")

def verify_annotations():
    """Verify that all images have corresponding annotation files"""
    classes = [
        "flood",
        "deforestation", 
        "wildfire",
        "heat_island",
        "urban_development",
        "vegetation_health"
    ]
    
    for split in ['train', 'val', 'test']:
        for class_name in classes:
            img_dir = Path(f'datasets/{split}/images/{class_name}')
            label_dir = Path(f'datasets/{split}/labels/{class_name}')
            
            if not img_dir.exists():
                continue
                
            images = list(img_dir.glob('*.jpg'))
            labels = list(label_dir.glob('*.txt'))
            
            print(f"{split}/{class_name}: {len(images)} images, {len(labels)} labels")
            
            # Find images without labels
            img_names = set(img.stem for img in images)
            label_names = set(label.stem for label in labels)
            missing_labels = img_names - label_names
            
            if missing_labels:
                print(f"  Missing labels for: {', '.join(list(missing_labels)[:5])}{'...' if len(missing_labels) > 5 else ''}")

def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python annotation_helper.py install          # Install LabelImg")
        print("  python annotation_helper.py config           # Create classes.txt")
        print("  python annotation_helper.py annotate <class>  # Annotate images for a class")
        print("  python annotation_helper.py verify          # Verify annotations")
        return
    
    command = sys.argv[1]
    
    if command == "install":
        install_labelimg()
    elif command == "config":
        create_annotation_config()
    elif command == "annotate":
        if len(sys.argv) < 3:
            print("Please specify a class name")
            return
        class_name = sys.argv[2]
        split = sys.argv[3] if len(sys.argv) > 3 else 'train'
        open_labelimg_for_class(class_name, split)
    elif command == "verify":
        verify_annotations()
    else:
        print(f"Unknown command: {command}")

if __name__ == "__main__":
    main()