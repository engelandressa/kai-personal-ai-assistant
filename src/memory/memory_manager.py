
from src.memory.personal_memory import PersonalMemory


class MemoryManager:
    def __init__(self):
        self.memory = PersonalMemory()
        self.pending_memory = None

    def request_confirmation(self, category, content):
        if self.pending_memory is not None:
            return "There is already a memory waiting for confirmation."

        self.pending_memory = {
            "category": category,
            "content": content
        }

        return (
            "Would you like me to remember this information?\n"
            f"Information: {content}\n"
            "Type 'yes' to save or 'no' to discard."
        )

    def confirm_pending(self, answer):
        if self.pending_memory is None:
            return "There is no memory waiting for confirmation."

        answer = answer.strip().lower()

        if answer in ("yes", "y", "sim", "s"):
            category = self.pending_memory["category"]
            content = self.pending_memory["content"]

            memory_id = self.memory.save_memory(category, content)
            self.pending_memory = None

            return f"Memory saved successfully. ID: {memory_id}"

        if answer in ("no", "n", "não", "nao"):
            self.pending_memory = None
            return "Memory discarded. Nothing was saved."

        return "Please answer 'yes' or 'no'."
