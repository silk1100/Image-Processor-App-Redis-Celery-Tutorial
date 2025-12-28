import time
from pathlib import Path
from PIL import Image, ImageFilter
from app.config import settings
from app.models import FilterType
import logging

logger = logging.getLogger(__name__)

class ImageProcessor:

    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.processed_dir = Path(settings.PROCESSED_DIR)
    
    def process_image(
        self, 
        filename: str, 
        filter_type: FilterType
    ) -> dict:
        """
        Process an image with the specified filter.
        
        THIS IS SYNCHRONOUS - blocks until complete!
        
        Args:
            filename: Name of uploaded file
            filter_type: Filter to apply
            
        Returns:
            dict with processing results
        """
        start_time = time.time()
        
        # Construct paths
        input_path = self.upload_dir / filename
        output_filename = f"{Path(filename).stem}_{filter_type.value}{Path(filename).suffix}"
        output_path = self.processed_dir / output_filename
        
        logger.info(f"Starting to process {filename} with {filter_type}")
        
        if settings.MOCK_PROCESSING:
            # MOCK: Just simulate processing with sleep
            logger.info(f"Mock processing - sleeping for {settings.PROCESSING_DELAY}s")
            time.sleep(settings.PROCESSING_DELAY)  # THIS BLOCKS! ⚠️
            
            # Copy file to simulate processing
            import shutil
            shutil.copy(input_path, output_path)
            
        else:
            # REAL: Actually process the image
            self._apply_filter(input_path, output_path, filter_type)
        
        processing_time = time.time() - start_time
        
        logger.info(f"Finished processing {filename} in {processing_time:.2f}s")
        
        return {
            "original_path": str(input_path),
            "processed_path": str(output_path),
            "processing_time": processing_time,
            "filter_applied": filter_type
        }
    
    def _apply_filter(
        self,
        input_path: str,
        output_path: str,
        filter_type: FilterType
    ):
        logger.info(f"Applying {filter_type} filter")
        
        # Open image
        with Image.open(input_path) as img:
            
            # Apply filter based on type
            if filter_type == FilterType.GRAYSCALE:
                processed = img.convert('L')
                
            elif filter_type == FilterType.BLUR:
                processed = img.filter(ImageFilter.GaussianBlur(radius=5))
                
            elif filter_type == FilterType.SEPIA:
                processed = self._apply_sepia(img)
                
            elif filter_type == FilterType.SHARPEN:
                processed = img.filter(ImageFilter.SHARPEN)
            
            else:
                raise ValueError(f"Unknown filter type: {filter_type}")
            
            # Save processed image
            processed.save(output_path)
    
    def _apply_sepia(self, img: Image) -> Image:
        """Apply sepia tone effect"""
        # Convert to RGB if necessary
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Get pixel data
        pixels = img.load()
        width, height = img.size
        
        # Apply sepia formula to each pixel
        for y in range(height):
            for x in range(width):
                r, g, b = pixels[x, y]
                
                # Sepia formula
                tr = int(0.393 * r + 0.769 * g + 0.189 * b)
                tg = int(0.349 * r + 0.686 * g + 0.168 * b)
                tb = int(0.272 * r + 0.534 * g + 0.131 * b)
                
                # Clamp values to 0-255
                pixels[x, y] = (
                    min(255, tr),
                    min(255, tg),
                    min(255, tb)
                )
        
        return img


# Global instance
image_processor = ImageProcessor()