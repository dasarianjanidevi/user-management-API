import sqlite3
from typing import Optional, Dict, Any
from datetime import datetime
import os

DATABASE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'shortener.db')

def init_db():
    """Initialize the database with required tables."""
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                short_code TEXT UNIQUE NOT NULL,
                original_url TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                clicks INTEGER DEFAULT 0
            )
        ''')
        conn.commit()

def get_db():
    """Get database connection with row factory."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

class URLModel:
    @staticmethod
    def create_url(short_code: str, original_url: str) -> Dict[str, Any]:
        """Create a new shortened URL."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO urls (short_code, original_url) VALUES (?, ?)',
                (short_code, original_url)
            )
            conn.commit()
            return {
                'short_code': short_code,
                'original_url': original_url,
                'created_at': datetime.now().isoformat(),
                'clicks': 0
            }

    @staticmethod
    def get_by_code(short_code: str) -> Optional[Dict[str, Any]]:
        """Get URL by short code and increment click count."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT * FROM urls WHERE short_code = ?',
                (short_code,)
            )
            url = cursor.fetchone()
            
            if url:
                cursor.execute(
                    'UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?',
                    (short_code,)
                )
                conn.commit()
                return dict(url)
        return None

    @staticmethod
    def get_stats(short_code: str) -> Optional[Dict[str, Any]]:
        """Get statistics for a shortened URL."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT * FROM urls WHERE short_code = ?',
                (short_code,)
            )
            url = cursor.fetchone()
            if url:
                return dict(url)
        return None
