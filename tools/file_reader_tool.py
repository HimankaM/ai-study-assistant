import os
import glob


def read_latest_notes(topic: str) -> str:
    """
    Read the most recently saved study notes file for a given topic.

    Args:
        topic (str): The topic name to search for in the notes/ directory.

    Returns:
        str: The full content of the most recent notes file,
             or an error message if no file is found.
    """
    try:
        safe_topic = topic.strip().replace(" ", "_").lower()
        pattern = f"notes/{safe_topic}_*.txt"
        matching_files = glob.glob(pattern)

        if not matching_files:
            return f"ERROR: No saved notes found for topic '{topic}'."

        latest_file = max(matching_files, key=os.path.getctime)

        with open(latest_file, "r", encoding="utf-8") as f:
            content = f.read()

        return content
    except Exception as e:
        return f"ERROR: Could not read notes - {str(e)}"