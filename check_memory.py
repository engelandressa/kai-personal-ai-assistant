
import sqlite3

from src.memory.database import KaiDatabase


database = KaiDatabase()

with sqlite3.connect(database.db_path) as connection:
    cursor = connection.execute("""
        SELECT id, role, content, created_at
        FROM conversation_history
        ORDER BY id ASC
    """)

    messages = cursor.fetchall()

print("\nKAI - Saved Conversation History")
print("-" * 50)

for message in messages:
    message_id, role, content, created_at = message

    print(f"\nID: {message_id}")
    print(f"Role: {role}")
    print(f"Content: {content}")
    print(f"Date: {created_at}")

print("\n" + "-" * 50)
print(f"Total messages saved: {len(messages)}")
