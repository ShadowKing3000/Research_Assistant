from pathlib import Path
import uuid

import streamlit as st

from compare_rag import compare
from src.research_assistant.research_graph import research_graph
from src.research_assistant.ui_ingestion import ingest_uploaded_pdf


PROJECT_ROOT = Path(__file__).resolve().parent
PDF_DIR = PROJECT_ROOT / "data" / "pdfs"
EXTRACTED_DIR = PROJECT_ROOT / "data" / "extracted_text"
REPORTS_DIR = PROJECT_ROOT / "reports"


st.set_page_config(
    page_title="Research Assistant",
    page_icon="📚",
    layout="wide",
)


st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
        }

        div[data-testid="stSidebar"] {
            background-color: #0f172a;
            color: #e2e8f0;
        }

        div[data-testid="stSidebar"] h1,
        div[data-testid="stSidebar"] h2,
        div[data-testid="stSidebar"] h3 {
            color: #38bdf8;
        }

        div[data-testid="stMetric"] {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            padding: 12px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())


def list_ingested_documents() -> list[dict]:
    """
    List documents that have saved PDFs and completed chunk files.
    """
    documents = []

    if not PDF_DIR.exists() or not EXTRACTED_DIR.exists():
        return documents

    for pdf_path in sorted(PDF_DIR.glob("*")):
        if not pdf_path.is_file():
            continue

        if "_" not in pdf_path.name:
            continue

        document_id, original_name = pdf_path.name.split("_", 1)

        if len(document_id) != 16:
            continue

        chunk_files = list(
            EXTRACTED_DIR.glob(f"{document_id}_*_chunks.json")
        )

        if not chunk_files:
            continue

        uses_ocr = any(
            "_with_ocr_chunks.json" in chunk_path.name
            for chunk_path in chunk_files
        )

        documents.append(
            {
                "document_id": document_id,
                "paper_title": Path(original_name).stem,
                "pdf_file": pdf_path.name,
                "uses_ocr": uses_ocr,
                "chunk_files": len(chunk_files),
            }
        )

    return sorted(
        documents,
        key=lambda item: item["paper_title"].lower(),
    )


def document_label(document: dict) -> str:
    return f"{document['paper_title']} ({document['document_id']})"


with st.sidebar:
    st.title("Research Assistant")
    st.caption(
        "Local PDF RAG with citations, visual retrieval, "
        "comparison, and reports."
    )

    st.divider()

    st.markdown("### Local models")
    st.markdown("- Generation: `llama3.2`")
    st.markdown("- Embeddings: `nomic-embed-text`")

    st.divider()

    st.markdown("### Session")
    st.caption("LangGraph thread ID")
    st.code(st.session_state.thread_id)

    if st.button("New assistant session"):
        st.session_state.thread_id = str(uuid.uuid4())
        st.rerun()

    st.divider()

    if st.session_state.get("last_document_id"):
        st.markdown("### Last ingested paper")
        st.code(st.session_state.last_document_id)


upload_tab, library_tab, ask_tab, compare_tab, visual_tab, reports_tab = st.tabs(
    [
        "Upload paper",
        "Library",
        "Ask assistant",
        "Compare papers",
        "Visual evidence",
        "Reports",
    ]
)


# --------------------------------------------------
# UPLOAD TAB
# --------------------------------------------------
with upload_tab:
    st.header("Add a research paper")

    uploaded_pdf = st.file_uploader(
        "Upload a research-paper PDF",
        type=["pdf"],
        help=(
            "The paper will be extracted, chunked, embedded, "
            "and added to the local vector database."
        ),
    )

    use_ocr = st.checkbox(
        "Use OCR for sparse or image-heavy pages",
        value=False,
        help=(
            "Useful for scanned papers, tables, figures, and pages "
            "where normal text extraction is incomplete."
        ),
    )

    if uploaded_pdf is not None:
        st.info(
            f"Selected: {uploaded_pdf.name} "
            f"({uploaded_pdf.size / 1024 / 1024:.2f} MB)"
        )

        if st.button("Ingest and index paper", type="primary"):
            try:
                with st.spinner(
                    "Extracting text, chunking pages, creating embeddings, "
                    "and indexing the paper..."
                ):
                    result = ingest_uploaded_pdf(
                        uploaded_file=uploaded_pdf,
                        use_ocr=use_ocr,
                    )

                st.session_state.last_document_id = result.document_id
                st.session_state.last_paper_name = uploaded_pdf.name

                st.success("Paper is ready for RAG search and comparison.")

                st.code(
                    f"Document ID: {result.document_id}\n"
                    f"Saved PDF: {result.pdf_path}\n"
                    f"Chunks: {result.chunk_path}"
                )

                st.info(
                    "You can now use this document ID in the Ask assistant "
                    "and Compare papers tabs."
                )

                with st.expander("Pipeline logs"):
                    for index, log in enumerate(result.logs, start=1):
                        st.text_area(
                            f"Step {index} output",
                            value=log,
                            height=180,
                            key=f"ingestion_log_{index}",
                        )

            except Exception as error:
                st.error("The paper could not be indexed.")
                st.exception(error)


