import os
import io
import json
import mimetypes
import requests
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from pathlib import Path
from datetime import datetime

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Creative Intelligence AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

BASE_DIR = Path(__file__).resolve().parent
CSS_PATH = BASE_DIR / "style.css"

API_BASE_URL = os.getenv(
    "API_BASE_URL", "https://creative-intelligence-ai-api.onrender.com"
).rstrip("/")

UPLOAD_ENDPOINT = f"{API_BASE_URL}/upload-image"


# =========================================================
# LOAD CSS
# =========================================================


def load_css():
    if CSS_PATH.exists():
        css = CSS_PATH.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    else:
        st.warning("style.css file not found in frontend folder.")


load_css()


# =========================================================
# SESSION STATE
# =========================================================

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

if "uploaded_image_bytes" not in st.session_state:
    st.session_state.uploaded_image_bytes = None

if "uploaded_filename" not in st.session_state:
    st.session_state.uploaded_filename = None

if "analysis_error" not in st.session_state:
    st.session_state.analysis_error = None


# =========================================================
# HELPER FUNCTIONS
# =========================================================


def safe_float(value, default=None):
    try:
        if value is None:
            return default

        if isinstance(value, str):
            value = value.replace("%", "").replace(",", "").strip()

        return float(value)
    except (ValueError, TypeError):
        return default


def find_value(data, possible_names):
    """
    Recursively searches analysis response for a matching key.
    """

    if isinstance(data, dict):

        for key, value in data.items():
            if key.lower().replace(" ", "_") in possible_names:
                return value

        for value in data.values():
            result = find_value(value, possible_names)

            if result is not None:
                return result

    elif isinstance(data, list):

        for item in data:
            result = find_value(item, possible_names)

            if result is not None:
                return result

    return None


def display_metric(label, value, suffix="", description=None):

    if value is None:
        st.metric(label, "Not available")
    else:
        number = safe_float(value)

        if number is not None:
            if number.is_integer():
                display_value = f"{int(number)}{suffix}"
            else:
                display_value = f"{number:.2f}{suffix}"
        else:
            display_value = f"{value}{suffix}"

        st.metric(label, display_value)

    if description:
        st.caption(description)


def flatten_dict(data, parent_key=""):
    """
    Converts nested analysis data into a flat dictionary.
    """

    items = {}

    if isinstance(data, dict):

        for key, value in data.items():

            new_key = f"{parent_key}.{key}" if parent_key else key

            if isinstance(value, dict):
                items.update(flatten_dict(value, new_key))

            elif isinstance(value, (list, tuple)):
                items[new_key] = json.dumps(value, ensure_ascii=False)

            else:
                items[new_key] = value

    else:
        items[parent_key or "result"] = data

    return items


# =========================================================
# BACKEND IMAGE ANALYSIS
# =========================================================


def analyze_image(uploaded_file):

    try:

        uploaded_file.seek(0)

        filename = getattr(uploaded_file, "name", "uploaded_image.png")

        content_type = (
            getattr(uploaded_file, "type", None)
            or mimetypes.guess_type(filename)[0]
            or "image/png"
        )

        if hasattr(uploaded_file, "getvalue"):
            image_bytes = uploaded_file.getvalue()
        else:
            image_bytes = uploaded_file.read()

        if not image_bytes:
            return None, "Uploaded image is empty."

        if len(image_bytes) > 10 * 1024 * 1024:
            return None, "Image size must be below 10 MB."

        files = {"file": (filename, image_bytes, content_type)}

        response = requests.post(UPLOAD_ENDPOINT, files=files, timeout=120)

        if response.status_code != 200:
            try:
                error_data = response.json()
                message = error_data.get("detail", response.text)
            except Exception:
                message = response.text

            return None, f"Backend error: {message}"

        result = response.json()

        if not isinstance(result, dict):
            return None, "Invalid response received from backend."

        if result.get("success") is False:
            return None, result.get("message", "Image analysis failed.")

        return result, None

    except requests.exceptions.Timeout:
        return None, "Backend request timed out. Please try again."

    except requests.exceptions.ConnectionError:
        return None, "Cannot connect to backend. Please check the API."

    except requests.exceptions.RequestException as error:
        return None, f"Request error: {str(error)}"

    except Exception as error:
        return None, f"Unexpected error: {str(error)}"


