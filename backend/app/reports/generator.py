from pathlib import Path
import json

def write_reports(results, insights, cleaned_df, report_dir: Path, processed_dir: Path, run_id: str):
    report_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)
    json_path = report_dir / f"{run_id}_results.json"
    md_path = report_dir / f"{run_id}_report.md"
    csv_path = processed_dir / f"{run_id}_cleaned.csv"

    cleaned_df.to_csv(csv_path, index=False)
    payload = {"results": results, "insights": insights}
    json_path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")

    lines = ["# DataStat Analysis Report", "", f"- Rows analyzed: {results['rows_analyzed']}",
             f"- Numeric columns: {len(results['numeric_columns'])}", "", "## Key observations"]
    lines += [f"- {item}" for item in insights]
    lines += ["", "## Descriptive statistics", ""]
    for col, stats in results["descriptive_statistics"].items():
        lines.append(f"### {col}")
        for key, value in stats.items():
            lines.append(f"- {key}: {value}")
        lines.append("")
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return {"json": json_path.name, "markdown": md_path.name, "cleaned_csv": csv_path.name}
