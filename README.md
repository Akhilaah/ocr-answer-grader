# OCR Engine for Ed-Tech Platform

## What it does
Extracts handwritten text from student answer sheet photos using Groq Vision AI.

## How it works

1. **Image quality is assessed** (blur, brightness, resolution)
2. **Image is preprocessed** (upscale, denoise, deskew, threshold)
3. **Groq Vision** (meta-llama/llama-4-scout-17b-16e-instruct) transcribes text
4. **Groq LLM** (llama-3.3-70b-versatile) corrects OCR errors

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Add your GROQ_API_KEY to .env
```

## Usage

```python
from ocr_engine import run_ocr

result = run_ocr("student_answer.jpg", subject="mathematics")
print(result["text"])   # cleaned extracted text
print(result["quality"])  # image quality info
```

## Accuracy
~85-90% on good quality images. For best results: good lighting, flat surface, no shadows, image width at least 800px.

## Subjects supported
Pass any string - subject is used to tune transcription prompt. Common values:
- "mathematics"
- "physics" 
- "chemistry"
- "biology"
- "history"
- "general"

## Project structure

```
OCR/
├── ocr_engine.py        # Main OCR pipeline (only file you need)
├── app.py               # Flask web app
├── requirements.txt     # Dependencies
├── .env                 # API keys (not committed to git)
├── templates/           # HTML templates
├── test_images/         # Sample test images
└── uploads/             # Student uploads
```

## What NOT to do

- Do not install or import easyocr anywhere
- Do not create any new test scripts
- Do not create any new documentation files beyond README.md
- Do not add paddleocr, tesseract, or any other OCR engine
- Do not use virtual environments - install into current environment
- Do not create a microservice - keep everything in ocr_engine.py
