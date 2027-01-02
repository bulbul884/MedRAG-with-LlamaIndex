
import pytest
from types import SimpleNamespace

from qdrant_client import QdrantClient, models
from llama_index.core.schema import TextNode

from medrag.retrieval.vector_store import (
    COLLECTION_NAME,
    create_vector_store,
    store_nodes,
    delete_nodes_by_source,
    list_pubmed_records,
    delete_nodes_by_pmid,
    find_pdf_by_hash,
)


@pytest.fixture
def qdrant_client(tmp_path):
    """Create an isolated temporary Qdrant collection."""

    client = QdrantClient(path=str(tmp_path / "test_qdrant"))

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=models.VectorParams(
            size=3,
            distance=models.Distance.COSINE,
        ),
    )

    yield client
    client.close()


def insert_point(client, point_id, payload):
    """Insert a test point into Qdrant."""

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            models.PointStruct(
                id=point_id,
                vector=[0.1, 0.2, 0.3],
                payload=payload,
            )
        ],
        wait=True,
    )


def test_create_vector_store_creates_local_database(tmp_path, monkeypatch):
    db_path = tmp_path / "local_qdrant"

    monkeypatch.setattr(
        "medrag.retrieval.vector_store.QDRANT_DB_DIR",
        db_path,
    )

    client, vector_store = create_vector_store()

    try:
        assert db_path.exists()
        assert isinstance(client, QdrantClient)
        assert vector_store is not None
    finally:
        client.close()


def test_store_nodes_generates_embeddings_and_stores_nodes(tmp_path, monkeypatch):
    db_path = tmp_path / "store_test"

    monkeypatch.setattr(
        "medrag.retrieval.vector_store.QDRANT_DB_DIR",
        db_path,
    )

    class FakeEmbeddingModel:
        def get_text_embedding(self, text):
            return [0.1, 0.2, 0.3]

    client, vector_store = create_vector_store()

    try:
        nodes = [
            TextNode(text="Hypertension is high blood pressure.")
        ]

        result = store_nodes(
            nodes,
            vector_store,
            FakeEmbeddingModel(),
        )

        assert result == 1
        assert nodes[0].embedding == [0.1, 0.2, 0.3]
        assert client.count(
            collection_name=COLLECTION_NAME
        ).count == 1
    finally:
        client.close()


def test_delete_nodes_by_source_deletes_only_matching_pdf(qdrant_client):
    insert_point(
        qdrant_client,
        1,
        {"source": "guideline.pdf", "source_type": "pdf"},
    )
    insert_point(
        qdrant_client,
        2,
        {"source": "another.pdf", "source_type": "pdf"},
    )

    delete_nodes_by_source(qdrant_client, "guideline.pdf")

    remaining = qdrant_client.count(
        collection_name=COLLECTION_NAME
    ).count

    assert remaining == 1


def test_list_pubmed_records_returns_unique_papers(qdrant_client):
    insert_point(
        qdrant_client,
        1,
        {
            "source_type": "pubmed",
            "pmid": "12345",
            "title": "Hypertension Research",
            "source": "https://pubmed.ncbi.nlm.nih.gov/12345/",
        },
    )
    insert_point(
        qdrant_client,
        2,
        {
            "source_type": "pubmed",
            "pmid": "12345",
            "title": "Hypertension Research",
            "source": "https://pubmed.ncbi.nlm.nih.gov/12345/",
        },
    )
    insert_point(
        qdrant_client,
        3,
        {
            "source_type": "pubmed",
            "pmid": "67890",
            "title": "Blood Pressure Study",
            "source": "https://pubmed.ncbi.nlm.nih.gov/67890/",
        },
    )

    result = list_pubmed_records(qdrant_client)

    assert len(result) == 2
    assert {paper["pmid"] for paper in result} == {"12345", "67890"}


def test_list_pubmed_records_skips_missing_or_empty_pmid(qdrant_client):
    insert_point(
        qdrant_client,
        1,
        {"source_type": "pubmed", "title": "Missing PMID"},
    )
    insert_point(
        qdrant_client,
        2,
        {"source_type": "pubmed", "pmid": "   "},
    )

    result = list_pubmed_records(qdrant_client)

    assert result == []


def test_delete_nodes_by_pmid_deletes_all_matching_pubmed_nodes(qdrant_client):
    insert_point(
        qdrant_client,
        1,
        {"source_type": "pubmed", "pmid": "12345"},
    )
    insert_point(
        qdrant_client,
        2,
        {"source_type": "pubmed", "pmid": " 12345 "},
    )
    insert_point(
        qdrant_client,
        3,
        {"source_type": "pdf", "pmid": "12345"},
    )

    deleted = delete_nodes_by_pmid(qdrant_client, "12345")

    assert deleted == 2
    assert qdrant_client.count(
        collection_name=COLLECTION_NAME
    ).count == 1


def test_delete_nodes_by_pmid_returns_zero_for_empty_pmid(qdrant_client):
    deleted = delete_nodes_by_pmid(qdrant_client, "   ")

    assert deleted == 0


def test_find_pdf_by_hash_returns_matching_filename(qdrant_client):
    content_hash = "a" * 64

    insert_point(
        qdrant_client,
        1,
        {
            "source": "guideline.pdf",
            "source_type": "pdf",
            "content_hash": content_hash,
        },
    )

    result = find_pdf_by_hash(qdrant_client, content_hash.upper())

    assert result == "guideline.pdf"


def test_find_pdf_by_hash_returns_none_when_not_found(qdrant_client):
    insert_point(
        qdrant_client,
        1,
        {
            "source": "guideline.pdf",
            "source_type": "pdf",
            "content_hash": "b" * 64,
        },
    )

    result = find_pdf_by_hash(qdrant_client, "c" * 64)

    assert result is None



def test_find_pdf_by_hash_uses_weaviate_filters(monkeypatch):
    """Find a matching PDF using Weaviate filters."""

    class FakeQuery:
        def fetch_objects(self, **kwargs):
            assert kwargs["limit"] == 1
            assert kwargs["return_properties"] == ["source"]
            assert kwargs["filters"] is not None

            return SimpleNamespace(
                objects=[
                    SimpleNamespace(
                        properties={"source": "guideline.pdf"}
                    )
                ]
            )

    fake_collection = SimpleNamespace(query=FakeQuery())

    monkeypatch.setattr(
        "medrag.retrieval.vector_store._get_weaviate_collection",
        lambda client: fake_collection,
    )

    result = find_pdf_by_hash(object(), "a" * 64)

    assert result == "guideline.pdf"


def test_find_pdf_by_hash_returns_none_for_missing_weaviate_record(
    monkeypatch,
):
    """Return None when Weaviate has no matching PDF."""

    class FakeQuery:
        def fetch_objects(self, **kwargs):
            assert kwargs["filters"] is not None
            return SimpleNamespace(objects=[])

    fake_collection = SimpleNamespace(query=FakeQuery())

    monkeypatch.setattr(
        "medrag.retrieval.vector_store._get_weaviate_collection",
        lambda client: fake_collection,
    )

    result = find_pdf_by_hash(object(), "b" * 64)

    assert result is None
