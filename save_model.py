import joblib
from engine.ml_model import load_dataset, preprocess_data, train_models

# Load dataset
df = load_dataset("data/healthcare_stroke_dataset.csv")

# Preprocess
X, y, preprocessor = preprocess_data(df)

# Train model
log_model, rf_model, X_test, y_test = train_models(X, y, preprocessor)

# Save model and preprocessor
joblib.dump(log_model, "engine/logistic_model.pkl")
joblib.dump(preprocessor, "engine/preprocessor.pkl")

print("Model and preprocessor saved successfully.")