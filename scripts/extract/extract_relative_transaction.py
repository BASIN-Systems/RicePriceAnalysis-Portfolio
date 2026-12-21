import argparse
import csv
import re
from pathlib import Path

import pandas as pd


# ============================================================
# Project paths
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_CATALOG = BASE_DIR / "metadata" / "data_catalog.csv"
DEFAULT_INPUT_DIR = BASE_DIR / "data" / "raw" / "relative_transaction"
DEFAULT_OUTPUT = BASE_DIR / "data" / "processed" / "relative_transaction.csv"


# ============================================================
# Extraction settings
# ============================================================

DATA_TYPE = "relative_transaction"


# ============================================================
# Catalog
# ============================================================

def load_catalog(catalog_file: Path) -> pd.DataFrame:
    """Load and validate the data catalog."""

    if not catalog_file.exists():
        raise FileNotFoundError(f"Catalog not found: {catalog_file}")

    catalog = pd.read_csv(
        catalog_file,
        encoding="utf-8-sig",
        dtype=str,
    ).fillna("")

    required = {"file_name", "data_type", "period_start"}

    if not required.issubset(catalog.columns):
        raise ValueError(
            f"Catalog must contain columns: {sorted(required)}"
        )

    catalog = catalog[
        catalog["data_type"].str.strip() == DATA_TYPE
    ].copy()

    if catalog.empty:
        raise ValueError(
            f"No records found for data_type='{DATA_TYPE}'."
        )

    catalog["file_name"] = catalog["file_name"].str.strip()
    catalog["period_start"] = catalog["period_start"].str.strip()

    if catalog["file_name"].eq("").any():
        raise ValueError("Catalog contains an empty file_name.")

    invalid = ~catalog["period_start"].str.fullmatch(r"\d{6}")

    if invalid.any():
        raise ValueError(
            "period_start must use YYYYMM format:\n"
            f"{catalog.loc[invalid, ['file_name', 'period_start']]}"
        )

    if catalog["file_name"].duplicated().any():
        raise ValueError("Duplicate file names found in catalog.")

    for value in catalog["period_start"]:
        month = int(value[4:6])
        if not 1 <= month <= 12:
            raise ValueError(f"Invalid period_start: {value}")

    if catalog["period_start"].duplicated().any():
        raise ValueError("Duplicate periods found in catalog.")

    return catalog.sort_values("period_start").reset_index(drop=True)


# ============================================================
# CSV loading
# ============================================================

def read_csv_with_duplicate_check(file_path: Path) -> pd.DataFrame:
    """Preserve duplicate headers and remove identical columns."""

    with file_path.open("r", encoding="utf-8-sig", newline="") as f:
        headers = next(csv.reader(f))

    df = pd.read_csv(
        file_path,
        encoding="utf-8-sig",
        dtype=str,
        header=None,
        skiprows=1,
    )

    if len(headers) != len(df.columns):
        raise ValueError(
            f"Header and data column counts differ: {file_path.name}"
        )

    positions_by_header = {}

    for position, header in enumerate(headers):
        positions_by_header.setdefault(header, []).append(position)

    keep_positions = []

    for header, positions in positions_by_header.items():
        first_position = positions[0]
        base = df.iloc[:, first_position].fillna("").str.strip()

        keep_positions.append(first_position)

        for position in positions[1:]:
            other = df.iloc[:, position].fillna("").str.strip()

            if not base.equals(other):
                keep_positions.append(position)

    result = df.iloc[:, keep_positions].copy()
    result.columns = [headers[i] for i in keep_positions]

    return result


# ============================================================
# Value extraction
# ============================================================


def find_monthly_column_positions(
    columns: list[str],
    year: int,
    month: int,
    item: str,
) -> list[int]:
    """Find candidate columns for a target month."""

    reiwa_year = year - 2018

    pattern = re.compile(
        rf"^(?:令和)?{reiwa_year}年{month}月_{re.escape(item)}"
    )

    matched = [
        i
        for i, column in enumerate(columns)
        if pattern.match(str(column))
    ]

    if not matched:
        raise ValueError(
            f"Column not found: {year}-{month:02d} {item}"
        )

    return matched


def to_numeric(series: pd.Series) -> pd.Series:
    """Convert numeric strings to numbers."""

    cleaned = (
        series.astype(str)
        .str.replace(",", "", regex=False)
        .str.strip()
        .replace({"-": pd.NA, "": pd.NA, "nan": pd.NA})
    )

    return pd.to_numeric(cleaned, errors="raise")


def extract_consistent_value(
    row: pd.Series,
    positions: list[int],
    item: str,
) -> float:
    """Check duplicate candidate columns before extraction."""

    values = [
        to_numeric(pd.Series([row.iloc[position]])).iloc[0]
        for position in positions
    ]

    first_value = values[0]

    for value in values[1:]:
        if pd.isna(first_value) and pd.isna(value):
            continue

        if pd.isna(first_value) or pd.isna(value):
            raise ValueError(f"Inconsistent {item} columns: {values}")

        if first_value != value:
            raise ValueError(f"Inconsistent {item} columns: {values}")

    return first_value


