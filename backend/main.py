import logging
from typing import Any

import cv2
import numpy as np

from fastapi import FastAPI, UploadFile, File, HTTPException
from src.features.computer_vision import analyze_advertisement

# ---------------------------------------------------------
# LOGGING
# ---------------------------------------------------------

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger("creative-intelligence-ai")


# ---------------------------------------------------------
# FASTAPI APPLICATION
# ---------------------------------------------------------

app = FastAPI(
    title="Creative Intelligence AI",
    description="AI-Powered Advertisement Analysis and Design Intelligence Platform",
    version="1.0.0",
)


# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

MIN_IMAGE_DIMENSION = 100
MAX_IMAGE_DIMENSION = 6000

ALLOWED_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
}


# ---------------------------------------------------------
# NUMPY TO JSON CONVERTER
# ---------------------------------------------------------


def make_json_safe(value: Any) -> Any:

    if isinstance(value, dict):
        return {str(key): make_json_safe(val) for key, val in value.items()}

    if isinstance(value, (list, tuple)):
        return [make_json_safe(item) for item in value]

    if isinstance(value, np.ndarray):
        return make_json_safe(value.tolist())

    if isinstance(value, np.generic):
        return make_json_safe(value.item())

    if isinstance(value, float):
        if not np.isfinite(value):
            return None
        return float(value)

    if isinstance(value, int):
        return int(value)

    if isinstance(value, (str, bool)) or value is None:
        return value

    return str(value)


# ---------------------------------------------------------
# HOME ROUTE
# ---------------------------------------------------------


@app.get("/")
def home():

    return {
        "application": "Creative Intelligence AI",
        "status": "running",
        "version": "1.0.0",
        "message": "Welcome to Creative Intelligence AI",
    }


# ---------------------------------------------------------
# HEALTH CHECK
# ---------------------------------------------------------


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": "Creative Intelligence AI",
        "message": "Backend is operational.",
    }


# ---------------------------------------------------------
# IMAGE ANALYSIS ENDPOINT
# ---------------------------------------------------------


@app.post("/upload-image")
async def upload_image(file: UploadFile = File(...)):

    logger.info("Image upload request received.")

    try:

        # 1. Validate content type

        if file.content_type not in ALLOWED_TYPES:

            raise HTTPException(
                status_code=400, detail="Only JPG, PNG and WEBP images are allowed."
            )

        # 2. Read uploaded image

        contents = await file.read()

        if not contents:

            raise HTTPException(status_code=400, detail="Uploaded image is empty.")

        # 3. Validate file size

        if len(contents) > MAX_FILE_SIZE:

            raise HTTPException(
                status_code=400,
                detail="Image file is too large. Maximum allowed file size is 10 MB.",
            )

        # 4. Decode image using OpenCV

        image_array = np.frombuffer(contents, dtype=np.uint8)

        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

        if image is None:

            raise HTTPException(
                status_code=400, detail="Invalid or corrupted image file."
            )

        # 5. Validate image dimensions

        height, width = image.shape[:2]

        if width < MIN_IMAGE_DIMENSION or height < MIN_IMAGE_DIMENSION:

            raise HTTPException(
                status_code=400,
                detail="Image is too small. Minimum allowed dimensions are 100 x 100 pixels.",
            )

        if width > MAX_IMAGE_DIMENSION or height > MAX_IMAGE_DIMENSION:

            raise HTTPException(
                status_code=400,
                detail="Image is too large. Maximum allowed dimensions are 6000 x 6000 pixels.",
            )

        logger.info(
            "Image validated: %s | Dimensions: %s x %s", file.filename, width, height
        )

        # 6. Run actual advertisement analysis

        logger.info("Starting advertisement analysis...")

        analysis_results = analyze_advertisement(image)

        if analysis_results is None:

            raise RuntimeError("analyze_advertisement returned an empty result.")

        if not isinstance(analysis_results, dict):

            raise RuntimeError(
                "Analysis function must return a dictionary. "
                f"Received: {type(analysis_results).__name__}"
            )

        # 7. Convert NumPy values into JSON-compatible values

        analysis_results = make_json_safe(analysis_results)
        logger.info(
            "OCR RESPONSE DEBUG | Text: %r | Confidence: %r | CTA: %r",
            analysis_results.get("OCR Extracted Text"),
            analysis_results.get("OCR Confidence"),
            analysis_results.get("CTA Text"),
        )

        logger.info("Advertisement analysis completed successfully.")

        # 8. Return response to frontend

        return {
            "success": True,
            "filename": file.filename,
            "content_type": file.content_type,
            "file_size": len(contents),
            "image_width": width,
            "image_height": height,
            "validation": "Image is valid",
            "analysis": analysis_results,
            "message": "Image uploaded and analyzed successfully!",
        }

    except HTTPException:
        raise

    except Exception as error:

        logger.exception("Advertisement analysis failed.")

        raise HTTPException(
            status_code=500, detail=f"Image analysis failed: {str(error)}"
        )

    finally:

        await file.close()


# ---------------------------------------------------------
# STARTUP MESSAGE
# ---------------------------------------------------------


@app.on_event("startup")
async def startup_event():

    logger.info("Creative Intelligence AI Backend Initialized Successfully.")
