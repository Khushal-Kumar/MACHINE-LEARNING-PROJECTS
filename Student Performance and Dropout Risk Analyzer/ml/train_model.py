"""Train and compare explainable classifiers against an explicitly selected target."""
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

from ml.preprocessing import make_preprocessor, model_input_frame
from config import MODEL_FEATURE_COLUMNS, STUDENT_ID_COLUMN


def train(dataset_path: Path, target: str, model_path: Path) -> dict:
    if not dataset_path.is_file():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")
    df = pd.read_csv(dataset_path)
    if target not in df.columns:
        raise ValueError(f"Target '{target}' is not a CSV column. Available columns: {', '.join(map(str, df.columns))}")
    df = df.dropna(subset=[target]).drop_duplicates()
    y = df[target]
    selected_features = [column for column in MODEL_FEATURE_COLUMNS
                         if column in df.columns and column not in (target, STUDENT_ID_COLUMN)]
    if not selected_features:
        raise ValueError("No approved model input columns from STUDENT_COLUMNS exist in this dataset.")
    X = model_input_frame(df.loc[:, selected_features]).dropna(axis=1, how="all")
    if len(y) < 5 or y.nunique() < 2:
        raise ValueError("At least five usable rows and two target classes are required.")
    counts = y.value_counts()
    stratify = y if counts.min() >= 2 else None
    test_count = max(1, round(len(y) * .2))
    if stratify is not None and test_count < y.nunique():
        raise ValueError("Dataset is too small for an 80:20 stratified split. Add more labeled records.")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=.2, random_state=42, stratify=stratify)
    candidates = {
        "Decision Tree": DecisionTreeClassifier(max_depth=5, min_samples_split=4,
                                                min_samples_leaf=2, class_weight="balanced", random_state=42),
        "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced")
    }
    results, fitted = {}, {}
    decision_tree_importance = []
    for name, estimator in candidates.items():
        pipeline = Pipeline([("preprocess", make_preprocessor(X)), ("classifier", estimator)])
        pipeline.fit(X_train, y_train)
        predicted = pipeline.predict(X_test)
        results[name] = {
            "accuracy": float(accuracy_score(y_test, predicted)),
            "precision_weighted": float(precision_score(y_test, predicted, average="weighted", zero_division=0)),
            "recall_weighted": float(recall_score(y_test, predicted, average="weighted", zero_division=0)),
            "f1_weighted": float(f1_score(y_test, predicted, average="weighted", zero_division=0)),
            "confusion_matrix": confusion_matrix(y_test, predicted, labels=list(pipeline.classes_)).tolist(),
            "labels": [str(v) for v in pipeline.classes_],
        }
        fitted[name] = pipeline
        if name == "Decision Tree":
            feature_names = pipeline.named_steps["preprocess"].get_feature_names_out()
            decision_tree_importance = sorted(
                ({"feature": str(feature), "value": float(value)}
                for feature, value in zip(feature_names, estimator.feature_importances_) if value > 0),
                key=lambda item: item["value"], reverse=True)[:10]
    # Prioritise weighted F1, then weighted recall; ties favor the simpler tree.
    selected = max(results, key=lambda n: (results[n]["f1_weighted"], results[n]["recall_weighted"], n == "Decision Tree"))
    model_path.parent.mkdir(parents=True, exist_ok=True)
    feature_types = {str(c): ("number" if pd.api.types.is_numeric_dtype(X[c]) else "category") for c in X.columns}
    feature_options = {str(c): sorted(map(str, X[c].dropna().unique().tolist()))
                       for c in X.columns if feature_types[str(c)] == "category"}
    joblib.dump({"pipeline": fitted[selected], "pipelines": fitted, "model_name": selected,
                 "target": target, "features": list(X.columns), "metrics": results,
                 "feature_types": feature_types, "feature_options": feature_options,
                 "decision_tree_feature_importance": decision_tree_importance,
                 "trained_rows": int(len(df)), "test_rows": int(len(X_test)),
                 "classes": [str(v) for v in fitted[selected].classes_]}, model_path)
    return {"selected_model": selected, "metrics": results, "rows": len(df),
            "features": list(X.columns), "classes": [str(v) for v in fitted[selected].classes_]}


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", required=True); p.add_argument("--target", required=True)
    p.add_argument("--output", default="ml/saved_model.joblib")
    args = p.parse_args()
    print(json.dumps(train(Path(args.data), args.target, Path(args.output)), indent=2))

