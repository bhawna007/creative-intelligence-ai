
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
    TableStyle
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Creative Intelligence AI",
    page_icon="🎨",
    layout="wide"
)


# ==========================================
# LOAD PREMIUM CSS
# ==========================================

css_path = os.path.join(
    os.path.dirname(__file__),
    "style.css"
)

with open(css_path, "r", encoding="utf-8") as css_file:
    st.markdown(
        f"<style>{css_file.read()}</style>",
        unsafe_allow_html=True
    )


# ==========================================
# BACKEND CONFIGURATION
# ==========================================

BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "https://creative-intelligence-ai-api.onrender.com"
).rstrip("/")

API_URL = f"{BACKEND_URL}/upload-image"


# ==========================================
# HEADER
# ==========================================

st.title("🎨 Creative Intelligence AI")

st.subheader(
    "AI-Powered Advertisement Performance "
    "& Design Intelligence Platform"
)

st.caption(
    "Analyze. Understand. Optimize your advertisement creatives."
)

st.divider()


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("Creative Intelligence AI")

st.sidebar.caption("AI-POWERED CREATIVE ANALYTICS")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Overview",
        "Creative Analysis",
        "CTA Intelligence",
        "CTR Intelligence",
        "Campaign Performance",
        "Explainable AI",
        "Batch Analysis",
        "Reports"
    ]
)

st.sidebar.divider()

st.sidebar.caption("Version 2.0 | Dark Premium UI")


# ==========================================
# OVERVIEW
# ==========================================

if page == "Overview":

    st.header("Dashboard Overview")

    st.write(
        "Welcome to Creative Intelligence AI. "
        "Analyze advertisement creatives using "
        "Computer Vision and Machine Learning."
    )

    st.info(
        "Upload an advertisement from Creative Analysis "
        "to begin your analysis."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Analyses",
        "—"
    )

    col2.metric(
        "Average CTR",
        "Not available"
    )

    col3.metric(
        "Average Conversion",
        "Not available"
    )

    col4.metric(
        "Campaigns",
        "Not available"
    )

    st.caption(
        "Campaign and CTR metrics will be connected "
        "when historical campaign data is integrated."
    )

    st.divider()

    st.subheader("Platform Capabilities")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🎨 Creative Intelligence")
        st.write(
            "Computer Vision-based advertisement "
            "design and visual quality analysis."
        )

        st.markdown("### 👁️ Visual Attention")
        st.write(
            "Analyze visual saliency and attention-related "
            "image characteristics."
        )

    with col2:
        st.markdown("### 🧠 Machine Learning")
        st.write(
            "Machine Learning-based conversion estimation "
            "and model explainability."
        )

        st.markdown("### 📊 Reporting")
        st.write(
            "Download structured CSV and PDF analysis reports."
        )


# ==========================================
# CREATIVE ANALYSIS
# ==========================================

