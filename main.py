import argparse
import sys
from pathlib import Path

from analyzer import load_csv, clean_data, stats_report, detect_trend
from charts import bar_chart, line_chart, histogram
from utils import create_output_folder, save_dataframe, save_report

def parse_args():
    parser = argparse.ArgumentParser(
        description="Python Data Analysis CLI – load CSV, clean, generate stats and charts."
    )
    parser.add_argument("csv_file", help="Path to the CSV file to analyze")
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Print statistical summary of numeric columns",
    )
    parser.add_argument(
        "--hist",
        metavar="COLUMN",
        help="Generate a histogram for the specified numeric column",
    )
    parser.add_argument(
        "--bar",
        metavar="COLUMN",
        help="Generate a bar chart for the specified categorical column",
    )
    parser.add_argument(
        "--line",
        nargs=2,
        metavar=("X_COLUMN", "Y_COLUMN"),
        help="Generate a line chart using X and Y columns",
    )
    parser.add_argument(
        "--trend",
        action="store_true",
        help="Detect linear trends for numeric columns and print slope/intercept",
    )
    parser.add_argument(
        "--export-cleaned",
        action="store_true",
        help="Export cleaned CSV to output/cleaned_data.csv",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run summary, trend, and auto charts in one command",
    )
    parser.add_argument(
        "--output-dir",
        default="output",
        help="Directory where reports and charts will be saved (default: output)",
    )
    return parser.parse_args()

def main():
    args = parse_args()
    csv_path = Path(args.csv_file)
    if not csv_path.is_file():
        sys.exit(f"Error: CSV file not found: {csv_path}")

    output_dir = create_output_folder(args.output_dir)
    df_raw = load_csv(str(csv_path))
    df = clean_data(df_raw)

    run_summary = args.summary or args.all
    run_trend = args.trend or args.all

    if not any([run_summary, run_trend, args.hist, args.bar, args.line, args.export_cleaned, args.all]):
        print("No action flags passed, running --summary by default.")
        run_summary = True

    if run_summary:
        report = stats_report(df)
        print(report)
        save_report(report, "stats.txt", output_dir)
        print(f"Statistical report saved to {output_dir / 'stats.txt'}")

    if args.hist:
        column = args.hist
        try:
            hist_path = histogram(df, column)
            print(f"Histogram saved to {hist_path}")
        except Exception as e:
            print(f"Failed to generate histogram for column '{column}': {e}")

    if args.bar:
        column = args.bar
        try:
            bar_path = bar_chart(df, column, output_dir=str(output_dir))
            print(f"Bar chart saved to {bar_path}")
        except Exception as e:
            print(f"Failed to generate bar chart for column '{column}': {e}")

    if args.line:
        x_col, y_col = args.line
        try:
            line_path = line_chart(df, x_col, y_col, output_dir=str(output_dir))
            print(f"Line chart saved to {line_path}")
        except Exception as e:
            print(f"Failed to generate line chart for columns '{x_col}' and '{y_col}': {e}")

    if run_trend:
        trends = detect_trend(df)
        if not trends:
            print("No numeric columns with sufficient data to detect trends.")
        else:
            lines = []
            for col, (slope, intercept) in trends.items():
                lines.append(f"{col}: slope={slope:.4f}, intercept={intercept:.4f}")
            trend_report = "\n".join(lines)
            print(trend_report)
            save_report(trend_report, "trend.txt", output_dir)
            print(f"Trend report saved to {output_dir / 'trend.txt'}")

    if args.all:
        numeric_cols = list(df.select_dtypes(include=["number"]).columns)
        cat_cols = list(df.select_dtypes(include=["object", "string", "category"]).columns)

        if numeric_cols and not args.hist:
            try:
                hist_path = histogram(df, numeric_cols[0], output_dir=str(output_dir))
                print(f"Auto histogram saved to {hist_path}")
            except Exception as e:
                print(f"Auto histogram skipped: {e}")

        if cat_cols and not args.bar:
            try:
                bar_path = bar_chart(df, cat_cols[0], output_dir=str(output_dir))
                print(f"Auto bar chart saved to {bar_path}")
            except Exception as e:
                print(f"Auto bar chart skipped: {e}")

    if args.export_cleaned or args.all:
        cleaned_path = save_dataframe(df, "cleaned_data.csv", output_dir)
        print(f"Cleaned data exported to {cleaned_path}")

    print("Done.")

if __name__ == "__main__":
    main()
