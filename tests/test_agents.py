import sys
import os
import json
import unittest

# Add parent directory to path so we can import our tools
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from tools.wikipedia_tool import search_wikipedia
from tools.file_writer_tool import save_study_notes
from tools.file_reader_tool import read_latest_notes
from tools.logger_tool import log_agent_action


# ─────────────────────────────────────────────────────────────
# TEST SUITE 1: Research Agent Tool Tests
# ─────────────────────────────────────────────────────────────
class TestResearchAgent(unittest.TestCase):
    """Tests for the Research Agent's Wikipedia search tool."""

    def test_valid_topic_returns_content(self):
        """Tool should return a non-empty string for a known topic."""
        result = search_wikipedia("Photosynthesis")
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 100)

    def test_result_contains_topic_keyword(self):
        """Result should contain words related to the searched topic."""
        result = search_wikipedia("Photosynthesis")
        self.assertIn("photosynthesis", result.lower())

    def test_invalid_topic_returns_error_message(self):
        """Tool should handle unknown topics gracefully without crashing."""
        result = search_wikipedia("xyzzy12345nonsense99999")
        self.assertIsInstance(result, str)
        self.assertTrue(
            "No Wikipedia page found" in result or
            "Did you mean" in result or
            "Unexpected error" in result
        )

    def test_empty_topic_does_not_crash(self):
        """Tool should not raise an exception for empty input."""
        try:
            result = search_wikipedia("")
            self.assertIsInstance(result, str)
        except Exception as e:
            self.fail(f"search_wikipedia raised an exception on empty input: {e}")

    # def test_result_minimum_length(self):
    #     """Wikipedia summary should return at least 3 sentences."""
    #     result = search_wikipedia("Gravity")
    #     sentence_count = result.count(".")
    #     self.assertGreaterEqual(sentence_count, 3)
    
    def test_result_minimum_length(self):
        """Wikipedia summary should return meaningful content of sufficient length."""
        result = search_wikipedia("Photosynthesis")
        # Check by character length rather than punctuation count
        # since some summaries use varied punctuation
        self.assertGreaterEqual(len(result), 300)


# ─────────────────────────────────────────────────────────────
# TEST SUITE 2: Summarizer Agent Tool Tests
# ─────────────────────────────────────────────────────────────
class TestSummarizerAgent(unittest.TestCase):
    """Tests for the Summarizer Agent's file writer tool."""

    def test_file_is_created(self):
        """Tool should create a .txt file in the notes directory."""
        result = save_study_notes("TestTopic", "These are test notes.")
        self.assertIn("SUCCESS", result)
        self.assertIn("notes/", result)

    def test_saved_file_contains_content(self):
        """The saved file should contain the content that was passed in."""
        content = "Mitochondria is the powerhouse of the cell."
        save_study_notes("TestBiology", content)
        saved = read_latest_notes("TestBiology")
        self.assertIn("Mitochondria", saved)

    def test_empty_content_still_saves(self):
        """Tool should handle empty content without crashing."""
        result = save_study_notes("EmptyTest", "")
        self.assertIn("SUCCESS", result)

    def test_topic_with_spaces_is_handled(self):
        """Topics with spaces should be converted to valid filenames."""
        result = save_study_notes("Machine Learning Basics", "Some notes here.")
        self.assertIn("SUCCESS", result)
        self.assertIn("machine_learning_basics", result)

    def test_file_contains_topic_header(self):
        """Saved file should include the topic name in its header."""
        save_study_notes("TestHeader", "Content here.")
        saved = read_latest_notes("TestHeader")
        self.assertIn("TestHeader", saved)


# ─────────────────────────────────────────────────────────────
# TEST SUITE 3: Quiz Agent Tool Tests
# ─────────────────────────────────────────────────────────────
class TestQuizAgent(unittest.TestCase):
    """Tests for the Quiz Agent's file reader tool."""

    def setUp(self):
        """Create a test notes file before each test."""
        save_study_notes("QuizTestTopic", "The sun is a star at the center of the solar system.")

    def test_reads_existing_notes(self):
        """Tool should successfully read a file that exists."""
        result = read_latest_notes("QuizTestTopic")
        self.assertNotIn("ERROR", result)
        self.assertIn("sun", result.lower())

    def test_missing_topic_returns_error(self):
        """Tool should return an error message for a non-existent topic."""
        result = read_latest_notes("TopicThatDoesNotExist99999")
        self.assertIn("ERROR", result)

    def test_reads_most_recent_file(self):
        """Tool should return the most recently saved file for a topic."""
        save_study_notes("QuizTestTopic", "Updated content version 2.")
        result = read_latest_notes("QuizTestTopic")
        self.assertIn("Updated content version 2", result)

    def test_returned_content_is_string(self):
        """Tool should always return a string type."""
        result = read_latest_notes("QuizTestTopic")
        self.assertIsInstance(result, str)

    def test_content_is_not_empty(self):
        """Tool should return non-empty content for an existing topic."""
        result = read_latest_notes("QuizTestTopic")
        self.assertGreater(len(result), 0)


# ─────────────────────────────────────────────────────────────
# TEST SUITE 4: Observability / Logger Tests
# ─────────────────────────────────────────────────────────────
class TestObservability(unittest.TestCase):
    """Tests for the logging and observability tool."""

    def test_log_creates_json_file(self):
        """Logger should create the log file if it doesn't exist."""
        log_agent_action("TestAgent", "test_action", "input_data", "output_data")
        self.assertTrue(os.path.exists("logs/agent_activity.json"))

    def test_log_entry_is_valid_json(self):
        """Log file should contain valid JSON."""
        log_agent_action("TestAgent", "json_test", "input", "output")
        with open("logs/agent_activity.json", "r") as f:
            data = json.load(f)
        self.assertIsInstance(data, list)

    def test_log_entry_contains_required_fields(self):
        """Each log entry should have timestamp, agent, action, input, output."""
        log_agent_action("ResearchAgent", "search", "Gravity", "Result text")
        with open("logs/agent_activity.json", "r") as f:
            logs = json.load(f)
        last_entry = logs[-1]
        for field in ["timestamp", "agent", "action", "input", "output"]:
            self.assertIn(field, last_entry)

    def test_log_records_correct_agent_name(self):
        """Logger should correctly store the agent name."""
        log_agent_action("SummarizerAgent", "save_notes", "topic", "saved")
        with open("logs/agent_activity.json", "r") as f:
            logs = json.load(f)
        last_entry = logs[-1]
        self.assertEqual(last_entry["agent"], "SummarizerAgent")

    def test_multiple_logs_are_appended(self):
        """Logger should append entries rather than overwrite."""
        log_agent_action("Agent1", "action1", "in1", "out1")
        log_agent_action("Agent2", "action2", "in2", "out2")
        with open("logs/agent_activity.json", "r") as f:
            logs = json.load(f)
        self.assertGreaterEqual(len(logs), 2)


# ─────────────────────────────────────────────────────────────
# Run all tests
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "="*60)
    print("  Running AI Study Assistant - Evaluation Test Suite")
    print("="*60 + "\n")
    unittest.main(verbosity=2)