elif page == "Creative Analysis":

    st.header("Creative Analysis")

    st.write(
        "Upload your advertisement to analyze its "
        "visual design characteristics."
    )

    uploaded_file = st.file_uploader(
        "Upload Advertisement",
        type=["jpg", "jpeg", "png", "webp"]
    )

    # Identify the selected image so an older result is never shown for a new file.
    if uploaded_file is not None:
        uploaded_bytes = uploaded_file.getvalue()
        current_file_id = hashlib.sha256(uploaded_bytes).hexdigest()

        if st.session_state.get("current_file_id") != current_file_id:
            st.session_state["current_file_id"] = current_file_id
            st.session_state.pop("analysis_result", None)
            st.session_state.pop("analysis_result_file_id", None)
    else:
        st.session_state.pop("current_file_id", None)
        st.session_state.pop("analysis_result", None)
        st.session_state.pop("analysis_result_file_id", None)

    if uploaded_file is not None:

        st.image(
            uploaded_file,
            caption="Uploaded Advertisement",
            use_container_width=True
        )

        if st.button(
            "Analyze Advertisement",
            type="primary"
        ):

            with st.spinner("Analyzing advertisement..."):

                try:

                    files = {
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            uploaded_file.type
                        )
                    }

                    response = requests.post(
                        API_URL,
                        files=files,
                        timeout=120
                    )

                    if response.status_code == 200:

                        result = response.json()

                        st.session_state[
                            "analysis_result"
                        ] = result
                        st.session_state[
                            "analysis_result_file_id"
                        ] = current_file_id

                        st.success(
                            "Advertisement analyzed successfully!"
                        )

                    else:

                        try:
                            error_message = response.json().get(
                                "detail",
                                "Something went wrong."
                            )

                        except ValueError:
                            error_message = (
                                "Invalid backend response."
                            )

                        st.error(error_message)

                except requests.exceptions.ConnectionError:

                    st.error(
                        "Backend connection failed. "
                        "Please check the backend service."
                    )

                except requests.exceptions.Timeout:

                    st.error(
                        "Analysis timed out. Please try again."
                    )

                except requests.exceptions.RequestException as error:

                    st.error(
                        f"API request failed: {error}"
                    )

    # ======================================
    # ANALYSIS RESULTS
    # ======================================

    if (
        "analysis_result" in st.session_state
        and st.session_state.get("analysis_result_file_id")
        == st.session_state.get("current_file_id")
    ):

        result = st.session_state["analysis_result"]

        analysis = result["analysis"]

        st.divider()

        st.header("Design Intelligence Dashboard")

        # DESIGN QUALITY SCORES

        st.subheader("🎨 Design Quality Scores")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Brightness Score",
            f"{analysis['Brightness Score']:.2f}"
        )

        col2.metric(
            "Contrast Score",
            f"{analysis['Contrast Score']:.2f}"
        )

        col3.metric(
            "Resolution Score",
            f"{analysis['Resolution Score']:.2f}"
        )

        col4, col5, col6 = st.columns(3)

        col4.metric(
            "Design Score",
            f"{analysis['Design Score']:.2f}"
        )

        col5.metric(
            "Colour Diversity",
            f"{analysis['Colour Diversity Score']:.2f}"
        )

        col6.metric(
            "Updated Design Score",
            f"{analysis['Updated Design Score']:.2f}"
        )

        st.divider()

        # VISUAL ATTENTION

        st.subheader("👁️ Visual Attention Analysis")

        col7, col8, col9 = st.columns(3)

        col7.metric(
            "Average Saliency",
            f"{analysis['Average Saliency Score']:.2f}"
        )

        col8.metric(
            "Maximum Saliency",
            f"{analysis['Maximum Saliency']:.4f}"
        )

        col9.metric(
            "Minimum Saliency",
            f"{analysis['Minimum Saliency']:.4f}"
        )

        saliency_data = pd.DataFrame({
            "Saliency Metric": [
                "Average Saliency",
                "Maximum Saliency",
                "Minimum Saliency"
            ],
            "Value": [
                analysis["Average Saliency Score"],
                analysis["Maximum Saliency"],
                analysis["Minimum Saliency"]
            ]
        })

        saliency_fig = px.bar(
            saliency_data,
            x="Saliency Metric",
            y="Value",
            title="Visual Attention Statistics",
            text_auto=".4f"
        )

        saliency_fig.update_layout(
            paper_bgcolor="#141E32",
            plot_bgcolor="#141E32",
            font_color="#F4F6FC"
        )

        st.plotly_chart(
            saliency_fig,
            use_container_width=True
        )

        st.caption(
            "Saliency values represent algorithmic visual saliency, "
            "not measured human eye-tracking."
        )

        st.divider()

        # IMAGE INFORMATION

        st.subheader("📁 Image Information")

        col1, col2 = st.columns(2)

        with col1:
            st.write(
                "**Filename:**",
                result["filename"]
            )

            st.write(
                "**Width:**",
                result["image_width"],
                "pixels"
            )

        with col2:
            st.write(
                "**Height:**",
                result["image_height"],
                "pixels"
            )

            st.write(
                "**File Size:**",
                result["file_size"],
                "bytes"
            )

        st.divider()

        # DESIGN SCORE VISUALIZATION

        st.subheader("📈 Design Score Visualization")

        score_data = pd.DataFrame({
            "Metric": [
                "Brightness",
                "Contrast",
                "Resolution",
                "Design",
                "Colour Diversity",
                "Updated Design"
            ],
            "Score": [
                analysis["Brightness Score"],
                analysis["Contrast Score"],
                analysis["Resolution Score"],
                analysis["Design Score"],
                analysis["Colour Diversity Score"],
                analysis["Updated Design Score"]
            ]
        })

        fig = px.bar(
            score_data,
            x="Metric",
            y="Score",
            title="Advertisement Design Intelligence Scores",
            range_y=[0, 100],
            text_auto=".2f"
        )

        fig.update_layout(
            yaxis_title="Score (0–100)",
            xaxis_title="Design Metrics",
            paper_bgcolor="#141E32",
            plot_bgcolor="#141E32",
            font_color="#F4F6FC"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.divider()

        # COLOUR DIVERSITY

        st.subheader("🌈 Colour Diversity Analysis")

        colour_score = analysis["Colour Diversity Score"]

        colour_data = pd.DataFrame({
            "Category": [
                "Colour Diversity",
                "Remaining Score"
            ],
            "Value": [
                colour_score,
                max(0, 100 - colour_score)
            ]
        })

        colour_fig = px.pie(
            colour_data,
            names="Category",
            values="Value",
            title="Colour Diversity Score Distribution",
            hole=0.55
        )

        colour_fig.update_layout(
            paper_bgcolor="#141E32",
            font_color="#F4F6FC"
        )

        st.plotly_chart(
            colour_fig,
            use_container_width=True
        )

        st.divider()

        # ANALYSIS SUMMARY

        st.header("📝 Advertisement Analysis Summary")

        design_score = analysis["Updated Design Score"]

        brightness = analysis["Brightness Score"]

        contrast = analysis["Contrast Score"]

        diversity = analysis["Colour Diversity Score"]

        st.metric(
            "Overall Updated Design Score",
            f"{design_score:.2f}/100"
        )

        if design_score >= 80:

            st.success(
                "The advertisement has a high score "
                "under the current design scoring method."
            )

        elif design_score >= 60:

            st.info(
                "The advertisement has a moderate score "
                "under the current design scoring method."
            )

        else:

            st.warning(
                "The advertisement has a lower score "
                "under the current design scoring method."
            )

        st.write("**Visual observations:**")

        if brightness < 50:

            st.write(
                "- The image has relatively low brightness."
            )

        elif brightness > 80:

            st.write(
                "- The image has relatively high brightness."
            )

        else:

            st.write(
                "- Brightness falls in the middle range."
            )

        if contrast < 50:

            st.write(
                "- The image has relatively low contrast."
            )

        else:

            st.write(
                "- The image has relatively high contrast."
            )

        st.write(
            f"- Colour diversity score: {diversity:.2f}/100."
        )

        st.caption(
            "These are heuristic observations based on image "
            "statistics, not guaranteed advertising performance "
            "or conversion predictions."
        )

        # ==================================
        # REPORT DATA
        # ==================================

        report_data = {
            "Filename": result["filename"],
            "Image Width": result["image_width"],
            "Image Height": result["image_height"],
            "File Size": result["file_size"],
            **analysis
        }

        report_df = pd.DataFrame([report_data])

        # ==================================
        # CSV AND PDF REPORTS
        # ==================================

        st.divider()

        st.header("⬇️ Download Analysis Reports")

        csv_report = report_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="📄 Download CSV Report",
            data=csv_report,
            file_name="creative_intelligence_report.csv",
            mime="text/csv"
        )

        pdf_buffer = io.BytesIO()

        pdf_doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=A4,
            rightMargin=0.6 * inch,
            leftMargin=0.6 * inch,
            topMargin=0.6 * inch,
            bottomMargin=0.6 * inch
        )

        styles = getSampleStyleSheet()

        story = []

        story.append(
            Paragraph(
                "Creative Intelligence AI",
                styles["Title"]
            )
        )

        story.append(
            Paragraph(
                "Advertisement Design Analysis Report",
                styles["Heading2"]
            )
        )

        story.append(Spacer(1, 20))

        story.append(
            Paragraph(
                f"Filename: {result['filename']}",
                styles["Normal"]
            )
        )

        story.append(
            Paragraph(
                f"Image Dimensions: "
                f"{result['image_width']} x "
                f"{result['image_height']} pixels",
                styles["Normal"]
            )
        )

        story.append(Spacer(1, 20))

        story.append(
            Paragraph(
                "Design Intelligence Metrics",
                styles["Heading2"]
            )
        )

        table_data = [["Metric", "Score"]]

        for metric, value in analysis.items():

            table_data.append([
                metric,
                f"{value:.4f}"
            ])

        metrics_table = Table(
            table_data,
            colWidths=[3.5 * inch, 2 * inch]
        )

        metrics_table.setStyle(
            TableStyle([
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#243B53")
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.grey
                ),
                (
                    "PADDING",
                    (0, 0),
                    (-1, -1),
                    8
                ),
                (
                    "ALIGN",
                    (1, 1),
                    (1, -1),
                    "CENTER"
                )
            ])
        )

        story.append(metrics_table)

        story.append(Spacer(1, 20))

        story.append(
            Paragraph(
                "Overall Updated Design Score",
                styles["Heading2"]
            )
        )

        story.append(
            Paragraph(
                f"{design_score:.2f}/100",
                styles["Title"]
            )
        )

        story.append(Spacer(1, 15))

        story.append(
            Paragraph(
                "Note: Scores are based on the project's current "
                "heuristic computer vision analysis. They do not "
                "guarantee real-world advertising performance.",
                styles["Italic"]
            )
        )

        pdf_doc.build(story)

        pdf_report = pdf_buffer.getvalue()

        st.download_button(
            label="📕 Download PDF Report",
            data=pdf_report,
            file_name="creative_intelligence_report.pdf",
            mime="application/pdf"
        )


