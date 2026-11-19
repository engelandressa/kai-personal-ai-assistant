
import sqlite3

from src.memory.database import KaiDatabase


class ConversationMemory:
    def __init__(self):
        self.database = KaiDatabase()

    def save_message(self, role, content):
        with sqlite3.connect(self.database.db_path) as connection:
            connection.execute(
                """
                INSERT INTO conversation_history (role, content)
                VALUES (?, ?)
                """,
                (role, content)
            )

    def get_history(self, limit=10):
        with sqlite3.connect(self.database.db_path) as connection:
            cursor = connection.execute(
                """
                SELECT role, content, created_at
                FROM conversation_history
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,)
            )

            messages = cursor.fetchall()

        return list(reversed(messages))
