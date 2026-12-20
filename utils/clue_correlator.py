import re
from collections import Counter

STOPWORDS = {
    "the", "is", "was", "were", "are", "a", "an",
    "and", "or", "of", "to", "in", "on", "at",
    "for", "from", "with", "by", "this", "that",
    "it", "as", "be", "has", "have", "had"
}


def extract_keywords(text):
    words = re.findall(r'\b[a-zA-Z0-9_-]{3,}\b', text.lower())

    return Counter(
        word for word in words
        if word not in STOPWORDS
    )


def find_matching_sentences(text, shared_keywords):
    sentences = re.split(r'(?<=[.!?])\s+|\n+', text)

    matches = []

    for sentence in sentences:
        sentence_lower = sentence.lower()

        found = [
            keyword for keyword in shared_keywords
            if re.search(
                r'\b' + re.escape(keyword) + r'\b',
                sentence_lower
            )
        ]

        if found:
            matches.append({
                "sentence": sentence.strip(),
                "matched_keywords": found
            })

    return matches


def correlate_evidence(evidence_records):
    results = []

    for i in range(len(evidence_records)):
        for j in range(i + 1, len(evidence_records)):

            first = evidence_records[i]
            second = evidence_records[j]

            text_a = first["extracted_text"] or ""
            text_b = second["extracted_text"] or ""

            keywords_a = extract_keywords(text_a)
            keywords_b = extract_keywords(text_b)

            common_keywords = sorted(
                set(keywords_a) & set(keywords_b)
            )

            if len(common_keywords) >= 2:
                results.append({
                    "evidence_a": first["evidence_id"],
                    "evidence_b": second["evidence_id"],
                    "shared_clues": common_keywords,
                    "match_count": len(common_keywords),
                    "sentences_a": find_matching_sentences(
                        text_a, common_keywords
                    ),
                    "sentences_b": find_matching_sentences(
                        text_b, common_keywords
                    )
                })

    return results