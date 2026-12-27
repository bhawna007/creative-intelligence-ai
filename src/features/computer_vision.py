import re
from venv import logger
import cv2
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
import pytesseract
import os
import shutil

tesseract_path = shutil.which("tesseract")

if tesseract_path:
    pytesseract.pytesseract.tesseract_cmd = tesseract_path
else:
    pytesseract.pytesseract.tesseract_cmd = (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )
"""
Computer Vision Module
----------------------
Analyzes advertisement images using:
1. Visual design scoring
2. Colour diversity analysis
3. Saliency detection
4. Combined design intelligence metrics
"""


def detect_cta(image):
    """
    Detect CTA phrases using OCR and calculate OCR confidence.
    """

    cta_keywords = [
        "buy now",
        "shop now",
        "order now",
        "learn more",
        "sign up",
        "subscribe",
        "download",
        "get started",
        "book now",
        "contact us",
        "register now",
        "apply now",
        "try now",
        "know more",
        "discover more",
        "visit us",
        "call now",
        "get offer",
        "claim offer",
        "limited offer",
    ]

    try:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)

        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

        enhanced = clahe.apply(gray)

        _, otsu = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        adaptive = cv2.adaptiveThreshold(
            enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 11
        )

        ocr_candidates = []

        for processed_image in [gray, enhanced, otsu, adaptive]:

            for psm in [6, 11, 12]:

                data = pytesseract.image_to_data(
                    processed_image,
                    lang="eng",
                    config=f"--oem 3 --psm {psm}",
                    output_type=pytesseract.Output.DICT,
                )

                words = []
                confidences = []

                for word, confidence in zip(data["text"], data["conf"]):
                    word = word.strip()

                    try:
                        confidence = float(confidence)
                    except (ValueError, TypeError):
                        continue

                    if word and confidence > 0:
                        words.append(word)
                        confidences.append(confidence)

                extracted = " ".join(words).strip()

                if extracted:
                    avg_confidence = sum(confidences) / len(confidences)

                    ocr_candidates.append((extracted, avg_confidence))

        if ocr_candidates:
            extracted_text, ocr_confidence = max(
                ocr_candidates,
                key=lambda item: (
                    item[1] * 0.7
                    + min(len(item[0]), 300) * 0.1
                    + len(item[0].split()) * 2
                ),
            )
        else:
            extracted_text = ""
            ocr_confidence = 0.0

        print("DEBUG OCR EXTRACTED:", repr(extracted_text))
        print("DEBUG OCR CANDIDATES:", ocr_candidates)
        all_ocr_text = " ".join(candidate[0] for candidate in ocr_candidates)

        normalized_text = re.sub(r"\s+", " ", all_ocr_text.lower()).strip()

        detected_ctas = [
            keyword
            for keyword in cta_keywords
            if re.search(r"\b" + re.escape(keyword) + r"\b", normalized_text)
        ]

        return {
            "CTA Detected": bool(detected_ctas),
            "CTA Text": detected_ctas,
            "CTA Count": len(detected_ctas),
            "OCR Extracted Text": extracted_text,
            "OCR Confidence": round(ocr_confidence, 2),
        }

    except Exception as error:
        return {
            "CTA Detected": False,
            "CTA Text": [],
            "CTA Count": 0,
            "OCR Extracted Text": "",
            "OCR Confidence": 0.0,
            "CTA Error": str(error),
        }


def calculate_design_score(image):
    """Calculate heuristic brightness, contrast and resolution scores."""

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    height, width = image.shape[:2]

    brightness = np.mean(gray)
    contrast = np.std(gray)
    resolution = width * height

    brightness_score = max(0, 100 - abs(brightness - 140) * 0.7)

    contrast_score = min(100, contrast * 1.5)

    resolution_score = min(100, (resolution / (1080 * 1920)) * 100)

    final_score = (
        brightness_score * 0.35 + contrast_score * 0.35 + resolution_score * 0.30
    )

    return {
        "Brightness Score": float(round(brightness_score, 2)),
        "Contrast Score": float(round(contrast_score, 2)),
        "Resolution Score": float(round(resolution_score, 2)),
        "Design Score": float(round(final_score, 2)),
    }


