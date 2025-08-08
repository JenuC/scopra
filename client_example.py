#!/usr/bin/env python3
"""
Client example for Scopra Image Processing API
"""

import requests
import json
from pathlib import Path
import time

class ScopraClient:
    """Client for Scopra Image Processing API"""
    
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def health_check(self):
        """Check API health"""
        try:
            response = self.session.get(f"{self.base_url}/")
            return response.json()
        except Exception as e:
            print(f"Health check failed: {e}")
            return None
    
    def get_config(self):
        """Get current configuration"""
        try:
            response = self.session.get(f"{self.base_url}/config")
            return response.json()
        except Exception as e:
            print(f"Failed to get config: {e}")
            return None
    
    def update_config(self, config):
        """Update configuration"""
        try:
            response = self.session.post(
                f"{self.base_url}/config",
                json=config
            )
            return response.json()
        except Exception as e:
            print(f"Failed to update config: {e}")
            return None
    
    def process_image(self, image_path, **kwargs):
        """Process a single image"""
        try:
            with open(image_path, 'rb') as f:
                files = {'file': f}
                data = {
                    'apply_white_balance': str(kwargs.get('apply_white_balance', True)).lower(),
                    'apply_background_correction': str(kwargs.get('apply_background_correction', True)).lower()
                }
                
                # Add optional parameters
                if 'white_balance_method' in kwargs:
                    data['white_balance_method'] = kwargs['white_balance_method']
                if 'target_temperature' in kwargs:
                    data['target_temperature'] = str(kwargs['target_temperature'])
                if 'background_method' in kwargs:
                    data['background_method'] = kwargs['background_method']
                if 'background_color' in kwargs:
                    data['background_color'] = kwargs['background_color']
                
                response = self.session.post(
                    f"{self.base_url}/process",
                    files=files,
                    data=data
                )
                
                return response.json()
        except Exception as e:
            print(f"Failed to process image: {e}")
            return None
    
    def download_image(self, filename, output_path):
        """Download processed image"""
        try:
            response = self.session.get(f"{self.base_url}/download/{filename}")
            if response.status_code == 200:
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                return True
            else:
                print(f"Failed to download image: {response.status_code}")
                return False
        except Exception as e:
            print(f"Failed to download image: {e}")
            return False
    
    def get_stats(self):
        """Get system statistics"""
        try:
            response = self.session.get(f"{self.base_url}/stats")
            return response.json()
        except Exception as e:
            print(f"Failed to get stats: {e}")
            return None

def create_test_image():
    """Create a simple test image using PIL"""
    try:
        from PIL import Image, ImageDraw
        
        # Create a 256x256 image with a color cast
        img = Image.new('RGBA', (256, 256), (200, 150, 100, 255))
        draw = ImageDraw.Draw(img)
        
        # Draw a circle in the center
        draw.ellipse([64, 64, 192, 192], fill=(100, 150, 200, 255))
        
        # Save the image
        img.save('test_image.png')
        print("Created test image: test_image.png")
        return 'test_image.png'
    except ImportError:
        print("PIL not available, skipping test image creation")
        return None

def main():
    """Main client example"""
    print("Scopra Client Example")
    print("=" * 40)
    
    # Initialize client
    client = ScopraClient()
    
    # Health check
    print("\n1. Health Check")
    health = client.health_check()
    if health:
        print(f"   Status: {health['status']}")
        print(f"   Version: {health['version']}")
    else:
        print("   API not available")
        return
    
    # Get current configuration
    print("\n2. Current Configuration")
    config = client.get_config()
    if config:
        wb_config = config['current_config']['image_processing']['white_balance']
        bg_config = config['current_config']['image_processing']['background_correction']
        print(f"   White balance method: {wb_config['method']}")
        print(f"   Background correction method: {bg_config['method']}")
    
    # Update configuration
    print("\n3. Updating Configuration")
    new_config = {
        "image_processing": {
            "white_balance": {
                "method": "adaptive",
                "target_temperature": 5500.0,
                "strength": 0.8
            },
            "background_correction": {
                "method": "blend",
                "background_color": [240, 240, 240, 255],
                "threshold": 0.15
            }
        }
    }
    
    update_result = client.update_config(new_config)
    if update_result:
        print("   Configuration updated successfully")
    
    # Create test image if needed
    test_image_path = create_test_image()
    
    if test_image_path and Path(test_image_path).exists():
        print(f"\n4. Processing Test Image: {test_image_path}")
        
        # Process with default settings
        result = client.process_image(
            test_image_path,
            apply_white_balance=True,
            apply_background_correction=True,
            white_balance_method="adaptive",
            target_temperature=5500.0,
            background_method="blend",
            background_color="240,240,240,255"
        )
        
        if result and result.get('success'):
            print(f"   Processing time: {result['processing_time']:.3f}s")
            print(f"   Output path: {result['output_path']}")
            
            # Download the processed image
            output_filename = Path(result['output_path']).name
            download_path = f"processed_{output_filename}"
            
            if client.download_image(output_filename, download_path):
                print(f"   Downloaded to: {download_path}")
            
            # Show image statistics
            if 'image_stats' in result:
                stats = result['image_stats']
                print(f"   Image size: {stats['image_size']}")
                print(f"   Mean RGB: {[round(x, 2) for x in stats['mean_rgb']]}")
        else:
            print("   Processing failed")
    
    # Get system statistics
    print("\n5. System Statistics")
    stats = client.get_stats()
    if stats:
        print(f"   Input files: {stats['input_files']}")
        print(f"   Output files: {stats['output_files']}")
        print(f"   Max file size: {stats['storage']['max_file_size']} bytes")
    
    print("\n" + "=" * 40)
    print("Client example completed!")

if __name__ == "__main__":
    main() 