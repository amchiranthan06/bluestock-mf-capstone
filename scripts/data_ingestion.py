"""
Day 1: Data Ingestion & Quality Validation Script
Bluestock Fintech - Mutual Fund Analytics Capstone

Loads all 10 provided CSV datasets from dataset/, copies them with canonical
filenames into data/raw/, inspects shape/dtypes/head/anomalies, explores
01_fund_master.csv, validates AMFI codes against 02_nav_history.csv, and
writes a data quality summary to reports/day1_data_quality_report.txt.
"""

from pathlib import Path
import re
import shutil
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"
RAW_DIR = BASE_DIR / "data" / "raw"
REPORTS_DIR = BASE_DIR / "reports"


def canonical_name(filename: str) -> str:
    """Strip leading timestamp/hash prefix (e.g. '1788499983024-b042c300-01_fund_master.csv' -> '01_fund_master.csv')."""
    match = re.match(r"^\d+-[0-9a-fA-F]+-(.+\.csv)$", filename)
    return match.group(1) if match else filename


def stage_raw_datasets() -> dict[str, pd.DataFrame]:
    """Copy all CSVs from dataset/ to data/raw/ with canonical names and load them."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    csv_files = sorted(DATASET_DIR.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {DATASET_DIR}")

    datasets: dict[str, pd.DataFrame] = {}
    for src_path in csv_files:
        clean_name = canonical_name(src_path.name)
        dst_path = RAW_DIR / clean_name
        shutil.copy2(src_path, dst_path)
        df = pd.read_csv(dst_path)
        datasets[clean_name] = df

    return dict(sorted(datasets.items()))


def inspect_datasets(datasets: dict[str, pd.DataFrame]) -> list[str]:
    """Inspect shape, dtypes, head, nulls, and duplicates for all datasets."""
    report_lines: list[str] = []
    report_lines.append("=" * 80)
    report_lines.append("DAY 1: DATASET INGESTION & ANOMALY INSPECTION")
    report_lines.append("=" * 80)

    for name, df in datasets.items():
        null_counts = df.isnull().sum()
        non_zero_nulls = null_counts[null_counts > 0].to_dict()
        dup_count = int(df.duplicated().sum())

        print(f"\n{'=' * 70}")
        print(f"Dataset: {name}")
        print(f"Shape  : {df.shape[0]} rows x {df.shape[1]} columns")
        print("Dtypes :")
        print(df.dtypes.to_string())
        print("\nHead (first 3 rows):")
        print(df.head(3).to_string())
        print(f"\nNulls (>0): {non_zero_nulls if non_zero_nulls else 'None'}")
        print(f"Exact duplicate rows: {dup_count}")

        report_lines.append(f"\n[{name}]")
        report_lines.append(f"  Shape: {df.shape[0]} rows x {df.shape[1]} columns")
        report_lines.append(f"  Columns: {', '.join(df.columns)}")
        report_lines.append(f"  Nulls (>0): {non_zero_nulls if non_zero_nulls else 'None'}")
        report_lines.append(f"  Exact duplicates: {dup_count}")

    return report_lines


def explore_fund_master(fund_master: pd.DataFrame) -> list[str]:
    """Explore unique fund houses, categories, sub-categories, risk grades, and AMFI code structure."""
    lines: list[str] = []
    lines.append("\n" + "=" * 80)
    lines.append("FUND MASTER EXPLORATION (01_fund_master.csv)")
    lines.append("=" * 80)

    print(f"\n{'=' * 70}")
    print("FUND MASTER EXPLORATION")
    print(f"{'=' * 70}")

    for col in ["fund_house", "category", "sub_category", "plan", "risk_category", "sebi_category_code"]:
        if col in fund_master.columns:
            vals = sorted(fund_master[col].dropna().unique().tolist())
            msg = f"Unique {col} ({len(vals)}): {vals}"
            print(msg)
            lines.append(msg)

    if "amfi_code" in fund_master.columns:
        codes = fund_master["amfi_code"].astype(str)
        lengths = codes.str.len().value_counts().to_dict()
        msg = f"AMFI code lengths: {lengths}, sample: {codes.head(5).tolist()}"
        print(msg)
        lines.append(msg)

    return lines


def validate_amfi_codes(fund_master: pd.DataFrame, nav_history: pd.DataFrame) -> list[str]:
    """Validate that every AMFI code in fund_master exists in nav_history (and vice versa)."""
    lines: list[str] = []
    lines.append("\n" + "=" * 80)
    lines.append("AMFI CODE VALIDATION & DATA QUALITY SUMMARY")
    lines.append("=" * 80)

    fm_codes = set(fund_master["amfi_code"].astype(str).str.strip())
    nav_codes = set(nav_history["amfi_code"].astype(str).str.strip())

    missing_in_nav = sorted(fm_codes - nav_codes)
    extra_in_nav = sorted(nav_codes - fm_codes)

    lines.append(f"Total schemes in 01_fund_master.csv : {len(fm_codes)}")
    lines.append(f"Total schemes in 02_nav_history.csv : {len(nav_codes)}")
    lines.append(f"Codes in fund_master missing from nav_history: {missing_in_nav if missing_in_nav else 'None (100% match)'}")
    lines.append(f"Codes in nav_history missing from fund_master: {extra_in_nav if extra_in_nav else 'None (100% match)'}")

    if "nav" in nav_history.columns:
        non_pos_nav = int((nav_history["nav"] <= 0).sum())
        lines.append(f"Non-positive NAV rows (<= 0) in 02_nav_history.csv: {non_pos_nav}")

    if "date" in nav_history.columns:
        lines.append(f"NAV date range: {nav_history['date'].min()} to {nav_history['date'].max()}")

    print("\n" + "\n".join(lines))
    return lines


def main() -> None:
    datasets = stage_raw_datasets()
    print(f"Staged and loaded {len(datasets)} datasets into {RAW_DIR}")

    report_lines: list[str] = []
    report_lines.extend(inspect_datasets(datasets))

    if "01_fund_master.csv" in datasets:
        report_lines.extend(explore_fund_master(datasets["01_fund_master.csv"]))

    if "01_fund_master.csv" in datasets and "02_nav_history.csv" in datasets:
        report_lines.extend(
            validate_amfi_codes(datasets["01_fund_master.csv"], datasets["02_nav_history.csv"])
        )

    report_path = REPORTS_DIR / "day1_data_quality_report.txt"
    report_path.write_text("\n".join(report_lines), encoding="utf-8")
    print(f"\nData quality report saved to: {report_path}")


if __name__ == "__main__":
    main()
