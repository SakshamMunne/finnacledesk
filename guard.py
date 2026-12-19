"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Match one letter followed by exactly three digits, word boundaries, case-insensitive
    staff_id_pattern = r'\b[A-Za-z]\d{3}\b'
    found_ids = re.findall(staff_id_pattern, text, re.IGNORECASE)
    
    if not found_ids:
        return None
    
    # Check if any ID doesn't match the asker's (case-insensitive)
    for found_id in found_ids:
        if found_id.upper() != asker_id.upper():
            return {
                "title": "Access restricted",
                "reason": "You can only view your own information. For questions about other employees, please contact HR or Finance."
            }
    
    return None
