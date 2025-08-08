from fastapi import FastAPI, File, UploadFile, HTTPException, Form, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import cv2
import numpy as np
import io
import base64
from pathlib import Path
import uuid
import logging
import asyncio
from datetime import datetime

from .image_processor import ImageProcessor
from .config_manager import ConfigManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Scopra Image Processing API",
    description="White balancing and background correction for RGBA images",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
config_manager = ConfigManager()
image_processor = ImageProcessor(config_manager.get_image_processing_config())

# Pydantic models for request/response
class ProcessingRequest(BaseModel):
    apply_white_balance: bool = True
    apply_background_correction: bool = True
    white_balance_config: Optional[Dict[str, Any]] = None
    background_config: Optional[Dict[str, Any]] = None

class ProcessingResponse(BaseModel):
    success: bool
    message: str
    processing_time: float
    image_stats: Optional[Dict[str, Any]] = None
    output_path: Optional[str] = None

class ConfigResponse(BaseModel):
    current_config: Dict[str, Any]
    message: str

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str

# Utility functions
def image_to_rgba(image_array: np.ndarray) -> np.ndarray:
    """Convert image to RGBA format"""
    if len(image_array.shape) == 2:  # Grayscale
        return cv2.cvtColor(image_array, cv2.COLOR_GRAY2RGBA)
    elif image_array.shape[2] == 3:  # RGB
        return cv2.cvtColor(image_array, cv2.COLOR_RGB2RGBA)
    elif image_array.shape[2] == 4:  # RGBA
        return image_array
    else:
        raise ValueError(f"Unsupported image format with {image_array.shape[2]} channels")

def save_image(image: np.ndarray, output_path: Path) -> None:
    """Save image to file"""
    # Convert RGBA to BGRA for OpenCV
    if image.shape[2] == 4:
        bgra = cv2.cvtColor(image, cv2.COLOR_RGBA2BGRA)
        cv2.imwrite(str(output_path), bgra)
    else:
        cv2.imwrite(str(output_path), image)

def create_directories():
    """Create necessary directories"""
    storage_config = config_manager.get_storage_config()
    Path(storage_config["input_dir"]).mkdir(exist_ok=True)
    Path(storage_config["output_dir"]).mkdir(exist_ok=True)

# API Endpoints

@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version="1.0.0"
    )

@app.get("/config", response_model=ConfigResponse)
async def get_config():
    """Get current configuration"""
    return ConfigResponse(
        current_config=config_manager.config,
        message="Current configuration retrieved successfully"
    )

@app.post("/config", response_model=ConfigResponse)
async def update_config(config: Dict[str, Any]):
    """Update configuration"""
    try:
        # Update image processing config
        if "image_processing" in config:
            config_manager.update_image_processing_config(config["image_processing"])
            # Reinitialize processor with new config
            global image_processor
            image_processor = ImageProcessor(config_manager.get_image_processing_config())
        
        return ConfigResponse(
            current_config=config_manager.config,
            message="Configuration updated successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error updating configuration: {str(e)}")

@app.post("/config/sample")
async def create_sample_config():
    """Create a sample configuration file"""
    try:
        config_manager.create_sample_config()
        return {"message": "Sample configuration created successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating sample config: {str(e)}")

