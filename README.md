# Image Processor - Phase 1: Synchronous (Blocking) Implementation

## Overview

This is **Phase 1** of a learning project that demonstrates the problems with synchronous, blocking image processing in a web API. This implementation intentionally shows the **wrong way** to handle time-consuming tasks in a web service, serving as a baseline for comparison with Phase 2 (async implementation with Redis and Celery).

## Purpose

### What This Phase Demonstrates

❌ **Problems with synchronous processing:**
- API requests **block** while processing images (3-5 seconds per request)
- Multiple requests are processed **sequentially**, not in parallel
- Server cannot handle other requests during processing
- No way to check processing status
- No retry mechanism on failures
- Poor user experience (long wait times)

### Learning Objectives

1. **Experience the blocking problem firsthand** - Upload multiple images and watch them process one at a time
2. **Understand why async processing is needed** - Feel the pain of waiting
3. **Establish a baseline** - This code will be refactored in Phase 2 to solve these problems

## Features

- ✅ Image upload endpoint
- ✅ Multiple filter types (grayscale, blur, sepia, sharpen)
- ✅ File validation (type, size)
- ✅ Mock processing mode (simulates processing with sleep)
- ✅ Real processing mode (uses Pillow for actual image manipulation)
- ✅ Health check endpoint
- ✅ Static file serving for viewing processed images
- ❌ No async processing
- ❌ No caching
- ❌ No task queuing
- ❌ No status tracking

## Architecture
```
User Request
    ↓
FastAPI Endpoint
    ↓
Process Image (BLOCKS for 3-5 seconds) ⚠️
    ↓
Return Result
    ↓
User Waits... 😴
```

**Key Problem**: The entire request-response cycle is blocked during processing.

## Project Structure
```
image_processor_phase1/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application
│   ├── config.py                  # Configuration settings
│   ├── models.py                  # Pydantic models
│   └── services/
│       ├── __init__.py
│       └── image_processor.py     # Image processing logic (BLOCKING)
│
├── uploads/                       # Uploaded images (created automatically)
├── processed/                     # Processed images (created automatically)
├── requirements.txt               # Python dependencies
├── .env                          # Environment variables (create this)
├── .env.example                  # Environment template
├── .gitignore
└── README.md                     # This file
```

## Prerequisites

- Python 3.11 or higher
- pip (Python package manager)

## Installation

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd image_processor_phase1
```

### 2. Create a virtual environment (recommended)
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create environment file
```bash
# Copy the example environment file
cp .env.example .env

# Or create .env manually with these contents:
cat > .env << EOF
DEBUG=true
MOCK_PROCESSING=true
PROCESSING_DELAY=3
EOF
```

## Running the Application

### Start the server
```bash
uvicorn app.main:app --reload
```

**Expected output:**
```
INFO:     Will watch for changes in these directories: ['/path/to/project']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using StatReload
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

The server is now running at: **http://localhost:8000**

### View API documentation

Open your browser and visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Usage

### 1. Health Check
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "Image Processor",
  "timestamp": "2024-12-28T10:30:45.123456"
}
```

### 2. Process an Image

#### Using curl
```bash
# Upload and process an image
curl -X POST "http://localhost:8000/process" \
  -F "file=@path/to/your/image.jpg" \
  -F "filter_type=grayscale"
```

**Note**: The `@` symbol tells curl to read the file from disk. Replace `path/to/your/image.jpg` with the actual path to your image.

**Response (after 3 seconds):**
```json
{
  "message": "Image processed successfully",
  "filename": "image.jpg",
  "original_path": "/uploads/image.jpg",
  "processed_path": "/processed/image_grayscale.jpg",
  "filter_applied": "grayscale",
  "processing_time": 3.02
}
```

#### Using the Swagger UI

1. Go to http://localhost:8000/docs
2. Click on `POST /process`
3. Click "Try it out"
4. Upload a file and select a filter type
5. Click "Execute"
6. **Watch the spinner** - this is the blocking problem! ⚠️

### 3. Available Filters

- `grayscale` - Convert to black and white
- `blur` - Apply Gaussian blur
- `sepia` - Apply sepia tone effect
- `sharpen` - Sharpen the image

### 4. View Processed Images

After processing, images are accessible at:
```
http://localhost:8000/processed/<filename>
```

Example:
```
http://localhost:8000/processed/image_grayscale.jpg
```

## Demonstrating the Blocking Problem

### Experiment 1: Sequential Processing

Open **two terminal windows** and run these commands simultaneously:

**Terminal 1:**
```bash
time curl -X POST "http://localhost:8000/process" \
  -F "file=@image1.jpg" \
  -F "filter_type=grayscale"
