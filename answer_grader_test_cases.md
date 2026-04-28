# Answer Grader Test Cases & Documentation

## Overview

The Answer Grader system provides intelligent evaluation of student handwritten answers using Groq LLM with structured feedback, concept tagging, and progress tracking.

## Test Cases

### Test Case 1: Mathematics - Correct Answer

**Input:**
```json
{
  "extracted_text": "To prove by mathematical induction: Base case n=1: 1³ = 1 = (1×2/2)² = 1. Inductive step: Assume true for n=k, then sum to k+1 = (k(k+1)/2)² + (k+1)³ = ((k+1)(k+2)/2)²",
  "question": "Prove by mathematical induction that 1³ + 2³ + ... + n³ = (n(n+1)/2)²",
  "subject": "mathematics",
  "grade_level": "Grade 11-12"
}
```

**Expected Output Structure:**
```json
{
  "success": true,
  "verdict": "correct",
  "score": 85-95,
  "summary": "Excellent understanding of mathematical induction with clear base case and inductive step.",
  "correct_points": [
    "Correct base case n=1",
    "Proper inductive hypothesis",
    "Correct algebraic manipulation",
    "Complete proof structure"
  ],
  "mistake_points": [],
  "missing_concepts": [],
  "improvements": [
    "Show more detailed steps",
    "Explain reasoning clearly"
  ],
  "model_answer": "For n=1: 1³ = 1 = (1×2/2)². Assume true for n=k. Then sum to k+1 = (k(k+1)/2)² + (k+1)³ = ((k+1)(k+2)/2)².",
  "concept_tags": ["mathematical induction", "base case", "inductive step", "algebraic manipulation"],
  "error": null
}
```

### Test Case 2: Mathematics - Partial Answer

**Input:**
```json
{
  "extracted_text": "For n=1: 1³ = 1. So base case works. Then assume it's true and add (k+1)³",
  "question": "Prove by mathematical induction that 1³ + 2³ + ... + n³ = (n(n+1)/2)²",
  "subject": "mathematics",
  "grade_level": "Grade 11-12"
}
```

**Expected Output Structure:**
```json
{
  "success": true,
  "verdict": "partial",
  "score": 45-65,
  "summary": "Good start with base case but inductive step is incomplete and lacks mathematical rigor.",
  "correct_points": [
    "Correct base case evaluation",
    "Identified need for inductive step"
  ],
  "mistake_points": [
    {
      "mistake": "Inductive step incomplete",
      "reason": "Missing algebraic proof of inductive step",
      "concept": "mathematical induction inductive step"
    }
  ],
  "missing_concepts": ["algebraic manipulation", "inductive hypothesis"],
  "improvements": [
    "Complete the inductive step",
    "Show algebraic calculations",
    "State inductive hypothesis clearly"
  ],
  "model_answer": "For n=1: 1³ = 1 = (1×2/2)². Assume true for n=k. Then sum to k+1 = (k(k+1)/2)² + (k+1)³ = ((k+1)(k+2)/2)².",
  "concept_tags": ["mathematical induction", "base case", "inductive step"],
  "error": null
}
```

### Test Case 3: Science - Correct Answer

**Input:**
```json
{
  "extracted_text": "Photosynthesis occurs in chloroplasts where light energy is converted to chemical energy. The light-dependent reactions capture photons and produce ATP and NADPH. The Calvin cycle uses these to fix CO2 into glucose.",
  "question": "Explain the process of photosynthesis including light-dependent and light-independent reactions",
  "subject": "biology",
  "grade_level": "Grade 11-12"
}
```

**Expected Output Structure:**
```json
{
  "success": true,
  "verdict": "correct",
  "score": 85-95,
  "summary": "Comprehensive understanding of photosynthesis with both reaction phases clearly explained.",
  "correct_points": [
    "Correct location (chloroplasts)",
    "Light-dependent reactions described",
    "Calvin cycle explained",
    "Energy conversion mentioned"
  ],
  "mistake_points": [],
  "missing_concepts": [],
  "improvements": [
    "Mention specific pigments",
    "Include electron transport chain"
  ],
  "model_answer": "Photosynthesis occurs in chloroplasts. Light-dependent reactions in thylakoids capture light energy to produce ATP and NADPH. The Calvin cycle in stroma uses these to fix CO2 into glucose.",
  "concept_tags": ["photosynthesis", "chloroplasts", "light-dependent reactions", "Calvin cycle", "ATP", "NADPH"],
  "error": null
}
```

