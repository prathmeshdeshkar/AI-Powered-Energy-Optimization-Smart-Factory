
from pathlib import Path

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    classification_report,
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATASET_PATH = PROJECT_ROOT / "datasets" / "ai4i2020.csv"
MODEL_PATH = (
    PROJECT_ROOT / "ml-model" / "saved_models" / "failure_model.pkl"
)


# Load dataset
df = pd.read_csv(DATASET_PATH)

print("Dataset shape:", df.shape)

# Check relationship between binary target and failure type
print("\nTarget vs Failure Type:")
print(pd.crosstab(df["Target"], df["Failure Type"]))


# Features and target
features = [
    "Type",
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]",
]

X = df[features]
y = df["Target"].astype(int)

# Separate categorical and numerical features
categorical_features = ["Type"]

numerical_features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]",
]

preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features,
        ),
        (
            "numerical",
            "passthrough",
            numerical_features,
        ),
    ]
)

# Stratified split preserves failure proportions
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y,
)

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))

# Build classification pipeline
model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        (
            "classifier",
            RandomForestClassifier(
                n_estimators=400,
                class_weight="balanced_subsample",
                random_state=42,
                min_samples_leaf=2,
                n_jobs=-1,
            ),
        ),
    ]
)

# Train model
print("\nTraining failure prediction model...")
model.fit(X_train, y_train)

# Predictions
FAILURE_THRESHOLD = 0.40

y_prob = model.predict_proba(X_test)[:, 1]

y_pred = (y_prob >= FAILURE_THRESHOLD).astype(int)
# Compare different failure-detection thresholds
print("\n========== THRESHOLD COMPARISON ==========")

for threshold in [0.50, 0.40, 0.30, 0.20, 0.10]:
    threshold_predictions = (y_prob >= threshold).astype(int)

    print(f"\nThreshold: {threshold}")

    print(
        "Precision:",
        round(precision_score(y_test, threshold_predictions), 4)
    )

    print(
        "Recall:",
        round(recall_score(y_test, threshold_predictions), 4)
    )

    print(
        "F1 Score:",
        round(f1_score(y_test, threshold_predictions), 4)
    )

    print("Confusion Matrix:")
    print(confusion_matrix(y_test, threshold_predictions))

# Evaluation
print("\n========== MODEL EVALUATION ==========")

print("Accuracy:", round(accuracy_score(y_test, y_pred), 4))
print("Precision:", round(precision_score(y_test, y_pred), 4))
print("Recall:", round(recall_score(y_test, y_pred), 4))
print("F1 Score:", round(f1_score(y_test, y_pred), 4))
print("ROC-AUC:", round(roc_auc_score(y_test, y_prob), 4))
print(
    "PR-AUC (Average Precision):",
    round(average_precision_score(y_test, y_prob), 4),
)

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

# Save trained pipeline
MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
joblib.dump(model, MODEL_PATH)
print("Failure detection threshold:", FAILURE_THRESHOLD)
print("\nModel saved successfully:")
print(MODEL_PATH)
