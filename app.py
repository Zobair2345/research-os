
from pathlib import Path
import html

import requests
import pymupdf
import streamlit as st

from ollama import ResponseError, RequestError

from src.paper_search import search_papers
from src.pdf_reader import load_research_pdf
from src.ai_explainer import explain_word, simplify_paragraph

from components.pdf_selector import pdf_selector


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="ResearchOS | Academic Workspace",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
CSS_PATH = BASE_DIR / "assets" / "style.css"

if CSS_PATH.exists():
    css_content = CSS_PATH.read_text(encoding="utf-8")
    st.markdown(
        "<style>" + css_content + "</style>",
        unsafe_allow_html=True
    )

st.markdown(
    """
<style>
[data-testid="stMainBlockContainer"] {
    padding-top: 2.5rem !important;
    padding-bottom: 2rem !important;
}
[data-testid="stHeader"] {
    background: #F8FAFD !important;
}
.researchos-topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    min-height: 28px;
    margin-bottom: 0.5rem;
}
.researchos-eyebrow {
    color: #345DE3;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.2px;
}
.researchos-topbar-description {
    color: #667085;
    font-size: 13px;
}
.hero {
    padding: 0.75rem 0 1rem !important;
}
.hero-title {
    margin: 0 0 0.5rem !important;
}
.hero-description {
    margin: 0 !important;
}
@media (max-width: 768px) {
    .researchos-topbar {
        flex-wrap: wrap;
    }
}
</style>
    """.strip(),
    unsafe_allow_html=True
)


# =====================================================
# 2. SESSION STATE
# =====================================================

