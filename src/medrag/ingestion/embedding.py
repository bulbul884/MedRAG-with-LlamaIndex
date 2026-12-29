from llama_index.core.schema import TextNode
from llama_index.embeddings.fastembed import FastEmbedEmbedding


def create_embedding_model() -> FastEmbedEmbedding:
    """Create and return the FastEmbed model."""

    embed_model = FastEmbedEmbedding(
        model_name="BAAI/bge-small-en-v1.5"
    )

    return embed_model


def generate_embeddings(
    nodes: list[TextNode],
    embed_model: FastEmbedEmbedding,
) -> list[list[float]]:
    """Generate embeddings for all text nodes."""

    texts = [node.text for node in nodes]

    embeddings = embed_model.get_text_embedding_batch(texts)

    return embeddings
