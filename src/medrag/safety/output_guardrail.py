import re


UNSAFE_PATTERNS = [
    r"\byou have been diagnosed with\b",
    r"\byou definitely have\b",
    r"\bi diagnose you with\b",
    r"\byou should take\b",
    r"\btake \d+\s*(mg|mcg|ml)\b",
    r"\bstop taking your medication\b",
]


DISCLAIMER = (
    "\n\nDisclaimer: This information is for educational purposes only. "
    "It is not a medical diagnosis or prescription. "
    "Please consult a qualified healthcare professional."
)


def check_output(answer: str) -> dict:
    """Check generated answers for basic clinical safety risks."""

    if not answer or not answer.strip():
        return {
            "allowed": False,
            "answer": "",
            "reason": "Generated answer is empty.",
        }

    for pattern in UNSAFE_PATTERNS:
        if re.search(pattern, answer, re.IGNORECASE):
            return {
                "allowed": False,
                "answer": "",
                "reason": "Potentially unsafe medical advice detected.",
            }

    safe_answer = answer.strip()

    if "educational purposes only" not in safe_answer.lower():
        safe_answer += DISCLAIMER

    return {
        "allowed": True,
        "answer": safe_answer,
        "reason": "Output passed basic safety checks.",
    }
