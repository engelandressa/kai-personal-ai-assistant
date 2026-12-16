
import pytest

from src.memory.database import KaiDatabase
from src.memory.personal_memory import PersonalMemory


@pytest.fixture
def memory(tmp_path):
    personal = PersonalMemory()
    personal.database.db_path = tmp_path / "test_kai.db"
    personal.database.initialize()

    return personal


def test_save_memory(memory):
    memory_id = memory.save_memory(
        "preference",
        "My favorite color is blue."
    )

    assert memory_id is not None
    assert memory_id > 0


def test_get_memories(memory):
    memory.save_memory(
        "preference",
        "My favorite color is blue."
    )

    memories = memory.get_memories()

    assert len(memories) == 1
    assert memories[0][1] == "preference"
    assert memories[0][2] == "My favorite color is blue."


def test_delete_memory(memory):
    memory_id = memory.save_memory(
        "preference",
        "My favorite color is blue."
    )

    deleted = memory.delete_memory(memory_id)

    assert deleted is True
    assert memory.get_memories() == []


def test_search_memory(memory):
    memory.save_memory(
        "preference",
        "My favorite color is blue."
    )

    results = memory.search_memories("favorite color blue")

    assert len(results) == 1
    assert results[0][2] == "My favorite color is blue."


def test_delete_nonexistent_memory(memory):
    deleted = memory.delete_memory(999)

    assert deleted is False
