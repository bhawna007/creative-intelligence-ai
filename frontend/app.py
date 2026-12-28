import os
import hashlib
import mimetypes
from pathlib import Path
from datetime import datetime
from io import BytesIO
import numpy as np
import re

import requests
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# =========================================================
# 1. APPLICATION CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Creative Intelligence AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
CSS_PATH = BASE_DIR / "style.css"

API_BASE_URL = os.getenv(
    "API_BASE_URL", "https://creative-intelligence-ai-api.onrender.com"
).rstrip("/")

UPLOAD_ENDPOINT = f"{API_BASE_URL}/upload-image"
MAX_FILE_SIZE = 10 * 1024 * 1024

PAGES = [
    "Overview",
    "CTA Intelligence",
    "CTR Intelligence",
    "Campaign Performance",
    "Explainable AI",
    "Batch Analysis",
    "Reports",
]


# =========================================================
# 2. SESSION STATE
# =========================================================

DEFAULT_STATE = {
    "analysis_result": None,
    "uploaded_image_bytes": None,
    "uploaded_filename": None,
    "uploaded_file_hash": None,
    "analysis_file_hash": None,
    "analysis_error": None,
    "active_page": "Overview",
    "batch_results": [],
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# 3. CSS LOADER
# =========================================================


def load_css():

    if CSS_PATH.exists():

        css = CSS_PATH.read_text(encoding="utf-8")

        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

    else:
        st.warning("style.css not found.")


load_css()


# =========================================================
# 4. HELPER FUNCTIONS
# =========================================================


def safe_float(value):

    if value is None:
        return None

    try:

        if isinstance(value, str):
            value = value.replace(",", "").replace("%", "").strip()

        return float(value)

    except (ValueError, TypeError):
        return None


def metric_text(value):

    number = safe_float(value)

    if number is None:
        return "--"

    return f"{number:.2f}"


def normalize_key(value):

    return "".join(character.lower() for character in str(value) if character.isalnum())


def read_metric(data, *possible_names):

    targets = {normalize_key(name) for name in possible_names}

    def search(obj):

        if isinstance(obj, dict):

            for key, value in obj.items():

                if normalize_key(key) in targets:
                    return value

            for value in obj.values():

                found = search(value)

                if found is not None:
                    return found

        elif isinstance(obj, list):

            for item in obj:

                found = search(item)

                if found is not None:
                    return found

        return None

    return search(data)


def get_analysis_data():

    result = st.session_state.analysis_result

    if not isinstance(result, dict):
        return {}

    analysis = result.get("analysis", result)

    return analysis if isinstance(analysis, dict) else {}


def has_current_analysis():

    return (
        st.session_state.analysis_result is not None
        and st.session_state.analysis_file_hash is not None
        and st.session_state.analysis_file_hash == st.session_state.uploaded_file_hash
    )


def navigate(page):

    if page in PAGES:
        st.session_state.active_page = page
        st.rerun()


# =========================================================
# 5. BACKEND INTEGRATION
# =========================================================


def analyze_image(image_bytes, filename):

    if not image_bytes:
        raise ValueError("Please upload an image.")

    if len(image_bytes) > MAX_FILE_SIZE:
        raise ValueError("Maximum image size is 10 MB.")

    content_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"

    files = {"file": (filename, image_bytes, content_type)}

    try:

        response = requests.post(UPLOAD_ENDPOINT, files=files, timeout=(15, 120))

        response.raise_for_status()

    except requests.exceptions.Timeout:

        raise RuntimeError("Backend request timed out.")

    except requests.exceptions.ConnectionError:

        raise RuntimeError("Could not connect to backend.")

    except requests.exceptions.HTTPError:

        try:
            error = response.json().get("detail", response.text)
        except ValueError:
            error = response.text

        raise RuntimeError(f"Backend error {response.status_code}: {error}")

    try:
        result = response.json()
    except ValueError:
        raise RuntimeError("Invalid backend response.")

    if not isinstance(result, dict):
        raise RuntimeError("Unexpected backend response format.")

    return result


def handle_uploaded_file(uploaded_file):

    if uploaded_file is None:
        st.warning("Please upload an image.")
        return

    image_bytes = uploaded_file.getvalue()
    filename = uploaded_file.name

    if not image_bytes:
        st.error("Uploaded file is empty.")
        return

    if len(image_bytes) > MAX_FILE_SIZE:
        st.error("Image must be smaller than 10 MB.")
        return

    current_hash = hashlib.sha256(image_bytes).hexdigest()

    if current_hash != st.session_state.uploaded_file_hash:

        st.session_state.analysis_result = None
        st.session_state.analysis_file_hash = None
        st.session_state.analysis_error = None

    st.session_state.uploaded_image_bytes = image_bytes
    st.session_state.uploaded_filename = filename
    st.session_state.uploaded_file_hash = current_hash

    if has_current_analysis():

        st.info("This image has already been analyzed.")
        return

    try:

        with st.spinner("Analyzing your creative..."):

            result = analyze_image(image_bytes, filename)

        st.session_state.analysis_result = result
        st.session_state.analysis_file_hash = current_hash
        st.session_state.analysis_error = None

        st.success("Creative analysis completed!")
        st.rerun()

    except Exception as error:

        st.session_state.analysis_result = None
        st.session_state.analysis_file_hash = None
        st.session_state.analysis_error = str(error)

        st.error(str(error))


# =========================================================
# 6. HEADER AND NAVIGATION
# =========================================================


def render_brand_header():

    st.markdown(
        """
        <div class="brand-header">
            <div class="brand-logo">🧠</div>
            <div class="brand-info">
                <h2>Creative Intelligence AI</h2>
                <p>AI-Powered Creative Analytics Platform</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar():

    with st.sidebar:

        st.markdown(
            """
            <div class="sidebar-brand">
                <div class="sidebar-logo">🧠</div>
                <h2>Creative AI</h2>
                <p>INTELLIGENCE PLATFORM</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("### MAIN MENU")

        icons = {
            "Overview": "⌂",
            "CTA Intelligence": "◎",
            "CTR Intelligence": "↗",
            "Campaign Performance": "▥",
            "Explainable AI": "✧",
            "Batch Analysis": "▦",
            "Reports": "▤",
        }

        for page in PAGES:

            active = st.session_state.active_page == page

            if st.button(
                f"{icons[page]}   {page}",
                key=f"navigation_{page.lower().replace(' ', '_')}",
                use_container_width=True,
                type="primary" if active else "secondary",
            ):
                navigate(page)

        st.markdown("---")

        st.caption("Creative Intelligence AI · v1.0")


def render_page_intro(eyebrow, title, description):

    if st.session_state.active_page != "Overview":

        if st.button(
            "← Back to Dashboard",
            key=f"back_to_dashboard_{st.session_state.active_page}",
            type="secondary",
        ):
            navigate("Overview")

    st.markdown(
        f"""
        <div class="page-intro">
            <p class="page-eyebrow">{eyebrow}</p>
            <h1>{title}</h1>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Current creative context
    if st.session_state.active_page != "Overview":

        if st.session_state.uploaded_filename:

            status = (
                "Analysis Completed" if has_current_analysis() else "Analysis Pending"
            )

            st.caption(
                f"Active Creative: {st.session_state.uploaded_filename} "
                f"  |  Status: {status}"
            )

        else:

            st.caption("No creative selected")


# =========================================================
# 7. REUSABLE UI COMPONENTS
# =========================================================


def render_kpi_card(label, value, description, icon):

    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-top">
                <span class="kpi-label">{label}</span>
                <span class="kpi-icon">{icon}</span>
            </div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-description">{description}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_score_gauge(score):

    number = safe_float(score)

    if number is None:
        st.info("Design score is not available.")
        return

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=number,
            number={"font": {"size": 42, "color": "#ffffff"}},
            title={"text": "Design Score", "font": {"size": 18, "color": "#cbd5e1"}},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#a78bfa"},
                "bgcolor": "rgba(0,0,0,0)",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 40], "color": "#263047"},
                    {"range": [40, 70], "color": "#30304d"},
                    {"range": [70, 100], "color": "#263b50"},
                ],
            },
        )
    )

    fig.update_layout(
        height=280, margin=dict(l=20, r=20, t=45, b=10), paper_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False},
        key="design_score_gauge",
    )


def render_quality_chart(analysis):

    definitions = [
        ("Colour Diversity", "Colour Diversity Score"),
        ("Brightness", "Brightness Score"),
        ("Contrast", "Contrast Score"),
        ("Resolution", "Resolution Score"),
        ("Average Saliency", "Average Saliency Score"),
    ]

    labels = []
    values = []

    for label, key in definitions:

        value = safe_float(read_metric(analysis, key))

        if value is not None:
            labels.append(label)
            values.append(value)

    if not values:

        st.info("Quality metrics are not available.")
        return

    fig = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            text=[f"{v:.2f}" for v in values],
            textposition="auto",
            insidetextanchor="middle",
        )
    )

    fig.update_layout(
        yaxis=dict(
            tickangle=0,
            automargin=True,
        ),
        xaxis=dict(
            title="Score",
            range=[0, 100],
        ),
    )

    fig.update_layout(
        height=300,
        margin=dict(l=130, r=20, t=15, b=35),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#cbd5e1"),
        xaxis=dict(
            showgrid=True,
            gridcolor="rgba(148,163,184,0.12)",
            title="Score",
            range=[0, 100],
            tickangle=0,
        ),
        yaxis=dict(
            autorange="reversed",
            tickangle=0,
            automargin=True,
            tickfont=dict(size=12),
        ),
        showlegend=False,
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False},
        key="quality_chart",
    )


# =========================================================
# AI-POWERED CREATIVE INSIGHTS
# =========================================================


def render_creative_insights(analysis):

    st.markdown("---")
    st.markdown("## AI Creative Insights")

    st.caption("Evidence-based observations from the current creative analysis.")

    definitions = [
        (
            "Design Score",
            "Updated Design Score",
            "Design Score",
            "Overall visual design evaluation.",
        ),
        ("Average Saliency", "Average Saliency Score", "Visual attention measurement."),
        (
            "Colour Diversity",
            "Colour Diversity Score",
            "Measures colour variation in the creative.",
        ),
        (
            "Brightness",
            "Brightness Score",
            "Measures the image brightness characteristics.",
        ),
        ("Contrast", "Contrast Score", "Measures differences in visual intensity."),
    ]

    available_metrics = []

    for item in definitions:

        label = item[0]
        keys = item[1:-1]
        description = item[-1]

        value = safe_float(read_metric(analysis, *keys))

        if value is not None:
            available_metrics.append((label, value, description))

    if not available_metrics:
        st.info("No analysis metrics are available.")
        return

    # Metric overview
    columns = st.columns(3, gap="medium")

    for index, (label, value, description) in enumerate(available_metrics):

        with columns[index % 3]:

            st.markdown(
                f"""
                <div class="quick-access-card">
                    <p class="performance-label">{label}</p>
                    <h2 class="performance-value">{value:.2f}</h2>
                    <p class="performance-description">{description}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Evidence-based review points
    st.markdown("### Creative Optimization Checklist")

    recommendations = [
        (
            "CTA Visibility",
            "Check whether the call-to-action is easy to locate " "and read.",
        ),
        (
            "Visual Hierarchy",
            "Ensure the main message and primary visual element "
            "are immediately noticeable.",
        ),
        (
            "Colour Consistency",
            "Review whether the colour palette supports the "
            "advertisement's message and brand identity.",
        ),
        ("Readability", "Check text readability across different screen sizes."),
    ]

    recommendation_columns = st.columns(2, gap="medium")

    for index, (title, description) in enumerate(recommendations):

        with recommendation_columns[index % 2]:

            st.markdown(
                f"""
                <div class="quick-access-card">
                    <h4>{title}</h4>
                    <p>{description}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.caption(
        "Note: Checklist items are review suggestions, not "
        "measured predictions of campaign performance."
    )


# =========================================================
# 8. IMAGE UPLOAD PANEL
# =========================================================


def render_upload_panel():

    st.markdown("### Upload Your Advertisement")
    st.caption("Upload a creative to start AI-powered analysis.")

    uploaded_file = st.file_uploader(
        "Choose an advertisement image",
        type=["jpg", "jpeg", "png", "webp"],
        key="main_creative_uploader",
    )

    # -----------------------------------------------------
    # NEW UPLOAD OR RESTORE PREVIOUSLY SAVED IMAGE
    # -----------------------------------------------------

    if uploaded_file is not None:

        image_bytes = uploaded_file.getvalue()
        filename = uploaded_file.name

        if not image_bytes:
            st.error("Uploaded file is empty.")
            return

        if len(image_bytes) > MAX_FILE_SIZE:
            st.error("Image exceeds the 10 MB limit.")
            return

        current_hash = hashlib.sha256(image_bytes).hexdigest()

        if current_hash != st.session_state.uploaded_file_hash:

            st.session_state.analysis_result = None
            st.session_state.analysis_file_hash = None
            st.session_state.analysis_error = None

            st.session_state.uploaded_file_hash = current_hash
            st.session_state.uploaded_image_bytes = image_bytes
            st.session_state.uploaded_filename = filename

    else:

        # Restore image from session state after navigation
        image_bytes = st.session_state.uploaded_image_bytes
        filename = st.session_state.uploaded_filename

        if not image_bytes:
            st.markdown(
                """
                <div class="upload-empty">
                    <div class="upload-icon">↑</div>
                    <h3>Upload your creative</h3>
                    <p>JPG, JPEG, PNG or WEBP · Maximum 10 MB</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            return

    # -----------------------------------------------------
    # DISPLAY CURRENT CREATIVE
    # -----------------------------------------------------

    image_col, details_col = st.columns([1.2, 1], gap="large")

    with image_col:
        st.image(image_bytes, use_container_width=True)

    with details_col:

        st.markdown("#### File Information")

        st.write(f"**Filename:** {filename}")
        st.write(f"**Size:** {len(image_bytes) / (1024 * 1024):.2f} MB")
        st.write(f"**Format:** {filename.rsplit('.', 1)[-1].upper()}")

        if has_current_analysis():

            st.success("Analysis completed · Results preserved")

        else:

            if st.button(
                "Analyze Creative",
                key="main_analyze_button",
                type="primary",
                use_container_width=True,
            ):

                try:

                    with st.spinner("Analyzing your creative..."):

                        result = analyze_image(image_bytes, filename)

                    st.session_state.analysis_result = result
                    st.session_state.analysis_file_hash = (
                        st.session_state.uploaded_file_hash
                    )
                    st.session_state.analysis_error = None

                    st.success("Creative analysis completed!")
                    st.rerun()

                except Exception as error:

                    st.session_state.analysis_result = None
                    st.session_state.analysis_file_hash = None
                    st.session_state.analysis_error = str(error)

                    st.error(str(error))

    if st.session_state.analysis_error:
        st.error(st.session_state.analysis_error)


# =========================================================
# 9. OVERVIEW DASHBOARD
# =========================================================


def render_overview():

    render_page_intro(
        "CREATIVE INTELLIGENCE WORKSPACE",
        "Creative Intelligence Dashboard",
        "Analyze, evaluate and optimize your advertising creatives.",
    )

    analysis = get_analysis_data() if has_current_analysis() else {}
    analysis_ready = has_current_analysis()

    status_label = "Analysis Ready" if analysis_ready else "Awaiting Creative"

    design_score = read_metric(analysis, "Updated Design Score", "Design Score")
    saliency = read_metric(analysis, "Average Saliency Score")
    colour = read_metric(analysis, "Colour Diversity Score")
    resolution = read_metric(analysis, "Resolution Score")

    # =====================================================
    # PERFORMANCE OVERVIEW
    # =====================================================

    st.markdown(
        f"""
        <div class="performance-header">
            <div>
                <div class="performance-eyebrow">ANALYTICS CENTER</div>
                <h2>Performance Overview</h2>
                <p>Monitor your creative quality and visual performance metrics.</p>
            </div>
            <div class="performance-status">
                <span class="status-dot"></span>
                {status_label}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    performance_columns = st.columns(4, gap="medium")

    performance_metrics = [
        (
            "DESIGN SCORE",
            metric_text(design_score) if analysis_ready else "Awaiting",
            "Overall creative quality",
            "◈",
            "purple",
        ),
        (
            "AVERAGE SALIENCY",
            metric_text(saliency) if analysis_ready else "Awaiting",
            "Visual attention strength",
            "◎",
            "blue",
        ),
        (
            "COLOUR DIVERSITY",
            metric_text(colour) if analysis_ready else "Awaiting",
            "Colour variation",
            "◉",
            "pink",
        ),
        (
            "RESOLUTION SCORE",
            metric_text(resolution) if analysis_ready else "Awaiting",
            "Image quality indicator",
            "▧",
            "cyan",
        ),
    ]

    for column, (label, value, description, icon, accent) in zip(
        performance_columns, performance_metrics
    ):
        with column:
            st.markdown(
                f"""
                <div class="performance-card {accent}">
                    <div class="performance-card-top">
                        <span class="performance-icon">{icon}</span>
                        <span class="performance-label">{label}</span>
                    </div>
                    <div class="performance-value">{value}</div>
                    <div class="performance-description">{description}</div>
                    <div class="performance-card-line"></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown(
        '<div class="performance-bottom-space"></div>',
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # =====================================================
    # CREATIVE ANALYSIS
    # =====================================================

    st.markdown("## Creative Analysis")

    render_upload_panel()

    # =====================================================
    # ANALYSIS RESULTS
    # =====================================================

    if has_current_analysis():

        analysis = get_analysis_data()

        st.markdown("---")
        st.markdown("## Analysis Results")
        st.caption(f"Completed analysis for: {st.session_state.uploaded_filename}")

        image_col, score_col = st.columns(
            [1.1, 1],
            gap="large",
        )

        with image_col:

            st.markdown("### Creative Preview")

            st.image(
                st.session_state.uploaded_image_bytes,
                use_container_width=True,
            )

            st.caption(st.session_state.uploaded_filename)

        with score_col:

            st.markdown("### Visual Design Score")

            render_score_gauge(
                read_metric(
                    analysis,
                    "Updated Design Score",
                    "Design Score",
                )
            )

        st.markdown("### Visual Quality Metrics")

        render_quality_chart(analysis)
        render_creative_insights(analysis)

        metric_definitions = [
            ("Brightness", "Brightness Score"),
            ("Contrast", "Contrast Score"),
            ("Maximum Saliency", "Maximum Saliency"),
            ("Minimum Saliency", "Minimum Saliency"),
        ]

        metric_columns = st.columns(4)

        for index, (label, key) in enumerate(metric_definitions):

            with metric_columns[index]:

                st.metric(
                    label,
                    metric_text(read_metric(analysis, key)),
                )

    else:

        st.info(
            "Upload an advertisement and click Analyze Creative. "
            "Your analysis results will appear here."
        )

    # =====================================================
    # INTELLIGENCE MODULES
    # =====================================================

    st.markdown("---")

    st.markdown("## Intelligence Modules")

    modules = [
        (
            "CTA Intelligence",
            "Evaluate call-to-action visibility, placement and readability.",
        ),
        (
            "CTR Intelligence",
            "Explore click-through and visual engagement indicators.",
        ),
        (
            "Campaign Performance",
            "Review advertising metrics and campaign-level data.",
        ),
    ]

    module_columns = st.columns(3)

    for column, (page, description) in zip(module_columns, modules):

        with column:

            st.markdown(
                f"""
                <div class="quick-access-card">
                    <h4>Explore {page}</h4>
                    <p>{description}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if st.button(
                "Explore Module",
                key=f"module_{page}",
                use_container_width=True,
            ):
                navigate(page)


# =========================================================
# 10. CTA INTELLIGENCE
# =========================================================


def render_cta_intelligence():

    render_page_intro(
        "CONVERSION INTELLIGENCE",
        "CTA Intelligence",
        "Understand call-to-action elements and visual characteristics.",
    )

    if not has_current_analysis():

        st.info("Analyze a creative from the Overview dashboard first.")

        if st.button("Go to Dashboard", key="cta_dashboard"):
            navigate("Overview")

        return

    analysis = get_analysis_data()

    image_col, data_col = st.columns(2, gap="large")

    with image_col:
        st.image(st.session_state.uploaded_image_bytes, use_container_width=True)

    with data_col:

        st.markdown("### CTA Evaluation")

        cta_detected = read_metric(analysis, "CTA Detected")
        cta_text = read_metric(analysis, "CTA Text")
        cta_count = read_metric(analysis, "CTA Count")
        ocr_confidence = read_metric(analysis, "OCR Confidence")
        extracted_text = analysis.get(
            st.write("OCR VALUE:", repr(extracted_text))
            st.write("OCR TYPE:", type(extracted_text).__name__)
            "OCR Extracted Text"
        ) or st.session_state.analysis_result.get("analysis", {}).get(
            "OCR Extracted Text", ""
        )

        cta_error = read_metric(analysis, "CTA Error")

        if cta_error:
            st.error(f"OCR Error: {cta_error}")

        if cta_detected is not None:

            if cta_detected:
                st.success("CTA Detected")
            else:
                st.warning("No recognized CTA detected")

            st.metric("CTA Count", cta_count if cta_count is not None else 0)

            if ocr_confidence is not None:
                st.metric("OCR Confidence", f"{ocr_confidence:.2f}%")

            if isinstance(cta_text, list) and cta_text:
                st.markdown("**Detected CTA Phrases**")

                for phrase in cta_text:
                    st.write(f"- {phrase}")

            else:
                st.info("No recognized CTA phrases found.")

        else:
            st.warning(
                "CTA detection data is unavailable. "
                "Please analyze the creative again."
            )

    st.markdown("---")

    st.markdown("### OCR Text Recognition")

    if extracted_text and str(extracted_text).strip():

        st.text_area(
            "Text recognized from advertisement",
            value=str(extracted_text),
            height=130,
            disabled=True,
        )

    else:
        st.warning("OCR could not extract readable text from this creative.")

    st.markdown("---")

    st.markdown("### CTA Evaluation Areas")

    cols = st.columns(3)

    areas = [
        ("CTA Detection", "Recognizes supported CTA phrases using OCR.", "Implemented"),
        ("Visual Placement", "CTA position and layout analysis.", "Coming Soon"),
        ("CTA Visibility", "CTA visibility and prominence scoring.", "Coming Soon"),
    ]

    for col, (title, description, status) in zip(cols, areas):

        with col:
            st.markdown(
                f"""
                <div class="quick-access-card">
                    <h4>{title}</h4>
                    <p>{description}</p>
                    <small>{status}</small>
                </div>
                """,
                unsafe_allow_html=True,
            )


# =========================================================
# 11. CTR INTELLIGENCE
# =========================================================


def render_ctr_intelligence():

    render_page_intro(
        "PERFORMANCE INTELLIGENCE",
        "CTR Intelligence",
        "Explore click-through rate and engagement indicators.",
    )

    if not has_current_analysis():

        st.info("Analyze a creative from the Overview dashboard first.")

        if st.button("Go to Dashboard", key="ctr_dashboard"):
            navigate("Overview")

        return

    analysis = get_analysis_data()

    image_col, metrics_col = st.columns(2, gap="large")

    with image_col:
        st.image(st.session_state.uploaded_image_bytes, use_container_width=True)

    with metrics_col:

        st.markdown("### CTR Performance Indicators")

        st.metric("Predicted CTR", "Not Available")
        st.metric("Actual CTR", "Not Available")

        st.caption(
            "CTR requires campaign-level impressions and click data. "
            "No estimated or fabricated values are displayed."
        )

        impressions = read_metric(analysis, "Impressions")
        clicks = read_metric(analysis, "Clicks")

        if impressions is not None:
            st.metric("Impressions", impressions)

        if clicks is not None:
            st.metric("Clicks", clicks)

        if (
            isinstance(impressions, (int, float))
            and isinstance(clicks, (int, float))
            and impressions > 0
        ):
            actual_ctr = (clicks / impressions) * 100
            st.metric("Calculated CTR", f"{actual_ctr:.2f}%")

    st.markdown("---")

    st.markdown("### CTR Analysis Factors")

    saliency = read_metric(analysis, "Average Saliency Score")
    max_saliency = read_metric(analysis, "Maximum Saliency")
    design_score = read_metric(analysis, "Updated Design Score")

    metric_col1, metric_col2, metric_col3 = st.columns(3)

    with metric_col1:
        st.metric(
            "Average Visual Saliency",
            f"{saliency:.2f}" if isinstance(saliency, (int, float)) else "--",
        )

    with metric_col2:
        st.metric(
            "Maximum Visual Saliency",
            f"{max_saliency:.2f}" if isinstance(max_saliency, (int, float)) else "--",
        )

    with metric_col3:
        st.metric(
            "Creative Design Score",
            f"{design_score:.2f}" if isinstance(design_score, (int, float)) else "--",
        )

    cols = st.columns(3)

    factors = [
        (
            "Visual Attention",
            "Uses image saliency analysis to identify visually prominent regions.",
        ),
        (
            "CTA Detection",
            "Uses OCR keyword matching to identify recognized action phrases.",
        ),
        (
            "Creative Quality",
            "Evaluates brightness, contrast, resolution and colour diversity.",
        ),
    ]

    for col, (title, description) in zip(cols, factors):

        with col:
            st.markdown(
                f"""
                <div class="quick-access-card">
                    <h4>{title}</h4>
                    <p>{description}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )


# =========================================================
# 12. CAMPAIGN PERFORMANCE
# =========================================================


def render_campaign_performance():

    render_page_intro(
        "CAMPAIGN ANALYTICS",
        "Campaign Performance",
        "Monitor advertising campaign metrics and performance indicators.",
    )

    st.markdown("### Campaign Performance Overview")

    st.info(
        "Campaign-level performance data is not available yet. "
        "Upload campaign data or connect an advertising platform "
        "to generate campaign reports."
    )

    st.markdown("---")

    st.markdown("### Metrics Available for Campaign Reporting")

    metrics = [
        ("Impressions", "Total number of times an advertisement is displayed."),
        ("Clicks", "Total clicks received by an advertisement."),
        ("Spend", "Total advertising expenditure."),
        ("Conversions", "Number of completed desired actions."),
        ("CTR", "Click-through rate calculated from clicks and impressions."),
        ("ROAS", "Return on advertising spend."),
    ]

    columns = st.columns(3)

    for index, (title, description) in enumerate(metrics):

        with columns[index % 3]:

            st.markdown(
                f"""
                <div class="quick-access-card">
                    <h4>{title}</h4>
                    <p>{description}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("---")

    st.markdown("### Data Integration")

    st.caption(
        "Supported next step: integrate campaign-level CSV data "
        "or advertising platform exports to enable performance "
        "comparison, trend analysis and ROAS reporting."
    )


# =========================================================
# 13. EXPLAINABLE AI
# =========================================================


def render_explainable_ai():

    render_page_intro(
        "MODEL TRANSPARENCY",
        "Explainable AI",
        "Understand the factors behind creative evaluation.",
    )

    if not has_current_analysis():

        st.info("Analyze a creative from the Overview dashboard first.")

        if st.button("Go to Dashboard", key="xai_dashboard"):
            navigate("Overview")

        return

    result = st.session_state.analysis_result
    analysis = get_analysis_data()

    st.markdown("### Current Creative")

    image_col, details_col = st.columns(2, gap="large")

    with image_col:

        st.image(st.session_state.uploaded_image_bytes, use_container_width=True)

    with details_col:

        st.markdown("### AI Evaluation Summary")

        definitions = [
            ("Design Score", "Updated Design Score", "Design Score"),
            ("Colour Diversity", "Colour Diversity Score"),
            ("Average Saliency", "Average Saliency Score"),
            ("Brightness", "Brightness Score"),
            ("Contrast", "Contrast Score"),
        ]

        for label, *keys in definitions:

            value = read_metric(analysis, *keys)

            st.write(f"**{label}:** {metric_text(value)}")

    st.markdown("---")

    st.markdown("### Heuristic Score Breakdown")

    brightness = read_metric(result, "Brightness Score")
    contrast = read_metric(result, "Contrast Score")
    resolution = read_metric(result, "Resolution Score")
    colour_diversity = read_metric(
        result, "Colour Diversity Score", "Color Diversity Score"
    )

    components = {
        "Brightness": brightness,
        "Contrast": contrast,
        "Resolution": resolution,
        "Colour Diversity": colour_diversity,
    }

    if all(
        isinstance(value, (int, float)) and np.isfinite(value)
        for value in components.values()
    ):
        contributions = {name: value * 0.25 for name, value in components.items()}

        breakdown_df = pd.DataFrame(
            {
                "Component": list(components.keys()),
                "Component Score": list(components.values()),
                "Weighted Contribution": list(contributions.values()),
            }
        )

        st.dataframe(breakdown_df.round(2), use_container_width=True, hide_index=True)

        st.markdown("#### Score Contribution")

        fig = go.Figure(
            go.Bar(
                x=breakdown_df["Weighted Contribution"],
                y=breakdown_df["Component"],
                orientation="h",
                text=[
                    f"{value:.2f}" for value in breakdown_df["Weighted Contribution"]
                ],
                textposition="outside",
            )
        )

        fig.update_layout(
            height=280,
            margin=dict(l=20, r=50, t=15, b=35),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#cbd5e1"),
            xaxis=dict(
                title="Weighted Contribution",
                showgrid=True,
                gridcolor="rgba(148,163,184,0.12)",
                range=[0, 30],
                tickangle=0,
            ),
            yaxis=dict(
                autorange="reversed",
                tickangle=0,
                automargin=True,
            ),
            showlegend=False,
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False},
            key="xai_contribution_chart",
        )

        st.info(
            "Each component contributes 25% to the Updated Design Score. "
            "This is a breakdown of the project's scoring formula, "
            "not SHAP or a trained model explanation."
        )

    else:
        st.warning(
            "Complete component scores are not available "
            "to generate the score breakdown."
        )


# =========================================================
# 14. BATCH ANALYSIS
# =========================================================


def render_batch_analysis():

    render_page_intro(
        "BULK CREATIVE EVALUATION",
        "Batch Analysis",
        "Analyze multiple advertisement creatives.",
    )

    uploaded_files = st.file_uploader(
        "Select multiple advertisement images",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        key="batch_uploader",
    )

    if not uploaded_files:
        st.info("Select multiple images to begin.")
        return

    total_size = sum(len(file.getvalue()) for file in uploaded_files)

    st.write(f"Selected files: {len(uploaded_files)}")

    st.write(f"Total size: {total_size / (1024 * 1024):.2f} MB")
    st.caption("Supported formats: JPG, JPEG, PNG, WEBP · " "Maximum 10 MB per image.")

    if st.button("Start Batch Analysis", key="batch_start", type="primary"):

        results = []

        progress = st.progress(0)
        status = st.empty()

        for index, file in enumerate(uploaded_files):

            filename = file.name
            image_bytes = file.getvalue()

            status.write(f"Analyzing {index + 1}/{len(uploaded_files)}: {filename}")

            try:

                if len(image_bytes) > MAX_FILE_SIZE:
                    raise ValueError("Image exceeds 10 MB.")

                response = analyze_image(image_bytes, filename)

                analysis = response.get("analysis", response)

                results.append(
                    {
                        "Filename": filename,
                        "Design Score": metric_text(
                            read_metric(
                                analysis, "Updated Design Score", "Design Score"
                            )
                        ),
                        "Saliency": metric_text(
                            read_metric(analysis, "Average Saliency Score")
                        ),
                        "Status": "Success",
                    }
                )

            except Exception as error:

                results.append(
                    {
                        "Filename": filename,
                        "Design Score": "--",
                        "Saliency": "--",
                        "Status": f"Failed: {error}",
                    }
                )

            progress.progress((index + 1) / len(uploaded_files))

        st.session_state.batch_results = results

        status.success("Batch processing completed.")

    if st.session_state.batch_results:

        st.markdown("### Batch Results")

        df = pd.DataFrame(st.session_state.batch_results)

        st.dataframe(df, use_container_width=True, hide_index=True)

        st.download_button(
            "Download CSV Results",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="creative_batch_analysis.csv",
            mime="text/csv",
            key="batch_download",
        )


# =========================================================
# 15. PDF REPORT GENERATOR
# =========================================================


def generate_pdf_report(result):

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
    )

    analysis = result.get("analysis", result)

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40,
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Creative Intelligence AI", styles["Title"]))

    story.append(
        Paragraph("Advertisement Creative Analysis Report", styles["Heading2"])
    )
    story.append(
        Paragraph(
            "Platform Version: Creative Intelligence AI v1.0",
            styles["Normal"],
        )
    )

    story.append(Spacer(1, 8))

    story.append(
        Paragraph(
            f"Generated: {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
            styles["Normal"],
        )
    )

    story.append(Spacer(1, 20))

    story.append(Paragraph("Image Information", styles["Heading2"]))

    image_data = [
        ["Property", "Value"],
        [
            "Filename",
            str(result.get("filename", st.session_state.uploaded_filename or "--")),
        ],
        ["Width", str(result.get("image_width", "--"))],
        ["Height", str(result.get("image_height", "--"))],
        [
            "File Size",
            f"{len(st.session_state.uploaded_image_bytes or b'') / (1024 * 1024):.2f} MB",
        ],
    ]

    image_table = Table(image_data, colWidths=[150, 320])

    image_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#312E81")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )

    story.append(image_table)
    story.append(Spacer(1, 20))

    story.append(Paragraph("Creative Quality Metrics", styles["Heading2"]))

    definitions = [
        "Updated Design Score",
        "Design Score",
        "Colour Diversity Score",
        "Average Saliency Score",
        "Brightness Score",
        "Contrast Score",
        "Resolution Score",
        "Maximum Saliency",
        "Minimum Saliency",
    ]

    report_data = [["Metric", "Value"]]

    for key in definitions:

        value = read_metric(analysis, key)

        if value is not None:
            report_data.append([key, str(value)])

    if len(report_data) == 1:
        report_data.append(["Metrics", "Not available"])

    metrics_table = Table(report_data, colWidths=[250, 220])

    metrics_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#312E81")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )

    story.append(metrics_table)
    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "This report contains data returned by the backend. "
            "Missing values have not been estimated.",
            styles["Normal"],
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# =========================================================
# 16. REPORTS PAGE
# =========================================================


def render_reports():

    render_page_intro(
        "ANALYSIS DOCUMENTATION",
        "Reports",
        "Review and export your creative analysis results.",
    )

    if not has_current_analysis():

        st.info(
            "No completed analysis available. "
            "Analyze a creative from the Overview dashboard."
        )

        if st.button("Go to Dashboard", key="reports_dashboard"):
            navigate("Overview")

        return

    result = st.session_state.analysis_result
    analysis = get_analysis_data()

    st.markdown("### Report Summary")

    st.write(f"**Creative:** {st.session_state.uploaded_filename}")

    st.write(f"**Generated:** {datetime.now().strftime('%d %B %Y, %I:%M %p')}")

    st.markdown("---")

    columns = st.columns(3)

    metrics = [
        ("Design Score", read_metric(analysis, "Updated Design Score", "Design Score")),
        ("Average Saliency", read_metric(analysis, "Average Saliency Score")),
        ("Colour Diversity", read_metric(analysis, "Colour Diversity Score")),
    ]

    for column, (label, value) in zip(columns, metrics):

        with column:
            st.metric(label, metric_text(value))

    st.markdown("---")

    try:

        pdf_bytes = generate_pdf_report(result)

        st.download_button(
            "Download PDF Report",
            data=pdf_bytes,
            file_name="creative_analysis_report.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True,
            key="pdf_download",
        )

    except Exception as error:

        st.error(f"PDF generation failed: {error}")


# =========================================================
# 17. FOOTER
# =========================================================


def render_footer():

    st.markdown(
        """
        <div class="app-footer">
            <p>Creative Intelligence AI</p>
            <span>
                AI-Powered Advertisement Analytics
                · Built with Python, Streamlit & FastAPI
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# 18. MAIN APPLICATION ROUTER
# =========================================================


def render_app():

    render_sidebar()

    render_brand_header()

    active_page = st.session_state.active_page

    if active_page == "Overview":

        render_overview()

    elif active_page == "CTA Intelligence":

        render_cta_intelligence()

    elif active_page == "CTR Intelligence":

        render_ctr_intelligence()

    elif active_page == "Campaign Performance":

        render_campaign_performance()

    elif active_page == "Explainable AI":

        render_explainable_ai()

    elif active_page == "Batch Analysis":

        render_batch_analysis()

    elif active_page == "Reports":

        render_reports()

    render_footer()

    # =========================================================
    # 19. RUN APPLICATION
    # =========================================================


render_app()
