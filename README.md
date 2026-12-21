# Rice Price Analysis

日本国内の米価データを収集・加工し、価格推移の分析や将来予測に取り組むデータ分析プロジェクトです。

茨城県産コシヒカリを主な分析対象とし、公開されている統計データを活用して、米の相対取引価格や取引数量の推移を分析します。

## Project Overview

- **分析対象:** 茨城県産コシヒカリ
- **分析テーマ:** 米価の推移、価格変動要因、将来予測
- **価格単位:** 円 / 60kg
- **データ期間:** 2022年9月～2026年10月（抽出パイプラインの現在の対象期間）
- **使用言語:** Python

## Features

### 1. Data Extraction

農林水産省が公開する相対取引価格データを読み込み、指定した産地・品種の月次データを抽出します。

主な処理内容：

- 複数のCSVファイルの読み込み
- 年度やファイルごとに異なるヘッダー形式への対応
- 対象産地・品種のデータ抽出
- 価格・数量データの数値変換
- 月次データの統合

### 2. Data Quality Validation

抽出したデータに対して、以下の品質チェックを実施します。

- 対象期間の連続性
- 価格と数量の欠損状況の整合性
- 数値データの妥当性
- 負数や無限値の検出

元データで「-」と記載された値は欠損値として扱い、根拠のない数値補完は行いません。

### 3. Data Analysis

今後、抽出したデータを利用して、価格推移や変動傾向の分析を進めます。

## Project Structure

```text
RicePriceAnalysis-Portfolio/
├── data/
│   ├── raw/                       # Raw data (not included in Git)
│   │   └── relative_transaction/  # Source CSV files (not included in Git)
│   └── processed/                 # Processed data (not included in Git)
├── metadata/
│   ├── data_catalog.csv           # Data file catalog
│   └── data_sources.md            # Data source information
├── notebooks/                     # Analysis notebooks
├── reports/
│   └── figures/                   # Generated figures
├── scripts/
│   ├── extract/                   # Data extraction scripts
│   └── transform/                 # Data transformation scripts
├── src/
│   ├── analysis/                  # Analysis modules
│   ├── data/                      # Data processing modules
│   └── visualization/             # Visualization modules
├── tests/
│   └── fixtures/                  # Test data
└── requirements.txt
```

## Requirements

- Python 3.14.6 (tested)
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

Clone the repository:

```bash
git clone https://github.com/BASIN-Systems/RicePriceAnalysis-Portfolio.git
cd RicePriceAnalysis-Portfolio
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Data Preparation

Raw data is not included in this repository.

Download the required source data from the official data providers and place the CSV files in the following directory:

```text
data/raw/relative_transaction/
```

The file names and target periods must correspond to the entries in `metadata/data_catalog.csv`.

Refer to [metadata/data_sources.md](metadata/data_sources.md) for source information.

## Usage

Run the relative transaction data extraction script:

```bash
python scripts/extract/extract_relative_transaction.py
```

The script reads the catalog and raw CSV files, extracts the target data, performs data quality validation, and generates:

```text
data/processed/relative_transaction.csv
```

Optional command-line arguments:

```bash
python scripts/extract/extract_relative_transaction.py --help
```

## Testing

Run the test suite:

```bash
python -m pytest -v
```

The tests cover data extraction, catalog validation, duplicate-column handling, and data quality validation.

## Data Sources

The project uses publicly available statistical data, primarily from the following sources:

- [Ministry of Agriculture, Forestry and Fisheries of Japan (MAFF)](https://www.maff.go.jp/)
- [DoJima Exchange](https://www.odex.co.jp/data/historical-data/index.html)

See [metadata/data_sources.md](metadata/data_sources.md) for details.

## Notes

- Raw and processed data files are excluded from Git.
- Data redistribution and usage conditions must be confirmed with each data provider.
- No client-specific information or deliverables are included in this repository.

## Author

**BASIN Systems**

Python-based business application development, data processing, and data analysis.

GitHub: [BASIN-Systems](https://github.com/BASIN-Systems)