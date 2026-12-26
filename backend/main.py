import cv2
import numpy as np

from fastapi import FastAPI, UploadFile, File, HTTPException
from src.features.computer_vision import analyze_advertisement

# =========================================================
# APPLICATION CONFIGURATION
# =========================================================

app = FastAPI(
    title="Creative Intelligence AI",
    description="AI-Powered Advertisement Analysis and Design Intelligence Platform",
    version="1.0.0",
)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/webp"}


# =========================================================
# IMAGE FORMAT VALIDATION
# =========================================================


def detect_image_format(contents: bytes):

    # JPEG / JPG
    if contents.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"

    # PNG
    if contents.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"

    # WEBP
    if (
        len(contents) >= 12
        and contents.startswith(b"RIFF")
        and contents[8:12] == b"WEBP"
    ):
        return "image/webp"

    return None


# =========================================================
# HOME ROUTE
# =========================================================


@app.get("/")
def home():

    return {
        "message": "Welcome to Creative Intelligence AI!",
        "status": "Backend is running successfully",
        "version": "1.0.0",
    }


# =========================================================
# HEALTH CHECK
# =========================================================


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": "Creative Intelligence AI",
        "message": "All systems operational",
    }


# =========================================================
# IMAGE UPLOAD AND ANALYSIS API
# =========================================================


@app.post("/upload-image")
async def upload_image(file: UploadFile = File(...)):

    # -----------------------------------------------------
    # 1. Read uploaded image
    # -----------------------------------------------------

    contents = await file.read()

    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded image is empty.")

    # -----------------------------------------------------
    # 2. File size validation
    # -----------------------------------------------------

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="Image file is too large. Maximum allowed file size is 10 MB.",
        )

    # -----------------------------------------------------
    # 3. Actual image format detection
    # -----------------------------------------------------

    detected_type = detect_image_format(contents)

    if detected_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400, detail="Only valid JPG, PNG and WEBP images are allowed."
        )

    # -----------------------------------------------------
    # 4. Image decoding
    # -----------------------------------------------------

    image_array = np.frombuffer(contents, dtype=np.uint8)

    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

    if image is None:
        raise HTTPException(status_code=400, detail="Invalid or corrupted image file.")

    # -----------------------------------------------------
    # 5. Image dimension validation
    # -----------------------------------------------------

    height, width = image.shape[:2]

    if width < 100 or height < 100:
        raise HTTPException(
            status_code=400,
            detail="Image is too small. Minimum allowed dimensions are 100 x 100 pixels.",
        )

    if width > 6000 or height > 6000:
        raise HTTPException(
            status_code=400,
            detail="Image is too large. Maximum allowed dimensions are 6000 x 6000 pixels.",
        )

    # -----------------------------------------------------
    # 6. Advertisement analysis
    # -----------------------------------------------------

    try:

        analysis_results = analyze_advertisement(image)

    except Exception as error:

        raise HTTPException(
            status_code=500, detail=f"Image analysis failed: {str(error)}"
        )

    # -----------------------------------------------------
    # 7. API response
    # -----------------------------------------------------

    return {
        "filename": file.filename,
        "content_type": detected_type,
        "file_size": len(contents),
        "image_width": width,
        "image_height": height,
        "validation": "Image is valid",
        "analysis": analysis_results,
        "message": "Image uploaded and analyzed successfully!",
    }


# =========================================================
# APPLICATION INITIALIZATION
# =========================================================

print("Creative Intelligence AI Backend Initialized!")
