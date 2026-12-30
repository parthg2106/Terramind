#!/usr/bin/env python3
import os
import argparse
from pathlib import Path
from ultralytics import YOLO
import cv2
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import json
from datetime import datetime

class ClimateRiskPredictor:
    def __init__(self, model_path='live_models/climate_live_v1/weights/best.pt'):
        """Initialize the climate risk prediction system"""
        self.model_path = model_path
        self.model = None
        self.class_names = ['wildfire', 'deforestation', 'flood']
        self.load_model()
        
    def load_model(self):
        """Load the trained YOLO model"""
        if not os.path.exists(self.model_path):
            print(f"❌ Model not found at {self.model_path}")
            print("Please train the model first using train_live_model.py")
            return False
            
        print(f"📦 Loading climate risk detection model from {self.model_path}")
        self.model = YOLO(self.model_path)
        print(f"✅ Model loaded successfully with classes: {list(self.model.names.values())}")
        return True
    
    def predict_single_image(self, image_path, confidence_threshold=0.25):
        """Make predictions on a single image"""
        if not self.model:
            print("❌ Model not loaded")
            return None
            
        if not os.path.exists(image_path):
            print(f"❌ Image not found: {image_path}")
            return None
            
        print(f"🔍 Analyzing: {os.path.basename(image_path)}")
        
        # Run inference
        results = self.model(image_path, conf=confidence_threshold)
        
        predictions = []
        for result in results:
            if result.boxes is not None and len(result.boxes) > 0:
                for box in result.boxes:
                    class_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    class_name = self.model.names[class_id]
                    bbox = box.xyxy[0].tolist()  # [x1, y1, x2, y2]
                    
                    predictions.append({
                        'class': class_name,
                        'confidence': confidence,
                        'bbox': bbox,
                        'risk_level': self.assess_risk_level(class_name, confidence)
                    })
        
        return predictions
    
    def assess_risk_level(self, class_name, confidence):
        """Assess risk level based on detection confidence and class"""
        risk_thresholds = {
            'wildfire': {'high': 0.7, 'medium': 0.4, 'low': 0.2},
            'deforestation': {'high': 0.6, 'medium': 0.35, 'low': 0.15},
            'flood': {'high': 0.65, 'medium': 0.4, 'low': 0.2}
        }
        
        thresholds = risk_thresholds.get(class_name, {'high': 0.7, 'medium': 0.4, 'low': 0.2})
        
        if confidence >= thresholds['high']:
            return 'HIGH'
        elif confidence >= thresholds['medium']:
            return 'MEDIUM'
        elif confidence >= thresholds['low']:
            return 'LOW'
        else:
            return 'VERY_LOW'
    
    def batch_predict(self, image_directory, output_file='climate_risk_report.json'):
        """Process multiple images and generate a comprehensive report"""
        image_dir = Path(image_directory)
        if not image_dir.exists():
            print(f"❌ Directory not found: {image_directory}")
            return
        
        # Find all image files
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
        image_files = []
        for ext in image_extensions:
            image_files.extend(image_dir.glob(f'*{ext}'))
            image_files.extend(image_dir.glob(f'*{ext.upper()}'))
        
        if not image_files:
            print(f"❌ No image files found in {image_directory}")
            return
        
        print(f"🔍 Processing {len(image_files)} images...")
        
        report = {
            'analysis_date': datetime.now().isoformat(),
            'total_images': len(image_files),
            'model_used': self.model_path,
            'results': [],
            'summary': {
                'high_risk_detections': 0,
                'medium_risk_detections': 0,
                'low_risk_detections': 0,
                'by_class': {'wildfire': 0, 'deforestation': 0, 'flood': 0}
            }
        }
        
        for img_file in image_files:
            predictions = self.predict_single_image(str(img_file))
            
            result = {
                'image': str(img_file.name),
                'predictions': predictions or [],
                'risk_assessment': self.generate_risk_assessment(predictions or [])
            }
            
            report['results'].append(result)
            
            # Update summary
            if predictions:
                for pred in predictions:
                    if pred['risk_level'] == 'HIGH':
                        report['summary']['high_risk_detections'] += 1
                    elif pred['risk_level'] == 'MEDIUM':
                        report['summary']['medium_risk_detections'] += 1
                    elif pred['risk_level'] in ['LOW', 'VERY_LOW']:
                        report['summary']['low_risk_detections'] += 1
                    
                    report['summary']['by_class'][pred['class']] += 1
        
        # Save report
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"📊 Analysis complete! Report saved to {output_file}")
        self.display_summary(report)
        
        return report
    
    def generate_risk_assessment(self, predictions):
        """Generate overall risk assessment for an image"""
        if not predictions:
            return {'level': 'NONE', 'description': 'No climate risks detected'}
        
        # Find highest risk level
        risk_levels = [pred['risk_level'] for pred in predictions]
        
        if 'HIGH' in risk_levels:
            level = 'CRITICAL'
            description = 'Critical climate risks detected requiring immediate attention'
        elif 'MEDIUM' in risk_levels:
            level = 'MODERATE' 
            description = 'Moderate climate risks detected - monitoring recommended'
        else:
            level = 'LOW'
            description = 'Low-level climate risks detected - routine monitoring'
        
        detected_risks = list(set([pred['class'] for pred in predictions]))
        
        return {
            'level': level,
            'description': description,
            'detected_risks': detected_risks,
            'total_detections': len(predictions)
        }
    
    def display_summary(self, report):
        """Display analysis summary"""
        print("\n" + "="*60)
        print("CLIMATE RISK ANALYSIS SUMMARY")
        print("="*60)
        
        summary = report['summary']
        print(f"📊 Total Images Analyzed: {report['total_images']}")
        print(f"🔥 High Risk Detections: {summary['high_risk_detections']}")
        print(f"⚠️  Medium Risk Detections: {summary['medium_risk_detections']}")
        print(f"ℹ️  Low Risk Detections: {summary['low_risk_detections']}")
        
        print(f"\n📈 Detections by Climate Risk Type:")
        for risk_type, count in summary['by_class'].items():
            emoji = {'wildfire': '🔥', 'deforestation': '🌳', 'flood': '🌊'}[risk_type]
            print(f"   {emoji} {risk_type.title()}: {count}")
        
        # Show top risk images
        high_risk_images = [
            result for result in report['results'] 
            if result['risk_assessment']['level'] == 'CRITICAL'
        ]
        
        if high_risk_images:
            print(f"\n🚨 CRITICAL RISK IMAGES ({len(high_risk_images)}):")
            for img in high_risk_images[:5]:  # Show top 5
                risks = ', '.join(img['risk_assessment']['detected_risks'])
                print(f"   • {img['image']}: {risks}")
    
    def predict_with_visualization(self, image_path, save_path=None):
        """Make prediction and create visualization"""
        if not self.model:
            print("❌ Model not loaded")
            return
            
        predictions = self.predict_single_image(image_path)
        
        if not predictions:
            print(f"❌ No climate risks detected in {os.path.basename(image_path)}")
            return
        
        # Load image
        image = cv2.imread(image_path)
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Draw bounding boxes
        for pred in predictions:
            bbox = pred['bbox']
            x1, y1, x2, y2 = map(int, bbox)
            
            # Color based on risk level
            color_map = {
                'HIGH': (255, 0, 0),      # Red
                'MEDIUM': (255, 165, 0),   # Orange  
                'LOW': (255, 255, 0),      # Yellow
                'VERY_LOW': (0, 255, 0)    # Green
            }
            
            color = color_map.get(pred['risk_level'], (128, 128, 128))
            
            # Draw rectangle
            cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
            
            # Add label
            label = f"{pred['class']} ({pred['confidence']:.2f}) - {pred['risk_level']}"
            cv2.putText(image, label, (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Display or save
        if save_path:
            output_image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            cv2.imwrite(save_path, output_image)
            print(f"💾 Visualization saved to {save_path}")
        else:
            plt.figure(figsize=(10, 8))
            plt.imshow(image)
            plt.title(f"Climate Risk Detection: {os.path.basename(image_path)}")
            plt.axis('off')
            plt.tight_layout()
            plt.show()

def main():
    parser = argparse.ArgumentParser(description='Deploy trained climate risk detection model')
    parser.add_argument('--model', type=str, default='live_models/climate_live_v1/weights/best.pt',
                       help='Path to trained model')
    parser.add_argument('--image', type=str, help='Single image to analyze')
    parser.add_argument('--directory', type=str, help='Directory of images to analyze')
    parser.add_argument('--output', type=str, default='climate_risk_report.json',
                       help='Output report file')
    parser.add_argument('--visualize', action='store_true',
                       help='Create visualizations')
    parser.add_argument('--confidence', type=float, default=0.25,
                       help='Confidence threshold for detections')
    
    args = parser.parse_args()
    
    # Initialize predictor
    predictor = ClimateRiskPredictor(args.model)
    
    if args.image:
        # Single image prediction
        print(f"🔍 Analyzing single image: {args.image}")
        predictions = predictor.predict_single_image(args.image, args.confidence)
        
        if predictions:
            print(f"\n✅ Climate risks detected:")
            for pred in predictions:
                print(f"   🎯 {pred['class'].title()}: {pred['confidence']:.2f} ({pred['risk_level']} risk)")
        else:
            print(f"✅ No climate risks detected")
        
        if args.visualize:
            save_path = args.image.replace('.', '_analyzed.') if args.image else None
            predictor.predict_with_visualization(args.image, save_path)
            
    elif args.directory:
        # Batch processing
        print(f"📁 Analyzing directory: {args.directory}")
        report = predictor.batch_predict(args.directory, args.output)
        
    else:
        print("❌ Please specify either --image or --directory")
        print("Usage examples:")
        print("  python deploy_climate_model.py --image path/to/image.jpg --visualize")
        print("  python deploy_climate_model.py --directory path/to/images/ --output report.json")

if __name__ == '__main__':
    main()