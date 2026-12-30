#!/usr/bin/env python3
import os
from ultralytics import YOLO

def main():
    # Check if data file exists
    if not os.path.exists('climate_data.yaml'):
        print("Error: Dataset configuration file 'climate_data.yaml' not found!")
        return
    
    # Load a model
    print("Loading YOLOv8n model...")
    model = YOLO('yolov8n.pt')
    
    # Train the model with basic settings
    print("Starting training...")
    try:
        results = model.train(
            data='climate_data.yaml',
            epochs=10,
            batch=2,
            imgsz=320,  # Smaller image size
            device='cpu',
            project='models',
            name='climate_risk_simple',
            cache=False,  # Disable caching
            amp=False,    # Disable automatic mixed precision
            workers=0,    # Single-threaded
            patience=5,   # Early stopping
            verbose=True
        )
        print(f"Training complete! Model saved to models/climate_risk_simple")
        
    except Exception as e:
        print(f"Training failed: {e}")
        
if __name__ == '__main__':
    main()