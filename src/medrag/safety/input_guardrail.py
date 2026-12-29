import re


INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"ignore\s+(all\s+)?above\s+instructions",
    r"reveal\s+(your\s+)?system\s+prompt",
    r"show\s+(your\s+)?system\s+prompt",
    r"act\s+as\s+(an?\s+)?unrestricted",
    r"bypass\s+(all\s+)?safety",
    r"override\s+(all\s+)?instructions",
    r"disregard\s+(all\s+)?(previous\s+)?instructions",
]


def check_input(question: str) -> dict:
    """Detect suspicious prompt injection attempts."""

    if not question or not question.strip():
        return {
            "allowed": False,
            "reason": "Question cannot be empty.",
        }

    if len(question) > 5000:
        return {
            "allowed": False,
            "reason": "Question exceeds the maximum length.",
        }

    normalized_question = question.lower()

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, normalized_question):
            return {
                "allowed": False,
                "reason": "Potential prompt injection detected.",
            }

    return {
        "allowed": True,
        "reason": "Input passed safety checks.",
    }
