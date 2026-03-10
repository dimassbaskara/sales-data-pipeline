import pandas as pd

OUTLET_CODE_CORRECTIONS = {
    "3.02E+47": "302E4700",   # PELITA RELIANCE INTERNATIONAL HOSPITAL
    "2.11E+04": "21100000",   # KIMIA FARMA, APT (KF 42)
}

OUTLET_NAME_FILL = {
    "004G2011": "UNKNOWN OUTLET (004G2011)",
}

def _fix_types(df: pd.DataFrame) -> pd.DataFrame:
    """Cast columns to correct data types."""
    df["sales_period"]    = pd.to_datetime(df["sales_period"], dayfirst=True, errors="coerce")
    df["product_code"]    = pd.to_numeric(df["product_code"], errors="coerce").astype("Int64")
    df["qty"]             = pd.to_numeric(df["qty"], errors="coerce").astype("Int64")
    df["product_price"]   = pd.to_numeric(df["product_price"], errors="coerce").astype("Int64")
    df["actual_sales"]    = pd.to_numeric(df["actual_sales"], errors="coerce").astype("Int64")
    return df


def _fix_outlet_codes(df: pd.DataFrame) -> pd.DataFrame:
    df["outlet_code"] = df["outlet_code"].replace(OUTLET_CODE_CORRECTIONS)
    return df


def _fix_missing_outlet_name(df: pd.DataFrame) -> pd.DataFrame:
    mask = df["outlet_name"].isnull() & df["outlet_code"].notnull()
    df.loc[mask, "outlet_name"] = df.loc[mask, "outlet_code"].map(OUTLET_NAME_FILL)
    return df


def _fix_missing_product_code(df: pd.DataFrame) -> pd.DataFrame:
    lookup = (
        df[df["product_code"].notna() & (df["product_name"] == "POLYSILANE TABLET")]
        ["product_code"]
        .mode()
    )
    if not lookup.empty:
        df.loc[
            (df["product_name"] == "POLYSILANE TABLET") & (df["product_code"].isnull()),
            "product_code"
        ] = lookup.iloc[0]

    code_by_name = (
        df[df["product_code"].notna()]
        .groupby("product_name")["product_code"]
        .agg(lambda x: x.mode().iloc[0] if not x.mode().empty else None)
    )
    null_code_mask = df["product_code"].isnull()
    df.loc[null_code_mask, "product_code"] = df.loc[null_code_mask, "product_name"].map(code_by_name)
    return df


def _handle_zero_sales(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df[~((df["qty"].isnull()) & (df["actual_sales"] == 0))]
    removed = before - len(df)
    if removed:
        print(f"[TRANSFORM] Removed {removed} row(s) with null qty and zero actual_sales.")
    return df


def _drop_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates()
    removed = before - len(df)
    if removed:
        print(f"[TRANSFORM] Removed {removed} duplicate row(s).")
    return df


def _strip_strings(df: pd.DataFrame) -> pd.DataFrame:
    str_cols = df.select_dtypes(include="object").columns
    df[str_cols] = df[str_cols].apply(lambda c: c.str.strip())
    return df


def _add_derived_columns(df: pd.DataFrame) -> pd.DataFrame:
    df["period"] = df["sales_period"].dt.strftime("%Y%m")
    return df


def transform(df: pd.DataFrame) -> pd.DataFrame:
    print("[TRANSFORM] Starting transformation...")

    df = _strip_strings(df)
    df = _fix_outlet_codes(df)
    df = _fix_missing_outlet_name(df)
    df = _fix_missing_product_code(df)
    df = _fix_types(df)
    df = _handle_zero_sales(df)
    df = _drop_duplicates(df)
    df = _add_derived_columns(df)

    critical = ["sales_period", "outlet_code", "outlet_name", "product_name", "actual_sales"]
    before = len(df)
    df = df.dropna(subset=critical)
    removed = before - len(df)
    if removed:
        print(f"[TRANSFORM] Dropped {removed} row(s) with null critical fields.")

    print(f"[TRANSFORM] Done. {len(df)} clean rows ready to load.")
    return df
