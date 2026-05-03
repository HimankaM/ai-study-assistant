from flask import Flask, render_template, request, jsonify, Response
from tools.wikipedia_tool import search_wikipedia
from tools.file_writer_tool import save_study_notes
from tools.logger_tool import log_agent_action
from agents import summarizer_agent, quiz_agent
from crewai import Crew, Task, Process
import json
import queue
import threading
import os

app = Flask(__name__)
event_queue = queue.Queue()


def stream(stage: str, message: str, data: str = ""):
    event_queue.put(json.dumps({
        "stage": stage,
        "message": message,
        "data": data
    }))


def run_pipeline(topic: str):
    try:
        # ── Step 1: Research ──────────────────────────────────────
        stream("research", "Searching Wikipedia...")
        research_text = search_wikipedia(topic, sentences=5)

        if "No Wikipedia page found" in research_text or "error" in research_text.lower():
            stream("error", f"Could not find Wikipedia page for '{topic}'. Try another topic.")
            return

        log_agent_action("ResearchAgent", "search_wikipedia", topic, research_text[:200])
        stream("research_done", "Research complete!", research_text)

        # ── Step 2: Summarize ─────────────────────────────────────
        stream("summarize", "Summarizer Agent is creating study notes...")

        task_summarize = Task(
            description=(
                f"Transform this research into clean bullet point study notes:\n\n"
                f"{research_text}\n\n"
                f"Return ONLY the formatted notes as plain text with headings and bullets."
            ),
            expected_output="Formatted study notes as plain text.",
            agent=summarizer_agent
        )

        # ── Step 3: Quiz ──────────────────────────────────────────
        task_quiz = Task(
            description=(
                f"Based on this research about {topic}:\n\n"
                f"{research_text}\n\n"
                f"Generate exactly 5 multiple choice questions. "
                f"Each question must have options A, B, C, D and state the correct answer. "
                f"Return ONLY the 5 questions as plain numbered text, nothing else."
            ),
            expected_output="5 MCQ questions with A/B/C/D options and correct answers.",
            agent=quiz_agent,
            context=[task_summarize]
        )

        crew = Crew(
            agents=[summarizer_agent, quiz_agent],
            tasks=[task_summarize, task_quiz],
            process=Process.sequential,
            verbose=False,
            memory=False,
            cache=False
        )

        result = crew.kickoff()

        # ── Save notes ────────────────────────────────────────────
        try:
            summary_text = str(crew.tasks[0].output)
            if len(summary_text) > 50 and not summary_text.strip().startswith("{"):
                save_study_notes(topic, summary_text)
            else:
                save_study_notes(topic, research_text)
        except Exception:
            save_study_notes(topic, research_text)

        raw_notes = str(crew.tasks[0].output)

        # Extract clean content from JSON if LLM returned JSON format
        if '"content":' in raw_notes:
            try:
                import re
                match = re.search(r'"content":\s*"(.*?)",\s*"topic"', raw_notes, re.DOTALL)
                if match:
                    raw_notes = match.group(1)
                    raw_notes = raw_notes.replace('\\n', '\n').replace('\\"', '"')
            except Exception:
                pass

        stream("notes_done", "Study notes saved!", raw_notes)

        # ── Clean quiz output ─────────────────────────────────────
        quiz_text = str(result)
        for marker in ["1.", "1)", "Question 1"]:
            if marker in quiz_text:
                quiz_text = quiz_text[quiz_text.index(marker):]
                break

        stream("quiz_done", "Quiz generated!", quiz_text)
        stream("done", "Study session complete!")
        log_agent_action("System", "pipeline_complete", topic, "success")

    except Exception as e:
        stream("error", f"An error occurred: {str(e)}")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/run", methods=["POST"])
def run():
    data = request.get_json()
    topic = data.get("topic", "").strip()
    if not topic:
        return jsonify({"error": "Please enter a topic"}), 400

    while not event_queue.empty():
        event_queue.get()

    thread = threading.Thread(target=run_pipeline, args=(topic,))
    thread.daemon = True
    thread.start()

    return jsonify({"status": "started"})


@app.route("/stream")
def stream_route():
    def generate():
        while True:
            try:
                msg = event_queue.get(timeout=180)
                yield f"data: {msg}\n\n"
                parsed = json.loads(msg)
                if parsed["stage"] in ["done", "error"]:
                    break
            except queue.Empty:
                break

    return Response(generate(), mimetype="text/event-stream")


if __name__ == "__main__":
    app.run(debug=True, port=5000)