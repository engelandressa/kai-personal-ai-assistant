
from src.memory.memory_extractor import MemoryExtractor


def test_detect_favorite_preference():
    extractor = MemoryExtractor()

    assert extractor.is_candidate(
        "My favorite color is blue."
    )


def test_detect_personal_information():
    extractor = MemoryExtractor()

    assert extractor.is_candidate(
        "I work at a technology company."
    )


def test_detect_portuguese_information():
    extractor = MemoryExtractor()

    assert extractor.is_candidate(
        "Eu gosto de cultura japonesa."
    )


def test_ignore_regular_message():
    extractor = MemoryExtractor()

    assert not extractor.is_candidate(
        "What is the weather today?"
    )


def test_ignore_empty_message():
    extractor = MemoryExtractor()

    assert not extractor.is_candidate("")


def test_detect_explicit_memory_request():
    extractor = MemoryExtractor()

    assert extractor.is_explicit_request(
        "Please remember that I like blue."
    )


def test_detect_portuguese_explicit_request():
    extractor = MemoryExtractor()

    assert extractor.is_explicit_request(
        "Lembre-se de que eu gosto de azul."
    )
