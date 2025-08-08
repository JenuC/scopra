import cv2
import numpy as np
from typing import Tuple, Optional, Dict, Any
from dataclasses import dataclass
import logging

@dataclass
class WhiteBalanceConfig:
    """Configuration for white balancing algorithm"""
    method: str = "gray_world"  # "gray_world", "white_patch", "adaptive"
    target_temperature: float = 6500.0  # Target color temperature in Kelvin
    strength: float = 1.0  # Strength of correction (0.0 to 1.0)
    clip_percentile: float = 1.0  # Percentile for clipping in adaptive method

@dataclass
class BackgroundCorrectionConfig:
    """Configuration for background correction algorithm"""
    method: str = "subtract"  # "subtract", "replace", "blend"
    background_color: Tuple[int, int, int, int] = (255, 255, 255, 255)  # RGBA
    threshold: float = 0.1  # Alpha threshold for background detection
    blur_radius: int = 5  # Gaussian blur radius for smoothing
    feather_edges: bool = True  # Whether to feather edges

class ImageProcessor:
    """Main image processing class for white balancing and background correction"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.logger = logging.getLogger(__name__)
        self.white_balance_config = WhiteBalanceConfig()
        self.background_config = BackgroundCorrectionConfig()
        
        if config:
            self._load_config(config)
    
    def _load_config(self, config: Dict[str, Any]):
        """Load configuration from dictionary"""
        if 'white_balance' in config:
            wb_config = config['white_balance']
            self.white_balance_config = WhiteBalanceConfig(
                method=wb_config.get('method', 'gray_world'),
                target_temperature=wb_config.get('target_temperature', 6500.0),
                strength=wb_config.get('strength', 1.0),
                clip_percentile=wb_config.get('clip_percentile', 1.0)
            )
        
        if 'background_correction' in config:
            bg_config = config['background_correction']
            self.background_config = BackgroundCorrectionConfig(
                method=bg_config.get('method', 'subtract'),
                background_color=tuple(bg_config.get('background_color', [255, 255, 255, 255])),
                threshold=bg_config.get('threshold', 0.1),
                blur_radius=bg_config.get('blur_radius', 5),
                feather_edges=bg_config.get('feather_edges', True)
            )
    
    def gray_world_white_balance(self, image: np.ndarray) -> np.ndarray:
        """Apply gray world assumption for white balancing"""
        # Convert to float for calculations
        img_float = image.astype(np.float32) / 255.0
        
        # Calculate mean for each channel
        means = np.mean(img_float, axis=(0, 1))
        
        # Calculate scaling factors (assuming gray world)
        gray_mean = np.mean(means[:3])  # Only RGB channels
        scaling_factors = gray_mean / means[:3]
        
        # Apply correction with strength factor
        corrected = img_float.copy()
        for i in range(3):  # RGB channels only
            corrected[:, :, i] *= (1 + (scaling_factors[i] - 1) * self.white_balance_config.strength)
        
        # Clip values to valid range
        corrected = np.clip(corrected, 0, 1)
        
        # Convert back to uint8
        return (corrected * 255).astype(np.uint8)
    
    def white_patch_white_balance(self, image: np.ndarray) -> np.ndarray:
        """Apply white patch assumption for white balancing"""
        # Convert to float
        img_float = image.astype(np.float32) / 255.0
        
        # Find the brightest pixel (assumed to be white)
        brightness = np.mean(img_float[:, :, :3], axis=2)
        max_brightness_idx = np.unravel_index(np.argmax(brightness), brightness.shape)
        
        # Get the RGB values of the brightest pixel
        white_patch = img_float[max_brightness_idx[0], max_brightness_idx[1], :3]
        
        # Calculate scaling factors
        scaling_factors = 1.0 / white_patch
        
        # Apply correction
        corrected = img_float.copy()
        for i in range(3):
            corrected[:, :, i] *= (1 + (scaling_factors[i] - 1) * self.white_balance_config.strength)
        
        # Clip and convert back
        corrected = np.clip(corrected, 0, 1)
        return (corrected * 255).astype(np.uint8)
    
    def adaptive_white_balance(self, image: np.ndarray) -> np.ndarray:
        """Apply adaptive white balancing based on color temperature"""
        # Convert to LAB color space
        lab = cv2.cvtColor(image[:, :, :3], cv2.COLOR_RGB2LAB)
        
        # Calculate color temperature from a and b channels
        a_mean = np.mean(lab[:, :, 1])
        b_mean = np.mean(lab[:, :, 2])
        
        # Estimate current color temperature (simplified)
        current_temp = 6500 + (a_mean - 128) * 50 + (b_mean - 128) * 30
        
        # Calculate correction factor
        temp_ratio = self.white_balance_config.target_temperature / current_temp
        
        # Apply correction to LAB channels
        corrected_lab = lab.copy()
        corrected_lab[:, :, 1] = 128 + (lab[:, :, 1] - 128) * temp_ratio
        corrected_lab[:, :, 2] = 128 + (lab[:, :, 2] - 128) * temp_ratio
        
        # Convert back to RGB
        corrected_rgb = cv2.cvtColor(corrected_lab, cv2.COLOR_LAB2RGB)
        
        # Apply strength factor
        corrected_rgb = image[:, :, :3] * (1 - self.white_balance_config.strength) + \
                       corrected_rgb * self.white_balance_config.strength
        
        # Reconstruct RGBA image
        result = image.copy()
        result[:, :, :3] = corrected_rgb.astype(np.uint8)
        
        return result
    
    def apply_white_balance(self, image: np.ndarray) -> np.ndarray:
        """Apply white balancing based on configured method"""
        if image.shape[2] != 4:
            raise ValueError("Image must be RGBA (4 channels)")
        
        if self.white_balance_config.method == "gray_world":
            return self.gray_world_white_balance(image)
        elif self.white_balance_config.method == "white_patch":
            return self.white_patch_white_balance(image)
        elif self.white_balance_config.method == "adaptive":
            return self.adaptive_white_balance(image)
        else:
            raise ValueError(f"Unknown white balance method: {self.white_balance_config.method}")
    
    def subtract_background(self, image: np.ndarray) -> np.ndarray:
        """Subtract background color from image"""
        # Create background mask based on alpha channel
        alpha = image[:, :, 3].astype(np.float32) / 255.0
        mask = alpha > self.background_config.threshold
        
        # Create background image
        bg_color = np.array(self.background_config.background_color[:3], dtype=np.uint8)
        background = np.full_like(image[:, :, :3], bg_color)
        
        # Blend foreground and background
        result = image.copy()
        for i in range(3):
            result[:, :, i] = (image[:, :, i] * alpha + background[:, :, i] * (1 - alpha)).astype(np.uint8)
        
        return result
    
    def replace_background(self, image: np.ndarray) -> np.ndarray:
        """Replace background with specified color"""
        # Create background mask
        alpha = image[:, :, 3].astype(np.float32) / 255.0
        mask = alpha > self.background_config.threshold
        
        # Create result image
        result = np.full_like(image, self.background_config.background_color)
        
        # Copy foreground pixels
        result[mask] = image[mask]
        
        return result
    
    def blend_background(self, image: np.ndarray) -> np.ndarray:
        """Blend image with background color"""
        # Apply Gaussian blur to alpha channel for feathering
        if self.background_config.feather_edges:
            alpha = cv2.GaussianBlur(image[:, :, 3], 
                                   (self.background_config.blur_radius, self.background_config.blur_radius), 0)
        else:
            alpha = image[:, :, 3]
        
        alpha = alpha.astype(np.float32) / 255.0
        
        # Create background
        bg_color = np.array(self.background_config.background_color[:3], dtype=np.uint8)
        background = np.full_like(image[:, :, :3], bg_color)
        
        # Blend
        result = image.copy()
        for i in range(3):
            result[:, :, i] = (image[:, :, i] * alpha + background[:, :, i] * (1 - alpha)).astype(np.uint8)
        
        return result
    
    def apply_background_correction(self, image: np.ndarray) -> np.ndarray:
        """Apply background correction based on configured method"""
        if image.shape[2] != 4:
            raise ValueError("Image must be RGBA (4 channels)")
        
        if self.background_config.method == "subtract":
            return self.subtract_background(image)
        elif self.background_config.method == "replace":
            return self.replace_background(image)
        elif self.background_config.method == "blend":
            return self.blend_background(image)
        else:
            raise ValueError(f"Unknown background correction method: {self.background_config.method}")
    
    def process_image(self, image: np.ndarray, 
                     apply_white_balance: bool = True,
                     apply_background_correction: bool = True) -> np.ndarray:
        """Process image with white balancing and background correction"""
        if image.shape[2] != 4:
            raise ValueError("Image must be RGBA (4 channels)")
        
        result = image.copy()
        
        if apply_white_balance:
            self.logger.info("Applying white balance...")
            result = self.apply_white_balance(result)
        
        if apply_background_correction:
            self.logger.info("Applying background correction...")
            result = self.apply_background_correction(result)
        
        return result
    
    def get_processing_stats(self, image: np.ndarray) -> Dict[str, Any]:
        """Get statistics about the image processing"""
        stats = {
            'image_size': image.shape[:2],
            'channels': image.shape[2],
            'mean_rgb': np.mean(image[:, :, :3], axis=(0, 1)).tolist(),
            'mean_alpha': np.mean(image[:, :, 3]),
            'std_rgb': np.std(image[:, :, :3], axis=(0, 1)).tolist(),
            'white_balance_config': {
                'method': self.white_balance_config.method,
                'target_temperature': self.white_balance_config.target_temperature,
                'strength': self.white_balance_config.strength
            },
            'background_config': {
                'method': self.background_config.method,
                'background_color': self.background_config.background_color,
                'threshold': self.background_config.threshold,
                'blur_radius': self.background_config.blur_radius,
                'feather_edges': self.background_config.feather_edges
            }
        }
        return stats 