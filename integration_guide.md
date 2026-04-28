# Answer Grader Integration Guide

## Overview

This guide provides comprehensive examples and best practices for integrating the Answer Grader system into educational applications, learning management systems, and ed-tech platforms.

## Quick Start

### 1. Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Add your GROQ_API_KEY to .env

# Start the server
python app.py
```

### 2. Basic Usage
```python
from answer_grader import grade_answer

# Grade a simple answer
result = grade_answer(
    extracted_text="The derivative of x² is 2x",
    question="What is the derivative of x²?",
    subject="mathematics",
    grade_level="Grade 11-12"
)

print(f"Score: {result['score']}")
print(f"Verdict: {result['verdict']}")
print(f"Feedback: {result['summary']}")
```

## Integration Patterns

### Pattern 1: Web Application Integration

#### Frontend JavaScript
```javascript
class AnswerGrader {
    constructor(baseUrl = 'http://localhost:5000') {
        this.baseUrl = baseUrl;
    }

    async gradeText(extractedText, question, options = {}) {
        const payload = {
            extracted_text: extractedText,
            question: question,
            subject: options.subject || 'general',
            grade_level: options.gradeLevel || 'Grade 11-12',
            expected_answer: options.expectedAnswer || '',
            student_id: options.studentId || 'anonymous'
        };

        try {
            const response = await fetch(`${this.baseUrl}/grade`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(payload)
            });

            const result = await response.json();
            
            if (!response.ok) {
                throw new Error(result.error || 'Grading failed');
            }

            return result;
        } catch (error) {
            console.error('Grading error:', error);
            throw error;
        }
    }

    async uploadAndGrade(imageFile, question, options = {}) {
        const formData = new FormData();
        formData.append('image', imageFile);
        formData.append('question', question);
        formData.append('subject', options.subject || 'general');
        formData.append('grade_level', options.gradeLevel || 'Grade 11-12');
        formData.append('student_id', options.studentId || 'anonymous');
        
        if (options.expectedAnswer) {
            formData.append('expected_answer', options.expectedAnswer);
        }

        try {
            const response = await fetch(`${this.baseUrl}/ocr-and-grade`, {
                method: 'POST',
                body: formData
            });

            const result = await response.json();
            
            if (!response.ok) {
                throw new Error(result.error || 'OCR and grading failed');
            }

            return result;
        } catch (error) {
            console.error('OCR and grading error:', error);
            throw error;
        }
    }

    async getStudentProgress(studentId, options = {}) {
        try {
            const [gapsResponse, historyResponse] = await Promise.all([
                fetch(`${this.baseUrl}/student/${studentId}/gaps?subject=${options.subject || ''}`),
                fetch(`${this.baseUrl}/student/${studentId}/history?limit=${options.limit || 20}`)
            ]);

            const gaps = await gapsResponse.json();
            const history = await historyResponse.json();

            return {
                gaps: gaps.gaps || [],
                history: history.history || []
            };
        } catch (error) {
            console.error('Progress tracking error:', error);
            throw error;
        }
    }
}

// Usage example
const grader = new AnswerGrader();

// Grade text directly
grader.gradeText(
    "The derivative of x² is 2x",
    "What is the derivative of x²?",
    { subject: "mathematics", studentId: "student_001" }
).then(result => {
    console.log('Grading result:', result);
});

// Upload image and grade
const imageFile = document.getElementById('answerImage').files[0];
grader.uploadAndGrade(
    imageFile,
    "Solve x² + 5x + 6 = 0",
    { subject: "mathematics", studentId: "student_001" }
).then(result => {
    console.log('OCR and grading result:', result);
});
```

#### React Component Example
```jsx
import React, { useState } from 'react';
import { AnswerGrader } from './AnswerGrader';

