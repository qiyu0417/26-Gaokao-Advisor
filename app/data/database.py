"""SQLite database management for Gaokao advisor."""
import sqlite3
import os
import sys
from typing import Optional


def _get_app_dir() -> str:
    """Get application root directory (where exe lives, writable)."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _get_resource_dir() -> str:
    """Get bundled resource directory (for read-only files packed by PyInstaller)."""
    if getattr(sys, 'frozen', False):
        return sys._MEIPASS
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def get_db_path() -> str:
    """Get database path, creating data dir if needed. Writable, next to exe."""
    db_dir = os.path.join(_get_app_dir(), 'data')
    os.makedirs(db_dir, exist_ok=True)
    return os.path.join(db_dir, 'schools.db')


def get_rules_dir() -> str:
    """Get rules directory path (read-only, bundled)."""
    return os.path.join(_get_resource_dir(), 'data', 'rules')


def get_conn() -> sqlite3.Connection:
    """Get a database connection with row factory."""
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db() -> None:
    """Create all tables if they don't exist."""
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS score_segment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            year INTEGER NOT NULL,
            category TEXT NOT NULL,
            score INTEGER NOT NULL,
            rank INTEGER NOT NULL,
            segment_count INTEGER NOT NULL DEFAULT 0
        );
        CREATE INDEX IF NOT EXISTS idx_ss_year_cat_score
            ON score_segment(year, category, score);

        CREATE TABLE IF NOT EXISTS batch_line (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            year INTEGER NOT NULL,
            category TEXT NOT NULL,
            batch TEXT NOT NULL,
            score INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS school (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            city TEXT NOT NULL DEFAULT '',
            province TEXT NOT NULL DEFAULT '',
            level TEXT NOT NULL DEFAULT '普通',
            school_type TEXT NOT NULL DEFAULT '综合',
            website TEXT NOT NULL DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS major (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            category TEXT NOT NULL DEFAULT '',
            degree_years INTEGER NOT NULL DEFAULT 4,
            degree_binding INTEGER NOT NULL DEFAULT 5,
            degree_binding_note TEXT NOT NULL DEFAULT '',
            description TEXT NOT NULL DEFAULT '',
            ai_replace_risk INTEGER NOT NULL DEFAULT 3,
            avg_salary INTEGER
        );

        CREATE TABLE IF NOT EXISTS school_admission (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            year INTEGER NOT NULL,
            school_id INTEGER NOT NULL,
            school_name TEXT NOT NULL DEFAULT '',
            category TEXT NOT NULL,
            batch TEXT NOT NULL,
            min_score INTEGER NOT NULL,
            min_rank INTEGER NOT NULL,
            FOREIGN KEY (school_id) REFERENCES school(id)
        );
        CREATE INDEX IF NOT EXISTS idx_sa_year_cat
            ON school_admission(year, category);

        CREATE TABLE IF NOT EXISTS school_major (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            school_id INTEGER NOT NULL,
            major_id INTEGER NOT NULL,
            year INTEGER NOT NULL,
            min_score INTEGER NOT NULL,
            min_rank INTEGER NOT NULL,
            enrollment_count INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (school_id) REFERENCES school(id),
            FOREIGN KEY (major_id) REFERENCES major(id)
        );
    """)
    conn.commit()
    conn.close()
