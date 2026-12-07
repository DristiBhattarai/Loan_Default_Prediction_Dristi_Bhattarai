# Credit Risk Assessment

A machine learning project that predicts the probability a loan applicant will **default**, using information available at application time. The trained model is served through a **FastAPI** backend with a simple web form frontend, and can be run locally or in **Docker**.

## Features
- End-to-end workflow: EDA → cleaning → feature engineering → model comparison → tuning → threshold selection
- Final model: **Tuned Gradient Boosting** with a classification threshold of **0.30**
- REST API (`POST /predict`) with input validation via Pydantic
- Web UI served at `/` and interactive API docs at `/docs`
- Dockerized for easy deployment

## Model Results
Dataset: Credit Risk Dataset (32,581 records, 12 columns, ~22% defaults).
Three baseline models (Logistic Regression, Random Forest, Gradient Boosting) were compared, then the best two were tuned. Final test results at threshold 0.30:

| Metric | Score |
|---|---:|
| Accuracy | 88.19% |
| Precision | 73.69% |
| Recall | 71.51% |
| F1-score | 72.58% |
| ROC-AUC | 0.9135 |
| PR-AUC | 0.8351 |

The threshold was lowered from 0.50 to 0.30 to prioritise **recall** (catching more real defaulters), trading some precision.

## Project Structure
```
Credit_Risk_Assessment/
├── app/
│   ├── main.py              # FastAPI app and /predict endpoint
│   ├── preprocessing.py     # Feature engineering used at inference time
│   └── static/              # Frontend (index.html, style.css, script.js)
├── models/
│   ├── credit_risk_model.pkl   # Trained model
│   └── model_config.json       # Threshold + income quartiles
├── notebooks/
│   ├── 01_eda.ipynb
│   └── 02_data_preprocessing.ipynb   # Preprocessing, training, tuning
├── data/raw/credit_risk_dataset.csv
├── Dockerfile
├── requirements.txt
└── README.md
```

## Requirements
- Python 3.13
- All dependencies are listed in `requirements.txt` (pandas, numpy, scikit-learn, FastAPI, Pydantic, Uvicorn, Jupyter, etc.)
- Docker (optional, only for the Docker route)

## Run Locally
```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the server
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000 (UI) or http://127.0.0.1:8000/docs (API docs).

## Run with Docker
```bash
docker build -t credit-risk-app .
docker run -p 8000:8000 credit-risk-app
```
Then open http://localhost:8000.

## API Example
`POST /predict`
```json
{
  "person_age": 30,
  "person_income": 60000,
  "person_home_ownership": "RENT",
  "person_emp_length": 5,
  "loan_intent": "PERSONAL",
  "loan_amnt": 10000,
  "cb_person_default_on_file": "N",
  "cb_person_cred_hist_length": 4
}
```
Response:
```json
{
  "predicted_default_probability": 0.1234,
  "classification_threshold": 0.3,
  "predicted_loan_status": 0,
  "prediction_label": "Non-default"
}
```
(`loan_percent_income` is calculated automatically by the backend.)

## Tech Stack
Python, pandas, NumPy, scikit-learn, FastAPI, Pydantic, Uvicorn, Docker, HTML/CSS/JavaScript

## Limitations
- Trained on a historical public dataset; not validated for real lending decisions.
- Predictions should support, not replace, human judgment.
- The model file was trained with the pinned `scikit-learn` version in `requirements.txt`; use the same version to load it.

## Dataset
The project uses the **Credit Risk Dataset** (32,581 records, 12 columns).

- A copy is included in this repository at `data/raw/credit_risk_dataset.csv`.
- To download it yourself, search for "Credit Risk Dataset" on Kaggle: https://www.kaggle.com/datasets/laotse/credit-risk-dataset
- Save the CSV as `data/raw/credit_risk_dataset.csv` so the notebooks can find it.

Please check the original source for its license terms.