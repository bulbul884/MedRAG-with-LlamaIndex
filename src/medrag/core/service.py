from qdrant_client import models

from medrag.core.source_manager import save_pdf, list_pdfs, delete_pdf

from medrag.ingestion.pipeline import process_pdf_with_metadata
from medrag.ingestion.node_builder import build_nodes, build_pubmed_nodes
from medrag.ingestion.pubmed_reader import search_pubmed
from medrag.ingestion.embedding import create_embedding_model

from medrag.retrieval.vector_store import (
    create_vector_store,
    store_nodes,
    delete_nodes_by_source,
    list_pubmed_records,
    delete_nodes_by_pmid,
)

from medrag.retrieval.retriever import create_retriever, retrieve_context

from medrag.generation.llm import generate_response

from medrag.safety.input_guardrail import check_input
from medrag.safety.output_guardrail import check_output


class RAGService:
    """Coordinate ingestion, retrieval, generation, and safety."""

    def ingest_document(self, filename: str, content: bytes) -> dict:
        pdf_path = save_pdf(filename, content)
        chunks = process_pdf_with_metadata(pdf_path)
        nodes = build_nodes(chunks, source=pdf_path.name)

        embed_model = create_embedding_model()
        client, vector_store = create_vector_store()

        try:
            stored_count = store_nodes(nodes, vector_store, embed_model)
        finally:
            client.close()

        return {
            "filename": pdf_path.name,
            "chunks": len(chunks),
            "stored_nodes": stored_count,
        }

    def ingest_pubmed(self, query: str, max_results: int = 5) -> dict:
        documents = search_pubmed(query, max_results)

        if not documents:
            return {
                "query": query,
                "papers_found": 0,
                "stored_nodes": 0,
                "message": "No papers with abstracts found.",
            }

        nodes = build_pubmed_nodes(documents)

        embed_model = create_embedding_model()
        client, vector_store = create_vector_store()

        try:
            stored_count = store_nodes(nodes, vector_store, embed_model)
        finally:
            client.close()

        return {
            "query": query,
            "papers_found": len(documents),
            "stored_nodes": stored_count,
            "papers": [
                {
                    "title": doc.metadata.get("title"),
                    "pmid": doc.metadata.get("pmid"),
                    "url": doc.metadata.get("url"),
                }
                for doc in documents
            ],
        }

    def list_pubmed_papers(self) -> list[dict]:
        client, _ = create_vector_store()

        try:
            return list_pubmed_records(client)
        finally:
            client.close()

    def delete_pubmed_paper(self, pmid: str) -> dict:
        """Delete a PubMed paper and verify its indexed vectors are removed."""

        target_pmid = str(pmid).strip()

        if not target_pmid:
            raise ValueError("PMID cannot be empty.")

        client, _ = create_vector_store()

        try:
            deleted_count = delete_nodes_by_pmid(client, target_pmid)

            if deleted_count == 0:
                raise FileNotFoundError("PubMed paper not found.")

            remaining = client.scroll(
                collection_name="medrag_guidelines_pages",
                scroll_filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="source_type",
                            match=models.MatchValue(value="pubmed"),
                        )
                    ]
                ),
                limit=1000,
                with_payload=True,
                with_vectors=False,
            )[0]

            still_exists = any(
                str((point.payload or {}).get("pmid", "")).strip()
                == target_pmid
                for point in remaining
            )

            if still_exists:
                raise RuntimeError("PubMed deletion verification failed.")

        finally:
            client.close()

        return {
            "pmid": target_pmid,
            "deleted": True,
            "deleted_nodes": deleted_count,
            "message": "PubMed paper and its indexed vectors deleted successfully.",
        }

    def list_documents(self) -> list[dict]:
        documents = []

        for pdf_path in list_pdfs():
            documents.append({
                "filename": pdf_path.name,
                "size_bytes": pdf_path.stat().st_size,
            })

        return documents

    def delete_document(self, filename: str) -> dict:
        available_files = {
            pdf_path.name: pdf_path
            for pdf_path in list_pdfs()
        }

        if filename not in available_files:
            raise FileNotFoundError("Document not found.")

        client, _ = create_vector_store()

        try:
            delete_nodes_by_source(client, filename)
        finally:
            client.close()

        deleted = delete_pdf(filename)

        if not deleted:
            raise FileNotFoundError("PDF file could not be deleted.")

        return {
            "filename": filename,
            "deleted": True,
            "message": "Document and its indexed vectors deleted successfully.",
        }

    def ask_question(self, question: str) -> dict:
        input_check = check_input(question)

        if not input_check["allowed"]:
            return {
                "answer": "",
                "sources": [],
                "allowed": False,
                "reason": input_check["reason"],
            }

        client, vector_store = create_vector_store()

        try:
            retriever = create_retriever(vector_store)
            results = retrieve_context(retriever, question)
        finally:
            client.close()

        if not results:
            return {
                "answer": "No relevant clinical information was found.",
                "sources": [],
                "allowed": True,
                "reason": "No relevant context found.",
            }

        context_parts = []
        sources = []

        for result in results:
            node = result.node

            source = node.metadata.get("source", "Unknown source")
            page_number = node.metadata.get("page_number")
            printed_page_number = node.metadata.get("printed_page_number", "")
            source_type = node.metadata.get("source_type", "pdf")

            if source_type == "pubmed":
                context_parts.append(
                    f"[Source: PubMed | PMID: {node.metadata.get('pmid')} "
                    f"| Title: {node.metadata.get('title')}]\n"
                    f"{node.text}"
                )

                source_item = {
                    "source_type": "pubmed",
                    "title": node.metadata.get("title"),
                    "pmid": node.metadata.get("pmid"),
                    "url": source,
                }

            else:
                context_parts.append(
                    f"[Source: {source}, Printed Page: {printed_page_number or page_number}]\n"
                    f"{node.text}"
                )

                source_item = {
                    "source_type": "pdf",
                    "filename": source,
                    "page_number": page_number,
                    "printed_page_number": printed_page_number,
                }

            if source_item not in sources:
                sources.append(source_item)

        context = "\n\n".join(context_parts)

        prompt = f"""
You are a clinical guideline information assistant.

Use ONLY the provided clinical context.

Rules:
- Do not invent medical facts.
- Do not diagnose or prescribe medication.
- If context does not contain the answer, say so.
- Encourage consultation with a qualified healthcare professional.
- Mention PDF source and printed page number when using PDF information.
- Mention paper title and PMID when using PubMed information.
- Never invent or guess a source or page number.

Clinical Context:
{context}

User Question:
{question}

Answer:
"""

        generated_answer = generate_response(prompt)
        output_check = check_output(generated_answer)

        return {
            "answer": output_check["answer"],
            "sources": sources,
            "allowed": output_check["allowed"],
            "reason": output_check["reason"],
        }


rag_service = RAGService()