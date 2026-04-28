# Answer Grader API Documentation

## Overview

The Answer Grader API provides intelligent evaluation of student handwritten answers with structured feedback, concept tagging, and progress tracking capabilities.

## Base URL
```
http://localhost:5000
```

## Authentication
No authentication required. Student IDs are passed as strings for tracking purposes.

## Content-Type
- JSON endpoints: `application/json`
- File upload: `multipart/form-data`

## Endpoints

### 1. Grade Extracted Text

**POST /grade**

Grades already extracted text without OCR processing.

#### Request Body
```json
{
  "extracted_text": "string (required)",
  "question": "string (required)",
  "subject": "string (optional, default: 'general')",
  "grade_level": "string (optional, default: 'Grade 11-12')",
  "expected_answer": "string (optional)",
  "student_id": "string (optional, default: 'anonymous')"
}
```

#### Response
```json
{
  "success": true,
  "verdict": "correct|partial|incorrect",
  "score": 85,
  "summary": "Excellent understanding of mathematical concepts.",
  "correct_points": ["Correct formula", "Proper steps"],
  "mistake_points": [
    {
      "mistake": "Calculation error",
      "reason": "Incorrect arithmetic in final step",
      "concept": "algebraic manipulation"
    }
  ],
  "missing_concepts": ["inductive hypothesis"],
  "improvements": ["Show all work", "Check calculations"],
  "model_answer": "Complete ideal answer in 3-5 sentences",
  "concept_tags": ["derivatives", "power rule"],
  "error": null
}
```

#### Example Request
```bash
curl -X POST http://localhost:5000/grade \
  -H "Content-Type: application/json" \
  -d '{
    "extracted_text": "The derivative of x² is 2x using the power rule",
    "question": "What is the derivative of x²?",
    "subject": "mathematics",
    "grade_level": "Grade 11-12",
    "student_id": "student_001"
  }'
```

#### Error Responses
- **400 Bad Request**: Missing required fields
```json
{
  "error": "extracted_text and question are required"
}
```

- **500 Internal Server Error**: Grading service error
```json
{
  "error": "Grading service temporarily unavailable"
}
```

---

### 2. OCR and Grade in One Step

**POST /ocr-and-grade**

Processes uploaded image through OCR then grades the extracted text.

#### Request (multipart/form-data)
```
image: file (required)
question: string (required)
subject: string (optional, default: 'general')
grade_level: string (optional, default: 'Grade 11-12')
expected_answer: string (optional)
student_id: string (optional, default: 'anonymous')
```

#### Response
```json
{
  "ocr": {
    "text": "Extracted and cleaned text",
    "raw_text": "Original OCR output",
    "quality": {
      "blur_score": 150.5,
      "brightness": 120.3,
      "resolution_ok": true,
      "quality": "good"
    }
  },
  "grading": {
    "success": true,
    "verdict": "correct",
    "score": 90,
    "summary": "Perfect answer with clear explanation",
    "correct_points": ["Correct formula", "Clear steps"],
    "mistake_points": [],
    "missing_concepts": [],
    "improvements": [],
    "model_answer": "Ideal answer text",
    "concept_tags": ["derivatives"],
    "error": null
  }
}
```

#### Example Request
```bash
curl -X POST http://localhost:5000/ocr-and-grade \
  -F "image=@student_answer.jpg" \
  -F "question=Solve x² + 5x + 6 = 0" \
  -F "subject=mathematics" \
  -F "student_id=student_001"
```

#### Error Responses
- **400 Bad Request**: No image provided or invalid file type
```json
{
  "error": "No image file provided"
}
```

- **500 Internal Server Error**: OCR or grading failed
```json
{
  "error": "OCR failed: Unable to process image"
}
```

---

### 3. Student Concept Gaps

**GET /student/{student_id}/gaps**

Retrieves concept gaps for a specific student.

#### Query Parameters
- `subject` (optional): Filter by subject

#### Response
```json
{
  "gaps": [
    {
      "concept": "mathematical induction",
      "subject": "mathematics",
      "miss_count": 3,
      "last_seen": "2024-01-15T10:30:00"
    },
    {
      "concept": "photosynthesis light reaction",
      "subject": "biology",
      "miss_count": 2,
      "last_seen": "2024-01-14T14:20:00"
    }
  ]
}
```

#### Example Requests
```bash
# All student gaps
curl http://localhost:5000/student/student_001/gaps

# Filtered by subject
curl http://localhost:5000/student/student_001/gaps?subject=mathematics
```

---

### 4. Student Submission History

**GET /student/{student_id}/history**

Retrieves submission history for a specific student.

#### Query Parameters
- `limit` (optional): Number of recent submissions (default: 20)

#### Response
```json
{
  "history": [
    {
      "id": 123,
      "subject": "mathematics",
      "question": "What is the derivative of x²?",
      "verdict": "correct",
      "score": 90,
      "created_at": "2024-01-15T10:30:00"
    },
    {
      "id": 122,
      "subject": "biology",
      "question": "Explain photosynthesis",
      "verdict": "partial",
      "score": 65,
      "created_at": "2024-01-14T14:20:00"
    }
  ]
}
```

#### Example Requests
```bash
# Default limit (20)
curl http://localhost:5000/student/student_001/history

# Custom limit
curl http://localhost:5000/student/student_001/history?limit=10
```

---

### 5. Class-wide Concept Gaps

**GET /class/gaps**

Retrieves concept gaps aggregated across all students.

#### Query Parameters
- `subject` (optional): Filter by subject

