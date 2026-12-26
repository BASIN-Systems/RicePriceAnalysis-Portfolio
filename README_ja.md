# Rice Price Analysis

日本国内の米価データを収集・加工し、価格推移の分析や将来予測に取り組むデータ分析プロジェクトです。

茨城県産コシヒカリを主な分析対象とし、公開されている統計データを活用して、米の相対取引価格や取引数量の推移を分析します。

[English version](README.md)

## プロジェクト概要

- **分析対象:** 茨城県産コシヒカリ
- **分析テーマ:** 米価の推移、価格変動要因、将来予測
- **価格単位:** 円 / 60kg
- **データ期間:** 2022年9月～2026年10月（抽出パイプラインの現在の対象期間）
- **使用言語:** Python

## 主な機能

### 1. データ抽出

農林水産省が公開する相対取引価格データを読み込み、指定した産地・品種の月次データを抽出します。

主な処理内容：

- 複数のCSVファイルの読み込み
- 年度やファイルごとに異なるヘッダー形式への対応
- 対象産地・品種のデータ抽出
- 価格・数量データの数値変換
- 月次データの統合

### 2. データ品質検証

抽出したデータに対して、以下の品質チェックを実施します。

- 対象期間の連続性
- 価格と数量の欠損状況の整合性
- 数値データの妥当性
- 負数や無限値の検出

元データで「-」と記載された値は欠損値として扱い、根拠のない数値補完は行いません。

### 3. データ分析

4つのJupyter Notebookを使用して、データの概観から価格分析、将来予測、予測モデルの改善まで段階的に分析します。

#### Notebook 01：データの概観

- データセットの構造と品質の確認
- 米価・取引数量の基本統計量の算出
- 時系列推移の可視化
- 価格と取引数量の相関分析

#### Notebook 02：米価分析

- 長期的な価格推移と月次変化の分析
- 前年同月との価格比較
- 価格変動の大きさの分析
- 季節性と価格分布の分析

#### Notebook 03：価格予測モデルの評価

- 6か月先の米価予測
- ベースラインモデルとRandom Forestの比較
- ウォークフォワード方式による時系列評価
- MAE、RMSE、MAPEを用いた予測誤差の分析

#### Notebook 04：価格予測モデルの改善

- 移動平均や価格変化率などの追加特徴量の作成
- Linear Regression、Ridge Regression、Random Forestの比較
- Random Forestの特徴量重要度分析
- 予測性能の改善効果とモデルの限界の考察

各Notebookには英語版と日本語版を用意しています。

## 分析結果

### 1. 米価の前年比推移

![Year-over-Year Rice Price Change](reports/figures/price_trend.png)

### 2. 予測モデルの精度比較（MAE）

![Model Comparison - MAE](reports/figures/model_comparison.png)

### 3. Random Forestの特徴量重要度

![Feature Importance](reports/figures/feature_importance.png)

## Project Structure

## 主な分析結果

- 分析期間中、米価には大きな価格水準の変化が見られました。
- 初期の予測評価では、単純なベースラインモデルがRandom Forestを上回りました。
- 追加特徴量によってRandom Forestの予測性能は改善しましたが、ベースラインモデルを上回るには至りませんでした。
- Random Forestでは、直近3か月の移動平均価格が重要な特徴量となりました。
- データ数の制約や市場環境の急激な変化が、予測精度向上の課題として確認されました。

## プロジェクト構成

```text
RicePriceAnalysis-Portfolio/
├── data/
│   ├── raw/                       # 元データ（Git管理対象外）
│   │   └── relative_transaction/  # 取得元CSV（Git管理対象外）
│   └── processed/                 # 加工済みデータ（Git管理対象外）
├── metadata/
│   ├── data_catalog.csv           # データファイルカタログ
│   └── data_sources.md            # データソース情報
├── notebooks/                     # 分析Notebook（英語版・日本語版）
├── reports/
│   └── figures/                   # 分析結果の図表
├── scripts/
│   ├── extract/                   # データ抽出スクリプト
│   └── transform/                 # データ変換スクリプト
├── src/
│   ├── analysis/                  # 分析モジュール
│   ├── data/                      # データ処理モジュール
│   └── visualization/             # 可視化モジュール
├── tests/
│   └── fixtures/                  # テスト用データ
└── requirements.txt
```

## 使用技術・動作環境

- **Python:** 3.14.6（動作確認済み）
- pandas
- NumPy
- Matplotlib
- openpyxl
- xlrd
- scikit-learn
- statsmodels
- Jupyter
- pytest

## セットアップ

### 1. リポジトリのクローン

```bash
git clone https://github.com/BASIN-Systems/RicePriceAnalysis-Portfolio.git
cd RicePriceAnalysis-Portfolio
```

### 2. 仮想環境の作成と有効化

PowerShellの場合：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. 依存ライブラリのインストール

```bash
pip install -r requirements.txt
```

## データの準備

元データはリポジトリに含めていません。

各データ提供元の公開情報を確認し、必要なCSVファイルを以下のディレクトリに配置してください。

```text
data/raw/relative_transaction/
```

ファイル名と対象期間は `metadata/data_catalog.csv` の登録内容に対応させてください。

データの取得元や利用上の注意点については、[metadata/data_sources.md](metadata/data_sources.md) を参照してください。

## 実行方法

### データ抽出

相対取引価格データの抽出スクリプトを実行します。

```bash
python scripts/extract/extract_relative_transaction.py
```

スクリプトはカタログと元CSVを読み込み、対象データを抽出して品質検証を行い、以下のファイルを生成します。

```text
data/processed/relative_transaction.csv
```

コマンドライン引数は以下で確認できます。

```bash
python scripts/extract/extract_relative_transaction.py --help
```

### 分析Notebook

データ抽出後、Jupyter Notebookを起動して `notebooks/` 内のNotebookを実行してください。

```bash
jupyter notebook
```

Notebookは以下の順番で実行することを想定しています。

1. `01_data_overview.ipynb`：データの概観
2. `02_price_analysis.ipynb`：米価分析
3. `03_forecast_evaluation.ipynb`：価格予測モデルの評価
4. `04_forecast_improvement.ipynb`：価格予測モデルの改善

日本語版Notebookにはファイル名末尾に `_ja` が付いています。

## テスト

テストスイートを実行します。

```bash
python -m pytest -v
```

テストでは、データ抽出、カタログ検証、重複列への対応、データ品質検証などを確認します。

## データソース

本プロジェクトでは、主に以下の公開統計データ・情報を利用します。

- [農林水産省](https://www.maff.go.jp/)
- [堂島取引所](https://www.odex.co.jp/data/historical-data/index.html)

詳細は [metadata/data_sources.md](metadata/data_sources.md) を参照してください。

## 注意事項

- 元データおよび加工済みデータはGit管理対象外です。
- データの再配布や利用条件は、各データ提供元に確認してください。
- 本リポジトリには、クライアント固有の情報や納品物は含まれていません。
- 予測結果は限られた観測データに基づく実験的な評価であり、将来の価格を保証するものではありません。

## 開発者

**BASIN Systems**

Pythonを活用した業務アプリケーション開発、データ処理、データ分析に取り組んでいます。

GitHub: [BASIN-Systems](https://github.com/BASIN-Systems)
