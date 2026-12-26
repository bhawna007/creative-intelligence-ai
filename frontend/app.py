import os
import io
import json
import hashlib
from datetime import datetime

import requests
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image as ReportImage,
)

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Creative Intelligence AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# CONFIGURATION
# =========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSS_PATH = os.path.join(BASE_DIR, "style.css")

BACKEND_URL = os.getenv(
    "BACKEND_URL", "https://creative-intelligence-ai-api.onrender.com"
).rstrip("/")

API_URL = f"{BACKEND_URL}/upload-image"

APP_NAME = "Creative Intelligence AI"


# =========================================================
# LOAD CSS
# =========================================================


def load_css():
    if os.path.exists(CSS_PATH):
        with open(CSS_PATH, "r", encoding="utf-8") as file:
            st.markdown(f"<style>{file.read()}</style>", unsafe_allow_html=True)


load_css()


# =========================================================
# SESSION STATE
# =========================================================

DEFAULT_STATE = {
    "page": "Overview",
    "analysis_result": None,
    "uploaded_image": None,
    "uploaded_filename": None,
    "uploaded_file_id": None,
    "last_error": None,
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# HELPER FUNCTIONS
# =========================================================


def safe_float(value, default=None):
    try:
        if value is None or value == "":
            return default

        if isinstance(value, str):
            value = value.replace("%", "").replace(",", "").strip()

        return float(value)
    except (ValueError, TypeError):
        return default


def format_number(value, decimals=2):
    number = safe_float(value)

    if number is None:
        return "—"

    return f"{number:,.{decimals}f}"


def find_value(data, possible_keys, default=None):
    """
    Search common response keys recursively.
    This helps accommodate different backend response structures.
    """
    if not isinstance(data, dict):
        return default

    for key in possible_keys:
        if key in data and data[key] is not None:
            return data[key]

    for value in data.values():
        if isinstance(value, dict):
            result = find_value(value, possible_keys, None)
            if result is not None:
                return result

    return default


def normalize_score(value):
    number = safe_float(value)

    if number is None:
        return None

    # Convert 0-1 scores into a 0-100 scale.
    if 0 <= number <= 1:
        number *= 100

    return max(0, min(100, number))


def get_analysis_data():
    result = st.session_state.get("analysis_result")

    if isinstance(result, dict):
        return result

    return {}


def get_design_score(result):
    value = find_value(
        result,
        [
            "design_score",
            "overall_score",
            "creative_score",
            "quality_score",
            "visual_quality_score",
            "score",
        ],
    )

    return normalize_score(value)


def get_colour_score(result):
    value = find_value(
        result,
        [
            "color_diversity",
            "colour_diversity",
            "color_score",
            "colour_score",
            "color_diversity_score",
        ],
    )

    return normalize_score(value)


def get_saliency_score(result):
    value = find_value(
        result,
        [
            "saliency_score",
            "average_saliency",
            "saliency",
            "visual_attention_score",
        ],
    )

    return normalize_score(value)


def get_ctr(result):
    value = find_value(
        result,
        [
            "ctr",
            "predicted_ctr",
            "click_through_rate",
            "ctr_prediction",
        ],
    )

    number = safe_float(value)

    if number is None:
        return None

    return number


def get_insights(result):
    value = find_value(
        result,
        [
            "insights",
            "recommendations",
            "ai_insights",
            "creative_insights",
            "suggestions",
        ],
        [],
    )

    if isinstance(value, str):
        return [value]

    if isinstance(value, list):
        return value

    return []


def get_quality_metrics(result):
    possible_keys = [
        "quality_metrics",
        "design_metrics",
        "visual_metrics",
        "scores",
        "metrics",
    ]

    for key in possible_keys:
        value = result.get(key)

        if isinstance(value, dict):
            return value

    return {}


def get_image_bytes():
    return st.session_state.get("uploaded_image")


def has_analysis():
    return bool(st.session_state.get("analysis_result"))


# =========================================================
# UI COMPONENTS
# =========================================================


def section_heading(eyebrow, heading, subtitle=None):
    subtitle_html = f'<p class="ci-section-subtitle">{subtitle}</p>' if subtitle else ""

    st.markdown(
        f"""
        <div class="ci-section-heading">
            <div class="ci-eyebrow">{eyebrow}</div>
            <h2>{heading}</h2>
            {subtitle_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def panel(title, subtitle=None, icon="✦"):
    subtitle_html = f'<p class="ci-panel-subtitle">{subtitle}</p>' if subtitle else ""

    st.markdown(
        f"""
        <div class="ci-panel-heading">
            <div class="ci-panel-icon">{icon}</div>
            <div>
                <h3>{title}</h3>
                {subtitle_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label, value, note, icon, color_class):
    st.markdown(
        f"""
        <div class="ci-dashboard-kpi {color_class}">
            <div class="ci-kpi-top">
                <span class="ci-kpi-label">{label}</span>
                <span class="ci-kpi-icon">{icon}</span>
            </div>
            <div class="ci-kpi-value">{value}</div>
            <div class="ci-kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def circular_score(score):
    if score is None:
        score = 0

    score = max(0, min(100, score))

    st.markdown(
        f"""
        <div class="ci-score-circle"
             style="--score:{score * 3.6}deg;">
            <div class="ci-score-inner">
                <strong>{score:.0f}</strong>
                <span>/ 100</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def progress_row(label, value):
    if value is None:
        display_value = "—"
        width = 0
    else:
        value = max(0, min(100, value))
        display_value = f"{value:.1f}%"
        width = value

    st.markdown(
        f"""
        <div class="ci-progress-row">
            <div class="ci-progress-info">
                <span>{label}</span>
                <strong>{display_value}</strong>
            </div>
            <div class="ci-progress-track">
                <div class="ci-progress-fill"
                     style="width:{width}%;">
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def empty_state(title, description, icon="✦"):
    st.markdown(
        f"""
        <div class="ci-empty-analysis">
            <div class="ci-empty-icon">{icon}</div>
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# CHARTS
# =========================================================


def style_chart(fig, height=280):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#AAB5D3", family="Inter, sans-serif", size=11),
        margin=dict(l=8, r=8, t=15, b=8),
        showlegend=False,
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            color="#8996B7",
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="rgba(150,160,200,0.10)",
            zeroline=False,
            color="#8996B7",
        ),
        hoverlabel=dict(
            bgcolor="#172142",
            bordercolor="#9560FF",
            font_color="#FFFFFF",
        ),
    )

    return fig


def create_quality_chart(result):
    metrics = get_quality_metrics(result)

    chart_labels = []
    chart_values = []

    if metrics:
        for key, value in metrics.items():
            number = normalize_score(value)

            if number is not None:
                chart_labels.append(str(key).replace("_", " ").title())
                chart_values.append(number)

    if not chart_values:
        fallback_metrics = [
            ("Design Quality", get_design_score(result)),
            ("Colour Diversity", get_colour_score(result)),
            ("Average Saliency", get_saliency_score(result)),
        ]

        for label, value in fallback_metrics:
            if value is not None:
                chart_labels.append(label)
                chart_values.append(value)

    if not chart_values:
        return None

    chart_df = pd.DataFrame(
        {
            "Metric": chart_labels,
            "Score": chart_values,
        }
    )

    fig = px.bar(
        chart_df,
        x="Metric",
        y="Score",
        text="Score",
    )

    fig.update_traces(
        marker=dict(
            color="#9560FF",
            line=dict(width=0),
        ),
        texttemplate="%{text:.0f}",
        textposition="outside",
        cliponaxis=False,
    )

    fig.update_yaxes(
        range=[0, 110],
        title=None,
    )

    fig.update_xaxes(title=None)

    return style_chart(fig, 280)


# =========================================================
# UPLOAD AND API
# =========================================================


def run_creative_upload():
    st.markdown(
        """
        <div class="ci-upload-header">
            <div>
                <div class="ci-eyebrow">CREATIVE WORKSPACE</div>
                <h3>Upload your advertisement</h3>
                <p>Choose an image to begin AI-powered creative analysis.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Choose advertisement image",
        type=["jpg", "jpeg", "png", "webp"],
        key="main_creative_uploader",
        help="Supported formats: JPG, JPEG, PNG and WEBP.",
    )

    if uploaded_file is None:
        return

    image_bytes = uploaded_file.getvalue()

    if not image_bytes:
        st.warning("The selected image is empty.")
        return

    file_id = hashlib.sha256(image_bytes).hexdigest()

    # Clear old results when a different image is uploaded.
    if file_id != st.session_state.get("uploaded_file_id"):
        st.session_state.analysis_result = None
        st.session_state.uploaded_file_id = file_id
        st.session_state.uploaded_image = image_bytes
        st.session_state.uploaded_filename = uploaded_file.name
        st.session_state.last_error = None

    st.markdown('<div class="ci-upload-preview">', unsafe_allow_html=True)

    preview_col, details_col = st.columns([1, 1.5])

    with preview_col:
        st.image(image_bytes, caption=uploaded_file.name, use_container_width=True)

    with details_col:
        st.markdown("### Creative selected")
        st.write(uploaded_file.name)
        st.caption(f"File size: {len(image_bytes) / 1024:.1f} KB")

        st.markdown(
            """
            <div class="ci-upload-status">
                <span class="ci-status-dot"></span>
                Image ready for analysis
            </div>
            """,
            unsafe_allow_html=True,
        )

        analyze_clicked = st.button(
            "✦  Analyze Creative",
            key="analyze_creative_button",
            type="primary",
            use_container_width=True,
        )

        if analyze_clicked:
            analyze_image(image_bytes, uploaded_file.name)

    st.markdown("</div>", unsafe_allow_html=True)


def analyze_image(image_bytes, filename):
    progress = st.progress(0, text="Preparing creative analysis...")

    try:
        progress.progress(20, text="Connecting to AI analysis API...")

        files = {"file": (filename, image_bytes, "application/octet-stream")}

        response = requests.post(API_URL, files=files, timeout=120)

        progress.progress(85, text="Processing analysis results...")

        response.raise_for_status()

        result = response.json()

        if not isinstance(result, dict):
            raise ValueError("Unexpected response received from backend.")

        st.session_state.analysis_result = result
        st.session_state.uploaded_image = image_bytes
        st.session_state.uploaded_filename = filename
        st.session_state.last_error = None

        progress.progress(100, text="Analysis completed!")

        st.success("Creative analysis completed successfully.")
        st.rerun()

    except requests.exceptions.Timeout:
        st.session_state.last_error = (
            "The analysis request timed out. Please try again."
        )
        st.error(st.session_state.last_error)

    except requests.exceptions.ConnectionError:
        st.session_state.last_error = (
            "Could not connect to the backend. Please check the API service."
        )
        st.error(st.session_state.last_error)

    except requests.exceptions.HTTPError:
        try:
            error_message = response.json()
        except Exception:
            error_message = response.text

        st.session_state.last_error = f"Backend returned an error: {error_message}"
        st.error(st.session_state.last_error)

    except (ValueError, json.JSONDecodeError) as error:
        st.session_state.last_error = str(error)
        st.error(f"Invalid analysis response: {error}")

    except Exception as error:
        st.session_state.last_error = str(error)
        st.error(f"Something went wrong: {error}")

    finally:
        progress.empty()


# =========================================================
# CURRENT ANALYSIS STATUS
# =========================================================


def render_current_analysis():
    result = get_analysis_data()

    if has_analysis():
        filename = st.session_state.get("uploaded_filename", "Creative image")

        score = get_design_score(result)

        score_text = f"{score:.0f}/100" if score is not None else "Analysis ready"

        status_text = "Analysis completed"

        status_class = "ci-analysis-complete"

    else:
        filename = "No creative uploaded yet"
        score_text = "Waiting for upload"
        status_text = "Awaiting creative"
        status_class = "ci-analysis-pending"

    st.markdown(
        f"""
        <div class="ci-current-analysis">
            <div class="ci-current-analysis-left">
                <div class="ci-current-analysis-icon">✦</div>
                <div>
                    <div class="ci-eyebrow">CURRENT ANALYSIS</div>
                    <h3>{filename}</h3>
                    <p>{score_text}</p>
                </div>
            </div>
            <div class="ci-current-analysis-right {status_class}">
                <span class="ci-status-dot"></span>
                {status_text}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# KPI SECTION
# =========================================================


def render_kpis(result):
    design_score = get_design_score(result)
    colour_score = get_colour_score(result)
    saliency_score = get_saliency_score(result)
    ctr = get_ctr(result)

    design_value = f"{design_score:.1f}" if design_score is not None else "—"

    colour_value = f"{colour_score:.1f}%" if colour_score is not None else "—"

    saliency_value = f"{saliency_score:.1f}%" if saliency_score is not None else "—"

    ctr_value = f"{ctr:.2f}%" if ctr is not None else "—"

    columns = st.columns(4, gap="medium")

    cards = [
        (
            "DESIGN QUALITY",
            design_value,
            "Overall creative score",
            "✧",
            "ci-kpi-purple",
        ),
        (
            "COLOUR DIVERSITY",
            colour_value,
            "Visual colour analysis",
            "◈",
            "ci-kpi-blue",
        ),
        (
            "AVERAGE SALIENCY",
            saliency_value,
            "Visual attention score",
            "◎",
            "ci-kpi-pink",
        ),
        (
            "CAMPAIGN CTR",
            ctr_value,
            "Backend-provided CTR",
            "↗",
            "ci-kpi-teal",
        ),
    ]

    for column, card in zip(columns, cards):
        with column:
            metric_card(*card)


# =========================================================
# AD ANALYSIS PANEL
# =========================================================


def render_ad_analysis(result):
    panel("Ad Analysis Results", "Visual intelligence and creative quality", "◈")

    image_bytes = get_image_bytes()

    if image_bytes:
        st.image(image_bytes, use_container_width=True)
    else:
        empty_state(
            "No creative available",
            "Upload an advertisement to view its analysis.",
            "▧",
        )

    filename = st.session_state.get("uploaded_filename", "Advertisement")

    st.caption(filename)

    score = get_design_score(result)

    score_col, label_col = st.columns([1, 1.3])

    with score_col:
        circular_score(score)

    with label_col:
        st.markdown("#### Design Quality")

        if score is None:
            st.write("Score not available")
        elif score >= 80:
            st.success("Excellent creative quality")
        elif score >= 60:
            st.info("Good creative quality")
        else:
            st.warning("Creative needs improvement")

        st.caption("Based on the available visual analysis metrics.")

    st.markdown("---")

    st.markdown("#### Creative Quality Metrics")

    progress_row("Design Quality", score)

    progress_row("Colour Diversity", get_colour_score(result))

    progress_row("Average Saliency", get_saliency_score(result))


# =========================================================
# PERFORMANCE OVERVIEW
# =========================================================


def render_performance_overview(result):
    panel(
        "Performance Overview", "Visual quality metrics from the current creative", "⌁"
    )

    fig = create_quality_chart(result)

    if fig is not None:
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        empty_state(
            "Performance data unavailable",
            "Upload and analyze a creative to see its visual metrics.",
            "⌁",
        )

    st.caption(
        "This chart represents current creative analysis metrics, "
        "not historical campaign performance."
    )


# =========================================================
# CREATIVE HIGHLIGHTS
# =========================================================


def render_creative_highlights(result):
    panel("Creative Highlights", "Key observations from your advertisement", "✧")

    score = get_design_score(result)
    colour = get_colour_score(result)
    saliency = get_saliency_score(result)

    highlights = []

    if score is not None:
        if score >= 80:
            highlights.append(
                (
                    "Strong visual quality",
                    "The creative has a strong overall design score.",
                )
            )
        elif score >= 60:
            highlights.append(
                ("Good visual foundation", "The design has a reasonable quality score.")
            )
        else:
            highlights.append(
                (
                    "Design improvement needed",
                    "Consider improving the overall visual composition.",
                )
            )

    if colour is not None:
        highlights.append(
            ("Colour analysis available", f"Colour diversity score: {colour:.1f}%.")
        )

    if saliency is not None:
        highlights.append(
            (
                "Attention analysis available",
                f"Average saliency score: {saliency:.1f}%.",
            )
        )

    if not highlights:
        empty_state(
            "No highlights yet", "Creative observations will appear after analysis."
        )
        return

    for title, description in highlights:
        st.markdown(
            f"""
            <div class="ci-highlight-item">
                <div class="ci-highlight-check">✓</div>
                <div>
                    <strong>{title}</strong>
                    <p>{description}</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# =========================================================
# CREATIVE INSIGHTS
# =========================================================


def render_creative_insights(result):
    panel("Creative Insights", "AI-generated observations and recommendations", "✦")

    insights = get_insights(result)

    if not insights:
        empty_state(
            "Insights will appear here",
            "Recommendations will be displayed when provided by the backend.",
        )
        return

    for index, insight in enumerate(insights, start=1):
        if isinstance(insight, dict):
            title = (
                insight.get("title") or insight.get("category") or f"Insight {index}"
            )

            description = (
                insight.get("description")
                or insight.get("message")
                or insight.get("recommendation")
                or str(insight)
            )
        else:
            title = f"Insight {index}"
            description = str(insight)

        st.markdown(
            f"""
            <div class="ci-insight-item">
                <div class="ci-insight-number">{index:02d}</div>
                <div>
                    <strong>{title}</strong>
                    <p>{description}</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# =========================================================
# OPTIMIZATION BANNER
# =========================================================


def render_optimization_banner():
    st.markdown(
        """
        <div class="ci-optimization-banner">
            <div class="ci-optimization-content">
                <div class="ci-eyebrow">CREATIVE INTELLIGENCE</div>
                <h3>Make every creative decision smarter.</h3>
                <p>
                    Use visual analysis and AI-powered insights
                    to improve your advertisement creatives.
                </p>
            </div>
            <div class="ci-optimization-icon">✦</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# OVERVIEW PAGE
# =========================================================


def render_overview():
    st.markdown(
        """
        <div class="ci-topbar">
            <div class="ci-top-search">
                <span>⌕</span>
                <span>Search your creative workspace...</span>
            </div>
            <div class="ci-top-status">
                <span class="ci-status-dot"></span>
                AI Engine Connected
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="ci-welcome">
            <div class="ci-welcome-content">
                <div class="ci-eyebrow">CREATIVE INTELLIGENCE PLATFORM</div>
                <h1>Welcome to Creative Intelligence AI</h1>
                <p>
                    Transform your advertisements with AI-powered
                    design intelligence and visual analysis.
                </p>
            </div>
            <div class="ci-welcome-decoration">✦</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_current_analysis()

    with st.expander(
        "＋  Upload or change advertisement creative", expanded=not has_analysis()
    ):
        run_creative_upload()

    result = get_analysis_data()

    if has_analysis():
        st.markdown(
            '<div class="ci-analysis-ready-banner">'
            "✓  Creative analysis data loaded successfully"
            "</div>",
            unsafe_allow_html=True,
        )

    st.markdown('<div class="ci-section-gap"></div>', unsafe_allow_html=True)

    section_heading(
        "PERFORMANCE SNAPSHOT",
        "Creative Overview",
        "A quick view of your current advertisement analysis.",
    )

    render_kpis(result)

    st.markdown('<div class="ci-section-gap"></div>', unsafe_allow_html=True)

    left, right = st.columns([1, 1.25], gap="large")

    with left:
        with st.container(border=False):
            st.markdown('<div class="ci-panel">', unsafe_allow_html=True)
            render_ad_analysis(result)
            st.markdown("</div>", unsafe_allow_html=True)

    with right:
        with st.container(border=False):
            st.markdown('<div class="ci-panel">', unsafe_allow_html=True)
            render_performance_overview(result)
            st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="ci-section-gap"></div>', unsafe_allow_html=True)

    bottom_left, bottom_right = st.columns(2, gap="large")

    with bottom_left:
        st.markdown('<div class="ci-panel">', unsafe_allow_html=True)
        render_creative_highlights(result)
        st.markdown("</div>", unsafe_allow_html=True)

    with bottom_right:
        st.markdown('<div class="ci-panel">', unsafe_allow_html=True)
        render_creative_insights(result)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="ci-section-gap"></div>', unsafe_allow_html=True)

    render_optimization_banner()


# =========================================================
# CREATIVE ANALYSIS PAGE
# =========================================================


def render_creative_analysis():
    section_heading(
        "CREATIVE WORKSPACE",
        "Creative Analysis",
        "Upload and evaluate your advertisement creative.",
    )

    with st.container(border=False):
        st.markdown('<div class="ci-panel">', unsafe_allow_html=True)
        run_creative_upload()
        st.markdown("</div>", unsafe_allow_html=True)

    if has_analysis():
        st.markdown('<div class="ci-section-gap"></div>', unsafe_allow_html=True)

        result = get_analysis_data()

        col1, col2 = st.columns(2)

        with col1:
            st.markdown('<div class="ci-panel">', unsafe_allow_html=True)
            render_ad_analysis(result)
            st.markdown("</div>", unsafe_allow_html=True)

        with col2:
            st.markdown('<div class="ci-panel">', unsafe_allow_html=True)
            render_creative_insights(result)
            st.markdown("</div>", unsafe_allow_html=True)


# =========================================================
# CTA INTELLIGENCE PAGE
# =========================================================


def render_cta_intelligence():
    section_heading(
        "CONVERSION DESIGN",
        "CTA Intelligence",
        "Understand the visual effectiveness of call-to-action elements.",
    )

    result = get_analysis_data()

    panel(
        "Call-to-Action Analysis", "CTA-specific data from your creative analysis", "◎"
    )

    cta_data = find_value(
        result,
        [
            "cta_analysis",
            "cta_intelligence",
            "call_to_action",
            "cta",
        ],
    )

    if isinstance(cta_data, dict):
        st.json(cta_data)
    elif isinstance(cta_data, list) and cta_data:
        for item in cta_data:
            st.write(item)
    else:
        empty_state(
            "CTA analysis not available",
            "CTA metrics will appear when the backend provides CTA-specific analysis.",
        )


# =========================================================
# CTR INTELLIGENCE PAGE
# =========================================================


def render_ctr_intelligence():
    section_heading(
        "PERFORMANCE INTELLIGENCE",
        "CTR Intelligence",
        "Explore click-through-rate information when available.",
    )

    result = get_analysis_data()

    panel("Click-Through Rate", "CTR data supplied by the backend", "↗")

    ctr = get_ctr(result)

    if ctr is not None:
        st.metric("Click-through rate", f"{ctr:.2f}%")
    else:
        empty_state(
            "CTR data not available",
            "No CTR value has been returned by the current analysis API. "
            "Campaign CTR requires campaign performance data.",
        )


# =========================================================
# CAMPAIGN PERFORMANCE PAGE
# =========================================================


def render_campaign_performance():
    section_heading(
        "CAMPAIGN INTELLIGENCE",
        "Campaign Performance",
        "Campaign-level performance requires advertising platform data.",
    )

    result = get_analysis_data()

    campaign_data = find_value(
        result,
        [
            "campaign_performance",
            "campaign_data",
            "campaign_metrics",
        ],
    )

    if isinstance(campaign_data, list) and campaign_data:
        st.dataframe(
            pd.DataFrame(campaign_data), use_container_width=True, hide_index=True
        )

    elif isinstance(campaign_data, dict) and campaign_data:
        st.json(campaign_data)

    else:
        empty_state(
            "Campaign data not connected",
            "Connect real campaign data to view impressions, clicks, "
            "conversions, spend, CPC and ROAS.",
        )


# =========================================================
# EXPLAINABLE AI PAGE
# =========================================================


def render_explainable_ai():
    section_heading(
        "MODEL TRANSPARENCY",
        "Explainable AI",
        "Understand the model outputs and available feature explanations.",
    )

    result = get_analysis_data()

    panel("Model Explanation", "Feature importance and explanation data", "✧")

    explanation = find_value(
        result,
        [
            "explainability",
            "explanation",
            "shap_values",
            "feature_importance",
            "model_explanation",
        ],
    )

    if isinstance(explanation, dict) and explanation:
        st.json(explanation)

    elif isinstance(explanation, list) and explanation:
        st.dataframe(
            pd.DataFrame(explanation), use_container_width=True, hide_index=True
        )

    else:
        empty_state(
            "Explanation data unavailable",
            "Model explanation data will appear when returned by the backend.",
        )


# =========================================================
# BATCH ANALYSIS PAGE
# =========================================================


def render_batch_analysis():
    section_heading(
        "MULTI-CREATIVE WORKSPACE",
        "Batch Analysis",
        "Analyze multiple advertisement creatives.",
    )

    panel("Batch Creative Upload", "Select multiple images for batch processing", "▧")

    files = st.file_uploader(
        "Upload multiple creatives",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        key="batch_creative_uploader",
    )

    if files:
        st.info(f"{len(files)} creative image(s) selected.")

        preview_columns = st.columns(min(3, len(files)))

        for index, uploaded in enumerate(files):
            with preview_columns[index % len(preview_columns)]:
                st.image(uploaded, caption=uploaded.name, use_container_width=True)

        st.warning(
            "Batch processing is not connected to the current "
            "single-image API endpoint."
        )

    else:
        empty_state(
            "No batch files selected",
            "Choose multiple advertisement images to prepare a batch.",
        )


# =========================================================
# REPORT GENERATION
# =========================================================


def create_csv_report(result):
    report_data = {
        "Metric": [
            "Design Quality",
            "Colour Diversity",
            "Average Saliency",
            "Campaign CTR",
        ],
        "Value": [
            get_design_score(result),
            get_colour_score(result),
            get_saliency_score(result),
            get_ctr(result),
        ],
    }

    df = pd.DataFrame(report_data)

    return df.to_csv(index=False).encode("utf-8")


def create_pdf_report(result):
    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=40,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#39246B"),
        fontSize=22,
        leading=28,
        spaceAfter=8,
    )

    heading_style = ParagraphStyle(
        "ReportHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#5635A5"),
        fontSize=13,
        spaceBefore=18,
        spaceAfter=10,
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
    )

    story = []

    story.append(Paragraph("Creative Intelligence AI", title_style))

    story.append(Paragraph("Advertisement Creative Analysis Report", body_style))

    story.append(Spacer(1, 12))

    story.append(
        Paragraph(
            f"Generated: {datetime.now().strftime('%d %B %Y, %I:%M %p')}", body_style
        )
    )

    story.append(Paragraph("Analysis Summary", heading_style))

    filename = st.session_state.get("uploaded_filename", "Not available")

    story.append(Paragraph(f"Creative file: {filename}", body_style))

    story.append(Spacer(1, 12))

    table_data = [
        ["Metric", "Value"],
        [
            "Design Quality",
            format_number(get_design_score(result)),
        ],
        [
            "Colour Diversity",
            format_number(get_colour_score(result)),
        ],
        [
            "Average Saliency",
            format_number(get_saliency_score(result)),
        ],
        [
            "Campaign CTR",
            (
                f"{get_ctr(result):.2f}%"
                if get_ctr(result) is not None
                else "Not available"
            ),
        ],
    ]

    report_table = Table(table_data, colWidths=[3.2 * inch, 2.4 * inch])

    report_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#39246B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D9D9E5")),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F7F5FC")),
                ("PADDING", (0, 0), (-1, -1), 9),
            ]
        )
    )

    story.append(report_table)

    story.append(Paragraph("Creative Insights", heading_style))

    insights = get_insights(result)

    if insights:
        for insight in insights:
            if isinstance(insight, dict):
                text = (
                    insight.get("description")
                    or insight.get("message")
                    or insight.get("recommendation")
                    or str(insight)
                )
            else:
                text = str(insight)

            story.append(Paragraph(f"• {text}", body_style))
            story.append(Spacer(1, 5))
    else:
        story.append(
            Paragraph(
                "No additional insights were provided by the analysis API.", body_style
            )
        )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "This report contains only values returned by the "
            "available analysis API. Missing campaign metrics are "
            "not estimated or fabricated.",
            body_style,
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# =========================================================
# REPORTS PAGE
# =========================================================


