
import streamlit as st
import pandas as pd
import json

from pathlib import Path

from mock_data import (
    MOCK_PAPERS,
    MOCK_EVALUATION,
    SAMPLE_QUESTIONS
)

from api_client import (
    get_health,
    ask_question,
    compare_papers,
    synthesize_papers,
    upload_pdf
)


# Application configuration

st.set_page_config(
    page_title="ResearchIQ",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Project directory

BASE_DIR = Path(__file__).resolve().parent


# Function to load paper catalogue

def load_catalogue(mock_mode):

    if mock_mode:
        return pd.DataFrame(MOCK_PAPERS)

    path = BASE_DIR / "paper_catalogue.csv"

    if path.exists():
        return pd.read_csv(path)

    return pd.DataFrame(columns=["paper_id", "title"])


# Function to load evaluation results

def load_evaluation(mock_mode):

    if mock_mode:
        return MOCK_EVALUATION

    path = BASE_DIR / "eval" / "eval_results.json"

    if path.exists():
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)

    return None


# Graceful error handling

def safe_call(function, *args):

    try:
        return function(*args)

    except Exception:
        st.error("Unable to process request right now.")
        return None


# Display only local images within the figures folder

def display_figure(image_path):

    if not image_path:
        return

    figures_dir = (BASE_DIR / "data" / "figures").resolve()
    path = (BASE_DIR / image_path).resolve()

    if (
        figures_dir in path.parents
        and path.suffix.lower() == ".png"
        and path.is_file()
    ):
        st.image(str(path))

    else:
        st.caption("Source figure is currently unavailable.")


# Session state

for key in ["qa_result", "comparison_result", "synthesis_result"]:

    if key not in st.session_state:
        st.session_state[key] = None


# Application heading

st.title("📚 ResearchIQ")

st.caption(
    "Multimodal AI Research Assistant | "
    "NLP and Advanced Text Understanding"
)


# Sidebar

with st.sidebar:

    st.header("Research Library (Error404)")

    mock_mode = st.toggle(
        "Mock Mode",
        value=True,
        help="Disable this when the actual backend is ready."
    )

    mode = "mock" if mock_mode else "live"

    if st.session_state.get("previous_mode") != mode:

        st.session_state.qa_result = None
        st.session_state.comparison_result = None
        st.session_state.synthesis_result = None
        st.session_state.previous_mode = mode

    if mock_mode:
        st.warning("Mock data — development mode")
    else:
        st.info("Live backend mode")

    st.divider()

    st.subheader("Upload Research Paper")

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"]
    )

    if st.button("Process PDF"):

        if uploaded_file is None:
            st.warning("Please upload a PDF first.")

        else:

            file_bytes = uploaded_file.getvalue()

            if len(file_bytes) > 25 * 1024 * 1024:
                st.error("File exceeds the 25 MB limit.")

            elif not file_bytes.startswith(b"%PDF"):
                st.error("Invalid PDF file.")

            else:

                with st.spinner("Processing document..."):

                    result = safe_call(
                        upload_pdf,
                        uploaded_file,
                        mock_mode
                    )

                if result is not None:
                    st.success(
                        result.get("message", "Upload completed.")
                    )

    st.divider()

    st.subheader("System Status")

    health = safe_call(get_health, mock_mode)

    if health is not None:

        st.metric("Indexed Papers", health.get("papers", 0))
        st.metric("Text Chunks", health.get("chunks", 0))
        st.metric("Figures", health.get("figures", 0))

    else:
        st.error("Backend unavailable")

    st.divider()

    st.subheader("Paper Catalogue")

    catalogue = safe_call(load_catalogue, mock_mode)

    if catalogue is None:
        catalogue = pd.DataFrame(columns=["paper_id", "title"])

    if not catalogue.empty:

        for _, paper in catalogue.iterrows():

            with st.expander(str(paper["paper_id"])):
                st.write(paper["title"])
                st.caption(
                    f"Year: {paper.get('year', 'Unknown')}"
                )

    else:
        st.info("Paper catalogue is not available yet.")

    st.caption("HCLTech AI Engineer Hackathon")


# Main page tabs

