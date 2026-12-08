import numpy as np
import pandas as pd
from scipy import stats

def _json_number(value):
    if value is None or pd.isna(value) or not np.isfinite(value):
        return None
    return float(value)

def analyze_dataframe(df, options=None):
    numeric = df.select_dtypes(include=[np.number])
    descriptive = {}
    for col in numeric.columns:
        s = numeric[col].dropna()
        if s.empty:
            continue
        modes = s.mode()
        descriptive[str(col)] = {
            "count": int(s.count()), "mean": _json_number(s.mean()),
            "median": _json_number(s.median()),
            "mode": _json_number(modes.iloc[0]) if not modes.empty else None,
            "std": _json_number(s.std()), "variance": _json_number(s.var()),
            "min": _json_number(s.min()), "q1": _json_number(s.quantile(.25)),
            "q3": _json_number(s.quantile(.75)), "max": _json_number(s.max()),
            "skewness": _json_number(s.skew()), "kurtosis": _json_number(s.kurtosis()),
            "missing": int(df[col].isna().sum()),
        }

    corr = numeric.corr()
    covariance = numeric.cov()
    correlations = []
    cols = list(corr.columns)
    threshold = getattr(options, "correlation_threshold", 0.7)
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            value = corr.loc[a, b]
            if pd.notna(value):
                correlations.append({"x": str(a), "y": str(b), "correlation": float(value),
                                     "strong": bool(abs(value) >= threshold)})

    outliers = {}
    for col in numeric.columns:
        s = numeric[col].dropna()
        if len(s) < 4 or s.nunique() < 2:
            continue
        q1, q3 = s.quantile(.25), s.quantile(.75)
        iqr = q3 - q1
        iqr_mask = (s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)
        std = s.std()
        zscore_count = int((np.abs((s - s.mean()) / std) > 3).sum()) if std and np.isfinite(std) else 0
        outliers[str(col)] = {
            "iqr_count": int(iqr_mask.sum()), "zscore_count": zscore_count,
            "method": "IQR and Z-score", "removed": 0,
        }

    distributions = {}
    for col in numeric.columns:
        s = numeric[col].dropna()
        if len(s) >= 8 and s.nunique() > 1:
            sample = s if len(s) <= 5000 else s.sample(5000, random_state=42)
            try:
                stat, pvalue = stats.normaltest(sample)
                distributions[str(col)] = {
                    "normality_test": "D'Agostino-Pearson",
                    "statistic": _json_number(stat), "p_value": _json_number(pvalue),
                    "interpretation": "Evidence against normality" if pvalue < .05 else "No significant evidence against normality",
                    "sample_size": int(len(sample)),
                }
            except Exception:
                continue

    # Automatically choose Welch's t-test when a numeric variable and a
    # categorical variable with exactly two usable groups are available.
    t_test = None
    categorical = [c for c in df.columns if c not in numeric.columns]
    for target in numeric.columns:
        for group in categorical:
            pairs = df[[group, target]].dropna()
            levels = pairs[group].unique()
            if len(levels) == 2:
                samples = [pairs.loc[pairs[group] == level, target].astype(float).values for level in levels]
                if all(len(sample) >= 2 for sample in samples):
                    stat, pvalue = stats.ttest_ind(samples[0], samples[1], equal_var=False)
                    t_test = {
                        "test": "Welch's independent samples t-test",
                        "target": str(target), "group": str(group),
                        "group_labels": [str(x) for x in levels],
                        "statistic": _json_number(stat), "p_value": _json_number(pvalue),
                        "groups": 2,
                        "interpretation": "Statistically significant difference detected (p < 0.05)." if pvalue < .05 else "No statistically significant difference detected (p >= 0.05).",
                    }
                    break
        if t_test:
            break

    return {
        "rows_analyzed": int(len(df)),
        "numeric_columns": [str(c) for c in numeric.columns],
        "categorical_columns": [str(c) for c in categorical],
        "descriptive_statistics": descriptive,
        "correlation_matrix": corr.round(4).replace({np.nan: None}).to_dict(),
        "covariance_matrix": covariance.round(4).replace({np.nan: None}).to_dict(),
        "correlations": correlations, "outliers": outliers,
        "distribution_tests": distributions, "welch_t_test": t_test,
    }
