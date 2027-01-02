
from pathlib import Path

import weaviate
from weaviate.classes.config import Configure, DataType, Property

from qdrant_client import QdrantClient, models
from llama_index.vector_stores.qdrant import QdrantVectorStore
from llama_index.vector_stores.weaviate import WeaviateVectorStore

from medrag.config import QDRANT_DB_DIR
from medrag.core.settings import settings


COLLECTION_NAME = "medrag_guidelines_pages"
WEAVIATE_COLLECTION_NAME = "MedRAGGuidelines"

BATCH_SIZE = 16


def create_vector_store():
    """Create the configured vector database and vector store."""

    backend = settings.vector_db.strip().lower()

    if backend == "qdrant":
        db_path = Path(QDRANT_DB_DIR)
        db_path.mkdir(parents=True, exist_ok=True)

        client = QdrantClient(path=str(db_path))

        vector_store = QdrantVectorStore(
            client=client,
            collection_name=COLLECTION_NAME,
        )

        return client, vector_store

    if backend == "weaviate":
        if not settings.weaviate_url or not settings.weaviate_api_key:
            raise ValueError(
                "WEAVIATE_URL and WEAVIATE_API_KEY must be configured."
            )

        client = weaviate.connect_to_weaviate_cloud(
            cluster_url=settings.weaviate_url,
            auth_credentials=weaviate.auth.AuthApiKey(
                settings.weaviate_api_key
            ),
        )

        try:
            if not client.collections.exists(WEAVIATE_COLLECTION_NAME):
                client.collections.create(
                    name=WEAVIATE_COLLECTION_NAME,
                    properties=[
                        Property(
                            name="text",
                            data_type=DataType.TEXT,
                        ),
                        Property(
                            name="ref_doc_id",
                            data_type=DataType.TEXT,
                        ),
                        Property(
                            name="node_info",
                            data_type=DataType.TEXT,
                        ),
                        Property(
                            name="relationships",
                            data_type=DataType.TEXT,
                        ),
                    ],
                    vectorizer_config=Configure.Vectorizer.none(),
                    vector_index_config=Configure.VectorIndex.hfresh(),
                )

            vector_store = WeaviateVectorStore(
                weaviate_client=client,
                index_name=WEAVIATE_COLLECTION_NAME,
            )

        except Exception:
            client.close()
            raise

        return client, vector_store

    raise ValueError(
        f"Unsupported vector database: {backend}"
    )


def store_nodes(
    nodes,
    vector_store,
    embed_model,
    batch_size: int = BATCH_SIZE,
):
    """Generate embeddings and store nodes in small batches."""

    if not nodes:
        return 0

    if batch_size <= 0:
        raise ValueError("batch_size must be greater than zero.")

    stored_count = 0

    for start in range(0, len(nodes), batch_size):
        batch = nodes[start:start + batch_size]
        texts = [node.text for node in batch]

        if hasattr(embed_model, "get_text_embedding_batch"):
            embeddings = embed_model.get_text_embedding_batch(texts)
        else:
            embeddings = [
                embed_model.get_text_embedding(text)
                for text in texts
            ]

        if len(embeddings) != len(batch):
            raise ValueError(
                "Embedding count does not match node count."
            )

        for node, embedding in zip(batch, embeddings):
            node.embedding = embedding

        vector_store.add(batch)

        stored_count += len(batch)

        del embeddings
        del texts
        del batch

    return stored_count


def _get_weaviate_collection(client):
    """Get the MedRAG collection from Weaviate."""

    return client.collections.get(WEAVIATE_COLLECTION_NAME)


def _weaviate_records(client):
    """Iterate over stored Weaviate objects."""

    collection = _get_weaviate_collection(client)

    return collection.iterator(return_properties=True)


def delete_nodes_by_source(client, filename: str) -> int:
    """Delete PDF nodes belonging to a specific source."""

    if settings.vector_db.strip().lower() == "qdrant":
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
        return 0

    ids_to_delete = []

    for record in _weaviate_records(client):
        properties = record.properties or {}

        if (
            properties.get("source_type") == "pdf"
            and properties.get("source") == filename
        ):
            ids_to_delete.append(record.uuid)

    collection = _get_weaviate_collection(client)

    for record_id in ids_to_delete:
        collection.data.delete_by_id(record_id)

    return len(ids_to_delete)


def list_pdf_records(client) -> list[dict]:
    """List PDF sources and their indexed chunk counts."""

    documents = {}

    if settings.vector_db.strip().lower() == "qdrant":
        offset = None

        while True:
            records, next_offset = client.scroll(
                collection_name=COLLECTION_NAME,
                scroll_filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="source_type",
                            match=models.MatchValue(value="pdf"),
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
                source = payload.get("source")

                if not source:
                    continue

                if source not in documents:
                    documents[source] = {
                        "filename": source,
                        "chunks": 0,
                    }

                documents[source]["chunks"] += 1

            if next_offset is None:
                break

            offset = next_offset

        return list(documents.values())

    for record in _weaviate_records(client):
        payload = record.properties or {}

        if payload.get("source_type") != "pdf":
            continue

        source = payload.get("source")

        if not source:
            continue

        if source not in documents:
            documents[source] = {
                "filename": source,
                "chunks": 0,
            }

        documents[source]["chunks"] += 1

    return list(documents.values())


def list_pubmed_records(client) -> list[dict]:
    """List unique PubMed papers from the configured database."""

    papers = {}

    if settings.vector_db.strip().lower() == "qdrant":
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

                if normalized_pmid:
                    papers[normalized_pmid] = {
                        "pmid": normalized_pmid,
                        "title": payload.get(
                            "title", "Unknown title"
                        ),
                        "url": payload.get(
                            "source",
                            payload.get("url", ""),
                        ),
                    }

            if next_offset is None:
                break

            offset = next_offset

        return list(papers.values())

    for record in _weaviate_records(client):
        payload = record.properties or {}

        if payload.get("source_type") != "pubmed":
            continue

        pmid = payload.get("pmid")

        if pmid is None:
            continue

        normalized_pmid = str(pmid).strip()

        if normalized_pmid:
            papers[normalized_pmid] = {
                "pmid": normalized_pmid,
                "title": payload.get(
                    "title", "Unknown title"
                ),
                "url": payload.get(
                    "source",
                    payload.get("url", ""),
                ),
            }

    return list(papers.values())


def delete_nodes_by_pmid(client, pmid: str) -> int:
    """Delete all PubMed nodes matching a PMID."""

    target_pmid = str(pmid).strip()

    if not target_pmid:
        return 0

    if settings.vector_db.strip().lower() == "qdrant":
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
            points_selector=models.PointIdsList(
                points=point_ids
            ),
            wait=True,
        )

        return len(point_ids)

    ids_to_delete = []

    for record in _weaviate_records(client):
        payload = record.properties or {}

        if (
            payload.get("source_type") == "pubmed"
            and str(payload.get("pmid", "")).strip() == target_pmid
        ):
            ids_to_delete.append(record.uuid)

    collection = _get_weaviate_collection(client)

    for record_id in ids_to_delete:
        collection.data.delete_by_id(record_id)

    return len(ids_to_delete)
