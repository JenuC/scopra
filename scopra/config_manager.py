import tomllib
import tomli_w
from typing import Dict, Any, Optional
from pathlib import Path
import logging

class ConfigManager:
    """Manages TOML configuration files for the image processing system"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.logger = logging.getLogger(__name__)
        self.config_path = Path(config_path) if config_path else Path("config.toml")
        self.config = self._load_default_config()
        
        if self.config_path.exists():
            self.load_config()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration"""
        return {
            "server": {
                "host": "localhost",
                "port": 8000,
                "debug": False,
                "workers": 1
            },
            "image_processing": {
                "white_balance": {
                    "method": "gray_world",
                    "target_temperature": 6500.0,
                    "strength": 1.0,
                    "clip_percentile": 1.0
                },
                "background_correction": {
                    "method": "subtract",
                    "background_color": [255, 255, 255, 255],
                    "threshold": 0.1,
                    "blur_radius": 5,
                    "feather_edges": True
                }
            },
            "storage": {
                "input_dir": "uploads",
                "output_dir": "processed",
                "max_file_size": 10485760,  # 10MB
                "allowed_extensions": [".png", ".jpg", ".jpeg", ".tiff", ".bmp"]
            },
            "logging": {
                "level": "INFO",
                "file": "scopra.log",
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            }
        }
    
    def load_config(self, config_path: Optional[str] = None) -> Dict[str, Any]:
        """Load configuration from TOML file"""
        path = Path(config_path) if config_path else self.config_path
        
        try:
            with open(path, "rb") as f:
                loaded_config = tomllib.load(f)
            
            # Merge with default config
            self._merge_config(self.config, loaded_config)
            self.logger.info(f"Configuration loaded from {path}")
            
        except FileNotFoundError:
            self.logger.warning(f"Configuration file {path} not found, using defaults")
        except Exception as e:
            self.logger.error(f"Error loading configuration: {e}")
        
        return self.config
    
    def save_config(self, config_path: Optional[str] = None) -> None:
        """Save current configuration to TOML file"""
        path = Path(config_path) if config_path else self.config_path
        
        try:
            # Ensure directory exists
            path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(path, "wb") as f:
                tomli_w.dump(self.config, f)
            
            self.logger.info(f"Configuration saved to {path}")
            
        except Exception as e:
            self.logger.error(f"Error saving configuration: {e}")
    
    def _merge_config(self, base: Dict[str, Any], update: Dict[str, Any]) -> None:
        """Recursively merge configuration dictionaries"""
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_config(base[key], value)
            else:
                base[key] = value
    
    def get_image_processing_config(self) -> Dict[str, Any]:
        """Get image processing configuration"""
        return self.config.get("image_processing", {})
    
    def get_server_config(self) -> Dict[str, Any]:
        """Get server configuration"""
        return self.config.get("server", {})
    
    def get_storage_config(self) -> Dict[str, Any]:
        """Get storage configuration"""
        return self.config.get("storage", {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """Get logging configuration"""
        return self.config.get("logging", {})
    
    def update_image_processing_config(self, config: Dict[str, Any]) -> None:
        """Update image processing configuration"""
        self.config["image_processing"] = config
        self.save_config()
    
    def create_sample_config(self, output_path: str = "sample_config.toml") -> None:
        """Create a sample configuration file"""
        sample_config = {
            "server": {
                "host": "0.0.0.0",
                "port": 8000,
                "debug": True,
                "workers": 4
            },
            "image_processing": {
                "white_balance": {
                    "method": "adaptive",
                    "target_temperature": 5500.0,
                    "strength": 0.8,
                    "clip_percentile": 0.95
                },
                "background_correction": {
                    "method": "blend",
                    "background_color": [240, 240, 240, 255],
                    "threshold": 0.15,
                    "blur_radius": 3,
                    "feather_edges": True
                }
            },
            "storage": {
                "input_dir": "uploads",
                "output_dir": "processed",
                "max_file_size": 20971520,  # 20MB
                "allowed_extensions": [".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"]
            },
            "logging": {
                "level": "DEBUG",
                "file": "scopra_debug.log",
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            }
        }
        
        try:
            with open(output_path, "wb") as f:
                tomli_w.dump(sample_config, f)
            self.logger.info(f"Sample configuration created at {output_path}")
        except Exception as e:
            self.logger.error(f"Error creating sample configuration: {e}") 