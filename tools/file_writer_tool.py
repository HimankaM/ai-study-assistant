import os
from datetime import datetime


def save_study_notes(topic: str, content: str) -> str:
    """
    Save summarized study notes to a local .txt file in the notes/ directory.

    Args:
        topic (str): The topic name, used to generate the filename.
        content (str): The summarized study notes content to save.

    Returns:
        str: A success message with the saved file path,
             or an error message if saving fails.
    """
    try:
        os.makedirs("notes", exist_ok=True)
        safe_topic = topic.strip().replace(" ", "_").lower()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"notes/{safe_topic}_{timestamp}.txt"

        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"Topic: {topic}\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 50 + "\n\n")
            f.write(content)

        return f"SUCCESS: Notes saved to '{filename}'"
    except Exception as e:
        return f"ERROR: Could not save notes - {str(e)}"