from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


sns.set_theme(style="whitegrid", context="notebook")
PALETTE = sns.color_palette("Set2")


def _save_figure(fig: plt.Figure, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return out_path


def bar_chart(df: pd.DataFrame, column: str, output_dir: str = "output", top_n: int = 15) -> Path:
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found.")

    counts = df[column].astype("string").fillna("<missing>").value_counts().head(top_n)
    if counts.empty:
        raise ValueError(f"Column '{column}' has no plottable values.")

    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(x=counts.index.tolist(), y=counts.values.tolist(), ax=ax, color=PALETTE[0])
    ax.set_title(f"Top {len(counts)} Categories in {column}")
    ax.set_xlabel(column)
    ax.set_ylabel("Count")
    ax.tick_params(axis="x", rotation=35)

    out_path = Path(output_dir) / f"{column}_bar.png"
    return _save_figure(fig, out_path)


def line_chart(df: pd.DataFrame, x: str, y: str, output_dir: str = "output") -> Path:
    if x not in df.columns or y not in df.columns:
        raise ValueError(f"Columns '{x}' and/or '{y}' not found.")
    if not pd.api.types.is_numeric_dtype(df[y]):
        raise TypeError(f"Column '{y}' must be numeric for a line chart.")

    plot_df = df[[x, y]].dropna().copy()
    if plot_df.empty:
        raise ValueError("No valid rows available for line chart.")

    fig, ax = plt.subplots(figsize=(9, 5))
    sns.lineplot(data=plot_df, x=x, y=y, marker="o", ax=ax, color=PALETTE[1])
    ax.set_title(f"{y} over {x}")
    ax.set_xlabel(x)
    ax.set_ylabel(y)

    out_path = Path(output_dir) / f"{x}_vs_{y}_line.png"
    return _save_figure(fig, out_path)


def histogram(df: pd.DataFrame, column: str, bins: int = 20, output_dir: str = "output") -> Path:
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found.")
    if not pd.api.types.is_numeric_dtype(df[column]):
        raise TypeError(f"Column '{column}' must be numeric for a histogram.")

    values = df[column].dropna()
    if values.empty:
        raise ValueError(f"Column '{column}' has no numeric values.")

    fig, ax = plt.subplots(figsize=(9, 5))
    sns.histplot(values, bins=bins, kde=True, ax=ax, color=PALETTE[2])
    ax.set_title(f"Histogram of {column}")
    ax.set_xlabel(column)
    ax.set_ylabel("Frequency")

    out_path = Path(output_dir) / f"{column}_hist.png"
    return _save_figure(fig, out_path)