def render_reports():
    section_heading(
        "EXPORT CENTER", "Reports", "Download your creative analysis results."
    )

    if not has_analysis():
        empty_state(
            "No report available",
            "Analyze an advertisement first to generate a report.",
        )
        return

    result = get_analysis_data()

    panel("Analysis Report", "Export the current creative analysis", "▤")

    filename = st.session_state.get("uploaded_filename", "creative")

    safe_filename = os.path.splitext(filename)[0]
    safe_filename = "".join(
        c if c.isalnum() or c in "-_" else "_" for c in safe_filename
    )

    col1, col2 = st.columns(2)

    with col1:
        csv_data = create_csv_report(result)

        st.download_button(
            "↓  Download CSV Report",
            data=csv_data,
            file_name=f"{safe_filename}_analysis.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with col2:
        pdf_data = create_pdf_report(result)

        st.download_button(
            "↓  Download PDF Report",
            data=pdf_data,
            file_name=f"{safe_filename}_analysis.pdf",
            mime="application/pdf",
            use_container_width=True,
        )


# =========================================================
# SIDEBAR
# =========================================================


def render_sidebar():
    with st.sidebar:
        st.markdown(
            """
            <div class="ci-sidebar-brand">
                <div class="ci-brand-logo">🧠</div>
                <div class="ci-brand-text">
                    <strong>Creative Intelligence</strong>
                    <span>AI PLATFORM</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="ci-sidebar-divider"></div>', unsafe_allow_html=True)

        st.markdown(
            '<div class="ci-sidebar-label">MAIN MENU</div>', unsafe_allow_html=True
        )

        pages = [
            "Overview",
            "Creative Analysis",
            "CTA Intelligence",
            "CTR Intelligence",
            "Campaign Performance",
            "Explainable AI",
            "Batch Analysis",
            "Reports",
        ]

        icons = {
            "Overview": "⌂",
            "Creative Analysis": "◈",
            "CTA Intelligence": "◎",
            "CTR Intelligence": "↗",
            "Campaign Performance": "▥",
            "Explainable AI": "✧",
            "Batch Analysis": "▦",
            "Reports": "▤",
        }

        selected_page = st.radio(
            "Navigation",
            pages,
            index=(
                pages.index(st.session_state.page)
                if st.session_state.page in pages
                else 0
            ),
            format_func=lambda page: f"{icons[page]}   {page}",
            label_visibility="collapsed",
            key="sidebar_navigation",
        )

        st.session_state.page = selected_page

        st.markdown(
            """
            <div class="ci-sidebar-bottom">
                <div class="ci-sidebar-engine">
                    <span class="ci-status-dot"></span>
                    AI Engine
                    <strong>Online</strong>
                </div>
                <div class="ci-sidebar-version">
                    Creative Intelligence AI · v1.0
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# =========================================================
# PAGE ROUTER
# =========================================================


def render_page():
    page = st.session_state.page

    if page == "Overview":
        render_overview()

    elif page == "Creative Analysis":
        render_creative_analysis()

    elif page == "CTA Intelligence":
        render_cta_intelligence()

    elif page == "CTR Intelligence":
        render_ctr_intelligence()

    elif page == "Campaign Performance":
        render_campaign_performance()

    elif page == "Explainable AI":
        render_explainable_ai()

    elif page == "Batch Analysis":
        render_batch_analysis()

    elif page == "Reports":
        render_reports()

    else:
        render_overview()


# =========================================================
# MAIN APPLICATION
# =========================================================


def main():
    render_sidebar()
    render_page()


if __name__ == "__main__":
    main()
