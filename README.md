# MedRAG with LlamaIndex: Clinical Guideline RAG from Ingestion to Deployment

## Project Overview

MedRAG is a Retrieval-Augmented Generation (RAG) application that answers questions using information retrieved from clinical guideline PDFs and research papers indexed from PubMed.

It combines document ingestion, text processing, vector embeddings, semantic retrieval, and Large Language Model (LLM) generation to produce context-grounded responses.

## Key Features

- **PDF Ingestion:** Upload and process clinical guideline PDFs.
- **PubMed Integration:** Search and ingest research papers using PubMed.
- **Text Processing:** Extract document content and split it into overlapping chunks.
- **Embeddings:** Generate vector embeddings using FastEmbed.
- **Vector Database:** Store and manage document vectors using local Qdrant.
- **Semantic Retrieval:** Retrieve relevant clinical information using vector similarity.
- **LLM Generation:** Generate answers using Groq-hosted LLMs.
- **Safety Guardrails:** Validate user inputs and generated responses.
- **Printed Page Citations:** Display physical PDF page references and printed page numbers in retrieved sources.
- **REST API:** Expose application functionality through FastAPI.
- **Web Interface:** Interact with the application through Streamlit.
- **Automated Tests:** Validate core functionality using Pytest.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| RAG Framework | LlamaIndex |
| LLM Provider | Groq |
| LLM Model | openai/gpt-oss-20b |
| Embeddings | FastEmbed |
| Embedding Model | BAAI/bge-small-en-v1.5 |
| Vector Database | Qdrant |
| Backend | FastAPI |
| Frontend | Streamlit |
| PDF Processing | PyMuPDF |
| Research Paper Source | PubMed |
| Configuration | Pydantic Settings |
| Testing | Pytest |
| Dependency Management | uv |

## Architecture

```text
             Clinical PDF / PubMed
                      |
                      v
              Document Ingestion
                      |
                      v
             Text Extraction
                      |
                      v
              Text Chunking
                      |
                      v
             Embedding Model
                      |
                      v
                Qdrant DB
                      |
                      v
              Semantic Retrieval
                      |
                      v
                Context + Query
                      |
                      v
                 Groq LLM
                      |
                      v
              Output Guardrails
                      |
                      v
                Final Answer

       FastAPI Backend <--> Streamlit UI
```

## Project Structure

```text
My_MedRAG/
|
|-- src/
|   |-- medrag/
|   |   |-- api/
|   |   |   `-- main.py
|   |   |-- core/
|   |   |   |-- projects.py
|   |   |   |-- service.py
|   |   |   |-- settings.py
|   |   |   `-- source_manager.py
|   |   |-- generation/
|   |   |   `-- llm.py
|   |   |-- ingestion/
|   |   |   |-- chunker.py
|   |   |   |-- embedding.py
|   |   |   |-- node_builder.py
|   |   |   |-- pdf_reader.py
|   |   |   |-- pipeline.py
|   |   |   `-- pubmed_reader.py
|   |   |-- retrieval/
|   |   |   |-- retriever.py
|   |   |   `-- vector_store.py
|   |   |-- safety/
|   |   |   |-- input_guardrail.py
|   |   |   `-- output_guardrail.py
|   |   `-- config.py
|   |
|   `-- ui/
|       `-- app.py
|
|-- tests/
|-- data/
|-- eval/
|-- docs/
|-- deploy/
|-- scripts/
|-- .env.example
|-- .gitignore
|-- pyproject.toml
|-- uv.lock
`-- README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/bulbul884/MedRAG-with-LlamaIndex.git
cd MedRAG-with-LlamaIndex
```

### 2. Install dependencies

Install uv if it is not already installed, then run:

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file using the example configuration:

```powershell
Copy-Item .env.example .env
```

Add your Groq API key to `.env`:

```env
GROQ_API_KEY=your_groq_api_key
EMBEDDING_MODEL=BAAI/bge-small-en-v1.5
QDRANT_PATH=./qdrant_db
APP_ENV=development
```

Keep your actual `.env` file private. Never commit API keys.

### 4. Start the FastAPI backend

```bash
uv run uvicorn medrag.api.main:app --reload --port 8001
```

API documentation:

`http://127.0.0.1:8001/docs`

### 5. Start the Streamlit frontend

Open another terminal in the project directory:

```bash
uv run streamlit run src/ui/app.py
```

Open:

`http://localhost:8501`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/documents/upload` | Upload a clinical PDF |
| GET | `/documents` | List uploaded documents |
| DELETE | `/documents/{filename}` | Delete a document |
| POST | `/pubmed/search` | Search PubMed |
| GET | `/pubmed` | List ingested PubMed papers |
| DELETE | `/pubmed/{pmid}` | Delete a PubMed paper |
| POST | `/ask` | Ask a question using RAG |

## Testing

Run the automated test suite:

```bash
python -m pytest -v
```

The current test suite contains 66 passing tests.

## Safety Disclaimer

MedRAG is an educational and research-oriented project. Its generated responses are not a substitute for professional medical judgment, diagnosis, or treatment.

Always verify clinical information against authoritative sources and consult qualified healthcare professionals for medical decisions.

## Future Improvements

- RAG retrieval and generation evaluation.
- Cloud deployment and production hosting.
- CI/CD automation.
- Improved observability and logging.
- Additional integration and end-to-end tests.

## Author

**Bulbul Singh**

- GitHub: https://github.com/bulbul884
- LinkedIn: https://www.linkedin.com/in/bulbul-singh-69832a310/




