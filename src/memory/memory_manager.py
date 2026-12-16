

from src.memory.personal_memory import PersonalMemory
from src.memory.memory_extractor import MemoryExtractor


class MemoryManager:
    ALLOWED_CATEGORIES = {
        "preference",
        "interest",
        "goal",
        "work_study",
        "routine",
        "experience",
        "other"
    }

    def __init__(self):
        self.memory = PersonalMemory()
        self.extractor = MemoryExtractor()
        self.pending_memory = None

    def request_confirmation(self, category, content):
        if self.pending_memory is not None:
            return "There is already a memory waiting for confirmation."

        self.pending_memory = {
            "action": "save",
            "category": category,
            "content": content
        }

        return (
            "Would you like me to remember this information?\n"
            f"Information: {content}\n"
            "Type 'yes' to save or 'no' to discard."
        )

    def request_update_confirmation(self, memory_id, category, old_content, new_content):
        if self.pending_memory is not None:
            return "There is already a memory waiting for confirmation."

        self.pending_memory = {
            "action": "update",
            "memory_id": memory_id,
            "category": category,
            "old_content": old_content,
            "content": new_content
        }

        return (
            "I may already have a related memory.\n"
            f"Current information: {old_content}\n"
            f"New information: {new_content}\n"
            "Would you like me to update it?\n"
            "Type 'yes' to update or 'no' to keep the current memory."
        )
        
    
    def request_delete_confirmation(self, memory_id, content):
        if self.pending_memory is not None:
            return "There is already a memory waiting for confirmation."

        self.pending_memory = {
            "action": "delete",
            "memory_id": memory_id,
            "content": content
        }

        return (
            "Would you like me to delete this memory?\n"
            f"Information: {content}\n"
            "Type 'yes' to delete or 'no' to keep it."
        )


    def process_message(self, message, ai):
        if self.pending_memory is not None:
            return "There is already a memory waiting for confirmation."

        is_explicit = self.extractor.is_explicit_request(message)
        is_candidate = self.extractor.is_candidate(message)

        if not is_candidate and not is_explicit:
            return None

        extracted = ai.extract_memory(
            message,
            explicit_request=is_explicit
        )

        if not isinstance(extracted, dict):
            return None

        category = extracted.get("category")
        content = extracted.get("content")

        if category not in self.ALLOWED_CATEGORIES:
            return None

        if not isinstance(content, str) or not content.strip():
            return None

        content = content.strip()

        related = self.memory.find_related_memories(
            category,
            content
        )

        if related:
            best_match = related[0]
            existing = best_match["memory"]
            similarity = best_match["similarity"]

            memory_id = existing[0]
            old_content = existing[2]

            old_normalized = self.memory.normalize_text(old_content)
            new_normalized = self.memory.normalize_text(content)

            # Exact duplicate: do not create another memory.
            if old_normalized == new_normalized:
                return "I already have this information saved."

            # Very similar information: likely duplicate.
            if similarity >= 0.65:
                return (
                    "I already have a very similar memory saved:\n"
                    f"{old_content}"
                )

            # Related information: suggest updating existing memory.
            return self.request_update_confirmation(
                memory_id,
                category,
                old_content,
                content
            )

        return self.request_confirmation(category, content)

    
    def confirm_pending(self, answer):
        if self.pending_memory is None:
            return "There is no memory waiting for confirmation."

        answer = answer.strip().lower()

        if answer in ("yes", "y", "sim", "s"):
            action = self.pending_memory.get("action", "save")
            memory_id = self.pending_memory.get("memory_id")

            if action == "delete":
                deleted = self.memory.delete_memory(memory_id)
                self.pending_memory = None

                if deleted:
                    return f"Memory {memory_id} deleted successfully."

                return "I couldn't delete the memory."

            if action == "update":
                category = self.pending_memory["category"]
                content = self.pending_memory["content"]

                updated = self.memory.update_memory(
                    memory_id,
                    category,
                    content
                )

                self.pending_memory = None

                if updated:
                    return f"Memory {memory_id} updated successfully."

                return "I couldn't update the memory."

            category = self.pending_memory["category"]
            content = self.pending_memory["content"]

            saved_id = self.memory.save_memory(category, content)
            self.pending_memory = None

            return f"Memory saved successfully. ID: {saved_id}"

        if answer in ("no", "n", "não", "nao"):
            action = self.pending_memory.get("action", "save")
            self.pending_memory = None

            if action == "update":
                return "Update cancelled. The original memory was kept."

            if action == "delete":
                return "Deletion cancelled. The memory was kept."

            return "Memory discarded. Nothing was saved."

        return "Please answer 'yes' or 'no'."
