from pathlib import Path

import pandas as pd
import pytest

from scripts.extract.extract_relative_transaction import extract_file, extract_consistent_value, load_catalog, \
    validate_extracted_data

FIXTURE_DIR = (
    Path(__file__).parent
    / "fixtures"
    / "relative_transaction"
)


def test_extract_ibaraki_koshihikari():
    file_path = FIXTURE_DIR / "sample_202601.csv"

    result = extract_file(
        file_path=file_path,
        period_start="202601",
        prefecture="茨城",
        brand="コシヒカリ",
    )

    assert result["date"] == "2026-01"
    assert result["price"] == 25000
    assert result["quantity"] == 120
    assert result["source_file"] == "sample_202601.csv"


def test_extract_target_not_found(tmp_path):
    file_path = tmp_path / "sample.csv"

    pd.DataFrame(
        {
            "産地": ["新潟"],
            "品種銘柄": ["コシヒカリ"],
            "令和8年1月_価格": ["28000"],
            "令和8年1月_数量": ["100"],
        }
    ).to_csv(file_path, index=False, encoding="utf-8-sig")

    with pytest.raises(ValueError, match="expected one target row"):
        extract_file(
            file_path=file_path,
            period_start="202601",
            prefecture="茨城",
            brand="コシヒカリ",
        )


def test_extract_multiple_targets(tmp_path):
    file_path = tmp_path / "sample.csv"

    pd.DataFrame(
        {
            "産地": ["茨城", "茨城"],
            "品種銘柄": ["コシヒカリ", "コシヒカリ"],
            "令和8年1月_価格": ["25000", "25100"],
            "令和8年1月_数量": ["120", "130"],
        }
    ).to_csv(file_path, index=False, encoding="utf-8-sig")

    with pytest.raises(ValueError, match="expected one target row"):
        extract_file(
            file_path=file_path,
            period_start="202601",
            prefecture="茨城",
            brand="コシヒカリ",
        )


def test_duplicate_candidate_columns_must_match():
    row = pd.Series(["25000", "25100"])

    with pytest.raises(ValueError, match="Inconsistent"):
        extract_consistent_value(
            row=row,
            positions=[0, 1],
            item="価格",
        )


def test_catalog_validation(tmp_path):
    catalog_file = tmp_path / "catalog.csv"

    pd.DataFrame(
        {
            "file_name": ["sample_202601.csv"],
            "data_type": ["relative_transaction"],
            "period_start": ["202601"],
        }
    ).to_csv(catalog_file, index=False, encoding="utf-8-sig")

    result = load_catalog(catalog_file)

    assert len(result) == 1
    assert result.iloc[0]["period_start"] == "202601"


def test_extract_without_reiwa_prefix(tmp_path):
    file_path = tmp_path / "sample.csv"

    pd.DataFrame(
        {
            "産地": ["茨城"],
            "品種銘柄": ["コシヒカリ"],
            "4年9月_価格（4年産米）": ["25000"],
            "4年9月_数量（４年産米）": ["120"],
        }
    ).to_csv(file_path, index=False, encoding="utf-8-sig")

    result = extract_file(
        file_path=file_path,
        period_start="202209",
        prefecture="茨城",
        brand="コシヒカリ",
    )

    assert result["price"] == 25000
    assert result["quantity"] == 120


def test_validate_extracted_data_success():
    result = pd.DataFrame(
        {
            "date": ["2026-01", "2026-02"],
            "price": [25000, 26000],
            "quantity": [120, 130],
            "source_file": ["sample1.csv", "sample2.csv"],
        }
    )

    validate_extracted_data(
        result=result,
        expected_periods=["202601", "202602"],
    )


def test_validate_extracted_data_missing_period():
    result = pd.DataFrame(
        {
            "date": ["2026-01", "2026-03"],
            "price": [25000, 26000],
            "quantity": [120, 130],
            "source_file": ["sample1.csv", "sample3.csv"],
        }
    )

    with pytest.raises(ValueError, match="Monthly periods"):
        validate_extracted_data(
            result=result,
            expected_periods=["202601", "202602", "202603"],
        )


def test_validate_extracted_data_missing_values_mismatch():
    result = pd.DataFrame(
        {
            "date": ["2026-01", "2026-02"],
            "price": [25000, pd.NA],
            "quantity": [120, 130],
            "source_file": ["sample1.csv", "sample2.csv"],
        }
    )

    with pytest.raises(ValueError, match="missing periods"):
        validate_extracted_data(
            result=result,
            expected_periods=["202601", "202602"],
        )


def test_validate_extracted_data_negative_values():
    result = pd.DataFrame(
        {
            "date": ["2026-01", "2026-02"],
            "price": [25000, -100],
            "quantity": [120, 130],
            "source_file": ["sample1.csv", "sample2.csv"],
        }
    )

    with pytest.raises(ValueError, match="Negative values"):
        validate_extracted_data(
            result=result,
            expected_periods=["202601", "202602"],
        )