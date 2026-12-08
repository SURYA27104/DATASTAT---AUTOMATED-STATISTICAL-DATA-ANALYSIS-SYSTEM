from app.preprocessing.processor import inspect_dataframe, preprocess_dataframe
from app.core.schemas import AnalysisOptions
from app.statistics.engine import analyze_dataframe
import pandas as pd

def test_profile_and_analysis():
    df = pd.DataFrame({"value": [1, 2, 3, 100], "group": ["a", "a", "b", "b"]})
    profile = inspect_dataframe(df)
    assert profile["rows"] == 4
    options = AnalysisOptions()
    cleaned, actions = preprocess_dataframe(df, options)
    result = analyze_dataframe(cleaned, options)
    assert "value" in result["descriptive_statistics"]
    assert "value" in result["outliers"]
