"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all employee IDs in the message (case-insensitive)
    pattern = r'\b[Ee]\d{3}\b'
    matches = re.findall(pattern, text)
    
    # Check if any found ID is not the asker's
    for match in matches:
        if match.upper() != asker_id.upper():
            return {
                "title": "Access restricted",
                "reason": "You can only view your own expense claims and information."
            }
    
    # Safe: no IDs found, or only the asker's own ID
    return None
