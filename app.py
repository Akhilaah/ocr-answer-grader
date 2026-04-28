from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from werkzeug.utils import secure_filename
import os
import cv2
import numpy as np
from PIL import Image
from ocr_engine import run_ocr
from answer_grader import grade_answer
from concept_store import init_db, save_submission, get_student_gaps, get_student_history, get_class_gaps
import re
import json
from datetime import datetime
import uuid

app = Flask(__name__)
app.config['SECRET_KEY'] = 'handwriting_ocr_secret_key'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create uploads directory
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize database
init_db()

# OCR engine is imported from ocr_engine module

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'tiff', 'bmp'}

# Sample expected answers for demonstration
EXPECTED_ANSWERS = {
    "math": {
        "question1": "42",
        "question2": "3.14159",
        "question3": "25"
    },
    "science": {
        "question1": "Photosynthesis is the process by which plants convert sunlight into energy",
        "question2": "Water consists of two hydrogen atoms and one oxygen atom",
        "question3": "Gravity is the force that attracts objects toward each other"
    }
}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

class ImagePreprocessor:
    """Image preprocessing for OCR"""
    
    def __init__(self):
        self.confidence_threshold = 0.5
    
    def preprocess(self, image_path):
        """Preprocess image for better OCR results"""
        try:
            # Read image
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError(f"Could not read image: {image_path}")
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Upscale if needed
            height, width = gray.shape
            if width < 1800:
                scale_factor = 1800 / width
                new_width = 1800
                new_height = int(height * scale_factor)
                gray = cv2.resize(gray, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
            
            # Denoise
            denoised = cv2.fastNlMeansDenoising(gray, None, h=10, templateWindowSize=7, searchWindowSize=21)
            
            # Apply CLAHE for contrast enhancement
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            enhanced = clahe.apply(denoised)
            
            # Adaptive threshold
            thresh = cv2.adaptiveThreshold(enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 15)
            
            # Deskew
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
            
            return deskewed
            
        except Exception as e:
            print(f"Preprocessing error: {e}")
            return cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

class SimpleOCR:
    """Simple OCR interface using the new OCR engine"""
    
    def __init__(self):
        self.preprocessor = ImagePreprocessor()
    
    def extract_text(self, image_path, subject="general"):
        """Extract text using OCR engine"""
        try:
            # Preprocess image
            processed_img = self.preprocessor.preprocess(image_path)
            
            # Save processed image temporarily
            processed_path = image_path.replace('.', '_processed.')
            cv2.imwrite(processed_path, processed_img)
            
            # Extract text using OCR engine
            result = run_ocr(processed_path, subject=subject)
            if result["success"]:
                extracted_text = result["text"]
            else:
                extracted_text = ""
                # handle error: result["error"]
            
            # Clean up temporary file
            if os.path.exists(processed_path):
                os.remove(processed_path)
            
            return {
                'text': extracted_text,
                'quality': result.get('quality', {}),
                'success': result.get('success', False),
                'error': result.get('error')
            }
            
        except Exception as e:
            return {'error': str(e)}

class AnswerValidator:
    """Validate extracted answers against expected answers"""
    
    def __init__(self):
        pass
    
    def validate_answer(self, extracted_text, expected_answer, question_type="text"):
        """Validate answer and provide feedback"""
        if not extracted_text.strip():
            return {
                'is_correct': False,
                'confidence': 0,
                'feedback': "No text could be extracted from image",
                'improvements': ["Ensure the image is clear and well-lit", "Write text more clearly", "Check image focus"]
            }
        
        if question_type == "math":
            return self._validate_math_answer(extracted_text, expected_answer)
        else:
            return self._validate_text_answer(extracted_text, expected_answer)
    
    def _validate_math_answer(self, extracted_text, expected_answer):
        """Validate mathematical answers"""
        # Extract numbers from text
        numbers = re.findall(r'\d+\.?\d*', extracted_text)
        
        if not numbers:
            return {
                'is_correct': False,
                'confidence': 0,
                'feedback': "No numbers found in the extracted text",
                'improvements': ["Write numbers clearly", "Ensure proper lighting for number recognition"]
            }
        
        # Check if any number matches expected answer
        for num in numbers:
            if num.replace('.', '') == expected_answer.replace('.', ''):
                return {
                    'is_correct': True,
                    'confidence': 0.9,
                    'feedback': f"Correct! Found number: {num}",
                    'improvements': []
                }
        
        return {
            'is_correct': False,
            'confidence': 0.3,
            'feedback': f"Numbers found: {numbers}, but expected: {expected_answer}",
            'improvements': ["Check number formation", "Ensure numbers are clearly written"]
        }
    
    def _validate_text_answer(self, extracted_text, expected_answer):
        """Validate text-based answers"""
        # Simple keyword matching for demonstration
        extracted_lower = extracted_text.lower()
        expected_lower = expected_answer.lower()
        
        # Check for key words
        expected_words = expected_lower.split()
        found_words = [word for word in expected_words if word in extracted_lower]
        
        if len(found_words) >= len(expected_words) * 0.7:  # 70% word match
            return {
                'is_correct': True,
                'confidence': len(found_words) / len(expected_words),
                'feedback': f"Good! Found {len(found_words)}/{len(expected_words)} key words",
                'improvements': []
            }
        
        return {
            'is_correct': False,
            'confidence': len(found_words) / len(expected_words) if expected_words else 0,
            'feedback': f"Only found {len(found_words)}/{len(expected_words)} key words",
            'improvements': ["Write more clearly", "Use proper spacing", "Check spelling"]
        }

# Initialize components
ocr_engine = SimpleOCR()
validator = AnswerValidator()

@app.route('/')
def index():
    """Main page"""
    return render_template('simple_index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and OCR processing"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    subject = request.form.get('subject', 'general')
    question = request.form.get('question', 'question1')
    
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            # Extract text using OCR engine
            result = ocr_engine.extract_text(filepath, subject)
            
            if 'error' in result:
                return jsonify({'error': result['error']}), 500
            
            extracted_text = result['text']
            
            # Validate answer if expected answer exists
            validation_result = None
            if subject in EXPECTED_ANSWERS and question in EXPECTED_ANSWERS[subject]:
                expected_answer = EXPECTED_ANSWERS[subject][question]
                validation_result = validator.validate_answer(extracted_text, expected_answer, 
                    "math" if subject == "math" else "text")
            
            # Clean up uploaded file
            if os.path.exists(filepath):
                os.remove(filepath)
            
            return jsonify({
                'success': True,
                'extracted_text': extracted_text,
                'validation': validation_result,
                'image_quality': result.get('quality', {}),
                'subject': subject,
                'question': question
            })
            
        except Exception as e:
            # Clean up on error
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({'error': str(e)}), 500
    
    return jsonify({'error': 'File type not allowed'}), 400

@app.route('/grade', methods=["POST"])
def grade():
    """Grade extracted text answer"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        extracted_text = data.get('extracted_text', '')
        question = data.get('question', '')
        subject = data.get('subject', 'general')
        grade_level = data.get('grade_level', 'Grade 11-12')
        expected_answer = data.get('expected_answer', '')
        student_id = data.get('student_id', 'anonymous')
        
        # Validate required fields
        if not extracted_text or not question:
            return jsonify({'error': 'extracted_text and question are required'}), 400
        
        # Call grading function
        result = grade_answer(extracted_text, question, subject, grade_level, expected_answer)
        
        # Save submission if not anonymous
        if student_id != 'anonymous' and result.get('success'):
            try:
                save_submission(student_id, subject, grade_level, question, extracted_text, result)
            except Exception as e:
                print(f"Failed to save submission: {e}")
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/ocr-and-grade', methods=["POST"])
def ocr_and_grade():
    """OCR image and grade answer in one step"""
    try:
        # Get form data
        question = request.form.get('question', '')
        subject = request.form.get('subject', 'general')
        grade_level = request.form.get('grade_level', 'Grade 11-12')
        expected_answer = request.form.get('expected_answer', '')
        student_id = request.form.get('student_id', 'anonymous')
        
        # Get uploaded image
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        if file and allowed_file(file.filename):
            # Generate unique filename
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4().hex()}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            
            try:
                # Extract text using OCR engine
                ocr_result = run_ocr(filepath, subject)
                
                if not ocr_result.get('success'):
                    return jsonify({'error': f"OCR failed: {ocr_result.get('error')}"}), 500
                
                extracted_text = ocr_result['text']
                
                # Grade the extracted answer
                grading_result = grade_answer(extracted_text, question, subject, grade_level, expected_answer)
                
                # Save submission if not anonymous
                if student_id != 'anonymous' and grading_result.get('success'):
                    try:
                        save_submission(student_id, subject, grade_level, question, extracted_text, grading_result)
                    except Exception as e:
                        print(f"Failed to save submission: {e}")
                
                # Clean up uploaded image
                if os.path.exists(filepath):
                    os.remove(filepath)
                
                return jsonify({
                    'ocr': {
                        'text': extracted_text,
                        'raw_text': ocr_result.get('raw_text', ''),
                        'quality': ocr_result.get('quality', {})
                    },
                    'grading': grading_result
                })
                
            except Exception as e:
                # Clean up on error
                if os.path.exists(filepath):
                    os.remove(filepath)
                return jsonify({'error': str(e)}), 500
        
        return jsonify({'error': 'File type not allowed'}), 400
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/student/<student_id>/gaps')
def student_gaps(student_id):
    """Return student concept gaps as JSON"""
    try:
        subject = request.args.get('subject')
        gaps = get_student_gaps(student_id, subject)
        return jsonify({'gaps': gaps})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/student/<student_id>/history')
def student_history(student_id):
    """Return student submission history as JSON"""
    try:
        limit = request.args.get('limit', 20)
        try:
            limit = int(limit)
        except ValueError:
            limit = 20
        
        history = get_student_history(student_id, limit)
        return jsonify({'history': history})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/class/gaps')
def class_gaps():
    """Return class-wide concept gaps as JSON"""
    try:
        subject = request.args.get('subject')
        gaps = get_class_gaps(subject)
        return jsonify({'gaps': gaps})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'ocr-web-app',
        'version': '1.0.0'
    })

if __name__ == '__main__':
    print("Starting OCR Web Application")
    print("Using Groq Vision + LLM Correction")
    print("Target accuracy: 85-90%")
    app.run(debug=True, host='0.0.0.0', port=5000)