# ==========================================
# CTA INTELLIGENCE - PLANNED
# ==========================================

elif page == "CTA Intelligence":

    st.header("🎯 CTA Intelligence")

    st.info(
        "This module is planned for a future development phase."
    )

    st.write(
        "Planned capabilities include CTA text detection, "
        "classification, visibility analysis and placement insights."
    )


# ==========================================
# CTR INTELLIGENCE - PLANNED
# ==========================================

elif page == "CTR Intelligence":

    st.header("📊 CTR Intelligence")

    st.info(
        "This module is planned for a future development phase."
    )

    st.write(
        "Planned capabilities include actual CTR calculation "
        "using clicks and impressions, and machine learning-based "
        "CTR prediction using historical campaign data."
    )


# ==========================================
# CAMPAIGN PERFORMANCE - PLANNED
# ==========================================

elif page == "Campaign Performance":

    st.header("📈 Campaign Performance")

    st.info(
        "Campaign-level analytics will be added after "
        "historical campaign data integration."
    )


# ==========================================
# EXPLAINABLE AI
# ==========================================

elif page == "Explainable AI":

    st.header("🧠 Explainable AI")

    st.write(
        "This section will provide model explainability "
        "and feature contribution insights."
    )

    st.info(
        "The existing SHAP analysis is available in the "
        "project's ML analysis workflow. Dashboard integration "
        "can be added in a subsequent development phase."
    )


# ==========================================
# BATCH ANALYSIS
# ==========================================

elif page == "Batch Analysis":

    st.header("📁 Batch Analysis")

    st.info(
        "Batch analysis functionality is part of the existing "
        "project's analysis workflow. Its dashboard integration "
        "will be developed in a subsequent phase."
    )


# ==========================================
# REPORTS
# ==========================================

elif page == "Reports":

    st.header("📄 Reports")

    st.write(
        "Analyze an advertisement in Creative Analysis "
        "to generate downloadable CSV and PDF reports."
    )

    if "analysis_result" in st.session_state:

        st.success(
            "An advertisement analysis is available. "
            "Visit Creative Analysis to download its reports."
        )

    else:

        st.info(
            "No analysis report is currently available "
            "in this session."
        )
