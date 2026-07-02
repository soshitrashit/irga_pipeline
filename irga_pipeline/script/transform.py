import pandas as pd 
from extract import extract, RAW_PATH


def transform(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop(columns=["uuid"])
    assert "uuid" not in df.columns
    
    df["date_work_order"] = pd.to_datetime(df["date_work_order"], errors="coerce")
    df["year"] = df["date_work_order"].dt.year
    df["month"] = df["date_work_order"].dt.month
    df["day"] = df["date_work_order"].dt.day
    df["quarter"] = df["date_work_order"].dt.quarter
    df["hour"] = df["date_work_order"].dt.hour
    return df

#nat_count = df["date_work_order"].isnull().sum()
#print(f"[CHECK] Baris dengan tarikh tak sah: {nat_count} dari {len(df)}")

if __name__ == "__main__":
    df = extract(RAW_PATH)
    df_clean = transform(df)
    print(f"[TRANSFORM] Shape lepas transform: {df_clean.shape}")
    print(f"[TRANSFORM] Columns: {df_clean.columns.tolist()}")



