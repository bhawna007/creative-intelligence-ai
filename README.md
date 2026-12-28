# Creative Intelligence AI

### AI-Powered Advertisement Performance & Design Intelligence Platform

An applied AI/ML platform combining **Computer Vision, Machine Learning, and Explainable AI** to analyze advertisement creatives and generate data-driven visual and campaign insights.

Creative Intelligence AI bridges creative design evaluation and advertising analytics through an interactive dashboard powered by Streamlit and FastAPI.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://creative-intelligence-ai-dsbpqz2wa954fncxdibq7d.streamlit.app/)
[![Backend API](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://creative-intelligence-ai-api.onrender.com)
[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

---

## 🚀 Live Application

| Resource | Link |
|---|---|
| Live Dashboard | [Open Application](https://creative-intelligence-ai-dsbpqz2wa954fncxdibq7d.streamlit.app/) |
| Backend API | [FastAPI Server](https://creative-intelligence-ai-api.onrender.com) |
| API Health Check | [Check Backend Status](https://creative-intelligence-ai-api.onrender.com/health) |
| API Documentation | [Interactive API Docs](https://creative-intelligence-ai-api.onrender.com/docs) |
| GitHub Repository | [View Source Code](https://github.com/bhawna007/creative-intelligence-ai) |

---

## 📸 Application Screenshots

### 1. Dashboard Overview

![Creative Intelligence AI Overview](assets/screenshots/overview.png)

### 2. CTA Intelligence

![CTA Intelligence](assets/screenshots/cta-intelligence.png)

### 3. CTR Intelligence

![CTR Intelligence](assets/screenshots/ctr-intelligence.png)

### 4. Campaign Performance

![Campaign Performance](assets/screenshots/campaign-performance.png)

### 5. Explainable AI

![Explainable AI](assets/screenshots/explainable-ai.png)

### 6. Batch Analysis

![Batch Analysis](assets/screenshots/batch-analysis.png)

### 7. Reports

![Reports](assets/screenshots/reports.png)

---

## ✨ Key Features

### 1. Advertisement Creative Analysis
- Upload advertisement creatives in JPG, JPEG, PNG, and WEBP formats.
- Analyze visual properties of uploaded advertisements.
- Generate structured creative analysis results.

### 2. Computer Vision Intelligence
- Brightness and contrast analysis.
- Image resolution assessment.
- Colour diversity measurement.
- Heuristic-based design scoring.
- Visual property extraction using OpenCV.

### 3. Visual Saliency Analysis
- Algorithmic saliency detection using OpenCV.
- Average, maximum, and minimum saliency measurements.
- Identification of visually prominent regions in advertisement creatives.

### 4. CTA Intelligence
- OCR-based advertisement text extraction.
- CTA keyword and phrase detection.
- CTA count and evaluation insights.
- Text-based creative analysis.

### 5. CTR Intelligence
- Dedicated CTR intelligence dashboard.
- CTR-related metric exploration.
- Visualization of available performance indicators.

*Note: A trained CTR prediction model and connected live campaign CTR data are not currently implemented.*

### 6. Machine Learning
- Random Forest Regression pipeline.
- Campaign conversion estimation.
- Model evaluation using MAE, RMSE, and R².
- Campaign-related feature analysis.

### 7. Explainable AI
- SHAP-based feature contribution analysis in the ML workflow.
- Interpretation of feature influence on model predictions.
- Foundation for interactive model explainability.

### 8. Campaign Performance
- Campaign performance dashboard.
- Advertising metric exploration.
- Structured presentation of campaign-related indicators.

*Note: Live advertising platform integration is not currently available.*

### 9. Batch Analysis & Reporting
- Batch Computer Vision analysis workflow.
- Structured analysis of multiple advertisement creatives.
- CSV and PDF report export capabilities.

### 10. Interactive Dashboard & REST API
- Premium dark-themed Streamlit dashboard.
- Interactive Plotly visualizations.
- FastAPI-powered backend.
- Image validation and error handling.
- Backend health monitoring.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Machine Learning | Scikit-learn, Random Forest |
| Explainable AI | SHAP |
| Computer Vision | OpenCV |
| OCR | OCR-based text extraction |
| Backend | FastAPI, Uvicorn |
| Frontend | Streamlit |
| Visualization | Plotly, Matplotlib, Seaborn |
| Testing | Pytest |
| Report Generation | ReportLab |
| Version Control | Git, GitHub |
| Deployment | Streamlit Community Cloud, Render |

---

## 🏗️ Project Architecture

```text
Creative-Intelligence-AI/
│
├── backend/
│   └── main.py
│
├── frontend/
│   ├── app.py
│   └── style.css
│
├── assets/
│   └── screenshots/
│       ├── overview.png
│       ├── cta-intelligence.png
│       ├── ctr-intelligence.png
│       ├── campaign-performance.png
│       ├── explainable-ai.png
│       ├── batch-analysis.png
│       └── reports.png
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── sample_ads/
│
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   └── 02_computer_vision.ipynb
│
├── src/
│   ├── features/
│   │   └── computer_vision.py
│   ├── models/
│   └── visualization/
│
├── models/
│   └── random_forest_pipeline.joblib
│
├── reports/
│
├── tests/
│   └── test_backend.py
│
├── requirements.txt
├── requirements-backend.txt
├── requirements-frontend.txt
├── Dockerfile
├── render.yaml
└── README.md
```

### Application Workflow

```text
Advertisement Image
        |
        v
Streamlit Dashboard
        |
        v
FastAPI Backend
        |
        v
Image Validation
        |
        v
Computer Vision Analysis
        |
        v
Visual Metrics & Design Insights
        |
        v
Interactive Dashboard & Reports
```

The Machine Learning conversion estimation workflow uses campaign-related tabular data and a trained Random Forest regression pipeline.

---

## 🤖 Machine Learning Model

The project uses a **Random Forest Regressor** to estimate `Total_Conversion` using campaign-related features.

### Model Configuration

| Parameter | Value |
|---|---|
| Algorithm | Random Forest Regressor |
| Number of Estimators | 200 |
| Maximum Depth | 8 |
| Random State | 42 |
| Train-Test Split | 80:20 |
| Target Variable | Total_Conversion |

### Model Evaluation

| Evaluation Metric | Result |
|---|---:|
| MAE | 0.972 |
| RMSE | 2.029 |
| R² Score | 0.782 |

These are experimental results obtained from a single train-test split on a relatively small dataset. They should not be interpreted as guaranteed real-world model performance.

---

## 📊 Dataset

The Machine Learning experiments use the **Clicks Conversion Tracking** dataset.

**Dataset Source:** [Kaggle – Clicks Conversion Tracking](https://www.kaggle.com/datasets/loveall/clicks-conversion-tracking)

The model estimates campaign conversions using campaign-related input features.

**Important distinction:** Conversion estimation and visual creative analysis are separate analytical capabilities. The project does not currently implement a trained CTR prediction model.

---

## 💻 Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/bhawna007/creative-intelligence-ai.git

cd creative-intelligence-ai
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

---

## ▶️ Run the Application Locally

The application requires two separate terminal sessions.

### Terminal 1 — FastAPI Backend

```bash
python -m uvicorn backend.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API Documentation:

```text
http://127.0.0.1:8000/docs
```

### Terminal 2 — Streamlit Frontend

```bash
python -m streamlit run frontend/app.py
```

Open the local Streamlit URL displayed in the terminal.

Keep both terminals running while using the application.

---

## 🧪 Automated Testing

The project uses Pytest for backend testing.

Run the test suite:

```bash
python -m pytest -v
```

### Verified Test Coverage

- Root endpoint validation.
- Backend health check.
- Invalid image file type handling.
- Empty upload validation.
- Valid image upload.
- Minimum image dimension validation.
- Maximum image dimension validation.
- Maximum upload file size validation.

**Latest verified result: 8 tests passed.**

---

## 🔌 API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Application welcome message |
| GET | `/health` | Backend health check |
| POST | `/upload-image` | Upload and analyze advertisement image |

---

## ⚠️ Methodological Notes & Limitations

- Design scores are heuristic indicators, not scientifically validated measures of advertising effectiveness.
- Saliency analysis uses an algorithmic approach and does not represent actual human eye-tracking measurements.
- SHAP explains model feature contributions but does not establish causal relationships.
- Conversion estimates depend on the training dataset and available campaign features.
- The model has not been validated as a production-grade advertising prediction system.
- A trained CTR prediction model is not currently implemented.
- Live campaign metrics require connected advertising platform data.
- Model evaluation results may vary across datasets and train-test splits.

---

## 🔮 Future Improvements

- Integrate interactive SHAP visualizations directly into the dashboard.
- Add cross-validation and stronger model evaluation.
- Expand and diversify advertisement datasets.
- Develop a dedicated CTR prediction model.
- Integrate advertising platform APIs for live campaign metrics.
- Improve batch analysis and reporting workflows.
- Explore advanced visual feature extraction.
- Introduce persistent analysis history.
- Add user authentication.
- Implement production-grade monitoring and performance optimization.

---

## 👩‍💻 Author

**Bhawna Kamal**

AI/ML Engineer | Machine Learning | Computer Vision | Applied AI

**GitHub:** [bhawna007](https://github.com/bhawna007)

---

*Built as an applied AI/ML portfolio project combining Computer Vision, Machine Learning, Explainable AI concepts, and full-stack application development.*