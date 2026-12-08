from pydantic import BaseModel

class AnalysisOptions(BaseModel):
    """Internal automatic-analysis settings; users do not configure these."""
    remove_duplicates: bool = True
    missing_strategy: str = "automatic"
    outlier_method: str = "both"
    correlation_threshold: float = 0.7
    target_column: str | None = None
    group_column: str | None = None
