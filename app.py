import streamlit as st
import pandas as pd
import io
import csv
import zipfile
from pathlib import Path

from analyzer import clean_data, detect_trend, stats_report
from charts import bar_chart, line_chart, histogram
from utils import create_output_folder, save_dataframe, save_report


def _read_uploaded_csv(uploaded_file, delimiter_choice: str = "Auto") -> pd.DataFrame:
    """Read uploaded CSV robustly with optional user-selected delimiter."""
    raw = uploaded_file.getvalue()
    text = raw.decode("utf-8", errors="replace")

    delimiter_map = {
        "Comma (,)": ",",
        "Semicolon (;)": ";",
        "Tab": "\t",
        "Pipe (|)": "|",
    }

    if delimiter_choice in delimiter_map:
        return pd.read_csv(io.StringIO(text), sep=delimiter_map[delimiter_choice])

    try:
        return pd.read_csv(io.StringIO(text))
    except Exception:
        pass

    try:
        dialect = csv.Sniffer().sniff(text[:4096], delimiters=[",", ";", "\t", "|"])
        return pd.read_csv(io.StringIO(text), sep=dialect.delimiter)
    except Exception:
        return pd.read_csv(io.StringIO(text), sep=None, engine="python")


def _get_output_zip(output_dir: Path) -> bytes:
    """Create a ZIP archive of all files in the output directory."""
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in output_dir.rglob("*"):
            if file_path.is_file():
                arcname = file_path.relative_to(output_dir)
                zf.write(file_path, arcname=arcname)
    zip_buffer.seek(0)
    return zip_buffer.getvalue()

st.set_page_config(page_title="CSV Data Analyzer", layout="wide")
st.title("CSV Data Analyzer")
st.caption("Upload a CSV file, clean messy data, analyze trends, and export reports.")

uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])
if uploaded_file is not None:
    delimiter_choice = st.sidebar.selectbox(
        "CSV Delimiter",
        options=["Auto", "Comma (,)", "Semicolon (;)", "Tab", "Pipe (|)"],
        index=0,
        help="If your file appears as one column, pick the correct delimiter and re-upload/reload.",
    )

    df_raw = _read_uploaded_csv(uploaded_file, delimiter_choice)
    df = clean_data(df_raw)
    output_dir = create_output_folder("output")

    # If the CSV was parsed as a single combined column, retry with auto-separator.
    if len(df.columns) == 1:
        try:
            df_raw = pd.read_csv(
                io.StringIO(uploaded_file.getvalue().decode("utf-8", errors="replace")),
                sep=None,
                engine="python",
            )
            df = clean_data(df_raw)
        except Exception:
            pass

    numeric_columns = [str(col) for col in df.select_dtypes(include=["number"]).columns]
    categorical_columns = [str(col) for col in df.select_dtypes(include=["object", "string", "category"]).columns]
    all_columns = [str(col) for col in df.columns]

    left, right = st.columns([2, 1])
    with left:
        st.subheader("Preview")
        st.dataframe(df.head(20), use_container_width=True)
    with right:
        st.subheader("Dataset Info")
        st.write(f"Rows: {len(df)}")
        st.write(f"Columns: {len(df.columns)}")
        st.write(f"Numeric columns: {len(numeric_columns)}")
        if len(df.columns) == 1:
            st.warning("Only one column detected. Change 'CSV Delimiter' in the sidebar and reload.")

    st.sidebar.header("Actions")
    show_summary = st.sidebar.checkbox("Show Summary Statistics")
    show_trend = st.sidebar.checkbox("Detect Linear Trends")
    hist_column = st.sidebar.selectbox(
        "Histogram Column (numeric)",
        options=["-- none --"] + numeric_columns,
    )
    bar_column = st.sidebar.selectbox(
        "Bar Chart Column (categorical)",
        options=["-- none --"] + categorical_columns,
    )
    line_x = st.sidebar.selectbox(
        "Line Chart X-axis",
        options=["-- none --"] + all_columns,
    )
    line_y = st.sidebar.selectbox(
        "Line Chart Y‑axis (numeric)",
        options=["-- none --"] + numeric_columns,
    )

    if show_summary:
        report = stats_report(df)
        st.subheader("Statistical Summary")
        st.text(report)
        stats_path = save_report(report, "stats.txt", output_dir)
        col1, col2 = st.columns([3, 1])
        with col1:
            st.caption(f"Saved report: {stats_path}")
        with col2:
            st.download_button(
                label="📥 Download",
                data=report.encode("utf-8"),
                file_name="stats.txt",
                mime="text/plain",
            )

    if show_trend:
        trends = detect_trend(df)
        st.subheader("Linear Trend Detection")
        if not trends:
            st.write("No numeric columns with enough data for trends.")
        else:
            trend_lines = []
            for col, (slope, intercept) in trends.items():
                trend_lines.append(f"{col}: slope={slope:.4f}, intercept={intercept:.4f}")
            trend_text = "\n".join(trend_lines)
            st.text(trend_text)
            trend_path = save_report(trend_text, "trend.txt", output_dir)
            col1, col2 = st.columns([3, 1])
            with col1:
                st.caption(f"Saved report: {trend_path}")
            with col2:
                st.download_button(
                    label="📥 Download",
                    data=trend_text.encode("utf-8"),
                    file_name="trend.txt",
                    mime="text/plain",
                )

    if hist_column != "-- none --":
        try:
            hist_path = histogram(df, hist_column, output_dir=str(output_dir))
            st.subheader(f"Histogram – {hist_column}")
            st.image(str(hist_path))
            with open(hist_path, "rb") as f:
                st.download_button(
                    label="📥 Download Image",
                    data=f.read(),
                    file_name=hist_path.name,
                    mime="image/png",
                )
        except Exception as e:
            st.error(f"Histogram error: {e}")

    if bar_column != "-- none --":
        try:
            bar_path = bar_chart(df, bar_column, output_dir=str(output_dir))
            st.subheader(f"Bar Chart – {bar_column}")
            st.image(str(bar_path))
            with open(bar_path, "rb") as f:
                st.download_button(
                    label="📥 Download Image",
                    data=f.read(),
                    file_name=bar_path.name,
                    mime="image/png",
                )
        except Exception as e:
            st.error(f"Bar chart error: {e}")

    if line_x != "-- none --" and line_y != "-- none --":
        try:
            line_path = line_chart(df, line_x, line_y, output_dir=str(output_dir))
            st.subheader(f"Line Chart – {line_y} vs {line_x}")
            st.image(str(line_path))
            with open(line_path, "rb") as f:
                st.download_button(
                    label="📥 Download Image",
                    data=f.read(),
                    file_name=line_path.name,
                    mime="image/png",
                )
        except Exception as e:
            st.error(f"Line chart error: {e}")

    cleaned_path = save_dataframe(df, "cleaned_data.csv", output_dir)
    cleaned_csv = df.to_csv(index=False).encode("utf-8")
    st.subheader("📥 Downloads")
    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            label="📊 Download Cleaned CSV",
            data=cleaned_csv,
            file_name="cleaned_data.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with col2:
        st.download_button(
            label="📋 Download All Reports (ZIP)",
            data=_get_output_zip(output_dir),
            file_name="analysis_results.zip",
            mime="application/zip",
            use_container_width=True,
        )
    st.caption(f"Saved cleaned CSV: {cleaned_path}")
else:
    st.info("Please upload a CSV file to begin analysis.")
