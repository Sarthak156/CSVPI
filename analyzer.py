from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd


MISSING_TOKENS = {
    "",
    "na",
    "n/a",
    "none",
    "null",
    "nan",
    "-",
    "--",
    "unknown",
}


def load_csv(filepath: str) -> pd.DataFrame:
    """Load CSV with a small encoding fallback for common messy files."""
    last_error: Optional[Exception] = None
    for encoding in ("utf-8", "utf-8-sig", "latin1"):
        try:
            return pd.read_csv(filepath, encoding=encoding)
        except Exception as exc:  # pragma: no cover
            last_error = exc
    raise RuntimeError(f"Failed to load CSV '{filepath}': {last_error}")


def _maybe_convert_numeric(series: pd.Series) -> pd.Series:
    """Convert string-like columns to numeric only when most values parse cleanly."""
    if not (pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series)):
        return series

    normalized = series.astype("string")
    # Handle common numeric formatting artifacts like commas and currency symbols.
    normalized = normalized.str.replace(",", "", regex=False)
    normalized = normalized.str.replace(r"[$€£₹%]", "", regex=True)

    parsed = pd.to_numeric(normalized, errors="coerce")
    non_null = series.notna().sum()
    if non_null == 0:
        return series

    parse_ratio = parsed.notna().sum() / non_null
    return parsed if parse_ratio >= 0.8 else series


def _maybe_convert_datetime(series: pd.Series, column_name: str) -> pd.Series:
    """Convert likely date columns while avoiding accidental conversions."""
    if not (pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series)):
        return series

    likely_date = any(token in column_name.lower() for token in ("date", "time", "day"))
    if not likely_date:
        return series

    parsed = pd.to_datetime(series, errors="coerce")
    non_null = series.notna().sum()
    if non_null == 0:
        return series

    parse_ratio = parsed.notna().sum() / non_null
    return parsed if parse_ratio >= 0.8 else series


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean DataFrame values and infer practical types."""
    cleaned = df.copy()
    cleaned.columns = [str(col).strip() for col in cleaned.columns]

    for col in cleaned.select_dtypes(include=["object", "string"]).columns:
        normalized = cleaned[col].astype("string").str.strip()
        lowered = normalized.str.lower()
        normalized = normalized.mask(lowered.isin(MISSING_TOKENS), pd.NA)
        cleaned[col] = normalized

    cleaned.dropna(how="all", inplace=True)
    cleaned.dropna(axis=1, how="all", inplace=True)
    cleaned.drop_duplicates(inplace=True)

    for col in cleaned.columns:
        cleaned[col] = _maybe_convert_datetime(cleaned[col], col)
        cleaned[col] = _maybe_convert_numeric(cleaned[col])

    return cleaned.reset_index(drop=True)


def stats_report(df: pd.DataFrame) -> str:
    """Generate a text report with shape, missing values, and summaries."""
    if df.empty:
        return "Dataset is empty after cleaning."

    lines: List[str] = []
    lines.append("Dataset Summary")
    lines.append("=" * 60)
    lines.append(f"Rows: {len(df)}")
    lines.append(f"Columns: {len(df.columns)}")
    lines.append("")

    lines.append("Missing Values (Top 10)")
    lines.append("-" * 60)
    missing = df.isna().sum().sort_values(ascending=False)
    lines.append(missing.head(10).to_string())
    lines.append("")

    numeric = df.select_dtypes(include=[np.number])
    if not numeric.empty:
        lines.append("Numeric Statistics")
        lines.append("-" * 60)
        lines.append(numeric.describe().to_string())
        lines.append("")
    else:
        lines.append("Numeric Statistics")
        lines.append("-" * 60)
        lines.append("No numeric columns found.")
        lines.append("")

    categorical = df.select_dtypes(include=["object", "string", "category"])
    if not categorical.empty:
        lines.append("Top Categories (Up to 3 Columns)")
        lines.append("-" * 60)
        for col in categorical.columns[:3]:
            lines.append(f"[{col}]")
            lines.append(categorical[col].value_counts(dropna=True).head(5).to_string())
            lines.append("")

    return "\n".join(lines).strip()


def _time_or_index_axis(df: pd.DataFrame) -> Tuple[pd.Series, str]:
    """Choose datetime axis when available, otherwise use row index."""
    datetime_cols = [c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c])]
    if datetime_cols:
        col = datetime_cols[0]
        return df[col], col
    return pd.Series(np.arange(len(df))), "row_index"


def detect_trend(df: pd.DataFrame) -> Dict[str, Tuple[float, float]]:
    """Detect simple linear trends for each numeric column."""
    trends: Dict[str, Tuple[float, float]] = {}
    numeric = df.select_dtypes(include=[np.number])
    if numeric.empty:
        return trends

    axis, axis_name = _time_or_index_axis(df)
    if axis_name != "row_index":
        ordinal = pd.to_datetime(axis, errors="coerce").map(lambda x: x.toordinal() if pd.notna(x) else np.nan)
        origin = ordinal.min(skipna=True)
        x_base = ordinal - origin
    else:
        x_base = axis.astype(float)

    for col in numeric.columns:
        combined = pd.DataFrame({"x": x_base, "y": numeric[col]}).dropna()
        if len(combined) < 2:
            continue
        slope, intercept = np.polyfit(combined["x"].values, combined["y"].values, 1)
        trends[col] = (float(slope), float(intercept))

    return trends
