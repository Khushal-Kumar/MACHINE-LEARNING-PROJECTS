"""Load the trained sklearn pipeline and provide model predictions."""
import joblib
from config import MODEL_PATH

def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Trained model missing. Run: python models/train_model.py")
    return joblib.load(MODEL_PATH)

def classify(pipeline, texts):
    predictions = pipeline.predict(texts)
    probabilities = pipeline.predict_proba(texts)
    classes = list(pipeline.classes_)
    return [(str(label), float(max(row)) * 100) for label, row in zip(predictions, probabilities)]