@app.post("/process", response_model=ProcessingResponse)
async def process_image(
    file: UploadFile = File(...),
    apply_white_balance: bool = Form(True),
    apply_background_correction: bool = Form(True),
    white_balance_method: Optional[str] = Form(None),
    target_temperature: Optional[float] = Form(None),
    background_method: Optional[str] = Form(None),
    background_color: Optional[str] = Form(None)
):
    """Process image with white balancing and background correction"""
    start_time = datetime.now()
    
    try:
        # Validate file
        storage_config = config_manager.get_storage_config()
        if file.size > storage_config["max_file_size"]:
            raise HTTPException(status_code=400, detail="File too large")
        
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in storage_config["allowed_extensions"]:
            raise HTTPException(status_code=400, detail="Unsupported file format")
        
        # Read image
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_UNCHANGED)
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Convert to RGBA
        image = image_to_rgba(image)
        
        # Update processor config if parameters provided
        if white_balance_method or target_temperature:
            wb_config = image_processor.white_balance_config
            if white_balance_method:
                wb_config.method = white_balance_method
            if target_temperature:
                wb_config.target_temperature = target_temperature
        
        if background_method or background_color:
            bg_config = image_processor.background_config
            if background_method:
                bg_config.method = background_method
            if background_color:
                # Parse background color (format: "r,g,b,a" or "r,g,b")
                try:
                    color_parts = background_color.split(",")
                    if len(color_parts) == 3:
                        bg_config.background_color = tuple(map(int, color_parts)) + (255,)
                    elif len(color_parts) == 4:
                        bg_config.background_color = tuple(map(int, color_parts))
                    else:
                        raise ValueError("Invalid background color format")
                except Exception as e:
                    raise HTTPException(status_code=400, detail=f"Invalid background color: {str(e)}")
        
        # Process image
        processed_image = image_processor.process_image(
            image,
            apply_white_balance=apply_white_balance,
            apply_background_correction=apply_background_correction
        )
        
        # Get processing stats
        stats = image_processor.get_processing_stats(processed_image)
        
        # Save processed image
        create_directories()
        output_filename = f"processed_{uuid.uuid4().hex}{file_ext}"
        output_path = Path(storage_config["output_dir"]) / output_filename
        save_image(processed_image, output_path)
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        return ProcessingResponse(
            success=True,
            message="Image processed successfully",
            processing_time=processing_time,
            image_stats=stats,
            output_path=str(output_path)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing image: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

@app.get("/download/{filename}")
async def download_processed_image(filename: str):
    """Download processed image"""
    storage_config = config_manager.get_storage_config()
    file_path = Path(storage_config["output_dir"]) / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=str(file_path),
        filename=filename,
        media_type="application/octet-stream"
    )

@app.post("/process/batch")
async def process_batch(
    files: List[UploadFile] = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Process multiple images in batch"""
    try:
        storage_config = config_manager.get_storage_config()
        results = []
        
        for file in files:
            # Validate file
            if file.size > storage_config["max_file_size"]:
                results.append({
                    "filename": file.filename,
                    "success": False,
                    "error": "File too large"
                })
                continue
            
            file_ext = Path(file.filename).suffix.lower()
            if file_ext not in storage_config["allowed_extensions"]:
                results.append({
                    "filename": file.filename,
                    "success": False,
                    "error": "Unsupported file format"
                })
                continue
            
            # Process file
            try:
                contents = await file.read()
                nparr = np.frombuffer(contents, np.uint8)
                image = cv2.imdecode(nparr, cv2.IMREAD_UNCHANGED)
                
                if image is None:
                    results.append({
                        "filename": file.filename,
                        "success": False,
                        "error": "Invalid image file"
                    })
                    continue
                
                # Convert to RGBA and process
                image = image_to_rgba(image)
                processed_image = image_processor.process_image(image)
                
                # Save processed image
                create_directories()
                output_filename = f"batch_{uuid.uuid4().hex}{file_ext}"
                output_path = Path(storage_config["output_dir"]) / output_filename
                save_image(processed_image, output_path)
                
                results.append({
                    "filename": file.filename,
                    "success": True,
                    "output_path": str(output_path)
                })
                
            except Exception as e:
                results.append({
                    "filename": file.filename,
                    "success": False,
                    "error": str(e)
                })
        
        return {
            "message": f"Batch processing completed. {len([r for r in results if r['success']])}/{len(results)} files processed successfully.",
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in batch processing: {str(e)}")

@app.get("/stats")
async def get_processing_stats():
    """Get system statistics"""
    storage_config = config_manager.get_storage_config()
    
    input_dir = Path(storage_config["input_dir"])
    output_dir = Path(storage_config["output_dir"])
    
    stats = {
        "input_files": len(list(input_dir.glob("*"))) if input_dir.exists() else 0,
        "output_files": len(list(output_dir.glob("*"))) if output_dir.exists() else 0,
        "config": config_manager.get_image_processing_config(),
        "storage": storage_config
    }
    
    return stats

@app.delete("/cleanup")
async def cleanup_files():
    """Clean up processed files"""
    try:
        storage_config = config_manager.get_storage_config()
        output_dir = Path(storage_config["output_dir"])
        
        if output_dir.exists():
            for file in output_dir.glob("*"):
                file.unlink()
        
        return {"message": "Cleanup completed successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error during cleanup: {str(e)}")

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logger.info("Starting Scopra Image Processing API")
    create_directories()

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Scopra Image Processing API") 