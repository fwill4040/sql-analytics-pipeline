import sqlite3
import os
import sys
import random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.database import init_db, get_connection

SPAM_MESSAGES = [
    "WINNER!! You have been selected to receive a £900 prize reward!",
    "Free entry in 2 a wkly comp to win FA Cup final tkts!",
    "Urgent! Your mobile number has been awarded a £2000 prize",
    "Congratulations! You won a free ticket to Disneyworld!",
    "URGENT: Your account will be suspended. Call now!",
    "You have won a Nokia 6610 Colour Mobile Phone!",
    "FREE MSG: Congrats you have WON a guaranteed £1000 cash",
    "Claim your FREE ringback tone now! Reply YES",
    "You are a winner! Call 09061743811 to claim your prize",
    "SIX chances to win CASH! From 100 to 20,000 pounds txt> CSH11",
]

HAM_MESSAGES = [
    "Hey, are we still meeting for lunch tomorrow?",
    "Can you pick up some milk on your way home?",
    "Just finished the report, sending it over now",
    "What time does the meeting start?",
    "Happy birthday! Hope you have a great day",
    "Running 10 minutes late, be there soon",
    "Did you see the game last night? Amazing finish",
    "Can you send me the address for the party?",
    "Thanks for your help with the project",
    "Let me know when you are free to talk",
    "The package arrived safely, thank you",
    "Call me when you get a chance",
    "I will be home by 7pm",
    "Great work on the presentation today",
    "See you at the usual spot at noon",
]


def seed_data(num_messages=200, num_runs=10):
    init_db()
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM messages")
    if cursor.fetchone()[0] > 0:
        print("Database already has data. Skipping seed.")
        conn.close()
        return

    print(f"Seeding {num_messages} messages across {num_runs} pipeline runs...")

    base_time = datetime.now() - timedelta(days=7)
    messages_per_run = num_messages // num_runs

    for run_idx in range(num_runs):
        run_time = base_time + timedelta(hours=run_idx * 6)
        spam_count = 0
        correct = 0
        start_time = datetime.now()

        for i in range(messages_per_run):
            is_spam = random.random() < 0.35
            if is_spam:
                text = random.choice(SPAM_MESSAGES)
                true_label = "spam"
                confidence = random.uniform(0.75, 0.99)
                correct_pred = random.random() < 0.92
            else:
                text = random.choice(HAM_MESSAGES)
                true_label = "ham"
                confidence = random.uniform(0.70, 0.99)
                correct_pred = random.random() < 0.95

            predicted_label = true_label if correct_pred else (
                "ham" if true_label == "spam" else "spam"
            )
            is_spam_int = 1 if true_label == "spam" else 0
            msg_time = run_time + timedelta(seconds=i * 2)

            cursor.execute("""
                INSERT INTO messages
                    (text, true_label, predicted_label, confidence,
                     is_spam, processed_at, source)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                text, true_label, predicted_label,
                round(confidence, 4), is_spam_int,
                msg_time.isoformat(), "seed_data"
            ))

            if is_spam_int:
                spam_count += 1
            if true_label == predicted_label:
                correct += 1

        accuracy = round(correct / messages_per_run * 100, 2)
        duration = round((datetime.now() - start_time).total_seconds(), 2)

        cursor.execute("""
            INSERT INTO pipeline_runs
                (run_at, total_processed, spam_detected, ham_detected,
                 accuracy_pct, errors, duration_seconds)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            run_time.isoformat(),
            messages_per_run,
            spam_count,
            messages_per_run - spam_count,
            accuracy,
            0,
            duration
        ))

        print(f"  Run {run_idx + 1}: {messages_per_run} messages, "
              f"{spam_count} spam, {accuracy}% accuracy")

    conn.commit()
    conn.close()
    print(f"\nSeeding complete. {num_messages} messages and {num_runs} runs inserted.")


if __name__ == "__main__":
    seed_data()