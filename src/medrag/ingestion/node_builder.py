
from llama_index.core.schema import TextNode


def build_nodes(
    chunks: list[dict],
    source: str,
    content_hash: str = "",
) -> list[TextNode]:
    """Convert PDF chunks into LlamaIndex nodes."""

    nodes = []

    for index, chunk in enumerate(chunks, start=1):
        text = chunk.get("text", "").strip()

        if not text:
            continue

        node = TextNode(
            text=text,
            metadata={
                "source": source,
                "content_hash": content_hash,
                "chunk_id": index,
                "page_number": chunk["page_number"],
                "printed_page_number": chunk.get(
                    "printed_page_number", ""
                ),
                "source_type": "pdf",
            },
        )

        nodes.append(node)

    return nodes


def build_pubmed_nodes(documents: list) -> list[TextNode]:
    """Convert PubMed documents into LlamaIndex nodes."""

    nodes = []

    for index, document in enumerate(documents, start=1):
        metadata = document.metadata
        text = (document.text or "").strip()

        if not text:
            continue

        node = TextNode(
            text=text,
            metadata={
                "source": metadata.get("url", "PubMed"),
                "chunk_id": index,
                "source_type": "pubmed",
                "pmid": metadata.get("pmid", ""),
                "title": metadata.get("title", ""),
                "journal": metadata.get("journal", ""),
                "publication_date": metadata.get(
                    "publication_date", ""
                ),
            },
        )

        nodes.append(node)

    return nodes
