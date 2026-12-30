import os
import random
import numpy as np
from PIL import Image, ImageDraw
from pathlib import Path

def create_sample_images(output_dir, num_images=50):
    """Create sample satellite images with different climate risk indicators"""
    os.makedirs(output_dir, exist_ok=True)
    
    # Define colors for different risk types
    risk_colors = {
        'flood': (0, 0, 255),  # Blue
        'deforestation': (139, 69, 19),  # Brown
        'wildfire': (255, 69, 0),  # Red-Orange
        'heat_island': (255, 0, 0),  # Red
        'urban_development': (128, 128, 128),  # Gray
        'vegetation_health': (0, 128, 0)  # Green
    }
    
    # Create sample images
    for i in range(num_images):
        # Create a base image (simulating satellite imagery)
        img = Image.new('RGB', (640, 640), color=(34, 139, 34))  # Forest green background
        draw = ImageDraw.Draw(img)
        
        # Add some random terrain features
        for _ in range(random.randint(5, 15)):
            x, y = random.randint(0, 640), random.randint(0, 640)
            size = random.randint(20, 100)
            color = (random.randint(0, 50), random.randint(100, 200), random.randint(0, 50))
            draw.ellipse([x, y, x+size, y+size], fill=color)
        
        # Add risk indicators
        risk_types = list(risk_colors.keys())
        num_risks = random.randint(1, 3)
        selected_risks = random.sample(risk_types, num_risks)
        
        bboxes = []
        for risk in selected_risks:
            # Random position and size for the risk indicator
            x = random.randint(50, 540)
            y = random.randint(50, 540)
            w = random.randint(50, 150)
            h = random.randint(50, 150)
            
            # Draw the risk indicator
            if risk == 'flood':
                # Draw water-like shapes
                draw.ellipse([x, y, x+w, y+h], fill=risk_colors[risk])
            elif risk == 'deforestation':
                # Draw irregular shapes to represent deforested areas
                points = []
                for _ in range(random.randint(5, 10)):
                    px = x + random.randint(0, w)
                    py = y + random.randint(0, h)
                    points.append((px, py))
                draw.polygon(points, fill=risk_colors[risk])
            elif risk == 'wildfire':
                # Draw fire-like shapes
                for _ in range(random.randint(3, 8)):
                    fx = x + random.randint(0, w)
                    fy = y + random.randint(0, h)
                    fs = random.randint(10, 30)
                    draw.ellipse([fx, fy, fx+fs, fy+fs], fill=risk_colors[risk])
            elif risk == 'heat_island':
                # Draw heat island shapes
                draw.rectangle([x, y, x+w, y+h], fill=risk_colors[risk])
            elif risk == 'urban_development':
                # Draw building-like shapes
                for _ in range(random.randint(3, 10)):
                    bx = x + random.randint(0, w)
                    by = y + random.randint(0, h)
                    bw = random.randint(10, 30)
                    bh = random.randint(10, 40)
                    draw.rectangle([bx, by, bx+bw, by+bh], fill=risk_colors[risk])
            elif risk == 'vegetation_health':
                # Draw healthy vegetation
                draw.ellipse([x, y, x+w, y+h], fill=risk_colors[risk])
            
            # Normalize bbox coordinates to YOLO format
            x_center = (x + w/2) / 640
            y_center = (y + h/2) / 640
            width = w / 640
            height = h / 640
            
            # Get class index
            class_index = list(risk_colors.keys()).index(risk)
            bboxes.append(f"{class_index} {x_center} {y_center} {width} {height}")
        
        # Save the image
        img_path = os.path.join(output_dir, f"sample_{i:04d}.jpg")
        img.save(img_path)
        
        # Save the corresponding label file
        # Fixed: Use Path operations to get the parent directory and join with 'labels'
        label_dir = output_dir.parent / 'labels'
        os.makedirs(label_dir, exist_ok=True)
        label_path = os.path.join(label_dir, f"sample_{i:04d}.txt")
        with open(label_path, 'w') as f:
            f.write('\n'.join(bboxes))
    
    print(f"Created {num_images} sample images in {output_dir}")

def main():
    # Create directories
    base_dir = Path('datasets')
    train_dir = base_dir / 'train'
    val_dir = base_dir / 'val'
    test_dir = base_dir / 'test'
    
    # Create image and label directories
    for dir_path in [train_dir, val_dir, test_dir]:
        (dir_path / 'images').mkdir(parents=True, exist_ok=True)
        (dir_path / 'labels').mkdir(parents=True, exist_ok=True)
    
    # Generate sample data
    print("Generating training data...")
    create_sample_images(train_dir / 'images', num_images=100)
    
    print("Generating validation data...")
    create_sample_images(val_dir / 'images', num_images=30)
    
    print("Generating test data...")
    create_sample_images(test_dir / 'images', num_images=20)
    
    print("Sample data generation complete!")

if __name__ == "__main__":
    main()