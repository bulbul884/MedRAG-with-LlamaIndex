
from llama_index.core import Document
from llama_index.core.schema import TextNode

from medrag.ingestion.node_builder import (
    build_nodes,
    build_pubmed_nodes,
)


# -------------------------
# PDF NODE BUILDER TESTS
# -------------------------

def test_build_nodes_returns_text_nodes():
    chunks = [
        {
            "text": "Hypertension is high blood pressure.",
            "page_number": 1,
        }
    ]

    result = build_nodes(chunks, "guideline.pdf")

    assert len(result) == 1
    assert isinstance(result[0], TextNode)


def test_build_nodes_preserves_text_and_metadata():
    chunks = [
        {
            "text": "First page content.",
            "page_number": 2,
        },
        {
            "text": "Second page content.",
            "page_number": 3,
        },
    ]

    result = build_nodes(chunks, "guideline.pdf")

    assert result[0].text == "First page content."
    assert result[0].metadata["source"] == "guideline.pdf"
    assert result[0].metadata["chunk_id"] == 1
    assert result[0].metadata["page_number"] == 2
    assert result[0].metadata["source_type"] == "pdf"

    assert result[1].text == "Second page content."
    assert result[1].metadata["chunk_id"] == 2
    assert result[1].metadata["page_number"] == 3


def test_build_nodes_returns_empty_list_for_empty_chunks():
    result = build_nodes([], "guideline.pdf")

    assert result == []


# -------------------------
# PUBMED NODE BUILDER TESTS
# -------------------------

def test_build_pubmed_nodes_returns_text_nodes():
    documents = [
        Document(
            text="High blood pressure is a health concern.",
            metadata={
                "pmid": "12345678",
                "title": "Hypertension Research",
                "journal": "Medical Journal",
                "publication_date": "2024",
                "url": "https://pubmed.ncbi.nlm.nih.gov/12345678/",
            },
        )
    ]

    result = build_pubmed_nodes(documents)

    assert len(result) == 1
    assert isinstance(result[0], TextNode)


def test_build_pubmed_nodes_preserves_metadata():
    documents = [
        Document(
            text="Hypertension research abstract.",
            metadata={
                "pmid": "12345678",
                "title": "Hypertension Research",
                "journal": "Medical Journal",
                "publication_date": "2024",
                "url": "https://pubmed.ncbi.nlm.nih.gov/12345678/",
            },
        )
    ]

    result = build_pubmed_nodes(documents)

    node = result[0]

    assert node.text == "Hypertension research abstract."
    assert node.metadata["source"] == (
        "https://pubmed.ncbi.nlm.nih.gov/12345678/"
    )
    assert node.metadata["source_type"] == "pubmed"
    assert node.metadata["pmid"] == "12345678"
    assert node.metadata["title"] == "Hypertension Research"
    assert node.metadata["journal"] == "Medical Journal"
    assert node.metadata["publication_date"] == "2024"
    assert node.metadata["chunk_id"] == 1


def test_build_pubmed_nodes_handles_missing_metadata():
    documents = [
        Document(
            text="Research abstract.",
            metadata={},
        )
    ]

    result = build_pubmed_nodes(documents)

    assert len(result) == 1
    assert result[0].metadata["source"] == "PubMed"
    assert result[0].metadata["pmid"] == ""
    assert result[0].metadata["title"] == ""
    assert result[0].metadata["journal"] == ""
    assert result[0].metadata["publication_date"] == ""


def test_build_pubmed_nodes_returns_empty_list():
    result = build_pubmed_nodes([])

    assert result == []
