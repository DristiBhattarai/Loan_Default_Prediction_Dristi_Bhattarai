
import pandas as pd


def preprocess_input(input_data, config):
    """
    Prepare raw loan applicant information for the trained model.
    Applies the same feature engineering rules used during model training.
    """

    # Convert applicant information into a DataFrame
    df = pd.DataFrame([input_data])

    # 1. Age group
    age_bins = [0, 25, 40, 60, float("inf")]
    age_labels = ["Young", "Adult", "Middle-aged", "Senior"]

    df["age_group"] = pd.cut(
        df["person_age"],
        bins=age_bins,
        labels=age_labels,
        right=False
    )

    # 2. Employment group
    emp_bins = [-1, 1, 5, 10, float("inf")]
    emp_labels = [
        "New",
        "Early",
        "Experienced",
        "Highly Experienced"
    ]

    df["employment_group"] = pd.cut(
        df["person_emp_length"],
        bins=emp_bins,
        labels=emp_labels
    )

    # 3. Income group
    income_bins = [
        -float("inf"),
        config["income_q1"],
        config["income_median"],
        config["income_q3"],
        float("inf")
    ]

    income_labels = [
        "Low",
        "Lower-Middle",
        "Upper-Middle",
        "High"
    ]

    df["income_group"] = pd.cut(
        df["person_income"],
        bins=income_bins,
        labels=income_labels,
        include_lowest=True
    )

    # 4. High loan burden
    df["high_loan_burden"] = (
        df["loan_percent_income"] > 0.30
    ).astype(int)

    # 5. Credit history group
    credit_bins = [0, 3, 8, 15, float("inf")]
    credit_labels = ["Short", "Moderate", "Long", "Very Long"]

    df["credit_history_group"] = pd.cut(
        df["cb_person_cred_hist_length"],
        bins=credit_bins,
        labels=credit_labels
    )

    # Arrange features in the exact order used during model training
    feature_columns = [
        "person_age",
        "person_income",
        "person_emp_length",
        "loan_amnt",
        "loan_percent_income",
        "cb_person_cred_hist_length",
        "high_loan_burden",
        "person_home_ownership",
        "loan_intent",
        "cb_person_default_on_file",
        "age_group",
        "employment_group",
        "income_group",
        "credit_history_group"
    ]

    return df[feature_columns]
