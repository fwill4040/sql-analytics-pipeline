import sqlite3
import logging
from app.database import get_connection

logger = logging.getLogger(__name__)


def get_overview_stats():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            COUNT(*)                                    AS total_messages,
            SUM(is_spam)                                AS total_spam,
            COUNT(*) - SUM(is_spam)                     AS total_ham,
            ROUND(AVG(is_spam) * 100, 2)                AS spam_rate_pct,
            ROUND(AVG(confidence) * 100, 2)             AS avg_confidence_pct,
            ROUND(
                SUM(CASE WHEN true_label = predicted_label THEN 1 ELSE 0 END)
                * 100.0 / COUNT(*), 2
            )                                           AS accuracy_pct,
            MIN(processed_at)                           AS first_processed,
            MAX(processed_at)                           AS last_processed
        FROM messages
    """)
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else {}


def get_spam_trends():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            SUBSTR(processed_at, 1, 10)         AS date,
            COUNT(*)                             AS total,
            SUM(is_spam)                         AS spam_count,
            COUNT(*) - SUM(is_spam)              AS ham_count,
            ROUND(AVG(is_spam) * 100, 2)         AS spam_rate_pct,
            ROUND(AVG(confidence), 4)            AS avg_confidence
        FROM messages
        GROUP BY SUBSTR(processed_at, 1, 10)
        ORDER BY date DESC
        LIMIT 30
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_accuracy_report():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            true_label,
            predicted_label,
            COUNT(*)                            AS count,
            ROUND(AVG(confidence) * 100, 2)     AS avg_confidence_pct
        FROM messages
        GROUP BY true_label, predicted_label
        ORDER BY true_label, predicted_label
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_pipeline_run_history():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            id,
            run_at,
            total_processed,
            spam_detected,
            ham_detected,
            accuracy_pct,
            errors,
            duration_seconds
        FROM pipeline_runs
        ORDER BY run_at DESC
        LIMIT 20
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_confidence_distribution():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            CASE
                WHEN confidence >= 0.9  THEN '0.90-1.00'
                WHEN confidence >= 0.8  THEN '0.80-0.89'
                WHEN confidence >= 0.7  THEN '0.70-0.79'
                WHEN confidence >= 0.6  THEN '0.60-0.69'
                ELSE                         'below 0.60'
            END                         AS confidence_bucket,
            COUNT(*)                    AS count,
            ROUND(AVG(is_spam)*100, 2)  AS spam_rate_pct
        FROM messages
        GROUP BY confidence_bucket
        ORDER BY confidence_bucket DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_top_spam_indicators():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            text,
            confidence,
            processed_at
        FROM messages
        WHERE is_spam = 1
        ORDER BY confidence DESC
        LIMIT 10
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def refresh_daily_summary():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR REPLACE INTO daily_summary (
            summary_date,
            total_messages,
            spam_count,
            ham_count,
            spam_rate_pct,
            avg_confidence,
            correct_predictions,
            accuracy_pct
        )
        SELECT
            SUBSTR(processed_at, 1, 10)     AS summary_date,
            COUNT(*)                         AS total_messages,
            SUM(is_spam)                     AS spam_count,
            COUNT(*) - SUM(is_spam)          AS ham_count,
            ROUND(AVG(is_spam) * 100, 2)     AS spam_rate_pct,
            ROUND(AVG(confidence), 4)        AS avg_confidence,
            SUM(CASE WHEN true_label = predicted_label THEN 1 ELSE 0 END)
                                             AS correct_predictions,
            ROUND(
                SUM(CASE WHEN true_label = predicted_label THEN 1 ELSE 0 END)
                * 100.0 / COUNT(*), 2
            )                                AS accuracy_pct
        FROM messages
        GROUP BY SUBSTR(processed_at, 1, 10)
    """)
    conn.commit()
    conn.close()
    logger.info("Daily summary refreshed")