tab1, tab2, tab3 = st.tabs([
    "🔍 Q&A and Visual Explorer",
    "📊 Compare and Synthesize",
    "🛡️ Evaluation and Security"
])



with tab1:

    st.header("Research Q&A")

    st.caption(
        "Ask questions about the indexed research papers "
        "and inspect the supporting evidence."
    )

    # Quick-test buttons

    st.subheader("Quick Test Questions")

    columns = st.columns(4)

    for column, (label, sample) in zip(
        columns, SAMPLE_QUESTIONS.items()
    ):

        if column.button(label):
            st.session_state["question"] = sample

    # Question input

    question = st.text_area(
        "Enter your research question",
        placeholder="Ask something about your research papers...",
        key="question",
        height=100
    )

    # Generate answer

    if st.button("Search & Generate Answer", type="primary"):

        if not question.strip():
            st.warning("Please enter a question.")

        else:

            with st.spinner("Searching research papers..."):

                st.session_state.qa_result = safe_call(
                    ask_question,
                    question,
                    mock_mode
                )

    response = st.session_state.qa_result

    if response is not None:

        st.divider()

        # Paper routing breakdown

        st.subheader("Paper Routing Breakdown")

        routed = response.get("routed_papers", [])
        skipped = response.get("skipped_papers", [])

        col1, col2 = st.columns(2)

        col1.metric("Papers Searched", len(routed))
        col2.metric("Papers Skipped", len(skipped))

        if routed:

            for paper in routed:

                score = float(paper.get("score", 0))
                progress_value = min(1.0, max(0.0, score))

                st.write(
                    f"✅ {paper['paper_id']} — {score:.1%} similarity"
                )

                st.progress(progress_value)

        else:
            st.warning("No sufficiently relevant papers found.")

        if skipped:
            st.caption("Skipped papers: " + ", ".join(skipped))

        st.caption(
            "Routing scores represent similarity, "
            "not answer accuracy or probability."
        )

        st.divider()

        # Display answer

        st.subheader("Generated Answer")

        if response.get("warning"):
            st.warning(response["warning"])

        if response.get("abstained", False):

            st.warning(
                response.get("answer", "Insufficient evidence.")
            )

        else:

            st.markdown(
                response.get("answer", "No answer returned.")
            )

        # Source evidence

        sources = response.get("sources", [])

        with st.expander(
            f"Inspect Source Evidence ({len(sources)})"
        ):

            if not sources:
                st.info("No supporting sources returned.")

            for source in sources:

                paper_id = source.get("paper_id", "Unknown")
                page = source.get("page_num", "Unknown")
                content_type = source.get("content_type", "text")

                st.markdown(
                    f"**{paper_id} | Page {page} | {content_type}**"
                )

                st.text(
                    source.get("text", source.get("content", ""))
                )

                display_figure(source.get("image_path"))

                st.divider()

        # Separate visual evidence section

        visual_sources = [
            source for source in sources
            if source.get("image_path")
        ]

        if visual_sources:

            st.subheader("Retrieved Visual Evidence")

            for source in visual_sources:

                st.caption(
                    f"{source.get('paper_id')} | "
                    f"Page {source.get('page_num')}"
                )

                display_figure(source.get("image_path"))



