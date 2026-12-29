from llama_index.core import VectorStoreIndex
from llama_index.core.retrievers import VectorIndexRetriever

from medrag.ingestion.embedding import create_embedding_model


def create_retriever(vector_store, similarity_top_k: int = 5):
    """Create a retriever to search relevant clinical nodes."""

    embed_model = create_embedding_model()

    index = VectorStoreIndex.from_vector_store(
        vector_store=vector_store,
        embed_model=embed_model,
    )

    retriever = VectorIndexRetriever(
        index=index,
        similarity_top_k=similarity_top_k,
    )

    return retriever


def retrieve_context(retriever, question: str):
    """Retrieve relevant clinical information for a question."""

    results = retriever.retrieve(question)
    return results