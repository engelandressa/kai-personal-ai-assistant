
from src.memory.memory_manager import MemoryManager
from src.memory.personal_memory import PersonalMemory
from src.memory.conversation_memory import ConversationMemory
from src.memory.database import KaiDatabase
from src.models.ollama_client import OllamaClient
from src.core.assistant import KaiAssistant
import re

APP_NAME = "KAI"
APP_VERSION = "0.1.0"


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
            # 1. Handle pending memory confirmation
            if memory_manager.pending_memory is not None:
                response = memory_manager.confirm_pending(user_input)

                print(f"KAI: {response}")
                continue

            normalized_input = user_input.lower().strip()

            # 2. List saved personal memories
            list_patterns = [
                # English
                r"what do you remember about me",
                r"what do you know about me",
                r"tell me what you remember about me",
                r"show me my memories",
                r"list my memories",
                r"list memories",
                r"what are my memories",
                r"list what you know about me",

                # Portuguese
                r"quais informações você lembra",
                r"quais informacoes voce lembra",
                r"o que você lembra sobre mim",
                r"o que voce lembra sobre mim",
                r"o que você sabe sobre mim",
                r"o que voce sabe sobre mim",
                r"liste minhas memórias",
                r"liste minhas memorias",
                r"mostrar memórias",
                r"mostrar memorias",
                r"liste o que sabe sobre mim",
                r"liste o que você sabe sobre mim",
                r"liste o que voce sabe sobre mim",
                r"me diga o que você lembra sobre mim",
                r"me diga o que voce lembra sobre mim",
                r"mostre minhas memórias",
                r"mostre minhas memorias"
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

                continue

            # 3. Handle memory deletion requests

            # 3. Handle memory deletion requests
            forget_patterns = [
                # English: delete by ID
                r"^(?:please\s+)?(?:forget|delete|remove)\s+(?:memory\s+)?(\d+)$",

                # English: delete by description
                r"^(?:please\s+)?(?:forget|delete|remove)\s+(?:that\s+)?(.+)$",

                # Portuguese: delete by ID
                r"^(?:por favor\s+)?(?:esqueça|esqueca|apague|remova)\s+(?:memória\s+|memoria\s+)?(\d+)$",

                # Portuguese: delete by description
                r"^(?:por favor\s+)?(?:esqueça|esqueca|apague|remova)\s+(.+)$"
            ]

            forget_match = None

            for pattern in forget_patterns:
                forget_match = re.match(
                    pattern,
                    normalized_input,
                    re.IGNORECASE
                )
                if forget_match:
                    break

            if forget_match:
                first_group = forget_match.group(1).strip()

                if first_group.isdigit():
                    memory_id = int(first_group)

                    selected = next(
                        (
                            item for item in personal_memory.get_memories()
                            if item[0] == memory_id
                        ),
                        None
                    )

                    if selected:
                        response = memory_manager.request_delete_confirmation(
                            selected[0],
                            selected[2]
                        )
                    else:
                        response = (
                            f"I couldn't find memory {memory_id}."
                        )

                else:
                    description = first_group

                    matches = personal_memory.search_memories(
                        description
                    )

                    if len(matches) == 1:
                        selected = matches[0]

                        response = memory_manager.request_delete_confirmation(
                            selected[0],
                            selected[2]
                        )

                    elif len(matches) > 1:
                        response = (
                            "I found multiple matching memories. "
                            "Please specify the memory ID:\n"
                        )

                        for item in matches:
                            response += f"[{item[0]}] {item[2]}\n"

                    else:
                        response = "I couldn't find a matching memory."

                print(f"KAI: {response}")
                continue

            # 4. Detect, analyze and request confirmation for new memories
            memory_response = memory_manager.process_message(
                user_input,
                ai
            )

            if memory_response:
                response = memory_response

                print(f"KAI: {response}")
                continue

            # 5. Retrieve relevant memories as conversational context
            matching_memories = personal_memory.search_memories(
                user_input
            )

            history = memory.get_history(limit=10)

            response = ai.generate(
                user_input,
                history=history,
                personal_memories=matching_memories
            )

            print(f"KAI: {response}")

            # 6. Save conversation
            save_exchange(memory, user_input, response)

        except Exception as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
