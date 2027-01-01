
import logging
import os

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from medrag.core.service import rag_service


logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="MedRAG API",
    description="Clinical Guideline Retrieval Augmented Generation API",
    version="1.2.0",
)

cors_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:8501,http://127.0.0.1:8501",
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in cors_origins
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuestionRequest(BaseModel):
    question: str


class PubMedRequest(BaseModel):
    query: str = Field(min_length=1)
    max_results: int = Field(default=5, ge=1, le=20)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "MedRAG API",
    }


@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported.",
        )

    content = await file.read()

    try:
        return rag_service.ingest_document(file.filename, content)
    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        logging.exception("Document ingestion failed")
        raise HTTPException(
            status_code=500,
            detail="Document ingestion failed.",
        )


@app.get("/documents")
def list_documents():
    try:
        return {
            "documents": rag_service.list_documents()
        }
    except Exception:
        logging.exception("Document listing failed")
        raise HTTPException(
            status_code=500,
            detail="Could not list documents.",
        )


@app.delete("/documents/{filename}")
def delete_document(filename: str):
    try:
        return rag_service.delete_document(filename)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception:
        logging.exception("Document deletion failed")
        raise HTTPException(
            status_code=500,
            detail="Document deletion failed.",
        )


@app.post("/pubmed/search")
def search_pubmed(request: PubMedRequest):
    try:
        return rag_service.ingest_pubmed(
            query=request.query,
            max_results=request.max_results,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        logging.exception("PubMed ingestion failed")
        raise HTTPException(
            status_code=500,
            detail="PubMed search and ingestion failed.",
        )


@app.get("/pubmed")
def list_pubmed_papers():
    try:
        return {
            "papers": rag_service.list_pubmed_papers()
        }
    except Exception:
        logging.exception("PubMed listing failed")
        raise HTTPException(
            status_code=500,
            detail="Could not list PubMed papers.",
        )


@app.delete("/pubmed/{pmid}")
def delete_pubmed_paper(pmid: str):
    try:
        return rag_service.delete_pubmed_paper(pmid)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception:
        logging.exception("PubMed deletion failed")
        raise HTTPException(
            status_code=500,
            detail="PubMed paper deletion failed.",
        )


@app.post("/ask")
def ask_question(request: QuestionRequest):
    try:
        result = rag_service.ask_question(request.question)

        if not result["allowed"]:
            raise HTTPException(
                status_code=400,
                detail=result["reason"],
            )

        return result

    except HTTPException:
        raise
    except Exception:
        logging.exception("Question processing failed")
        raise HTTPException(
            status_code=500,
            detail="Question processing failed.",
        )
