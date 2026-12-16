
import pytest

from src.memory.personal_memory import PersonalMemory
from src.memory.memory_manager import MemoryManager


class FakeExtractor:
    def is_candidate(self, message):
        return True

    def is_explicit_request(self, message):
        return False


class FakeAI:
    def __init__(self, result):
        self.result = result

    def extract_memory(self, message, explicit_request=False):
        return self.result


@pytest.fixture
def personal_memory(tmp_path):
    memory = PersonalMemory()
    memory.database.db_path = tmp_path / "test_memory.db"
    memory.database.initialize()
    return memory


@pytest.fixture
def manager(tmp_path):
    memory_manager = MemoryManager()
    memory_manager.memory.database.db_path = tmp_path / "test_manager.db"
    memory_manager.memory.database.initialize()
    memory_manager.extractor = FakeExtractor()
    return memory_manager


def test_normalize_text(personal_memory):
    result = personal_memory.normalize_text(
        "I REALLY like Quiet Places!"
    )

    assert result == "i really like quiet places"


def test_keyword_extraction(personal_memory):
    keywords = personal_memory.get_keywords(
        "I really like quiet places when traveling."
    )

    assert "quiet" in keywords
    assert "places" in keywords
    assert "traveling" in keywords
    assert "really" not in keywords


def test_search_memories_returns_relevant_results(personal_memory):
    personal_memory.save_memory(
        "preference",
        "The user prefers quiet places when traveling."
    )

    personal_memory.save_memory(
        "interest",
        "The user enjoys Japanese literature."
    )

    results = personal_memory.search_memories(
        "quiet places traveling"
    )

    assert len(results) == 1
    assert "quiet places" in results[0][2]


def test_search_memories_limit(personal_memory):
    personal_memory.save_memory("interest", "The user likes Japanese literature.")
    personal_memory.save_memory("interest", "The user enjoys Japanese art.")
    personal_memory.save_memory("interest", "The user likes Japanese culture.")

    results = personal_memory.search_memories(
        "Japanese literature art culture",
        limit=2
    )

    assert len(results) <= 2


def test_find_related_memories(personal_memory):
    personal_memory.save_memory(
        "preference",
        "The user prefers quiet places when traveling."
    )

    results = personal_memory.find_related_memories(
        "preference",
        "The user prefers quiet locations when traveling."
    )

    assert len(results) == 1
    assert results[0]["memory"][2] == (
        "The user prefers quiet places when traveling."
    )


def test_different_categories_are_not_related(personal_memory):
    personal_memory.save_memory(
        "interest",
        "The user likes Japanese literature."
    )

    results = personal_memory.find_related_memories(
        "preference",
        "The user likes Japanese literature."
    )

    assert results == []


def test_update_memory(personal_memory):
    memory_id = personal_memory.save_memory(
        "preference",
        "The user prefers quiet places when traveling."
    )

    result = personal_memory.update_memory(
        memory_id,
        "preference",
        "The user prefers quiet locations when traveling."
    )

    assert result is True

    memories = personal_memory.get_memories()

    assert len(memories) == 1
    assert memories[0][2] == (
        "The user prefers quiet locations when traveling."
    )


def test_update_nonexistent_memory(personal_memory):
    result = personal_memory.update_memory(
        999,
        "preference",
        "New content."
    )

    assert result is False


def test_duplicate_memory_is_not_saved(manager):
    manager.memory.save_memory(
        "interest",
        "The user likes Japanese literature."
    )

    ai = FakeAI({
        "category": "interest",
        "content": "The user likes Japanese literature."
    })

    result = manager.process_message(
        "I like Japanese literature.",
        ai
    )

    assert "already" in result.lower()
    assert manager.pending_memory is None
    assert len(manager.memory.get_memories()) == 1


def test_similar_memory_is_not_duplicated(manager):
    manager.memory.save_memory(
        "preference",
        "The user prefers quiet places when traveling."
    )

    ai = FakeAI({
        "category": "preference",
        "content": "The user prefers quiet places when traveling."
    })

    result = manager.process_message(
        "I prefer quiet places when traveling.",
        ai
    )

    assert "already" in result.lower()
    assert len(manager.memory.get_memories()) == 1


def test_related_memory_requests_update(manager):
    memory_id = manager.memory.save_memory(
        "preference",
        "The user prefers quiet places when traveling."
    )

    ai = FakeAI({
        "category": "preference",
        "content": "The user prefers quiet locations when traveling."
    })

    result = manager.process_message(
        "I prefer quiet locations when traveling.",
        ai
    )

    assert "update" in result.lower()
    assert manager.pending_memory["action"] == "update"
    assert manager.pending_memory["memory_id"] == memory_id


def test_confirm_update(manager):
    memory_id = manager.memory.save_memory(
        "preference",
        "The user prefers quiet places when traveling."
    )

    manager.request_update_confirmation(
        memory_id,
        "preference",
        "The user prefers quiet places when traveling.",
        "The user prefers quiet locations when traveling."
    )

    result = manager.confirm_pending("yes")

    assert "updated successfully" in result.lower()

    memories = manager.memory.get_memories()

    assert len(memories) == 1
    assert memories[0][2] == (
        "The user prefers quiet locations when traveling."
    )


def test_reject_update_keeps_original_memory(manager):
    memory_id = manager.memory.save_memory(
        "preference",
        "The user prefers quiet places when traveling."
    )

    manager.request_update_confirmation(
        memory_id,
        "preference",
        "The user prefers quiet places when traveling.",
        "The user prefers quiet locations when traveling."
    )

    result = manager.confirm_pending("no")

    assert "cancelled" in result.lower()

    memories = manager.memory.get_memories()

    assert len(memories) == 1
    assert memories[0][2] == (
        "The user prefers quiet places when traveling."
    )


def test_invalid_update_confirmation_keeps_pending(manager):
    memory_id = manager.memory.save_memory(
        "preference",
        "The user prefers quiet places when traveling."
    )

    manager.request_update_confirmation(
        memory_id,
        "preference",
        "The user prefers quiet places when traveling.",
        "The user prefers quiet locations when traveling."
    )

    result = manager.confirm_pending("maybe")

    assert "yes" in result.lower()
    assert manager.pending_memory is not None
    assert len(manager.memory.get_memories()) == 1


def test_request_delete_confirmation(manager):
    memory_id = manager.memory.save_memory(
        "preference",
        "The user prefers quiet places."
    )

    result = manager.request_delete_confirmation(
        memory_id,
        "The user prefers quiet places."
    )

    assert "delete" in result.lower()
    assert manager.pending_memory["action"] == "delete"


def test_confirm_delete(manager):
    memory_id = manager.memory.save_memory(
        "preference",
        "The user prefers quiet places."
    )

    manager.request_delete_confirmation(
        memory_id,
        "The user prefers quiet places."
    )

    result = manager.confirm_pending("yes")

    assert "deleted successfully" in result.lower()
    assert manager.memory.get_memories() == []
    assert manager.pending_memory is None


def test_reject_delete_keeps_memory(manager):
    memory_id = manager.memory.save_memory(
        "preference",
        "The user prefers quiet places."
    )

    manager.request_delete_confirmation(
        memory_id,
        "The user prefers quiet places."
    )

    result = manager.confirm_pending("no")

    assert "cancelled" in result.lower()
    assert len(manager.memory.get_memories()) == 1
    assert manager.pending_memory is None
