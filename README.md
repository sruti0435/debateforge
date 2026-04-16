# ⚔️ DebateForge

Generate AI-powered debate screenplays on any topic — powered by **DeepSeek R1** running locally via **Ollama**.

![DebateForge](https://img.shields.io/badge/Powered%20By-DeepSeek%20R1-8b5cf6?style=for-the-badge)
![Streamlit](https://img.shields.io/badge/Built%20With-Streamlit-ff4b4b?style=for-the-badge)
![Ollama](https://img.shields.io/badge/Runtime-Ollama-10b981?style=for-the-badge)

---

## What It Does

DebateForge lets you pit two AI characters against each other in a structured debate on any topic you choose. You control the names, the tone, the creativity level, and the line length — then watch the debate unfold in real time as a styled screenplay.

---

## Features

- **7 debate styles** — Heated, Friendly, Academic, Professional, Philosophical, Comedic, Street
- **Live streaming output** — watch the model generate the debate line by line
- **Model reasoning panel** — optionally view DeepSeek's internal `<think>` chain
- **Customizable characters** — set names, character limit per line, and temperature
- **Stats bar** — shows total lines, exchanges, characters, and style at a glance
- **Download screenplay** — export the debate as a `.txt` file
- **Dark UI** — Claude-inspired dark theme with smooth animations

---

## Prerequisites

Before running the app, complete these two steps:

### Step 1 — Install Ollama

Download and install Ollama from [https://ollama.com](https://ollama.com), or run this in your terminal:

```bash
# macOS / Linux
curl -fsSL https://ollama.com/install.sh | sh
```

For Windows, download the installer directly from [https://ollama.com/download](https://ollama.com/download).

### Step 2 — Pull the DeepSeek R1 14B Model

Once Ollama is installed, pull the model:

```bash
ollama pull deepseek-r1:14b
```

> This downloads ~8 GB. Make sure you have enough disk space and a stable connection.

---

## Installation

```bash
# 1. Clone the repo
git clone https://github.com/your-username/debateforge.git
cd debateforge

# 2. Install Python dependencies
pip install -r requirements.txt
```

---

## Running the App

Make sure Ollama is running in the background, then start the Streamlit app:

```bash
# Start Ollama (if not already running)
ollama serve

# In a separate terminal, launch the app
streamlit run debate_app.py
```

Open your browser at `http://localhost:8501`.

---

## How to Use

1. Enter a **debate topic** in the main input field (e.g. *"AI will replace human creativity"*)
2. In the sidebar, set:
   - **Character A & B names**
   - **Debate style** (tone/mood)
   - **Temperature** — lower = focused, higher = creative/chaotic
   - **Character limit** — max characters per line
   - Toggle **model reasoning** and **live streaming** on/off
3. Click **⚡ Generate Debate**
4. Watch the debate render as styled chat bubbles
5. Download the result as a `.txt` screenplay

---

## Project Structure

```
debateforge/
├── debate_app.py      # Main Streamlit application
├── requirements.txt   # Python dependencies
└── README.md
```

---

## Requirements

| Dependency   | Version   |
|--------------|-----------|
| streamlit    | ≥ 1.32.0  |
| requests     | ≥ 2.31.0  |
| Ollama       | latest    |
| DeepSeek R1  | 14B       |

---

## Configuration

The app connects to Ollama at `http://localhost:11434` by default. If you're running Ollama on a different host or port, update these constants at the top of `debate_app.py`:

```python
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "deepseek-r1:14b"
```

---

## License

MIT
