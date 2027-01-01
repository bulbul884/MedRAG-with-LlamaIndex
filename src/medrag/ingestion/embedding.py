
from functools import lru_cache

from llama_index.core.schema import TextNode
from llama_index.embeddings.fastembed import FastEmbedEmbedding


@lru_cache(maxsize=1)
def create_embedding_model() -> FastEmbedEmbedding:
    """Create and reuse a single FastEmbed model instance."""

    return FastEmbedEmbedding(
        model_name="BAAI/bge-small-en-v1.5"
    )


def generate_embeddings(
    nodes: list[TextNode],
    embed_model: FastEmbedEmbedding,
) -> list[list[float]]:
    """Generate embeddings for all text nodes."""

    if not nodes:
        return []

    texts = [node.text for node in nodes]

    embeddings = embed_model.get_text_embedding_batch(texts)

    return embeddings
