#!/usr/bin/env python3
import os
import argparse
from pathlib import Path
from ultralytics import YOLO
import torch
import time

def check_dataset(data_path):
    """Check if dataset exists and has valid structure"""
    if not os.path.exists(data_path):
        print(f"❌ Dataset configuration file '{data_path}' not found!")
        return False
    
    # Read the YAML to get the dataset path
    import yaml
    with open(data_path, 'r') as f:
        config = yaml.safe_load(f)
    
    dataset_root = Path(config['path'])
    
    # Check if dataset directories exist
    train_dir = dataset_root / config['train']
    val_dir = dataset_root / config['val']
    
    if not train_dir.exists():
        print(f"❌ Training directory not found: {train_dir}")
        return False
    
    if not val_dir.exists():
        print(f"❌ Validation directory not found: {val_dir}")
        return False
    
    # Count images
    train_images = len(list(train_dir.glob('*.jpg'))) + len(list(train_dir.glob('*.png')))
    val_images = len(list(val_dir.glob('*.jpg'))) + len(list(val_dir.glob('*.png')))
    
    print(f"✅ Dataset validation successful:")
    print(f"   Training images: {train_images}")
    print(f"   Validation images: {val_images}")
    print(f"   Total images: {train_images + val_images}")
    
    return train_images > 0 and val_images > 0

def train_live_climate_model():
    """Train YOLOv8 model on live climate dataset"""
    
    parser = argparse.ArgumentParser(description='Train YOLOv8 for live climate risk detection')
    parser.add_argument('--data', type=str, default='enhanced_climate_data.yaml', 
                       help='Path to dataset configuration file')
    parser.add_argument('--model', type=str, default='yolov8n.pt', 
                       help='Base model to use for training')
    parser.add_argument('--epochs', type=int, default=50, 
                       help='Number of training epochs')
    parser.add_argument('--batch', type=int, default=4, 
                       help='Batch size (small due to limited data)')
    parser.add_argument('--imgsz', type=int, default=640, 
                       help='Image size')
    parser.add_argument('--device', type=str, default='cpu', 
                       help='Device to use for training')
    parser.add_argument('--project', type=str, default='live_models', 
                       help='Project name to save trained models')
    parser.add_argument('--name', type=str, default='climate_live_v1', 
                       help='Experiment name')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("LIVE CLIMATE RISK MODEL TRAINING")
    print("=" * 60)
    
    # Validate dataset
    if not check_dataset(args.data):
        print("❌ Dataset validation failed. Please run the data collection script first.")
        return
    
    # Check if model file exists
    if not os.path.exists(args.model):
        print(f"❌ Model file '{args.model}' not found!")
        return
    
    print(f"\n🚀 Starting training with the following configuration:")
    print(f"   Data: {args.data}")
    print(f"   Model: {args.model}")
    print(f"   Epochs: {args.epochs}")
    print(f"   Batch size: {args.batch}")
    print(f"   Image size: {args.imgsz}")
    print(f"   Device: {args.device}")
    print(f"   Output: {args.project}/{args.name}")
    
    # Load the model
    print(f"\n📦 Loading {args.model}...")
    model = YOLO(args.model)
    
    # Start training with optimized parameters for small dataset
    print(f"\n🔥 Starting training...")
    start_time = time.time()
    
    try:
        results = model.train(
            data=args.data,
            epochs=args.epochs,
            batch=args.batch,
            imgsz=args.imgsz,
            device=args.device,
            project=args.project,
            name=args.name,
            
            # Optimizations for small dataset
            patience=15,          # Early stopping patience
            save_period=10,       # Save checkpoint every 10 epochs
            cache=False,          # Don't cache (small dataset)
            
            # Data augmentation (important for small datasets)
            augment=True,
            degrees=15,           # Rotation augmentation
            translate=0.1,        # Translation augmentation
            scale=0.5,            # Scale augmentation
            shear=5,              # Shear augmentation
            perspective=0.0,      # Perspective augmentation
            flipud=0.5,           # Vertical flip
            fliplr=0.5,           # Horizontal flip
            mosaic=0.5,           # Mosaic augmentation
            mixup=0.1,            # Mixup augmentation
            
            # Learning parameters
            lr0=0.001,            # Initial learning rate
            lrf=0.01,             # Final learning rate factor
            momentum=0.937,       # SGD momentum
            weight_decay=0.0005,  # Optimizer weight decay
            warmup_epochs=3,      # Warmup epochs
            
            # Other settings
            cos_lr=True,          # Use cosine learning rate scheduler
            close_mosaic=10,      # Close mosaic augmentation in final epochs
            amp=False,            # Disable automatic mixed precision (CPU training)
            
            # Validation settings
            val=True,
            plots=True,           # Generate training plots
            verbose=True
        )
        
        training_time = time.time() - start_time
        
        print(f"\n🎉 Training completed successfully!")
        print(f"⏱️ Training time: {training_time:.2f} seconds ({training_time/60:.1f} minutes)")
        print(f"📁 Model saved to: {args.project}/{args.name}")
        
        # Show final results
        if hasattr(results, 'maps'):
            print(f"\n📊 Final Results:")
            print(f"   mAP@0.5: {results.maps[0]:.4f}")
            print(f"   mAP@0.5:0.95: {results.maps[1]:.4f}")
        
        # Test the trained model
        test_trained_model(args.project, args.name, args.data)
        
    except KeyboardInterrupt:
        print(f"\n⚠️ Training interrupted by user")
        
    except Exception as e:
        print(f"\n❌ Training failed: {e}")
        import traceback
        traceback.print_exc()

def test_trained_model(project, name, data_path):
    """Test the trained model on some validation images"""
    print(f"\n🧪 Testing trained model...")
    
    try:
        # Load the trained model
        model_path = Path(project) / name / 'weights' / 'best.pt'
        if not model_path.exists():
            model_path = Path(project) / name / 'weights' / 'last.pt'
        
        if not model_path.exists():
            print(f"❌ No trained model found in {project}/{name}/weights/")
            return
        
        print(f"📦 Loading trained model from {model_path}")
        model = YOLO(str(model_path))
        
        # Get validation images
        import yaml
        with open(data_path, 'r') as f:
            config = yaml.safe_load(f)
        
        dataset_root = Path(config['path'])
        val_dir = dataset_root / config['val']
        
        val_images = list(val_dir.glob('*.jpg'))[:3]  # Test on first 3 validation images
        
        if not val_images:
            print("❌ No validation images found for testing")
            return
        
        print(f"🔍 Testing on {len(val_images)} validation images:")
        
        for img_path in val_images:
            print(f"\n📷 Testing on: {img_path.name}")
            
            # Run inference
            results = model(str(img_path))
            
            # Print results
            for result in results:
                if result.boxes is not None and len(result.boxes) > 0:
                    print(f"   ✅ Detected {len(result.boxes)} objects:")
                    for box in result.boxes:
                        class_id = int(box.cls[0])
                        confidence = float(box.conf[0])
                        class_name = model.names[class_id]
                        print(f"      - {class_name}: {confidence:.2f}")
                else:
                    print(f"   ❌ No objects detected")
        
        print(f"\n✅ Model testing completed!")
        
    except Exception as e:
        print(f"❌ Model testing failed: {e}")

def main():
    """Main function"""
    train_live_climate_model()

if __name__ == '__main__':
    main()