function GradingInterface({ studentId, subject }) {
    const [question, setQuestion] = useState('');
    const [answer, setAnswer] = useState('');
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const grader = new AnswerGrader();

    const handleGrade = async () => {
        if (!question.trim() || !answer.trim()) {
            setError('Question and answer are required');
            return;
        }

        setLoading(true);
        setError('');
        
        try {
            const gradingResult = await grader.gradeText(answer, question, {
                subject,
                studentId
            });
            setResult(gradingResult);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    const handleImageUpload = async (event) => {
        const file = event.target.files[0];
        if (!file) return;

        setLoading(true);
        setError('');
        
        try {
            const result = await grader.uploadAndGrade(file, question, {
                subject,
                studentId
            });
            setResult(result.grading);
            setAnswer(result.ocr.text);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="grading-interface">
            <div className="input-section">
                <textarea
                    placeholder="Enter question..."
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    className="question-input"
                />
                
                <div className="answer-input-section">
                    <textarea
                        placeholder="Enter answer or upload image..."
                        value={answer}
                        onChange={(e) => setAnswer(e.target.value)}
                        className="answer-input"
                    />
                    
                    <input
                        type="file"
                        accept="image/*"
                        onChange={handleImageUpload}
                        className="image-upload"
                    />
                </div>
                
                <button onClick={handleGrade} disabled={loading}>
                    {loading ? 'Grading...' : 'Grade Answer'}
                </button>
            </div>

            {error && <div className="error">{error}</div>}

            {result && (
                <div className="grading-result">
                    <div className={`verdict ${result.verdict}`}>
                        Score: {result.score}/100 - {result.verdict.toUpperCase()}
                    </div>
                    
                    <div className="summary">{result.summary}</div>
                    
                    {result.correct_points.length > 0 && (
                        <div className="correct-points">
                            <h4>What you got right:</h4>
                            <ul>
                                {result.correct_points.map((point, index) => (
                                    <li key={index}>{point}</li>
                                ))}
                            </ul>
                        </div>
                    )}
                    
                    {result.mistake_points.length > 0 && (
                        <div className="mistake-points">
                            <h4>Areas to improve:</h4>
                            {result.mistake_points.map((mistake, index) => (
                                <div key={index} className="mistake">
                                    <strong>{mistake.mistake}</strong>
                                    <p>{mistake.reason}</p>
                                    <small>Concept: {mistake.concept}</small>
                                </div>
                            ))}
                        </div>
                    )}
                    
                    {result.improvements.length > 0 && (
                        <div className="improvements">
                            <h4>Suggestions:</h4>
                            <ul>
                                {result.improvements.map((improvement, index) => (
                                    <li key={index}>{improvement}</li>
                                ))}
                            </ul>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
}

export default GradingInterface;
```

### Pattern 2: Python Backend Integration

#### Django Integration
```python
# views.py
import requests
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json

GRADING_API_URL = getattr(settings, 'GRADING_API_URL', 'http://localhost:5000')

@csrf_exempt
@require_http_methods(["POST"])
def grade_answer_view(request):
    try:
        data = json.loads(request.body)
        
        # Extract required fields
        extracted_text = data.get('extracted_text', '')
        question = data.get('question', '')
        
        if not extracted_text or not question:
            return JsonResponse({'error': 'Missing required fields'}, status=400)
        
        # Call grading API
        response = requests.post(f'{GRADING_API_URL}/grade', json=data, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        return JsonResponse(result)
        
    except requests.RequestException as e:
        return JsonResponse({'error': 'Grading service unavailable'}, status=503)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def upload_and_grade_view(request):
    try:
        if 'image' not in request.FILES:
            return JsonResponse({'error': 'No image provided'}, status=400)
        
        # Prepare form data
        files = {'image': request.FILES['image']}
        data = {
            'question': request.POST.get('question', ''),
            'subject': request.POST.get('subject', 'general'),
            'student_id': request.POST.get('student_id', 'anonymous')
        }
        
        # Call API
        response = requests.post(f'{GRADING_API_URL}/ocr-and-grade', 
                               files=files, data=data, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        return JsonResponse(result)
        
    except requests.RequestException as e:
        return JsonResponse({'error': 'OCR service unavailable'}, status=503)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

# urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('api/grade/', views.grade_answer_view, name='grade_answer'),
    path('api/upload-and-grade/', views.upload_and_grade_view, name='upload_and_grade'),
]
```

#### Flask Integration
```python
# existing_app.py - Add to your existing Flask app
from answer_grader import grade_answer
from concept_store import save_submission, get_student_gaps, get_student_history

@app.route('/api/grade', methods=['POST'])
def api_grade():
    """API endpoint for grading answers"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('extracted_text') or not data.get('question'):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Grade the answer
        result = grade_answer(
            extracted_text=data['extracted_text'],
            question=data['question'],
            subject=data.get('subject', 'general'),
            grade_level=data.get('grade_level', 'Grade 11-12'),
            expected_answer=data.get('expected_answer', ''),
            student_id=data.get('student_id', 'anonymous')
        )
        
        # Save if not anonymous
        if data.get('student_id') != 'anonymous' and result.get('success'):
            save_submission(
                student_id=data['student_id'],
                subject=data.get('subject', 'general'),
                grade_level=data.get('grade_level', 'Grade 11-12'),
                question=data['question'],
                extracted_text=data['extracted_text'],
                grading_result=result
            )
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
```

### Pattern 3: Mobile App Integration

#### React Native Example
```javascript
import axios from 'axios';

class AnswerGraderAPI {
    constructor(baseURL = 'http://your-server.com:5000') {
        this.client = axios.create({
            baseURL,
            timeout: 30000,
        });
    }

    async gradeAnswer(extractedText, question, options = {}) {
        try {
            const response = await this.client.post('/grade', {
                extracted_text: extractedText,
                question,
                subject: options.subject || 'general',
                grade_level: options.gradeLevel || 'Grade 11-12',
                expected_answer: options.expectedAnswer || '',
                student_id: options.studentId || 'anonymous'
            });

            return response.data;
        } catch (error) {
            throw this.handleError(error);
        }
    }

    async uploadAndGrade(imageUri, question, options = {}) {
        try {
            const formData = new FormData();
            
            // Create file from image URI
            const imageFile = {
                uri: imageUri,
                type: 'image/jpeg',
                name: 'answer.jpg'
            };
            
            formData.append('image', imageFile);
            formData.append('question', question);
            formData.append('subject', options.subject || 'general');
            formData.append('grade_level', options.gradeLevel || 'Grade 11-12');
            formData.append('student_id', options.studentId || 'anonymous');
            
            if (options.expectedAnswer) {
                formData.append('expected_answer', options.expectedAnswer);
            }

            const response = await this.client.post('/ocr-and-grade', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data'
                }
            });

            return response.data;
        } catch (error) {
            throw this.handleError(error);
        }
    }

    async getStudentProgress(studentId, options = {}) {
        try {
            const [gapsResponse, historyResponse] = await Promise.all([
                this.client.get(`/student/${studentId}/gaps`, {
                    params: { subject: options.subject }
                }),
                this.client.get(`/student/${studentId}/history`, {
                    params: { limit: options.limit || 20 }
                })
            ]);

            return {
                gaps: gapsResponse.data.gaps || [],
                history: historyResponse.data.history || []
            };
        } catch (error) {
            throw this.handleError(error);
        }
    }

    handleError(error) {
        if (error.response) {
            // Server responded with error status
            return new Error(error.response.data.error || 'Server error');
        } else if (error.request) {
            // Network error
            return new Error('Network connection failed');
        } else {
            // Other error
            return new Error(error.message);
        }
    }
}

// Usage in React Native component
import React, { useState } from 'react';
import { View, TextInput, Button, Text, Image } from 'react-native';
import { launchImageLibrary } from 'react-native-image-picker';

const GradingScreen = ({ studentId }) => {
    const [question, setQuestion] = useState('');
    const [answer, setAnswer] = useState('');
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    
    const grader = new AnswerGraderAPI();

    const handleGrade = async () => {
        setLoading(true);
        try {
            const gradingResult = await grader.gradeAnswer(answer, question, {
                subject: 'mathematics',
                studentId
            });
            setResult(gradingResult);
        } catch (error) {
            alert(error.message);
        } finally {
            setLoading(false);
        }
    };

    const handleImageUpload = () => {
        launchImageLibrary({ mediaType: 'photo' }, async (response) => {
            if (response.assets && response.assets[0]) {
                setLoading(true);
                try {
                    const result = await grader.uploadAndGrade(
                        response.assets[0].uri,
                        question,
                        { subject: 'mathematics', studentId }
                    );
                    setResult(result.grading);
                    setAnswer(result.ocr.text);
                } catch (error) {
                    alert(error.message);
                } finally {
                    setLoading(false);
                }
            }
        });
    };

    return (
        <View style={{ padding: 20 }}>
            <TextInput
                placeholder="Question"
                value={question}
                onChangeText={setQuestion}
                style={{ borderWidth: 1, marginBottom: 10 }}
            />
            
            <TextInput
                placeholder="Answer"
                value={answer}
                onChangeText={setAnswer}
                multiline
                style={{ borderWidth: 1, marginBottom: 10, height: 100 }}
            />
            
            <Button title="Upload Image" onPress={handleImageUpload} />
            <Button title="Grade Answer" onPress={handleGrade} disabled={loading} />
            
            {result && (
                <View style={{ marginTop: 20 }}>
                    <Text>Score: {result.score}/100</Text>
                    <Text>Verdict: {result.verdict}</Text>
                    <Text>{result.summary}</Text>
                </View>
            )}
        </View>
    );
};

export default GradingScreen;
```

### Pattern 4: Batch Processing

#### Python Batch Processing
```python
import asyncio
import aiohttp
from answer_grader import grade_answer
from concept_store import save_submission

async def batch_grade_answers(session, answers_batch):
    """Process multiple answers concurrently"""
    tasks = []
    
    for answer_data in answers_batch:
        task = asyncio.create_task(
            grade_answer_async(session, answer_data)
        )
        tasks.append(task)
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return results

async def grade_answer_async(session, answer_data):
    """Async version of grade_answer"""
    try:
        # This would need to be adapted to work with async HTTP calls
        # For now, using the synchronous version
        result = grade_answer(**answer_data)
        
        # Save to database if successful
        if result.get('success') and answer_data.get('student_id') != 'anonymous':
            save_submission(
                student_id=answer_data['student_id'],
                subject=answer_data.get('subject', 'general'),
                grade_level=answer_data.get('grade_level', 'Grade 11-12'),
                question=answer_data['question'],
                extracted_text=answer_data['extracted_text'],
                grading_result=result
            )
        
        return result
    except Exception as e:
        return {'error': str(e), 'success': False}

def process_batch_file(csv_file_path):
    """Process answers from CSV file"""
    import pandas as pd
    
    df = pd.read_csv(csv_file_path)
    answers_batch = []
    
    for _, row in df.iterrows():
        answers_batch.append({
            'extracted_text': row['answer'],
            'question': row['question'],
            'subject': row.get('subject', 'general'),
            'grade_level': row.get('grade_level', 'Grade 11-12'),
            'student_id': row.get('student_id', 'anonymous')
        })
    
    # Process in batches of 10 to avoid overwhelming the API
    batch_size = 10
    all_results = []
    
    for i in range(0, len(answers_batch), batch_size):
        batch = answers_batch[i:i + batch_size]
        results = asyncio.run(batch_grade_answers(None, batch))
        all_results.extend(results)
        
        print(f"Processed batch {i//batch_size + 1}/{(len(answers_batch) + batch_size - 1)//batch_size}")
    
    return all_results

# Usage
results = process_batch_file('student_answers.csv')
successful_grades = [r for r in results if r.get('success')]
print(f"Successfully graded {len(successful_grades)}/{len(results)} answers")
```

## Best Practices

### 1. Error Handling
```javascript
// Always wrap API calls in try-catch
try {
    const result = await grader.gradeText(text, question);
    // Process successful result
} catch (error) {
    // Handle different error types
    if (error.message.includes('network')) {
        showNetworkError();
    } else if (error.message.includes('Missing required')) {
        showValidationError();
    } else {
        showGenericError();
    }
}
```

### 2. Rate Limiting
```javascript
class RateLimitedGrader extends AnswerGrader {
    constructor(options = {}) {
        super();
        this.requests = [];
        this.maxRequests = options.maxRequests || 60;
        this.timeWindow = options.timeWindow || 60000; // 1 minute
    }

    async makeRequest(requestFn) {
        // Remove old requests outside time window
        const now = Date.now();
        this.requests = this.requests.filter(time => now - time < this.timeWindow);
        
        // Check if we've exceeded rate limit
        if (this.requests.length >= this.maxRequests) {
            const oldestRequest = Math.min(...this.requests);
            const waitTime = this.timeWindow - (now - oldestRequest);
            await new Promise(resolve => setTimeout(resolve, waitTime));
        }
        
        this.requests.push(now);
        return await requestFn();
    }

    async gradeText(extractedText, question, options = {}) {
        return this.makeRequest(() => super.gradeText(extractedText, question, options));
    }
}
```

### 3. Caching
```javascript
class CachedGrader extends AnswerGrader {
    constructor() {
        super();
        this.cache = new Map();
        this.cacheTimeout = 5 * 60 * 1000; // 5 minutes
    }

    getCacheKey(extractedText, question, options) {
        return `${extractedText.slice(0, 100)}_${question}_${options.subject || 'general'}`;
    }

    async gradeText(extractedText, question, options = {}) {
        const cacheKey = this.getCacheKey(extractedText, question, options);
        const cached = this.cache.get(cacheKey);
        
        if (cached && Date.now() - cached.timestamp < this.cacheTimeout) {
            return cached.result;
        }
        
        const result = await super.gradeText(extractedText, question, options);
        
        this.cache.set(cacheKey, {
            result,
            timestamp: Date.now()
        });
        
        return result;
    }
}
```

### 4. Progress Tracking
```javascript
class ProgressTracker {
    constructor(studentId) {
        this.studentId = studentId;
        this.grader = new AnswerGrader();
    }

    async trackProgress(subject = null) {
        const progress = await this.grader.getStudentProgress(this.studentId, { subject });
        
        // Calculate improvement metrics
        const recentScores = progress.history
            .slice(0, 10) // Last 10 submissions
            .map(h => h.score);
        
        if (recentScores.length >= 2) {
            const average = recentScores.reduce((a, b) => a + b) / recentScores.length;
            const trend = recentScores[recentScores.length - 1] - recentScores[0];
            
            return {
                averageScore: average,
                scoreTrend: trend,
                totalSubmissions: progress.history.length,
                conceptGaps: progress.gaps,
                improving: trend > 0
            };
        }
        
        return {
            averageScore: 0,
            scoreTrend: 0,
            totalSubmissions: progress.history.length,
            conceptGaps: progress.gaps,
            improving: false
        };
    }
}
```

## Deployment Considerations

### 1. Production Configuration
```python
# config.py
import os

class ProductionConfig:
    GRADING_API_URL = os.getenv('GRADING_API_URL', 'http://localhost:5000')
    API_TIMEOUT = int(os.getenv('API_TIMEOUT', 30))
    MAX_RETRIES = int(os.getenv('MAX_RETRIES', 3))
    CACHE_TIMEOUT = int(os.getenv('CACHE_TIMEOUT', 300))
    
    # Rate limiting
    RATE_LIMIT_REQUESTS = int(os.getenv('RATE_LIMIT_REQUESTS', 100))
    RATE_LIMIT_WINDOW = int(os.getenv('RATE_LIMIT_WINDOW', 3600))
```

### 2. Monitoring
```python
import logging
import time
from functools import wraps

def monitor_performance(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            duration = time.time() - start_time
            logging.info(f"{func.__name__} completed in {duration:.2f}s")
            return result
        except Exception as e:
            duration = time.time() - start_time
            logging.error(f"{func.__name__} failed after {duration:.2f}s: {e}")
            raise
    return wrapper

@monitor_performance
def grade_with_monitoring(extracted_text, question, **options):
    return grade_answer(extracted_text, question, **options)
```

### 3. Health Checks
```python
def health_check():
    """Check if all services are healthy"""
    checks = {
        'grading_api': check_grading_api(),
        'database': check_database(),
        'groq_api': check_groq_api()
    }
    
    all_healthy = all(checks.values())
    return {
        'healthy': all_healthy,
        'checks': checks
    }

def check_grading_api():
    try:
        response = requests.get('http://localhost:5000/health', timeout=5)
        return response.status_code == 200
    except:
        return False
```

---

**This integration guide provides comprehensive patterns and examples for successfully integrating the Answer Grader system into various educational platforms and applications.**
