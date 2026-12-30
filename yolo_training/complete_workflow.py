import os
import subprocess
import sys
from pathlib import Path

def run_command(command):
    """Run a command and print the output"""
    print(f"Running: {command}")
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error: {result.stderr}")
    else:
        print(result.stdout)
    return result.returncode == 0

def main():
    print("=== Complete Climate Dataset Workflow ===\n")
    
    # Step 1: Create directories and download sample images
    print("Step 1: Creating directories and downloading sample images...")
    if not run_command("python download_climate_images.py"):
        print("Failed to download sample images")
        return
    
    # Step 2: Install LabelImg
    print("\nStep 2: Installing LabelImg...")
    if not run_command("python annotation_helper.py install"):
        print("Failed to install LabelImg")
        return
    
    # Step 3: Create annotation config
    print("\nStep 3: Creating annotation configuration...")
    if not run_command("python annotation_helper.py config"):
        print("Failed to create annotation config")
        return
    
    # Step 4: Instructions for manual annotation
    print("\nStep 4: Manual Annotation")
    print("Please annotate your images using LabelImg:")
    print("For each class, run: python annotation_helper.py annotate <class_name>")
    print("Example: python annotation_helper.py annotate flood")
    print("After annotating all classes, continue to the next step\n")
    
    # Ask if user wants to verify annotations
    verify = input("Have you completed all annotations? (y/n): ")
    if verify.lower() == 'y':
        print("\nVerifying annotations...")
        run_command("python annotation_helper.py verify")
    
    # Step 5: Train the model
    print("\nStep 5: Training the model...")
    if not run_command("python train.py"):
        print("Failed to train the model")
        return
    
    print("\n=== Workflow Complete! ===")
    print("Your trained model is available in the 'models' directory")

if __name__ == "__main__":
    main()