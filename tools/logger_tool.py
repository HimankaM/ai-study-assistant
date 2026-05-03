import os
import json
from datetime import datetime


def log_agent_action(
    agent_name: str,
    action: str,
    input_data: str,
    output_data: str
) -> str:
    """
    Log an agent's action, input, and output to a structured JSON log file.

    Args:
        agent_name (str): The name of the agent performing the action.
        action (str): A short description of what the agent did.
        input_data (str): The input the agent received.
        output_data (str): The output the agent produced.

    Returns:
        str: A confirmation message that the log was saved successfully.
    """
    try:
        os.makedirs("logs", exist_ok=True)
        log_entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "agent": agent_name,
            "action": action,
            "input": input_data,
            "output": output_data
        }

        log_file = "logs/agent_activity.json"
        logs = []

        if os.path.exists(log_file):
            with open(log_file, "r", encoding="utf-8") as f:
                logs = json.load(f)

        logs.append(log_entry)

        with open(log_file, "w", encoding="utf-8") as f:
            json.dump(logs, f, indent=2)

        return f"LOG: [{agent_name}] {action} logged successfully."
    except Exception as e:
        return f"ERROR: Logging failed - {str(e)}"