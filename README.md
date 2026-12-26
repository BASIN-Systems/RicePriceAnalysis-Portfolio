# Rice Price Analysis

A data analysis project focused on collecting and processing rice price data in Japan, analyzing price trends, and evaluating forecasting approaches.

The primary subject of the analysis is Ibaraki-grown Koshihikari rice. The project uses publicly available statistical data to examine changes in relative transaction prices and transaction volumes.

[日本語版はこちら](README_ja.md)

## Project Overview

- **Target:** Ibaraki-grown Koshihikari rice
- **Analysis themes:** Rice price trends, price fluctuations, and forecasting
- **Price unit:** JPY / 60 kg
- **Data period:** September 2022 – October 2026 (current target period of the extraction pipeline)
- **Language:** Python

## Main Features

### 1. Data Extraction

The project loads publicly available relative transaction price data published by Japan's Ministry of Agriculture, Forestry and Fisheries (MAFF), and extracts monthly records for the specified production area and rice variety.

Main processing steps:

- Loading multiple CSV files
- Handling differences in header formats across files and years
- Filtering records by production area and rice variety
- Converting price and quantity fields to numeric values
- Consolidating monthly records

### 2. Data Quality Validation

The extracted data is checked for the following:

- Continuity of the target date range
- Consistency of missing values in price and quantity fields
- Validity of numeric values
- Negative values and infinite values

Values represented as `-` in the source data are treated as missing values. No unsupported numeric imputation is applied during extraction.

### 3. Data Analysis

Four Jupyter Notebooks cover the analysis process, from data overview and price analysis to forecasting evaluation and model improvement.

#### Notebook 01: Data Overview

- Inspecting dataset structure and data quality
- Calculating descriptive statistics for prices and transaction volumes
- Visualizing time-series trends
- Analyzing the correlation between price and transaction volume

#### Notebook 02: Price Analysis

- Analyzing long-term price trends and monthly changes
- Comparing prices with the same month in the previous year
- Examining price volatility
- Exploring seasonality and price distributions

#### Notebook 03: Forecast Evaluation

- Forecasting rice prices six months ahead
- Comparing a baseline model with Random Forest
- Evaluating forecasts using a walk-forward approach
- Analyzing forecast errors with MAE, RMSE, and MAPE

#### Notebook 04: Forecast Improvement

- Engineering additional features such as moving averages and price changes
- Comparing Linear Regression, Ridge Regression, and Random Forest
- Analyzing Random Forest feature importance
- Discussing model improvements and limitations

Both English and Japanese versions are provided for each Notebook.

## Analysis Results

### 1. Year-over-Year Rice Price Change

![Year-over-Year Rice Price Change](reports/figures/price_trend.png)

### 2. Forecast Model Comparison (MAE)

![Model Comparison - MAE](reports/figures/model_comparison.png)

### 3. Random Forest Feature Importance

![Feature Importance](reports/figures/feature_importance.png)

## Project Structure

## Key Findings

- Rice prices showed substantial changes in price levels during the analysis period.
- In the initial forecasting evaluation, the simple baseline model outperformed Random Forest.
- Additional features improved Random Forest performance, but it did not outperform the baseline model.
- The three-month moving average price was an important feature in the Random Forest model.
- Limited data and rapid changes in market conditions remain challenges for improving forecast accuracy.

## Project Structure

```text
RicePriceAnalysis-Portfolio/
├── data/
│   ├── raw/                       # Source data (excluded from Git)
│   │   └── relative_transaction/  # Downloaded CSV files (excluded from Git)
│   └── processed/                 # Processed data (excluded from Git)
├── metadata/
│   ├── data_catalog.csv           # Data file catalog
│   └── data_sources.md            # Data source information
├── notebooks/                     # Analysis Notebooks (English and Japanese)
├── reports/
│   └── figures/                   # Analysis charts and figures
├── scripts/
│   ├── extract/                   # Data extraction scripts
│   └── transform/                 # Data transformation scripts
├── src/
│   ├── analysis/                  # Analysis modules
│   ├── data/                      # Data processing modules
│   └── visualization/             # Visualization modules
├── tests/
│   └── fixtures/                  # Test fixtures
└── requirements.txt
```

## Requirements

- **Python:** 3.14.6 (tested)
- pandas
- NumPy
- Matplotlib
- openpyxl
- xlrd
- scikit-learn
- statsmodels
- Jupyter
- pytest

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/BASIN-Systems/RicePriceAnalysis-Portfolio.git
cd RicePriceAnalysis-Portfolio
```

### 2. Create and activate a virtual environment

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Data Preparation

Source data is not included in this repository.

Download the required CSV files from the relevant data providers and place them in:

```text
data/raw/relative_transaction/
```

Make sure the file names and target periods match the entries in `metadata/data_catalog.csv`.

For details about data sources and usage considerations, see [metadata/data_sources.md](metadata/data_sources.md).

## Usage

### Data extraction

Run the relative transaction price data extraction script:

```bash
python scripts/extract/extract_relative_transaction.py
```

The script reads the catalog and source CSV files, extracts the target records, performs data quality validation, and generates:

```text
data/processed/relative_transaction.csv
```

To see the available command-line arguments:

```bash
python scripts/extract/extract_relative_transaction.py --help
```

### Analysis Notebooks

After preparing the data, launch Jupyter Notebook and run the Notebooks in the `notebooks/` directory.

```bash
jupyter notebook
```

The recommended execution order is:

1. `01_data_overview.ipynb`: Data overview
2. `02_price_analysis.ipynb`: Price analysis
3. `03_forecast_evaluation.ipynb`: Forecast evaluation
4. `04_forecast_improvement.ipynb`: Forecast improvement

Japanese versions have the `_ja` suffix in their file names.

## Testing

Run the test suite with:

```bash
python -m pytest -v
```

The tests cover data extraction, catalog validation, handling of duplicate columns, and data quality validation.

## Data Sources

This project primarily uses the following public statistical data and information sources:

- [Ministry of Agriculture, Forestry and Fisheries (MAFF)](https://www.maff.go.jp/)
- [Dojima Exchange](https://www.odex.co.jp/data/historical-data/index.html)

For details, see [metadata/data_sources.md](metadata/data_sources.md).

## Notes

- Raw and processed data files are excluded from Git.
- Check the terms and conditions of each data provider before redistributing or reusing data.
- This repository does not contain client-specific information or client deliverables.
- Forecasts are experimental evaluations based on a limited number of observations and should not be interpreted as guarantees of future prices.

## Author

**BASIN Systems**

Focused on Python-based business application development, data processing, and data analysis.

GitHub: [BASIN-Systems](https://github.com/BASIN-Systems)
