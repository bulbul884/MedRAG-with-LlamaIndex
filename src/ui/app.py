
import streamlit as st
import requests
from urllib.parse import quote

API_URL = "http://127.0.0.1:8001"

st.set_page_config(
    page_title="MedRAG - Clinical Assistant",
    page_icon="🩺",
    layout="wide",
)

st.title("🩺 MedRAG")
st.subheader("Clinical Guideline Retrieval Assistant")
st.caption(
    "Upload clinical guideline PDFs and search PubMed "
    "research papers to ask questions based on their content."
)

# --------------------------------------------------
# 1. Upload Clinical Guidelines
# --------------------------------------------------

st.divider()
st.header("1. Upload Clinical Guidelines")

uploaded_file = st.file_uploader(
    "Choose a PDF document",
    type=["pdf"],
)

if st.button("Upload and Index Document", disabled=uploaded_file is None):
    with st.spinner("Uploading and indexing document..."):
        try:
            response = requests.post(
                f"{API_URL}/documents/upload",
                files={
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        "application/pdf",
                    )
                },
                timeout=300,
            )

            if response.status_code == 200:
                result = response.json()
                st.success("Document indexed successfully!")
                st.json(result)
                st.rerun()
            else:
                st.error(f"Upload failed: {response.text}")

        except requests.RequestException as error:
            st.error(f"Could not connect to MedRAG API: {error}")


# --------------------------------------------------
# 2. Document Management
# --------------------------------------------------

st.divider()
st.header("2. Manage Uploaded Documents")

try:
    response = requests.get(
        f"{API_URL}/documents",
        timeout=30,
    )

    if response.status_code == 200:
        documents = response.json().get("documents", [])

        if documents:
            st.success(f"{len(documents)} PDF document(s) found.")

            for index, document in enumerate(documents):
                filename = document["filename"]
                size_bytes = document["size_bytes"]
                size_kb = size_bytes / 1024

                with st.expander(f"📄 {filename}"):
                    st.write(f"**File size:** {size_kb:.2f} KB")

                    confirmed = st.checkbox(
                        f"I confirm that I want to delete {filename}",
                        key=f"confirm_delete_{index}",
                    )

                    if st.button(
                        "Delete Document",
                        key=f"delete_{index}",
                        disabled=not confirmed,
                    ):
                        with st.spinner(
                            "Deleting document and indexed vectors..."
                        ):
                            try:
                                encoded_filename = quote(
                                    filename,
                                    safe="",
                                )

                                delete_response = requests.delete(
                                    f"{API_URL}/documents/{encoded_filename}",
                                    timeout=60,
                                )

                                if delete_response.status_code == 200:
                                    st.success(
                                        f"Deleted successfully: {filename}"
                                    )
                                    st.rerun()
                                else:
                                    st.error(
                                        f"Deletion failed: "
                                        f"{delete_response.text}"
                                    )

                            except requests.RequestException as error:
                                st.error(
                                    f"Could not connect to MedRAG API: {error}"
                                )
        else:
            st.info("No PDF documents uploaded yet.")

    else:
        st.error(f"Could not load documents: {response.text}")

except requests.RequestException as error:
    st.error(f"Could not connect to MedRAG API: {error}")


# --------------------------------------------------
# 3. Search and Index PubMed Papers
# --------------------------------------------------

st.divider()
st.header("3. Search and Index PubMed Papers")

with st.form("pubmed_search_form"):
    pubmed_query = st.text_input(
        "Enter PubMed search query",
        value="hypertension AND blood pressure",
    )

    max_results = st.number_input(
        "Maximum number of papers",
        min_value=1,
        max_value=20,
        value=5,
        step=1,
    )

    search_submitted = st.form_submit_button(
        "Search and Index PubMed Papers"
    )

if search_submitted:
    if not pubmed_query.strip():
        st.warning("Please enter a PubMed search query.")
    else:
        with st.spinner("Searching PubMed and indexing research papers..."):
            try:
                response = requests.post(
                    f"{API_URL}/pubmed/search",
                    json={
                        "query": pubmed_query,
                        "max_results": int(max_results),
                    },
                    timeout=300,
                )

                if response.status_code == 200:
                    result = response.json()

                    st.success("PubMed search and indexing completed!")

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Papers Found",
                        result.get("papers_found", 0),
                    )

                    col2.metric(
                        "Nodes Stored in Qdrant",
                        result.get("stored_nodes", 0),
                    )

                    papers = result.get("papers", [])

                    if papers:
                        st.subheader("Research Papers")

                        for index, paper in enumerate(papers, start=1):
                            title = paper.get(
                                "title",
                                "Unknown research paper",
                            )
                            pmid = paper.get("pmid", "N/A")
                            url = paper.get("url", "")

                            with st.expander(f"{index}. {title}"):
                                st.write(f"**PMID:** {pmid}")

                                if url:
                                    st.markdown(
                                        f"[Read on PubMed]({url})"
                                    )
                    else:
                        st.info("No research papers found.")

                else:
                    st.error(
                        f"PubMed search failed: {response.text}"
                    )

            except requests.RequestException as error:
                st.error(
                    f"Could not connect to MedRAG API: {error}"
                )


# --------------------------------------------------
# 4. Ask a Clinical Question
# --------------------------------------------------

st.divider()
st.header("4. Ask a Clinical Question")

question = st.text_area(
    "Enter your question",
    placeholder=(
        "Example: What are the common symptoms mentioned "
        "in the uploaded guideline?"
    ),
    height=120,
)

if st.button("Ask MedRAG"):
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner(
            "Searching guidelines and generating answer..."
        ):
            try:
                response = requests.post(
                    f"{API_URL}/ask",
                    json={"question": question},
                    timeout=180,
                )

                if response.status_code == 200:
                    result = response.json()

                    st.subheader("Answer")
                    st.write(result.get("answer", ""))

                    # ------------------------------------------
                    # Display Sources
                    # ------------------------------------------

                    st.subheader("Sources")
                    sources = result.get("sources", [])

                    if sources:
                        for index, source in enumerate(
                            sources,
                            start=1,
                        ):
                            if isinstance(source, dict):
                                source_type = source.get("source_type")

                                if source_type == "pubmed":
                                    title = source.get(
                                        "title",
                                        "Unknown research paper",
                                    )
                                    pmid = source.get("pmid", "N/A")
                                    url = source.get("url", "")

                                    st.markdown(
                                        f"{index}. **{title}**"
                                    )
                                    st.write(f"PMID: {pmid}")

                                    if url:
                                        st.markdown(
                                            f"[Read on PubMed]({url})"
                                        )

                                elif source_type == "pdf":
                                    filename = source.get(
                                        "filename",
                                        "Unknown PDF",
                                    )
                                    page_number = source.get(
                                        "page_number"
                                    )

                                    if page_number is not None:
                                        st.markdown(
                                            f"{index}. **{filename}** — "
                                            f"Page {page_number}"
                                        )
                                    else:
                                        st.markdown(
                                            f"{index}. **{filename}**"
                                        )

                                else:
                                    st.markdown(
                                        f"{index}. **Unknown source type**"
                                    )

                            else:
                                st.markdown(f"{index}. {source}")

                    else:
                        st.info("No sources found.")

                else:
                    st.error(
                        f"Request failed: {response.text}"
                    )

            except requests.RequestException as error:
                st.error(
                    f"Could not connect to MedRAG API: {error}"
                )


# --------------------------------------------------
# Footer
# --------------------------------------------------

st.divider()
st.caption(
    "MedRAG is an educational information tool, "
    "not a substitute for professional medical advice."
)
