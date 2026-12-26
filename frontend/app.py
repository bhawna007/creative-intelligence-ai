import os
import hashlib
import io

import requests
import streamlit as st
import pandas as pd
import plotly.express as px

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Creative Intelligence AI",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# LOAD CUSTOM CSS
# =========================================================

css_path = os.path.join(os.path.dirname(__file__), "style.css")

if os.path.exists(css_path):
    with open(css_path, "r", encoding="utf-8") as css_file:
        st.markdown(
            f"<style>{css_file.read()}</style>",
            unsafe_allow_html=True,
        )

# =========================================================
# BACKEND CONFIGURATION
# =========================================================

BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "https://creative-intelligence-ai-api.onrender.com",
).rstrip("/")
API_URL = f"{BACKEND_URL}/upload-image"

# =========================================================
# REUSABLE UI HELPERS
# =========================================================


def section_heading(eyebrow, heading, subtitle=None):
    subtitle_html = f'<p class="ci-subtitle">{subtitle}</p>' if subtitle else ""
    st.markdown(
        f"""
        <div class="ci-eyebrow">{eyebrow}</div>
        <h1 class="ci-title">{heading}</h1>
        {subtitle_html}
        """,
        unsafe_allow_html=True,
    )


def kpi_card(label, value, note):
    st.markdown(
        f"""
        <div class="ci-kpi">
            <div class="ci-kpi-label">{label}</div>
            <div class="ci-kpi-value">{value}</div>
            <div class="ci-kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def panel(eyebrow, heading, description):
    st.markdown(
        f"""
        <div class="ci-panel">
            <div class="ci-eyebrow">{eyebrow}</div>
            <h3>{heading}</h3>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_chart(fig):
    fig.update_layout(
        paper_bgcolor="#111832",
        plot_bgcolor="#111832",
        font=dict(color="#E9ECF8", family="Arial"),
        title_font=dict(size=17, color="#FFFFFF"),
        margin=dict(l=15, r=15, t=55, b=20),
        xaxis=dict(gridcolor="#26304F", zerolinecolor="#26304F"),
        yaxis=dict(gridcolor="#26304F", zerolinecolor="#26304F"),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    return fig


def circular_score(score):
    score_value = max(0, min(float(score), 100))
    score_angle = score_value * 3.6

    st.markdown(
        f"""
        <div style="
            width:170px;height:170px;border-radius:50%;
            background:conic-gradient(
                #9b5cff {score_angle}deg,
                #26304f {score_angle}deg 360deg
            );
            display:flex;align-items:center;justify-content:center;
            margin:18px auto;
            box-shadow:0 0 28px rgba(155,92,255,0.20);
        ">
            <div style="
                width:140px;height:140px;border-radius:50%;
                background:#111832;display:flex;flex-direction:column;
                align-items:center;justify-content:center;
            ">
                <div style="font-size:34px;font-weight:750;color:#fff;">
                    {score_value:.1f}
                </div>
                <div style="
                    font-size:11px;color:#9ba8c7;letter-spacing:1px;
                ">OUT OF 100</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def get_current_analysis():
    result = st.session_state.get("analysis_result")
    current_file_id = st.session_state.get("current_file_id")
    result_file_id = st.session_state.get("analysis_result_file_id")

    if result and current_file_id and result_file_id == current_file_id:
        return result

    return None


def create_reports(result, analysis):
    report_data = {
        "Filename": result.get("filename", ""),
        "Image Width": result.get("image_width", ""),
        "Image Height": result.get("image_height", ""),
        "File Size": result.get("file_size", ""),
        **analysis,
    }
    report_df = pd.DataFrame([report_data])
    csv_report = report_df.to_csv(index=False).encode("utf-8")

    pdf_buffer = io.BytesIO()
    pdf_doc = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=0.6 * inch,
        leftMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )

    styles = getSampleStyleSheet()
    story = [
        Paragraph("Creative Intelligence AI", styles["Title"]),
        Paragraph(
            "Advertisement Design Analysis Report",
            styles["Heading2"],
        ),
        Spacer(1, 20),
        Paragraph(
            f"Filename: {result.get('filename', '')}",
            styles["Normal"],
        ),
        Paragraph(
            "Image Dimensions: "
            f"{result.get('image_width', '')} x "
            f"{result.get('image_height', '')} pixels",
            styles["Normal"],
        ),
        Spacer(1, 20),
        Paragraph("Design Intelligence Metrics", styles["Heading2"]),
    ]

    table_data = [["Metric", "Score"]]
    for metric, value in analysis.items():
        try:
            formatted_value = f"{float(value):.4f}"
        except (TypeError, ValueError):
            formatted_value = str(value)
        table_data.append([str(metric), formatted_value])

    metrics_table = Table(
        table_data,
        colWidths=[3.5 * inch, 2 * inch],
    )
    metrics_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 8),
                ("ALIGN", (1, 1), (1, -1), "CENTER"),
            ]
        )
    )
    story.extend(
        [
            metrics_table,
            Spacer(1, 20),
            Paragraph(
                "Overall Updated Design Score",
                styles["Heading2"],
            ),
        ]
    )

    design_score = analysis.get("Updated Design Score")
    score_text = (
        f"{float(design_score):.2f}/100"
        if design_score is not None
        else "Not available"
    )
    story.extend(
        [
            Paragraph(score_text, styles["Title"]),
            Spacer(1, 15),
            Paragraph(
                "Note: Scores are based on the project's current "
                "heuristic computer vision analysis. They do not "
                "guarantee real-world advertising performance.",
                styles["Italic"],
            ),
        ]
    )

    pdf_doc.build(story)
    return csv_report, pdf_buffer.getvalue()


def render_analysis_results(result, show_export=True):
    analysis = result.get("analysis", {})

    st.divider()
    section_heading(
        "COMPUTER VISION / RESULTS",
        "Detailed Creative Analysis",
        "Visual quality metrics and image attention characteristics.",
    )

    # Design score cards
    st.markdown(
        '<div class="ci-panel-title">Design Quality Scores</div>',
        unsafe_allow_html=True,
    )

    score_items = [
        ("Brightness Score", "Brightness"),
        ("Contrast Score", "Contrast"),
        ("Resolution Score", "Resolution"),
        ("Design Score", "Design"),
        ("Colour Diversity Score", "Colour Diversity"),
        ("Updated Design Score", "Updated Design"),
    ]

    score_columns = st.columns(3)
    for index, (key, label) in enumerate(score_items):
        value = analysis.get(key)
        with score_columns[index % 3]:
            st.metric(
                label,
                f"{float(value):.2f}" if value is not None else "—",
            )

    # Visual attention
    st.markdown(
        '<div class="ci-panel-title">Visual Attention Analysis</div>',
        unsafe_allow_html=True,
    )

    saliency_items = [
        ("Average Saliency Score", "Average Saliency"),
        ("Maximum Saliency", "Maximum Saliency"),
        ("Minimum Saliency", "Minimum Saliency"),
    ]

    saliency_cols = st.columns(3)
    for col, (key, label) in zip(saliency_cols, saliency_items):
        value = analysis.get(key)
        col.metric(
            label,
            f"{float(value):.4f}" if value is not None else "—",
        )

    saliency_data = pd.DataFrame(
        {
            "Saliency Metric": [
                "Average Saliency",
                "Maximum Saliency",
                "Minimum Saliency",
            ],
            "Value": [
                analysis.get("Average Saliency Score") or 0,
                analysis.get("Maximum Saliency") or 0,
                analysis.get("Minimum Saliency") or 0,
            ],
        }
    )
    saliency_fig = px.bar(
        saliency_data,
        x="Saliency Metric",
        y="Value",
        title="Visual Attention Statistics",
        text_auto=".4f",
    )
    st.plotly_chart(
        style_chart(saliency_fig),
        use_container_width=True,
    )
    st.caption(
        "Saliency values represent algorithmic visual saliency, "
        "not measured human eye-tracking."
    )

    # Image information
    st.markdown(
        '<div class="ci-panel-title">Image Information</div>',
        unsafe_allow_html=True,
    )
    info1, info2, info3 = st.columns(3)
    info1.metric("Image Width", f"{result.get('image_width', '—')} px")
    info2.metric("Image Height", f"{result.get('image_height', '—')} px")
    info3.metric("File Size", f"{result.get('file_size', '—')} bytes")
    st.caption(f"Filename: {result.get('filename', 'Unknown')}")

    # Design score chart
    score_data = pd.DataFrame(
        {
            "Metric": [
                "Brightness",
                "Contrast",
                "Resolution",
                "Design",
                "Colour Diversity",
                "Updated Design",
            ],
            "Score": [
                analysis.get("Brightness Score") or 0,
                analysis.get("Contrast Score") or 0,
                analysis.get("Resolution Score") or 0,
                analysis.get("Design Score") or 0,
                analysis.get("Colour Diversity Score") or 0,
                analysis.get("Updated Design Score") or 0,
            ],
        }
    )
    fig = px.bar(
        score_data,
        x="Metric",
        y="Score",
        title="Advertisement Design Intelligence Scores",
        range_y=[0, 100],
        text_auto=".2f",
    )
    fig.update_traces(marker_color="#8957ff", textposition="outside")
    st.plotly_chart(style_chart(fig), use_container_width=True)

    # Colour diversity
    colour_score = analysis.get("Colour Diversity Score")
    if colour_score is not None:
        colour_data = pd.DataFrame(
            {
                "Category": ["Colour Diversity", "Remaining Score"],
                "Value": [
                    max(0, min(float(colour_score), 100)),
                    max(0, 100 - min(float(colour_score), 100)),
                ],
            }
        )
        colour_fig = px.pie(
            colour_data,
            names="Category",
            values="Value",
            title="Colour Diversity Score Distribution",
            hole=0.60,
        )
        st.plotly_chart(
            style_chart(colour_fig),
            use_container_width=True,
        )

    # Heuristic observations
    section_heading(
        "AI INSIGHTS",
        "Advertisement Analysis Summary",
        "Interpretation of the current Computer Vision analysis.",
    )

    design_score = analysis.get("Updated Design Score")
    if design_score is not None:
        circular_score(design_score)

        if float(design_score) >= 80:
            st.success(
                "The advertisement has a high score under the "
                "current design scoring method."
            )
        elif float(design_score) >= 60:
            st.info(
                "The advertisement has a moderate score under the "
                "current design scoring method."
            )
        else:
            st.warning(
                "The advertisement has a lower score under the "
                "current design scoring method."
            )
    else:
        st.info("Overall design score is not available for this image.")

    brightness = analysis.get("Brightness Score")
    contrast = analysis.get("Contrast Score")
    diversity = analysis.get("Colour Diversity Score")
    observations = []

    if brightness is not None:
        if float(brightness) < 50:
            observations.append("The image has relatively low brightness.")
        elif float(brightness) > 80:
            observations.append("The image has relatively high brightness.")
        else:
            observations.append("Brightness falls in the middle range.")

    if contrast is not None:
        if float(contrast) < 50:
            observations.append("The image has relatively low contrast.")
        else:
            observations.append("The image has relatively high contrast.")

    if diversity is not None:
        observations.append(f"Colour diversity score: {float(diversity):.2f}/100.")

    if observations:
        st.markdown("**Visual observations**")
        for observation in observations:
            st.write(f"- {observation}")

    st.caption(
        "These are heuristic observations based on image statistics. "
        "They do not guarantee real-world advertising performance "
        "or conversion predictions."
    )

    if show_export:
        st.divider()
        section_heading(
            "EXPORT CENTER",
            "Download Analysis Reports",
            "Export the current advertisement analysis.",
        )
        csv_report, pdf_report = create_reports(result, analysis)
        download_col1, download_col2 = st.columns(2)

        with download_col1:
            st.download_button(
                "Download CSV Report",
                data=csv_report,
                file_name="creative_intelligence_report.csv",
                mime="text/csv",
                use_container_width=True,
            )

        with download_col2:
            st.download_button(
                "Download PDF Report",
                data=pdf_report,
                file_name="creative_intelligence_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )


def run_creative_upload():
    st.markdown(
        '<div class="ci-panel-title">Upload Advertisement Creative</div>',
        unsafe_allow_html=True,
    )
    uploaded_file = st.file_uploader(
        "Choose an advertisement image",
        type=["jpg", "jpeg", "png", "webp"],
        key="main_creative_uploader",
        help="Supported formats: JPG, JPEG, PNG and WEBP.",
    )

    if uploaded_file is not None:
        uploaded_bytes = uploaded_file.getvalue()
        current_file_id = hashlib.sha256(uploaded_bytes).hexdigest()

        if st.session_state.get("current_file_id") != current_file_id:
            st.session_state["current_file_id"] = current_file_id
            st.session_state.pop("analysis_result", None)
            st.session_state.pop("analysis_result_file_id", None)
            st.session_state.pop("analysis_image_bytes", None)

        preview_col, details_col = st.columns([1.05, 1])

        with preview_col:
            st.image(
                uploaded_bytes,
                caption="Creative Preview",
                use_container_width=True,
            )

        with details_col:
            panel(
                "IMAGE READY",
                uploaded_file.name,
                "Your advertisement is ready for Computer Vision analysis.",
            )
            st.caption(
                f"File size: {len(uploaded_bytes):,} bytes · "
                f"Format: {uploaded_file.type or 'Image'}"
            )

            if st.button(
                "Analyze Advertisement",
                type="primary",
                use_container_width=True,
                key="analyze_main_creative",
            ):
                with st.spinner("Analyzing advertisement with Computer Vision..."):
                    try:
                        files = {
                            "file": (
                                uploaded_file.name,
                                uploaded_bytes,
                                uploaded_file.type or "application/octet-stream",
                            )
                        }
                        response = requests.post(
                            API_URL,
                            files=files,
                            timeout=120,
                        )

                        if response.status_code == 200:
                            result = response.json()
                            st.session_state["analysis_result"] = result
                            st.session_state["analysis_image_bytes"] = uploaded_bytes
                            st.session_state["analysis_result_file_id"] = (
                                current_file_id
                            )
                            st.success("Advertisement analyzed successfully!")
                            st.rerun()
                        else:
                            try:
                                error_message = response.json().get(
                                    "detail",
                                    "Something went wrong.",
                                )
                            except ValueError:
                                error_message = "Invalid backend response."
                            st.error(error_message)

                    except requests.exceptions.ConnectionError:
                        st.error(
                            "Backend connection failed. "
                            "Please check the backend service."
                        )
                    except requests.exceptions.Timeout:
                        st.error("Analysis timed out. Please try again.")
                    except requests.exceptions.RequestException as error:
                        st.error(f"API request failed: {error}")
                    except ValueError:
                        st.error("The backend returned an invalid response.")

    else:
        # Keep the last successfully analyzed creative visible when the
        # uploader is empty only if a valid result is already in session.
        if not get_current_analysis():
            st.info(
                "Upload an advertisement image to begin. "
                "Your complete creative analysis will appear on this page."
            )


# =========================================================
# PREMIUM HEADER
# =========================================================

header_left, header_right = st.columns([3, 1])

with header_left:
    st.markdown(
        """
        <div class="ci-eyebrow">AI-POWERED CREATIVE ANALYTICS</div>
        <h1 class="ci-title">Creative Intelligence AI</h1>
        <p class="ci-subtitle">
            Analyze. Understand. Optimize your advertisement creatives.
        </p>
        """,
        unsafe_allow_html=True,
    )

with header_right:
    st.markdown(
        """
        <div style="text-align:right;padding-top:18px;">
            <span style="
                background:rgba(38,217,160,0.12);
                color:#26d9a0;padding:8px 14px;border-radius:20px;
                font-size:12px;font-weight:600;">
                ● AI PLATFORM ACTIVE
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()

# =========================================================
# SIDEBAR NAVIGATION (UNCHANGED FOR THIS PHASE)
# =========================================================

st.sidebar.markdown(
    """
    <div style="padding:12px 4px 22px 4px;">
        <div style="font-size:30px;margin-bottom:8px;">🧠</div>
        <div style="font-size:20px;font-weight:750;color:#ffffff;">
            Creative Intelligence
        </div>
        <div style="
            font-size:11px;letter-spacing:2px;color:#9b8aff;margin-top:5px;">
            AI ANALYTICS PLATFORM
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if "page" not in st.session_state:
    st.session_state["page"] = "Overview"

page = st.sidebar.radio(
    "WORKSPACE",
    [
        "Overview",
        "Creative Analysis",
        "CTA Intelligence",
        "CTR Intelligence",
        "Campaign Performance",
        "Explainable AI",
        "Batch Analysis",
        "Reports",
    ],
    key="page",
)

st.sidebar.divider()
st.sidebar.markdown(
    """
    <div style="padding:12px 4px;color:#8290b5;font-size:11px;">
        VERSION 2.0<br>
        <span style="color:#9b8aff;">PREMIUM DARK EDITION</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# MAIN DASHBOARD — UPLOAD + COMPLETE CREATIVE ANALYSIS
# =========================================================

if page == "Overview":
    section_heading(
        "CREATIVE ANALYTICS / WORKSPACE",
        "Creative Analysis Dashboard",
        "Upload your advertisement once and explore its visual "
        "quality analysis and insights in one place.",
    )

    st.write("")
    run_creative_upload()

    result = get_current_analysis()

    if result:
        analysis = result.get("analysis", {})
        design_score = analysis.get("Updated Design Score")
        avg_saliency = analysis.get("Average Saliency Score")

        st.divider()
        section_heading(
            "PERFORMANCE SNAPSHOT",
            "Creative Metrics Overview",
            "Metrics generated from the currently uploaded advertisement.",
        )

        k1, k2, k3, k4 = st.columns(4)

        with k1:
            value = (
                f"{float(design_score):.2f}/100" if design_score is not None else "—"
            )
            kpi_card(
                "DESIGN QUALITY",
                value,
                "Computer Vision score",
            )

        with k2:
            value = f"{float(avg_saliency):.4f}" if avg_saliency is not None else "—"
            kpi_card(
                "AVERAGE SALIENCY",
                value,
                "Algorithmic visual attention",
            )

        with k3:
            kpi_card(
                "CLICK-THROUGH RATE",
                "—",
                "Campaign data not connected",
            )

        with k4:
            kpi_card(
                "CAMPAIGN SPEND",
                "—",
                "Campaign data not connected",
            )

        st.divider()
        section_heading(
            "CREATIVE INTELLIGENCE",
            "Detailed Analysis Results",
            "Explore the design, image quality and visual attention "
            "characteristics of your advertisement.",
        )

        preview_col, score_col = st.columns([1.05, 1])

        with preview_col:
            st.markdown("**Uploaded Advertisement**")
            image_bytes = st.session_state.get("analysis_image_bytes")
            if image_bytes:
                st.image(
                    image_bytes,
                    caption=result.get("filename", "Analyzed creative"),
                    use_container_width=True,
                )
            else:
                st.info("Preview is not available in this session.")

        with score_col:
            st.markdown("**Overall Design Quality**")
            if design_score is not None:
                circular_score(design_score)
            else:
                st.info("Overall design score is not available.")

            quick_cols = st.columns(2)
            for col, key, label in [
                (quick_cols[0], "Brightness Score", "Brightness"),
                (quick_cols[1], "Contrast Score", "Contrast"),
            ]:
                value = analysis.get(key)
                col.metric(
                    label,
                    f"{float(value):.2f}" if value is not None else "—",
                )

        render_analysis_results(result, show_export=True)

        # CTA and CTR are shown as navigation actions, not fake metrics.
        st.divider()
        section_heading(
            "NEXT ANALYSIS AREAS",
            "Explore CTA & CTR Intelligence",
            "Open the dedicated workspaces for these capabilities.",
        )
        cta_col, ctr_col = st.columns(2)

        with cta_col:
            panel(
                "CALL-TO-ACTION",
                "CTA Intelligence",
                "CTA text detection, visibility and placement analysis "
                "are planned capabilities.",
            )
            if st.button(
                "Open CTA Intelligence",
                use_container_width=True,
                key="open_cta_from_dashboard",
            ):
                st.session_state["page"] = "CTA Intelligence"
                st.rerun()

        with ctr_col:
            panel(
                "CLICK-THROUGH RATE",
                "CTR Intelligence",
                "CTR calculation requires clicks and impressions from "
                "campaign data. No CTR is currently generated.",
            )
            if st.button(
                "Open CTR Intelligence",
                use_container_width=True,
                key="open_ctr_from_dashboard",
            ):
                st.session_state["page"] = "CTR Intelligence"
                st.rerun()

    else:
        st.divider()
        k1, k2, k3, k4 = st.columns(4)
        kpi_card("DESIGN QUALITY", "—", "Available after image analysis")
        kpi_card("AVERAGE SALIENCY", "—", "Available after image analysis")
        kpi_card("CLICK-THROUGH RATE", "—", "Campaign data not connected")
        kpi_card("CAMPAIGN SPEND", "—", "Campaign data not connected")

        st.info(
            "Your dashboard is ready. Upload an advertisement above "
            "and click Analyze Advertisement to display the complete "
            "creative analysis here."
        )

# =========================================================
# CREATIVE ANALYSIS — DETAILED VIEW
# =========================================================

elif page == "Creative Analysis":
    section_heading(
        "CREATIVE ANALYTICS / ANALYSIS",
        "Creative Analysis",
        "Detailed view of the currently analyzed advertisement.",
    )
    result = get_current_analysis()
    if result:
        render_analysis_results(result, show_export=True)
    else:
        st.info(
            "No current analysis is available. Go to Overview to upload "
            "and analyze an advertisement."
        )

# =========================================================
# CTA INTELLIGENCE
# =========================================================

elif page == "CTA Intelligence":
    section_heading(
        "CREATIVE ANALYTICS / CTA",
        "CTA Intelligence",
        "Understand the call-to-action elements in your advertisements.",
    )
    panel(
        "PLANNED CAPABILITY",
        "CTA Text Detection",
        "Identify and extract call-to-action text from advertisement "
        "creatives using OCR.",
    )
    panel(
        "PLANNED CAPABILITY",
        "CTA Visibility",
        "Evaluate CTA visibility, placement and visual prominence.",
    )
    st.info(
        "CTA detection and classification are planned for a future "
        "development phase. No CTA performance score is currently "
        "being generated."
    )

# =========================================================
# CTR INTELLIGENCE
# =========================================================

elif page == "CTR Intelligence":
    section_heading(
        "CAMPAIGN ANALYTICS / CTR",
        "CTR Intelligence",
        "Explore click-through rate analytics and campaign insights.",
    )
    panel(
        "DATA REQUIREMENT",
        "Historical Campaign Data",
        "Actual CTR calculation requires clicks and impressions. "
        "CTR prediction requires suitable historical campaign data.",
    )
    st.info(
        "CTR is not currently calculated or predicted by the deployed "
        "dashboard. No CTR value is being fabricated."
    )

# =========================================================
# CAMPAIGN PERFORMANCE
# =========================================================

elif page == "Campaign Performance":
    section_heading(
        "CAMPAIGN ANALYTICS",
        "Campaign Performance",
        "A workspace for campaign-level advertising insights.",
    )
    panel(
        "INTEGRATION REQUIRED",
        "Campaign Metrics",
        "Campaign spend, impressions, clicks, conversions and "
        "performance trends will be available after historical "
        "campaign data integration.",
    )
    st.info(
        "Campaign performance analytics are not yet connected "
        "to a live campaign data source."
    )

# =========================================================
# EXPLAINABLE AI
# =========================================================

elif page == "Explainable AI":
    section_heading(
        "MODEL INTELLIGENCE",
        "Explainable AI",
        "Understand how machine learning models generate predictions.",
    )
    panel(
        "MODEL INTERPRETABILITY",
        "SHAP Analysis",
        "The project's existing SHAP workflow can explain feature "
        "contributions to machine learning predictions.",
    )
    st.info(
        "The existing SHAP analysis is available in the project's "
        "ML analysis workflow. Full dashboard integration is a "
        "subsequent development task."
    )

# =========================================================
# BATCH ANALYSIS
# =========================================================

elif page == "Batch Analysis":
    section_heading(
        "CREATIVE ANALYTICS / BATCH",
        "Batch Analysis",
        "Analyze multiple advertisement creatives in one workflow.",
    )
    panel(
        "BATCH PROCESSING",
        "Multiple Creative Analysis",
        "The project includes a batch Computer Vision analysis "
        "workflow. Dashboard integration and interactive batch "
        "upload are planned for a subsequent phase.",
    )
    st.info(
        "Use the existing project batch analysis workflow for "
        "current batch processing."
    )

# =========================================================
# REPORTS
# =========================================================

elif page == "Reports":
    section_heading(
        "EXPORT CENTER",
        "Reports",
        "Access reports generated from the current advertisement analysis.",
    )
    result = get_current_analysis()
    if result:
        st.success("An advertisement analysis is available.")
        st.write(f"**Filename:** {result.get('filename', 'Unknown')}")
        render_analysis_results(result, show_export=True)
    else:
        st.info(
            "No current analysis report is available. "
            "Upload and analyze an advertisement from Overview first."
        )
