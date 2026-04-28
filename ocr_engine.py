import cv2
import numpy as np
import base64
import uuid
import os
import re
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
VISION_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
TEXT_MODEL   = "llama-3.3-70b-versatile"
GROQ_URL     = "https://api.groq.com/openai/v1/chat/completions"

def preprocess_image(image_path: str) -> str:
    """
    Preprocessing pipeline. Returns path to preprocessed temp file.
    """
    # Read with OpenCV, convert to grayscale
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Could not read image: {image_path}")
    
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # If width < 1800px, upscale to 1800px wide with cv2.INTER_CUBIC (maintain aspect ratio)
    height, width = gray.shape
    if width < 1800:
        scale_factor = 1800 / width
        new_width = 1800
        new_height = int(height * scale_factor)
        gray = cv2.resize(gray, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
    
    # Denoise: cv2.fastNlMeansDenoising(h=10, templateWindowSize=7, searchWindowSize=21)
    denoised = cv2.fastNlMeansDenoising(gray, None, h=10, templateWindowSize=7, searchWindowSize=21)
    
    # Adaptive threshold: cv2.adaptiveThreshold with ADAPTIVE_THRESH_GAUSSIAN_C, THRESH_BINARY, blockSize=31, C=15
    thresh = cv2.adaptiveThreshold(denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 15)
    
    # Deskew using Hough lines — correct if median angle > 0.5 degrees, use BORDER_REPLICATE
    def deskew(image):
        lines = cv2.HoughLines(image, 1, np.pi/180, threshold=100)
        if lines is None:
            return image
        
        angles = []
        for rho, theta in lines[:, 0]:
            angle = theta * 180 / np.pi
            if angle > 45:
                angle = angle - 90
            elif angle < -45:
                angle = angle + 90
            angles.append(angle)
        
        if not angles:
            return image
        
        median_angle = np.median(angles)
        
        if abs(median_angle) > 0.5:
            (h, w) = image.shape[:2]
            center = (w // 2, h // 2)
            M = cv2.getRotationMatrix2D(center, median_angle, 1.0)
            rotated = cv2.warpAffine(image, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
            return rotated
        
        return image
    
    deskewed = deskew(thresh)
    
    # Save to /tmp/ocr_{uuid4()}.png, return that path
    temp_path = f"/tmp/ocr_{uuid.uuid4()}.png"
    cv2.imwrite(temp_path, deskewed)
    return temp_path

def assess_quality(image_path: str) -> dict:
    """
    Returns image quality assessment.
    """
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Could not read image: {image_path}")
    
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    height, width = gray.shape
    
    # blur_score: cv2.Laplacian variance — higher = sharper
    blur_score = cv2.Laplacian(gray, cv2.CV_64F).var()
    
    # brightness: mean pixel value
    brightness = np.mean(gray)
    
    # resolution_ok: width >= 800 and height >= 600
    resolution_ok = width >= 800 and height >= 600
    
    # quality: "good" | "poor" — good if blur>100, 60<brightness<200, resolution_ok
    if blur_score > 100 and 60 < brightness < 200 and resolution_ok:
        quality = "good"
    else:
        quality = "poor"
    
    return {
        "blur_score": float(blur_score),
        "brightness": float(brightness),
        "resolution_ok": bool(resolution_ok),
        "quality": quality
    }

def groq_vision_ocr(image_path: str, subject: str = "general") -> str:
    """
    Calls Groq Vision API with preprocessed image. Returns extracted text string.
    """
    # Encode image as base64
    with open(image_path, "rb") as image_file:
        encoded_image = base64.b64encode(image_file.read()).decode('utf-8')
    
    # POST to GROQ_URL with model VISION_MODEL
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    
    system_prompt = f"""You are transcribing a student's handwritten {subject} answer sheet.
Transcribe ALL handwritten text exactly as written.
Preserve line breaks, equations, and paragraph structure.
Do NOT interpret, summarize, or add markdown formatting.
Output only the raw transcribed text."""
    
    payload = {
        "model": VISION_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "Transcribe all handwritten text from this image."
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{encoded_image}"
                        }
                    }
                ]
            }
        ],
        "temperature": 0.1,
        "max_tokens": 2000
    }
    
    try:
        response = requests.post(GROQ_URL, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        extracted_text = result["choices"][0]["message"]["content"]
        
        # Strip any markdown headers (lines starting with ##, **, ---) from response before returning
        lines = extracted_text.split('\n')
        cleaned_lines = []
        for line in lines:
            stripped = line.strip()
            if not (stripped.startswith('##') or stripped.startswith('**') or stripped.startswith('---')):
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
        
    except Exception as e:
        raise RuntimeError(f"Groq Vision API error: {str(e)}")

def correct_ocr_text(raw_text: str, subject: str = "general") -> str:
    """
    Calls Groq text LLM to clean up OCR errors.
    """
    # Only call this if len(raw_text.strip()) > 20 — skip for empty/near-empty results
    if len(raw_text.strip()) <= 20:
        return raw_text
    
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    
    system_prompt = f"""You are correcting OCR output from a student's handwritten {subject} answer.
Fix ONLY these things:
- Character recognition errors: l↔1, O↔0, rn↔m, cl↔d
- Missing spaces after punctuation
- Obvious word breaks from line wrapping
Preserve ALL mathematical symbols, equations, and scientific notation exactly.
Preserve the original line and paragraph structure.
Do NOT add content, remove content, or rephrase anything.
Return ONLY the corrected text. No explanation, no preamble."""
    
    payload = {
        "model": TEXT_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": raw_text
            }
        ],
        "temperature": 0.2,
        "max_tokens": 1500
    }
    
    try:
        response = requests.post(GROQ_URL, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        corrected_text = result["choices"][0]["message"]["content"]
        
        return corrected_text.strip()
        
    except Exception as e:
        # On API error: return raw_text unchanged (don't crash the pipeline)
        return raw_text

def run_ocr(image_path: str, subject: str = "general") -> dict:
    """
    Full OCR pipeline. Returns dict with keys:
    - success: bool
    - text: str           (final cleaned text)
    - raw_text: str       (direct from vision model)
    - quality: dict       (from assess_quality)
    - error: str | None   (error message if success=False)
    """
    try:
        # Call assess_quality(image_path) on original image
        quality = assess_quality(image_path)
        
        # Call preprocess_image(image_path) → get preprocessed path
        preprocessed_path = preprocess_image(image_path)
        
        # Call groq_vision_ocr(preprocessed_path, subject) → raw_text
        raw_text = groq_vision_ocr(preprocessed_path, subject)
        
        # Call correct_ocr_text(raw_text, subject) → cleaned text
        cleaned_text = correct_ocr_text(raw_text, subject)
        
        # Clean up temp preprocessed file
        if os.path.exists(preprocessed_path):
            os.remove(preprocessed_path)
        
        # Return dict above
        return {
            "success": True,
            "text": cleaned_text,
            "raw_text": raw_text,
            "quality": quality,
            "error": None
        }
        
    except Exception as e:
        # Wrap everything in try/except — on any error return {"success": False, "text": "", "raw_text": "", "quality": {}, "error": str(e)}
        return {
            "success": False,
            "text": "",
            "raw_text": "",
            "quality": {},
            "error": str(e)
        }
