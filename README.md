# MedRAG with LlamaIndex: Clinical Guideline RAG from Ingestion to Deployment

A Retrieval-Augmented Generation (RAG) application that allows users to query clinical guidelines and research papers using natural language. MedRAG combines document ingestion, semantic search, LLM-powered answer generation, and safety guardrails to provide context-grounded responses with source references.

## Live Application

- **Live Streamlit App:** https://medrag-clinical-guidelines.streamlit.app/
- **Production API:** https://medrag-with-llamaindex-7pw3.onrender.com
- **API Documentation (Swagger):** https://medrag-with-llamaindex-7pw3.onrender.com/docs

## Project Overview

MedRAG is designed to make clinical guideline information easier to search and understand. Users can upload PDF documents, search PubMed research papers, and ask questions in natural language.

The application retrieves relevant document content and uses a Large Language Model (LLM) to generate context-aware responses while applying safety checks to reduce potentially unsafe medical guidance.

## Key Features

- **PDF Ingestion:** Upload and process clinical guideline PDFs.
- **PubMed Integration:** Search and ingest research papers using PubMed.
- **Document Processing:** Extract text, split documents into overlapping chunks, and preserve metadata.
- **Duplicate Detection:** Detect duplicate PDF uploads using content hashing.
- **Embeddings:** Generate vector embeddings using FastEmbed.
- **Multiple Vector Databases:** Supports local Qdrant and cloud-hosted Weaviate.
- **Semantic Retrieval:** Retrieve relevant clinical information using vector similarity.
- **LLM Integration:** Generate responses using Groq.
- **Safety Guardrails:** Apply input checks and output safety validation.
- **Source References:** Provide document and printed-page references for retrieved information.
- **REST API:** Expose application functionality through FastAPI.
- **Interactive UI:** Provide a Streamlit interface for document management and question answering.
- **Automated Testing:** Test core ingestion, retrieval, API, and application functionality.

## Tech Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| RAG Framework | LlamaIndex |
| LLM Provider | Groq |
| LLM Model | `openai/gpt-oss-20b` |
| Embedding Model | `BAAI/bge-small-en-v1.5` |
| Embedding Framework | FastEmbed |
| Vector Databases | Qdrant, Weaviate Cloud |
| Backend | FastAPI |
| Frontend | Streamlit |
| PDF Processing | PyMuPDF |
| Research Paper Source | PubMed |
| Configuration | Pydantic Settings |
| Testing | Pytest |
| Dependency Management | uv |
| Backend Deployment | Render |
| Frontend Deployment | Streamlit Community Cloud |

## Architecture

```mermaid
flowchart TD
    A[Clinical PDF Documents] --> B[Document Ingestion]
    P[PubMed Research Papers] --> B

    B --> C[Text Extraction]
    C --> D[Chunking and Metadata]
    D --> E[FastEmbed Embeddings]

    E --> F{Vector Database}
    F --> G[Qdrant - Local]
    F --> H[Weaviate Cloud - Production]

    G --> I[Semantic Retrieval]
    H --> I

    I --> J[Groq LLM]
    J --> K[Safety Guardrails]
    K --> L[Grounded Answer with Sources]

    M[Streamlit UI] <--> N[FastAPI Backend]
    N --> B
    N --> I
    N --> L
```

## Project Structure

```text
My_MedRAG/
│
├── src/
│   ├── medrag/
│   │   ├── api/
│   │   ├── core/
│   │   ├── generation/
│   │   ├── ingestion/
│   │   ├── retrieval/
│   │   └── ...
│   │
│   └── ui/
│       └── app.py
│
├── tests/
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/bulbul884/MedRAG-with-LlamaIndex.git
cd MedRAG-with-LlamaIndex
```

### 2. Install Dependencies

Install [uv](https://docs.astral.sh/uv/) if it is not already installed.

```bash
uv sync
```

### 3. Configure Environment Variables

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Update `.env` with your configuration:

```env
# LLM Configuration
GROQ_API_KEY=your_groq_api_key

# Optional OpenAI Configuration
OPENAI_API_KEY=

# Embedding Configuration
EMBEDDING_MODEL=BAAI/bge-small-en-v1.5

# Vector Database Configuration
VECTOR_DB=qdrant
QDRANT_PATH=./qdrant_db

# Weaviate Cloud Configuration
WEAVIATE_URL=
WEAVIATE_API_KEY=

# Application Configuration
APP_ENV=development
```

**Vector database configuration:**

- For local development, use `VECTOR_DB=qdrant`.
- For Weaviate Cloud, set `VECTOR_DB=weaviate` and provide your `WEAVIATE_URL` and `WEAVIATE_API_KEY`.

You need a Groq API key to generate LLM responses.

### 4. Run the FastAPI Backend

```bash
uv run uvicorn medrag.api.main:app --reload --port 8001
```

API documentation:

```text
http://localhost:8001/docs
```

### 5. Run the Streamlit Frontend

Open another terminal:

```bash
uv run streamlit run src/ui/app.py
```

The application will be available at:

```text
http://localhost:8501
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API health |
| POST | `/documents/upload` | Upload a clinical PDF |
| GET | `/documents` | List ingested PDF documents |
| DELETE | `/documents/{filename}` | Delete a PDF document |
| POST | `/pubmed/search` | Search and ingest PubMed papers |
| GET | `/pubmed` | List ingested PubMed papers |
| DELETE | `/pubmed/{pmid}` | Delete a PubMed paper |
| POST | `/ask` | Ask a question using RAG |

## Testing

Run the automated test suite:

```bash
python -m pytest -v
```

**Latest verified result:** 71 tests passed.

## Safety Disclaimer

MedRAG is an educational and research-oriented application. It is intended to help users retrieve and understand information from clinical guidelines and research papers.

It is not a substitute for professional medical advice, diagnosis, or treatment. Always consult a qualified healthcare professional for medical decisions.

## Future Improvements

- Improve retrieval quality through systematic evaluation.
- Expand integration and end-to-end test coverage.
- Add application monitoring and observability.
- Further improve citation accuracy and answer evaluation.

## Author

**Bulbul Singh**

- GitHub: https://github.com/bulbul884
- LinkedIn: https://www.linkedin.com/in/bulbul-singh-69832a310/
