from pathlib import Path
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

def _safe(value):
    return re.sub(r"[^A-Za-z0-9_-]+", "_", str(value)).strip("_")[:40] or "chart"

def generate_charts(df, chart_dir: Path, run_id="run"):
    """Create fresh charts from this run's processed DataFrame."""
    chart_dir.mkdir(parents=True, exist_ok=True)
    charts = []
    numeric_cols = list(df.select_dtypes(include=[np.number]).columns)
    categorical_cols = [c for c in df.columns if c not in numeric_cols and df[c].nunique(dropna=True) <= 30]

    def save(fig, title, chart_type, stem):
        filename = f"{run_id}_{stem}.png"

        fig.tight_layout(pad=2.0)
        fig.subplots_adjust(
            bottom=0.22,
            left=0.16,
            right=0.96,
            top=0.88
        )

        fig.savefig(
            chart_dir / filename,
            dpi=160,
            bbox_inches="tight",
            pad_inches=0.25,
            facecolor="white"
        )

        plt.close(fig)

        charts.append({
            "title": title,
            "type": chart_type,
            "file": filename
        })
    for col in numeric_cols[:10]:
        series = df[col].dropna()
        if series.empty:
            continue
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.histplot(series, kde=len(series) > 2 and series.nunique() > 2, ax=ax, color="#5B8DEF")
        ax.set_title(f"Distribution of {col}")
        ax.set_xlabel(str(col))
        save(fig, f"Distribution of {col}", "histogram", f"hist_{_safe(col)}")

    for col in categorical_cols[:6]:
        counts = df[col].astype("string").fillna("Missing").value_counts().head(15)
        if counts.empty:
            continue
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.barplot(x=counts.values, y=counts.index.astype(str), ax=ax, color="#39B8A5")
        ax.set_title(f"Count by {col}")
        ax.set_xlabel("Records")
        ax.set_ylabel(str(col))
        save(fig, f"Count by {col}", "bar", f"bar_{_safe(col)}")

    if len(numeric_cols) >= 2:
        corr = df[numeric_cols].corr()
        fig, ax = plt.subplots(figsize=(max(6, min(len(numeric_cols), 14) * .8), 5))
        sns.heatmap(corr, annot=len(numeric_cols) <= 8, cmap="vlag", center=0, ax=ax)
        ax.set_title("Correlation heatmap")
        save(fig, "Correlation heatmap", "heatmap", "correlation_heatmap")

    if numeric_cols and categorical_cols:
        for idx, target in enumerate(numeric_cols[:3]):
            group = categorical_cols[0]
            top_groups = df[group].value_counts().head(8).index
            subset = df[df[group].isin(top_groups)][[group, target]].dropna()
            if subset.empty:
                continue
            fig, ax = plt.subplots(figsize=(7, 4))
            sns.boxplot(data=subset, x=group, y=target, ax=ax, color="#8B78D8")
            ax.set_title(f"{target} by {group}")
            ax.tick_params(axis="x", rotation=25)
            save(fig, f"{target} by {group}", "boxplot", f"box_{_safe(target)}_by_{_safe(group)}")
    return charts
