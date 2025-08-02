import sqlite3
from contextlib import contextmanager
from typing import Any, Generator
import os

from flask import current_app

def get_db_path():
    """Get the database path based on the app configuration."""
    if current_app and current_app.config.get('DATABASE') == ':memory:':
        return ':memory:'
    return os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'users.db')

def init_db():
    """Initialize the database with required tables."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')
        conn.commit()

@contextmanager
def get_db_connection() -> Generator[sqlite3.Connection, None, None]:
    """Create a database connection context manager."""
    conn = sqlite3.connect(get_db_path())
    try:
        conn.row_factory = sqlite3.Row
        yield conn
    finally:
        conn.close()

def execute_query(query: str, params: tuple = ()) -> Any:
    """Execute a database query with parameters."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return cursor.fetchall()

def execute_single_query(query: str, params: tuple = ()) -> Any:
    """Execute a database query and return a single result."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return cursor.fetchone()

def get_db():
    """Get a database connection for the current app context."""
    from flask import g, current_app
    import sqlite3
    if 'db' not in g:
        db_path = get_db_path()
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
    return g.db
