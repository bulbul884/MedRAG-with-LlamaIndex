
from unittest.mock import MagicMock, patch

from medrag.retrieval.retriever import (
    create_retriever,
    retrieve_context,
)


@patch("medrag.retrieval.retriever.VectorIndexRetriever")
@patch("medrag.retrieval.retriever.VectorStoreIndex")
@patch("medrag.retrieval.retriever.create_embedding_model")
def test_create_retriever_returns_retriever(
    mock_embedding,
    mock_index,
    mock_retriever,
):
    vector_store = MagicMock()
    embedding_model = MagicMock()
    index_instance = MagicMock()
    retriever_instance = MagicMock()

    mock_embedding.return_value = embedding_model
    mock_index.from_vector_store.return_value = index_instance
    mock_retriever.return_value = retriever_instance

    result = create_retriever(vector_store)

    mock_embedding.assert_called_once_with()

    mock_index.from_vector_store.assert_called_once_with(
        vector_store=vector_store,
        embed_model=embedding_model,
    )

    mock_retriever.assert_called_once_with(
        index=index_instance,
        similarity_top_k=5,
    )

    assert result is retriever_instance


@patch("medrag.retrieval.retriever.VectorIndexRetriever")
@patch("medrag.retrieval.retriever.VectorStoreIndex")
@patch("medrag.retrieval.retriever.create_embedding_model")
def test_create_retriever_uses_custom_top_k(
    mock_embedding,
    mock_index,
    mock_retriever,
):
    mock_index.from_vector_store.return_value = MagicMock()

    create_retriever(
        MagicMock(),
        similarity_top_k=3,
    )

    mock_retriever.assert_called_once_with(
        index=mock_index.from_vector_store.return_value,
        similarity_top_k=3,
    )


def test_retrieve_context_returns_retrieved_nodes():
    retriever = MagicMock()
    expected_results = [
        MagicMock(),
        MagicMock(),
    ]

    retriever.retrieve.return_value = expected_results

    result = retrieve_context(
        retriever,
        "What is hypertension?",
    )

    retriever.retrieve.assert_called_once_with(
        "What is hypertension?"
    )

    assert result == expected_results


def test_retrieve_context_returns_empty_list_when_no_results():
    retriever = MagicMock()
    retriever.retrieve.return_value = []

    result = retrieve_context(
        retriever,
        "What is hypertension?",
    )

    assert result == []
