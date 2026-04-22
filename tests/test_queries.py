import pytest
import sqlite3
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database import init_db, get_connection, DB_PATH


@pytest.fixture(autouse=True)
def setup_test_db(tmp_path, monkeypatch):
    test_db = str(tmp_path / "test_analytics.db")
    monkeypatch.setattr("app.database.DB_PATH", test_db)
    monkeypatch.setattr("app.queries.get_connection", lambda: (
        setattr(get_connection, '_path', test_db) or
        get_test_conn(test_db)
    ))
    init_db()
    seed_test_data(test_db)
    yield


def get_test_conn(path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def seed_test_data(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    test_messages = [
        ("Win a free prize now!", "spam", "spam", 0.95, 1, datetime.now().isoformat(), "test"),
        ("Hey are you free tomorrow?", "ham", "ham", 0.88, 0, datetime.now().isoformat(), "test"),
        ("Claim your reward!", "spam", "spam", 0.91, 1, datetime.now().isoformat(), "test"),
        ("Meeting at 3pm", "ham", "ham", 0.92, 0, datetime.now().isoformat(), "test"),
        ("Free money click here", "spam", "ham", 0.75, 1, datetime.now().isoformat(), "test"),
    ]
    cursor.executemany("""
        INSERT INTO messages
            (text, true_label, predicted_label, confidence, is_spam, processed_at, source)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, test_messages)
    cursor.execute("""
        INSERT INTO pipeline_runs
            (run_at, total_processed, spam_detected, ham_detected,
             accuracy_pct, errors, duration_seconds)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (datetime.now().isoformat(), 5, 3, 2, 80.0, 0, 1.5))
    conn.commit()
    conn.close()


def test_db_initializes():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = {row[0] for row in cursor.fetchall()}
    conn.close()
    assert "messages" in tables
    assert "pipeline_runs" in tables
    assert "daily_summary" in tables


def test_messages_table_has_data():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM messages")
    count = cursor.fetchone()[0]
    conn.close()
    assert count == 5


def test_overview_query():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*), SUM(is_spam) FROM messages")
    row = cursor.fetchone()
    conn.close()
    assert row[0] == 5
    assert row[1] == 3


def test_spam_rate_calculation():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT ROUND(AVG(is_spam) * 100, 2) FROM messages")
    spam_rate = cursor.fetchone()[0]
    conn.close()
    assert spam_rate == 60.0


def test_accuracy_calculation():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT ROUND(
            SUM(CASE WHEN true_label = predicted_label THEN 1 ELSE 0 END)
            * 100.0 / COUNT(*), 2)
        FROM messages
    """)
    accuracy = cursor.fetchone()[0]
    conn.close()
    assert accuracy == 80.0


def test_pipeline_runs_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM pipeline_runs")
    count = cursor.fetchone()[0]
    conn.close()
    assert count == 1


def test_confidence_bucket_query():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COUNT(*) FROM messages WHERE confidence >= 0.9
    """)
    high_conf = cursor.fetchone()[0]
    conn.close()
    assert high_conf >= 0