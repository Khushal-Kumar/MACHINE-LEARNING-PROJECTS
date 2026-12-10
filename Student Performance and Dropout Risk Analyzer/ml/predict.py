"""Inference helpers for the saved training pipeline."""
import joblib
import math
import pandas as pd
from ml.preprocessing import model_input_frame


def load_model(path):
    return joblib.load(path)


def predict(bundle, values):
    features = bundle["features"]
    missing = [name for name in features if name not in values]
    if missing:
        raise ValueError("Missing feature values: " + ", ".join(missing))
    row = pd.DataFrame([{name: values[name] for name in features}], columns=features)
    row = model_input_frame(row)
    for name, options in bundle.get("feature_options", {}).items():
        if str(values[name]) not in options:
            raise ValueError(f"Choose a valid {name} value from the available options.")
    for name, bounds in bundle.get("feature_bounds", {}).items():
        try:
            value = float(values[name])
        except (TypeError, ValueError):
            raise ValueError(f"{name} must be numeric.") from None
        if not math.isfinite(value) or value < bounds["min"] or value > bounds["max"]:
            raise ValueError(f"{name} must be between {bounds['min']} and {bounds['max']}.")
        row[name] = value
    pipeline = bundle["pipeline"]
    label = pipeline.predict(row)[0]
    probabilities = pipeline.predict_proba(row)[0] if hasattr(pipeline, "predict_proba") else None
    return {"label": str(label), "probabilities": ({str(c): float(p) for c, p in zip(pipeline.classes_, probabilities)}
                                                     if probabilities is not None else None)}

