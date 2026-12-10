"""Schema-aware preprocessing helpers. Transformations are fitted in pipelines."""
import pandas as pd
from config import FLAG_COLUMNS
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def make_preprocessor(X: pd.DataFrame) -> ColumnTransformer:
    numeric = X.select_dtypes(include="number").columns.tolist()
    categorical = [c for c in X.columns if c not in numeric]
    num_pipe = Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())])
    cat_pipe = Pipeline([("impute", SimpleImputer(strategy="most_frequent")),
                         ("encode", OneHotEncoder(handle_unknown="ignore"))])
    # GaussianNB needs dense values; this small fixed feature set stays modest in memory.
    return ColumnTransformer([("numeric", num_pipe, numeric), ("categorical", cat_pipe, categorical)],
                             remainder="drop", sparse_threshold=0)


def model_input_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Keep binary flags categorical, consistently for fitting and inference."""
    frame = frame.copy()
    for column in FLAG_COLUMNS:
        if column in frame.columns:
            def label(value):
                if pd.isna(value): return "Missing"
                if str(value) in {"1", "1.0", "True", "Yes"}: return "Yes"
                if str(value) in {"0", "0.0", "False", "No"}: return "No"
                return str(value)
            frame[column] = frame[column].map(label)
    return frame

