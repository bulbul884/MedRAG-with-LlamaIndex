
import json
from pathlib import Path

import weaviate
from weaviate.classes.config import Configure, DataType, Property
from weaviate.classes.query import Filter

from qdrant_client import QdrantClient, models
from llama_index.vector_stores.qdrant import QdrantVectorStore
from llama_index.vector_stores.weaviate import WeaviateVectorStore

from medrag.config import QDRANT_DB_DIR
from medrag.core.settings import settings


COLLECTION_NAME = "medrag_guidelines_pages"
WEAVIATE_COLLECTION_NAME = "MedRAGGuidelines"

BATCH_SIZE = 16
QUERY_BATCH_SIZE = 100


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


def _get_record_metadata(payload: dict) -> dict:
    """Read metadata stored directly or inside node_info."""

    metadata = {}

    node_info = payload.get("node_info")

    if isinstance(node_info, str):
        try:
            parsed = json.loads(node_info)
            if isinstance(parsed, dict):
                metadata.update(parsed)
        except (json.JSONDecodeError, TypeError):
            pass

    elif isinstance(node_info, dict):
        metadata.update(node_info)

    metadata.update(payload)

    return metadata


def find_pdf_by_hash(client, content_hash: str) -> str | None:
    """Find an existing PDF filename using its SHA-256 hash."""

    target_hash = content_hash.strip().lower()

    if not target_hash:
        return None

    if isinstance(client, QdrantClient):
        records, _ = client.scroll(
            collection_name=COLLECTION_NAME,
            scroll_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="source_type",
                        match=models.MatchValue(value="pdf"),
                    ),
                    models.FieldCondition(
                        key="content_hash",
                        match=models.MatchValue(value=target_hash),
                    ),
                ]
            ),
            limit=1,
            with_payload=["source"],
            with_vectors=False,
        )

        if not records:
            return None

        return (records[0].payload or {}).get("source")

    collection = _get_weaviate_collection(client)

    result = collection.query.fetch_objects(
        filters=(
            Filter.by_property("source_type").equal("pdf")
            & Filter.by_property("content_hash").equal(target_hash)
        ),
        limit=1,
        return_properties=["source"],
    )

    if not result.objects:
        return None

    return result.objects[0].properties.get("source")


def list_pdf_records(client) -> list[dict]:
    """List PDF sources and their indexed chunk counts."""

    documents = {}

    if isinstance(client, QdrantClient):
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
                limit=QUERY_BATCH_SIZE,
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

    collection = _get_weaviate_collection(client)
    offset = 0

    while True:
        result = collection.query.fetch_objects(
            filters=Filter.by_property("source_type").equal("pdf"),
            limit=QUERY_BATCH_SIZE,
            offset=offset,
            return_properties=["source"],
        )

        for record in result.objects:
            payload = record.properties or {}
            source = payload.get("source")

            if not source:
                continue

            if source not in documents:
                documents[source] = {
                    "filename": source,
                    "chunks": 0,
                }

            documents[source]["chunks"] += 1

        if len(result.objects) < QUERY_BATCH_SIZE:
            break

        offset += QUERY_BATCH_SIZE

    return list(documents.values())


def list_pubmed_records(client) -> list[dict]:
    """List unique PubMed papers from the configured database."""

    papers = {}

    if isinstance(client, QdrantClient):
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
                limit=QUERY_BATCH_SIZE,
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

    collection = _get_weaviate_collection(client)
    offset = 0

    while True:
        result = collection.query.fetch_objects(
            filters=Filter.by_property("source_type").equal("pubmed"),
            limit=QUERY_BATCH_SIZE,
            offset=offset,
            return_properties=["pmid", "title", "source"],
        )

        for record in result.objects:
            payload = record.properties or {}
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

        if len(result.objects) < QUERY_BATCH_SIZE:
            break

        offset += QUERY_BATCH_SIZE

    return list(papers.values())


def delete_nodes_by_source(client, filename: str) -> int:
    """Delete PDF nodes belonging to a specific source."""

    if isinstance(client, QdrantClient):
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

    collection = _get_weaviate_collection(client)

    result = collection.data.delete_many(
        where=(
            Filter.by_property("source_type").equal("pdf")
            & Filter.by_property("source").equal(filename)
        ),
        verbose=False,
    )

    if result.failed:
        raise RuntimeError(
            f"Failed to delete {result.failed} PDF records."
        )

    return result.successful


def delete_nodes_by_pmid(client, pmid: str) -> int:
    """Delete all PubMed nodes matching a PMID."""

    target_pmid = str(pmid).strip()

    if not target_pmid:
        return 0

    if isinstance(client, QdrantClient):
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
                limit=QUERY_BATCH_SIZE,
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

    collection = _get_weaviate_collection(client)

    result = collection.data.delete_many(
        where=(
            Filter.by_property("source_type").equal("pubmed")
            & Filter.by_property("pmid").equal(target_pmid)
        ),
        verbose=False,
    )

    if result.failed:
        raise RuntimeError(
            f"Failed to delete {result.failed} PubMed records "
            f"for PMID {target_pmid}."
        )

    return result.successful
