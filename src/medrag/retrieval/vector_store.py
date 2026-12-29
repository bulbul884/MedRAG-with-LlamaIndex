
from pathlib import Path

from qdrant_client import QdrantClient, models
from llama_index.vector_stores.qdrant import QdrantVectorStore

from medrag.config import QDRANT_DB_DIR


COLLECTION_NAME = "medrag_guidelines_pages"


def create_vector_store():
    """Create a local Qdrant vector store."""

    db_path = Path(QDRANT_DB_DIR)
    db_path.mkdir(parents=True, exist_ok=True)

    client = QdrantClient(path=str(db_path))

    vector_store = QdrantVectorStore(
        client=client,
        collection_name=COLLECTION_NAME,
    )

    return client, vector_store


def store_nodes(nodes, vector_store, embed_model):
    """Generate embeddings and store nodes in Qdrant."""

    for node in nodes:
        node.embedding = embed_model.get_text_embedding(node.text)

    vector_store.add(nodes)

    return len(nodes)


def delete_nodes_by_source(client: QdrantClient, filename: str) -> None:
    """Delete only the Qdrant nodes belonging to a specific PDF."""

    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="source",
                        match=models.MatchValue(value=filename),
                    )
                ]
            )
        ),
        wait=True,
    )


def list_pubmed_records(client: QdrantClient) -> list[dict]:
    """List unique PubMed research papers stored in Qdrant."""

    papers = {}
    offset = None

    while True:
        records, next_offset = client.scroll(
            collection_name=COLLECTION_NAME,
            scroll_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="source_type",
                        match=models.MatchValue(value="pubmed"),
                    )
                ]
            ),
            limit=100,
            offset=offset,
            with_payload=True,
            with_vectors=False,
        )

        for record in records:
            payload = record.payload or {}
            pmid = payload.get("pmid")

            if pmid is None:
                continue

            normalized_pmid = str(pmid).strip()

            if not normalized_pmid:
                continue

            papers[normalized_pmid] = {
                "pmid": normalized_pmid,
                "title": payload.get("title", "Unknown title"),
                "url": payload.get(
                    "source",
                    payload.get("url", ""),
                ),
            }

        if next_offset is None:
            break

        offset = next_offset

    return list(papers.values())


def delete_nodes_by_pmid(
    client: QdrantClient,
    pmid: str,
) -> int:
    """Delete all PubMed nodes matching a PMID, regardless of stored type."""

    target_pmid = str(pmid).strip()

    if not target_pmid:
        return 0

    point_ids = []
    offset = None

    while True:
        records, next_offset = client.scroll(
            collection_name=COLLECTION_NAME,
            scroll_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="source_type",
                        match=models.MatchValue(value="pubmed"),
                    )
                ]
            ),
            limit=100,
            offset=offset,
            with_payload=True,
            with_vectors=False,
        )

        for record in records:
            payload = record.payload or {}
            stored_pmid = payload.get("pmid")

            if (
                stored_pmid is not None
                and str(stored_pmid).strip() == target_pmid
            ):
                point_ids.append(record.id)

        if next_offset is None:
            break

        offset = next_offset

    if not point_ids:
        return 0

    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=models.PointIdsList(points=point_ids),
        wait=True,
    )

    return len(point_ids)
