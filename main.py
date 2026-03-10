"""
main.py — Entry point for the Sales Data Pipeline
Usage:
    python main.py
    python main.py --file data/sales_data.csv
    python main.py --file data/sales_data.csv --table sales --mode replace
"""

import argparse
from pathlib import Path

# Ensure the 'pipeline' directory is a proper package so imports resolve in editors and at runtime
pipeline_dir = Path(__file__).resolve().parent / "pipeline"
init_file = pipeline_dir / "__init__.py"
if not init_file.exists():
    pipeline_dir.mkdir(parents=True, exist_ok=True)
    init_file.write_text("# pipeline package initializer\n__all__ = ['extract', 'transform', 'load']\n")

from pipeline.extract import extract
from pipeline.transform import transform
from pipeline.load import load


def run_pipeline(filepath: str, table: str, mode: str) -> None:
    print("\n" + "="*50)
    print("   SALES DATA PIPELINE STARTING")
    print("="*50)

    # Step 1: Extract
    df_raw = extract(filepath)

    # Step 2: Transform
    df_clean = transform(df_raw)

    # Step 3: Load
    load(df_clean, table_name=table, if_exists=mode)

    print("\n" + "="*50)
    print("   PIPELINE COMPLETED SUCCESSFULLY ✅")
    print("="*50 + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sales Data Pipeline")
    parser.add_argument(
        "--file", default="data/sales_data.csv",
        help="Path to input CSV or XLSX file"
    )
    parser.add_argument(
        "--table", default="sales",
        help="Target PostgreSQL table name"
    )
    parser.add_argument(
        "--mode", default="replace", choices=["replace", "append"],
        help="Load mode: 'replace' drops and recreates the table; 'append' adds rows"
    )
    args = parser.parse_args()

    run_pipeline(filepath=args.file, table=args.table, mode=args.mode)
