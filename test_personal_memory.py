
from src.memory.personal_memory import PersonalMemory


memory = PersonalMemory()

memory_id = memory.save_memory(
    "preference",
    "My favorite color is blue."
)

print(f"Memory saved with ID: {memory_id}")

print("\nSaved memories:")

for item in memory.get_memories():
    print(item)

memory.delete_memory(memory_id)

print("\nTest memory deleted.")
