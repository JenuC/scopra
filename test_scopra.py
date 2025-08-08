#!/usr/bin/env python3
"""
Test script for Scopra image processing functionality
"""

import numpy as np
import cv2
from pathlib import Path
from scopra import ImageProcessor, ConfigManager

def create_test_image(width=512, height=512):
    """Create a test RGBA image with color cast and background"""
    # Create a base image with a color cast (slightly warm)
    image = np.zeros((height, width, 4), dtype=np.uint8)
    
    # Add a warm color cast (more red, less blue)
    image[:, :, 0] = 180  # Red channel (warm)
    image[:, :, 1] = 160  # Green channel
    image[:, :, 2] = 140  # Blue channel (cool)
    
    # Create a circular foreground object
    center = (width // 2, height // 2)
    radius = min(width, height) // 4
    
    for y in range(height):
        for x in range(width):
            distance = np.sqrt((x - center[0])**2 + (y - center[1])**2)
            if distance <= radius:
                # Foreground object (more saturated colors)
                image[y, x, 0] = 220  # Red
                image[y, x, 1] = 180  # Green
                image[y, x, 2] = 160  # Blue
                image[y, x, 3] = 255  # Full alpha
            else:
                # Background (semi-transparent)
                image[y, x, 3] = 50   # Low alpha
    
    return image

def test_white_balance_methods():
    """Test different white balance methods"""
    print("Testing White Balance Methods...")
    
    # Create test image
    test_image = create_test_image()
    
    # Initialize processor
    processor = ImageProcessor()
    
    # Test Gray World method
    print("\n1. Testing Gray World method...")
    processor.white_balance_config.method = "gray_world"
    processor.white_balance_config.strength = 1.0
    
    result_gray_world = processor.apply_white_balance(test_image.copy())
    stats_gray_world = processor.get_processing_stats(result_gray_world)
    
    print(f"   Original mean RGB: {stats_gray_world['mean_rgb']}")
    print(f"   Method: {stats_gray_world['white_balance_config']['method']}")
    
    # Test White Patch method
    print("\n2. Testing White Patch method...")
    processor.white_balance_config.method = "white_patch"
    
    result_white_patch = processor.apply_white_balance(test_image.copy())
    stats_white_patch = processor.get_processing_stats(result_white_patch)
    
    print(f"   Method: {stats_white_patch['white_balance_config']['method']}")
    
    # Test Adaptive method
    print("\n3. Testing Adaptive method...")
    processor.white_balance_config.method = "adaptive"
    processor.white_balance_config.target_temperature = 5500.0
    
    result_adaptive = processor.apply_white_balance(test_image.copy())
    stats_adaptive = processor.get_processing_stats(result_adaptive)
    
    print(f"   Method: {stats_adaptive['white_balance_config']['method']}")
    print(f"   Target temperature: {stats_adaptive['white_balance_config']['target_temperature']}K")
    
    return test_image, result_gray_world, result_white_patch, result_adaptive

def test_background_correction_methods():
    """Test different background correction methods"""
    print("\nTesting Background Correction Methods...")
    
    # Create test image
    test_image = create_test_image()
    
    # Initialize processor
    processor = ImageProcessor()
    
    # Test Subtract method
    print("\n1. Testing Subtract method...")
    processor.background_config.method = "subtract"
    processor.background_config.background_color = (240, 240, 240, 255)
    
    result_subtract = processor.apply_background_correction(test_image.copy())
    stats_subtract = processor.get_processing_stats(result_subtract)
    
    print(f"   Method: {stats_subtract['background_config']['method']}")
    print(f"   Background color: {stats_subtract['background_config']['background_color']}")
    
    # Test Replace method
    print("\n2. Testing Replace method...")
    processor.background_config.method = "replace"
    processor.background_config.background_color = (200, 200, 200, 255)
    
    result_replace = processor.apply_background_correction(test_image.copy())
    stats_replace = processor.get_processing_stats(result_replace)
    
    print(f"   Method: {stats_replace['background_config']['method']}")
    print(f"   Background color: {stats_replace['background_config']['background_color']}")
    
    # Test Blend method
    print("\n3. Testing Blend method...")
    processor.background_config.method = "blend"
    processor.background_config.background_color = (220, 220, 220, 255)
    processor.background_config.feather_edges = True
    processor.background_config.blur_radius = 3
    
    result_blend = processor.apply_background_correction(test_image.copy())
    stats_blend = processor.get_processing_stats(result_blend)
    
    print(f"   Method: {stats_blend['background_config']['method']}")
    print(f"   Feather edges: {stats_blend['background_config'].get('feather_edges', True)}")
    print(f"   Blur radius: {stats_blend['background_config'].get('blur_radius', 5)}")
    
    return test_image, result_subtract, result_replace, result_blend

def test_full_processing():
    """Test complete image processing pipeline"""
    print("\nTesting Full Processing Pipeline...")
    
    # Create test image
    test_image = create_test_image()
    
    # Initialize processor with custom config
    config = {
        "white_balance": {
            "method": "adaptive",
            "target_temperature": 5500.0,
            "strength": 0.8
        },
        "background_correction": {
            "method": "blend",
            "background_color": [240, 240, 240, 255],
            "threshold": 0.15,
            "feather_edges": True
        }
    }
    
    processor = ImageProcessor(config)
    
    # Process image
    result = processor.process_image(
        test_image,
        apply_white_balance=True,
        apply_background_correction=True
    )
    
    # Get stats
    stats = processor.get_processing_stats(result)
    
    print(f"   Image size: {stats['image_size']}")
    print(f"   Channels: {stats['channels']}")
    print(f"   White balance method: {stats['white_balance_config']['method']}")
    print(f"   Background method: {stats['background_config']['method']}")
    print(f"   Processing completed successfully!")
    
    return test_image, result

def save_test_results(original, results, output_dir="test_output"):
    """Save test results to files"""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    # Convert RGBA to BGRA for OpenCV
    def save_rgba_image(image, filename):
        bgra = cv2.cvtColor(image, cv2.COLOR_RGBA2BGRA)
        cv2.imwrite(str(output_path / filename), bgra)
    
    # Save original
    save_rgba_image(original, "original.png")
    print(f"\nSaved original image to: {output_path / 'original.png'}")
    
    # Save white balance results
    if len(results) >= 4:
        save_rgba_image(results[1], "gray_world.png")
        save_rgba_image(results[2], "white_patch.png")
        save_rgba_image(results[3], "adaptive.png")
        print(f"Saved white balance results to: {output_path}")
    
    # Save background correction results
    if len(results) >= 7:
        save_rgba_image(results[4], "subtract.png")
        save_rgba_image(results[5], "replace.png")
        save_rgba_image(results[6], "blend.png")
        print(f"Saved background correction results to: {output_path}")
    
    # Save full processing result
    if len(results) >= 8:
        save_rgba_image(results[7], "full_processing.png")
        print(f"Saved full processing result to: {output_path / 'full_processing.png'}")

def main():
    """Main test function"""
    print("Scopra Image Processing Test Suite")
    print("=" * 50)
    
    try:
        # Test white balance methods
        wb_results = test_white_balance_methods()
        
        # Test background correction methods
        bg_results = test_background_correction_methods()
        
        # Test full processing
        full_results = test_full_processing()
        
        # Combine all results
        all_results = [wb_results[0]] + list(wb_results[1:]) + list(bg_results[1:]) + [full_results[1]]
        
        # Save results
        save_test_results(wb_results[0], all_results)
        
        print("\n" + "=" * 50)
        print("All tests completed successfully!")
        print("Check the 'test_output' directory for processed images.")
        
    except Exception as e:
        print(f"\nError during testing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 