import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    roc_auc_score
)

from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline

import joblib


# -----------------------------
# LOAD AND PREPROCESS DATA
# -----------------------------
def load_dataset(path):
    df = pd.read_csv(path)
    return df


def preprocess_data(df):
    X = df.drop("stroke", axis=1)
    y = df["stroke"]

    categorical_cols = [
        "gender",
        "ever_married",
        "work_type",
        "Residence_type",
        "smoking_status"
    ]

    numerical_cols = [
        "age",
        "avg_glucose_level",
        "bmi",
        "hypertension",
        "heart_disease"
    ]

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_cols),
            ("num", "passthrough", numerical_cols)
        ]
    )

    return X, y, preprocessor


# -----------------------------
# TRAIN MODEL WITH SMOTE
# -----------------------------
def train_models(X, y, preprocessor):

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    smote = SMOTE(random_state=42)

    # Logistic Regression Pipeline
    log_model = ImbPipeline(steps=[
        ("preprocess", preprocessor),
        ("smote", smote),
        ("classifier", LogisticRegression(max_iter=1000))
    ])

    # Random Forest Pipeline
    rf_model = ImbPipeline(steps=[
        ("preprocess", preprocessor),
        ("smote", smote),
        ("classifier", RandomForestClassifier(n_estimators=200, random_state=42))
    ])

    log_model.fit(X_train, y_train)
    rf_model.fit(X_train, y_train)

    return log_model, rf_model, X_test, y_test


# -----------------------------
# EVALUATION
# -----------------------------
def evaluate_model(model, X_test, y_test):

    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    cm = confusion_matrix(y_test, y_pred)
    report = classification_report(y_test, y_pred)
    roc = roc_auc_score(y_test, y_prob)

    return {
        "confusion_matrix": cm,
        "classification_report": report,
        "roc_auc": roc
    }


# -----------------------------
# SAVE MODEL
# -----------------------------
def save_model(model, path="models/trained_model.pkl"):
    joblib.dump(model, path)