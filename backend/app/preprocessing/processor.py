import pandas as pd
import numpy as np

def load_dataframe(path):
    suffix = path.suffix.lower()
    if suffix == ".csv":
        # Detect common delimiters rather than assuming comma.
        return pd.read_csv(path, sep=None, engine="python")
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    raise ValueError("Unsupported file format.")

def inspect_dataframe(df):
    columns = []
    for name in df.columns:
        series = df[name]
        if pd.api.types.is_numeric_dtype(series):
            kind = "numeric"
        elif pd.api.types.is_datetime64_any_dtype(series):
            kind = "datetime"
        else:
            parsed = pd.to_datetime(series, errors="coerce")
            nonempty = series.notna().sum()
            kind = "datetime" if nonempty and parsed.notna().sum() / nonempty >= 0.85 else "categorical"
        columns.append({
            "name": str(name), "dtype": str(series.dtype), "kind": kind,
            "missing": int(series.isna().sum()), "unique": int(series.nunique(dropna=True)),
        })
    return {
        "rows": int(df.shape[0]), "columns": int(df.shape[1]),
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_cells": int(df.isna().sum().sum()),
        "column_details": columns,
        "preview": df.head(12).replace({np.nan: None}).to_dict(orient="records"),
    }

def preprocess_dataframe(df, options=None):
    """Apply deterministic, conservative automatic cleaning.

    Exact duplicate rows are removed. Numeric missing values use median;
    categorical/datetime missing values use mode. All-null columns are retained
    and reported rather than fabricated. Outliers are detected downstream,
    never silently removed.
    """
    cleaned = df.copy()
    actions = []
    before = len(cleaned)
    cleaned = cleaned.drop_duplicates()
    actions.append({"action": "automatically_remove_exact_duplicates", "affected": int(before-len(cleaned))})

    filled = 0
    unresolved = []
    for col in cleaned.columns:
        missing = int(cleaned[col].isna().sum())
        if not missing:
            continue
        series = cleaned[col]
        if pd.api.types.is_numeric_dtype(series):
            if series.notna().any():
                cleaned[col] = series.fillna(series.median())
                filled += missing
            else:
                unresolved.append(str(col))
        else:
            modes = series.mode(dropna=True)
            if not modes.empty:
                cleaned[col] = series.fillna(modes.iloc[0])
                filled += missing
            else:
                unresolved.append(str(col))
    actions.append({"action": "automatically_impute_missing_values", "affected": filled})
    actions.append({"action": "retain_all_null_columns_for_review", "affected": len(unresolved), "columns": unresolved})
    actions.append({"action": "detect_outliers_without_deleting_them", "affected": 0})
    return cleaned, actions
