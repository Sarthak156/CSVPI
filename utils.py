from pathlib import Path

import pandas as pd

def create_output_folder(base_path: str = "output") -> Path:
    """Create (if not exists) and return the output folder Path.

    Args:
        base_path: Relative path from the project root where output files will be stored.
    Returns:
        pathlib.Path object pointing to the output directory.
    """
    output_dir = Path(base_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir

def save_report(report: str, filename: str, folder: Path) -> Path:
    """Save a plain‑text report to the given folder.

    Args:
        report: The string content of the report.
        filename: Name of the file (e.g., "stats.txt").
        folder: Path object to the output folder where the file will be written.
    Returns:
        Path to the written file.
    """
    file_path = folder / filename
    file_path.write_text(report.strip() + "\n", encoding="utf-8")
    return file_path


def save_dataframe(df: pd.DataFrame, filename: str, folder: Path) -> Path:
    """Save a DataFrame as CSV in the output folder."""
    file_path = folder / filename
    df.to_csv(file_path, index=False)
    return file_path
