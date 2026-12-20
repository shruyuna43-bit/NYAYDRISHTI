import re


def extract_timestamped_statements(text):

    statements = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        time_match = re.search(
            r'\b\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)?\b',
            line
        )

        if time_match:
            statements.append({
                "time": time_match.group().upper().replace(" ", ""),
                "statement": line
            })

    return statements


def find_potential_contradictions(evidence_records):

    findings = []

    conflict_pairs = [
        ("connected", "disconnected"),
        ("login", "logout"),
        ("logged in", "logged out"),
        ("online", "offline"),
        ("present", "absent")
    ]

    for i in range(len(evidence_records)):
        for j in range(i + 1, len(evidence_records)):

            first = evidence_records[i]
            second = evidence_records[j]

            statements_a = extract_timestamped_statements(
                first["extracted_text"] or ""
            )

            statements_b = extract_timestamped_statements(
                second["extracted_text"] or ""
            )

            for a in statements_a:
                for b in statements_b:

                    if a["time"] != b["time"]:
                        continue

                    text_a = a["statement"].lower()
                    text_b = b["statement"].lower()

                    for positive, negative in conflict_pairs:

                        if (
                            positive in text_a and negative in text_b
                        ) or (
                            negative in text_a and positive in text_b
                        ):

                            findings.append({
                                "evidence_a": first["evidence_id"],
                                "evidence_b": second["evidence_id"],
                                "time": a["time"],
                                "statement_a": a["statement"],
                                "statement_b": b["statement"],
                                "conflict_type": positive + " / " + negative
                            })

                            break

    return findings