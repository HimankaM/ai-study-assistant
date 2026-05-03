from crewai import Crew, Task, Process
from agents import (
    coordinator_agent,
    research_agent,
    summarizer_agent,
    quiz_agent
)
from tools.logger_tool import log_agent_action
from tools.file_writer_tool import save_study_notes
from tools.wikipedia_tool import search_wikipedia
import json
import os


# ─── Global State ───────────────────────────────────────────────────────
state = {
    "topic": "",
    "research_output": "",
    "summary_output": "",
    "quiz_output": ""
}


def run_study_assistant(topic: str):
    print(f"\n{'='*60}")
    print(f"  AI Study Assistant Starting...")
    print(f"  Topic: {topic}")
    print(f"{'='*60}\n")

    state["topic"] = topic
    log_agent_action("System", "pipeline_start", topic, "initiated")

    # ── Step 1: Research (direct Wikipedia call, reliable) ────────
    print("🔍 Researching topic on Wikipedia...")
    research_text = search_wikipedia(topic, sentences=8)
    state["research_output"] = research_text
    log_agent_action("ResearchAgent", "search_wikipedia", topic, research_text[:200])
    print(f"✅ Research complete.\n")

    # ── Step 2: Summarize via LLM agent ──────────────────────────
    task_summarize = Task(
        description=(
            f"Transform this research into clean bullet point study notes:\n\n"
            f"{research_text}\n\n"
            f"Return ONLY the formatted notes as plain text with headings and bullets."
        ),
        expected_output="Formatted study notes as plain text.",
        agent=summarizer_agent
    )

    # ── Step 3: Generate Quiz via LLM agent ──────────────────────
    task_quiz = Task(
        description=(
            f"Based on this research about {topic}:\n\n"
            f"{research_text}\n\n"
            f"Generate exactly 5 multiple choice questions. "
            f"Each question must have options A, B, C, D and state the correct answer. "
            f"Return ONLY the 5 questions as plain text, nothing else."
        ),
        expected_output="5 MCQ questions with A/B/C/D options and correct answers.",
        agent=quiz_agent,
        context=[task_summarize]
    )

    # ── Run Crew ──────────────────────────────────────────────────
    crew = Crew(
        agents=[summarizer_agent, quiz_agent],
        tasks=[task_summarize, task_quiz],
        process=Process.sequential,
        verbose=True,
        memory=False,
        cache=False
    )

    print("\n Starting agents...\n")
    result = crew.kickoff()

    # ── Save notes directly in Python (reliable) ──────────────────
    try:
        summary_text = str(crew.tasks[0].output)
        if len(summary_text) > 50 and "{" not in summary_text[:20]:
            save_result = save_study_notes(topic, summary_text)
        else:
            save_result = save_study_notes(topic, research_text)
        print(f"\n📁 {save_result}")
        state["summary_output"] = summary_text
    except Exception as e:
        save_study_notes(topic, research_text)

    # ── Clean quiz output ─────────────────────────────────────────
    quiz_text = str(result)
    for marker in ["1.", "1)", "Question 1", "Here are"]:
        if marker in quiz_text:
            quiz_text = quiz_text[quiz_text.index(marker):]
            break

    state["quiz_output"] = quiz_text
    log_agent_action("System", "pipeline_complete", topic, "success")

    # ── Final Output ──────────────────────────────────────────────
    print(f"\n{'='*60}")
    print("  STUDY SESSION COMPLETE!")
    print(f"{'='*60}")
    print(f"\n📋 Logs saved to /logs/agent_activity.json")
    print(f"\n{'='*60}")
    print("  YOUR QUIZ")
    print(f"{'='*60}\n")
    print(quiz_text)

    return state


if __name__ == "__main__":
    print("\n Welcome to the AI Study Assistant!")
    print(" Powered by local LLMs via Ollama + CrewAI\n")

    topic = input(" Enter a topic you want to study: ").strip()

    if not topic:
        print("ERROR: Please enter a valid topic.")
    else:
        final_state = run_study_assistant(topic)
        os.makedirs("logs", exist_ok=True)
        with open("logs/final_state.json", "w") as f:
            json.dump(final_state, f, indent=2)
        print(f"\n✅ Final state saved to logs/final_state.json")