#### Response
```json
{
  "gaps": [
    {
      "concept": "mathematical induction",
      "subject": "mathematics",
      "total_misses": 15,
      "students_affected": 8
    },
    {
      "concept": "photosynthesis Calvin cycle",
      "subject": "biology",
      "total_misses": 12,
      "students_affected": 6
    }
  ]
}
```

#### Example Requests
```bash
# All subjects
curl http://localhost:5000/class/gaps

# Filtered by subject
curl http://localhost:5000/class/gaps?subject=mathematics
```

---

## Data Models

### Grading Result Structure

```json
{
  "success": boolean,
  "verdict": "correct|partial|incorrect",
  "score": 0-100,
  "summary": "string",
  "correct_points": ["string"],
  "mistake_points": [
    {
      "mistake": "string",
      "reason": "string", 
      "concept": "string"
    }
  ],
  "missing_concepts": ["string"],
  "improvements": ["string"],
  "model_answer": "string",
  "concept_tags": ["string"],
  "error": "string|null"
}
```

### OCR Quality Structure

```json
{
  "blur_score": 150.5,
  "brightness": 120.3,
  "resolution_ok": true,
  "quality": "good|poor"
}
```

### Concept Gap Structure

```json
{
  "concept": "string",
  "subject": "string",
  "miss_count": 0,
  "last_seen": "ISO 8601 datetime"
}
```

### Submission History Structure

```json
{
  "id": 123,
  "subject": "string",
  "question": "string",
  "verdict": "correct|partial|incorrect",
  "score": 0-100,
  "created_at": "ISO 8601 datetime"
}
```

## Verdict Scoring

| Verdict | Score Range | Description |
|---------|-------------|-------------|
| correct | 80-100 | Answer is mostly or completely correct |
| partial | 40-79 | Answer has some correct elements but significant gaps |
| incorrect | 0-39 | Answer is mostly or completely incorrect |

## Subject Support

Commonly supported subjects:
- `mathematics` - Algebra, calculus, geometry, statistics
- `biology` - Cellular biology, ecology, genetics
- `chemistry` - Organic, inorganic, physical chemistry
- `physics` - Mechanics, electricity, thermodynamics
- `history` - World history, specific periods
- `general` - Cross-disciplinary or unspecified

## Grade Levels

Supported grade levels:
- `Grade 9-10` - High school early years
- `Grade 11-12` - High school advanced (default)
- `University` - Undergraduate level
- `General` - Mixed or unspecified

## Error Handling

### Common Error Codes

| HTTP Status | Error Type | Description |
|------------|------------|-------------|
| 400 | Bad Request | Missing required fields or invalid data |
| 500 | Internal Error | Service unavailable or processing error |

### Error Response Format
```json
{
  "error": "Human-readable error message"
}
```

### Graceful Degradation

- **OCR Failures**: Returns error without crashing
- **Grading Failures**: Returns basic error response
- **Database Issues**: Continues operation, logs errors
- **API Timeouts**: Returns timeout error response

## Performance Considerations

### Response Times
- **Grading only**: 3-8 seconds
- **OCR + Grading**: 8-15 seconds
- **Database queries**: < 1 second

### Rate Limiting
No explicit rate limiting implemented. Consider implementing for production.

### File Size Limits
- Maximum image size: 16MB
- Supported formats: PNG, JPG, JPEG, TIFF, BMP

## Integration Examples

### JavaScript Frontend Integration

```javascript
async function gradeAnswer(extractedText, question, subject, studentId) {
  const response = await fetch('/grade', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      extracted_text: extractedText,
      question: question,
      subject: subject,
      student_id: studentId
    })
  });
  
  const result = await response.json();
  return result;
}

async function uploadAndGrade(imageFile, question, subject, studentId) {
  const formData = new FormData();
  formData.append('image', imageFile);
  formData.append('question', question);
  formData.append('subject', subject);
  formData.append('student_id', studentId);
  
  const response = await fetch('/ocr-and-grade', {
    method: 'POST',
    body: formData
  });
  
  const result = await response.json();
  return result;
}
```

### Python Client Integration

```python
import requests

def grade_answer(extracted_text, question, subject="general", student_id="anonymous"):
    url = "http://localhost:5000/grade"
    data = {
        "extracted_text": extracted_text,
        "question": question,
        "subject": subject,
        "student_id": student_id
    }
    
    response = requests.post(url, json=data)
    return response.json()

def upload_and_grade(image_path, question, subject="general", student_id="anonymous"):
    url = "http://localhost:5000/ocr-and-grade"
    
    with open(image_path, 'rb') as image_file:
        files = {'image': image_file}
        data = {
            'question': question,
            'subject': subject,
            'student_id': student_id
        }
        
        response = requests.post(url, files=files, data=data)
        return response.json()
```

## Database Schema

### Submissions Table
```sql
CREATE TABLE submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT NOT NULL,
    subject TEXT NOT NULL,
    grade_level TEXT NOT NULL,
    question TEXT NOT NULL,
    extracted_text TEXT NOT NULL,
    verdict TEXT NOT NULL,
    score INTEGER NOT NULL,
    summary TEXT,
    correct_points TEXT,      -- JSON array
    mistake_points TEXT,      -- JSON array
    missing_concepts TEXT,    -- JSON array
    concept_tags TEXT,        -- JSON array
    model_answer TEXT,
    created_at TEXT NOT NULL
);
```

### Concept Gaps Table
```sql
CREATE TABLE concept_gaps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT NOT NULL,
    subject TEXT NOT NULL,
    concept TEXT NOT NULL,
    miss_count INTEGER DEFAULT 1,
    last_seen TEXT NOT NULL,
    UNIQUE(student_id, subject, concept)
);
```

---

**This API documentation provides comprehensive information for integrating the Answer Grader system into educational applications and platforms.**
