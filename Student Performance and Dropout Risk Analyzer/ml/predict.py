"""Inference helpers for the saved training pipeline."""
import joblib
import pandas as pd


def load_model(path):
    return joblib.load(path)


def predict(bundle, values):
    features = bundle["features"]
    missing = [name for name in features if name not in values]
    if missing:
        raise ValueError("Missing feature values: " + ", ".join(missing))
    row = pd.DataFrame([{name: values[name] for name in features}], columns=features)
    pipeline = bundle["pipeline"]
    label = pipeline.predict(row)[0]
    probabilities = pipeline.predict_proba(row)[0] if hasattr(pipeline, "predict_proba") else None
    return {"label": str(label), "probabilities": ({str(c): float(p) for c, p in zip(pipeline.classes_, probabilities)}
                                                     if probabilities is not None else None)}

