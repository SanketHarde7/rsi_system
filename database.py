import sqlite3
import json
from datetime import datetime

class RSIDatabase:
    def __init__(self, path="data/rsi.db"):
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self._init_tables()

    def _init_tables(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS problems (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                version INTEGER,
                problem TEXT,
                test_cases TEXT,
                solution_code TEXT,
                pass_rate REAL,
                ai_score INTEGER,
                is_training_candidate INTEGER,
                timestamp TEXT
            )
        """)
        self.conn.commit()

    def save_problem(self, version, problem_text, test_cases,
                     solution, pass_rate, ai_score, is_training):
        self.conn.execute("""
            INSERT INTO problems
            (version, problem, test_cases, solution_code,
             pass_rate, ai_score, is_training_candidate, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            version,
            problem_text,
            json.dumps(test_cases),
            solution,
            pass_rate,
            ai_score,
            1 if is_training else 0,
            datetime.now().isoformat()
        ))
        self.conn.commit()

    def get_training_data(self, version):
        cur = self.conn.execute("""
            SELECT problem, solution_code, pass_rate
            FROM problems
            WHERE version = ? AND is_training_candidate = 1
        """, (version,))
        return cur.fetchall()

    def get_stats(self, version):
        cur = self.conn.execute("""
            SELECT COUNT(*), AVG(pass_rate), SUM(is_training_candidate)
            FROM problems WHERE version = ?
        """, (version,))
        row = cur.fetchone()
        return (row[0] or 0, row[1] or 0.0, row[2] or 0)