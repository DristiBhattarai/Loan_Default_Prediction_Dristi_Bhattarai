
import json
import joblib

from pathlib import Path
from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Literal

from app.preprocessing import preprocess_input
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Find the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load the trained model
model = joblib.load(BASE_DIR / "models" / "credit_risk_model.pkl")

# Load model configuration
with open(BASE_DIR / "models" / "model_config.json", "r") as file:
    config = json.load(file)

# Get the selected classification threshold
THRESHOLD = config["classification_threshold"]


# Create the FastAPI application
app = FastAPI(
    title="Credit Risk Assessment API",
    description="Predicts loan default risk at the application stage.",
    version="1.0.0"
)

# Serve frontend static files (CSS and JavaScript)
app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "app" / "static"),
    name="static"
)


# Serve the frontend homepage
@app.get("/")
def home():
    return FileResponse(BASE_DIR / "app" / "static" / "index.html")

# Define the applicant information expected by the API
class Applicant(BaseModel):
    person_age: int = Field(ge=20, le=100)

    person_income: float = Field(gt=0)

    person_home_ownership: Literal[
        "RENT", "MORTGAGE", "OWN", "OTHER"
    ]

    person_emp_length: float = Field(ge=0, le=50)

    loan_intent: Literal[
        "PERSONAL",
        "EDUCATION",
        "MEDICAL",
        "VENTURE",
        "HOMEIMPROVEMENT",
        "DEBTCONSOLIDATION"
    ]

    loan_amnt: float = Field(gt=0)

    cb_person_default_on_file: Literal["Y", "N"]

    cb_person_cred_hist_length: int = Field(ge=2, le=30)


# Create the prediction endpoint
@app.post("/predict")
def predict_loan_default(applicant: Applicant):
    # Convert applicant information into a dictionary
    applicant_data = applicant.model_dump()
    
    # Calculate loan percentage of income on the backend
    applicant_data["loan_percent_income"] = round(
        applicant_data["loan_amnt"] / applicant_data["person_income"], 2
    )

    # Apply feature engineering
    prepared_data = preprocess_input(applicant_data, config)

   

    # Predict default probability
    default_probability = model.predict_proba(prepared_data)[0][1]

    # Apply the selected classification threshold
    prediction = int(default_probability >= THRESHOLD)

    return {
        "predicted_default_probability": round(float(default_probability), 4),
        "classification_threshold": THRESHOLD,
        "predicted_loan_status": prediction,
        "prediction_label": (
            "Default" if prediction == 1 else "Non-default"
        )
    }
