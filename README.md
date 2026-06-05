# Storekeeper Agent - LLM-Based Conversational Agent

## Project Overview

**Storekeeper Agent** is a Python-based conversational LLM agent that helps users save and retrieve store information (name and phone number) within a single session. The agent uses OpenAI's GPT model via the PydanticAI framework and persists data to SQLite. It includes built-in conversation tracing, passphrase-gated lookups, phone validation, and session summary generation.

### Key Features
- **Conversational Store Management**: Save and retrieve stores via natural language
- **Phone Validation**: Accepts flexible phone formats (dashes, spaces, dots, parentheses, country codes)
- **Passphrase Security**: Retrieve operations require a secret passphrase
- **Session Tracing**: Full conversation history logged for inspection
- **Automatic Summaries**: Generates LLM-based session summaries saved to the database
- **Test Foundation**: basic tests covering phone validation and store operations (not comprehensive; intentionally simplified for demo)

---

## Project Structure

```
storekeeper_agent/
├── .env                           # Environment variables (STORE_ASSISTANT_PASSCODE, OPENAI_API_KEY)
├── .gitignore                     # Git ignore rules
├── .python_version                # Python version specification (3.11)
├── .venv/                         # Virtual environment (auto-created)
├── requirements.txt               # Python dependencies
├── README.md                      # This file
│
└── src/                           # Main application package
    ├── app.py                     # CLI entry point; main conversation loop
    ├── agent.py                   # LLM agent definition and tools registration
    ├── tools.py                   # Business logic (phone validation, store ops)
    ├── db.py                      # SQLite database layer (stores, tracing, summaries)
    ├── models.py                   # Pydantic data models
    ├── tracing.py                 # Event logging and session history management
    ├── summary_generator.py       # LLM-based session summary generation
    ├── seed_data.py               # Sample data seeding script
    │
    ├── test_tools.py              # basic pytest tests
    └── store.db                   # SQLite database file (auto-created)
```

---

## Installation

### Prerequisites
- Python 3.11+
- pip (Python package manager)
- OpenAI API key

### Setup Steps

1. **Clone or navigate to the project directory:**
   ```bash
   cd "storekeeper_agent"
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment:**
   - **Windows (PowerShell):**
     ```bash
     .\.venv\Scripts\Activate.ps1
     ```
   - **Windows (CMD):**
     ```bash
     .venv\Scripts\activate.bat
     ```
   - **macOS/Linux:**
     ```bash
     source .venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure environment variables:**
   Create or update `.env` in the project root:
   ```
   STORE_ASSISTANT_PASSCODE=your_secret_passcode_here
   OPENAI_API_KEY=your_openai_api_key_here
   ```

---

## Seed Data (optional)

The project includes `seed_data.py` to optionally populate the database with example stores before running the app. This is useful for manual testing or demoing retrieval behavior without entering store data manually.

To seed the database, run:
```bash
python seed_data.py
```

The script inserts sample store records into `src/store.db` and can be run anytime to refresh the seeded data.

---

## Running the Application

### Start the Interactive Agent

From the `src/` directory:

```bash
python app.py
```

Follow the prompts to:
1. Save stores by providing a name and phone number
2. Retrieve stores by name (requires the passphrase)
3. Type "I'm done" or similar to end the session

### Example Conversation
```
User: I'd like to save a store.
Agent: What is the store name?
User: Walmart
Agent: What is the phone number?
User: (123) 456-7890
Agent: Store saved successfully!

User: Can you find Walmart?
Agent: I'll need the passphrase to look that up.
User: MySecretCode
Agent: Walmart: (123) 456-7890

User: I'm done.
Agent: Thank you for using Storekeeper Agent. Session summary saved.
```

---

## Running Tests

### Run All Tests
```bash
python -m pytest src/test_tools.py -q
```
---

## Architecture

### Agent Pattern
Uses **PydanticAI** framework with:
- System prompt defining behavior and tool usage
- Two registered tools: `save_store()` and `get_store()`
- Automatic JSON parsing of model responses
- Termination detection via `is_done` flag

### Conversation Flow
1. **User Input** → CLI
2. **History Formatting** → Last 5 events from database
3. **LLM Processing** → Agent generates response + tools
4. **Tool Execution** → Validate, save/retrieve, or return errors
5. **Output Normalization** → Structured JSON to natural language
6. **Logging** → Events persisted to database
7. **Termination Check** → On "done" or off-scope, generate summary
8. **Summary Save** → LLM summary stored to database