DEFAULT_STATE = {
    "papers": [],
    "selected_paper": None,
    "pages": [],
    "pdf_bytes": None,
    "view": "Discover",
    "selected_text": "",
    "selected_page": None,
    "selection_id": None,
    "ai_result": None,
    "ai_task": None,
    "ai_page": None,
    "ai_level": None,
    "ai_original": None
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value


def reset_ai():
    st.session_state.ai_result = None
    st.session_state.ai_task = None
    st.session_state.ai_page = None
    st.session_state.ai_level = None
    st.session_state.ai_original = None


def reset_selection():
    st.session_state.selected_text = ""
    st.session_state.selected_page = None
    st.session_state.selection_id = None


def reset_reader():
    st.session_state.selected_paper = None
    st.session_state.pages = []
    st.session_state.pdf_bytes = None
    reset_selection()
    reset_ai()


def open_paper(paper):
    pdf_url = paper.get("pdf_url")

    if not pdf_url:
        st.error("No PDF is available for this paper.")
        return

    try:
        with st.spinner("Preparing your research paper..."):
            document = load_research_pdf(pdf_url)

        st.session_state.selected_paper = paper
        st.session_state.pages = document["pages"]
        st.session_state.pdf_bytes = document["pdf_bytes"]

        reset_selection()
        reset_ai()

        st.session_state.view = "Reader"
        st.rerun()

    except (
        requests.RequestException,
        ValueError,
        pymupdf.FileDataError
    ) as error:
        st.error(f"Could not open this PDF: {error}")


# =====================================================
# 3. SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("## 📚 ResearchOS")
    st.caption("Your academic workspace")

    st.divider()

    if st.button("🔎 Discover Papers", use_container_width=True):
        st.session_state.view = "Discover"
        st.rerun()

    if st.button(
        "📖 Paper Reader",
        use_container_width=True,
        disabled=st.session_state.selected_paper is None
    ):
        st.session_state.view = "Reader"
        st.rerun()

    st.divider()

    st.markdown("#### Reading preferences")

    english_level = st.selectbox(
        "Explanation level",
        ["A1", "A2", "B1", "B2", "C1"],
        index=2,
        key="english_level"
    )

    st.caption(
        "A1 is the simplest English. "
        "C1 uses more advanced academic language."
    )

    st.divider()
    st.caption("Local AI · Ollama")
    st.caption("ResearchOS v0.5")


# =====================================================
# 4. TOP HEADER
# =====================================================

st.markdown(
    '<div class="researchos-topbar">'
    '<span class="researchos-eyebrow">RESEARCH WORKSPACE</span>'
    '<span class="researchos-topbar-description">'
    'AI-assisted academic reading'
    '</span>'
    '</div>',
    unsafe_allow_html=True
)


# =====================================================
# 5. DISCOVER PAGE
# =====================================================

if st.session_state.view == "Discover":

    st.markdown(
        '<div class="hero">'
        '<div class="hero-title">Your research, simplified.</div>'
        '<div class="hero-description">'
        'Discover academic papers, read original publications, '
        'and understand complex research with your personal AI assistant.'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        st.markdown("### Find research papers")

        with st.form("paper_search_form"):

            topic = st.text_input(
                "What are you researching?",
                placeholder="Search topics, methods, or research questions..."
            )

            search_col, button_col = st.columns(
                [3, 1],
                vertical_alignment="bottom"
            )

            with search_col:
                limit = st.slider(
                    "Results",
                    min_value=5,
                    max_value=30,
                    value=10
                )

            with button_col:
                submitted = st.form_submit_button(
                    "Search Papers",
                    type="primary",
                    use_container_width=True
                )

        if submitted:

            if not topic.strip():
                st.warning("Please enter a research topic.")

            else:
                try:
                    with st.spinner("Searching academic publications..."):
                        papers = search_papers(topic.strip(), limit)

                    st.session_state.papers = papers
                    reset_reader()

                    if not papers:
                        st.info("No papers found for this topic.")

                except requests.RequestException as error:
                    st.error(f"Search failed: {error}")

    if st.session_state.papers:

        st.markdown(
            '<div class="section-heading">Search results</div>',
            unsafe_allow_html=True
        )

        st.caption(
            f"{len(st.session_state.papers)} publications found"
        )

        for index, paper in enumerate(st.session_state.papers):

            with st.container(border=True):

                title_col, action_col = st.columns(
                    [4, 1],
                    vertical_alignment="center"
                )

                with title_col:
                    title = html.escape(
                        paper.get("title") or "Untitled paper"
                    )
                    st.markdown(f"### {title}")

                    year = paper.get("year") or "N/A"
                    journal = html.escape(
                        paper.get("journal") or "N/A"
                    )
                    citations = paper.get("citations", 0)

                    st.markdown(
                        f'<div class="paper-meta">'
                        f'{year} &nbsp;·&nbsp; '
                        f'{journal} &nbsp;·&nbsp; '
                        f'{citations} citations'
                        f'</div>',
                        unsafe_allow_html=True
                    )

                with action_col:

                    if paper.get("pdf_url"):

                        if st.button(
                            "Read Paper",
                            key=f"open_{index}",
                            type="primary",
                            use_container_width=True
                        ):
                            open_paper(paper)

                    else:
                        st.caption("PDF unavailable")

                if paper.get("doi"):
                    st.link_button(
                        "View publication",
                        paper["doi"]
                    )

    else:
        st.info(
            "Search for a topic to begin exploring academic literature."
        )


# =====================================================
# 6. PAPER READER
# =====================================================

elif st.session_state.view == "Reader":

    paper = st.session_state.selected_paper

    if paper is None:
        st.info("Choose a paper from Discover first.")

    else:

        title = html.escape(
            paper.get("title") or "Untitled paper"
        )

        st.markdown(
            f'<div class="reader-heading">{title}</div>',
            unsafe_allow_html=True
        )

        year = paper.get("year") or "N/A"
        journal = html.escape(
            paper.get("journal") or "N/A"
        )
        citations = paper.get("citations", 0)

        st.markdown(
            f'<div class="paper-meta">'
            f'{year} &nbsp;·&nbsp; '
            f'{journal} &nbsp;·&nbsp; '
            f'{citations} citations'
            f'</div>',
            unsafe_allow_html=True
        )

        st.write("")

        pages = st.session_state.pages
        pdf_bytes = st.session_state.pdf_bytes

        reader_col, assistant_col = st.columns(
            [1.8, 1],
            gap="large"
        )

        # =============================================
        # LEFT: INTERACTIVE PDF
        # =============================================

        with reader_col:

            with st.container(border=True):

                toolbar_left, toolbar_right = st.columns(
                    [3, 1],
                    vertical_alignment="center"
                )

                with toolbar_left:
                    st.markdown("#### Interactive PDF Reader")

                with toolbar_right:
                    st.caption(f"{len(pages)} pages")

                st.caption(
                    "Highlight text in the document to send it "
                    "to the AI Reading Assistant."
                )

                if pdf_bytes:

                    # Custom PDF.js component
                    selection = pdf_selector(
                        pdf_bytes,
                        key=f"interactive_pdf_{paper.get('id', 'paper')}"
                    )

                    if isinstance(selection, dict):

                        selected_text = str(
                            selection.get("text") or ""
                        ).strip()

                        selected_page = selection.get("page_number")

                        if selected_text:

                            # Track a new selection using text and page.
                            selection_id = (
                                selected_text,
                                selected_page
                            )

                            if (
                                st.session_state.selection_id
                                != selection_id
                            ):

                                st.session_state.selected_text = selected_text
                                st.session_state.selected_page = selected_page
                                st.session_state.selection_id = selection_id

                                # A new selection should not display
                                # the previous AI explanation.
                                reset_ai()

                    st.download_button(
                        "Download original PDF",
                        data=pdf_bytes,
                        file_name="research_paper.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )

                else:
                    st.warning("PDF not available.")

        # =============================================
        # RIGHT: AI READING ASSISTANT
        # =============================================

        with assistant_col:

            with st.container(border=True):

                st.markdown("### ✨ AI Reading Assistant")

                st.caption(
                    "Select text from the PDF, then choose "
                    "how you want to understand it."
                )

                selected_text = st.session_state.selected_text
                selected_page = st.session_state.selected_page

                readable_pages = [
                    page for page in pages
                    if page["text"].strip()
                ]

                # -------------------------------------
                # SELECTED TEXT
                # -------------------------------------

                st.markdown("#### Selected text")

                if selected_text:

                    st.text_area(
                        "Text highlighted in the PDF",
                        value=selected_text,
                        height=150,
                        disabled=True
                    )

                    if selected_page is not None:
                        st.caption(
                            f"Source: Page {selected_page}"
                        )
                    else:
                        st.caption(
                            "Page number could not be detected."
                        )

                else:
                    st.info(
                        "Highlight a word, sentence, or paragraph "
                        "in the PDF on the left."
                    )

                # -------------------------------------
                # OPTIONAL MANUAL INPUT
                # -------------------------------------

                with st.expander("Enter text manually"):

                    manual_text = st.text_area(
                        "Paste a passage",
                        height=120,
                        key="manual_passage"
                    )

                    manual_page = st.selectbox(
                        "Source page",
                        [page["page_number"] for page in readable_pages]
                        if readable_pages else [1],
                        key="manual_page"
                    )

                    if st.button(
                        "Use this passage",
                        use_container_width=True
                    ):

                        if manual_text.strip():

                            st.session_state.selected_text = (
                                manual_text.strip()
                            )
                            st.session_state.selected_page = manual_page
                            st.session_state.selection_id = (
                                manual_text.strip(),
                                manual_page
                            )
                            reset_ai()
                            st.rerun()

                        else:
                            st.warning("Enter a passage first.")

                st.divider()

                # -------------------------------------
                # AI ACTIONS
                # -------------------------------------

                tab1, tab2 = st.tabs([
                    "Vocabulary",
                    "Simplify"
                ])

                with tab1:

                    word = st.text_input(
                        "Word or phrase to explain",
                        value=(
                            selected_text
                            if selected_text
                            and len(selected_text.split()) <= 5
                            else ""
                        ),
                        placeholder="e.g. mitigates",
                        key="vocabulary_word"
                    )

                    if st.button(
                        "Explain word",
                        type="primary",
                        use_container_width=True
                    ):

                        if not st.session_state.selected_text:
                            st.warning(
                                "Highlight or enter a passage first."
                            )

                        elif not word.strip():
                            st.warning(
                                "Enter a word or phrase to explain."
                            )

                        else:
                            try:
                                with st.spinner(
                                    "Ollama is generating an explanation..."
                                ):
                                    result = explain_word(
                                        word=word.strip(),
                                        context=st.session_state.selected_text,
                                        level=english_level
                                    )

                                st.session_state.ai_result = result
                                st.session_state.ai_task = "Vocabulary"
                                st.session_state.ai_page = (
                                    st.session_state.selected_page
                                )
                                st.session_state.ai_level = english_level
                                st.session_state.ai_original = (
                                    st.session_state.selected_text
                                )

                            except (
                                RequestError,
                                ResponseError,
                                ValueError,
                                ConnectionError
                            ) as error:
                                st.error(f"AI error: {error}")

                with tab2:

                    st.caption(
                        "Simplify the selected academic passage "
                        "while preserving its meaning."
                    )

                    if st.button(
                        "Simplify passage",
                        type="primary",
                        use_container_width=True
                    ):

                        if not st.session_state.selected_text:
                            st.warning(
                                "Highlight or enter a passage first."
                            )

                        else:
                            try:
                                with st.spinner(
                                    "Simplifying academic text..."
                                ):
                                    result = simplify_paragraph(
                                        paragraph=st.session_state.selected_text,
                                        level=english_level
                                    )

                                st.session_state.ai_result = result
                                st.session_state.ai_task = "Simplification"
                                st.session_state.ai_page = (
                                    st.session_state.selected_page
                                )
                                st.session_state.ai_level = english_level
                                st.session_state.ai_original = (
                                    st.session_state.selected_text
                                )

                            except (
                                RequestError,
                                ResponseError,
                                ValueError,
                                ConnectionError
                            ) as error:
                                st.error(f"AI error: {error}")

                # -------------------------------------
                # AI RESPONSE
                # -------------------------------------

                if st.session_state.ai_result:

                    st.divider()
                    st.markdown("#### AI explanation")

                    st.write(st.session_state.ai_result)

                    page_label = (
                        f"Page {st.session_state.ai_page}"
                        if st.session_state.ai_page is not None
                        else "Page unknown"
                    )

                    st.caption(
                        f"{st.session_state.ai_task} · "
                        f"{st.session_state.ai_level} · "
                        f"{page_label}"
                    )

                    with st.expander("Compare with original"):
                        st.write(st.session_state.ai_original)

        st.caption(
            "ResearchOS preserves the original publication. "
            "AI-generated explanations should be verified "
            "against the source paper."
        )
