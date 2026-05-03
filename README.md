# 🎓 AI Study Assistant
### A Locally-Hosted Multi-Agent System built with CrewAI + Ollama

> SE4010 – CTSE | Assignment 2 | Sri Lanka Institute of Information Technology

---

## 📌 Overview

The AI Study Assistant is a **Multi-Agent System (MAS)** that automates the complete study workflow:

1. 🔍 **Researches** a topic using Wikipedia
2. 📝 **Summarizes** the research into structured study notes
3. 🧠 **Generates** a 5-question multiple choice quiz
4. 📋 **Logs** all agent activity for full observability

Runs **100% locally** using Ollama — no paid APIs, no cloud, zero cost.

---

## 🤖 Agents

| Agent | Role | Tool |
|-------|------|------|
| Coordinator | Orchestrates the pipeline | None |
| Research Specialist | Fetches Wikipedia data | `search_wikipedia` |
| Study Notes Summarizer | Formats and saves notes | `save_study_notes` |
| Quiz Generator | Creates 5 MCQ questions | Direct LLM |

---

## 🛠️ Tech Stack

- **LLM:** Ollama + llama3.1 (local, free)
- **Framework:** CrewAI (multi-agent orchestration)
- **Language:** Python 3
- **Web UI:** Flask + HTML/CSS/JS
- **Testing:** Python unittest (20 tests)

---

## 📁 Project Structure

```
ai-study-assistant/
├── main.py                  # Terminal entry point
├── app.py                   # Flask web interface
├── agents.py                # 4 agent definitions
├── tools/
│   ├── wikipedia_tool.py    # Wikipedia search tool
│   ├── file_writer_tool.py  # Save study notes tool
│   ├── file_reader_tool.py  # Read study notes tool
│   └── logger_tool.py       # Agent activity logger
├── templates/
│   └── index.html           # Web frontend
├── tests/
│   └── test_agents.py       # 20 automated tests
├── notes/                   # Saved study notes (.txt)
├── logs/                    # Agent activity logs (.json)
└── requirements.txt
```

---

## ⚙️ Setup & Installation

### 1. Install Ollama
Download from [https://ollama.com](https://ollama.com) and pull the model:
```bash
ollama pull llama3.1
```

### 2. Clone the Repository
```bash
git clone https://github.com/HimankaM/ai-study-assistant.git
cd ai-study-assistant
```

### 3. Create Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 🚀 Running the System

### Terminal Version
```bash
python main.py
```
Enter a topic when prompted:
```
Enter a topic you want to study: Machine Learning 
```

### Web Interface
```bash
python app.py
```
Open your browser at **http://localhost:5000**

---

## 🧪 Running Tests

```bash
python tests/test_agents.py
```

Expected output:
```
Ran 20 tests in 7.9s
OK
```

---

## ✅ Tested Topics

| Topic | Status |
|-------|--------|
| Photosynthesis | ✅ Works |
| DNA | ✅ Works |
| Machine Learning | ✅ Works |
| Black Holes | ✅ Works |
| Solar System | ✅ Works |
| Climate Change | ✅ Works |

---

## 📦 Requirements

```
crewai
crewai-tools
langchain-community
wikipedia
requests
flask
```

Install all with:
```bash
pip install -r requirements.txt
```

---

## 📂 Output Files

After each run:
- Study notes saved to `/notes/[topic]_[timestamp].txt`
- Agent logs saved to `/logs/agent_activity.json`
- Final state saved to `/logs/final_state.json`

---

## ⚠️ Notes

- Requires **Ollama** running locally before starting the system
- First run may be slower as the model loads into memory
- Recommended to restart Ollama between multiple web UI runs to avoid memory issues
- Topics with exact Wikipedia page names work best

---

## 👤 Author

**Manimendra N. H. - IT20163204**
Sri Lanka Institute of Information Technology
SE4010 – CTSE Assignment 2 – 2026
