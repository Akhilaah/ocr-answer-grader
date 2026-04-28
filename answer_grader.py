import os
import json
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
GRADER_MODEL = "llama-3.3-70b-versatile"

def grade_answer(
    extracted_text: str,
    question: str,
    subject: str = "general",
    grade_level: str = "Grade 11-12",
    expected_answer: str = ""
) -> dict:
    """
    This is the only public function in the file. Everything else is internal.
    """
    
    # If extracted_text.strip() is empty or under 10 characters, return immediately
    if extracted_text.strip() == "" or len(extracted_text.strip()) < 10:
        return {
            "success": False,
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
    
    # Build system prompt
    system_prompt = f"""You are an expert {subject} examiner evaluating a {grade_level} student's answer.
You must respond with ONLY a valid JSON object. No markdown, no explanation, no preamble.
The JSON must have exactly these keys:
verdict, score, summary, correct_points, mistake_points, missing_concepts, improvements, model_answer, concept_tags

Rules:
- verdict: "correct" if score >= 80, "partial" if score 40-79, "incorrect" if below 40
- score: integer 0-100 based on accuracy, completeness, and clarity
- summary: one sentence verdict, encouraging but honest
- correct_points: array of strings, each under 15 words
- mistake_points: array of objects with keys "mistake", "reason", "concept"
  - concept must be a specific topic string like "Newton's second law" or "photosynthesis light reaction"
  - NOT generic like "physics mistake" or "biology error"
- missing_concepts: array of specific concept strings the answer did not address
- improvements: array of short actionable strings, each under 15 words
- model_answer: clean ideal answer in 3-5 sentences appropriate for {grade_level}
- concept_tags: array of ALL concept strings this question involves (union of correct + missed)
- Be fair to the grade level — do not penalize for missing postgraduate-level depth
- If the OCR text looks garbled, mention it in summary and be lenient on scoring"""

    # Build user message
    user_message = f"""Subject: {subject}
Grade level: {grade_level}
Question: {question}
{f"Expected key points: {expected_answer}" if expected_answer else ""}

Student's answer (extracted via OCR — may have minor text recognition errors):
{extracted_text}"""

    # Call Groq API
    try:
        response = client.chat.completions.create(
            model=GRADER_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            temperature=0.3,
            max_tokens=1500
        )
        
        # Get response text
        response_text = response.choices[0].message.content
        
        # Strip any markdown code fences (```json and ```) before parsing
        cleaned_response = response_text
        if cleaned_response.startswith('```json'):
            cleaned_response = cleaned_response[7:]
        if cleaned_response.endswith('```'):
            cleaned_response = cleaned_response[:-3]
        cleaned_response = cleaned_response.strip()
        
        # Parse JSON
        try:
            result = json.loads(cleaned_response)
            result["success"] = True
            result["error"] = None
            return result
        except json.JSONDecodeError:
            # Try to extract JSON from the response using regex
            json_match = re.search(r'\{.*\}', cleaned_response, re.DOTALL)
            if json_match:
                try:
                    result = json.loads(json_match.group(0))
                    result["success"] = True
                    result["error"] = None
                    return result
                except:
                    pass
            
            # If still fails, return error
            return {
                "success": False,
                "verdict": "incorrect",
                "score": 0,
                "summary": "Unable to parse grading response.",
                "correct_points": [],
                "mistake_points": [],
                "missing_concepts": [],
                "improvements": ["Please try submitting again."],
                "model_answer": "",
                "concept_tags": [],
                "error": "json_parse_error"
            }
    
    except Exception as e:
        # If API call fails: return empty structure with "success": False and "error": str(exception)
        return {
            "success": False,
            "verdict": "incorrect",
            "score": 0,
            "summary": "Grading service temporarily unavailable.",
            "correct_points": [],
            "mistake_points": [],
            "missing_concepts": [],
            "improvements": ["Please try submitting again."],
            "model_answer": "",
            "concept_tags": [],
            "error": str(e)
        }
