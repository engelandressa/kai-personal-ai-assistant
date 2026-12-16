
import re
import sqlite3
import unicodedata

from src.memory.database import KaiDatabase


class PersonalMemory:
    STOP_WORDS = {
        "the", "a", "an", "i", "am", "is", "are", "was", "were",
        "do", "does", "did", "my", "me", "you", "your", "we",
        "they", "he", "she", "it", "to", "of", "in", "on", "at",
        "and", "or", "but", "that", "this", "with", "for", "about",
        "as", "when", "where", "what", "how", "who", "which",
        "user", "really", "very", "much", "many", "kind", "things",
        "remember", "know", "tell", "show",
        "eu", "meu", "minha", "meus", "minhas", "o", "a", "os",
        "as", "um", "uma", "uns", "umas", "de", "do", "da", "dos",
        "das", "em", "no", "na", "nos", "nas", "e", "ou", "que",
        "para", "por", "com", "sobre", "como", "quando", "onde",
        "qual", "quais", "quem", "muito", "muita", "muitos",
        "muitas", "voce", "voces", "me", "seu", "sua",
        "sabe", "sabem", "lembra", "lembro", "liste"
    }

    CONCEPT_GROUPS = {
        "travel": {
            "travel", "travels", "traveling", "travelled",
            "trip", "trips", "journey", "journeys",
            "vacation", "vacations", "holiday", "holidays",
            "viagem", "viagens", "viajar", "viajo",
            "viajando", "viajou", "ferias"
        },
        "quiet": {
            "quiet", "peaceful", "calm", "relaxing",
            "tranquilo", "tranquila", "tranquilos",
            "tranquilas", "tranquilidade", "calmo",
            "calma", "sossegado", "sossegada",
            "silencioso", "silenciosa"
        },
        "safe": {
            "safe", "safety", "secure", "security",
            "seguro", "segura", "seguros", "seguras",
            "seguranca"
        },
        "preference": {
            "prefer", "prefers", "preference", "favorite",
            "favourite", "like", "likes", "liked", "love",
            "loves", "enjoy", "enjoys", "enjoyed",
            "gosto", "gosta", "gostam", "gostaria",
            "prefiro", "preferencia", "favorito",
            "favorita", "favoritos", "favoritas",
            "adoro", "curto", "curte"
        },
        "learning": {
            "learn", "learning", "learned", "study",
            "studying", "education", "educational",
            "estudar", "estudo", "estudando", "aprender",
            "aprendizado", "aprendizagem", "educacao"
        },
        "interest": {
            "interest", "interested", "hobby", "hobbies",
            "interesse", "interessado", "interessada",
            "interesses", "passatempo", "passatempos"
        },
        "activity": {
            "doing", "activity", "activities", "hobby",
            "hobbies", "fazer", "fazendo", "atividade",
            "atividades", "passatempo", "passatempos"
        },
        "drawing": {
            "draw", "drawing", "drawings", "illustration",
            "illustrations", "illustrator", "art", "artwork",
            "desenhar", "desenho", "desenhos", "ilustracao",
            "ilustracoes", "arte", "artes"
        },
        "japan_country": {
            "japan", "japao"
        },
        "japanese_language": {
            "japanese", "japones", "japonesa", "japoneses",
            "japonesas", "nihongo"
        },
        "language": {
            "language", "languages", "idioma", "idiomas",
            "lingua", "linguas"
        },
        "programming": {
            "programming", "program", "programs", "coding",
            "code", "software", "developer", "development",
            "programacao", "programar", "codigo",
            "desenvolvedor", "desenvolvimento"
        },
        "finance": {
            "financial", "finance", "finances", "money",
            "income", "passive", "earnings", "wealth",
            "financially", "financeiro", "financeira",
            "financas", "dinheiro", "renda", "passiva",
            "passivo", "patrimonio"
        },
        "goal": {
            "goal", "goals", "aim", "aims", "target",
            "targets", "objective", "objectives",
            "objetivo", "objetivos", "meta", "metas"
        },
        "education": {
            "education", "educational", "degree",
            "university", "college", "school",
            "educacao", "formacao", "faculdade",
            "universidade", "curso", "cursos"
        },
        "work_study": {
            "work", "study", "studying", "career",
            "job", "employment", "trabalho",
            "estudo", "estudando", "carreira",
            "emprego", "profissao"
        }
    }

    def __init__(self):
        self.database = KaiDatabase()

    def normalize_text(self, text):
        text = text.lower()
        text = unicodedata.normalize("NFKD", text)
        text = "".join(
            char for char in text
            if not unicodedata.combining(char)
        )
        text = re.sub(r"[^\w\s]", " ", text)
        return " ".join(text.split())

    def get_keywords(self, text):
        normalized = self.normalize_text(text)

        return {
            word
            for word in normalized.split()
            if word not in self.STOP_WORDS and len(word) > 2
        }

    def expand_keywords(self, keywords):
        expanded = set(keywords)

        for word in keywords:
            if word.endswith("ing") and len(word) > 5:
                expanded.add(word[:-3])

            if word.endswith("es") and len(word) > 4:
                expanded.add(word[:-2])
            elif word.endswith("s") and len(word) > 3:
                expanded.add(word[:-1])

        return expanded

    def expand_concepts(self, text):
        normalized_words = set(self.normalize_text(text).split())
        concepts = set()

        for concept, related_words in self.CONCEPT_GROUPS.items():
            if normalized_words.intersection(related_words):
                concepts.add(concept)

        return concepts

    def is_general_memory_query(self, query):
        normalized = self.normalize_text(query)

        patterns = [
            # English
            r"what do you know about me",
            r"what do you remember about me",
            r"tell me about myself",
            r"what do you know",
            r"what do you remember",

            # Portuguese
            r"o que sabe sobre mim",
            r"o que voce sabe sobre mim",
            r"o que lembra de mim",
            r"o que voce lembra de mim",
            r"o que voce sabe",
            r"o que voce lembra",
            r"me diga o que sabe sobre mim",
            r"me diga o que lembra sobre mim",
        ]

        return any(re.search(pattern, normalized) for pattern in patterns)

    def get_search_terms(self, text):
        keywords = self.expand_keywords(self.get_keywords(text))
        concepts = self.expand_concepts(text)

        return keywords | concepts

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

    def search_memories(self, query, limit=5):
        if self.is_general_memory_query(query):
            return self.get_memories()

        query_terms = self.get_search_terms(query)
        query_concepts = self.expand_concepts(query)

        is_hobby_query = bool(
            query_concepts.intersection({"interest", "activity"})
        )

        if is_hobby_query:
            query_terms.discard("preference")

        scored_memories = []

        for item in self.get_memories():
            memory_id, category, content, created_at = item

            content_terms = self.get_search_terms(content)
            category_terms = self.get_search_terms(
                category.replace("_", " ")
            )
            content_concepts = self.expand_concepts(content)

            overlap = query_terms.intersection(content_terms)
            category_overlap = query_terms.intersection(category_terms)

            # Japanese learning and drawing are also personal hobbies.
            hobby_match = (
                is_hobby_query
                and "preference" in content_concepts
                and bool(
                    content_concepts.intersection(
                        {"drawing", "japanese_language"}
                    )
                )
            )

            if not overlap and not category_overlap and not hobby_match:
                continue

            score = (
                len(overlap) * 1.0
                + len(category_overlap) * 0.35
            ) / len(query_terms)

            if hobby_match:
                score += 1.0

            if not overlap and not hobby_match:
                score = 0

            if score > 0:
                scored_memories.append((score, item))

        scored_memories.sort(
            key=lambda item: item[0],
            reverse=True
        )

        return [
            item
            for score, item in scored_memories[:limit]
            if score >= 0.20
        ]

    def find_related_memories(self, category, content):
        new_keywords = self.get_keywords(content)

        if not new_keywords:
            return []

        related = []

        for item in self.get_memories():
            memory_id, old_category, old_content, created_at = item

            if old_category != category:
                continue

            old_keywords = self.get_keywords(old_content)

            if not old_keywords:
                continue

            shared = new_keywords.intersection(old_keywords)

            similarity = len(shared) / max(
                len(new_keywords.union(old_keywords)),
                1
            )

            if shared and (
                similarity >= 0.35
                or len(shared) >= 2
            ):
                related.append({
                    "memory": item,
                    "similarity": similarity,
                    "shared_keywords": shared
                })

        related.sort(
            key=lambda item: item["similarity"],
            reverse=True
        )

        return related

    def update_memory(self, memory_id, category, content):
        with sqlite3.connect(self.database.db_path) as connection:
            cursor = connection.execute(
                """
                UPDATE personal_memories
                SET category = ?, content = ?
                WHERE id = ?
                """,
                (category, content, memory_id)
            )

            return cursor.rowcount > 0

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
