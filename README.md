# Creative Intelligence AI

## AI-Powered Advertisement Performance & Design Intelligence Platform

Creative Intelligence AI is an applied AI/ML project that combines Computer Vision, Machine Learning, and Explainable AI concepts to analyze advertisement creatives and estimate campaign conversions.

The platform provides visual design analysis, algorithmic saliency insights, and campaign conversion estimation through an interactive Streamlit dashboard supported by a FastAPI backend.

It aims to bridge the gap between creative design evaluation and data-driven advertising insights.

---

## 🚀 Live Demo

**Live Application:**  
https://creative-intelligence-ai-dsbpqz2wa954fncxdibq7d.streamlit.app/

**Backend API:**  
https://creative-intelligence-ai-api.onrender.com

**API Health Check:**  
https://creative-intelligence-ai-api.onrender.com/health

**GitHub Repository:**  
https://github.com/bhawna007/creative-intelligence-ai

---

## ✨ Key Features

### 1. Advertisement Image Analysis
- Upload advertisement creatives in JPG, JPEG, PNG, and WEBP formats.
- Analyze visual properties of uploaded images.
- Generate structured creative analysis results.

### 2. Computer Vision Analysis
- Brightness analysis.
- Contrast evaluation.
- Image resolution assessment.
- Colour diversity measurement.
- Heuristic-based design scoring.

### 3. Visual Saliency Analysis
- Algorithmic saliency detection using OpenCV.
- Average, maximum, and minimum saliency measurements.
- Identify visually prominent regions in advertisement creatives.

### 4. Machine Learning
- Random Forest Regression pipeline.
- Campaign conversion estimation.
- Model evaluation using MAE, RMSE, and R².
- Campaign-related feature analysis.

### 5. Explainable AI
- SHAP-based feature contribution analysis is available in the ML analysis workflow.
- Helps interpret how input features influence model predictions.
- Full interactive SHAP dashboard integration is planned.

### 6. Interactive Dashboard
- Premium dark-themed Streamlit interface.
- Overview and creative analysis sections.
- CTA and CTR intelligence sections.
- Campaign performance exploration.
- Explainable AI and batch analysis sections.
- Interactive Plotly visualizations.

### 7. Batch Analysis
- Batch Computer Vision analysis workflow.
- Structured analysis of multiple advertisement creatives.

### 8. Report Generation
- Export advertisement analysis results.
- Download reports in CSV and PDF formats.

### 9. REST API
- FastAPI-powered backend.
- Advertisement image upload endpoint.
- Image validation and error handling.
- Backend health monitoring.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Analysis | Pandas, NumPy |
| Machine Learning | Scikit-learn, Random Forest |
| Explainable AI | SHAP |
| Computer Vision | OpenCV |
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
│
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

These results are based on a single train-test split using a relatively small dataset. They are experimental results and should not be interpreted as guaranteed real-world model performance.

---

## 📊 Dataset

The Machine Learning experiments use the **Clicks Conversion Tracking** dataset.

**Dataset Source:**  
[Kaggle – Clicks Conversion Tracking](https://www.kaggle.com/datasets/loveall/clicks-conversion-tracking)

The model estimates campaign conversions from campaign-related input features.

**Important:** This project does not currently implement a trained CTR prediction model. Conversion estimation and visual creative analysis are separate analytical capabilities.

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

### Terminal 1 — Start FastAPI Backend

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

### Terminal 2 — Start Streamlit Frontend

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

### Current Test Coverage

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

- Design scores are heuristic indicators and are not scientifically validated measures of advertising effectiveness.
- Saliency analysis uses an algorithmic approach and does not represent actual human eye-tracking measurements.
- SHAP explains model feature contributions but does not establish causal relationships.
- Conversion estimates depend on the training dataset and available campaign features.
- The model has not been validated as a production-grade advertising prediction system.
- CTR, campaign spend, and other live advertising metrics require appropriate connected campaign data.
- Model evaluation results may vary across different datasets and train-test splits.

---

## 🔮 Future Improvements

- Integrate interactive SHAP visualizations directly into the dashboard.
- Add cross-validation and stronger model evaluation.
- Expand and diversify advertisement datasets.
- Improve batch analysis and reporting workflows.
- Explore advanced visual feature extraction.
- Introduce persistent analysis history.
- Add user authentication.
- Implement production-grade monitoring and performance optimization.

---

## 👩‍💻 Author

**Bhawna Kamal**

AI/ML Engineer | Machine Learning | Computer Vision | Applied AI

**GitHub:**  
https://github.com/bhawna007

---

*Built as an applied AI/ML portfolio project combining Computer Vision, Machine Learning, Explainable AI concepts, and full-stack application development.*