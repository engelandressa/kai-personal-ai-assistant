# KAI — Personal AI Assistant

KAI is a personal AI assistant developed in Python, designed to have its own personality, maintain conversation history, and store relevant information about the user through a persistent memory system.

The project uses **Ollama** to run a local language model and **SQLite** to store personal memories and conversation history.

The long-term goal is to build a modular AI assistant with a Python backend and a React + TypeScript frontend.

---

## 1. Technologies

| Technology | Purpose |
|---|---|
| Python | Main application language |
| Ollama | Runs the language model locally |
| Qwen3:4b | Current language model |
| SQLite | Persistent storage |
| Pytest | Automated testing |
| Git / GitHub | Version control |

The language model is replaceable. KAI's personality, memory system, and application logic are designed to remain independent of the specific model being used.

---

## 2. Project structure

```text
kai/
│
├── config/
│   └── personality.py
│
├── data/
│   └── kai_memory.db
│
├── logs/
│
├── src/
│   ├── core/
│   │   └── assistant.py
│   │
│   ├── memory/
│   │   ├── conversation_memory.py
│   │   ├── database.py
│   │   ├── memory_extractor.py
│   │   ├── memory_manager.py
│   │   ├── memory_patterns.py
│   │   └── personal_memory.py
│   │
│   ├── models/
│   │   └── ollama_client.py
│   │
│   └── tools/
│       └── (reserved for future tools)
│
├── tests/
│   ├── conftest.py
│   ├── test_memory_enhancements.py
│   ├── test_memory_extraction_ai.py
│   ├── test_memory_extractor.py
│   ├── test_memory_manager_extraction.py
│   ├── test_memory_manager.py
│   └── test_personal_memory.py
│
├── .gitattributes
├── .gitignore
├── check_memory.py
├── main.py
└── README.md
```

*Generated folders and files such as `.venv`, `__pycache__`, and `.pytest_cache` are omitted from this overview.*

---

## 3. Main components

### `main.py`

Application entry point.

Responsible for:
- Initializing the assistant and its components.
- Receiving user messages through the terminal.
- Handling commands and memory confirmation requests.
- Retrieving relevant personal memories.
- Retrieving recent conversation history.
- Sending information to the language model.
- Saving conversation messages.

### `config/personality.py`

Contains KAI's personality configuration.

Defines how KAI communicates and behaves. This configuration is independent of the language model.

### `src/core/assistant.py`

Contains the assistant's core logic and coordinates the application components.

### `src/models/ollama_client.py`

Responsible for communicating with Ollama.

Main responsibilities:
- Sending messages to the local language model.
- Generating responses using KAI's personality.
- Providing conversation history and relevant personal memories as context.
- Extracting potential memories from user messages.
- Validating the structured response returned by the model.

### `src/memory/database.py`

Handles the SQLite database connection and database initialization.

### `src/memory/conversation_memory.py`

Manages conversation history.

Stores messages exchanged between the user and KAI so recent context can be retrieved during future interactions.

### `src/memory/personal_memory.py`

Manages persistent personal memories.

Main responsibilities:
- Saving and retrieving memories.
- Updating and deleting memories.
- Searching for relevant memories.
- Extracting keywords and expanding search concepts.
- Identifying related memories.

The search system currently uses keyword matching, category information, and concept expansion. It does not use embeddings or a vector database.

### `src/memory/memory_extractor.py`

Identifies messages that may contain information worth remembering.

Uses predefined patterns to detect potential memory candidates before requesting AI extraction.

Supports Portuguese, English, and Japanese patterns.

### `src/memory/memory_patterns.py`

Centralizes the patterns used by the memory extractor.

Separates candidate detection patterns from explicit memory requests.

### `src/memory/memory_manager.py`

Coordinates the personal memory workflow.

Main responsibilities:
- Processing potential memory candidates.
- Requesting structured extraction from the AI.
- Checking for duplicates and similar memories.
- Requesting user confirmation before saving.
- Handling memory updates and deletions.
- Processing confirmation or rejection.

### `tools/`

Reserved for future auxiliary tools and utilities. Currently empty.

### `check_memory.py`

A utility script for inspecting the conversation history stored in the SQLite database.

