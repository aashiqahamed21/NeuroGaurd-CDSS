import pandas as pd
from engine.ml_model import load_dataset, preprocess_data, train_models
from engine.framingham import calculate_framingham_risk
from sklearn.metrics import confusion_matrix, classification_report, roc_auc_score

# Load dataset
df = load_dataset("data/healthcare_stroke_dataset.csv")

# Preprocess for ML
X, y, preprocessor = preprocess_data(df)

# Train Logistic model
log_model, rf_model, X_test, y_test = train_models(X, y, preprocessor)

# Get test rows
test_indices = y_test.index
df_test = df.loc[test_indices]

# Framingham evaluation
y_pred_fram = []
y_prob_fram = []

for _, row in df_test.iterrows():
    input_data = {
        "gender": row["gender"].lower(),
        "age": row["age"],
        "hypertension": row["hypertension"],
        "heart_disease": row["heart_disease"],
        "avg_glucose_level": row["avg_glucose_level"],
        "bmi": row["bmi"],
        "smoking_status": row["smoking_status"]
    }

    pred, prob = calculate_framingham_risk(input_data)
    y_pred_fram.append(pred)
    y_prob_fram.append(prob)

# Evaluate Framingham
cm_fram = confusion_matrix(y_test, y_pred_fram)
roc_fram = roc_auc_score(y_test, y_prob_fram)

print("=== Framingham (Test Set) ===")
print("Confusion Matrix:\n", cm_fram)
print("ROC-AUC:", roc_fram)
print(classification_report(y_test, y_pred_fram))