# --------------------------------------------------
# LIBRARY TAB
# --------------------------------------------------
with library_tab:
    st.header("Ingested documents")

    st.caption(
        "Documents listed here have saved PDFs and completed chunk files. "
        "If ingestion finished successfully, they are available for RAG search."
    )

    documents = list_ingested_documents()

    if st.button("Refresh library"):
        st.rerun()

    if not documents:
        st.info(
            "No ingested documents found yet. "
            "Upload a paper in the Upload paper tab."
        )
    else:
        table_rows = [
            {
                "Document ID": document["document_id"],
                "Paper": document["paper_title"],
                "OCR": "Yes" if document["uses_ocr"] else "No",
                "Chunk files": document["chunk_files"],
                "PDF file": document["pdf_file"],
            }
            for document in documents
        ]

        st.dataframe(table_rows, use_container_width=True)

        st.subheader("Document IDs")

        for document in documents:
            st.code(
                f"{document['document_id']}  # {document['paper_title']}"
            )


# --------------------------------------------------
# ASK TAB
# --------------------------------------------------
with ask_tab:
    st.header("Ask assistant")

    question = st.text_area(
        "Research question",
        placeholder=(
            "What hyperparameters does Dreamer use for training?"
        ),
    )

    documents = list_ingested_documents()

    document_options = ["All indexed papers"] + [
        document_label(document)
        for document in documents
    ]

    selected_document = st.selectbox(
        "Document filter",
        options=document_options,
        index=0,
        disabled=not documents,
        help=(
            "Choose a specific paper to avoid answers being contaminated "
            "by other indexed papers."
        ),
    )

    document_id = None

    if selected_document != "All indexed papers":
        for document in documents:
            if document_label(document) == selected_document:
                document_id = document["document_id"]
                break

    with st.expander("Manual document ID override"):
        manual_document_id = st.text_input(
            "Manual document ID",
            placeholder="If filled, this overrides the dropdown above.",
        )

    if manual_document_id.strip():
        document_id = manual_document_id.strip()

    if document_id:
        st.caption(f"Filtering retrieval by document ID: `{document_id}`")
    else:
        st.caption("Searching all indexed papers.")

    if st.button("Retrieve and answer", type="primary"):
        if not question.strip():
            st.warning("Enter a research question.")
        else:
            try:
                with st.spinner(
                    "Retrieving evidence and generating answer..."
                ):
                    result = research_graph.invoke(
                        {
                            "question": question,
                            "document_id": document_id or None,
                            "evidence": [],
                            "answer": "",
                            "citations": [],
                            "uncertainty": "",
                            "error": None,
                        },
                        config={
                            "configurable": {
                                "thread_id": st.session_state.thread_id,
                            }
                        },
                    )

                if result.get("error"):
                    st.error(result["error"])
                else:
                    st.subheader("Answer")
                    answer_text = result.get("answer", "")

                    # Catch "None" or empty answers and show a warning instead
                    if answer_text.strip().lower() in ["none", "null", ""]:
                        st.warning("The model could not find the answer in the retrieved text.")
                        st.info(f"**Missing Info:** {result.get('uncertainty', 'No information available.')}")
                    else:
                        st.write(answer_text)

                    st.subheader("Uncertainty")
                    st.write(result.get("uncertainty", ""))

                    with st.expander("Retrieved evidence"):
                        evidence = result.get("evidence", [])

                        if not evidence:
                            st.info("No evidence was retrieved.")
                        else:
                            for index, item in enumerate(evidence, start=1):
                                st.markdown(
                                    f"**Evidence {index}** — "
                                    f"{item.get('paper_title', 'Unknown')} — "
                                    f"page {item.get('page_start', '?')}"
                                )
                                st.text(item.get("text", "")[:1200])
                                st.divider()

                    st.subheader("Sources")

                    evidence = result.get("evidence", [])

                    for citation in result.get("citations", []):
                        try:
                            citation_index = int(
                                citation.strip("[]")[1:]
                            ) - 1

                            if 0 <= citation_index < len(evidence):
                                source = evidence[citation_index]

                                st.markdown(
                                    f"**{citation}** "
                                    f"{source.get('paper_title', 'Unknown')} — "
                                    f"page {source.get('page_start', '?')}"
                                )
                            else:
                                st.markdown(f"- {citation}")

                        except Exception:
                            st.markdown(f"- {citation}")

            except Exception as error:
                st.error("The assistant could not complete the request.")
                st.exception(error)