# =========================================================
# HEADER
# =========================================================


def render_header():

    st.markdown(
        """
        <div class="ci-top-header">
            <div class="ci-brand">
                <div class="ci-brand-logo">🧠</div>
                <div class="ci-brand-name">
                    CREATIVE <span>INTELLIGENCE AI</span>
                </div>
            </div>
            <div class="ci-header-tag">
                AI POWERED CREATIVE ANALYTICS
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


render_header()


# =========================================================
# TOP NAVIGATION
# =========================================================

PAGES = [
    "Overview",
    "Image Analysis",
    "Saliency",
    "CTA Analysis",
    "CTR Analysis",
    "Reports",
]

selected_page = st.radio(
    "Navigation",
    PAGES,
    horizontal=True,
    label_visibility="collapsed",
    key="main_navigation",
)

st.markdown("---")


# =========================================================
# WELCOME SECTION
# =========================================================


def render_welcome():

    st.markdown(
        """
        <div class="ci-welcome">
            <div class="ci-welcome-label">CREATIVE ANALYTICS PLATFORM</div>
            <h1>Creative Intelligence Dashboard</h1>
            <p>
                Analyze advertising creatives, understand visual attention,
                and explore campaign intelligence with AI.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# KPI CARDS
# =========================================================


def render_kpis():

    result = st.session_state.analysis_result

    if not result:
        image_status = "Waiting for image"
        design_score = "—"
        saliency_score = "—"
        analysis_status = "Not analyzed"

    else:

        analysis = result.get("analysis", result)

        score = find_value(
            analysis, {"design_score", "overall_score", "creative_score"}
        )

        saliency = find_value(analysis, {"saliency_score", "visual_attention_score"})

        design_score = (
            f"{safe_float(score):.1f}" if safe_float(score) is not None else "—"
        )

        saliency_score = (
            f"{safe_float(saliency):.1f}" if safe_float(saliency) is not None else "—"
        )

        image_status = "Image analyzed"
        analysis_status = "Completed"

    columns = st.columns(4)

    cards = [
        ("IMAGE STATUS", image_status, "🖼️", "ci-kpi-purple"),
        ("DESIGN SCORE", design_score, "✦", "ci-kpi-blue"),
        ("SALIENCY SCORE", saliency_score, "◉", "ci-kpi-pink"),
        ("ANALYSIS STATUS", analysis_status, "✓", "ci-kpi-teal"),
    ]

    for column, card in zip(columns, cards):

        label, value, icon, css_class = card

        with column:

            st.markdown(
                f"""
                <div class="ci-dashboard-kpi {css_class}">
                    <div class="ci-kpi-icon">{icon}</div>
                    <div class="ci-kpi-label">{label}</div>
                    <div class="ci-kpi-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# =========================================================
# IMAGE UPLOAD
# =========================================================


def render_upload_section():

    st.markdown("## Analyze Your Creative")
    st.caption("Upload an advertisement image to start AI-powered creative analysis.")

    uploaded_file = st.file_uploader(
        "Upload advertisement",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=False,
        key=f"creative_image_uploader_{selected_page}",
    )

    if uploaded_file is not None:

        st.image(uploaded_file, caption=uploaded_file.name, use_container_width=True)

        if st.button("✦ Analyze Creative", type="primary", use_container_width=True):

            with st.spinner("Analyzing your creative... Please wait."):

                result, error = analyze_image(uploaded_file)

            if error:

                st.session_state.analysis_error = error
                st.session_state.analysis_result = None

                st.error(error)

            else:

                st.session_state.analysis_result = result
                st.session_state.analysis_error = None
                st.session_state.uploaded_image_bytes = uploaded_file.getvalue()
                st.session_state.uploaded_filename = uploaded_file.name

                st.success("Image analysis completed successfully.")

                st.rerun()


# =========================================================
# ANALYSIS DATA
# =========================================================


def get_analysis_data():

    result = st.session_state.analysis_result

    if not result:
        return None

    return result.get("analysis", result)


# =========================================================
# IMAGE ANALYSIS PAGE
# =========================================================


def render_image_analysis():

    st.markdown("## Image Analysis")
    st.caption("Visual and creative quality analysis of your advertisement.")

    analysis = get_analysis_data()

    if not analysis:

        st.info("Upload an advertisement image to view its analysis.")

        render_upload_section()
        return

    left, right = st.columns([1.05, 1])

    with left:

        st.markdown("### Uploaded Advertisement")

        if st.session_state.uploaded_image_bytes:

            st.image(st.session_state.uploaded_image_bytes, use_container_width=True)

        else:

            st.info("Image preview is unavailable.")

        if st.session_state.uploaded_filename:
            st.caption(st.session_state.uploaded_filename)

    with right:

        st.markdown("### Creative Quality")

        score = find_value(
            analysis, {"design_score", "overall_score", "creative_score"}
        )

        score_value = safe_float(score)

        if score_value is not None:

            st.markdown(
                f"""
                <div class="ci-score-card">
                    <div class="ci-score-number">{score_value:.1f}</div>
                    <div class="ci-score-label">DESIGN SCORE</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        else:

            st.info("Design score is not available in the backend response.")

        quality_items = [
            ("Brightness", {"brightness", "brightness_score"}),
            ("Contrast", {"contrast", "contrast_score"}),
            ("Color Diversity", {"color_diversity", "color_score"}),
            ("Sharpness", {"sharpness", "sharpness_score"}),
        ]

        st.markdown("### Visual Quality Indicators")

        for label, keys in quality_items:

            value = find_value(analysis, keys)
            number = safe_float(value)

            if number is not None:

                st.write(f"**{label}** · {number:.2f}")

                normalized = max(0.0, min(number, 100.0))

                st.progress(int(normalized))

            else:

                st.write(f"**{label}** · Not available")

    st.markdown("---")

    st.markdown("### Technical Image Information")

    technical_columns = st.columns(4)

    metadata = st.session_state.analysis_result or {}

    technical_values = [
        (
            "Filename",
            metadata.get("filename", st.session_state.uploaded_filename or "—"),
        ),
        ("File Size", metadata.get("file_size", "—")),
        ("Width", metadata.get("width", "—")),
        ("Height", metadata.get("height", "—")),
    ]

    for column, (label, value) in zip(technical_columns, technical_values):

        with column:
            st.metric(label, str(value))


# =========================================================
# SALIENCY ANALYSIS PAGE
# =========================================================


def render_saliency():

    st.markdown("## Saliency Analysis")

    st.caption("Understand which areas of your advertisement attract visual attention.")

    analysis = get_analysis_data()

    if not analysis:

        st.info("Analyze an image first to view saliency results.")
        return

    score = find_value(analysis, {"saliency_score", "visual_attention_score"})

    attention = find_value(analysis, {"attention_map", "saliency_map", "heatmap"})

    left, right = st.columns([1, 1])

    with left:

        st.markdown("### Visual Attention Score")

        if score is not None:

            display_metric(
                "Saliency Score",
                score,
                description="Value returned by the image analysis backend.",
            )

        else:

            st.info("Saliency score is not available.")

    with right:

        st.markdown("### Attention Map")

        if isinstance(attention, str) and attention.startswith("data:image"):

            st.markdown(f'<img src="{attention}" width="100%">', unsafe_allow_html=True)

        elif isinstance(attention, str) and attention.startswith("http"):

            st.image(attention, use_container_width=True)

        else:

            st.info(
                "A saliency heatmap will appear here when the backend "
                "returns an image or image URL."
            )

    st.markdown("---")

    st.markdown("### Saliency Analysis Details")

    st.json(analysis, expanded=False)


# =========================================================
# CTA ANALYSIS PAGE
# =========================================================


def render_cta():

    st.markdown("## CTA Intelligence")

    st.caption("Analyze call-to-action elements and their placement in your creative.")

    analysis = get_analysis_data()

    if not analysis:

        st.info("Analyze an image first to view CTA analysis.")
        return

    cta_text = find_value(analysis, {"cta_text", "call_to_action", "detected_cta"})

    cta_score = find_value(
        analysis, {"cta_score", "cta_effectiveness", "cta_effectiveness_score"}
    )

    cta_position = find_value(analysis, {"cta_position", "button_position"})

    cta_detection = find_value(analysis, {"cta_detected", "has_cta"})

    columns = st.columns(3)

    with columns[0]:
        st.markdown("### Detected CTA")

        if cta_text is not None:
            st.write(str(cta_text))
        elif cta_detection is not None:
            st.write("Detected" if cta_detection else "Not detected")
        else:
            st.info("CTA detection data unavailable.")

    with columns[1]:
        st.markdown("### CTA Score")

        if cta_score is not None:
            display_metric("CTA Score", cta_score)
        else:
            st.info("No CTA score returned by backend.")

    with columns[2]:
        st.markdown("### CTA Placement")

        if cta_position is not None:
            st.write(str(cta_position))
        else:
            st.info("CTA placement data unavailable.")

    st.markdown("---")

    st.markdown("### CTA Analysis Response")
    st.json(analysis, expanded=False)


# =========================================================
# CTR ANALYSIS PAGE
# =========================================================


def render_ctr():

    st.markdown("## CTR Intelligence")

    st.caption("Explore click-through-rate metrics returned by the analysis backend.")

    analysis = get_analysis_data()

    if not analysis:

        st.info("Analyze an image first to view CTR intelligence.")
        return

    ctr = find_value(analysis, {"ctr", "predicted_ctr", "click_through_rate"})

    ctr_score = find_value(
        analysis, {"ctr_score", "click_potential", "click_potential_score"}
    )

    clicks = find_value(analysis, {"clicks", "predicted_clicks"})

    impressions = find_value(analysis, {"impressions", "predicted_impressions"})

    columns = st.columns(4)

    with columns[0]:
        display_metric("CTR", ctr, suffix="%")

    with columns[1]:
        display_metric("CTR Score", ctr_score)

    with columns[2]:
        display_metric("Clicks", clicks)

    with columns[3]:
        display_metric("Impressions", impressions)

    st.markdown("---")

    st.markdown("### CTR Analysis Details")

    if ctr is None and ctr_score is None:
        st.info(
            "CTR prediction is not currently available in the backend response. "
            "No estimated or dummy CTR value is being displayed."
        )

    st.json(analysis, expanded=False)


# =========================================================
# PERFORMANCE OVERVIEW
# =========================================================


def render_performance():

    st.markdown("## Performance Overview")

    analysis = get_analysis_data()

    if not analysis:

        st.info("Upload and analyze an image to explore performance data.")
        return

    ctr = find_value(analysis, {"ctr", "predicted_ctr", "click_through_rate"})

    score = find_value(analysis, {"design_score", "overall_score", "creative_score"})

    saliency = find_value(analysis, {"saliency_score", "visual_attention_score"})

    metric_data = {
        "Design Score": safe_float(score),
        "Saliency Score": safe_float(saliency),
        "CTR": safe_float(ctr),
    }

    available = {key: value for key, value in metric_data.items() if value is not None}

    if not available:

        st.info("Performance chart requires numerical metrics from the backend.")
        return

    figure = go.Figure()

    figure.add_trace(
        go.Bar(
            x=list(available.keys()),
            y=list(available.values()),
            text=[f"{value:.2f}" for value in available.values()],
            textposition="outside",
            marker=dict(
                color=["#8b5cf6", "#3b82f6", "#ec4899"][: len(available)],
                line=dict(width=0),
            ),
        )
    )

    figure.update_layout(
        height=340,
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=30, b=20),
        yaxis_title="Score / Value",
        showlegend=False,
    )

    st.plotly_chart(figure, use_container_width=True)


# =========================================================
# OPTIMIZATION INSIGHTS
# =========================================================


def render_optimization():

    st.markdown("## Optimization Insights")

    analysis = get_analysis_data()

    if not analysis:

        st.info("Analyze an image to explore optimization insights.")
        return

    insights = find_value(
        analysis,
        {"recommendations", "optimization_insights", "suggestions", "improvements"},
    )

    if isinstance(insights, list):

        for index, item in enumerate(insights, start=1):

            st.markdown(
                f"""
                <div class="ci-insight-item">
                    <strong>Insight {index}</strong><br>
                    {str(item)}
                </div>
                """,
                unsafe_allow_html=True,
            )

    elif isinstance(insights, str):

        st.write(insights)

    elif isinstance(insights, dict):

        for key, value in insights.items():

            st.markdown(f"**{key.replace('_', ' ').title()}**")
            st.write(value)

    else:

        st.info(
            "Optimization recommendations are not available "
            "in the current backend response."
        )


# =========================================================
# REPORTS PAGE
# =========================================================


def render_reports():

    st.markdown("## Reports & Export Center")

    st.caption("Download your creative analysis results for documentation and review.")

    result = st.session_state.analysis_result

    if not result:

        st.info("Complete an image analysis before generating a report.")
        return

    analysis = result.get("analysis", result)

    st.markdown("### Report Information")

    st.write(
        f"**Filename:** {result.get('filename', st.session_state.uploaded_filename or '—')}"
    )

    st.write(f"**Generated:** {datetime.now().strftime('%d %B %Y, %I:%M %p')}")

    flat_data = flatten_dict(result)

    report_df = pd.DataFrame(list(flat_data.items()), columns=["Metric", "Value"])

    st.markdown("### Analysis Report Preview")

    st.dataframe(report_df, use_container_width=True, hide_index=True)

    json_report = json.dumps(result, indent=4, ensure_ascii=False, default=str)

    csv_report = report_df.to_csv(index=False).encode("utf-8")

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            label="⬇ Download JSON Report",
            data=json_report,
            file_name="creative_intelligence_report.json",
            mime="application/json",
            use_container_width=True,
        )

    with col2:

        st.download_button(
            label="⬇ Download CSV Report",
            data=csv_report,
            file_name="creative_intelligence_report.csv",
            mime="text/csv",
            use_container_width=True,
        )

    st.markdown("---")

    st.markdown("### Original Advertisement")

    if st.session_state.uploaded_image_bytes:

        st.download_button(
            "⬇ Download Original Image",
            data=st.session_state.uploaded_image_bytes,
            file_name=st.session_state.uploaded_filename or "advertisement.png",
            mime="application/octet-stream",
        )


