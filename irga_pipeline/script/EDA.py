import pandas as pd
from extract import extract, RAW_PATH

def validate(df: pd.DataFrame) -> pd.DataFrame:
    """Checks kesihatan data - return report, TAK ubah data."""

    report = {
        "total_rows": len(df),
        "duplicate_work_orders": df["work_order_id"].duplicated().sum(),
        "null_counts": df.isnull().sum().to_dict(),
        "negative_total_unit": (df["total_unit"] < 0).sum()
    }

    return report

if __name__ == "__main__":
    df = extract(RAW_PATH)
    report = validate(df)
    print(report)