def calculate_color_diversity(image):
    """Calculate normalized Shannon colour diversity."""

    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    resized = cv2.resize(rgb, (150, 150))

    pixels = resized.reshape(-1, 3)

    kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)

    labels = kmeans.fit_predict(pixels)

    counts = np.bincount(labels)
    percentages = counts / len(labels) * 100
    probabilities = percentages / 100

    entropy = -np.sum(probabilities * np.log2(probabilities + 1e-10))

    diversity_score = (entropy / np.log2(5)) * 100

    return round(diversity_score, 2)


def calculate_saliency(image):
    """Calculate image-based computational saliency statistics."""

    detector = cv2.saliency.StaticSaliencySpectralResidual_create()

    success, saliency_map = detector.computeSaliency(image)

    if not success:
        raise RuntimeError("Saliency detection failed.")

    return {
        "Average Saliency Score": round(float(np.mean(saliency_map) * 100), 2),
        "Maximum Saliency": round(float(np.max(saliency_map) * 100), 2),
        "Minimum Saliency": round(float(np.min(saliency_map) * 100), 2),
    }


def analyze_advertisement(image):
    """Generate a consolidated advertisement analysis report."""

    if image is None:
        raise ValueError("Invalid image. Please provide a valid advertisement image.")

    logger.info("ANALYSIS STAGE 1: Starting design score calculation")

    results = calculate_design_score(image)

    logger.info("ANALYSIS STAGE 1: Design score completed")

    logger.info("ANALYSIS STAGE 2: Starting colour diversity")

    diversity = calculate_color_diversity(image)
    results["Colour Diversity Score"] = float(diversity)

    updated_score = (
        results["Brightness Score"] * 0.25
        + results["Contrast Score"] * 0.25
        + results["Resolution Score"] * 0.25
        + diversity * 0.25
    )

    results["Updated Design Score"] = float(round(float(updated_score), 2))

    logger.info("ANALYSIS STAGE 2: Colour diversity completed")

    logger.info("ANALYSIS STAGE 3: Starting saliency detection")

    saliency_results = calculate_saliency(image)
    results.update(saliency_results)

    logger.info("ANALYSIS STAGE 3: Saliency detection completed")

    logger.info("ANALYSIS STAGE 4: Starting CTA OCR detection")

    cta_results = detect_cta(image)
    results.update(cta_results)

    logger.info("ANALYSIS STAGE 4: CTA OCR detection completed")

    logger.info("ALL ANALYSIS STAGES COMPLETED SUCCESSFULLY")

    return results


def analyze_multiple_ads(images):
    """
    Performs batch analysis of multiple advertisement images.

    Args:
        images (dict): Dictionary containing category names
                       and corresponding OpenCV images.

    Returns:
        pd.DataFrame: Structured analysis report containing
                      design scores, colour diversity,
                      and saliency metrics for each image.

    Raises:
        ValueError: If no images are provided or an image is invalid.
    """

    # Step 1: Validate input
    if not isinstance(images, dict):
        raise TypeError("Input must be a dictionary of advertisement images.")

    if not images:
        raise ValueError("No advertisement images provided.")

    # Step 2: Initialize results list
    results = []

    # Step 3: Analyze each advertisement
    for category, image in images.items():

        # Validate individual image
        if image is None:
            raise ValueError(f"Invalid image in category: {category}")

        # Perform computer vision analysis
        analysis = analyze_advertisement(image)

        # Add advertisement category
        analysis["Category"] = category

        # Store analysis results
        results.append(analysis)

    # Step 4: Convert results into DataFrame
    report = pd.DataFrame(results)

    # Step 5: Return final report
    return report
