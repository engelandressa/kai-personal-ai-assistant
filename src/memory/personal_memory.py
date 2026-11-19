
import sqlite3

from src.memory.database import KaiDatabase


class PersonalMemory:
    def __init__(self):
        self.database = KaiDatabase()

    def save_memory(self, category, content):
        with sqlite3.connect(self.database.db_path) as connection:
            cursor = connection.execute(
                """
                INSERT INTO personal_memories (category, content)
                VALUES (?, ?)
                """,
                (category, content)
            )

            return cursor.lastrowid

    def get_memories(self):
        with sqlite3.connect(self.database.db_path) as connection:
            cursor = connection.execute(
                """
                SELECT id, category, content, created_at
                FROM personal_memories
                ORDER BY id ASC
                """
            )

            return cursor.fetchall()
    
    def search_memories(self, query):
        stop_words = {
            "what", "is", "my", "the", "a", "an", "do",
            "you", "remember", "about", "me", "i", "am",
            "qual", "é", "o", "a", "minha", "meu",
            "que", "sobre", "de", "voce", "você"
        }

        query_words = set(query.lower().replace("?", "").split())
        query_words -= stop_words

        matches = []

        for item in self.get_memories():
            memory_id, category, content, created_at = item

            content_words = set(
                content.lower().replace(".", "").replace(",", "").split()
            )

            score = len(query_words.intersection(content_words))

            if score >= 2:
                matches.append(item)

        return matches


    def delete_memory(self, memory_id):
        with sqlite3.connect(self.database.db_path) as connection:
            cursor = connection.execute(
                """
                DELETE FROM personal_memories
                WHERE id = ?
                """,
                (memory_id,)
            )

            return cursor.rowcount > 0
