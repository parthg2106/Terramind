import os
import argparse
from ultralytics import YOLO

def main():
    parser = argparse.ArgumentParser(description='Train YOLOv8 for climate risk detection')
    parser.add_argument('--data', type=str, default='climate_data.yaml', help='Path to dataset configuration file')
    parser.add_argument('--model', type=str, default='yolov8n.pt', help='Base model to use for training')
    parser.add_argument('--epochs', type=int, default=10, help='Number of training epochs')
    parser.add_argument('--batch', type=int, default=16, help='Batch size')
    parser.add_argument('--imgsz', type=int, default=640, help='Image size')
    parser.add_argument('--device', type=str, default='', help='Device to use (e.g., "0" for GPU, "cpu" for CPU)')
    parser.add_argument('--project', type=str, default='models', help='Project name to save trained models')
    parser.add_argument('--name', type=str, default='climate_risk_model', help='Experiment name')
    
    args = parser.parse_args()
    
    # Make sure data file exists
    if not os.path.exists(args.data):
        print(f"Error: Dataset configuration file '{args.data}' not found!")
        print("Please run 'python generate_sample_data.py' first to create sample data.")
        return
    
    # Load a model
    model = YOLO(args.model)
    
    # Train the model
    results = model.train(
        data=args.data,
        epochs=args.epochs,
        batch=args.batch,
        imgsz=args.imgsz,
        device=args.device,
        project=args.project,
        name=args.name
    )
    
    print(f"Training complete. Model saved to {args.project}/{args.name}")

if __name__ == '__main__':
    main()