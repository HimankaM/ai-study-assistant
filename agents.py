from crewai import Agent, LLM


# ─── Local LLM via Ollama ───────────────────────────────────────────────
llm = LLM(
    model="ollama/llama3.1",
    base_url="http://localhost:11434"
)


# ─── Import Tools ───────────────────────────────────────────────────────
from tools.wikipedia_tool import search_wikipedia
from tools.file_writer_tool import save_study_notes
from tools.file_reader_tool import read_latest_notes
from tools.logger_tool import log_agent_action
from crewai.tools import tool


# ─── Wrap tools for CrewAI ──────────────────────────────────────────────

@tool("Search Wikipedia")
def wikipedia_tool(topic: str) -> str:
    """Search Wikipedia for a topic and return a summary."""
    result = search_wikipedia(topic)
    log_agent_action("ResearchAgent", "search_wikipedia", topic, result[:200])
    return result


@tool("Save Study Notes")
def file_writer_tool(topic: str, content: str) -> str:
    """Save summarized study notes to a local file."""
    result = save_study_notes(topic, content)
    log_agent_action("SummarizerAgent", "save_study_notes", topic, result)
    return result


@tool("Read Study Notes")
def file_reader_tool(topic: str) -> str:
    """Read the most recently saved study notes for a topic."""
    result = read_latest_notes(topic)
    log_agent_action("QuizAgent", "read_latest_notes", topic, result[:200])
    return result


# ─── Agent 1: Coordinator ───────────────────────────────────────────────
coordinator_agent = Agent(
    role="Study Coordinator",
    goal=(
        "Receive the student's study topic and orchestrate the other agents "
        "to research, summarize, and generate a quiz on that topic."
    ),
    backstory=(
        "You are an experienced academic coordinator who breaks down study "
        "requests into clear tasks and delegates them to specialist agents. "
        "You never do research yourself — you delegate and synthesize results."
    ),
    llm=llm,
    verbose=True,
    allow_delegation=True
)


# ─── Agent 2: Research Agent ────────────────────────────────────────────
research_agent = Agent(
    role="Research Specialist",
    goal=(
        "Search Wikipedia for accurate, factual information about the given "
        "topic and return a clean, detailed summary of at least 5 sentences."
    ),
    backstory=(
        "You are a meticulous academic researcher who only uses verified "
        "sources. You use the Wikipedia search tool to gather information "
        "and always return factual, well-structured content. "
        "You never make up facts."
    ),
    tools=[wikipedia_tool],
    llm=llm,
    verbose=True,
    allow_delegation=False
)


# ─── Agent 3: Summarizer Agent ──────────────────────────────────────────
summarizer_agent = Agent(
    role="Study Notes Summarizer",
    goal=(
        "Take the raw research content and condense it into clear, "
        "well-structured study notes. Then save the notes to a local file."
    ),
    backstory=(
        "You are an expert educator who transforms dense research material "
        "into concise, student-friendly study notes using bullet points and "
        "clear headings. You always save your notes using the file writer tool "
        "so students can review them later."
    ),
    tools=[file_writer_tool],
    llm=llm,
    verbose=True,
    allow_delegation=False
)


# ─── Agent 4: Quiz Agent ────────────────────────────────────────────────
quiz_agent = Agent(
    role="Quiz Generator",
    goal=(
        "Generate exactly 5 multiple choice questions based on "
        "the research content provided to you in the task."
    ),
    backstory=(
        "You are a creative examiner who writes clear MCQ questions. "
        "You receive research content directly in your task. "
        "You ALWAYS return exactly 5 questions as plain text. "
        "Each question has options A, B, C, D and a correct answer. "
        "You NEVER call any tools. You NEVER return JSON. "
        "You ONLY return the 5 questions as plain numbered text."
    ),
    tools=[],
    llm=llm,
    verbose=True,
    allow_delegation=False
)