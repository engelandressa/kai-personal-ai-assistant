
import json
import pytest
from unittest.mock import patch, MagicMock

from src.models.ollama_client import OllamaClient


@pytest.fixture
def client():
    return OllamaClient()


def mock_ollama_response(data):
    response = MagicMock()
    response.read.return_value = json.dumps({
        "message": {
            "content": json.dumps(data)
        }
    }).encode("utf-8")

    context = MagicMock()
    context.__enter__.return_value = response
    context.__exit__.return_value = False

    return context


def test_extract_valid_memory(client):
    data = {
        "should_save": True,
        "category": "interest",
        "content": "The user likes Japanese literature."
    }

    with patch(
        "src.models.ollama_client.urlopen",
        return_value=mock_ollama_response(data)
    ):
        result = client.extract_memory(
            "I love Japanese literature."
        )

    assert result == {
        "category": "interest",
        "content": "The user likes Japanese literature."
    }


def test_ignore_message_without_memory(client):
    data = {
        "should_save": False,
        "category": "",
        "content": ""
    }

    with patch(
        "src.models.ollama_client.urlopen",
        return_value=mock_ollama_response(data)
    ):
        result = client.extract_memory("What is the weather today?")

    assert result is None


def test_reject_invalid_category(client):
    data = {
        "should_save": True,
        "category": "unknown",
        "content": "Some information."
    }

    with patch(
        "src.models.ollama_client.urlopen",
        return_value=mock_ollama_response(data)
    ):
        result = client.extract_memory("I like something.")

    assert result is None


def test_reject_empty_content(client):
    data = {
        "should_save": True,
        "category": "interest",
        "content": "   "
    }

    with patch(
        "src.models.ollama_client.urlopen",
        return_value=mock_ollama_response(data)
    ):
        result = client.extract_memory("I like something.")

    assert result is None


def test_reject_invalid_json(client):
    response = MagicMock()
    response.read.return_value = json.dumps({
        "message": {
            "content": "This is not JSON"
        }
    }).encode("utf-8")

    context = MagicMock()
    context.__enter__.return_value = response
    context.__exit__.return_value = False

    with patch(
        "src.models.ollama_client.urlopen",
        return_value=context
    ):
        result = client.extract_memory("I like something.")

    assert result is None
