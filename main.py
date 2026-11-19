
import re

APP_NAME = "KAI"
APP_VERSION = "0.1.0"

from src.core.assistant import KaiAssistant
from src.models.ollama_client import OllamaClient
from src.memory.database import KaiDatabase
from src.memory.conversation_memory import ConversationMemory
from src.memory.personal_memory import PersonalMemory
from src.memory.memory_manager import MemoryManager


def save_exchange(memory, user_input, response):
    memory.save_message("user", user_input)
    memory.save_message("assistant", response)


def main():
    kai = KaiAssistant()
    ai = OllamaClient()

    database = KaiDatabase()
    database.initialize()

    memory = ConversationMemory()
    personal_memory = PersonalMemory()
    memory_manager = MemoryManager()

    print(kai.introduce())
    print(f"Version: {APP_VERSION}")
    print("Status: Online")
    print("Type 'exit' to close KAI.")
    print("-" * 40)

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() == "exit":
            print("KAI: Goodbye!")
            break

        if not user_input:
            continue

        try:
            # Handle pending memory confirmation.
            if memory_manager.pending_memory is not None:
                response = memory_manager.confirm_pending(user_input)

                print(f"KAI: {response}")
                save_exchange(memory, user_input, response)
                continue

            normalized_input = user_input.lower().strip()

            # List all saved personal memories.
            list_patterns = [
                r"what do you remember about me",
                r"what do you know about me",
                r"show me my memories",
                r"list my memories",
                r"list memories",
                r"quais informacoes voce lembra",
                r"o que voce lembra sobre mim",
                r"o que voce sabe sobre mim",
                r"liste minhas memorias",
                r"mostrar memorias"
            ]

            if any(
                re.search(pattern, normalized_input)
                for pattern in list_patterns
            ):
                saved_memories = personal_memory.get_memories()

                if saved_memories:
                    print("KAI: Here is what I remember about you:")

                    for item in saved_memories:
                        memory_id, category, content, created_at = item
                        print(f"[{memory_id}] {content}")

                    response = (
                        f"I found {len(saved_memories)} saved memories."
                    )
                else:
                    response = "I don't have any saved memories yet."
                    print(f"KAI: {response}")

                save_exchange(memory, user_input, response)
                continue

            # Handle requests to forget or delete memories.
            forget_pattern = (
                r"^(?:please\s+)?"
                r"(?:forget|delete|remove|esqueca|apague|remova)"
                r"(?:\s+(?:memory|memoria))?"
                r"\s*(\d+)?"
                r"(?:\s+(?:that|about|sobre|de))?"
                r"\s*(.*)$"
            )

            forget_match = re.match(
                forget_pattern,
                normalized_input
            )

            if forget_match:
                memory_id = forget_match.group(1)
                description = forget_match.group(2).strip()

                if memory_id:
                    deleted = personal_memory.delete_memory(
                        int(memory_id)
                    )

                    if deleted:
                        response = f"Memory {memory_id} deleted successfully."
                    else:
                        response = f"I couldn't find memory {memory_id}."

                elif description:
                    matches = personal_memory.search_memories(
                        description
                    )

                    if len(matches) == 1:
                        selected = matches[0]
                        deleted = personal_memory.delete_memory(
                            selected[0]
                        )

                        if deleted:
                            response = (
                                f"Memory deleted successfully: "
                                f"{selected[2]}"
                            )
                        else:
                            response = "I couldn't delete that memory."

                    elif len(matches) > 1:
                        response = (
                            "I found multiple matching memories. "
                            "Please specify the memory ID:\n"
                        )

                        for item in matches:
                            response += f"[{item[0]}] {item[2]}\n"

                    else:
                        response = "I couldn't find a matching memory."

                else:
                    response = (
                        "Please specify a memory ID or describe "
                        "what you want me to forget."
                    )

                print(f"KAI: {response}")
                save_exchange(memory, user_input, response)
                continue

            # Handle explicit requests to remember information.
            remember_pattern = (
                r"^(?:please\s+)?"
                r"(?:remember that|lembre-se de que|"
                r"lembre que|guarde que)\s+(.+)$"
            )

            remember_match = re.match(
                remember_pattern,
                user_input,
                re.IGNORECASE
            )

            if remember_match:
                content = remember_match.group(1).strip()

                response = memory_manager.request_confirmation(
                    category="personal",
                    content=content
                )

                print(f"KAI: {response}")
                save_exchange(memory, user_input, response)
                continue

            # Search personal memories.
            matching_memories = personal_memory.search_memories(
                user_input
            )

            if matching_memories:
                response = matching_memories[0][2]
                print(f"KAI: You told me: {response}")

            else:
                history = memory.get_history(limit=10)
                saved_memories = personal_memory.get_memories()

                response = ai.generate(
                    user_input,
                    history=history,
                    personal_memories=saved_memories
                )

                print(f"KAI: {response}")

            save_exchange(memory, user_input, response)

        except Exception as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