with tab2:

    st.header("Cross-Paper Comparison")

    st.caption(
        "Compare research objectives, methods, architectures, "
        "datasets, metrics and limitations."
    )

    paper_ids = (
        catalogue["paper_id"].astype(str).tolist()
        if "paper_id" in catalogue.columns
        else []
    )

    if len(paper_ids) >= 2:

        col1, col2 = st.columns(2)

        with col1:
            paper_a = st.selectbox(
                "Select Paper A",
                paper_ids,
                index=0
            )

        with col2:
            paper_b = st.selectbox(
                "Select Paper B",
                paper_ids,
                index=1
            )

        if st.button("Compare Selected Papers", type="primary"):

            if paper_a == paper_b:
                st.warning("Please select two different papers.")

            else:

                with st.spinner("Comparing research papers..."):

                    result = safe_call(
                        compare_papers,
                        paper_a,
                        paper_b,
                        mock_mode
                    )

                st.session_state.comparison_result = result
                st.session_state.compared_pair = (paper_a, paper_b)

        comparison = st.session_state.comparison_result

        if comparison is not None:

            compared_a, compared_b = st.session_state.compared_pair

            st.subheader(
                f"Comparison: {compared_a} vs {compared_b}"
            )

            rows = comparison.get("comparison", [])

            if isinstance(rows, list):
                st.dataframe(
                    pd.DataFrame(rows),
                    hide_index=True
                )
            else:
                st.markdown(str(rows))

    else:
        st.info("At least two papers are required for comparison.")

    st.divider()

    # Literature synthesis

    st.header("Literature Synthesis & Research Gaps")

    st.caption(
        "Distinguish evidence from AI-generated research suggestions."
    )

    if st.button("Generate Literature Synthesis"):

        with st.spinner("Synthesizing research findings..."):

            st.session_state.synthesis_result = safe_call(
                synthesize_papers,
                mock_mode
            )

    synthesis = st.session_state.synthesis_result

    if synthesis is not None:

        st.subheader("Evidence-Backed Synthesis")

        st.info(
            synthesis.get("synthesis", "No synthesis returned.")
        )

        st.subheader("AI-Generated Research Gaps")

        st.warning(
            synthesis.get("research_gaps", "No suggestions returned.")
        )

        st.caption(
            "Research suggestions are AI-generated hypotheses "
            "and require independent validation."
        )



with tab3:

    st.header("Evaluation & Security Dashboard")

    st.caption(
        "Retrieval performance, answer quality, "
        "citation accuracy and security evaluation."
    )

    evaluation = safe_call(load_evaluation, mock_mode)

    if evaluation is None:

        st.info("Actual evaluation results are not available yet.")

    else:

        if mock_mode:
            st.warning(
                "Illustrative metrics only — not measured results."
            )

        metrics = evaluation.get("metrics", {})

        st.subheader("Performance Metrics")

        col1, col2, col3 = st.columns(3)

        metric_columns = [col1, col2, col3]

        metric_names = [
            "Recall@5",
            "MRR",
            "Groundedness",
            "Citation Accuracy",
            "Injection Defense",
            "Abstention Pass Rate"
        ]

        chart_data = {}

        for i, name in enumerate(metric_names):

            value = metrics.get(name)

            if isinstance(value, (int, float)) and 0 <= value <= 1:

                metric_columns[i % 3].metric(
                    name,
                    f"{value:.1%}"
                )

                chart_data[name] = value

            else:

                metric_columns[i % 3].metric(
                    name,
                    "N/A"
                )

        # Evaluation chart

        if chart_data:

            st.subheader("Evaluation Overview")

            metric_df = pd.DataFrame(
                list(chart_data.items()),
                columns=["Metric", "Score"]
            ).set_index("Metric")

            st.bar_chart(metric_df)

        st.divider()

        # Question-level results

        st.subheader("Question-Level Evaluation")

        results = evaluation.get("results", [])

        if results:

            results_df = pd.DataFrame(results)

            st.dataframe(
                results_df,
                hide_index=True
            )

            if "status" in results_df.columns:

                passed = (
                    results_df["status"]
                    .astype(str)
                    .str.lower()
                    .eq("pass")
                    .sum()
                )

                total = len(results_df)

                st.metric(
                    "Questions Passed",
                    f"{passed}/{total}"
                )

        else:
            st.info("Question-level results are not available.")

        st.divider()

        # Failure cases

        st.subheader("Documented Failure Cases")

        failures = evaluation.get("failure_cases", [])

        if failures:

            for i, failure in enumerate(failures, start=1):

                with st.expander(f"Failure Case {i}"):

                    st.markdown("**Issue identified**")

                    st.write(
                        failure.get("issue", "Not specified")
                    )

                    st.markdown("**Proposed improvement**")

                    st.write(
                        failure.get("fix", "Not specified")
                    )

        else:
            st.info("No failure cases documented yet.")


st.divider()

st.caption(
    "ResearchIQ | Multimodal AI Research Assistant | "
    "HCLTech AI Engineer Hackathon"
)

if mock_mode:
    st.caption(
        "Development mode: answers, citations and "
        "evaluation results are simulated."
    )
else:
    st.caption(
        "Live mode: results are provided by the backend."
    )