### Test Case 4: Science - Partial Answer

**Input:**
```json
{
  "extracted_text": "Plants use sunlight to make food. They take in CO2 and release oxygen. This happens in leaves.",
  "question": "Explain the process of photosynthesis including light-dependent and light-independent reactions",
  "subject": "biology",
  "grade_level": "Grade 11-12"
}
```

**Expected Output Structure:**
```json
{
  "success": true,
  "verdict": "partial",
  "score": 40-60,
  "summary": "Basic understanding of photosynthesis but lacks scientific detail and specific reaction phases.",
  "correct_points": [
    "Correct use of sunlight",
    "CO2 and oxygen exchange mentioned",
    "Correct location (leaves)"
  ],
  "mistake_points": [
    {
      "mistake": "Lacks scientific terminology",
      "reason": "Missing key terms like chloroplasts, ATP, NADPH",
      "concept": "photosynthesis terminology"
    }
  ],
  "missing_concepts": ["light-dependent reactions", "Calvin cycle", "chloroplasts", "ATP", "NADPH"],
  "improvements": [
    "Use scientific terminology",
    "Explain both reaction phases",
    "Include energy molecules"
  ],
  "model_answer": "Photosynthesis occurs in chloroplasts. Light-dependent reactions in thylakoids capture light energy to produce ATP and NADPH. The Calvin cycle in stroma uses these to fix CO2 into glucose.",
  "concept_tags": ["photosynthesis", "CO2", "oxygen"],
  "error": null
}
```

### Test Case 5: Empty Answer

**Input:**
```json
{
  "extracted_text": "",
  "question": "What is the derivative of x²?",
  "subject": "mathematics",
  "grade_level": "Grade 11-12"
}
```

**Expected Output Structure:**
```json
{
  "success": false,
  "verdict": "incorrect",
  "score": 0,
  "summary": "No answer detected in the uploaded image.",
  "correct_points": [],
  "mistake_points": [],
  "missing_concepts": [],
  "improvements": ["Write your answer clearly and ensure the photo captures all text."],
  "model_answer": "",
  "concept_tags": [],
  "error": "empty_answer"
}
```

### Test Case 6: OCR Text with Minor Errors

**Input:**
```json
{
  "extracted_text": "The derlvatlve of x² ls 2x. Thls comes from the power ru1e.",
  "question": "What is the derivative of x²?",
  "subject": "mathematics",
  "grade_level": "Grade 11-12"
}
```

**Expected Output Structure:**
```json
{
  "success": true,
  "verdict": "correct",
  "score": 80-90,
  "summary": "Correct answer despite minor OCR text recognition errors.",
  "correct_points": [
    "Correct derivative (2x)",
    "Mentioned power rule"
  ],
  "mistake_points": [],
  "missing_concepts": [],
  "improvements": [
    "Ensure clear handwriting"
  ],
  "model_answer": "The derivative of x² is 2x, using the power rule: d/dx(x^n) = nx^(n-1).",
  "concept_tags": ["derivatives", "power rule"],
  "error": null
}
```

## API Endpoint Tests

### POST /grade Tests

#### Test 1: Valid Request
```bash
curl -X POST http://localhost:5000/grade \
  -H "Content-Type: application/json" \
  -d '{
    "extracted_text": "The derivative of x² is 2x",
    "question": "What is the derivative of x²?",
    "subject": "mathematics",
    "grade_level": "Grade 11-12",
    "student_id": "student_001"
  }'
```

**Expected:** 200 OK with grading result

#### Test 2: Missing Required Fields
```bash
curl -X POST http://localhost:5000/grade \
  -H "Content-Type: application/json" \
  -d '{
    "subject": "mathematics"
  }'
```

**Expected:** 400 Bad Request with error message

#### Test 3: Anonymous Submission
```bash
curl -X POST http://localhost:5000/grade \
  -H "Content-Type: application/json" \
  -d '{
    "extracted_text": "2x",
    "question": "Derivative of x²?",
    "subject": "mathematics"
  }'
```

**Expected:** 200 OK, no database storage

### POST /ocr-and-grade Tests

#### Test 1: Valid Image Upload
```bash
curl -X POST http://localhost:5000/ocr-and-grade \
  -F "image=@test_images/math_answer.jpg" \
  -F "question=What is the derivative of x²?" \
  -F "subject=mathematics" \
  -F "student_id=student_001"
```

