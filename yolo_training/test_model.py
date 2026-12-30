#!/usr/bin/env python3
import os
from ultralytics import YOLO
import cv2

def test_trained_model():
    # Load the trained model
    model_path = "models/climate_risk_model7/weights/best.pt"
    
    if not os.path.exists(model_path):
        print(f"Trained model not found at {model_path}")
        return
    
    print(f"Loading trained model from {model_path}")
    model = YOLO(model_path)
    
    # Test on a few validation images
    test_images_dir = "datasets/val/images"
    if os.path.exists(test_images_dir):
        test_images = [f for f in os.listdir(test_images_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))][:5]
        
        print(f"Testing on {len(test_images)} validation images...")
        
        for img_file in test_images:
            img_path = os.path.join(test_images_dir, img_file)
            print(f"\nTesting on: {img_file}")
            
            # Run inference
            results = model(img_path)
            
            # Print detected objects
            for result in results:
                if result.boxes is not None and len(result.boxes) > 0:
                    for box in result.boxes:
                        class_id = int(box.cls[0])
                        confidence = float(box.conf[0])
                        class_name = model.names[class_id]
                        print(f"  - Detected: {class_name} (confidence: {confidence:.2f})")
                else:
                    print("  - No objects detected")
    
    # Model info
    print(f"\nModel Information:")
    print(f"Classes: {list(model.names.values())}")
    print(f"Number of classes: {len(model.names)}")
    
    return model

def predict_on_new_image(model, image_path):
    """Function to make predictions on a new image"""
    if not os.path.exists(image_path):
        print(f"Image not found: {image_path}")
        return
    
    print(f"\nMaking prediction on: {image_path}")
    results = model(image_path)
    
    for result in results:
        if result.boxes is not None and len(result.boxes) > 0:
            print("Detected objects:")
            for box in result.boxes:
                class_id = int(box.cls[0])
                confidence = float(box.conf[0])
                class_name = model.names[class_id]
                print(f"  - {class_name}: {confidence:.2f}")
        else:
            print("No objects detected")

if __name__ == '__main__':
    model = test_trained_model()
    
    # Example of how to use the model on a new image
    # predict_on_new_image(model, "path/to/your/image.jpg")