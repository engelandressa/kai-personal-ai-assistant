
import pytest

from src.memory.memory_manager import MemoryManager


@pytest.fixture
def manager(tmp_path):
    memory_manager = MemoryManager()
    memory_manager.memory.database.db_path = tmp_path / "test_kai.db"
    memory_manager.memory.database.initialize()

    return memory_manager


def test_request_confirmation(manager):
    response = manager.request_confirmation(
        "preference",
        "My favorite color is blue."
    )

    assert manager.pending_memory is not None
    assert manager.pending_memory["content"] == "My favorite color is blue."
    assert "remember" in response.lower()


def test_confirm_and_save_memory(manager):
    manager.request_confirmation(
        "preference",
        "My favorite color is blue."
    )

    response = manager.confirm_pending("yes")

    assert "saved successfully" in response.lower()
    assert manager.pending_memory is None
    assert len(manager.memory.get_memories()) == 1


def test_reject_memory(manager):
    manager.request_confirmation(
        "preference",
        "My favorite color is blue."
    )

    response = manager.confirm_pending("no")

    assert "discarded" in response.lower()
    assert manager.pending_memory is None
    assert manager.memory.get_memories() == []


def test_invalid_confirmation(manager):
    manager.request_confirmation(
        "preference",
        "My favorite color is blue."
    )

    response = manager.confirm_pending("maybe")

    assert "yes" in response.lower()
    assert manager.pending_memory is not None


def test_prevent_multiple_pending_memories(manager):
    manager.request_confirmation(
        "preference",
        "My favorite color is blue."
    )

    response = manager.request_confirmation(
        "interest",
        "I like Japanese culture."
    )

    assert "already" in response.lower()
    assert manager.pending_memory["content"] == "My favorite color is blue."


def test_confirmation_without_pending_memory(manager):
    response = manager.confirm_pending("yes")

    assert "no memory" in response.lower()
