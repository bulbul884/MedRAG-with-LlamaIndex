
import pytest
import pymupdf as fitz

from unittest.mock import Mock, patch

from medrag.ingestion.pdf_reader import (
    extract_pages_from_pdf,
    extract_text_from_pdf,
)
from medrag.ingestion.pubmed_reader import search_pubmed


# -------------------------
# PDF READER TESTS
# -------------------------

def test_extract_text_from_pdf(tmp_path):
    pdf_path = tmp_path / "sample.pdf"

    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 50), "Hypertension is high blood pressure.")
    doc.save(pdf_path)
    doc.close()

    result = extract_text_from_pdf(pdf_path)

    assert "Hypertension is high blood pressure." in result


def test_extract_pages_returns_page_numbers(tmp_path):
    pdf_path = tmp_path / "sample.pdf"

    doc = fitz.open()
    doc.new_page().insert_text((50, 50), "First page.")
    doc.new_page().insert_text((50, 50), "Second page.")
    doc.save(pdf_path)
    doc.close()

    result = extract_pages_from_pdf(pdf_path)

    assert len(result) == 2
    assert result[0]["page_number"] == 1
    assert result[1]["page_number"] == 2


def test_missing_pdf_raises_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        extract_pages_from_pdf(tmp_path / "missing.pdf")


def test_non_pdf_file_raises_error(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Not a PDF")

    with pytest.raises(ValueError):
        extract_pages_from_pdf(file_path)


# -------------------------
# PUBMED READER TESTS
# -------------------------

def test_empty_pubmed_query_raises_error():
    with pytest.raises(ValueError):
        search_pubmed("")


def test_invalid_pubmed_max_results_raises_error():
    with pytest.raises(ValueError):
        search_pubmed("hypertension", max_results=0)


@patch("medrag.ingestion.pubmed_reader.requests")
def test_pubmed_returns_empty_when_no_results(mock_requests):
    response = Mock()
    response.json.return_value = {
        "esearchresult": {"idlist": []}
    }
    response.raise_for_status = Mock()

    mock_requests.get.return_value = response

    result = search_pubmed("hypertension")

    assert result == []
    assert mock_requests.get.call_count == 1


@patch("medrag.ingestion.pubmed_reader.requests")
def test_pubmed_parses_research_paper(mock_requests):
    search_response = Mock()
    search_response.json.return_value = {
        "esearchresult": {"idlist": ["12345678"]}
    }
    search_response.raise_for_status = Mock()

    fetch_response = Mock()
    fetch_response.content = b"""
    <PubmedArticleSet>
      <PubmedArticle>
        <MedlineCitation>
          <PMID>12345678</PMID>
          <Article>
            <ArticleTitle>Hypertension Research</ArticleTitle>
            <Abstract>
              <AbstractText Label="BACKGROUND">
                High blood pressure is a health concern.
              </AbstractText>
            </Abstract>
            <Journal>
              <Title>Medical Journal</Title>
            </Journal>
          </Article>
        </MedlineCitation>
      </PubmedArticle>
    </PubmedArticleSet>
    """
    fetch_response.raise_for_status = Mock()

    mock_requests.get.side_effect = [
        search_response,
        fetch_response,
    ]

    result = search_pubmed("hypertension")

    assert len(result) == 1
    assert result[0].metadata["pmid"] == "12345678"
    assert result[0].metadata["title"] == "Hypertension Research"
    assert "High blood pressure" in result[0].text
    assert result[0].metadata["journal"] == "Medical Journal"