# ============================================================
# File extraction
# ============================================================

def extract_file(
    file_path: Path,
    period_start: str,
    prefecture: str,
    brand: str,
) -> dict:
    """Extract monthly price and quantity."""

    if not file_path.exists():
        raise FileNotFoundError(f"CSV not found: {file_path}")

    year = int(period_start[:4])
    month = int(period_start[4:6])

    df = read_csv_with_duplicate_check(file_path)

    required_columns = {"産地", "品種銘柄"}

    if not required_columns.issubset(df.columns):
        raise ValueError(
            f"Required columns missing: {file_path.name}"
        )

    price_positions = find_monthly_column_positions(
        df.columns.tolist(), year, month, "価格"
    )

    quantity_positions = find_monthly_column_positions(
        df.columns.tolist(), year, month, "数量"
    )

    target = df[
        (df["産地"].str.strip() == prefecture)
        & (df["品種銘柄"].str.strip() == brand)
    ]

    if len(target) != 1:
        raise ValueError(
            f"{file_path.name}: expected one target row, "
            f"found {len(target)}"
        )

    target_row = target.iloc[0]

    return {
        "date": f"{year}-{month:02d}",
        "price": extract_consistent_value(
            target_row, price_positions, "価格"
        ),
        "quantity": extract_consistent_value(
            target_row, quantity_positions, "数量"
        ),
        "source_file": file_path.name,
    }


def validate_extracted_data(
    result: pd.DataFrame,
    expected_periods: list[str],
) -> None:
    """Validate extracted monthly data."""

    # 1. Check monthly continuity
    expected_dates = pd.PeriodIndex(
        [
            f"{period[:4]}-{period[4:6]}"
            for period in expected_periods
        ],
        freq="M",
    )

    actual_dates = pd.PeriodIndex(
        result["date"],
        freq="M",
    )

    if not actual_dates.equals(expected_dates):
        raise ValueError(
            "Monthly periods are missing or inconsistent."
        )

    # 2. Check missing value consistency
    price_missing = result["price"].isna()
    quantity_missing = result["quantity"].isna()

    if not price_missing.equals(quantity_missing):
        raise ValueError(
            "Price and quantity missing periods do not match."
        )

    # 3. Check numeric values and non-negative values
    for column in ["price", "quantity"]:
        values = pd.to_numeric(
            result[column],
            errors="raise",
        )

        if not values.dropna().map(
            lambda value: pd.notna(value) and abs(value) != float("inf")
        ).all():
            raise ValueError(
                f"Invalid numeric values found in {column}."
            )

        if (values.dropna() < 0).any():
            raise ValueError(
                f"Negative values found in {column}."
            )


# ============================================================
# Main
# ============================================================

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract rice relative transaction prices and quantities."
    )

    parser.add_argument(
        "--catalog",
        type=Path,
        default=DEFAULT_CATALOG,
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=DEFAULT_INPUT_DIR,
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
    )
    parser.add_argument("--prefecture", default="茨城")
    parser.add_argument("--brand", default="コシヒカリ")

    args = parser.parse_args()

    catalog = load_catalog(args.catalog)
    results = []

    for row in catalog.itertuples(index=False):
        file_path = args.input_dir / row.file_name

        try:
            record = extract_file(
                file_path=file_path,
                period_start=row.period_start,
                prefecture=args.prefecture,
                brand=args.brand,
            )
            results.append(record)
            print(f"OK: {row.file_name} ({record['date']})")

        except Exception as exc:
            raise RuntimeError(
                f"Failed to process {row.file_name} "
                f"({row.period_start})"
            ) from exc

    result = pd.DataFrame(results).sort_values("date").reset_index(drop=True)

    validate_extracted_data(
        result=result,
        expected_periods=catalog["period_start"].tolist(),
    )

    print("Data quality checks: PASSED")

    if result["date"].duplicated().any():
        duplicates = result.loc[
            result["date"].duplicated(keep=False), "date"
        ].tolist()
        raise ValueError(f"Duplicate dates found: {duplicates}")

    print("\n========== Extraction Summary ==========")
    print(f"Records          : {len(result)}")
    print(f"Period           : {result['date'].min()} - {result['date'].max()}")
    print(f"Missing price    : {result['price'].isna().sum()}")
    print(f"Missing quantity : {result['quantity'].isna().sum()}")
    print("=========================================")

    args.output.parent.mkdir(parents=True, exist_ok=True)

    result.to_csv(
        args.output,
        index=False,
        encoding="utf-8-sig",
    )

    print(f"\nOutput completed: {args.output}")


if __name__ == "__main__":
    main()
