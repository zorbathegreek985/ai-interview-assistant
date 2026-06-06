import sqlite3
import json
from datetime import datetime
import os

class DatabaseManager:
    def __init__(self, db_path="data/interview_assistant.db"):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            # Interviews table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS interviews (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    interview_type TEXT,
                    role TEXT,
                    experience_level TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    overall_score REAL,
                    report_json TEXT,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            # Transcripts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transcripts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    interview_id INTEGER,
                    question TEXT,
                    answer TEXT,
                    feedback TEXT,
                    scores_json TEXT,
                    FOREIGN KEY (interview_id) REFERENCES interviews (id)
                )
            ''')
            conn.commit()

    def add_user(self, username):
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO users (username) VALUES (?)", (username,))
                conn.commit()
                return cursor.lastrowid
        except sqlite3.IntegrityError:
            return self.get_user_id(username)

    def get_user_id(self, username):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
            result = cursor.fetchone()
            return result[0] if result else None

    def save_interview(self, user_id, interview_type, role, experience_level, overall_score, report):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO interviews (user_id, interview_type, role, experience_level, overall_score, report_json)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_id, interview_type, role, experience_level, overall_score, json.dumps(report)))
            return cursor.lastrowid

    def save_transcript(self, interview_id, question, answer, feedback, scores):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO transcripts (interview_id, question, answer, feedback, scores_json)
                VALUES (?, ?, ?, ?, ?)
            ''', (interview_id, question, answer, feedback, json.dumps(scores)))
            conn.commit()

    def get_interview_history(self, user_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, interview_type, role, timestamp, overall_score 
                FROM interviews WHERE user_id = ? ORDER BY timestamp DESC
            ''', (user_id,))
            return cursor.fetchall()
