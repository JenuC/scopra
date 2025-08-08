# Scopra - White Balancing and Background Correction for RGBA Images

A comprehensive image processing system that provides white balancing and background correction algorithms for RGBA images, presented as TOML-configured REST API endpoints.

## Features

### White Balancing Algorithms
- **Gray World Assumption**: Assumes the average color in the image should be gray
- **White Patch Method**: Uses the brightest pixel as a white reference
- **Adaptive Method**: Adjusts color temperature based on LAB color space analysis

### Background Correction Methods
- **Subtract**: Blends foreground with background color based on alpha channel
- **Replace**: Completely replaces background with specified color
- **Blend**: Smooth blending with optional edge feathering

### Configuration Management
- TOML-based configuration files
- Runtime configuration updates via API
- Sample configuration generation

### API Endpoints
- Single image processing
- Batch processing
- Configuration management
- File download
- System statistics

## Installation

### Option 1: Automatic Installation (Recommended)

1. Clone the repository:
```bash
git clone <repository-url>
cd scopra
```

2. Run the automatic installation script:
```bash
python install.py
```

This script will automatically detect your NumPy version and install compatible packages.

### Option 2: Manual Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd scopra
```

2. **For NumPy 1.x (recommended for stability):**
```bash
pip install -r requirements.txt
```

3. **For NumPy 2.x (if you need newer NumPy features):**
```bash
pip install -r requirements_numpy2.txt
```

4. Create a sample configuration:
```bash
python main.py --create-config
```

### Troubleshooting NumPy/OpenCV Compatibility

If you encounter NumPy/OpenCV compatibility issues:

1. **Clean existing installation:**
```bash
pip uninstall -y opencv-python opencv-python-headless numpy
```

2. **Install compatible versions:**
```bash
# For NumPy 1.x
pip install numpy==1.24.3 opencv-python==4.9.0.80

# For NumPy 2.x
pip install numpy>=2.0.0 opencv-python-headless==4.9.0.80
```

3. **Test the installation:**
```bash
python -c "import numpy; import cv2; print('Installation successful!')"
```

## Quick Start

1. Start the server:
```bash
python main.py
```

2. The API will be available at `http://localhost:8000`

3. Access the interactive API documentation at `http://localhost:8000/docs`

## Configuration

The system uses TOML configuration files. Here's an example configuration:

```toml
[server]
host = "0.0.0.0"
port = 8000
debug = true
workers = 4

[image_processing.white_balance]
method = "adaptive"
target_temperature = 5500.0
strength = 0.8
clip_percentile = 0.95

[image_processing.background_correction]
method = "blend"
background_color = [240, 240, 240, 255]
threshold = 0.15
blur_radius = 3
feather_edges = true

[storage]
input_dir = "uploads"
output_dir = "processed"
max_file_size = 20971520
allowed_extensions = [".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"]

[logging]
level = "INFO"
file = "scopra.log"
format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
```

## API Usage

### Process Single Image

```bash
curl -X POST "http://localhost:8000/process" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@image.png" \
  -F "apply_white_balance=true" \
  -F "apply_background_correction=true" \
  -F "white_balance_method=adaptive" \
  -F "target_temperature=5500.0" \
  -F "background_method=blend" \
  -F "background_color=240,240,240,255"
```

### Batch Processing

```bash
curl -X POST "http://localhost:8000/process/batch" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "files=@image1.png" \
  -F "files=@image2.png" \
  -F "files=@image3.png"
```

### Get Configuration

```bash
curl -X GET "http://localhost:8000/config"
```

### Update Configuration

```bash
curl -X POST "http://localhost:8000/config" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "image_processing": {
      "white_balance": {
        "method": "gray_world",
        "strength": 0.9
      }
    }
  }'
```

### Download Processed Image

```bash
curl -X GET "http://localhost:8000/download/processed_filename.png" \
  --output downloaded_image.png
```

## Python Client Example

```python
import requests
from pathlib import Path

# Process an image
with open("input_image.png", "rb") as f:
    files = {"file": f}
    data = {
        "apply_white_balance": "true",
        "apply_background_correction": "true",
        "white_balance_method": "adaptive",
        "target_temperature": "5500.0",
        "background_method": "blend",
        "background_color": "240,240,240,255"
    }
    
    response = requests.post("http://localhost:8000/process", 
                           files=files, data=data)
    
    if response.status_code == 200:
        result = response.json()
        print(f"Processing time: {result['processing_time']}s")
        print(f"Output path: {result['output_path']}")
        
        # Download the processed image
        filename = Path(result['output_path']).name
        download_response = requests.get(f"http://localhost:8000/download/{filename}")
        
        with open(f"processed_{filename}", "wb") as f:
            f.write(download_response.content)
```

## Algorithm Details

### White Balancing

#### Gray World Method
- Calculates the mean color values for each RGB channel
- Assumes the average should be gray (equal RGB values)
- Applies scaling factors to correct color balance

#### White Patch Method
- Finds the brightest pixel in the image
- Uses it as a white reference point
- Scales all channels to normalize the white point

#### Adaptive Method
- Converts image to LAB color space
- Estimates current color temperature from a and b channels
- Applies temperature correction based on target temperature

### Background Correction

#### Subtract Method
- Uses alpha channel to determine foreground/background
- Blends foreground with background color based on alpha values
- Preserves transparency information

#### Replace Method
- Completely replaces background pixels with specified color
- Maintains foreground pixels as-is
- Creates solid background

#### Blend Method
- Applies Gaussian blur to alpha channel for smooth transitions
- Blends foreground with background color
- Provides natural-looking edge feathering

## Command Line Options

```bash
python main.py --help
```

Options:
- `--config, -c`: Path to configuration file (default: config.toml)
- `--host, -H`: Host to bind to (default: localhost)
- `--port, -p`: Port to bind to (default: 8000)
- `--reload`: Enable auto-reload for development
- `--workers`: Number of worker processes (default: 1)
- `--create-config`: Create a sample configuration file and exit

## Development

### Running in Development Mode

```bash
python main.py --reload --debug
```

### Running with Custom Configuration

```bash
python main.py --config custom_config.toml --host 0.0.0.0 --port 8080
```

### Testing

The API includes comprehensive error handling and validation:
- File size limits
- Supported file formats
- Image format validation
- Configuration validation

## Project Structure

```
scopra/
├── __init__.py              # Package initialization
├── image_processor.py       # Core image processing algorithms
├── config_manager.py        # TOML configuration management
├── api.py                   # FastAPI application and endpoints
├── main.py                  # Application entry point
├── requirements.txt         # Python dependencies
├── README.md               # This file
├── config.toml             # Default configuration
└── sample_config.toml      # Sample configuration
```

## Dependencies

- **FastAPI**: Modern web framework for building APIs
- **OpenCV**: Computer vision library for image processing
- **NumPy**: Numerical computing library
- **TOML**: Configuration file format
- **Uvicorn**: ASGI server for running FastAPI applications

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Support

For issues and questions, please open an issue on the GitHub repository. 