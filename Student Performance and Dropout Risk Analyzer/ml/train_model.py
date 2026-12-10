"""Train six explainable classifiers on the approved academic feature set."""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score)
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC
from sklearn.tree import DecisionTreeClassifier

from config import MODEL_FEATURE_COLUMNS, STUDENT_ID_COLUMN
from ml.preprocessing import make_preprocessor, model_input_frame


def train(dataset_path: Path, target: str, model_path: Path) -> dict:
    if not dataset_path.is_file():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")
    df = pd.read_csv(dataset_path)
    if target not in df.columns:
        raise ValueError(f"Target '{target}' is not a CSV column.")
    df = df.dropna(subset=[target]).drop_duplicates()
    features = [c for c in MODEL_FEATURE_COLUMNS
                if c in df.columns and c not in (target, STUDENT_ID_COLUMN)]
    absent = [c for c in MODEL_FEATURE_COLUMNS if c not in features]
    if absent:
        raise ValueError("Dataset is missing required prediction fields: " + ", ".join(absent))
    X = model_input_frame(df[features]).copy()
    y = df[target]
    counts = y.value_counts()
    if len(y) < 10 or y.nunique() < 2 or counts.min() < 2:
        raise ValueError("Need at least two target classes with enough labeled rows.")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=.2, random_state=42, stratify=y)

    # A calibrated linear SVM gives probability estimates for the UI while
    # keeping training practical on a 100k-row dataset.
    candidates = {
        "Decision Tree": DecisionTreeClassifier(max_depth=12, min_samples_split=8,
                                                  min_samples_leaf=3, random_state=42),
        "Logistic Regression": LogisticRegression(max_iter=2000, C=1.0),
        "Gaussian Naive Bayes": GaussianNB(),
        "K-Nearest Neighbors": KNeighborsClassifier(n_neighbors=11, weights="distance",
                                                     algorithm="auto", n_jobs=-1),
        "Random Forest": RandomForestClassifier(n_estimators=250, max_features="sqrt",
                                                min_samples_split=4, min_samples_leaf=2,
                                                n_jobs=-1, random_state=42),
        "Support Vector Machine": CalibratedClassifierCV(
            estimator=LinearSVC(C=1.0, max_iter=5000, random_state=42),
            method="sigmoid", cv=3, n_jobs=2),
    }
    results, fitted = {}, {}
    tree_importance = []
    for name, estimator in candidates.items():
        pipe = Pipeline([("preprocess", make_preprocessor(X)), ("classifier", estimator)])
        pipe.fit(X_train, y_train)
        predicted = pipe.predict(X_test)
        labels = list(pipe.classes_)
        results[name] = {
            "accuracy": float(accuracy_score(y_test, predicted)),
            "precision_weighted": float(precision_score(y_test, predicted, average="weighted", zero_division=0)),
            "recall_weighted": float(recall_score(y_test, predicted, average="weighted", zero_division=0)),
            "f1_weighted": float(f1_score(y_test, predicted, average="weighted", zero_division=0)),
            "precision_by_class": {str(c): float(v) for c, v in zip(labels, precision_score(y_test, predicted, labels=labels, average=None, zero_division=0))},
            "recall_by_class": {str(c): float(v) for c, v in zip(labels, recall_score(y_test, predicted, labels=labels, average=None, zero_division=0))},
            "confusion_matrix": confusion_matrix(y_test, predicted, labels=labels).tolist(),
            "labels": [str(v) for v in labels],
        }
        fitted[name] = pipe
        if name == "Decision Tree":
            names = pipe.named_steps["preprocess"].get_feature_names_out()
            values = pipe.named_steps["classifier"].feature_importances_
            tree_importance = sorted(
                ({"feature": str(f).replace("numeric__", "").replace("categorical__", ""), "value": float(v)}
                 for f, v in zip(names, values) if v > 0),
                key=lambda item: item["value"], reverse=True)[:12]

    # Select on weighted F1, then weighted recall, with accuracy as final tie-break.
    selected = max(results, key=lambda n: (results[n]["f1_weighted"],
                                           results[n]["recall_weighted"],
                                           results[n]["accuracy"]))
    numeric = X.select_dtypes(include="number")
    bounds = {c: {"min": float(numeric[c].min()), "max": float(numeric[c].max())}
              for c in numeric.columns}
    steps = {c: (0.1 if pd.api.types.is_float_dtype(numeric[c]) else 1)
             for c in numeric.columns}
    feature_types = {c: ("number" if pd.api.types.is_numeric_dtype(X[c]) else "category") for c in X.columns}
    options = {c: sorted(map(str, X[c].dropna().unique())) for c in X.columns if feature_types[c] == "category"}
    model_path.parent.mkdir(parents=True, exist_ok=True)
    bundle = {"pipeline": fitted[selected], "pipelines": fitted, "model_name": selected,
              "target": target, "features": list(X.columns), "metrics": results,
              "feature_types": feature_types, "feature_options": options,
              "feature_bounds": bounds, "feature_steps": steps,
              "decision_tree_feature_importance": tree_importance,
              "trained_rows": int(len(df)), "test_rows": int(len(X_test)),
              "classes": [str(v) for v in fitted[selected].classes_]}
    joblib.dump(bundle, model_path, compress=3)
    return {"selected_model": selected, "metrics": results, "rows": len(df),
            "features": list(X.columns), "classes": bundle["classes"]}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--output", default="ml/saved_model.joblib")
    args = parser.parse_args()
    print(json.dumps(train(Path(args.data), args.target, Path(args.output)), indent=2))
