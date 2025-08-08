#!/usr/bin/env python3
"""
Scopra - Main Application Entry Point

White balancing and background correction for RGBA images with TOML configuration.
"""

import uvicorn
import argparse
import logging
from pathlib import Path
from scopra import app, ConfigManager

def setup_logging(config_path: str = None):
    """Setup logging configuration"""
    config_manager = ConfigManager(config_path)
    log_config = config_manager.get_logging_config()
    
    logging.basicConfig(
        level=getattr(logging, log_config.get("level", "INFO")),
        format=log_config.get("format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s"),
        handlers=[
            logging.FileHandler(log_config.get("file", "scopra.log")),
            logging.StreamHandler()
        ]
    )

def main():
    """Main application entry point"""
    parser = argparse.ArgumentParser(
        description="Scopra - White Balancing and Background Correction API"
    )
    parser.add_argument(
        "--config", "-c",
        type=str,
        default="config.toml",
        help="Path to configuration file (default: config.toml)"
    )
    parser.add_argument(
        "--host", "-H",
        type=str,
        default="localhost",
        help="Host to bind to (default: localhost)"
    )
    parser.add_argument(
        "--port", "-p",
        type=int,
        default=8000,
        help="Port to bind to (default: 8000)"
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload for development"
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Number of worker processes (default: 1)"
    )
    parser.add_argument(
        "--create-config",
        action="store_true",
        help="Create a sample configuration file and exit"
    )
    
    args = parser.parse_args()
    
    if args.create_config:
        config_manager = ConfigManager()
        config_manager.create_sample_config("sample_config.toml")
        print("Sample configuration created: sample_config.toml")
        return
    
    # Setup logging
    setup_logging(args.config)
    logger = logging.getLogger(__name__)
    
    # Load configuration
    config_manager = ConfigManager(args.config)
    server_config = config_manager.get_server_config()
    
    # Override config with command line arguments
    host = args.host or server_config.get("host", "localhost")
    port = args.port or server_config.get("port", 8000)
    workers = args.workers or server_config.get("workers", 1)
    reload = args.reload or server_config.get("debug", False)
    
    logger.info(f"Starting Scopra API server on {host}:{port}")
    logger.info(f"Configuration loaded from: {args.config}")
    
    # Start server
    uvicorn.run(
        "scopra.api:app",
        host=host,
        port=port,
        reload=reload,
        workers=workers if not reload else 1,
        log_level="info"
    )

if __name__ == "__main__":
    main() 