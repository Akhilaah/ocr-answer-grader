import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.getenv("DB_PATH", "edtech.db")

def init_db():
    """
    Creates the database and tables if they don't exist. Call this once at app startup.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create submissions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            subject TEXT NOT NULL,
            grade_level TEXT NOT NULL,
            question TEXT NOT NULL,
            extracted_text TEXT NOT NULL,
            verdict TEXT NOT NULL,
            score INTEGER NOT NULL,
            summary TEXT,
            correct_points TEXT,      -- JSON array stored as string
            mistake_points TEXT,      -- JSON array stored as string
            missing_concepts TEXT,    -- JSON array stored as string
            concept_tags TEXT,        -- JSON array stored as string
            model_answer TEXT,
            created_at TEXT NOT NULL
        )
    ''')
    
    # Create concept gaps table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS concept_gaps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            subject TEXT NOT NULL,
            concept TEXT NOT NULL,
            miss_count INTEGER DEFAULT 1,
            last_seen TEXT NOT NULL,
            UNIQUE(student_id, subject, concept)
        )
    ''')
    
    conn.commit()
    conn.close()

def save_submission(student_id: str, subject: str, grade_level: str, question: str, extracted_text: str, grading_result: dict) -> int:
    """
    Saves a submission and updates concept gaps. Returns the new submission id.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Insert into submissions table (serialize lists to JSON strings)
        cursor.execute('''
            INSERT INTO submissions 
            (student_id, subject, grade_level, question, extracted_text, verdict, score, summary, 
             correct_points, mistake_points, missing_concepts, concept_tags, model_answer, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            student_id,
            subject,
            grade_level,
            question,
            extracted_text,
            grading_result.get('verdict', 'incorrect'),
            grading_result.get('score', 0),
            grading_result.get('summary', ''),
            json.dumps(grading_result.get('correct_points', [])),
            json.dumps(grading_result.get('mistake_points', [])),
            json.dumps(grading_result.get('missing_concepts', [])),
            json.dumps(grading_result.get('concept_tags', [])),
            grading_result.get('model_answer', ''),
            datetime.now().isoformat()
        ))
        
        submission_id = cursor.lastrowid
        
        # Update concept gaps for missing concepts
        missing_concepts = grading_result.get('missing_concepts', [])
        for concept in missing_concepts:
            # If row exists in concept_gaps for this student+subject+concept: increment miss_count, update last_seen
            cursor.execute('''
                INSERT OR REPLACE INTO concept_gaps (student_id, subject, concept, miss_count, last_seen)
                VALUES (?, ?, ?, 
                    COALESCE((SELECT miss_count FROM concept_gaps WHERE student_id=? AND subject=? AND concept=?), 0) + 1,
                    ?
                )
            ''', (student_id, subject, concept, datetime.now().isoformat()))
        
        conn.commit()
        return submission_id
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def get_student_gaps(student_id: str, subject: str = None) -> list:
    """
    Returns list of dicts: [{"concept": str, "subject": str, "miss_count": int, "last_seen": str}]
    sorted by miss_count DESC.
    If subject is provided, filter by subject.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        if subject:
            cursor.execute('''
                SELECT concept, subject, miss_count, last_seen 
                FROM concept_gaps 
                WHERE student_id = ? AND subject = ?
                ORDER BY miss_count DESC, last_seen DESC
            ''', (student_id, subject))
        else:
            cursor.execute('''
                SELECT concept, subject, miss_count, last_seen 
                FROM concept_gaps 
                WHERE student_id = ?
                ORDER BY miss_count DESC, last_seen DESC
            ''', (student_id,))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'concept': row[0],
                'subject': row[1],
                'miss_count': row[2],
                'last_seen': row[3]
            })
        
        return results
        
    except Exception as e:
        raise e
    finally:
        conn.close()

def get_student_history(student_id: str, limit: int = 20) -> list:
    """
    Returns last N submissions for a student, newest first.
    Each item: {"id", "subject", "question", "verdict", "score", "created_at"}
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT id, subject, question, verdict, score, created_at 
            FROM submissions 
            WHERE student_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        ''', (student_id, limit))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row[0],
                'subject': row[1],
                'question': row[2],
                'verdict': row[3],
                'score': row[4],
                'created_at': row[5]
            })
        
        return results
        
    except Exception as e:
        raise e
    finally:
        conn.close()

def get_class_gaps(subject: str = None) -> list:
    """
    Returns concept gaps aggregated across ALL students.
    [{"concept": str, "subject": str, "total_misses": int, "students_affected": int}]
    sorted by total_misses DESC.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        if subject:
            cursor.execute('''
                SELECT concept, subject, COUNT(*) as total_misses, COUNT(DISTINCT student_id) as students_affected
                FROM concept_gaps 
                WHERE subject = ?
                GROUP BY concept, subject
                ORDER BY total_misses DESC
            ''', (subject,))
        else:
            cursor.execute('''
                SELECT concept, subject, COUNT(*) as total_misses, COUNT(DISTINCT student_id) as students_affected
                FROM concept_gaps 
                GROUP BY concept, subject
                ORDER BY total_misses DESC
            ''')
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'concept': row[0],
                'subject': row[1],
                'total_misses': row[2],
                'students_affected': row[3]
            })
        
        return results
        
    except Exception as e:
        raise e
    finally:
        conn.close()
