
from src.memory.database import KaiDatabase
from src.memory.memory_manager import MemoryManager


database = KaiDatabase()
database.initialize()

manager = MemoryManager()

print("KAI - Memory Confirmation Test")
print("-" * 40)

proposal = manager.request_confirmation(
    "preference",
    "My favorite color is blue."
)

print(proposal)

answer = input("\nYou: ")

result = manager.confirm_pending(answer)

print(f"\nKAI: {result}")