**Expected:** 200 OK with OCR + grading result

#### Test 2: No Image Provided
```bash
curl -X POST http://localhost:5000/ocr-and-grade \
  -F "question=What is the derivative of x²?" \
  -F "subject=mathematics"
```

**Expected:** 400 Bad Request

### GET Endpoint Tests

#### Test 1: Student Gaps
```bash
curl http://localhost:5000/student/student_001/gaps
```

**Expected:** 200 OK with concept gaps array

#### Test 2: Student History
```bash
curl http://localhost:5000/student/student_001/history?limit=10
```

**Expected:** 200 OK with submission history

#### Test 3: Class Gaps
```bash
curl http://localhost:5000/class/gaps?subject=mathematics
```

**Expected:** 200 OK with class-wide gaps

## Database Tests

### Test 1: Submission Storage
```python
from concept_store import save_submission, get_student_history

# Test saving submission
result = {
    "success": True,
    "verdict": "correct",
    "score": 85,
    "summary": "Good answer",
    "correct_points": ["Correct formula"],
    "mistake_points": [],
    "missing_concepts": [],
    "concept_tags": ["derivatives"],
    "model_answer": "The derivative is 2x"
}

submission_id = save_submission("student_001", "mathematics", "Grade 11-12", 
                               "What is derivative of x²?", "2x", result)
assert submission_id > 0

# Test retrieval
history = get_student_history("student_001", 5)
assert len(history) >= 1
assert history[0]["score"] == 85
```

### Test 2: Concept Gap Tracking
```python
from concept_store import get_student_gaps, get_class_gaps

# Test student gaps
gaps = get_student_gaps("student_001")
# Should show concepts from missing_concepts in previous submissions

# Test class gaps
class_gaps = get_class_gaps("mathematics")
# Should aggregate gaps across all students
```

## Performance Tests

### Test 1: Concurrent Requests
```bash
# Test 10 concurrent grading requests
for i in {1..10}; do
  curl -X POST http://localhost:5000/grade \
    -H "Content-Type: application/json" \
    -d '{
      "extracted_text": "Test answer '$i'",
      "question": "Test question '$i'",
      "subject": "mathematics",
      "student_id": "student_'$i'"
    }' &
done
wait
```

**Expected:** All requests complete successfully

### Test 2: Large Response Handling
```bash
curl -X POST http://localhost:5000/grade \
  -H "Content-Type: application/json" \
  -d '{
    "extracted_text": "'$(cat large_answer.txt)'",
    "question": "Long question",
    "subject": "mathematics"
  }'
```

**Expected:** 200 OK, response within reasonable time

## Error Handling Tests

### Test 1: Invalid JSON
```bash
curl -X POST http://localhost:5000/grade \
  -H "Content-Type: application/json" \
  -d 'invalid json'
```

**Expected:** 400 Bad Request

### Test 2: Groq API Error
```bash
# Test with invalid API key in .env
# Should return error response without crashing
```

### Test 3: Database Error
```python
# Test with corrupted database
# Should handle gracefully with error response
```

## Integration Test Workflow

### Complete Student Journey
1. **Student uploads answer image**
   ```bash
   curl -X POST http://localhost:5000/ocr-and-grade \
     -F "image=@student_answer.jpg" \
     -F "question=Solve x² + 5x + 6 = 0" \
     -F "subject=mathematics" \
     -F "student_id=student_001"
   ```

2. **Check student progress**
   ```bash
   curl http://localhost:5000/student/student_001/history
   curl http://localhost:5000/student/student_001/gaps
   ```

3. **Teacher views class analytics**
   ```bash
   curl http://localhost:5000/class/gaps?subject=mathematics
   ```

## Expected Results Summary

### Success Criteria
- **Accuracy**: Grading scores reflect actual answer quality
- **Consistency**: Similar answers receive similar scores
- **Helpfulness**: Feedback provides actionable improvement suggestions
- **Performance**: Responses within 5-10 seconds
- **Reliability**: Error handling prevents crashes
- **Data Integrity**: Submissions stored correctly in database

### Quality Metrics
- **Concept Tagging**: Relevant concepts identified correctly
- **Mistake Analysis**: Specific, actionable feedback provided
- **Grade Appropriateness**: Scoring considers grade level
- **OCR Tolerance**: Minor OCR errors don't significantly impact scores

---

**These test cases provide comprehensive coverage of the answer grader system functionality, ensuring reliable and accurate evaluation of student responses.**
