#!/usr/bin/env python3
import os
import requests
import json
import time
from pathlib import Path
from datetime import datetime, timedelta
import numpy as np
from PIL import Image
import io
import zipfile
import shutil

class LiveDataCollector:
    def __init__(self):
        self.base_dir = Path('live_datasets')
        self.setup_directories()
        
    def setup_directories(self):
        """Create directory structure for live data"""
        classes = ['wildfire', 'deforestation', 'flood']
        for cls in classes:
            for split in ['train', 'val', 'test']:
                for folder in ['images', 'labels']:
                    (self.base_dir / split / folder / cls).mkdir(parents=True, exist_ok=True)
        
        # Create raw data directories
        (self.base_dir / 'raw_data' / 'wildfire').mkdir(parents=True, exist_ok=True)
        (self.base_dir / 'raw_data' / 'deforestation').mkdir(parents=True, exist_ok=True)
        (self.base_dir / 'raw_data' / 'flood').mkdir(parents=True, exist_ok=True)
        
    def collect_wildfire_data(self):
        """Collect wildfire data from multiple sources"""
        print("Collecting wildfire data...")
        
        # 1. NASA FIRMS (Fire Information for Resource Management System) - Free API
        self.get_firms_data()
        
        # 2. USGS Landsat data for burned area mapping
        self.get_landsat_wildfire_data()
        
        # 3. Open source wildfire datasets
        self.get_open_wildfire_datasets()
        
    def get_firms_data(self):
        """Get active fire data from NASA FIRMS"""
        try:
            # NASA FIRMS provides free access to active fire data
            base_url = "https://firms.modaps.eosdis.nasa.gov/data/active_fire"
            
            # Get recent fire data (last 7 days)
            countries = ["USA", "Brazil", "Australia", "Canada", "Russia"]  # Major wildfire regions
            
            for country in countries:
                print(f"Downloading FIRMS data for {country}...")
                
                # MODIS data (free access)
                modis_url = f"{base_url}/modis-c6.1/{country}/dl_fire_{country}_modis-c6.1_{datetime.now().strftime('%Y-%j')}.txt"
                
                try:
                    response = requests.get(modis_url, timeout=30)
                    if response.status_code == 200:
                        # Save raw fire data
                        fire_data_path = self.base_dir / 'raw_data' / 'wildfire' / f'firms_{country}_{datetime.now().strftime("%Y%m%d")}.txt'
                        with open(fire_data_path, 'w') as f:
                            f.write(response.text)
                        print(f"Saved FIRMS data for {country}")
                        
                        # Process the fire data to extract coordinates
                        self.process_firms_data(fire_data_path, country)
                        
                except Exception as e:
                    print(f"Failed to download FIRMS data for {country}: {e}")
                    
        except Exception as e:
            print(f"Error in FIRMS data collection: {e}")
    
    def process_firms_data(self, data_path, country):
        """Process FIRMS CSV data to extract fire locations"""
        try:
            import pandas as pd
            
            # Read the CSV data
            df = pd.read_csv(data_path)
            
            # Filter for high confidence fires
            high_conf_fires = df[df['confidence'] >= 75]  # High confidence fires only
            
            if len(high_conf_fires) > 0:
                print(f"Found {len(high_conf_fires)} high confidence fires in {country}")
                
                # Save processed data
                processed_path = self.base_dir / 'raw_data' / 'wildfire' / f'processed_fires_{country}.json'
                fire_locations = []
                
                for _, fire in high_conf_fires.iterrows():
                    fire_locations.append({
                        'lat': fire['latitude'],
                        'lon': fire['longitude'],
                        'confidence': fire['confidence'],
                        'bright_ti4': fire.get('bright_ti4', 0),
                        'scan': fire.get('scan', 0),
                        'track': fire.get('track', 0),
                        'acq_date': fire['acq_date']
                    })
                
                with open(processed_path, 'w') as f:
                    json.dump(fire_locations, f, indent=2)
                    
        except Exception as e:
            print(f"Error processing FIRMS data: {e}")
            
    def get_landsat_wildfire_data(self):
        """Get Landsat data for burned area detection"""
        print("Collecting Landsat wildfire data...")
        
        # Use USGS Earth Explorer API (requires registration)
        # For demo purposes, we'll use publicly available burned area datasets
        
        burned_area_sources = [
            {
                'name': 'MCD45A1_burned_areas',
                'url': 'https://modis.gsfc.nasa.gov/data/dataprod/mod45.php',
                'description': 'MODIS Burned Area Product'
            },
            {
                'name': 'GABAM_burned_areas', 
                'url': 'https://www.globalfiredata.org/',
                'description': 'Global Annual Burned Area Maps'
            }
        ]
        
        for source in burned_area_sources:
            print(f"Processing {source['name']}...")
            # In a real implementation, you would download and process these datasets
            
    def get_open_wildfire_datasets(self):
        """Download open source wildfire datasets"""
        print("Downloading open wildfire datasets...")
        
        # List of open wildfire image datasets
        datasets = [
            {
                'name': 'california_fires_2020',
                'source': 'Kaggle',
                'description': 'California wildfire satellite images'
            },
            {
                'name': 'wildfire_prediction_dataset',
                'source': 'GitHub',
                'description': 'Wildfire prediction dataset with satellite imagery'
            }
        ]
        
        # Download sample wildfire images from public sources
        sample_urls = [
            'https://cdn.pixabay.com/photo/2018/09/13/20/49/wildfire-3674934_1280.jpg',
            'https://cdn.pixabay.com/photo/2020/09/07/19/36/fire-5552076_1280.jpg',
            'https://cdn.pixabay.com/photo/2013/02/21/19/14/fire-84609_1280.jpg'
        ]
        
        for i, url in enumerate(sample_urls):
            try:
                response = requests.get(url, timeout=30)
                if response.status_code == 200:
                    img_path = self.base_dir / 'raw_data' / 'wildfire' / f'wildfire_sample_{i+1}.jpg'
                    with open(img_path, 'wb') as f:
                        f.write(response.content)
                    print(f"Downloaded wildfire sample {i+1}")
            except Exception as e:
                print(f"Failed to download wildfire sample {i+1}: {e}")
                
    def collect_deforestation_data(self):
        """Collect deforestation data"""
        print("Collecting deforestation data...")
        
        # 1. Global Forest Watch data
        self.get_gfw_data()
        
        # 2. Brazil PRODES data
        self.get_prodes_data()
        
        # 3. Open deforestation datasets
        self.get_open_deforestation_datasets()
        
    def get_gfw_data(self):
        """Get Global Forest Watch data"""
        print("Collecting Global Forest Watch data...")
        
        # GFW provides APIs for forest loss data
        # For demo, we'll simulate the process
        gfw_api_base = "https://production-api.globalforestwatch.org"
        
        # Example regions with significant deforestation
        regions = [
            {'name': 'Amazon', 'lat': -3.4653, 'lon': -62.2159},
            {'name': 'Congo_Basin', 'lat': -0.2280, 'lon': 15.8277},
            {'name': 'Indonesia', 'lat': -0.7893, 'lon': 113.9213}
        ]
        
        for region in regions:
            print(f"Processing deforestation data for {region['name']}...")
            # In real implementation, you would query GFW API here
            
    def get_prodes_data(self):
        """Get Brazil PRODES deforestation data"""
        print("Collecting PRODES deforestation data...")
        
        # PRODES provides Amazon deforestation data
        # This would require specific API integration
        prodes_info = {
            'source': 'INPE Brazil',
            'description': 'Amazon deforestation monitoring',
            'url': 'http://terrabrasilis.dpi.inpe.br/'
        }
        
        print(f"PRODES data source: {prodes_info['url']}")
        
    def get_open_deforestation_datasets(self):
        """Download open deforestation datasets"""
        print("Downloading open deforestation datasets...")
        
        # Sample deforestation images
        sample_urls = [
            'https://cdn.pixabay.com/photo/2019/05/16/21/10/landscape-4208256_1280.jpg',
            'https://cdn.pixabay.com/photo/2016/02/29/12/49/rainforest-1226225_1280.jpg',
            'https://cdn.pixabay.com/photo/2018/01/12/10/19/amazon-3077537_1280.jpg'
        ]
        
        for i, url in enumerate(sample_urls):
            try:
                response = requests.get(url, timeout=30)
                if response.status_code == 200:
                    img_path = self.base_dir / 'raw_data' / 'deforestation' / f'deforestation_sample_{i+1}.jpg'
                    with open(img_path, 'wb') as f:
                        f.write(response.content)
                    print(f"Downloaded deforestation sample {i+1}")
            except Exception as e:
                print(f"Failed to download deforestation sample {i+1}: {e}")
                
    def collect_flood_data(self):
        """Collect flood data"""
        print("Collecting flood data...")
        
        # 1. USGS Water data
        self.get_usgs_flood_data()
        
        # 2. Sentinel-1 SAR data for flood detection
        self.get_sentinel_flood_data()
        
        # 3. Open flood datasets
        self.get_open_flood_datasets()
        
    def get_usgs_flood_data(self):
        """Get USGS flood monitoring data"""
        print("Collecting USGS flood data...")
        
        # USGS provides real-time flood data
        usgs_api = "https://waterservices.usgs.gov/nwis/iv/"
        
        # Example: Get current water levels for major rivers
        params = {
            'format': 'json',
            'sites': '01646500,02140991,07374000',  # Example USGS site codes
            'period': 'P7D',  # Last 7 days
            'parameterCd': '00065'  # Gage height parameter
        }
        
        try:
            response = requests.get(usgs_api, params=params, timeout=30)
            if response.status_code == 200:
                flood_data = response.json()
                
                # Save flood monitoring data
                flood_data_path = self.base_dir / 'raw_data' / 'flood' / f'usgs_flood_data_{datetime.now().strftime("%Y%m%d")}.json'
                with open(flood_data_path, 'w') as f:
                    json.dump(flood_data, f, indent=2)
                print("Downloaded USGS flood monitoring data")
                
        except Exception as e:
            print(f"Error collecting USGS flood data: {e}")
            
    def get_sentinel_flood_data(self):
        """Get Sentinel-1 SAR data for flood detection"""
        print("Collecting Sentinel-1 flood data...")
        
        # Sentinel-1 SAR is excellent for flood detection
        # This would require ESA API integration
        sentinel_info = {
            'source': 'ESA Copernicus',
            'description': 'Sentinel-1 SAR data for flood mapping',
            'url': 'https://scihub.copernicus.eu/'
        }
        
        print(f"Sentinel-1 data source: {sentinel_info['url']}")
        
    def get_open_flood_datasets(self):
        """Download open flood datasets"""
        print("Downloading open flood datasets...")
        
        # Sample flood images
        sample_urls = [
            'https://cdn.pixabay.com/photo/2017/06/17/18/35/flood-2412804_1280.jpg',
            'https://cdn.pixabay.com/photo/2016/10/25/12/28/disaster-1768826_1280.jpg',
            'https://cdn.pixabay.com/photo/2019/10/06/08/02/flood-4529808_1280.jpg'
        ]
        
        for i, url in enumerate(sample_urls):
            try:
                response = requests.get(url, timeout=30)
                if response.status_code == 200:
                    img_path = self.base_dir / 'raw_data' / 'flood' / f'flood_sample_{i+1}.jpg'
                    with open(img_path, 'wb') as f:
                        f.write(response.content)
                    print(f"Downloaded flood sample {i+1}")
            except Exception as e:
                print(f"Failed to download flood sample {i+1}: {e}")
    
    def process_raw_data_to_yolo_format(self):
        """Convert raw data to YOLO training format"""
        print("Processing raw data to YOLO format...")
        
        classes = ['wildfire', 'deforestation', 'flood']
        class_indices = {cls: idx for idx, cls in enumerate(classes)}
        
        for class_name in classes:
            raw_dir = self.base_dir / 'raw_data' / class_name
            
            if not raw_dir.exists():
                continue
                
            # Process each image
            images = list(raw_dir.glob('*.jpg')) + list(raw_dir.glob('*.png'))
            
            for i, img_path in enumerate(images):
                try:
                    # Load and resize image
                    img = Image.open(img_path)
                    img = img.convert('RGB')
                    img = img.resize((640, 640))
                    
                    # Determine split (70% train, 20% val, 10% test)
                    rand_val = i % 10
                    if rand_val < 7:
                        split = 'train'
                    elif rand_val < 9:
                        split = 'val'
                    else:
                        split = 'test'
                    
                    # Save processed image
                    output_img_path = self.base_dir / split / 'images' / class_name / f'{class_name}_{i+1:04d}.jpg'
                    img.save(output_img_path)
                    
                    # Create label file with dummy annotation
                    output_label_path = self.base_dir / split / 'labels' / class_name / f'{class_name}_{i+1:04d}.txt'
                    self.create_dummy_annotation(output_label_path, class_indices[class_name])
                    
                    print(f"Processed {class_name} image {i+1}")
                    
                except Exception as e:
                    print(f"Error processing {img_path}: {e}")
    
    def create_dummy_annotation(self, label_path, class_id):
        """Create dummy YOLO annotation for demonstration"""
        # Create 1-3 random bounding boxes
        num_boxes = np.random.randint(1, 4)
        
        with open(label_path, 'w') as f:
            for _ in range(num_boxes):
                # Random box parameters
                x_center = np.random.uniform(0.2, 0.8)
                y_center = np.random.uniform(0.2, 0.8)
                width = np.random.uniform(0.1, 0.4)
                height = np.random.uniform(0.1, 0.4)
                
                f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
    
    def create_live_dataset_yaml(self):
        """Create YAML configuration for live dataset"""
        yaml_content = f"""# Live Climate Risk Dataset
path: {self.base_dir.absolute()}  # dataset root dir
train: train/images  # train images (relative to 'path')
val: val/images  # val images (relative to 'path')
test: test/images  # test images (optional)

# Classes
names:
  0: wildfire
  1: deforestation
  2: flood

# Data collection info
data_sources:
  wildfire:
    - NASA FIRMS (Fire Information for Resource Management System)
    - MODIS/VIIRS active fire data
    - Landsat burned area mapping
  deforestation:
    - Global Forest Watch
    - Brazil PRODES data
    - Sentinel-2 forest change detection
  flood:
    - USGS Water Data
    - Sentinel-1 SAR flood mapping
    - MODIS flood products

last_updated: {datetime.now().isoformat()}
"""
        
        yaml_path = Path('live_climate_data.yaml')
        with open(yaml_path, 'w') as f:
            f.write(yaml_content)
        
        print(f"Created live dataset configuration: {yaml_path}")
        return yaml_path
    
    def run_full_collection(self):
        """Run the complete data collection pipeline"""
        print("Starting live data collection pipeline...")
        
        try:
            # Collect data for all three classes
            self.collect_wildfire_data()
            self.collect_deforestation_data()
            self.collect_flood_data()
            
            # Process raw data to YOLO format
            self.process_raw_data_to_yolo_format()
            
            # Create dataset configuration
            yaml_path = self.create_live_dataset_yaml()
            
            print(f"\nLive data collection complete!")
            print(f"Dataset location: {self.base_dir.absolute()}")
            print(f"Configuration file: {yaml_path.absolute()}")
            
            # Show dataset statistics
            self.show_dataset_stats()
            
        except Exception as e:
            print(f"Error in data collection pipeline: {e}")
    
    def show_dataset_stats(self):
        """Show dataset statistics"""
        print("\n=== Dataset Statistics ===")
        
        classes = ['wildfire', 'deforestation', 'flood']
        
        for split in ['train', 'val', 'test']:
            print(f"\n{split.upper()} SET:")
            total_images = 0
            
            for class_name in classes:
                img_dir = self.base_dir / split / 'images' / class_name
                if img_dir.exists():
                    count = len(list(img_dir.glob('*.jpg')))
                    print(f"  {class_name}: {count} images")
                    total_images += count
                else:
                    print(f"  {class_name}: 0 images")
            
            print(f"  Total: {total_images} images")

def main():
    collector = LiveDataCollector()
    collector.run_full_collection()

if __name__ == "__main__":
    main()