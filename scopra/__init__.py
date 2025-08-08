"""
Scopra - White Balancing and Background Correction for RGBA Images

A comprehensive image processing system with TOML configuration and REST API endpoints.
"""

__version__ = "1.0.0"
__author__ = "Scopra Team"

from .image_processor import ImageProcessor, WhiteBalanceConfig, BackgroundCorrectionConfig
from .config_manager import ConfigManager
from .api import app

__all__ = [
    "ImageProcessor",
    "WhiteBalanceConfig", 
    "BackgroundCorrectionConfig",
    "ConfigManager",
    "app"
] 