```

**Terminal 2 (run immediately after Terminal 1):**
```bash
time curl -X POST "http://localhost:8000/process" \
  -F "file=@image2.jpg" \
  -F "filter_type=blur"
```

**Expected Result:**
- Request 1: ~3 seconds
- Request 2: ~6 seconds (waits for Request 1 to finish)
- **Total: ~6 seconds** (sequential processing)

**Problem**: The second request is blocked until the first completes!

### Experiment 2: Server Unresponsiveness

1. Start processing a large image (or set `PROCESSING_DELAY=10` in `.env`)
2. While processing, try accessing the health check:
```bash
   curl http://localhost:8000/health
```
3. **Notice**: The health check also blocks! The entire server is frozen.

### Experiment 3: Mock vs Real Processing

**Mock mode** (default in `.env`):
```bash
MOCK_PROCESSING=true
PROCESSING_DELAY=3
```
- Uses `time.sleep(3)` to simulate processing
- Doesn't actually modify the image
- Easier to test and reproduce blocking

**Real mode**:
```bash
MOCK_PROCESSING=false
```
- Uses Pillow for actual image processing
- CPU-intensive operations
- Also blocks, but processing time varies by image size

## Configuration

### Environment Variables

Edit `.env` to configure the application:
```bash
# Application settings
DEBUG=true                    # Enable debug mode
APP_NAME="Image Processor"    # Application name

# Processing settings
MOCK_PROCESSING=true          # true = simulate, false = real processing
PROCESSING_DELAY=3            # Seconds to simulate (only if MOCK_PROCESSING=true)

# File settings
MAX_FILE_SIZE=10485760        # Max upload size in bytes (10MB default)
```

### Allowed File Types

The following image formats are supported:
- `.jpg`, `.jpeg`
- `.png`
- `.gif`
- `.webp`

## API Endpoints

### `GET /`
Root endpoint with service information.

### `GET /health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "Image Processor",
  "timestamp": "2024-12-28T10:30:45"
}
```

### `POST /process`
Upload and process an image.

**Request:**
- `file` (required): Image file to upload
- `filter_type` (required): Filter to apply (`grayscale`, `blur`, `sepia`, `sharpen`)

**Response:**
```json
{
  "message": "Image processed successfully",
  "filename": "image.jpg",
  "original_path": "/uploads/image.jpg",
  "processed_path": "/processed/image_grayscale.jpg",
  "filter_applied": "grayscale",
  "processing_time": 3.02
}
```

### `GET /image/{filename}`
Retrieve a processed image.

**Response:** Image file

### Static Routes
- `/uploads/{filename}` - Access uploaded images
- `/processed/{filename}` - Access processed images

## Troubleshooting

### Port 8000 already in use
```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use a different port
uvicorn app.main:app --port 8001 --reload
```

### Module not found errors
```bash
# Make sure virtual environment is activated
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### File upload fails

- Check file size (must be < 10MB)
- Check file extension (must be jpg, jpeg, png, gif, or webp)
- Use `@` symbol in curl: `-F "file=@image.jpg"` not `-F "file=image.jpg"`

### Images not processing

- Check server logs in terminal
- Verify `.env` file exists with correct settings
- Check `uploads/` and `processed/` directories exist (created automatically)

## Key Takeaways

After working with Phase 1, you should understand:

1. ✅ **Blocking operations** prevent the server from handling concurrent requests
2. ✅ **Synchronous processing** creates poor user experience (long waits)
3. ✅ **No status tracking** means users can't check "is it done yet?"
4. ✅ **Sequential processing** wastes resources (can't utilize multiple CPU cores)
5. ✅ **Server becomes unresponsive** during processing

## What's Next: Phase 2

Phase 2 will solve all these problems by introducing:

- **Redis**: Message broker and cache
- **Celery**: Distributed task queue for async processing
- **Docker**: Container orchestration for multiple services
- **Background workers**: Process images in separate processes
- **Task status tracking**: Check processing status anytime
- **Caching**: Avoid reprocessing the same images
- **Flower**: Web UI for monitoring tasks

**Phase 2 Architecture:**
```
User Request
    ↓
FastAPI (returns task ID immediately)
    ↓
Redis (queues task)
    ↓
Celery Worker (processes in background)
    ↓
User checks status anytime
```

## Contributing

This is a learning project. Feel free to:
- Experiment with the code
- Try different image processing filters
- Test the blocking behavior
- Compare with Phase 2 once implemented

## License

MIT License - Free to use for learning purposes

## Author

Mohamed T Ali

## Acknowledgments

This project is designed to teach the difference between synchronous and asynchronous processing in web APIs, demonstrating why tools like Celery and Redis are essential for production applications.