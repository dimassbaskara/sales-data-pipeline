import pandas as pd


def extract(filepath: str) -> pd.DataFrame:
    print(f"[EXTRACT] Reading file: {filepath}")

    if filepath.endswith(".xlsx"):
        df = pd.read_excel(filepath, dtype=str)
    else:
        df = pd.read_csv(filepath, dtype=str)

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(r"\s*\(.*?\)", "", regex=True)
        .str.replace(r"\s+", "_", regex=True)
    )

    print(f"[EXTRACT] Loaded {len(df)} rows | Columns: {list(df.columns)}")
    return df
