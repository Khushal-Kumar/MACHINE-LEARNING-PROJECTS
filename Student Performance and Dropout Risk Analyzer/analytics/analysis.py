"""Calculations over the configured CSV; no example records are substituted."""
import pandas as pd
from config import FLAG_COLUMNS, STUDENT_COLUMNS, STUDENT_ID_COLUMN


def load_dataset(path):
    if not path.is_file():
        return None
    return pd.read_csv(path)


def yes_no_flags(frame):
    """Return a copy with selected binary flags rendered as readable labels."""
    frame = frame.copy()
    def label(value):
        if pd.isna(value): return "Missing"
        if value in (1, 1.0, True, "1", "1.0", "Yes"): return "Yes"
        if value in (0, 0.0, False, "0", "0.0", "No"): return "No"
        return str(value)
    for column in FLAG_COLUMNS:
        if column in frame.columns:
            frame[column] = frame[column].map(label)
    return frame


def student_view(df):
    """Selected columns only; target and unrequested fields remain internal."""
    columns = [name for name in STUDENT_COLUMNS if name in df.columns]
    return yes_no_flags(df.loc[:, columns])


def profile(df):
    numeric = df.select_dtypes(include="number")
    return {"rows": int(len(df)), "columns": list(map(str, df.columns)),
            "numeric": list(map(str, numeric.columns)),
            "categorical": [str(c) for c in df.columns if c not in numeric.columns],
            "missing": {str(k): int(v) for k, v in df.isna().sum().items()},
            "duplicates": int(df.duplicated().sum())}


def summary(df, target=None):
    out = profile(df)
    numeric = df.select_dtypes(include="number")
    analytic_numeric = numeric.drop(columns=[STUDENT_ID_COLUMN], errors="ignore")
    out["averages"] = {str(k): float(v) for k, v in analytic_numeric.mean().dropna().items()}
    out["distributions"] = {}
    for col in df.columns:
        if col == target or df[col].nunique(dropna=True) <= 20:
            counts = df[col].astype("string").fillna("Missing").value_counts().head(30)
            out["distributions"][str(col)] = {str(k): int(v) for k, v in counts.items()}
    if target and target in df.columns:
        out["target"] = target
        out["target_distribution"] = out["distributions"].get(target, {})
    corr = analytic_numeric.corr().round(3)
    out["correlation"] = {str(i): {str(j): (None if pd.isna(v) else float(v)) for j, v in row.items()}
                           for i, row in corr.iterrows()}
    observations = []
    if target and target in out.get("distributions", {}):
        counts = out["distributions"][target]
        if counts:
            top = max(counts, key=counts.get)
            observations.append(f"Most common {target} value: {top} ({counts[top]} of {len(df)} records).")
    if out["duplicates"]:
        observations.append(f"{out['duplicates']} duplicate rows were found in the source data.")
    if out["missing"]:
        key = max(out["missing"], key=out["missing"].get)
        if out["missing"][key]: observations.append(f"{key} has the most missing values ({out['missing'][key]}).")
    out["observations"] = observations
    return out

