import sqlite3
import os
import logging

logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "analytics.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            true_label TEXT NOT NULL,
            predicted_label TEXT NOT NULL,
            confidence REAL NOT NULL,
            is_spam INTEGER NOT NULL,
            processed_at TEXT NOT NULL,
            source TEXT DEFAULT 'pipeline'
        );

        CREATE TABLE IF NOT EXISTS pipeline_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_at TEXT NOT NULL,
            total_processed INTEGER NOT NULL,
            spam_detected INTEGER NOT NULL,
            ham_detected INTEGER NOT NULL,
            accuracy_pct REAL NOT NULL,
            errors INTEGER DEFAULT 0,
            duration_seconds REAL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS daily_summary (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            summary_date TEXT NOT NULL UNIQUE,
            total_messages INTEGER NOT NULL,
            spam_count INTEGER NOT NULL,
            ham_count INTEGER NOT NULL,
            spam_rate_pct REAL NOT NULL,
            avg_confidence REAL NOT NULL,
            correct_predictions INTEGER NOT NULL,
            accuracy_pct REAL NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_messages_processed_at
            ON messages(processed_at);

        CREATE INDEX IF NOT EXISTS idx_messages_is_spam
            ON messages(is_spam);

        CREATE INDEX IF NOT EXISTS idx_pipeline_runs_run_at
            ON pipeline_runs(run_at);
    """)

    conn.commit()
    conn.close()
    logger.info("Database initialized successfully")


def get_db_stats():
    conn = get_connection()
    cursor = conn.cursor()
    stats = {}
    for table in ["messages", "pipeline_runs", "daily_summary"]:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        stats[table] = cursor.fetchone()[0]
    conn.close()
    return stats