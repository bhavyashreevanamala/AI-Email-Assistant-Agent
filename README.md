# AI Email Assistant Agent

A beginner-friendly internship project built with Python, Streamlit, LangChain, Ollama, and SQLite. It creates email drafts, suggests replies, classifies pasted messages, and saves edited drafts locally.

**The app never sends email.** It does not connect to an inbox or use email credentials.

## What the assignment asks for

| Requirement | What this project does |
| --- | --- |
| FR-01 User input | A text area accepts an instruction or pasted email. |
| FR-02 Task identification | Auto-detect asks the model to choose new email, reply, or categorize. The user can also choose an action directly. |
| FR-03 Email generation | Creates a subject and professional email body from the user's instruction. |
| FR-04 Reply suggestion | Creates a reply draft based on a pasted message. |
| FR-05 Categorization | Returns Work, Personal, or Urgent and a short reason. |
| FR-06 Edit draft | Subject and body remain editable before saving. |
| FR-07 Save draft | Saves the edited version to a local SQLite database. |
| FR-08 Draft history | Lists saved drafts after a rerun or app restart. |
| FR-09 Validation | Empty instructions, unclear requests, missing output fields, unsupported actions, and invalid categories receive helpful messages. |
| FR-10 Error handling | Ollama and model errors are caught and shown without crashing the app. |

## Project files

- `app.py` - Streamlit page and user interface.
- `agent.py` - LangChain prompt/model chain and request handling.
- `prompts.py` - Instructions sent to the local model.
- `email_tools.py` - JSON parsing and response validation.
- `database.py` - SQLite setup and draft history.
- `tests/` - Offline unit tests; these do not call an AI model.

## Windows setup

### 1. Install Python and Ollama

Install Python 3.11 or newer. Then install Ollama from [ollama.com/download/windows](https://ollama.com/download/windows). Keep Ollama open while using the app.

In PowerShell, download a small starter model:

```powershell
ollama pull llama3.2:3b
```

The first model download needs an internet connection. After it is downloaded, prompts are sent to the local Ollama service on your computer.

### 2. Prepare the project

Open PowerShell in this folder and run:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, use Command Prompt instead:

```bat
.venv\Scripts\activate.bat
```

### 3. Run the offline tests

```powershell
python -m unittest discover -s tests -v
```

These tests check routing validation, JSON handling, and SQLite storage with sample data. They need no Ollama model and make no network calls.

### 4. Start the app

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

The app opens in your browser. To stop it, return to PowerShell and press `Ctrl+C`.

## How it works

1. The user types an instruction or pastes an email and chooses Auto-detect or a specific action.
2. A LangChain prompt sends the request to `ChatOllama` using the selected local model.
3. The model returns JSON with the action and result.
4. Python checks the JSON and required fields before showing anything.
5. The user reviews and edits an email draft, then saves it to SQLite if desired.

The code intentionally keeps the model call behind `process_request`. Tests can pass a small fake model to this function, which lets the core behavior be checked without a live model.

## Important limits

- No email is sent, and no mailbox is read. Copy a reviewed draft into your email app yourself.
- AI output can still be wrong even when it passes format checks. Check names, dates, tone, and facts before using a draft.
- A local model's speed and quality depend on the computer and the model. If Ollama is unavailable or the model is missing, the app asks the user to check setup and retry.
- Drafts are stored in `email_assistant.db` in this folder without encryption. Avoid entering sensitive information, especially on a shared computer. Deleting that file removes the saved history.
- The automated tests use a fake response. This project has not been verified against a live Ollama model in this workspace, so model quality and JSON behavior should be tried on the user's computer.

## GitHub

Create a repository on GitHub, then from this folder run:

```powershell
git init
git add .
git commit -m "Build AI email assistant internship project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/ai-email-assistant-agent.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. Do not commit `.venv`, `email_assistant.db`, or private email content.

## Project demo checklist

1. Create a new email from a short request.
2. Paste an incoming email and ask for a reply.
3. Categorize a message and read the reason.
4. Edit a generated subject and body, save the draft, and reload the page to show history.
5. Try an empty request and show the validation message.
6. Explain that tests use a fake model, while live Ollama behavior still needs a local demo.
