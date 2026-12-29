from llama_index.llms.groq import Groq

from medrag.core.settings import settings


def create_llm() -> Groq:
    """Create and return the Groq language model."""

    if not settings.groq_api_key:
        raise ValueError("GROQ_API_KEY is missing. Check your .env file.")

    llm = Groq(
        model="openai/gpt-oss-20b",
        api_key=settings.groq_api_key,
        temperature=0.1,
    )

    return llm


def generate_response(prompt: str) -> str:
    """Generate a response using the Groq language model."""

    llm = create_llm()
    response = llm.complete(prompt)

    return response.text
