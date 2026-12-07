from pathlib import Path

import streamlit as st

from compare_rag import compare
from search_visuals import search_visual_pages
from src.research_assistant.research_graph import research_graph
from src.research_assistant.ui_ingestion import ingest_uploaded_pdf
from src.research_assistant.library import list_ingested_documents


st.set_page_config(
    page_title="Research Assistant",
    page_icon="📚",
    layout="wide",
)

st.title("Research Assistant")
st.caption(
    "Local PDF RAG with citations, visual retrieval, "
    "comparison, and reports."
)


def document_label(doc: dict) -> str:
    return f"{doc['paper_title']} ({doc['document_id']})"


def selected_document_id(
    selected_label: str,
    documents: list[dict],
) -> str | None:
    if selected_label == "All indexed papers":
        return None

    for doc in documents:
        if document_label(doc) == selected_label:
            return doc["document_id"]

    return None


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

                st.success(
                    "Paper is ready for RAG search and comparison."
                )

                st.code(
                    f"Document ID: {result.document_id}\n"
                    f"Saved PDF: {result.pdf_path}\n"
                    f"Chunks: {result.chunk_path}"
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
        "Documents listed here have completed chunking. "
        "If ingestion finished successfully, they are available for RAG search."
    )

    st.button("Refresh list")

    documents = list_ingested_documents()

    if not documents:
        st.info(
            "No ingested documents found yet. "
            "Upload a paper in the Upload paper tab."
        )
    else:
        table_documents = [
            {
                "Document ID": doc["document_id"],
                "Paper": doc["paper_title"],
                "Chunks": doc.get("chunk_count", 0),
                "OCR": "Yes" if doc.get("uses_ocr") else "No",
                "PDF file": doc.get("pdf_file") or "",
                "Chunk file": doc.get("chunk_file") or "",
            }
            for doc in documents
        ]

        st.dataframe(table_documents, use_container_width=True)

        st.subheader("Document IDs")
        st.caption(
            "You can copy these IDs manually if you prefer, "
            "but the Ask and Compare tabs now support selection directly."
        )

        for doc in documents:
            st.code(
                f"{doc['document_id']}  # {doc['paper_title']}"
            )


# --------------------------------------------------
# ASK TAB
# --------------------------------------------------
with ask_tab:
    question = st.text_area(
        "Research question",
        placeholder=(
            "What hyperparameters does Dreamer use for training?"
        ),
    )

    documents = list_ingested_documents()
    document_id = None
    manual_id = ""

    if documents:
        document_options = ["All indexed papers"] + [
            document_label(doc)
            for doc in documents
        ]

        selected_document = st.selectbox(
            "Document filter",
            options=document_options,
            index=0,
            help=(
                "Choose a specific paper to avoid answers being contaminated "
                "by other indexed papers."
            ),
        )

        document_id = selected_document_id(
            selected_document,
            documents,
        )
    else:
        st.info(
            "No ingested documents found. "
            "Upload a paper first."
        )

    with st.expander("Manual document ID override"):
        manual_id = st.text_input(
            "Manual document ID",
            placeholder="If filled, this overrides the dropdown above.",
        )

    if manual_id.strip():
        document_id = manual_id.strip()

    if st.button("Retrieve and answer", type="primary"):
        if not question.strip():
            st.warning("Enter a research question.")
        else:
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
                            "thread_id": "streamlit-session",
                        }
                    },
                )

            if result["error"]:
                st.error(result["error"])
            else:
                st.subheader("Answer")
                st.write(result["answer"])

                st.subheader("Uncertainty")
                st.write(result["uncertainty"])

                st.subheader("Sources")
                for citation in result["citations"]:
                    index = int(citation.strip("[]")[1:]) - 1

                    if 0 <= index < len(result["evidence"]):
                        source = result["evidence"][index]
                        st.markdown(
                            f"**{citation}** "
                            f"{source['paper_title']} — "
                            f"page {source['page_start']}"
                        )


# --------------------------------------------------
# COMPARE TAB
# --------------------------------------------------
with compare_tab:
    question = st.text_area(
        "Comparison question",
        placeholder=(
            "How do these papers differ in methodology "
            "and evaluation setup?"
        ),
        key="comparison_question",
    )

    documents = list_ingested_documents()
    selected_ids = []

    if documents:
        document_options = [
            document_label(doc)
            for doc in documents
        ]

        selected_documents = st.multiselect(
            "Choose at least two documents",
            options=document_options,
            help=(
                "Select the papers you want to compare. "
                "No need to remember document IDs."
            ),
        )

        selected_ids = [
            doc["document_id"]
            for doc in documents
            if document_label(doc) in selected_documents
        ]

        if selected_ids:
            st.caption(
                f"Selected document IDs: {', '.join(selected_ids)}"
            )
    else:
        st.info(
            "No ingested documents found. "
            "Upload at least two papers first."
        )

    with st.expander("Manual document IDs"):
        manual_ids_text = st.text_input(
            "Document IDs, separated by commas",
            key="comparison_ids_manual",
            placeholder=(
                "If filled, this overrides the multiselect above."
            ),
        )

    if st.button("Compare papers"):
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
            with st.spinner("Comparing retrieved evidence..."):
                result, evidence = compare(question, selected_ids)

            st.subheader("Comparison")
            st.write(result["comparison"])

            for heading, key in [
                ("Agreements", "agreements"),
                ("Differences", "differences"),
                ("Limitations", "limitations"),
            ]:
                st.subheader(heading)
                for item in result[key]:
                    st.markdown(f"- {item}")

            st.subheader("Retrieved sources")
            for item in evidence:
                st.markdown(
                    f"- **{item['paper_title']}**, "
                    f"page {item['page_start']}"
                )


# --------------------------------------------------
# VISUAL TAB
# --------------------------------------------------
with visual_tab:
    visual_query = st.text_input(
        "Find tables, graphs, diagrams, or figures",
        placeholder="benchmark score comparison table",
    )

    if st.button("Search visuals"):
        matches = search_visual_pages(visual_query)

        if not matches:
            st.info("No visual pages found or indexed.")
        else:
            for match in matches:
                st.subheader(
                    f"{match['paper_title']} — "
                    f"page {match['page_number']}"
                )
                st.image(match["image_path"])
                st.caption(
                    f"Visual similarity distance: "
                    f"{match['distance']:.4f}"
                )


# --------------------------------------------------
# REPORTS TAB
# --------------------------------------------------
with reports_tab:
    report_files = sorted(
        Path("reports").glob("*.md"),
        reverse=True,
    )

    if not report_files:
        st.info("No reports generated yet.")

    for report_path in report_files:
        st.subheader(report_path.name)

        report_content = report_path.read_text(
            encoding="utf-8"
        )

        st.download_button(
            "Download Markdown report",
            data=report_content,
            file_name=report_path.name,
            mime="text/markdown",
            key=str(report_path),
        )