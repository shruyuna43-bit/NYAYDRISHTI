import re

def analyze_document(text):

    if not text or not text.strip():
        return {
            "word_count": 0,
            "character_count": 0,
            "important_dates": [],
            "important_times": [],
            "keywords": []
        }

    words = text.split()

    word_count = len(words)
    character_count = len(text)

    date_pattern = r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b'
    important_dates = re.findall(date_pattern, text)

    time_pattern = r'\b\d{1,2}:\d{2}\s?(?:AM|PM|am|pm)?\b'
    important_times = re.findall(time_pattern, text)

    keyword_list = [
        "login", "logout", "access", "file", "device",
        "connected", "disconnected", "copy", "transfer",
        "sign-in", "sign-out"
    ]

    text_lower = text.lower()

    keywords = [
        keyword for keyword in keyword_list
        if keyword in text_lower
    ]

    return {
        "word_count": word_count,
        "character_count": character_count,
        "important_dates": important_dates,
        "important_times": important_times,
        "keywords": keywords
    }