# --------------------------------------------------
# COMPARE TAB
# --------------------------------------------------
with compare_tab:
    st.header("Compare papers")

    question = st.text_area(
        "Comparison question",
        placeholder=(
            "How do these papers differ in methodology "
            "and evaluation setup?"
        ),
        key="comparison_question",
    )

    documents = list_ingested_documents()

    document_options = [
        document_label(document)
        for document in documents
    ]

    selected_documents = st.multiselect(
        "Choose at least two documents",
        options=document_options,
        disabled=not documents,
        help="Select the papers you want to compare.",
    )

    selected_ids = [
        document["document_id"]
        for document in documents
        if document_label(document) in selected_documents
    ]

    if selected_ids:
        st.caption(f"Selected document IDs: {', '.join(selected_ids)}")

    with st.expander("Manual document IDs"):
        manual_ids_text = st.text_input(
            "Document IDs, separated by commas",
            key="comparison_ids_manual",
            placeholder=(
                "If filled, this overrides the multiselect above."
            ),
        )

    if st.button("Compare papers", type="primary"):
        manual_ids = [
            item.strip()
            for item in manual_ids_text.split(",")
            if item.strip()
        ]

        if manual_ids:
            selected_ids = manual_ids

        if not question.strip():
            st.warning("Enter a comparison question.")
        elif len(selected_ids) < 2:
            st.warning("Choose at least two documents.")
        else:
            try:
                with st.spinner("Comparing retrieved evidence..."):
                    result, evidence = compare(question, selected_ids)

                st.subheader("Comparison")
                st.write(result.get("comparison", ""))

                for heading, key in [
                    ("Agreements", "agreements"),
                    ("Differences", "differences"),
                    ("Limitations", "limitations"),
                ]:
                    st.subheader(heading)

                    for item in result.get(key, []):
                        st.markdown(f"- {item}")

                st.subheader("Retrieved sources")

                for item in evidence:
                    st.markdown(
                        f"- **{item.get('paper_title', 'Unknown')}**, "
                        f"page {item.get('page_start', '?')}"
                    )

            except Exception as error:
                st.error("Comparison failed.")
                st.exception(error)


# --------------------------------------------------
# VISUAL TAB
# --------------------------------------------------
with visual_tab:
    st.header("Visual evidence")

    visual_query = st.text_input(
        "Find tables, graphs, diagrams, or figures",
        placeholder="benchmark score comparison table",
    )

    if st.button("Search visuals", type="primary"):
        if not visual_query.strip():
            st.warning("Enter a visual search query.")
        else:
            try:
                from search_visuals import search_visual_pages

                matches = search_visual_pages(visual_query)

            except Exception as error:
                st.error(f"Visual search unavailable: {error}")
                matches = []

            if not matches:
                st.info("No visual pages found or indexed.")
            else:
                for match in matches:
                    st.subheader(
                        f"{match.get('paper_title', 'Unknown')} — "
                        f"page {match.get('page_number', '?')}"
                    )

                    image_path = match.get("image_path")

                    if image_path and Path(str(image_path)).exists():
                        st.image(str(image_path))
                    else:
                        st.warning(f"Image not found: {image_path}")

                    st.caption(
                        f"Visual similarity distance: "
                        f"{match.get('distance', 0):.4f}"
                    )


# --------------------------------------------------
# REPORTS TAB
# --------------------------------------------------
with reports_tab:
    st.header("Reports")

    if REPORTS_DIR.exists():
        report_files = sorted(
            REPORTS_DIR.glob("*.md"),
            reverse=True,
        )
    else:
        report_files = []

    if not report_files:
        st.info("No reports generated yet.")

    for report_path in report_files:
        st.subheader(report_path.name)

        report_content = report_path.read_text(
            encoding="utf-8"
        )

        with st.expander("Preview report"):
            st.markdown(report_content)

        st.download_button(
            "Download Markdown report",
            data=report_content,
            file_name=report_path.name,
            mime="text/markdown",
            key=str(report_path),
        )