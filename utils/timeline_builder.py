import re
from datetime import datetime

def build_timeline(text):

    if not text or not text.strip():
        return []

    timeline = []

    date_pattern = (
        r'\b\d{1,2}\s+'
        r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)'
        r'[a-z]*\s+\d{4}\b'
        r'|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b'
    )

    time_pattern = (
        r'\b\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)?\b'
    )

    current_date = None

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        date_match = re.search(date_pattern, line, re.IGNORECASE)
        time_match = re.search(time_pattern, line)

        if date_match:
            current_date = date_match.group()

        if time_match:

            timeline.append({
                "date": current_date or "Date not identified",
                "time": time_match.group(),
                "event": line
            })

    return timeline