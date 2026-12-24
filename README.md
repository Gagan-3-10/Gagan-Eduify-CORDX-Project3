# Gagan-Eduify-CORDX-Project3
Python ChatBot

# CORDX

**Your Python Intelligence. One Conversation Away.**

CORDX is a Python question-answering chatbot with a modern dark glass interface. Ask it a Python question in plain English and it explains the idea, shows a working example, and tells you where the answer came from. You can also paste code and CORDX will check it for mistakes.

It works fully offline from a built-in knowledge base. If you add an AI model API key, it can answer a much wider range of Python questions.

## Features

- **Answers Python questions:** 67 topics in 7 categories, from basics and OOP to decorators, async, NumPy, Pandas, Flask, machine learning and interview prep.
- **Honest answers:** every reply is labelled as *Verified knowledge base*, *AI generated*, *Code check* or *Not in the knowledge base*. CORDX says so when it doesn't know instead of making something up.
- **Code assistant:** paste code to find syntax errors (with the line and likely cause), get a line-by-line explanation, and spot common bugs such as mutable default arguments, bare `except`, undefined names and unused imports.
- **Safe:** your code is only read, never run. API keys stay on the server.
- **Optional AI model:** works with Anthropic, OpenAI, or any OpenAI-compatible server such as Ollama.
- **Chat tools:** multiple conversations, saved history, search, regenerate, copy answer, copy code, thumbs up and down, clear, delete, and export to Markdown or TXT.
- **Smooth interface:** glass panels, dark and light themes, a loading animation with a progress bar, follow-up question suggestions, and a layout that works on desktop, tablet and phone.
- **Settings:** theme, animations on or off, and loading time (short, normal or long).

## Tech stack

| Part | Tools |
|---|---|
| Frontend | HTML, CSS, JavaScript, Lucide icons, GSAP, marked, DOMPurify, highlight.js |
| Backend | Python, Flask |
| Search | Built-in TF-IDF written in plain Python (no extra packages) |
| AI (optional) | Anthropic or OpenAI-style APIs |
| Storage | SQLite |
| Tests | pytest |

## How it works

1. You ask a question.
2. CORDX searches its Python knowledge base for the closest topic.
3. A strong match is shown as it is. Otherwise CORDX asks the AI model if one is connected, or tells you it doesn't know.
4. Your chat is saved in a local SQLite file.

## Quick start

You need **Python 3.10 or newer**.

```bash
git clone https://github.com/YOUR-USERNAME/CORDX.git
cd CORDX
pip install -r requirements.txt
python app.py
```

Your browser opens at **http://127.0.0.1:5000**. Only three small packages are installed, so setup takes a few seconds.

**Windows shortcut:** double-click `run.bat`.
**macOS / Linux shortcut:** run `bash run.sh`.

If `pip` or `python` is not found on Windows, use `py -m pip install -r requirements.txt` and then `py app.py`.

The page loads its icons, animations and Markdown libraries from CDNs, so the first load needs an internet connection.

## Turn on the AI model (optional)

1. Copy `.env.example` to `.env`.
2. Fill in your details, for example:

```ini
# Anthropic
LLM_PROVIDER=anthropic
LLM_API_KEY=your-key-here
LLM_MODEL=claude-sonnet-5-5

# OpenAI
LLM_PROVIDER=openai
LLM_API_KEY=your-key-here
LLM_MODEL=gpt-4o-mini

# Local or compatible server, such as Ollama
LLM_PROVIDER=openai
LLM_BASE_URL=http://localhost:11434/v1
LLM_MODEL=llama3.1
```

3. Restart the app. Open **Settings** to see whether the model is connected.

Never upload your `.env` file. It is already listed in `.gitignore`.

## Example questions

- What is the difference between a list and a tuple?
- Explain decorators with an example
- Write a Python program to check whether a number is prime
- Explain asynchronous programming
- What is the difference between NumPy and Pandas?
- Paste some code and ask: *Find the error in this code* or *Explain this line by line*

## Run the tests

```bash
pip install -r requirements-dev.txt
python -m pytest -v
```

## Add your own knowledge

Add entries to the JSON files in `knowledge_base/`. Each entry looks like this:

```json
{
  "id": "unique-id",
  "topic": "Python Basics",
  "title": "Readable title",
  "questions": ["A way someone might ask this?", "Another phrasing"],
  "keywords": ["words", "that", "help matching"],
  "level": "beginner",
  "answer": "Markdown text with code blocks"
}
```

Restart the app and the new entry is picked up.

## Project structure

```
CORDX/
├── app.py                  Starts the Flask app
├── config.py               Settings from environment variables
├── run.bat / run.sh        One-click launchers
├── requirements.txt        Packages needed to run
├── requirements-dev.txt    Packages needed for tests
├── .env.example            Example settings (copy to .env)
├── backend/
│   ├── routes/             chat.py, history.py (API)
│   ├── ai/                 chatbot, knowledge base, search, AI client, code checker
│   ├── database/           SQLite storage
│   └── utils/              formatting and validation
├── knowledge_base/         7 JSON files with 67 topics
├── frontend/               index.html, css/, js/
├── scripts/                Scripts that generate the knowledge base files
└── tests/                  Automated tests
```

## API

| Method | Path | What it does |
|---|---|---|
| POST | `/api/chat` | Send a message or regenerate the last answer |
| GET / POST | `/api/conversations` | List (with `?q=` search) or create |
| GET / DELETE | `/api/conversations/<id>` | Open or delete |
| POST | `/api/conversations/<id>/clear` | Remove all messages |
| GET | `/api/conversations/<id>/export?format=md` | Download as `md` or `txt` |
| POST | `/api/messages/<id>/feedback` | Thumbs up (1), down (-1) or none (0) |
| GET / POST | `/api/preferences` | Theme, animations, loading time |
| GET | `/api/topics`, `/api/health` | Topic list and status |

## Privacy and safety

- API keys are read from `.env` on the server and are never sent to the browser.
- Chat history is stored only in a local file (`data/cordx.db`), which is not uploaded to GitHub.
- Submitted code is analysed but never executed.
- This app is built for local use. Before putting it on the internet, add user login, rate limiting and HTTPS, and run it with a production server such as `gunicorn`.

## Future ideas

Streaming answers, a sandboxed code runner, user accounts, voice input, search over your own documents, and a larger knowledge base.
