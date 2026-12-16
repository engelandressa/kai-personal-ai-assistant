
import re

from src.memory.memory_patterns import (
    CANDIDATE_PATTERNS,
    EXPLICIT_PATTERNS,
)


class MemoryExtractor:

    CANDIDATE_PATTERNS = CANDIDATE_PATTERNS
    EXPLICIT_PATTERNS = EXPLICIT_PATTERNS

    def is_candidate(self, message):
        if not message or not message.strip():
            return False

        normalized = message.lower().strip()

        return any(
            re.search(pattern, normalized, re.IGNORECASE)
            for pattern in self.CANDIDATE_PATTERNS
        )

    def is_explicit_request(self, message):
        if not message or not message.strip():
            return False

        return any(
            re.search(pattern, message, re.IGNORECASE)
            for pattern in self.EXPLICIT_PATTERNS
        )
