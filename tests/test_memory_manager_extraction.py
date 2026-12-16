
import pytest

from src.memory.memory_manager import MemoryManager


class FakeAI:
    def __init__(self, result=None):
        self.result = result
        self.calls = []

    def extract_memory(self, message, explicit_request=False):
        self.calls.append({
            "message": message,
            "explicit_request": explicit_request
        })
        return self.result


@pytest.fixture
def manager(tmp_path):
    memory_manager = MemoryManager()
    memory_manager.memory.database.db_path = tmp_path / "test_kai.db"
    memory_manager.memory.database.initialize()
    return memory_manager


def test_process_candidate_message(manager):
    ai = FakeAI({
        "category": "interest",
        "content": "The user likes Japanese literature."
    })

    response = manager.process_message(
        "I love Japanese literature.",
        ai
    )

    assert "remember" in response.lower()
    assert manager.pending_memory["category"] == "interest"
    assert len(manager.memory.get_memories()) == 0
    assert len(ai.calls) == 1


def test_ignore_non_candidate_message(manager):
    ai = FakeAI()

    response = manager.process_message(
        "What is the weather today?",
        ai
    )

    assert response is None
    assert len(ai.calls) == 0
    assert manager.pending_memory is None


def test_process_explicit_memory_request(manager):
    ai = FakeAI({
        "category": "preference",
        "content": "The user likes blue."
    })

    response = manager.process_message(
        "Please remember that I like blue.",
        ai
    )

    assert response is not None
    assert ai.calls[0]["explicit_request"] is True
    assert manager.pending_memory["content"] == "The user likes blue."


def test_no_memory_when_ai_finds_nothing(manager):
    ai = FakeAI(None)

    response = manager.process_message(
        "I love Japanese literature.",
        ai
    )

    assert response is None
    assert manager.pending_memory is None
    assert manager.memory.get_memories() == []


def test_process_message_does_not_save_automatically(manager):
    ai = FakeAI({
        "category": "interest",
        "content": "The user likes Japanese literature."
    })

    manager.process_message("I love Japanese literature.", ai)

    assert manager.pending_memory is not None
    assert manager.memory.get_memories() == []


def test_does_not_analyze_while_confirmation_is_pending(manager):
    ai = FakeAI({
        "category": "interest",
        "content": "The user likes Japanese literature."
    })

    manager.request_confirmation(
        "preference",
        "The user's favorite color is blue."
    )

    response = manager.process_message(
        "I love Japanese literature.",
        ai
    )

    assert "already" in response.lower()
    assert len(ai.calls) == 0
