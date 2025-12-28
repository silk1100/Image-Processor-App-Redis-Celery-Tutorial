from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import datetime as dt
import logging
import shutil
from pathlib import Path

from app.config import settings
from app.models import (
    FilterType,
    ProcessImageResponse,
    HealthResponse
)

from app.services.image_processor import image_processor

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="Image processing service - Phase 1: Synchronous (BLOCKING)",
    version='1.0.0'
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name='uploads')
app.mount("/processed", StaticFiles(directory=settings.PROCESSED_DIR), name='processed')

@app.get("/", tags=["Root"])
async def root():
    return {
        "service": settings.APP_NAME,
        "version": "1.0.0",
        "mode": "synchronous",
        "warning": "This version BLOCKS on image processing!"
    }

@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health():
    """
    Health check endpoint.
    
    Later we'll add Redis and Celery status here.
    """
    return HealthResponse(
        status="healthy",
        service=settings.APP_NAME,
        timestamp=datetime.now()
    )

@app.post("/process", response_model=ProcessImageResponse, tags=["Processing"])
async def process_image_endpoint(
    file: UploadFile = File(..., description="Image to process"),
    filter_type: FilterType = Form(..., description="Filter to apply")
):
    logger.info(f"Received upload: {file.filename}, filter: {filter_type}")
    
    # Validate file size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Seek back to start
    
    if file_size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Max size: {settings.MAX_FILE_SIZE / 1024 / 1024}MB"
        )
    
    # Save uploaded file
    upload_path = Path(settings.UPLOAD_DIR) / file.filename
    try:
        with upload_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        logger.info(f"Saved upload to {upload_path}")
    except Exception as e:
        logger.error(f"Failed to save upload: {e}")
        raise HTTPException(status_code=500, detail="Failed to save file")
    
    # Process image - THIS BLOCKS! ⚠️
    try:
        logger.warning(f"⚠️  Processing image synchronously - request will BLOCK for {settings.PROCESSING_DELAY}s")
        
        result = image_processor.process_image(
            filename=file.filename,
            filter_type=filter_type
        )
        
        logger.info("Processing complete, returning result")
        
        return ProcessImageResponse(
            message="Image processed successfully",
            filename=file.filename,
            original_path=f"/uploads/{file.filename}",
            processed_path=f"/processed/{Path(result['processed_path']).name}",
            filter_applied=result['filter_applied'],
            processing_time=result['processing_time']
        )
        
    except Exception as e:
        logger.error(f"Processing failed: {e}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@app.get("/image/{filename}", tags=["Files"])
async def get_processed_image(filename: str):
    """
    Retrieve a processed image.
    
    This works fine - no blocking here.
    """
    file_path = Path(settings.PROCESSED_DIR) / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(file_path)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)