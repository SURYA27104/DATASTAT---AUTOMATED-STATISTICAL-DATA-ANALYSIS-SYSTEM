def generate_insights(profile, results, preprocessing_actions):
    insights = []
    if profile.get("missing_cells", 0):
        insights.append(f"The uploaded dataset contained {profile['missing_cells']} missing cell(s) before preprocessing.")
    if profile.get("duplicate_rows", 0):
        insights.append(f"The uploaded dataset contained {profile['duplicate_rows']} exact duplicate row(s).")
    for item in preprocessing_actions:
        if item.get("affected"):
            insights.append(f"Automatic preprocessing: {item['action'].replace('_', ' ')} affected {item['affected']} item(s).")
        if item.get("columns"):
            insights.append(f"Columns containing only missing values were retained for review: {', '.join(item['columns'])}.")
    for column, values in results["outliers"].items():
        count = max(values.get("iqr_count", 0), values.get("zscore_count", 0))
        if count:
            insights.append(f"'{column}' has {count} potential outlier(s). They were flagged for review and not deleted.")
    strong = [x for x in results["correlations"] if x["strong"]]
    if strong:
        best = max(strong, key=lambda x: abs(x["correlation"]))
        direction = "positive" if best["correlation"] > 0 else "negative"
        insights.append(f"The strongest detected relationship is a {direction} correlation between '{best['x']}' and '{best['y']}' (r = {best['correlation']:.3f}). Correlation does not establish causation.")
    elif len(results["numeric_columns"]) >= 2:
        insights.append("No numeric feature pair reached the automatic strong-correlation threshold of 0.7.")
    for col, test in results.get("distribution_tests", {}).items():
        p = test.get("p_value")
        if p is not None:
            insights.append(f"Normality assessment for '{col}': {test['interpretation']} (p = {p:.4g}).")
    if results.get("welch_t_test"):
        t = results["welch_t_test"]
        insights.append(f"Automatic group comparison: {t['test']} for '{t['target']}' across '{t['group']}' (p = {t['p_value']:.4g}). Interpret in context; statistical association is not causation.")
    if not insights:
        insights.append("The dataset was processed successfully. There were insufficient patterns for additional rule-based observations.")
    return insights