It retrieves and displays:
- Message ID.
- Message role (`user` or `assistant`).
- Message content.
- Creation date.

This script is useful for checking whether conversation messages are being persisted correctly.

---

## 4. Memory system

KAI has two different types of memory:

**Conversation memory**

Stores recent interactions to provide conversational context.

**Personal memory**

Stores selected information about the user in SQLite. These memories persist independently of the conversation history and the language model.

### Memory extraction workflow

1. The user sends a message.
2. The memory extractor checks whether it may contain relevant personal information.
3. If it is a candidate, the memory manager requests structured extraction from the AI.
4. The extracted information is validated.
5. The system checks whether the information is already stored or related to an existing memory.
6. KAI asks the user for permission to save or update the information.
7. The memory is saved only after confirmation.

KAI does not automatically save every message.

### Memory categories

The current system supports the following categories:

- `preference` — Preferences and personal choices.
- `interest` — Hobbies and interests.
- `goal` — Personal and professional goals.
- `work_study` — Work and education.
- `routine` — Habits and routines.
- `experience` — Relevant past experiences.
- `other` — Other useful information.

The database may also contain older records using legacy categories.

---

## 5. Current functionality

- Local AI responses through Ollama.
- Configurable assistant personality.
- Conversation history stored in SQLite.
- Personal memories stored persistently in SQLite.
- Memory candidate detection.
- AI-assisted memory extraction.
- User confirmation before saving information.
- Duplicate and similar memory detection.
- Memory update and deletion workflows.
- Keyword-based memory retrieval.
- Portuguese and English conversation support.
- Memory extraction patterns for Portuguese, English, and Japanese.
- Automated tests using Pytest.
- Utility script for inspecting saved conversation history.

---

## 6. Running the project

### Requirements

- Python
- Ollama
- Git

### Activate the virtual environment

```powershell
.venv\Scripts\activate
```

### Start Ollama

Make sure Ollama is running and the model is available:

```powershell
ollama run qwen3:4b
```

### Start KAI

From the project root:

```powershell
python main.py
```

### Inspect saved conversation history

```powershell
python check_memory.py
```

### Run automated tests

```powershell
python -m pytest -v tests/
```

---

## 7. Development roadmap

### Phase 1 — Foundation
- Python project setup.
- Local Ollama integration.
- Initial language model configuration.
- KAI personality.
- Basic terminal interaction.

**Status: Completed**

### Phase 2 — Conversation system
- Conversation history.
- Model communication.
- Basic interaction commands.
- Portuguese and English support.

**Status: Core functionality implemented**

### Phase 3 — Personal memory
- SQLite memory storage.
- Memory extraction.
- User approval workflow.
- Duplicate detection.
- Memory updates and deletion.
- Memory retrieval and search improvements.

**Status: In progress**

### Phase 4 — Intelligence and response quality
- Improve memory retrieval accuracy.
- Improve context management.
- Reduce incorrect or irrelevant memory associations.
- Improve consistency across conversations.
- Refine how KAI uses personal information.

**Status: Planned**

### Phase 5 — Backend API
- Build a FastAPI backend.
- Expose assistant and memory functionality through API endpoints.
- Prepare communication between backend and frontend.

**Status: Planned**

### Phase 6 — Frontend
- Build the interface using React and TypeScript.
- Connect the frontend to the backend.
- Create the chat interface.
- Add memory management and settings.

**Status: Planned**

### Phase 7 — Integration and validation
- Integrate all components.
- Perform end-to-end testing.
- Improve stability and performance.
- Prepare the application for regular use.

**Status: Planned**

---

## 8. Project principles

- **Local-first:** The language model runs locally through Ollama.
- **Persistent memory:** Personal memories are stored in SQLite.
- **User control:** KAI asks for permission before saving or modifying personal information.
- **Modularity:** Memory, personality, model communication, and application logic are separated.
- **Model independence:** The language model can be replaced without rebuilding the entire application.
- **Incremental development:** Each phase is tested before moving to the next one.

---

## 9. Current development focus

The current priority is completing the personal memory system.

Before moving to the backend API and frontend, the memory system needs to provide reliable retrieval, avoid irrelevant associations, and use stored information consistently in KAI's responses.

The goal is not simply to make KAI remember information, but to make sure it can retrieve and use that information correctly.