# =========================================================
# OVERVIEW PAGE
# =========================================================


def render_overview():

    render_welcome()

    render_kpis()

    st.markdown("---")

    render_upload_section()

    st.markdown("---")

    if st.session_state.analysis_result:

        render_image_analysis()

        st.markdown("---")

        render_performance()

        st.markdown("---")

        render_optimization()

    else:

        st.markdown("## Platform Modules")

        columns = st.columns(3)

        modules = [
            ("🖼️", "Image Analysis", "Creative quality and visual metrics."),
            ("◉", "Saliency Analysis", "Visual attention and heatmap analysis."),
            ("🎯", "CTA Intelligence", "Call-to-action detection and analysis."),
            ("📈", "CTR Intelligence", "Click-through-rate metrics."),
            ("📊", "Performance", "Creative performance overview."),
            ("📄", "Reports", "Export analysis results."),
        ]

        for index, module in enumerate(modules):

            with columns[index % 3]:

                icon, title, description = module

                st.markdown(
                    f"""
                    <div class="ci-module-card">
                        <div class="ci-module-icon">{icon}</div>
                        <h4>{title}</h4>
                        <p>{description}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


# =========================================================
# PAGE ROUTER
# =========================================================

if selected_page == "Overview":

    render_overview()

elif selected_page == "Image Analysis":

    render_image_analysis()

    st.markdown("---")

    render_upload_section()

elif selected_page == "Saliency":

    render_saliency()

elif selected_page == "CTA Analysis":

    render_cta()

elif selected_page == "CTR Analysis":

    render_ctr()

elif selected_page == "Reports":

    render_reports()


# =========================================================
# FOOTER
# =========================================================

st.markdown(
    """
    <div class="ci-footer">
        <div>CREATIVE INTELLIGENCE AI</div>
        <p>AI-Powered Advertisement Analysis & Design Intelligence</p>
        <span>Version 1.0 · Built with Streamlit & FastAPI</span>
    </div>
    """,
    unsafe_allow_html=True,
)
