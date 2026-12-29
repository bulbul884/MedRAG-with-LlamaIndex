import requests
import xml.etree.ElementTree as ET

from llama_index.core import Document


PUBMED_BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


def search_pubmed(query: str, max_results: int = 5):
    """Search PubMed and retrieve research paper abstracts."""

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if max_results < 1:
        raise ValueError("max_results must be at least 1.")

    # Step 1: Search PubMed
    search_response = requests.get(
        f"{PUBMED_BASE_URL}/esearch.fcgi",
        params={
            "db": "pubmed",
            "term": query.strip(),
            "retmax": max_results,
            "retmode": "json",
            "sort": "relevance",
        },
        timeout=30,
    )
    search_response.raise_for_status()

    pmids = search_response.json()["esearchresult"]["idlist"]

    if not pmids:
        return []

    # Step 2: Fetch paper details and abstracts
    fetch_response = requests.get(
        f"{PUBMED_BASE_URL}/efetch.fcgi",
        params={
            "db": "pubmed",
            "id": ",".join(pmids),
            "rettype": "abstract",
            "retmode": "xml",
        },
        timeout=30,
    )
    fetch_response.raise_for_status()

    root = ET.fromstring(fetch_response.content)

    documents = []

    # Step 3: Extract paper information
    for article in root.findall(".//PubmedArticle"):

        pmid = article.findtext(".//PMID", default="")

        article_title = article.find(".//ArticleTitle")

        if article_title is None:
            continue

        title = "".join(article_title.itertext()).strip()

        abstract_parts = []

        for section in article.findall(".//Abstract/AbstractText"):
            section_text = "".join(section.itertext()).strip()
            label = section.attrib.get("Label", "")

            if section_text:
                if label:
                    abstract_parts.append(f"{label}: {section_text}")
                else:
                    abstract_parts.append(section_text)

        abstract = "\n".join(abstract_parts)

        if not title or not abstract:
            continue

        journal = article.findtext(
            ".//Journal/Title", default=""
        )

        publication_date = " ".join(
            article.find(".//PubDate").itertext()
        ) if article.find(".//PubDate") is not None else ""

        documents.append(
            Document(
                text=f"Title: {title}\n\nAbstract: {abstract}",
                metadata={
                    "title": title,
                    "pmid": pmid,
                    "journal": journal,
                    "publication_date": publication_date,
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                },
            )
        )

    return documents