
const predictionForm = document.getElementById("prediction-form");
const resultSection = document.getElementById("result-section");
const resultContent = document.getElementById("result-content");
const resultPlaceholder = document.getElementById("result-placeholder");
const predictButton = document.querySelector(".predict-btn");


// Automatic loan-to-income ratio calculation
const incomeInput = document.getElementById("person_income");
const loanAmountInput = document.getElementById("loan_amnt");
const ratioInput = document.getElementById("loan_percent_income");
const ratioHint = ratioInput.nextElementSibling;

function updateLoanIncomeRatio() {
    const income = Number(incomeInput.value);
    const loanAmount = Number(loanAmountInput.value);

    if (income > 0 && loanAmount > 0) {
        const ratio = loanAmount / income;

        ratioInput.value = ratio.toFixed(2);
        ratioHint.textContent =
            `Automatically calculated: ${(ratio * 100).toFixed(1)}% of annual income.`;
    } else {
        ratioInput.value = "";
        ratioHint.textContent =
            "Automatically calculated using loan amount and annual income.";
    }
}

incomeInput.addEventListener("input", updateLoanIncomeRatio);
loanAmountInput.addEventListener("input", updateLoanIncomeRatio);


// Handle form submission
predictionForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const applicantData = {
        person_age: Number(document.getElementById("person_age").value),
        person_income: Number(document.getElementById("person_income").value),
        person_home_ownership: document.getElementById("person_home_ownership").value,
        person_emp_length: Number(document.getElementById("person_emp_length").value),
        loan_intent: document.getElementById("loan_intent").value,
        loan_amnt: Number(document.getElementById("loan_amnt").value),
        cb_person_default_on_file: document.getElementById("cb_person_default_on_file").value,
        cb_person_cred_hist_length: Number(document.getElementById("cb_person_cred_hist_length").value)
    };

    
    predictButton.disabled = true;
    predictButton.textContent = "Processing...";

    try {

        const response = await fetch("/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(applicantData)
        });

       if (!response.ok) {
    const errorData = await response.json();

    let errorMessage = "Prediction request failed.";

    if (Array.isArray(errorData.detail)) {
        errorMessage = errorData.detail
            .map(error => error.msg)
            .join(", ");
    } else if (typeof errorData.detail === "string") {
        errorMessage = errorData.detail;
    }

    throw new Error(errorMessage);
}

        const result = await response.json();

        displayResult(result);

    } catch (error) {

        
        resultPlaceholder.hidden = true;
        resultSection.hidden = false;

        resultContent.innerHTML = `
            <div class="result-card warning">
                <h3>Unable to Generate Prediction</h3>
                <p class="result-description">
                    ${escapeHTML(error.message)}
                </p>
            </div>
        `;

    } finally {

        predictButton.disabled = false;
        predictButton.innerHTML = 'Predict Default Risk <span>→</span>';

    }

});


// Display prediction result
function displayResult(result) {

    // Hide placeholder and show prediction
    resultPlaceholder.hidden = true;
    resultSection.hidden = false;

    const isDefault = result.predicted_loan_status === 1;

    const probability = (
        result.predicted_default_probability * 100
    ).toFixed(2);

    const resultClass = isDefault ? "warning" : "success";

    const resultDescription = isDefault
        ? "The model predicts a higher likelihood of loan default. This result may be considered during further credit assessment."
        : "The model predicts a lower likelihood of loan default based on the applicant information provided.";

    resultContent.innerHTML = `
    <div class="result-card ${resultClass}">

        <h3>Prediction Completed Successfully</h3>

        <p class="result-description">
            Predicted Default Probability
        </p>

        <div class="result-probability">
            ${probability}%
        </div>

        <span class="result-label ${resultClass}">
            ${escapeHTML(result.prediction_label)}
        </span>

    </div>
`;
    resultSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });

}


function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, function (character) {
        return {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        }[character];
    });
}


predictionForm.addEventListener("reset", function () {

    resultSection.hidden = false;
    resultPlaceholder.hidden = false;
    resultContent.innerHTML = "";

});
