# Python Data Analysis CLI + Web App

A portfolio-ready Python project that analyzes CSV files from the command line and through a Streamlit web app.

## Features

- Load CSV datasets
- Clean messy values (whitespace, common null tokens, duplicates)
- Generate dataset statistics
- Detect simple linear trends for numeric columns
- Create charts (histogram, bar chart, line chart)
- Export reports and cleaned CSV files
- Run as both CLI and deployable web app

## Project Structure

```text
CSVPI/
├── main.py
├── analyzer.py
├── charts.py
├── utils.py
├── app.py
├── sample_data.csv
├── requirements.txt
└── output/
```

## Tech Stack

- Python
- pandas
- numpy
- matplotlib
- seaborn
- streamlit

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## CLI Usage

Run the CLI with a CSV file:

```bash
python main.py sample_data.csv --summary
```

### Common Commands

```bash
python main.py sample_data.csv --summary
python main.py sample_data.csv --hist Sales
python main.py sample_data.csv --trend
python main.py sample_data.csv --bar Category
python main.py sample_data.csv --line Date Sales
python main.py sample_data.csv --all
```

### CLI Flags

- `--summary` Generate summary report
- `--hist COLUMN` Generate histogram for numeric column
- `--bar COLUMN` Generate bar chart for categorical column
- `--line X_COLUMN Y_COLUMN` Generate line chart
- `--trend` Detect linear trends
- `--export-cleaned` Export cleaned data to CSV
- `--all` Run full analysis (summary + trend + auto charts + cleaned CSV)
- `--output-dir PATH` Save outputs to a custom folder

## Web App Usage

Run Streamlit locally:

```bash
streamlit run app.py
```

Web app includes:

- CSV upload
- Data preview
- Summary statistics
- Trend detection
- Interactive chart selection
- Cleaned CSV download

## Output Artifacts

Generated in `output/`:

- `stats.txt`
- `trend.txt`
- `*_hist.png`
- `*_bar.png`
- `*_line.png`
- `cleaned_data.csv`

## Deploy (Streamlit Community Cloud)

1. Push this repository to GitHub.
2. Go to Streamlit Community Cloud.
3. Connect your GitHub repository.
4. Set the app entry file to `app.py`.
5. Deploy.

## Recruiter-Friendly Pitch

This project demonstrates practical data analysis skills with both developer and recruiter workflows:

- CLI for automation and reproducibility
- Web UI for non-technical users and live demos
- Data cleaning, analysis, visualization, and report export in one project

## License

Use this project for learning and portfolio purposes.
